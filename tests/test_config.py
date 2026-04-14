"""Tests for envault.config."""

from __future__ import annotations

import textwrap
from pathlib import Path

import pytest

from envault.config import Manifest, load_manifest


def test_load_valid(manifest_path: Path) -> None:
    cfg = load_manifest(manifest_path)
    assert cfg.backend == "keychain"
    assert cfg.entry == "myapp"
    assert cfg.secrets == ["SECRET_KEY", "API_TOKEN"]
    assert cfg.defaults == {"DEBUG": "true"}


def test_missing_fields(tmp_path: Path) -> None:
    p = tmp_path / "envault.yaml"
    p.write_text("backend: keychain\n")
    with pytest.raises(Exception):
        load_manifest(p)


def test_bad_backend(tmp_path: Path) -> None:
    p = tmp_path / "envault.yaml"
    p.write_text(
        textwrap.dedent("""\
            backend: vault
            entry: x
            secrets:
              - A
        """)
    )
    with pytest.raises(Exception):
        load_manifest(p)


def test_empty_secrets(tmp_path: Path) -> None:
    p = tmp_path / "envault.yaml"
    p.write_text(
        textwrap.dedent("""\
            backend: keychain
            entry: x
            secrets: []
        """)
    )
    with pytest.raises(Exception):
        load_manifest(p)


def test_optional_defaults(tmp_path: Path) -> None:
    p = tmp_path / "envault.yaml"
    p.write_text(
        textwrap.dedent("""\
            backend: keychain
            entry: x
            secrets:
              - A
        """)
    )
    cfg = load_manifest(p)
    assert cfg.defaults == {}


def test_missing_file() -> None:
    with pytest.raises(FileNotFoundError):
        load_manifest("/nonexistent/envault.yaml")
