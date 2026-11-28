# AG-UI evaluation (2026-11-28)

Decision: adopt interaction patterns, defer optional AG-UI protocol adapter until AI-integrated UI work. Not required for inventory core.

Source: https://github.com/ag-ui-protocol/ag-ui and https://docs.ag-ui.com/spec/1.0
AG-UI 1.0 is a stable event protocol between agentic backends and user-facing applications. Its scope differs from MCP (tools/data) and REST (service operations). It carries run lifecycle, tool calls, state events and interrupts. MIT-licensed upstream; preserve notices if code is reused.

## Relevance
- High: typed job events for scan/hash/download/update/consolidation, progress, cancellation, failure and recovery.
- High: agent tool activity history, user review of proposals and explicit approvals.
- Medium: shared state and agent steering in embedded TWS application UI.
- Low initially: generative UI, multi-agent orchestration and agent framework dependencies.

## Layering
- REST remains the canonical service API.
- MCP supplies read-only AI discovery/inspection/planning at first, with separately gated mutations later.
- Internal typed operation events feed existing UI and future AG-UI bridge.
- AG-UI adapter is optional: bridges agent runs and UI events; does not own files, authorization, transactions or source-of-truth state.
- Human approval is validated by the service against an immutable plan and scoped authorization. Never accept an agent-generated approval event as user consent.

## Security and compatibility
The AG-UI specification says producers' content and tool arguments are untrusted. Our backend validates all action inputs, never renders streamed markup as executable content, and audits agent-requested mutations. Local agent endpoint is not a remote-access permission.

## Implementation guidance
Define neutral `OperationEvent` DTOs in Slice 1: job ID, sequence, timestamp, operation, phase, status, completed/total (optional), current item, message, error, state revision. Prefer server-sent events for UI consumption with persisted jobs for resume after restart. Version these independently of AG-UI; bridge later using its official SDK and conformance tests. Do not invent a partially conforming AG-UI endpoint.

## Acceptance
Core operations function with no AG-UI package installed. When enabled later, a client can render progress, request review, and recover after disconnect without bypassing service authorization.
