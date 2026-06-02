Feature: Degrade incident summaries safely
  As an operator
  I want incident summaries without coupling order processing to AI
  So that optional integrations cannot disrupt the journey

  Scenario: Fall back when the AI provider is unavailable
    Given delayed orders exist
    And the AI incident summary provider is unavailable
    When the operator requests an incident summary
    Then a deterministic incident summary is returned
    And order command processing remains available

