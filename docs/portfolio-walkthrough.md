# Portfolio walkthrough

Use this path to explain the project in a short interview review.

## 1. Start with the product split

- The React web dashboard is for operators: commands, projections, delayed orders, and incident summaries.
- The React Native app is for customers: a read-only order timeline without administrative actions.

## 2. Explain the write side

Walk through `CreateOrder`, `ApprovePayment`, and `ShipOrder`. The aggregate rejects invalid transitions, such as shipping an unpaid order.

## 3. Show reliable publication

Explain why aggregate persistence and the pending outbox event share one PostgreSQL transaction. Then follow the local route:

```text
outbox -> relay -> Kafka -> idempotent projector -> read models
```

## 4. Show CQRS honestly

Commands return receipts. Queries read denormalized customer and operator projections. The mobile timeline never rebuilds state by calling the command side.

## 5. Explain the observability seam honestly

Show the scaffolded `correlation_id` path through HTTP, command handling, and outbox metadata. Then point out the broker-header seams for `correlation_id` and optional `traceparent`. End-to-end W3C tracing and projector telemetry still require an integration pass. Discuss backlog age, consumer lag, and invalid-transition metrics as planned signals.

## 6. Explain cloud readiness without overselling it

Lambda handlers are thin inbound adapters around the same application core. EventBridge + Lambda is the serverless-oriented AWS path to evaluate first. Local Kafka and AWS serverless routing are separate choices. MSK stays optional.

## 7. State the proof boundary

This repository is a GitHub-visible reference under construction. Documentation and static structure can be reviewed now. Runtime behavior, deployments, and production-readiness claims require later execution and verification.

The relay design targets at-least-once delivery. Production hardening still needs broker acknowledgement before marking publication, an explicit marker commit, and a concurrent-worker strategy such as row leasing or `FOR UPDATE SKIP LOCKED`.

## Screenshot checklist

When runtime verification is allowed:

- [ ] Capture the operator order list and permitted actions.
- [ ] Capture the customer timeline without operator controls.
- [ ] Record a short happy-path GIF.
- [ ] Add alt text and note the verified commit hash.
