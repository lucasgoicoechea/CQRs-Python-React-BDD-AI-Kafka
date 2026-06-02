Feature: Build an eventual order timeline
  As a customer
  I want to read projected milestones
  So that command processing remains separate from queries

  Scenario: Read a timeline after asynchronous projection
    Given accepted events for order "ORD-2026-0042":
      | event           |
      | OrderCreated    |
      | PaymentApproved |
      | OrderShipped    |
    And the timeline projection has not processed those events yet
    When the projector eventually processes the events
    Then the customer timeline contains the milestones in this order:
      | milestone       |
      | OrderCreated    |
      | PaymentApproved |
      | OrderShipped    |
    And the timeline is served from the read side

