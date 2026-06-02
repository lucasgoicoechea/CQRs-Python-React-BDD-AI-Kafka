# Order Journey: CQRS Portfolio Reference

A reviewer-friendly blueprint for an order journey that can grow without starting as a fleet of empty microservices. It documents a Python modular monolith with Clean Architecture, CQRS, a transactional outbox, local Kafka delivery, observability boundaries, a React operator dashboard, a React Native customer app, and a separate AWS serverless path.

> **Portfolio status:** architecture and scaffolding are intentionally reviewable on GitHub. Runtime execution, deployment, and production-readiness claims are deferred.

## Current repository status

This repository is ready to publish as an **architecture-focused portfolio reference**. It contains reviewable source code, tests-as-code, infrastructure references, and design documentation.

- No containers, services, applications, builds, or dependency installations are required to review the project.
- Docker Compose is included as an opt-in local reference; it is **not** evidence of a running environment.
- Static checks cover Python syntax, JSON, YAML, conflict markers, and repository structure.
- Runtime verification remains explicit backlog work: composition roots, PostgreSQL migrations, dependency installation, and test execution.

## Technology stack

| Area | Technologies |
|---|---|
| Backend | Python, FastAPI, CQRS, Clean Architecture |
| Persistence and messaging | PostgreSQL, transactional outbox, Kafka-compatible local broker |
| AWS serverless reference | AWS SAM, API Gateway, Lambda, EventBridge |
| Observability | OpenTelemetry collector reference, `correlation_id`, optional W3C `traceparent` transport |
| Web client | React, TypeScript, Vite |
| Mobile client | React Native, Expo, TypeScript |
| Quality | Pytest examples, Vitest examples, Jest examples, Gherkin BDD scenarios, GitHub Actions |
| Local infrastructure | Docker Compose |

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

The current static implementation represents `correlation_id` and optional `traceparent` transport through HTTP command handling, outbox metadata, Kafka headers, and the consumer boundary. End-to-end OpenTelemetry context binding, projector signals, and runtime behavior are not verified yet.

Planned signals include JSON logs, traces, command latency and failure metrics, outbox backlog age, relay failures, consumer lag, projection duration, and invalid transitions.

## Delivery semantics

The local relay is designed for **at-least-once** delivery: consumers must tolerate duplicate events. The static adapter locks one pending row per transaction with `FOR UPDATE SKIP LOCKED`, waits for broker acknowledgement, and only then commits the published marker. Runtime verification under concurrent workers remains backlog work.

## Repository map

| Topic | Location |
|---|---|
| Project overview | [`README.md`](README.md) |
| Architecture explanation | [`docs/architecture.md`](docs/architecture.md) |
| CQRS explanation | [`docs/cqrs.md`](docs/cqrs.md) |
| Architecture decisions | [`docs/adr/`](docs/adr/) |
| Pure domain model | [`backend/src/order_journey/domain/`](backend/src/order_journey/domain/) |
| Commands, queries, and ports | [`backend/src/order_journey/application/`](backend/src/order_journey/application/) |
| PostgreSQL and transactional outbox | [`backend/src/order_journey/adapters/persistence/`](backend/src/order_journey/adapters/persistence/) |
| Kafka and EventBridge adapters | [`backend/src/order_journey/adapters/messaging/`](backend/src/order_journey/adapters/messaging/) |
| FastAPI and Lambda entrypoints | [`backend/src/order_journey/entrypoints/`](backend/src/order_journey/entrypoints/) |
| React operator dashboard | [`apps/web/`](apps/web/) |
| React Native customer app | [`apps/mobile/`](apps/mobile/) |
| Docker Compose reference | [`infra/compose/compose.yaml`](infra/compose/compose.yaml) |
| AWS SAM reference | [`infra/aws/template.yaml`](infra/aws/template.yaml) |
| OpenTelemetry collector reference | [`infra/observability/`](infra/observability/) |
| BDD scenarios | [`features/`](features/) |
| Static CI workflow | [`.github/workflows/static-quality.yml`](.github/workflows/static-quality.yml) |
| OpenSpec design artifacts | [`openspec/changes/portfolio-order-journey/`](openspec/changes/portfolio-order-journey/) |

See [docs/repository-map.md](docs/repository-map.md) for the dependency direction and a more detailed walkthrough.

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
