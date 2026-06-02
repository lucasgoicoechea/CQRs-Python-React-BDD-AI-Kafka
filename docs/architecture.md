# Architecture

The reference keeps business rules inward and infrastructure replaceable. The first deployable shape is a modular monolith because extraction-ready boundaries are more valuable than premature microservices.

## Dependency direction

```mermaid
flowchart TD
  Clients[React web and React Native] --> Inbound[FastAPI and Lambda inbound adapters]
  Inbound --> Application[Application: commands, queries, ports]
  Adapters[PostgreSQL, Kafka, telemetry, AI adapters] --> Application
  Application --> Domain[Domain: aggregate, invariants, events]
  Composition[Composition roots] --> Inbound
  Composition --> Adapters
```

The domain imports only the Python standard library. Frameworks and providers remain at the edge.

## Local event path

```mermaid
sequenceDiagram
  participant API as FastAPI adapter
  participant C as Command handler
  participant DB as PostgreSQL
  participant R as Outbox relay
  participant K as Kafka
  participant P as Projector
  participant Q as Read model

  API->>C: command + correlation_id
  C->>DB: persist aggregate + outbox atomically
  DB-->>C: commit
  R->>DB: fetch pending outbox event
  R->>K: publish event + correlation metadata
  K->>P: deliver event, retries allowed
  P->>Q: upsert idempotent projection
```

The outbox is not decoration. It closes the failure window between committing business state and publishing its event.

The intended contract is **at-least-once** delivery. A production relay must wait for broker acknowledgement and commit the published marker explicitly. Concurrent relay workers should claim rows with leasing or `FOR UPDATE SKIP LOCKED`; consumers must remain idempotent because retries can still duplicate delivery.

## Cloud path

```mermaid
flowchart LR
  Client --> Gateway[API Gateway]
  Gateway --> Lambda[Thin Lambda adapter]
  Lambda --> Core[Same application core]
  Core --> Ports[Replaceable ports]
  Ports --> EventBridge[EventBridge adapter: preferred serverless evaluation]
  Ports -. optional future .-> MSK[MSK consumers]
```

The cloud route is a design sketch, not deployed infrastructure. EventBridge + Lambda is the serverless-oriented path to evaluate first. MSK remains an option if Kafka semantics justify its operational cost.

## Observability boundaries

The current scaffold preserves `correlation_id` on the HTTP command path and outbox envelope. Broker adapters expose seams for `correlation_id` and optional `traceparent`. End-to-end W3C trace propagation, projector telemetry, and runtime proof remain future integration work:

```text
HTTP -> command -> outbox metadata -> broker headers -> projector telemetry
```

Recommended signals:

| Signal | Why it matters |
|---|---|
| Command latency and failure count | Exposes write-path health. |
| Invalid transition count | Surfaces business-rule pressure. |
| Outbox backlog count and oldest age | Detects publication stalls. |
| Relay publish failures and consumer lag | Exposes asynchronous delivery health. |
| Projection duration and duplicate count | Makes eventual consistency reviewable. |

## Scope guard

Optional AI summaries use a port with a deterministic fallback. If AI is unavailable, order handling continues unchanged.
