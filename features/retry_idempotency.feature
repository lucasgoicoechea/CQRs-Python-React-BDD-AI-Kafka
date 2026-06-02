Feature: Tolerate event delivery retries
  As an operator
  I want duplicate deliveries to preserve one business effect
  So that retrying publication is safe

  Scenario: Project the same event twice
    Given the event "evt-order-created-0042" was projected for order "ORD-2026-0042"
    When the projector receives event "evt-order-created-0042" again
    Then the order timeline contains one "OrderCreated" milestone
    And the operator projection remains unchanged

