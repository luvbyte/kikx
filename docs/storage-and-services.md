# Storage and Services

## Storage layout

A storage directory is initialized with directories for apps, UI, configuration,
data, virtual home, logs, shared files, and temporary files.

Important paths include:

- `apps/`: installed applications.
- `ui/`: installed UI packages.
- `config/kikx.json`: server configuration.
- `data/app/` and `data/data/`: application and runtime data.
- `home/`: virtual user home areas.
- `share/`: shared files.
- `logs/`: application logs.
- `temp/`: temporary operation files.

`KIKX_VOLUMES` and `KIKXFS` control this root. Setup paths are resolved and
filesystem operations contain user-selected storage names within the volumes
boundary.

## Filesystem service

The filesystem service exposes virtual protocols and browser-facing operations
including list, read, write, move, copy, archive, expose, and trash/restore.
Operations may be permission-gated by app configuration and use contained paths
inside app/user storage areas.

Symlinks and `..` path components must not be assumed to create a safe boundary
without resolved containment checks. Tests cover setup storage selection and
existing configuration preservation.

## KV service

The KV service provides persistent key/value operations inside storage-backed
app namespaces. Values are serialized to disk and operations use locks; external
callers should not assume cross-process replication or distributed consistency.

## Proxy service

The proxy forwards HTTP methods and query parameters to `__proxy_target`. It
removes the internal app/client ID and host headers, follows redirects, and adds
CORS response headers.

The current implementation does not establish an SSRF/private-network allowlist.
It must not be exposed to untrusted users or app permissions without network
policy review.

## OS, tasker, micro, and privileged operations

These services can create processes or microservices and may use app/container
privileges. App manifests declare service and system permissions. Docker runs
with container-specific privilege expectations, and app `sudo` does not escape
container isolation unless the host mount or runtime configuration permits it.

Do not grant `sudo`, process, proxy, or filesystem permissions to untrusted apps.
