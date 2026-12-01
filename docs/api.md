# API Reference

This summary covers stable route families visible in the backend source. Exact
request and response models may evolve; service routes should be treated as
application-facing interfaces.

## Authentication

- `GET /login`: login page.
- `POST /login`: form fields `access` and `ui`; returns a login cookie.
- `GET /logout`: deletes the login cookie and redirects to `/login`.

## Client and app lifecycle

- `POST /open-app`: opens an installed app for a runtime client ID.
- `POST /close-app`: closes a runtime app ID.
- `GET /app/{app_id}/{path}`: serves files for an open app.
- `GET /app-data/{app_id}/{path}`: serves an app data path.
- `GET /ui/{ui_name}/{path}`: serves an installed UI.
- `POST /api/apps/list`: lists installed apps for a known runtime client ID.
- `GET /api/ui-list`: lists installed UIs and the default UI.

## Public route

- `GET /public/app/{name}/{path}`: serves files from an app's public directory.

## Core service route families

The service system dynamically mounts routers. Common families include:

- `/service/fs/*`: virtual filesystem operations.
- `/service/kv/*`: persistent key/value operations.
- `/service/os/*`: host-process operations.
- `/service/proxy/*`: HTTP proxy forwarding.
- `/service/tasker/*`: task and process lifecycle.
- `/service/micro/*`: microservice/process lifecycle.
- `/service/system/*`: KIKX and client/app system operations.

Actual availability depends on app manifest permissions and disabled services.

## Development routes

When development mode is enabled, `/dev` routes provide login generation,
diagnostics, and development helpers. These routes are excluded in production
mode.

## WebSockets

- `/client`: client connection and event stream.
- `/app/{app_id}`: app connection and event stream.

WebSocket state is process-local. Disconnections and process restarts create
new runtime lifecycle behavior; durable application data must use storage APIs.
