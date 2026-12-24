"""The VS Code window title must not reach the persistent log."""

import logging
from unittest.mock import patch

from claude_dashboard.platform import windows as win_mod
from claude_dashboard.platform.base import ContainerInfo


def test_title_not_logged_on_upgrade(caplog):
    title = "SECRET-FILE.md - myproj - Visual Studio Code"
    with patch.object(win_mod, "enumerate_vscode_windows", return_value=[(1, 2, title)]):
        with caplog.at_level(logging.DEBUG, logger="claude_dashboard"):
            win_mod._upgrade_unknown_via_vscode_title(r"C:\src\myproj", ContainerInfo())
    assert "UNKNOWN upgraded" in caplog.text
    assert "SECRET-FILE" not in caplog.text
