# Order Journey Mobile

Expo React Native customer companion for the portfolio order journey. It is deliberately read-only: operators use the web dashboard, while customers use this app to look up an order, inspect the current state, and review projected timeline milestones.

## Reviewer walkthrough

1. Open `App.tsx` to see the lookup flow and visual shipment notification.
2. Open `src/data/orderJourneyApi.ts` to see the typed HTTP query adapter and explicit demo fallback.
3. Open `src/data/orderJourneyApi.test.ts` to inspect static test examples.
4. Use `ORD-2026-0042` if you later run the demo.

## Contract

The client queries:

```text
GET /orders/{orderId}
```

The HTTP adapter maps the backend snake_case read DTO into the client model. Set `EXPO_PUBLIC_API_URL` to use a backend. If no backend is configured, only the documented demo order resolves. The fallback is portfolio scaffolding, not runtime proof.

## Deferred commands

The files declare standard Expo commands, but dependencies were intentionally not installed and no app, emulator, test suite, or build was run while scaffolding this slice.

```bash
npm install
npm run typecheck
npm test
npm start
```
