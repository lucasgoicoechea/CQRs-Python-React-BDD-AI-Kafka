# Order Journey Projection Specification

## Purpose

Define customer and operator read models.

## Requirements

### Requirement: Project order events

The system MUST project accepted order events into a separate timeline read model and an operator-oriented projection. Reprocessing the same event MUST NOT duplicate timeline entries.

#### Scenario: Show customer timeline

- GIVEN created, paid, and shipped events for an order
- WHEN the customer timeline is queried
- THEN it shows the three milestones in order

#### Scenario: Project a duplicate

- GIVEN an event was already projected
- WHEN the same event is received again
- THEN the projection remains unchanged

### Requirement: Expose operator status

The operator projection MUST expose current status and delayed-order visibility.

#### Scenario: Inspect delayed orders

- GIVEN a projected delayed order
- WHEN the operator view is queried
- THEN the delayed order is identifiable
