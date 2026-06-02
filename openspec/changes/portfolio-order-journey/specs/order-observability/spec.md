# Order Observability Specification

## Purpose

Define trace continuity across asynchronous boundaries.

## Requirements

### Requirement: Propagate correlation context

The system MUST carry a correlation identifier across inbound API, command handling, outbox event, broker message, and projection boundaries. Logs, traces, and metrics SHOULD allow reviewers to follow one order journey.

#### Scenario: Trace an order

- GIVEN an inbound command with correlation context
- WHEN its event reaches the projector
- THEN each boundary retains the same correlation identifier

#### Scenario: Create missing context

- GIVEN an inbound command without correlation context
- WHEN handling begins
- THEN the system creates and propagates a correlation identifier
