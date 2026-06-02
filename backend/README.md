# Order Journey Backend Core

This folder contains the framework-independent CQRS core. It is intentionally a
scaffold: dependencies are declared, but nothing has been installed or executed.

## Dependency direction

```text
adapters -> application -> domain
```

- `domain`: pure aggregate, invariants, and domain events.
- `application`: command handlers, query handlers, DTOs, and replaceable ports.
- future adapters: PostgreSQL/outbox, Kafka relay, FastAPI, Lambda, and telemetry.

Commands mutate the write model and return a small `CommandReceipt`. Queries use
`OrderJourneyReader` and return read DTOs. They never load aggregates. Accepted
transitions append events to an outbox through the same `UnitOfWork` that saves
the aggregate.

Kafka and AWS Lambda remain independent concerns: Kafka is a future local
outbox-relay adapter; Lambda is a future thin inbound adapter to this application
layer. Neither is imported by the core.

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

