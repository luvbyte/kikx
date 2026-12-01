# Docker and Deployment

## Compose startup

```bash
export KIKX_ACCESS_KEY='replace-with-a-key'
docker compose up --build
```

The Compose file publishes port `1303` and mounts a named `kikx-data` volume.
The container sets:

- `KIKX_VOLUMES=/data`
- `KIKXFS=kikxfs`
- `KIKX_ACCESS_KEY` from Compose environment
- `KIKX_USERNAME=kikx` unless overridden

## First initialization

The entrypoint verifies or creates the storage directory and creates
`/data/kikxfs/config/kikx.json` if absent. It requires `KIKX_ACCESS_KEY` and a
non-empty `KIKX_USERNAME` for first initialization.

Existing configuration is preserved. Later container starts do not overwrite the
stored access key or username.

## Runtime ownership

The entrypoint walks storage and attempts to make files accessible to the
container's `nobody:nogroup` user after setup. The container entrypoint uses
Python under a root/default ownership context; host bind mounts or alternate
base images may require additional UID/GID work.

## Deployment boundaries

- Do not publish the backend directly to the public internet without an HTTPS
  reverse proxy and network allowlists.
- Keep the Docker socket, host filesystem, and privileged mounts out of the
  container unless explicitly required.
- Back up the named volume through normal Docker/host backup mechanisms.
- Test upgrades against a copy of storage before mutating a real persistent
  volume.
