"""TransientEnv context manager and docker-compose runner."""

from __future__ import annotations

import os
import signal
import subprocess
from pathlib import Path
from types import TracebackType
from typing import Any

from envault.fmt import env_line


class TransientEnv:
    """Write a transient .env file that is removed on exit.

    Usage::

        with TransientEnv(secrets, path=".env") as p:
            # p is the Path to the written file
            ...
        # file is deleted after the block
    """

    def __init__(self, secrets: dict[str, str], path: str | Path = ".env") -> None:
        self.secrets = secrets
        self.path = Path(path)
        self._prev_handlers: dict[int, Any] = {}

    def _write(self) -> None:
        content = "\n".join(env_line(k, v) for k, v in self.secrets.items()) + "\n"
        self.path.write_text(content)
        os.chmod(self.path, 0o600)

    def _cleanup(self) -> None:
        if self.path.exists():
            self.path.unlink()

    def _signal_handler(self, signum: int, _frame: object) -> None:
        self._cleanup()
        raise SystemExit(128 + signum)

    def __enter__(self) -> Path:
        self._write()
        for sig in (signal.SIGINT, signal.SIGTERM):
            self._prev_handlers[sig] = signal.getsignal(sig)
            signal.signal(sig, self._signal_handler)
        return self.path

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self._cleanup()
        for sig, handler in self._prev_handlers.items():
            signal.signal(sig, handler)


def run_compose(
    secrets: dict[str, str],
    env_path: str | Path = ".env",
    compose_args: list[str] | None = None,
) -> int:
    """Write a transient .env and run docker-compose up, returning exit code."""
    args = compose_args or []
    with TransientEnv(secrets, path=env_path):
        result = subprocess.run(["docker-compose", "up", *args])
        return result.returncode
