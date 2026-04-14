"""Secret backend protocol and factory."""

from __future__ import annotations

from typing import Protocol, runtime_checkable


@runtime_checkable
class SecretBackend(Protocol):
    """Interface every secret backend must implement."""

    def get(self, key: str) -> str:
        """Retrieve a single secret. Raises KeyError if not found."""
        ...

    def set(self, key: str, value: str) -> None:
        """Store a single secret."""
        ...

    def get_many(self, keys: list[str]) -> dict[str, str]:
        """Retrieve multiple secrets at once."""
        ...


def create_backend(name: str, entry: str) -> SecretBackend:
    """Instantiate a backend by name."""
    if name == "lastpass":
        from envault.backends.lastpass import LastPassBackend

        return LastPassBackend(entry=entry)
    if name == "keychain":
        from envault.backends.keychain import KeychainBackend

        return KeychainBackend(entry=entry)
    raise ValueError(f"Unknown backend: {name!r}")
