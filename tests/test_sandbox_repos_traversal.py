"""read_sandbox_repos must not follow manifest names outside the sandbox dir."""

import json
import sys

import pytest

from claude_dashboard.session import read_sandbox_repos


def test_traversal_names_are_ignored(tmp_path):
    sandbox = tmp_path / "sb"
    (sandbox / "good").mkdir(parents=True)
    (tmp_path / "outside").mkdir()
    names = ["good", "../outside", "..", "good/../../outside", str(tmp_path / "outside")]
    (sandbox / "manifest.json").write_text(json.dumps({"repos": dict.fromkeys(names, {})}))
    assert read_sandbox_repos(sandbox_dir=str(sandbox)) == [str(sandbox / "good")]


@pytest.mark.skipif(sys.platform != "win32", reason="drive-relative names only escape on Windows")
def test_drive_relative_name_ignored(tmp_path):
    sandbox = tmp_path / "sb"
    (sandbox / "good").mkdir(parents=True)
    names = ["good", "C:foo", "Z:good"]
    (sandbox / "manifest.json").write_text(json.dumps({"repos": dict.fromkeys(names, {})}))
    assert read_sandbox_repos(sandbox_dir=str(sandbox)) == [str(sandbox / "good")]


def test_rejected_name_is_logged(tmp_path, caplog):
    sandbox = tmp_path / "sb"
    (sandbox / "good").mkdir(parents=True)
    names = ["good", "../outside"]
    (sandbox / "manifest.json").write_text(json.dumps({"repos": dict.fromkeys(names, {})}))
    with caplog.at_level("WARNING", logger="claude_dashboard.session"):
        read_sandbox_repos(sandbox_dir=str(sandbox))
    assert [r.args[0] for r in caplog.records] == ["../outside"]


@pytest.mark.skipif(sys.platform != "win32", reason="drive-relative names only escape on Windows")
def test_rejected_drive_relative_name_is_logged(tmp_path, caplog):
    sandbox = tmp_path / "sb"
    sandbox.mkdir()
    (sandbox / "manifest.json").write_text(json.dumps({"repos": {"C:foo": {}}}))
    with caplog.at_level("WARNING", logger="claude_dashboard.session"):
        read_sandbox_repos(sandbox_dir=str(sandbox))
    assert [r.args[0] for r in caplog.records] == ["C:foo"]


def test_rejected_name_is_logged_once(tmp_path, caplog):
    sandbox = tmp_path / "sb"
    sandbox.mkdir()
    (sandbox / "manifest.json").write_text(json.dumps({"repos": {"../outside": {}}}))
    with caplog.at_level("WARNING", logger="claude_dashboard.session"):
        read_sandbox_repos(sandbox_dir=str(sandbox))
        read_sandbox_repos(sandbox_dir=str(sandbox))
    assert len(caplog.records) == 1
