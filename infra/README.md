# Infrastructure Reference

These files communicate deployment boundaries for portfolio review. They are
reference configuration only: services have not been started, images have not
been pulled, and the AWS template has not been deployed.

## Local path: PostgreSQL outbox and Kafka-compatible broker

`compose/compose.yaml` models PostgreSQL, a Kafka-compatible Redpanda broker,
and an OpenTelemetry Collector. API and worker services remain intentionally
absent until composition roots and Dockerfiles exist. The intended flow is:

```text
API -> PostgreSQL transaction (aggregate + outbox)
    -> relay worker -> Kafka-compatible broker -> projector -> read model
```

The outbox transaction is the reliability boundary. The broker is not called
directly from command handling.

## AWS path: API Gateway, Lambda, and EventBridge

`aws/template.yaml` sketches a separate serverless route:

```text
API Gateway -> command/query Lambda adapters -> shared application core
EventBridge -> projection rule -> future composed projection Lambda adapter
```

The SAM sketch points to backend adapter modules that exist today, but
composition wrappers still need to inject application buses before deployment.
EventBridge is an AWS routing choice; it is NOT a drop-in replacement for the
local Kafka outbox relay. A real AWS deployment still needs persistence,
security, retry, dead-letter, packaging, and telemetry-export decisions.

## Optional future MSK path

Amazon MSK is a valid future option when retaining Kafka semantics in AWS is
worth the operational and cost tradeoff. It is deliberately deferred rather
than presented as equivalent to EventBridge.

## Observability

`observability/otel-collector.yaml` accepts OTLP traces, metrics, and logs. The
service adapters are expected to propagate W3C trace context and
`correlation_id` through HTTP headers, outbox metadata, broker headers, and
projector logs.
