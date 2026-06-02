# Order Journey: CQRS Portfolio Reference

A reviewer-friendly blueprint for an order journey that can grow without starting as a fleet of empty microservices. It documents a Python modular monolith with Clean Architecture, CQRS, a transactional outbox, local Kafka delivery, observability boundaries, a React operator dashboard, a React Native customer app, and a separate AWS serverless path.

> **Portfolio status:** architecture and scaffolding are intentionally reviewable on GitHub. Runtime execution, deployment, and production-readiness claims are deferred.

## What to review first

1. Follow the [architecture diagram](docs/architecture.md).
2. Inspect the [CQRS boundary](docs/cqrs.md): commands mutate orders; queries read projections.
3. Read the four short [ADRs](docs/adr/) for the tradeoffs.
4. Use the [portfolio walkthrough](docs/portfolio-walkthrough.md) as an interview guide.

## Product surfaces

| Surface | Audience | Responsibility |
|---|---|---|
| React web dashboard | Operators | Create orders, approve payments, ship orders, inspect projections, delayed orders, and incident summaries. |
| React Native app | Customers | View a read-only order status and timeline. It intentionally has no administrative controls. |
| Python application core | Both clients | Preserve order invariants and keep command and query boundaries explicit. |

## Architecture at a glance

```mermaid
flowchart LR
  Web[React operator dashboard] --> API[FastAPI inbound adapter]
  Mobile[React Native customer app] --> API
  Gateway[API Gateway] --> Lambda[AWS Lambda inbound adapter]
  API --> CB[CommandBus]
  Lambda --> CB
  API --> QB[QueryBus]
  Lambda --> QB
  CB --> Domain[Order aggregate]
  Domain --> Tx[(PostgreSQL transaction)]
  Tx --> WM[(Write model)]
  Tx --> Outbox[(Outbox)]
  Outbox --> Relay[Local relay]
  Relay --> Kafka[Kafka]
  Kafka --> Projector[Idempotent projector]
  Projector --> RM[(Read models)]
  QB --> RM
```

The local Kafka route and AWS serverless route are deliberately separate. Lambda is an inbound adapter, not a Kafka replacement. See [ADR 0003](docs/adr/0003-separate-local-and-cloud-event-paths.md).

## Order journey

```text
CreateOrder -> OrderCreated -> ApprovePayment -> PaymentApproved -> ShipOrder -> OrderShipped
```

Accepted commands update the aggregate and append an outbox message in the same PostgreSQL transaction. The projector builds customer and operator views asynchronously and tolerates duplicate event delivery.

## Observability

The current scaffold propagates `correlation_id` through HTTP command handling and outbox metadata. Broker adapters include header seams for `correlation_id` and optional `traceparent`, but end-to-end W3C trace propagation and projector telemetry are not runtime-verified yet.

Planned signals include JSON logs, traces, command latency and failure metrics, outbox backlog age, relay failures, consumer lag, projection duration, and invalid transitions.

## Delivery semantics

The local relay is designed for **at-least-once** delivery: consumers must tolerate duplicate events. The current adapter sketch still requires a runtime integration pass to await broker acknowledgement and commit the published marker explicitly. For concurrent relays, evaluate row leasing or `FOR UPDATE SKIP LOCKED`.

## Repository map

See [docs/repository-map.md](docs/repository-map.md) for the intended structure and dependency direction.

## Commands

These commands are documented for future contributors. **They have not been executed or runtime-verified in this repository.**

```bash
make help
make lint
make test
make static-check
make compose-up
```

`make compose-up` is intentionally opt-in. Do not interpret the presence of a command or Compose reference as proof of a running system.

## Quality proof

| Area | Intended proof | Current status |
|---|---|---|
| Domain invariants | Unit-test examples for valid and invalid transitions | Scaffolded; not executed |
| Outbox atomicity | PostgreSQL integration-test example | Scaffolded; runtime verification deferred |
| Projection idempotency | Duplicate-delivery integration-test example | Scaffolded; runtime verification deferred |
| Adapter parity | FastAPI/Lambda contract examples | Scaffolded; composition and runtime verification deferred |
| Business behavior | BDD scenarios | Scaffolded; step definitions and execution deferred |
| Documentation | Markdown structure and whitespace checks | Available statically |

## Screenshots and demo media

When the UI is runnable, add:

- `docs/assets/operator-dashboard.png`
- `docs/assets/customer-timeline.png`
- `docs/assets/order-journey.gif`

Capture one happy-path order and one delayed-order summary. Keep images small and add meaningful alt text; do not commit mock screenshots that imply runtime verification.

## Growth path

Start with one modular monolith. Extract services only when independent scaling, ownership, or deployment pressure justifies the operational cost. For AWS, evaluate EventBridge + Lambda first; retain MSK as an explicit future option when Kafka semantics are genuinely required.

## Documentation

- [Architecture](docs/architecture.md)
- [CQRS explained](docs/cqrs.md)
- [Repository map](docs/repository-map.md)
- [Portfolio walkthrough](docs/portfolio-walkthrough.md)
- [Architecture decision records](docs/adr/)

## License

[MIT](LICENSE)
