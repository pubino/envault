""".env line formatting with proper quoting."""

from __future__ import annotations

import re

_SAFE = re.compile(r"^[A-Za-z0-9_./:@-]+$")


def env_line(key: str, value: str) -> str:
    """Format a single KEY=VALUE line for a .env file.

    Values containing spaces, quotes, or shell-special characters are
    double-quoted with inner double-quotes and backslashes escaped.
    """
    if not value or not _SAFE.match(value):
        escaped = value.replace("\\", "\\\\").replace('"', '\\"')
        return f'{key}="{escaped}"'
    return f"{key}={value}"
