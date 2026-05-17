"""macOS Keychain backend via the ``security`` CLI."""

from __future__ import annotations

import subprocess


class KeychainBackend:
    """Retrieve and store secrets in the macOS Keychain."""

    ACCOUNT = "envault"

    def __init__(self, entry: str) -> None:
        self.entry = entry

    def _service(self, key: str) -> str:
        return f"{self.entry}/{key}"

    def _run(self, args: list[str], input: str | None = None) -> subprocess.CompletedProcess:
        return subprocess.run(
            args,
            input=input,
            capture_output=True,
            text=True,
        )

    def get(self, key: str) -> str:
        result = self._run(
            [
                "security",
                "find-generic-password",
                "-s", self._service(key),
                "-a", self.ACCOUNT,
                "-w",
            ]
        )
        if result.returncode != 0:
            raise KeyError(key)
        return result.stdout.strip()

    def set(self, key: str, value: str) -> None:
        self._run(
            [
                "security",
                "add-generic-password",
                "-U",
                "-s", self._service(key),
                "-a", self.ACCOUNT,
                "-w",
            ],
            input=value,
        )

    def get_many(self, keys: list[str]) -> dict[str, str]:
        out: dict[str, str] = {}
        for k in keys:
            try:
                out[k] = self.get(k)
            except KeyError:
                pass
        return out
