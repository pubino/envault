"""Tests for envault.backends.lastpass."""

from __future__ import annotations

import json
from unittest.mock import patch, MagicMock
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
    def test_get_success(self, lp: LastPassBackend) -> None:
        with patch.object(lp, "_check_logged_in"), patch.object(lp, "_run") as mock_run:
            mock_run.return_value = _run_ok("mysecret\n")
            assert lp.get("SECRET_KEY") == "mysecret"
            mock_run.assert_called_once()

    def test_get_not_found(self, lp: LastPassBackend) -> None:
        with patch.object(lp, "_check_logged_in"), patch.object(lp, "_run") as mock_run:
            mock_run.return_value = _run_fail()
            with pytest.raises(KeyError):
                lp.get("MISSING")


class TestSet:
    def test_set(self, lp: LastPassBackend) -> None:
        with patch.object(lp, "_check_logged_in"), patch.object(lp, "_run") as mock_run:
            mock_run.return_value = _run_ok()
            lp.set("KEY", "val")
            mock_run.assert_called_once()


class TestGetMany:
    def test_get_many_json(self, lp: LastPassBackend) -> None:
        payload = json.dumps([{"SECRET_KEY": "s1", "API_TOKEN": "t1"}])
        with patch.object(lp, "_check_logged_in"), patch.object(lp, "_run") as mock_run:
            mock_run.return_value = _run_ok(payload)
            result = lp.get_many(["SECRET_KEY", "API_TOKEN"])
            assert result == {"SECRET_KEY": "s1", "API_TOKEN": "t1"}

    def test_get_many_fallback(self, lp: LastPassBackend) -> None:
        # JSON call fails, falls back to per-field
        with patch.object(lp, "_check_logged_in"), patch.object(lp, "_run") as mock_run:
            mock_run.side_effect = [
                _run_fail(),     # json call fails
                _run_ok("v1\n"), # get("A") value
                _run_ok("v2\n"), # get("B") value
            ]
            result = lp.get_many(["A", "B"])
            assert result == {"A": "v1", "B": "v2"}
