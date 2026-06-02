import { demoOrderId } from "./demoJourney";
import { createOrderJourneyApi } from "./orderJourneyApi";

describe("order journey API", () => {
  it("uses the portfolio demo only for the documented demo order", async () => {
    const api = createOrderJourneyApi({ baseUrl: undefined });

    await expect(api.getJourney(demoOrderId)).resolves.toMatchObject({
      source: "demo",
      journey: { currentStatus: "shipped" },
    });
    await expect(api.getJourney("ORD-UNKNOWN")).rejects.toThrow("was not found");
  });

  it("prefers the query API when it is available", async () => {
    const fetcher = jest.fn(async () => ({
      ok: true,
      json: async () => ({
        order_id: "ORD-API",
        customer_id: "CUS-1",
        status: "shipped",
        timeline: [{ event_id: "evt-1", label: "shipped", occurred_at: "2026-06-02T15:35:00.000Z" }],
        is_delayed: false,
      }),
    })) as unknown as typeof fetch;
    const api = createOrderJourneyApi({ baseUrl: "https://example.test", fetcher });

    await expect(api.getJourney("ord-api")).resolves.toMatchObject({ source: "api" });
    expect(fetcher).toHaveBeenCalledWith(
      "https://example.test/orders/ORD-API",
      { headers: { Accept: "application/json" } },
    );
  });
});
