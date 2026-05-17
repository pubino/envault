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

    def get(self, key: str) -> str:
        result = subprocess.run(
            [
                "security",
                "find-generic-password",
                "-s", self._service(key),
                "-a", self.ACCOUNT,
                "-w",
            ],
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            raise KeyError(key)
        return result.stdout.strip()

    def set(self, key: str, value: str) -> None:
        subprocess.run(
            [
                "security",
                "add-generic-password",
                "-U",
                "-s", self._service(key),
                "-a", self.ACCOUNT,
                "-w",
            ],
            input=value,
            capture_output=True,
            text=True,
            check=True,
        )

    def get_many(self, keys: list[str]) -> dict[str, str]:
        out: dict[str, str] = {}
        for k in keys:
            try:
                out[k] = self.get(k)
            except KeyError:
                pass
        return out
