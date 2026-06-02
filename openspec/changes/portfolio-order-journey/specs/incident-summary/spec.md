# Incident Summary Specification

## Purpose

Define optional AI-assisted delayed-order summaries.

## Requirements

### Requirement: Degrade deterministically

The system MAY request an AI-generated delayed-order summary through a replaceable port. If the provider is unavailable, disabled, or invalid, the system MUST return a deterministic fallback and MUST preserve order operations.

#### Scenario: Summarize through AI

- GIVEN delayed orders and an available AI provider
- WHEN an operator requests a summary
- THEN a provider-generated summary is returned

#### Scenario: Fall back safely

- GIVEN delayed orders and an unavailable AI provider
- WHEN an operator requests a summary
- THEN a deterministic summary is returned
- AND order processing remains unaffected
