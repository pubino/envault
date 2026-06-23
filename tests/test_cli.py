"""Tests for envault.cli."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest
from click.testing import CliRunner

from envault import __version__
from envault.cli import cli


@pytest.fixture()
def runner() -> CliRunner:
    return CliRunner()


class TestVersion:
    def test_version(self, runner: CliRunner) -> None:
        result = runner.invoke(cli, ["--version"])
        assert result.exit_code == 0
        assert __version__ in result.output


class TestEnv:
    @patch("envault.cli.create_backend")
    def test_env_output(
        self, mock_cb: MagicMock, runner: CliRunner, manifest_path: Path
    ) -> None:
        backend = MagicMock()
        backend.get_many.return_value = {"SECRET_KEY": "abc", "API_TOKEN": "xyz"}
        mock_cb.return_value = backend
        result = runner.invoke(cli, ["env", "-f", str(manifest_path)])
        assert result.exit_code == 0
        assert "SECRET_KEY=abc" in result.output
        assert "API_TOKEN=xyz" in result.output

    @patch("envault.cli.create_backend")
    def test_env_merge_defaults(
        self, mock_cb: MagicMock, runner: CliRunner, manifest_path: Path
    ) -> None:
        backend = MagicMock()
        backend.get_many.return_value = {"SECRET_KEY": "abc", "API_TOKEN": "xyz"}
        mock_cb.return_value = backend
        result = runner.invoke(cli, ["env", "-f", str(manifest_path)])
        # defaults appear in output
        assert 'DEBUG="true"' in result.output or "DEBUG=true" in result.output

    @patch("envault.cli.create_backend")
    def test_env_missing_secret(
        self, mock_cb: MagicMock, runner: CliRunner, manifest_path: Path
    ) -> None:
        backend = MagicMock()
        # API_TOKEN is missing
        backend.get_many.return_value = {"SECRET_KEY": "abc"}
        mock_cb.return_value = backend
        result = runner.invoke(cli, ["env", "-f", str(manifest_path)])
        assert result.exit_code == 1
        assert "Error: Missing secrets" in result.output
        assert "API_TOKEN" in result.output


class TestGet:
    @patch("envault.cli.create_backend")
    def test_get_found(
        self, mock_cb: MagicMock, runner: CliRunner, manifest_path: Path
    ) -> None:
        backend = MagicMock()
        backend.get.return_value = "s3cret"
        mock_cb.return_value = backend
        result = runner.invoke(cli, ["get", "-f", str(manifest_path), "SECRET_KEY"])
        assert result.exit_code == 0
        assert "s3cret" in result.output


class TestSet:
    @patch("envault.cli.create_backend")
    def test_set(
        self, mock_cb: MagicMock, runner: CliRunner, manifest_path: Path
    ) -> None:
        backend = MagicMock()
        mock_cb.return_value = backend
        result = runner.invoke(
            cli, ["set", "-f", str(manifest_path), "SECRET_KEY", "newval"]
        )
        assert result.exit_code == 0
        backend.set.assert_called_once_with("SECRET_KEY", "newval")
        assert "Stored" in result.output


class TestExec:
    @patch("envault.cli.subprocess.run")
    @patch("envault.cli.create_backend")
    def test_exec(
        self,
        mock_cb: MagicMock,
        mock_run: MagicMock,
        runner: CliRunner,
        manifest_path: Path,
    ) -> None:
        backend = MagicMock()
        backend.get_many.return_value = {"SECRET_KEY": "abc", "API_TOKEN": "xyz"}
        mock_cb.return_value = backend
        proc = MagicMock()
        proc.returncode = 0
        mock_run.return_value = proc
        result = runner.invoke(
            cli, ["exec", "-f", str(manifest_path), "--", "echo", "hello"]
        )
        assert result.exit_code == 0
        mock_run.assert_called_once()
        env_passed = mock_run.call_args[1]["env"]
        assert env_passed["SECRET_KEY"] == "abc"


class TestInit:
    def test_init(self, runner: CliRunner, tmp_path: Path) -> None:
        out = tmp_path / "envault.yaml"
        result = runner.invoke(
            cli,
            ["init", "-f", str(out)],
            input="keychain\nmyapp\nFOO,BAR\n\n",
        )
        assert result.exit_code == 0
        assert out.exists()
        content = out.read_text()
        assert "keychain" in content
        assert "FOO" in content


class TestRun:
    @patch("envault.cli.subprocess.run")
    @patch("envault.cli.create_backend")
    def test_run_cleanup(
        self,
        mock_cb: MagicMock,
        mock_run: MagicMock,
        runner: CliRunner,
        manifest_path: Path,
        tmp_path: Path,
    ) -> None:
        backend = MagicMock()
        backend.get_many.return_value = {"SECRET_KEY": "abc", "API_TOKEN": "xyz"}
        mock_cb.return_value = backend
        proc = MagicMock()
        proc.returncode = 0
        mock_run.return_value = proc
        env_file = tmp_path / ".env"
        result = runner.invoke(
            cli,
            ["run", "-f", str(manifest_path), "--env-file", str(env_file), "--", "echo", "hi"],
        )
        assert result.exit_code == 0
        assert not env_file.exists()  # cleaned up
