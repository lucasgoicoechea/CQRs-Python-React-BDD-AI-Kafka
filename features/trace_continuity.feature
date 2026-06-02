Feature: Preserve correlation context
  As an operator investigating an order
  I want one correlation identifier across asynchronous boundaries
  So that the journey is observable end to end

  Scenario: Propagate inbound correlation context
    Given an inbound command with correlation identifier "corr-order-0042"
    When its event reaches the projector through the outbox and broker
    Then these boundaries retain correlation identifier "corr-order-0042":
      | boundary        |
      | inbound API     |
      | command handler |
      | outbox event    |
      | broker message  |
      | projector       |

  Scenario: Create missing correlation context
    Given an inbound command without correlation context
    When command handling begins
    Then a correlation identifier is created
    And the correlation identifier is propagated to the outbox event

