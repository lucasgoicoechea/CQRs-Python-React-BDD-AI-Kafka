# Order Command Processing Specification

## Purpose

Define the write side of the order journey.

## Requirements

### Requirement: Commands mutate orders

The system MUST expose create-order, approve-payment, and ship-order commands. Commands MUST preserve order invariants and MUST NOT serve read-model queries.

#### Scenario: Complete an order journey

- GIVEN a valid new order
- WHEN it is created, paid, and shipped in sequence
- THEN each command succeeds
- AND each accepted transition records an order event

#### Scenario: Reject invalid shipment

- GIVEN an unpaid order
- WHEN shipment is requested
- THEN the command MUST fail without changing the order

### Requirement: Queries stay separate

The system MUST serve order views from read models and MUST NOT rebuild customer or operator views by executing commands.

#### Scenario: Read an order

- GIVEN a projected order
- WHEN its timeline is queried
- THEN the result comes from the read side without mutating write state
