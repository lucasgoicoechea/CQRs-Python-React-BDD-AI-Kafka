# CQRS boundary

CQRS is used to make responsibilities obvious, not to add ceremony. Commands protect invariants. Queries serve projections. They do not share a CRUD service.

## Write side

| Command | Accepted outcome | Invalid example |
|---|---|---|
| `CreateOrder` | Creates an order and records `OrderCreated`. | Duplicate identity. |
| `ApprovePayment` | Marks payment approved and records `PaymentApproved`. | Unknown order. |
| `ShipOrder` | Marks shipment and records `OrderShipped`. | Shipping an unpaid order. |

Each accepted command returns a minimal receipt such as an identifier and status. It does not return a timeline DTO.

## Read side

| Query | Projection |
|---|---|
| `GetOrderJourney` | Customer-facing chronological milestones. |
| `ListDelayedOrders` | Operator-facing status and delay visibility. |

The projector consumes events and updates denormalized views. Reprocessing the same event must not duplicate timeline entries.

## Why separate models?

The write model answers: **is this transition valid?**

The read model answers: **what should this screen show quickly?**

Keeping those questions separate permits read optimization and asynchronous projection without leaking infrastructure into the domain.

## Reliability boundary

The aggregate update and pending outbox message belong to one PostgreSQL transaction. Publishing directly from a command handler is rejected because a process failure could commit state without leaving a durable event for the read side.
