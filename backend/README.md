# Order Journey Backend Core

This folder contains the framework-independent CQRS core. It is intentionally a
scaffold: dependencies are declared, but nothing has been installed or executed.

## Dependency direction

```text
adapters -> application -> domain
```

- `domain`: pure aggregate, invariants, and domain events.
- `application`: command handlers, query handlers, DTOs, and replaceable ports.
- `adapters`: PostgreSQL/outbox, Kafka relay, EventBridge, telemetry, and AI seams.
- `entrypoints`: FastAPI and Lambda adapter scaffolds.

Commands mutate the write model and return a small `CommandReceipt`. Queries use
`OrderJourneyReader` and return read DTOs. They never load aggregates. Accepted
transitions append events to an outbox through the same `UnitOfWork` that saves
the aggregate.

Kafka and AWS Lambda remain independent concerns: Kafka is represented as the
local outbox-relay adapter; Lambda is represented as a thin inbound adapter to
this application layer. Neither is imported by the core. Composition roots,
migrations, and runtime proof remain intentionally deferred.

## Deferred verification

The source examples under `tests/unit` document expected behavior. Per the
portfolio bootstrap constraint, dependencies have not been installed and tests
have not been run yet.

When runtime verification is enabled:

```bash
python -m pytest
ruff check .
mypy
```
