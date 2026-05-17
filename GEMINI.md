# envault

`envault` is a Python-based CLI tool designed to securely pull secrets from LastPass or the macOS Keychain and inject them into transient `.env` files or directly into shell environments. It's particularly useful for workflows involving Docker Compose or local application development where secrets shouldn't be persisted on disk.

## Project Overview

- **Core Purpose:** Secure secret retrieval and injection for development environments.
- **Main Technologies:**
    - **Language:** Python (>= 3.10)
    - **CLI Framework:** [Click](https://click.palletsprojects.com/)
    - **Data Validation:** [Pydantic v2](https://docs.pydantic.dev/)
    - **Build System:** [Hatchling](https://hatch.pypa.io/)
    - **Backends:** macOS Keychain (via `security` CLI) and LastPass (via `lpass` CLI).
- **Architecture:**
    - `src/envault/cli.py`: Entry point and command definitions.
    - `src/envault/config.py`: Manifest loading and validation using Pydantic.
    - `src/envault/runner.py`: Logic for managing transient `.env` files and executing subprocesses.
    - `src/envault/backends/`: Modular backend implementations for different secret stores.

## Building and Running

### Development Setup

```bash
# Install in editable mode with test dependencies
pip install -e ".[test]"
```

### Key Commands

- **Initialize Manifest:** `envault init` (creates `envault.yaml`)
- **Print Secrets:** `envault env`
- **Execute Command:** `envault exec -- <command>` (injects secrets into environment)
- **Run Docker Compose:** `envault run` (creates a transient `.env` file and runs `docker-compose up`)

### Testing

The project uses `pytest` for testing, along with `ruff` for linting and `mypy` for type checking. These are integrated into the test Docker container.

```bash
# Run all checks (linting, typing, and tests) in Docker
docker-compose -f docker-compose.test.yml up --build --abort-on-container-exit --exit-code-from test

# Run tests only (locally, if dependencies are installed)
pytest
```

## Development Conventions

- **Type Hinting:** The codebase uses type hints extensively (`from __future__ import annotations`). Ensure new code is properly typed.
- **Configuration:** Configuration is managed via a YAML manifest (`envault.yaml`) validated by Pydantic models in `src/envault/config.py`.
- **Error Handling:** Prefer explicit error messages and clean exits using `SystemExit` or Click's exception handling.
- **Testing Style:** Tests are located in the `tests/` directory and use `pytest` fixtures and `unittest.mock` for mocking external dependencies (like subprocesses or backends).
- **Formatting:** The project follows standard Python formatting (inferred as black/ruff compatible).
