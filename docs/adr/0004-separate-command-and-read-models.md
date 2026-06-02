# ADR 0004: Separate command and read models

## Status

Accepted

## Decision

Use separate command and query buses, repositories, receipts, and projection DTOs.

## Why

The write side protects invariants. The read side serves screen-oriented views. A shared CRUD service would blur those responsibilities and weaken the portfolio signal.

## Consequences

- Commands do not return timeline DTOs.
- Queries do not mutate aggregate state.
- Eventual consistency and projector idempotency must be explicit.
