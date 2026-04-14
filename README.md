# envault

Pull secrets from LastPass or macOS Keychain into transient `.env` files for Docker Compose or shell injection.

## Install

```bash
pip install .
# or for development
pip install -e ".[test]"
```

## Quick Start

1. Create a manifest:
   ```bash
   envault init
   ```

2. Retrieve secrets:
   ```bash
   envault env              # print KEY=VALUE to stdout
   envault get SECRET_KEY   # single value
   ```

3. Run with secrets:
   ```bash
   envault exec -- python app.py      # inject into env
   envault run                        # transient .env + docker-compose up
   ```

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
