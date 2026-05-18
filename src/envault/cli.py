"""Click CLI for envault."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

import click
import yaml

from envault import __version__
from envault.backends import create_backend
from envault.config import DEFAULT_MANIFEST, load_manifest
from envault.fmt import env_line
from envault.runner import TransientEnv


CONTEXT_SETTINGS = {"help_option_names": ["-h", "--help"]}

@click.group(context_settings=CONTEXT_SETTINGS)
@click.version_option(__version__, prog_name="envault")
def cli() -> None:
    """Pull secrets from LastPass or macOS Keychain into .env files."""


@cli.command()
@click.option("-f", "--file", "manifest", default=DEFAULT_MANIFEST, help="Manifest path.")
def init(manifest: str) -> None:
    """Interactively scaffold an envault.yaml manifest."""
    backend = click.prompt("Backend", type=click.Choice(["lastpass", "keychain"]))
    entry = click.prompt("Entry / service prefix")
    raw = click.prompt("Secret names (comma-separated)")
    secrets = [s.strip() for s in raw.split(",") if s.strip()]
    data: dict = {"backend": backend, "entry": entry, "secrets": secrets}
    defaults_raw = click.prompt("Defaults as KEY=VAL,... (blank to skip)", default="")
    if defaults_raw.strip():
        defaults: dict[str, str] = {}
        for pair in defaults_raw.split(","):
            k, _, v = pair.partition("=")
            defaults[k.strip()] = v.strip()
        data["defaults"] = defaults

    header = "# envault manifest: https://github.com/pubino/envault\n"
    content = header + yaml.dump(data, sort_keys=False)
    Path(manifest).write_text(content)
    click.echo(f"Wrote {manifest}")


def _get_merged_secrets(manifest: str) -> dict[str, str]:
    """Load manifest and fetch all secrets from backend merged with defaults.

    Raises SystemExit if any requested secrets are missing.
    """
    cfg = load_manifest(manifest)
    backend = create_backend(cfg.backend, cfg.entry)
    secrets = backend.get_many(cfg.secrets)

    missing = [k for k in cfg.secrets if k not in secrets]
    if missing:
        click.echo(f"Error: Missing secrets in backend: {', '.join(missing)}", err=True)
        raise SystemExit(1)

    return {**cfg.defaults, **secrets}


@cli.command(name="env")
@click.option("-f", "--file", "manifest", default=DEFAULT_MANIFEST, help="Manifest path.")
def env_cmd(manifest: str) -> None:
    """Print KEY=VALUE lines to stdout."""
    merged = _get_merged_secrets(manifest)
    for k, v in merged.items():
        click.echo(env_line(k, v))


@cli.command()
@click.option("-f", "--file", "manifest", default=DEFAULT_MANIFEST, help="Manifest path.")
@click.argument("key")
def get(manifest: str, key: str) -> None:
    """Retrieve a single secret."""
    cfg = load_manifest(manifest)
    backend = create_backend(cfg.backend, cfg.entry)
    try:
        value = backend.get(key)
    except KeyError:
        click.echo(f"Secret not found: {key}", err=True)
        raise SystemExit(1)
    click.echo(value)


@cli.command(name="set")
@click.option("-f", "--file", "manifest", default=DEFAULT_MANIFEST, help="Manifest path.")
@click.argument("key")
@click.argument("value")
def set_cmd(manifest: str, key: str, value: str) -> None:
    """Store a secret in the configured backend."""
    cfg = load_manifest(manifest)
    backend = create_backend(cfg.backend, cfg.entry)
    backend.set(key, value)
    click.echo(f"Stored {key}")


@cli.command(context_settings={"ignore_unknown_options": True})
@click.option("-f", "--file", "manifest", default=DEFAULT_MANIFEST, help="Manifest path.")
@click.argument("command", nargs=-1, type=click.UNPROCESSED)
def exec(manifest: str, command: tuple[str, ...]) -> None:
    """Run a command with secrets injected as env vars."""
    if not command:
        click.echo("Usage: envault exec -- <command>", err=True)
        raise SystemExit(1)
    merged = _get_merged_secrets(manifest)
    env = {**os.environ, **merged}
    result = subprocess.run(list(command), env=env)
    raise SystemExit(result.returncode)


@cli.command(context_settings={"ignore_unknown_options": True})
@click.option("-f", "--file", "manifest", default=DEFAULT_MANIFEST, help="Manifest path.")
@click.option("--env-file", default=".env", help="Transient .env file path.")
@click.argument("command", nargs=-1, type=click.UNPROCESSED)
def run(manifest: str, env_file: str, command: tuple[str, ...]) -> None:
    """Write transient .env, run a command (e.g. docker-compose), cleanup on exit."""
    merged = _get_merged_secrets(manifest)
    run_args = list(command) if command else ["docker", "compose", "up"]

    with TransientEnv(merged, path=env_file):
        result = subprocess.run(run_args)
    raise SystemExit(result.returncode)
