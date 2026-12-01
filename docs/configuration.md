# Configuration

## Environment variables

| Variable | Default | Purpose |
|---|---|---|
| `KIKX_VOLUMES` | `<repository parent>/volumes` | Base directory containing the named storage directory |
| `KIKXFS` | `kikxfs` | Storage directory name below `KIKX_VOLUMES` |
| `KIKX_ACCESS_KEY` | none | Initial access key for Docker/entrypoint setup |
| `KIKX_USERNAME` | `kikx` | Initial username for Docker/entrypoint setup |

`KIKX_ACCESS_KEY` is required for Docker initialization when
`config/kikx.json` does not already exist. `KIKX_USERNAME` must not be empty.

## Persistent configuration

The storage config file is:

```text
<storage>/config/kikx.json
```

It includes server, authentication, user, and disabled-services sections.
Pydantic models validate values before configuration is accepted.

The Docker entrypoint creates this file once. It does not replace an existing
file; subsequent environment changes do not migrate or rewrite the stored
access key or username.

## Server settings

The default server configuration binds to `0.0.0.0:1303`, uses error-level logs,
disables access logging, and allows a 3-second graceful shutdown timeout.

Server host, port, logging, access logging, and timeout values are stored in
`config/kikx.json` and some take effect only after restart.

## Development versus production

Development mode enables `/dev` routes and permits the wildcard CORS origin.
Production mode disables API documentation and `/dev` routes and restricts the
CORS origin to `null` in the current implementation.

A network deployment should use an HTTPS reverse proxy, a non-default access
key, and restricted container/filesystem exposure. The backend does not by itself
provide a complete multi-tenant security boundary.
