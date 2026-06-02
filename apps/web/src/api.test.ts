import { describe, expect, it } from "vitest";
import { normalizeWireStatus } from "./api";

describe("HTTP order status normalization", () => {
  it("maps backend wire statuses to the UI enum", () => {
    expect(normalizeWireStatus("created")).toBe("CREATED");
    expect(normalizeWireStatus("payment_approved")).toBe("PAYMENT_APPROVED");
    expect(normalizeWireStatus("shipped")).toBe("SHIPPED");
  });

  it("rejects unsupported wire statuses instead of blindly casting them", () => {
    expect(() => normalizeWireStatus("cancelled")).toThrow(
      "Unsupported order status returned by the query API.",
    );
  });
});
