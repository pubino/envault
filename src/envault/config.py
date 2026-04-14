"""Pydantic manifest model and YAML loader."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, field_validator

DEFAULT_MANIFEST = "envault.yaml"


class Manifest(BaseModel):
    backend: Literal["lastpass", "keychain"]
    entry: str
    secrets: list[str]
    defaults: dict[str, str] = {}

    @field_validator("secrets")
    @classmethod
    def secrets_not_empty(cls, v: list[str]) -> list[str]:
        if not v:
            raise ValueError("secrets list must not be empty")
        return v


def load_manifest(path: str | Path = DEFAULT_MANIFEST) -> Manifest:
    """Load and validate an envault.yaml manifest."""
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Manifest not found: {p}")
    with p.open() as f:
        data = yaml.safe_load(f)
    return Manifest(**data)
