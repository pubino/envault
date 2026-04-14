"""Shared test fixtures."""

from __future__ import annotations

import textwrap
from pathlib import Path

import pytest


@pytest.fixture()
def manifest_path(tmp_path: Path) -> Path:
    """Write a minimal envault.yaml and return its path."""
    p = tmp_path / "envault.yaml"
    p.write_text(
        textwrap.dedent("""\
            backend: keychain
            entry: myapp
            secrets:
              - SECRET_KEY
              - API_TOKEN
            defaults:
              DEBUG: "true"
        """)
    )
    return p


@pytest.fixture()
def lastpass_manifest_path(tmp_path: Path) -> Path:
    p = tmp_path / "envault.yaml"
    p.write_text(
        textwrap.dedent("""\
            backend: lastpass
            entry: grad-reports
            secrets:
              - SECRET_KEY
              - AZURE_CLIENT_SECRET
        """)
    )
    return p
