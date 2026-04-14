"""LastPass CLI (lpass) backend."""

from __future__ import annotations

import json
import subprocess


class LastPassBackend:
    """Retrieve and store secrets via the ``lpass`` CLI."""

    def __init__(self, entry: str) -> None:
        self.entry = entry

    # ------------------------------------------------------------------
    # helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _check_logged_in() -> None:
        result = subprocess.run(
            ["lpass", "status"],
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            raise RuntimeError(
                "Not logged in to LastPass. Run `lpass login <email>` first."
            )

    # ------------------------------------------------------------------
    # protocol
    # ------------------------------------------------------------------

    def get(self, key: str) -> str:
        self._check_logged_in()
        result = subprocess.run(
            ["lpass", "show", "--field", key, self.entry],
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            raise KeyError(key)
        return result.stdout.strip()

    def set(self, key: str, value: str) -> None:
        self._check_logged_in()
        # lpass edit --non-interactive --notes requires piping data
        subprocess.run(
            ["lpass", "edit", "--non-interactive", f"--field={key}", self.entry],
            input=value,
            capture_output=True,
            text=True,
            check=True,
        )

    def get_many(self, keys: list[str]) -> dict[str, str]:
        self._check_logged_in()
        result = subprocess.run(
            ["lpass", "show", "--json", self.entry],
            capture_output=True,
            text=True,
        )
        if result.returncode == 0:
            try:
                records = json.loads(result.stdout)
                if records:
                    fields = records[0]
                    return {k: fields[k] for k in keys if k in fields}
            except (json.JSONDecodeError, IndexError, KeyError):
                pass
        # fallback: fetch one-by-one
        out: dict[str, str] = {}
        for k in keys:
            try:
                out[k] = self.get(k)
            except KeyError:
                pass
        return out
