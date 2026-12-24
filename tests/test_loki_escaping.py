"""LogQL escaping of identifiers and prompt text staying out of the log."""

import json
import logging
import urllib.parse
from unittest.mock import MagicMock, patch

from claude_dashboard.loki import poll_last_prompts


def _urlopen(streams, captured):
    def fake(req, timeout=None):
        captured.append(
            urllib.parse.parse_qs(urllib.parse.urlparse(req.full_url).query)["query"][0]
        )
        mock = MagicMock()
        mock.read.return_value = json.dumps(
            {"status": "success", "data": {"result": streams}}
        ).encode()
        mock.__enter__ = lambda s: s
        mock.__exit__ = MagicMock(return_value=False)
        return mock

    return fake


def test_identifiers_are_escaped_in_query():
    captured: list[str] = []
    with patch("claude_dashboard.loki.urllib.request.urlopen", _urlopen([], captured)):
        poll_last_prompts(loki_url="http://x", session_ids=['a" or .*'], sandbox_sources=[r"b|c\d"])
    assert r'session_id =~ "a\"\\ or\\ \\.\\*"' in captured[0]
    assert r'sandbox_source =~ "b\\|c\\\\d"' in captured[1]


def test_prompt_text_not_logged(caplog):
    stream = {
        "stream": {"session_id": "s1", "prompt": "SECRET-PROMPT-TEXT"},
        "values": [["1718000000000000000", "x"]],
    }
    with caplog.at_level(logging.DEBUG, logger="claude_dashboard"):
        with patch("claude_dashboard.loki.urllib.request.urlopen", _urlopen([stream], [])):
            result = poll_last_prompts(loki_url="http://x", session_ids=["s1"])
    assert result == {"s1": "SECRET-PROMPT-TEXT"}
    assert "SECRET-PROMPT-TEXT" not in caplog.text
