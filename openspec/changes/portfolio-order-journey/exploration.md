## Exploration: Portfolio Order Journey

> **Historical planning artifact:** this document records the empty-workspace exploration. Paths and implementation statements below describe the initial proposal, not the current repository state. Use `design.md`, `tasks.md`, and the root documentation for the current static scaffold.

### Current State
The workspace contains only the OpenSpec bootstrap. There is no application code, dependency manifest, test runner, or runtime configuration to inspect. The architecture below is therefore a proposed portfolio shape, not a verified implementation.

The smallest polished vertical slice is one order journey:

1. An operator creates an order from the React dashboard.
2. The command side validates the transition, persists the aggregate, and appends an outbox record in the same transaction.
3. A relay publishes `OrderCreated`, `PaymentApproved`, and `OrderShipped` events to Kafka in the local demo path.
4. A projector updates a separate order-journey read model.
5. The React dashboard and React Native customer app query the read model and show the timeline.
6. OpenTelemetry carries a correlation ID across HTTP, command handling, outbox relay, broker publication, and projection.

AI should remain a small optional adapter: summarize delayed-order incidents from read-model data. The core journey MUST remain demonstrable without an external AI provider or API key.

### Affected Areas
- `apps/api/` — future FastAPI inbound adapter for HTTP commands and queries.
- `apps/worker/` — future outbox relay and read-model projector composition roots.
- `apps/web/` — future React operator dashboard.
- `apps/mobile/` — future React Native customer companion app.
- `services/orders/domain/` — future pure order aggregate, transitions, and domain events.
- `services/orders/application/commands/` — future write use cases; MUST NOT return query-shaped views.
- `services/orders/application/queries/` — future read use cases against a separate read-model port.
- `services/orders/ports/` — future persistence, event publication, telemetry, clock, and AI-summary boundaries.
- `services/orders/adapters/` — future PostgreSQL, Kafka, OpenTelemetry, AI, FastAPI, and AWS Lambda adapters.
- `features/` — future BDD examples for the order journey.
- `infra/` — future Docker Compose and AWS deployment documentation.
- `.github/workflows/` — future static quality, test, and build checks.

### Approaches
1. **Modular monolith with explicit ports and deployable adapters** — Keep one Python domain/application core, separate command and query paths, persist write state plus outbox transactionally, and project a distinct read model. Use Kafka for the local event path and thin Lambda handlers as alternative inbound adapters.
   - Pros: demonstrates CQRS and Clean Architecture without artificial microservices; can grow by extracting workers; easiest shape to explain in GitHub; supports FastAPI locally and API Gateway/Lambda later.
   - Cons: deployment boundaries are documented and adapter-ready rather than independently scaled services on day one; the cloud event route needs an explicit later choice.
   - Effort: Medium

2. **Microservices-first with Kafka and AWS infrastructure implemented immediately** — Split command API, relay, projector, query API, AI summarizer, web, and mobile into independently deployed units.
   - Pros: visually impressive architecture diagram; independent scaling boundaries are explicit.
   - Cons: too much scaffolding for one portfolio slice; increases configuration and operational noise; risks producing many empty services instead of one credible journey.
   - Effort: High

3. **Serverless-first with EventBridge and no Kafka local path** — Use API Gateway, Lambda, and an AWS-native event bus from the start.
   - Pros: coherent AWS deployment model; low operational burden.
   - Cons: fails the portfolio goal of demonstrating Kafka; makes local review harder; hides the transactional-outbox tradeoff instead of teaching it.
   - Effort: Medium

### Recommendation
Choose **Approach 1**. Build a modular monolith with strict boundaries and a single complete order journey.

CQRS MUST be visible in code and documentation:

| Boundary | Write side | Read side |
| --- | --- | --- |
| Entry point | Commands such as `CreateOrder`, `ApprovePayment`, `ShipOrder` | Queries such as `GetOrderJourney`, `ListDelayedOrders` |
| Model | Order aggregate and invariants | Denormalized order-journey projection |
| Persistence port | Aggregate repository plus transactional outbox | Read-model repository |
| Output | Acknowledgement with order ID | DTO shaped for web and mobile views |

Clean Architecture MUST keep the domain and application layers independent from FastAPI, Kafka, Lambda, PostgreSQL, OpenTelemetry, React, and React Native. Framework-specific code belongs in adapters and composition roots.

Kafka and AWS Lambda MUST NOT be presented as interchangeable:

| Path | Recommended purpose | Event route |
| --- | --- | --- |
| Local portfolio demo | Easy reviewer walkthrough and Kafka evidence | PostgreSQL outbox → relay worker → Kafka → projector worker |
| AWS Lambda-ready | Show replaceable runtime adapters without pretending deployment is free | API Gateway → Lambda inbound handler → same application core |
| Future AWS event decision | Choose based on operating constraints | Keep Kafka semantics with Amazon MSK and consumers, or add an EventBridge publisher adapter and Lambda consumers |

The transactional outbox remains the reliability boundary. A future AWS implementation MAY replace the polling relay with a managed integration, but MUST preserve atomic persistence of aggregate changes and pending events.

Keep the first portfolio artifact polished:

- one architecture diagram and one sequence diagram;
- three domain events and three command handlers;
- one timeline query plus one delayed-orders query;
- one operator flow in React;
- one customer timeline flow in React Native;
- BDD examples for happy path, invalid transition, and eventual projection;
- structured logs, traces, correlation IDs, and a minimal metric set;
- Docker Compose documentation for PostgreSQL, Kafka, API, worker, and web;
- CI documentation for formatting, linting, typing, tests, and frontend checks;
- an optional AI incident-summary adapter with a deterministic fallback.

The accepted single-delivery size exception is reasonable for documentation and initial scaffolding, but implementation tasks SHOULD still be grouped into reviewable work units. Quality comes from clear boundaries, not from maximizing file count.

### Risks
- The no-execution constraint means future verification is static until the user explicitly permits dependency installation and test execution.
- A transactional outbox is only credible if aggregate persistence and outbox insertion share one database transaction.
- React Native can inflate scope if it duplicates operator features; it SHOULD remain a customer timeline companion.
- Kafka-to-Lambda integration has multiple valid AWS shapes. The project MUST document the selected production route instead of implying that a local consumer worker automatically becomes serverless.
- AI can look decorative. It SHOULD summarize delayed-order incidents through a port and remain optional.
- A single large delivery may hurt review clarity even with the accepted exception; tasks SHOULD preserve autonomous work-unit boundaries.

### Ready for Proposal
Yes. The proposal should lock the modular-monolith vertical slice, define explicit in-scope and deferred AWS infrastructure, and keep the local Kafka demo path separate from the Lambda-ready adapter story.
