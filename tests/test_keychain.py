"""Tests for envault.backends.keychain."""

from __future__ import annotations

from unittest.mock import patch, MagicMock
import subprocess

import pytest

from envault.backends.keychain import KeychainBackend


@pytest.fixture()
def kc() -> KeychainBackend:
    return KeychainBackend(entry="myapp")


def _run_ok(stdout: str = "") -> MagicMock:
    r = MagicMock(spec=subprocess.CompletedProcess)
    r.returncode = 0
    r.stdout = stdout
    return r


def _run_fail() -> MagicMock:
    r = MagicMock(spec=subprocess.CompletedProcess)
    r.returncode = 1
    r.stdout = ""
    r.stderr = "not found"
    return r


class TestGet:
    @patch("envault.backends.keychain.subprocess.run")
    def test_get_success(self, mock_run: MagicMock, kc: KeychainBackend) -> None:
        mock_run.return_value = _run_ok("s3cret\n")
        assert kc.get("SECRET_KEY") == "s3cret"
        mock_run.assert_called_once()
        args = mock_run.call_args[0][0]
        assert args == [
            "security", "find-generic-password",
            "-s", "myapp/SECRET_KEY",
            "-a", "envault",
            "-w",
        ]

    @patch("envault.backends.keychain.subprocess.run")
    def test_get_not_found(self, mock_run: MagicMock, kc: KeychainBackend) -> None:
        mock_run.return_value = _run_fail()
        with pytest.raises(KeyError):
            kc.get("MISSING")


class TestSet:
    @patch("envault.backends.keychain.subprocess.run")
    def test_set(self, mock_run: MagicMock, kc: KeychainBackend) -> None:
        mock_run.return_value = _run_ok()
        kc.set("SECRET_KEY", "val")
        args = mock_run.call_args[0][0]
        kwargs = mock_run.call_args[1]
        assert "-U" in args
        assert "myapp/SECRET_KEY" in args
        assert "-w" in args
        assert kwargs["input"] == "val"


class TestGetMany:
    @patch("envault.backends.keychain.subprocess.run")
    def test_get_many(self, mock_run: MagicMock, kc: KeychainBackend) -> None:
        mock_run.side_effect = [_run_ok("v1\n"), _run_ok("v2\n")]
        result = kc.get_many(["A", "B"])
        assert result == {"A": "v1", "B": "v2"}


class TestServiceName:
    def test_service_format(self, kc: KeychainBackend) -> None:
        assert kc._service("FOO") == "myapp/FOO"
