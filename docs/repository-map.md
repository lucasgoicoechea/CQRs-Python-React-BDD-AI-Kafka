# Repository map

This is the current monorepo shape. Runtime execution is intentionally deferred.

```text
apps/
  web/                 React operator dashboard
  mobile/              React Native customer timeline
backend/
  src/order_journey/
    domain/             Pure aggregate, invariants, and domain events
    application/        Commands, queries, handlers, DTOs, buses, and ports
    adapters/           PostgreSQL, messaging, telemetry, and AI edges
    entrypoints/        FastAPI and Lambda adapter sketches
  tests/                Unit and integration-test examples
features/              BDD business scenarios
infra/
  compose/             Local PostgreSQL and Kafka reference
  aws/                 Serverless-oriented deployment sketch
docs/
  adr/                 Architecture decision records
openspec/              Visible SDD proposal, design, specs, and tasks
```

## Planned composition roots

Dedicated API and worker composition roots do not exist yet. They remain future integration work before runtime claims are valid.

## Import rule

Dependencies point inward:

```text
composition roots -> adapters -> application -> domain
```

Clients call HTTP contracts only. Domain and application code must not import FastAPI, Kafka, Lambda, React, React Native, or persistence libraries.
