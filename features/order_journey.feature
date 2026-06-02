Feature: Complete an order journey
  As an operator
  I want accepted commands to record order milestones
  So that customers can follow a reliable shipment journey

  Scenario: Create, approve, and ship an order
    Given a new order "ORD-2026-0042"
    When the operator creates the order
    And the operator approves its payment
    And the operator ships the order
    Then each command is accepted with a command receipt
    And the write side records the events in this order:
      | event           |
      | OrderCreated    |
      | PaymentApproved |
      | OrderShipped    |

