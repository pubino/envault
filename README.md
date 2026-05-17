# envault

Pull secrets from LastPass or macOS Keychain into transient `.env` files for Docker Compose or shell injection.

## Install

```bash
pip install .
# or for development
pip install -e ".[test]"
```

## Quick Start

1. **Initialize:** `envault init` (creates an auto-documented `envault.yaml`).
2. **Inject:** `envault exec -- python app.py` (secrets as env vars).
3. **Containerize:** `envault run` (writes transient `.env` and runs `docker-compose up`).

## Daily Workflow

- **Shell Injection:** Use `exec` for one-off commands.
  ```bash
  envault exec -- terraform apply
  ```
- **Transient Files:** Use `run` for tools that require a `.env` file on disk. It cleans up automatically.
  ```bash
  envault run -- ./deploy-script.sh
  ```
- **Manage Secrets:**
  - `envault set KEY VALUE` to store.
  - `envault get KEY` to peek.
  - `envault env` to list all.

## Security Best Practices

- **Avoid Redirection:** Never use `envault env > .env`. This creates a persistent, plain-text secret file on disk, defeating the purpose of the tool. Use `envault run` instead.
- **Strict Mode:** By default, `envault` will exit with an error if any secret defined in your manifest is missing from the backend.
- **Keychain Permissions:** On macOS, the first time you access a secret, the system will prompt for your password. Choose "Always Allow" to let `envault` run seamlessly in the future.

## Manifest (`envault.yaml`)

```yaml
backend: keychain       # or "lastpass"
entry: "myapp"          # Keychain service prefix / LastPass note name
secrets:
  - SECRET_KEY
  - API_TOKEN
defaults:
  DEBUG: "true"
```

## Testing

```bash
pytest -v
# or containerized
docker-compose -f docker-compose.test.yml up --build
```

## License

MIT
