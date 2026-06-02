# Design: Portfolio Order Journey

## Technical Approach

Build one modular Python service with strict inward dependencies and two deployable clients. Commands mutate an `Order` aggregate; queries read denormalized journey views. PostgreSQL persists aggregate changes and outbox messages atomically. The local path relays outbox messages through Kafka to a projector. AWS Lambda handlers are separate inbound adapters, not replacements for Kafka.

## Current Monorepo Layout

```text
apps/{web,mobile}/
backend/src/order_journey/{domain,application,adapters,entrypoints}/
backend/tests/{unit,integration}/  features/
infra/{compose,aws,observability}/  docs/adr/  .github/workflows/
```

`domain` imports nothing outside the standard library. `application` imports domain and ports. Adapters import inward layers. React and React Native call HTTP contracts only. Dedicated API and worker composition roots remain backlog work.

## Architecture Decisions

| Decision | Choice | Rejected alternative | Why |
|---|---|---|---|
| Service shape | Modular monolith | Microservices-first | Shows extraction-ready boundaries without empty-service noise. |
| CQRS | Separate `CommandBus` and `QueryBus`; distinct repositories and DTOs | Shared CRUD service | Makes write invariants and read optimization explicit. |
| Reliable publication | Aggregate save and outbox append share one PostgreSQL transaction | Publish from handler | Avoids committed state without a durable event. |
| Cloud readiness | Thin API Gateway/Lambda command and query handlers | Treat Lambda as a Kafka substitute | Runtime adapters are replaceable; event routing is a separate choice. |
| AI | `IncidentSummaryPort` with deterministic fallback | Mandatory provider | Keeps the core demonstrable without credentials. |

## Data Flow

```text
Web command -> FastAPI/Lambda adapter -> CommandBus -> handler -> Order
                                                     |
                                        transaction: aggregate + outbox
                                                     |
Local: relay -> Kafka -> projector -> journey read model <- QueryBus <- Web/Mobile
AWS: API Gateway -> Lambda adapter -> same application core
Future AWS events: choose MSK consumers OR EventBridge adapter explicitly.
```

The static implementation represents transport of `correlation_id` and optional `traceparent` across HTTP headers, outbox metadata, Kafka headers, and the consumer boundary. OpenTelemetry context binding, projector telemetry, and runtime proof remain backlog work. Planned signals include JSON logs and metrics for command duration/failures, outbox backlog age/count, relay publish failures, consumer lag, projection duration, and invalid transitions.

## Interfaces / Contracts

```python
class CommandBus(Protocol):
    def dispatch(self, command: object) -> CommandReceipt: ...

class QueryBus(Protocol):
    def ask(self, query: object) -> object: ...

class UnitOfWork(Protocol):
    orders: OrderRepository
    outbox: OutboxRepository
    def commit(self) -> None: ...
```

Commands: `CreateOrder`, `ApprovePayment`, `ShipOrder`. Events: `OrderCreated`, `PaymentApproved`, `OrderShipped`. Queries: `GetOrderJourney`, `ListDelayedOrders`. Command receipts return identifiers and status only; timeline DTOs come from the query side.

## File Changes

| Area | Create | Purpose |
|---|---|---|
| `backend/src/order_journey/` | Layers above | Pure core, ports, PostgreSQL/Kafka/telemetry/AI adapters, and inbound scaffolds |
| Dedicated API and worker roots | Backlog | Wire FastAPI, relay, projector, and Lambda dependencies |
| `apps/web`, `apps/mobile` | Clients | Operator dashboard; customer-only timeline |
| `infra/`, `docs/adr/` | Ops docs | Compose reference, AWS sketch, diagrams, decisions |
| `features/`, `tests/`, `.github/workflows/` | Quality | BDD, unit/integration/contracts, static CI |

## Testing Strategy

| Layer | Proof |
|---|---|
| Unit | Aggregate transitions; command/query handlers; deterministic summary fallback |
| Integration | Aggregate + outbox atomicity; relay headers; idempotent projection |
| Contract | FastAPI and Lambda adapters produce equivalent application inputs |
| BDD | Happy journey, invalid transition, eventual timeline projection |
| CI | Static Python AST, JSON, YAML, SAM-shape, whitespace, and conflict-marker checks only |

Strict TDD MUST be enabled after test tooling exists. Under the current constraint, verification remains static only.

## Rollout and ADRs

Start with the local modular-monolith path. Keep ADRs for service shape, CQRS split, outbox boundary, AWS event-route decision, telemetry propagation, and optional AI. No migration is required yet.

## Open Questions

- [ ] For a real AWS deployment, select MSK consumers or an EventBridge publishing adapter after cost and operations review.
