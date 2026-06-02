Feature: Reject an invalid shipment
  As an operator
  I want unpaid orders to remain unshipped
  So that the domain invariant cannot be bypassed

  Scenario: Attempt to ship before payment approval
    Given an unpaid order "ORD-2026-0042"
    When the operator requests shipment
    Then the shipment command is rejected
    And the order remains unshipped
    And no "OrderShipped" event is recorded

