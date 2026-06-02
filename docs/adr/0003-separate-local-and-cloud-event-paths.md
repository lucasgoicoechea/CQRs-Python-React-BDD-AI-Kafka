# ADR 0003: Separate local and cloud event paths

## Status

Accepted

## Decision

Use PostgreSQL outbox relay to Kafka as the local reference path. Treat EventBridge + Lambda as the serverless-oriented AWS path to evaluate first. Keep MSK optional.

## Why

Lambda is a compute boundary, not a Kafka substitute. Pretending local Kafka and AWS serverless routing are interchangeable would hide real cost and operational tradeoffs.

## Consequences

- Lambda inbound adapters remain thin and reuse the application core.
- AWS event routing requires an explicit deployment decision.
- MSK is appropriate only if Kafka semantics justify its cost and operations.
