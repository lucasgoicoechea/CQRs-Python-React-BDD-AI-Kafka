# ADR 0001: Use a modular monolith

## Status

Accepted

## Decision

Start with one Python modular monolith with inward dependencies and extraction-ready module boundaries.

## Why

A portfolio should demonstrate judgment, not maximize service count. Microservices-first would add deployment and operations noise before independent scaling or ownership pressure exists.

## Consequences

- Business boundaries remain visible and testable.
- Local review stays approachable.
- Service extraction remains possible when a real pressure justifies it.
