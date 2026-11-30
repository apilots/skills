---
name: talos-api
description: Build and debug integrations with Talos APIs and Rust or TypeScript SDKs. Use for Talos sessions, Turns, Computers, plugins, event streams, files, and app-server clients; verify interfaces against the target Talos version.
license: Apache-2.0
metadata:
  author: Talos contributors
---

# Talos API and SDK Development

This is an independently written Talos integration skill. It replaces the provider-specific API skill; it does not wrap or rename another model provider's API.

## Start with the supported surface

- Product and downloads: https://talos.love
- Hosted client: https://agent.talos.love
- Documentation: https://docs.talos.love/
- Source of truth: https://github.com/apilots/talos

Identify the target Talos revision, deployment endpoint, authentication context, language, and Computer/Worker that owns execution. Inspect the current SDK exports and route contracts before writing examples. Do not invent endpoints or assume source-workspace packages have been published to a package registry.

## SDK ownership

| Surface | Source in the Talos repository | Use |
| --- | --- | --- |
| TypeScript core | `talos-app/ts-sdk/packages/core` | Typed client, DTOs, transport interfaces, event handling |
| Browser HTTP/SSE | `talos-app/ts-sdk/packages/browser` | Browser transport and account-aware requests |
| Desktop app-server | `talos-app/ts-sdk/packages/app-server` | Local stdio and desktop adapters |
| Rust SDK | `talos-rs/apps/sdk` | `GatewayClient`, app-server client, shared protocol types |
| Embedded Rust | `talos-rs/apps/sdk-embedded` | Adapter for an already composed in-process runtime |

The TypeScript packages are workspace packages in the inspected source. Check their manifests before proposing an installation command. Prefer the SDK matching the host transport instead of implementing a second client or bypassing authentication.

## Browser example

In a Talos source workspace that provides `@talos/sdk-browser`:

```typescript
import { createBrowserTalosClient } from "@talos/sdk-browser";

export async function listComputers(baseUrl: string, token: string, userId: string) {
  const client = createBrowserTalosClient({
    baseUrl,
    getToken: () => token,
    getUserId: () => userId,
  });
  return client.computers.list();
}
```

Use the actual configured server URL. The product website is not an API endpoint. Keep tokens out of logs and source files, preserve cancellation, and route Worker-scoped operations through the owning Computer as required by the current SDK.

## Turn lifecycle and correctness

Inspect `StartTurnRequest`, the current `turns` client methods, and timeline event types. Use the declared idempotency key and preserve the distinction between accepted requests, active Turns, waiting for input, and terminal completion. A final text block is not necessarily the terminal lifecycle event. Handle reconnection and recovery through the existing stream and snapshot contracts.

Use typed errors and codes rather than matching public English messages. Keep domain requests consistent across HTTP, stdio, and embedded transports. Do not expose persistence records as public DTOs.

## CLI alternative

For a one-shot task, use `talos exec --model provider:model -- <message>` rather than implementing an SDK client. `--trajectory <new-file>` and `--transcript <new-file>` expose canonical execution data; `--transcript` requires `--trajectory`. The final stdout line carries session, Turn, and status information. Check the installed `talos exec --help` for supported flags and exit codes.

## Verify

Read the relevant sections of `docs/development/API.md`, `docs/architecture/CLIENT_ARCHITECTURE.md`, and the SDK tests at the target revision. Test request serialization, typed errors, cancellation, and the lifecycle the integration uses. Use transport fixtures for deterministic tests; run a real deployment smoke check only when its endpoint and credentials are authorized. Record the tested Talos revision and any unavailable integration check.
