# ADR: Separate Local Kafka and AWS Serverless Event Routes

## Status

Accepted as a reference architecture decision. Runtime validation is deferred.

## Context

The portfolio must show reliable local event handoff and AWS Lambda readiness
without claiming that Kafka, Lambda, and EventBridge solve the same problem.

## Decision

- Local development models a PostgreSQL transactional outbox, relay worker,
  Kafka-compatible broker, and idempotent projector.
- The AWS serverless sketch uses API Gateway, thin Lambda adapters, and
  EventBridge routing on the named `portfolio-order-journey` bus. Published
  events use the `portfolio.orders` source.
- Domain and application layers remain independent of either route.
- Amazon MSK remains an optional future choice when Kafka semantics justify its
  additional operations and cost.

## Consequences

The repository communicates two explicit deployment paths rather than a false
one-to-one migration story. A production AWS design must still choose
persistence, retries, dead-letter handling, security, packaging, and telemetry
export before deployment.

The SAM file points at the backend Lambda adapter modules that exist today, but
it remains a static reference: composition wrappers must inject application
buses before packaging. The EventBridge rule intentionally has no projection
target until a composed projection handler exists.
