"""Tests for the /talk command — the live voice conversation.

/talk mounts one of the live speech-to-speech engines (Gemini Live by default,
or grok/gpt by subcommand) instead of the chained mic-to-TTS loop /voice runs.
These tests pin the routing contract: unknown subcommands print usage, an
unavailable engine prints its reason, and a ready engine mints a session.
"""

import queue
import threading
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from tests.tools.test_voice_cli_integration import _make_voice_cli


def _fake_status(engines=None):
    engines = engines or {
        "gpt-live": {"available": False, "reason": "no key", "model": ""},
        "grok-live": {"available": False, "reason": "no key", "model": ""},
        "gemini-live": {"available": True, "model": "gemini-3.8-live", "voice": "Kore"},
    }
    return {"selected": "auto", "mode": "gemini-live", "available": True, "engines": engines}


class TestHandleTalkCommand:
    """Tests _handle_talk_command routing with a real CLI instance."""

    def _cli(self):
        cli = _make_voice_cli()
        cli._voice_rt_session = None
        cli.conversation_history = []
        return cli

    @patch("cli._cprint")
    def test_unknown_subcommand_prints_usage(self, _cp):
        cli = self._cli()
        cli._handle_talk_command("/talk foobar")
        assert any("Unknown" in str(c) for c in _cp.call_args_list)

    @patch("speech.voice.live_engines.resolve_voice_live_status",
           return_value=_fake_status())
    @patch("speech.voice.gemini_live.create_gemini_session",
           return_value={"model": "gemini-3.8-live", "voice": "Kore"})
    @patch("cli._cprint")
    def test_bare_talk_defaults_to_gemini(self, _cp, create, _status):
        cli = self._cli()
        cli._handle_talk_command("/talk")
        create.assert_called_once()
        assert cli._voice_rt_session is not None

    @patch("speech.voice.live_engines.resolve_voice_live_status",
           return_value=_fake_status())
    @patch("speech.voice.gemini_live.create_gemini_session",
           return_value={"model": "gemini-3.8-live", "voice": "Kore"})
    @patch("cli._cprint")
    def test_talk_gemini_mints_session(self, _cp, create, _status):
        cli = self._cli()
        cli._handle_talk_command("/talk gemini")
        create.assert_called_once()
        assert cli._voice_rt_session is not None

    @patch("speech.voice.live_engines.resolve_voice_live_status",
           return_value=_fake_status())
    @patch("cli._cprint")
    def test_unavailable_engine_prints_reason(self, _cp, _status):
        cli = self._cli()
        cli._handle_talk_command("/talk gpt")
        assert any("gpt-live" in str(c) or "no key" in str(c) for c in _cp.call_args_list)
        assert cli._voice_rt_session is None

    @patch("speech.voice.live_engines.resolve_voice_live_status",
           return_value=_fake_status())
    @patch("cli._cprint")
    def test_talk_status_prints_engine_table(self, _cp, _status):
        cli = self._cli()
        cli._handle_talk_command("/talk status")
        assert any("gemini-live" in str(c) for c in _cp.call_args_list)

    @patch("speech.voice.live_engines.resolve_voice_live_status",
           return_value=_fake_status())
    @patch("speech.voice.gemini_live.create_gemini_session",
           side_effect=ValueError("bad model"))
    @patch("cli._cprint")
    def test_session_failure_is_reported(self, _cp, create, _status):
        cli = self._cli()
        cli._handle_talk_command("/talk gemini")
        assert any("bad model" in str(c) for c in _cp.call_args_list)

    def test_alias_converse_resolves_to_talk(self):
        from hermes_cli.commands import resolve_command
        cmd = resolve_command("converse")
        assert cmd is not None and cmd.name == "talk"