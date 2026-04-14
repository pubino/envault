"""Tests for envault.runner."""

from __future__ import annotations

import os
import stat
from pathlib import Path
from unittest.mock import patch, MagicMock

from envault.runner import TransientEnv, run_compose


class TestTransientEnv:
    def test_writes_file(self, tmp_path: Path) -> None:
        p = tmp_path / ".env"
        with TransientEnv({"A": "1", "B": "hello world"}, path=p) as fp:
            assert fp == p
            content = p.read_text()
            assert "A=1\n" in content
            assert 'B="hello world"\n' in content

    def test_permissions(self, tmp_path: Path) -> None:
        p = tmp_path / ".env"
        with TransientEnv({"X": "y"}, path=p):
            mode = stat.S_IMODE(os.stat(p).st_mode)
            assert mode == 0o600

    def test_cleanup(self, tmp_path: Path) -> None:
        p = tmp_path / ".env"
        with TransientEnv({"X": "y"}, path=p):
            assert p.exists()
        assert not p.exists()


class TestRunCompose:
    @patch("envault.runner.subprocess.run")
    def test_exit_code(self, mock_run: MagicMock, tmp_path: Path) -> None:
        result = MagicMock()
        result.returncode = 42
        mock_run.return_value = result
        env_path = tmp_path / ".env"
        code = run_compose({"A": "1"}, env_path=env_path)
        assert code == 42
        # file cleaned up
        assert not env_path.exists()
        mock_run.assert_called_once()
