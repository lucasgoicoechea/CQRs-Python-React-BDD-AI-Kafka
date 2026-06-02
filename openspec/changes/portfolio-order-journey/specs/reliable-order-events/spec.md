# Reliable Order Events Specification

## Purpose

Define reliable event handoff expectations.

## Requirements

### Requirement: Persist aggregate and outbox atomically

The system MUST persist an accepted order transition and its pending outbox event as one atomic outcome. It MUST NOT expose a successful command if only one side is persisted.

#### Scenario: Commit an accepted command

- GIVEN a valid order command
- WHEN persistence succeeds
- THEN the aggregate change and pending event are both stored

#### Scenario: Roll back partial persistence

- GIVEN outbox persistence cannot complete
- WHEN a valid command is handled
- THEN neither aggregate change nor pending event is committed

### Requirement: Publish pending events

The local event path MUST publish pending outbox events toward Kafka and SHOULD tolerate retry without duplicate business effects.

#### Scenario: Retry publication

- GIVEN a pending event remains unpublished after a failure
- WHEN publication is retried
- THEN consumers can handle the delivery without duplicate business effects
