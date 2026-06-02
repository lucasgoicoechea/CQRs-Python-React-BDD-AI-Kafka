# Lambda-ready Adapters Specification

## Purpose

Define replaceable AWS Lambda inbound boundaries.

## Requirements

### Requirement: Keep Lambda adapters thin

Lambda-ready adapters MUST translate inbound requests into existing application commands or queries. They MUST NOT contain domain rules or imply that Lambda replaces the local Kafka route.

#### Scenario: Invoke a Lambda-ready command adapter

- GIVEN a valid Lambda-style request
- WHEN the adapter receives it
- THEN it delegates to the same application boundary used by other inbound adapters

#### Scenario: Review event-routing claims

- GIVEN local Kafka and future AWS routing are documented
- WHEN a reviewer compares them
- THEN each route is described separately without claiming interchangeability
