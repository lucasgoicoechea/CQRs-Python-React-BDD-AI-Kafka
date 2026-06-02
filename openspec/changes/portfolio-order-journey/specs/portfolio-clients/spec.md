# Portfolio Clients Specification

## Purpose

Define distinct web and mobile responsibilities.

## Requirements

### Requirement: Separate client responsibilities

The React web client MUST present operator workflows, including command actions, projections, and incident visibility. The React Native client MUST present a customer order timeline and MUST NOT duplicate administrative actions.

#### Scenario: Operator reviews orders

- GIVEN projected orders exist
- WHEN an operator opens the web client
- THEN operational status and permitted actions are visible

#### Scenario: Customer reviews a journey

- GIVEN a projected customer timeline exists
- WHEN a customer opens the mobile view
- THEN milestones are visible without operator controls

### Requirement: State portfolio proof honestly

Documentation MUST distinguish statically represented design from runtime-verified behavior and MUST provide reviewer-oriented validation steps.

#### Scenario: Review without execution

- GIVEN runtime execution is intentionally deferred
- WHEN a reviewer reads the project
- THEN static checks and unverified claims are explicitly identified
