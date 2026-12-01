# Architecture

## Process layout

`kikx/main.py` starts the FastAPI runtime. `kikx/kikx.py` constructs the main
application, mounts static paths, loads route modules, and owns the application
lifecycle.

The main components are:

- `core/`: clients, applications, authentication, configuration, UI management,
  package installation, storage, logging, and shared event/connection state.
- `services/`: filesystem, KV, proxy, OS, microservices, tasker, and system APIs.
- `lib/`: shared utilities, parsers, process helpers, events, storage, and hash
  operations.
- `config/setup.py`: environment-derived storage paths and default configuration.
- `setup.py`: interactive local storage setup.
- `docker-entrypoint.py`: first-start storage initialization and container startup.

## Startup

The storage directory must exist and contain `config/kikx.json`. Configuration
is loaded into Pydantic models before the `Core` and service modules start.

The lifespan starts `Core`, loads enabled services and UI/app configuration, then
closes registered resources during shutdown.

## Runtime identities

A client is an in-memory runtime object associated with a WebSocket and receives
a generated client ID. Opening an app creates an in-memory app runtime object,
assigns an app ID, and serves its files and WebSocket endpoint.

These IDs are runtime capabilities rather than durable database identities.
Restarting the process recreates the client/app state; persistent storage is
separate from runtime identity state.

## Route loading

Top-level route modules in `core/routes/` are discovered dynamically and mounted
under `/public` or `/api` according to their filenames. Service modules create
routers dynamically and are mounted according to their service definitions.

The development-only `/dev` routes are unavailable outside development mode.
