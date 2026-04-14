"""Tests for envault.backends.lastpass."""

from __future__ import annotations

import json
from unittest.mock import patch, MagicMock, call
import subprocess

import pytest

from envault.backends.lastpass import LastPassBackend


@pytest.fixture()
def lp() -> LastPassBackend:
    return LastPassBackend(entry="grad-reports")


def _run_ok(stdout: str = "") -> MagicMock:
    r = MagicMock(spec=subprocess.CompletedProcess)
    r.returncode = 0
    r.stdout = stdout
    return r


def _run_fail() -> MagicMock:
    r = MagicMock(spec=subprocess.CompletedProcess)
    r.returncode = 1
    r.stdout = ""
    r.stderr = "error"
    return r


class TestGet:
    @patch("envault.backends.lastpass.subprocess.run")
    def test_get_success(self, mock_run: MagicMock, lp: LastPassBackend) -> None:
        mock_run.side_effect = [_run_ok(), _run_ok("mysecret\n")]
        assert lp.get("SECRET_KEY") == "mysecret"
        # first call is status check, second is show
        assert mock_run.call_count == 2

    @patch("envault.backends.lastpass.subprocess.run")
    def test_get_not_found(self, mock_run: MagicMock, lp: LastPassBackend) -> None:
        mock_run.side_effect = [_run_ok(), _run_fail()]
        with pytest.raises(KeyError):
            lp.get("MISSING")


class TestSet:
    @patch("envault.backends.lastpass.subprocess.run")
    def test_set(self, mock_run: MagicMock, lp: LastPassBackend) -> None:
        mock_run.side_effect = [_run_ok(), _run_ok()]
        lp.set("KEY", "val")
        assert mock_run.call_count == 2


class TestGetMany:
    @patch("envault.backends.lastpass.subprocess.run")
    def test_get_many_json(self, mock_run: MagicMock, lp: LastPassBackend) -> None:
        payload = json.dumps([{"SECRET_KEY": "s1", "API_TOKEN": "t1"}])
        mock_run.side_effect = [_run_ok(), _run_ok(payload)]
        result = lp.get_many(["SECRET_KEY", "API_TOKEN"])
        assert result == {"SECRET_KEY": "s1", "API_TOKEN": "t1"}

    @patch("envault.backends.lastpass.subprocess.run")
    def test_get_many_fallback(self, mock_run: MagicMock, lp: LastPassBackend) -> None:
        # JSON call fails, falls back to per-field
        mock_run.side_effect = [
            _run_ok(),       # status check for get_many
            _run_fail(),     # json call fails
            _run_ok(),       # status check for get("A")
            _run_ok("v1\n"), # get("A") value
            _run_ok(),       # status check for get("B")
            _run_ok("v2\n"), # get("B") value
        ]
        result = lp.get_many(["A", "B"])
        assert result == {"A": "v1", "B": "v2"}
