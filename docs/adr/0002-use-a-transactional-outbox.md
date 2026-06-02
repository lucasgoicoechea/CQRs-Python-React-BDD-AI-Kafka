# ADR 0002: Use a transactional outbox

## Status

Accepted

## Decision

Persist each accepted aggregate transition and its pending outbox event in one PostgreSQL transaction.

## Why

Publishing directly from a command handler creates a failure window: state may commit while event publication is lost. A durable outbox allows retry.

## Consequences

- The relay publishes pending messages asynchronously.
- Delivery is at least once: consumers must tolerate duplicate delivery.
- Production hardening must wait for broker acknowledgement before committing the published marker.
- Concurrent relays should use row leasing or `FOR UPDATE SKIP LOCKED`.
- Runtime proof requires integration tests for atomic rollback and idempotent projection.
