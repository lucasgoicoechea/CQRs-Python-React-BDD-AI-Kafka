# Proposal: Portfolio Order Journey

> **Historical planning artifact:** this proposal captures the original scope decision. Some affected-area paths below were planning placeholders. Use `design.md`, `tasks.md`, and the root documentation for the current static scaffold.

## Intent

Build a polished portfolio reference that shows how one order journey can grow without pretending to be production-ready. The project will make CQRS, Clean Architecture, reliable events, observability, web, mobile, and Lambda readiness easy to review on GitHub.

## Scope

### In Scope
- Modular-monolith Python core with strict command/query separation and distinct write/read models.
- Transactional outbox, local Kafka relay/projector path, and correlation-aware OpenTelemetry boundaries.
- React operator dashboard and React Native customer order timeline.
- Thin AWS Lambda-ready inbound adapters, optional AI incident-summary port with deterministic fallback, BDD examples, diagrams, static quality configuration, and reviewer-focused docs.

### Out of Scope
- Production AWS provisioning, deployed services, runtime validation, dependency installation, or Docker Compose execution.
- Microservice extraction, mobile operator features, push delivery, and a mandatory external AI provider.

## Capabilities

### New Capabilities
- `order-command-processing`: Create orders, approve payments, and ship orders through invariant-preserving commands.
- `order-journey-projection`: Build and query a separate customer/operator timeline read model.
- `reliable-order-events`: Persist pending events transactionally and publish them through a local Kafka path.
- `order-observability`: Propagate correlation context across API, outbox, broker, and projector boundaries.
- `portfolio-clients`: Present operator web and customer mobile flows without duplicating responsibilities.
- `lambda-ready-adapters`: Expose replaceable AWS Lambda inbound adapters without conflating Kafka with serverless.
- `incident-summary`: Summarize delayed orders through an optional AI port and deterministic fallback.

### Modified Capabilities
- None.

## Approach

Use one Python domain/application core with inward dependencies only. Commands mutate aggregates and append outbox records atomically; relay and projector adapters update a denormalized read model. FastAPI and Lambda handlers remain thin inbound adapters. Kafka is the documented local event route; future AWS event routing remains an explicit decision.

## Affected Areas

| Area | Impact | Description |
|---|---|---|
| `services/orders/` | New | Domain, use cases, ports, adapters |
| `apps/` | New | API, worker, web, mobile composition roots |
| `features/`, `infra/`, `.github/` | New | BDD, diagrams, deployment docs, static checks |

## Risks

| Risk | Mitigation |
|---|---|
| Scope inflation | Protect one order journey; defer extraction. |
| Misleading reliability claims | Document atomic outbox as mandatory and runtime proof as deferred. |
| Kafka/Lambda confusion | Keep local and AWS routes explicitly separate. |

## Rollback Plan

Drop optional AI and Lambda adapters first; preserve the core CQRS journey, diagrams, and static docs.

## Dependencies

- No runtime dependency is installed or executed in this phase.

## Success Criteria

- [ ] GitHub review clearly shows command/query boundaries, outbox reliability, and growth path.
- [ ] Web, mobile, observability, local Kafka, and Lambda-ready responsibilities are documented without false runtime claims.
