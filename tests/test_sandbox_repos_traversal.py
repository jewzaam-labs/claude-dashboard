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
