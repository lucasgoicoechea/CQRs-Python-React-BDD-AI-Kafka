# Architecture decision records

| ADR | Decision |
|---|---|
| [0001](0001-use-a-modular-monolith.md) | Start with a modular monolith. |
| [0002](0002-use-a-transactional-outbox.md) | Persist aggregate changes and outbox events atomically. |
| [0003](0003-separate-local-and-cloud-event-paths.md) | Keep local Kafka and AWS serverless paths explicit. |
| [0004](0004-separate-command-and-read-models.md) | Use distinct command and read models. |
