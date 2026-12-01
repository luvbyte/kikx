# KIKX Backend

KIKX is a local application runtime with a FastAPI backend, virtual filesystem,
service APIs, and WebSocket lifecycle management for browser applications.

> KIKX is under active development. Preserve compatibility when integrating
> with the SDK and MUI repositories; backend behavior is not yet stable.

![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)

## Requirements

- Python 3.12 or newer
- `make` for the repository convenience commands
- Docker with Compose for the container workflow

## Local setup

```bash
git clone https://github.com/luvbyte/kikx.git
cd kikx
make setup
make run
```

`make setup` creates `venv/` and initializes storage. The server defaults to
`http://0.0.0.0:1303`.

For development, create the environment and install development dependencies:

```bash
make venv
venv/bin/python3 -m pip install -r requirements.txt -r requirements-dev.txt
cd kikx
../venv/bin/python3 -m uvicorn kikx:kikx_app --reload --host 0.0.0.0 --port 1303
```

## Storage

The default storage root is `volumes/` for local development. It contains the
installed apps, UI assets, configuration, data, logs, and virtual home areas.

- `KIKX_VOLUMES` selects the storage root.
- `KIKXFS` selects the storage directory name below that root.
- Docker sets `KIKX_VOLUMES=/data` and `KIKXFS=kikxfs`.

Docker startup initializes `config/kikx.json` only when it does not exist:

```bash
export KIKX_ACCESS_KEY='replace-with-a-password'
export KIKX_USERNAME='kikx'
docker compose up --build
```

Changing `KIKX_ACCESS_KEY` after initialization does not overwrite an existing
configuration. Keep access keys out of source control and shell history where
possible.

## Development commands

```bash
make test             # complete pytest suite
make coverage         # pytest with terminal coverage report
make lint             # ruff check
make format-check     # formatting check
make format           # apply Ruff formatting
```

Direct equivalents are:

```bash
venv/bin/python3 -m pytest
venv/bin/python3 -m ruff check .
venv/bin/python3 -m ruff format --check .
```

## Documentation

- [Architecture](docs/architecture.md)
- [Configuration](docs/configuration.md)
- [API reference](docs/api.md)
- [Authentication and sessions](docs/authentication.md)
- [Storage and services](docs/storage-and-services.md)
- [Docker and deployment](docs/docker.md)
- [Testing and contribution](docs/testing.md)
- [Python source inventory](docs/reference/python-files.md)

## Related repositories

- [KIKX-DOCS](https://github.com/luvbyte/kikx-docs)
- [KIKX-APP-SDK](https://github.com/luvbyte/kikx-sdk)
- [KIKX-MUI](https://github.com/luvbyte/kikx-mui)

## License

Apache License 2.0. See [LICENCE](LICENCE).
