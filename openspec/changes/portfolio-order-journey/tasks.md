# Tasks: Portfolio Order Journey

## Review Workload Forecast

| Field | Value |
|---|---|
| Estimated changed lines | 2,500-4,000 |
| 400-line budget risk | High |
| Chained PRs recommended | Yes |
| Suggested split | Six disjoint ownership slices; single-delivery `size:exception` accepted |
| Delivery strategy | exception-ok |
| Chain strategy | size-exception |

Decision needed before apply: No
Chained PRs recommended: Yes
Chain strategy: size-exception
400-line budget risk: High

### Parallel Ownership Slices

| Slice | Ownership | Depends on |
|---|---|---|
| A | `backend/src/order_journey/domain`, `application`, unit tests | none |
| B | `backend/src/order_journey/adapters`, `entrypoints`, integration tests | A contracts |
| C | `apps/web` | API contracts |
| D | `apps/mobile` | query contract |
| E | `infra`, `docs`, `README.md` | architecture decisions |
| F | `features`, `.github`, root tooling | declared contracts |

## Phase 1: Static Quality Foundation

- [x] 1.1 [F] Add root Python, web, mobile, Markdown, and YAML static-quality configuration; document commands without installing dependencies.
- [x] 1.2 [F] Add CI workflows for static checks only; clearly label runtime verification as deferred.

## Phase 2: CQRS Core and Tests-as-Code

- [x] 2.1 [A] Scaffold pure `Order` aggregate, transitions, events, command/query DTOs, buses, repositories, `UnitOfWork`, and telemetry ports. Static review only.
- [x] 2.2 [A] Add unit-test examples for valid journey, unpaid shipment rejection, query separation, and deterministic incident fallback. Execution deferred.

## Phase 3: Replaceable Adapters

- [x] 3.1 [B] Scaffold PostgreSQL repository/outbox transaction sketches, idempotent projector, Kafka relay, and correlation metadata seams. Runtime reconciliation deferred.
- [x] 3.2 [B] Add thin FastAPI and Lambda adapter sketches plus contract-test examples. Composition roots and runtime parity remain deferred.
- [x] 3.3 [B] Add optional AI provider adapter with deterministic fallback; keep order processing independent. Static review only.

## Phase 4: Portfolio Clients

- [x] 4.1 [C] Add React operator dashboard scaffold for commands, projections, delayed orders, and incident summary.
- [x] 4.2 [D] Add React Native customer scaffold for read-only order timeline without operator controls.

## Phase 5: Infrastructure and Reviewer Proof

- [x] 5.1 [E] Add local Compose reference for PostgreSQL, Kafka, API, and worker; do not execute it.
- [x] 5.2 [E] Add AWS sketch and ADR: EventBridge + Lambda is the serverless path; Kafka outbox relay is local; MSK remains optional future work.
- [x] 5.3 [F] Add BDD features for happy journey, invalid shipment, eventual projection, retry idempotency, and trace continuity.
- [x] 5.4 [E] Add README, Mermaid diagrams, validation matrix, deferred-runtime disclaimer, and reviewer walkthrough.

## Runtime Verification Backlog

- [ ] Reconcile backend core and adapter contracts.
- [ ] Add dedicated API and worker composition roots.
- [ ] Await broker acknowledgement and explicitly commit the outbox published marker.
- [ ] Add concurrent-relay row leasing or `FOR UPDATE SKIP LOCKED`.
- [ ] Complete W3C trace propagation and projector telemetry.
- [ ] Align frontend and backend HTTP contracts.
- [ ] Install dependencies and execute unit, integration, BDD, client, and infrastructure validation.
