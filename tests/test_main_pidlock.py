"""PID lock outcomes and PID validation in the CLI entry point."""

import logging
import os
from unittest import mock

import pytest

from claude_dashboard import __main__ as entry
from claude_dashboard import config


@pytest.fixture
def lock_fd_cleanup():
    yield
    fd = getattr(entry._is_already_running, "_lock_fd", None)
    if fd is not None:
        os.close(fd)
        del entry._is_already_running._lock_fd


def test_second_instance_sees_lock(tmp_path, lock_fd_cleanup):
    with mock.patch.object(config, "PID_FILE", tmp_path / "d.pid"):
        assert entry._is_already_running() is False
        assert entry._is_already_running() is True


def test_unopenable_pid_file_is_not_reported_as_running(tmp_path, caplog):
    bad = tmp_path / "is-a-dir.pid"
    bad.mkdir()
    with mock.patch.object(config, "PID_FILE", bad), caplog.at_level(logging.ERROR):
        assert entry._is_already_running() is False
    assert "cannot open PID file" in caplog.text


@pytest.mark.parametrize("pid", ["0", "1", "-1"])
@pytest.mark.skipif(config.IS_WINDOWS, reason="--toggle is not supported on Windows")
def test_toggle_refuses_group_pids(tmp_path, pid):
    pid_file = tmp_path / "d.pid"
    pid_file.write_text(pid, encoding="utf-8")
    with mock.patch.object(config, "PID_FILE", pid_file), mock.patch.object(os, "kill") as kill:
        assert entry._send_toggle() == entry.EXIT_ERROR
    kill.assert_not_called()
