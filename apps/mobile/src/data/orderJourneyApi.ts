import { demoJourney, demoOrderId } from "./demoJourney";
import type { OrderJourney } from "../domain/orderJourney";

export type JourneySource = "api" | "demo";

export type JourneyResult = {
  journey: OrderJourney;
  source: JourneySource;
};

export type OrderJourneyApi = {
  getJourney(orderId: string): Promise<JourneyResult>;
};

type ApiOptions = {
  baseUrl?: string;
  fetcher?: typeof fetch;
  allowDemoFallback?: boolean;
};

type OrderJourneyWireDto = {
  order_id: string;
  customer_id: string;
  status: string;
  timeline: {
    event_id: string;
    label: string;
    occurred_at: string;
  }[];
  is_delayed: boolean;
};

const normalize = (orderId: string) => orderId.trim().toUpperCase();
const normalizeStatus = (status: string): OrderJourney["currentStatus"] => {
  const normalized = status.toLowerCase();
  if (normalized === "created" || normalized === "payment_approved" || normalized === "shipped") {
    return normalized;
  }
  throw new Error(`Unsupported order status: ${status}`);
};
const milestoneStatus = (label: string): OrderJourney["currentStatus"] => {
  const normalized = label.toLowerCase();
  if (normalized.includes("ship")) return "shipped";
  if (normalized.includes("payment")) return "payment_approved";
  return "created";
};

const toJourney = (dto: OrderJourneyWireDto): OrderJourney => {
  const currentStatus = normalizeStatus(dto.status);
  const timeline = dto.timeline.map((entry) => ({
    id: entry.event_id,
    status: milestoneStatus(entry.label),
    title: entry.label,
    description: "Projected order milestone.",
    occurredAt: entry.occurred_at,
  }));

  return {
    orderId: dto.order_id,
    customerName: dto.customer_id,
    currentStatus,
    updatedAt: timeline[timeline.length - 1]?.occurredAt ?? new Date(0).toISOString(),
    timeline,
  };
};

export const createOrderJourneyApi = ({
  baseUrl = process.env.EXPO_PUBLIC_API_URL,
  fetcher = fetch,
  allowDemoFallback = true,
}: ApiOptions = {}): OrderJourneyApi => ({
  async getJourney(orderId) {
    const normalizedOrderId = normalize(orderId);

    if (!normalizedOrderId) {
      throw new Error("Enter an order ID.");
    }

    if (baseUrl) {
      try {
        const response = await fetcher(
          `${baseUrl.replace(/\/$/, "")}/orders/${encodeURIComponent(normalizedOrderId)}`,
          { headers: { Accept: "application/json" } },
        );

        if (response.ok) {
          return { journey: toJourney((await response.json()) as OrderJourneyWireDto), source: "api" };
        }
      } catch {
        // The portfolio remains reviewable without a running backend.
      }
    }

    if (allowDemoFallback && normalizedOrderId === demoOrderId) {
      return { journey: demoJourney, source: "demo" };
    }

    throw new Error(`Order ${normalizedOrderId} was not found.`);
  },
});
