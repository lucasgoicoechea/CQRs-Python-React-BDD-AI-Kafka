# Operator Dashboard

Compact React + TypeScript portfolio slice for internal order operations.

## Boundary

The dashboard deliberately consumes query-shaped projections and dispatches typed commands through `OperatorApi`. It does not import domain code, rebuild timelines from commands, or claim runtime verification.

`src/api.ts` contains a polished mock adapter and an HTTP adapter. The HTTP adapter maps camelCase UI models to the backend snake_case DTOs and canonical routes. It also validates and normalizes backend statuses (`created`, `payment_approved`, `shipped`) instead of blindly casting wire values into the UI enum. Dashboard-rich fields remain explicitly demo-only until the backend exposes a dedicated dashboard projection.

## Intended commands

```bash
npm install
npm run typecheck
npm test
npm run build
```

These commands are documented only. They were not executed because runtime installation and execution are intentionally deferred for this scaffold.

## Reviewer path

1. Inspect `src/models.ts` for command receipts versus read projections.
2. Inspect `src/api.ts` for the replaceable API boundary.
3. Inspect `src/App.tsx` for operator-only actions, delayed-order visibility, incident fallback, and correlation IDs.
4. Inspect `src/App.test.tsx` and `src/api.test.ts` for source-level behavior and boundary-mapping examples.
