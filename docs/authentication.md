# Authentication and Sessions

## Login

A successful `POST /login` verifies the submitted access key against the stored
authentication configuration and creates an in-memory access token. The token is
returned as an HttpOnly, `SameSite=Strict` cookie named `access_token`.

The token includes a generated ID and the selected UI name. Its lifetime is
tracked in process memory: it is consumed by the first `/client` WebSocket
connection that uses it. A process restart loses unconsumed tokens and runtime
clients.

## Client reconnection

If a runtime client ID already exists, the `/client` WebSocket may reconnect it
without consuming a new login token. A reconnect is therefore different from an
initial login and is process-local state.

## App sessions

Opening an app creates an in-memory app runtime and app ID. App file and app
WebSocket routes require the runtime app/client mapping to exist.

The current implementation should be treated as a capability/runtime boundary,
not as a complete cryptographic session system. Runtime identities and headers
must not be exposed to untrusted networks.

## Security expectations

- Use HTTPS when the backend is reachable beyond loopback.
- Use a non-default access key and do not commit it.
- Restrict the container network and persistent volumes.
- Do not rely on CORS alone as authentication.
- Audit host/SDK changes for WebSocket origin and cross-window message validation.

The backend currently has known hardening areas that require compatibility
analysis before automated changes: runtime ID authentication, app WebSocket
origin/source validation, cookie secure flags and expiry, and proxy SSRF controls.
