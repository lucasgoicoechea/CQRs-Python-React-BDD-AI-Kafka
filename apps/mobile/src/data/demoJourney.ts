import type { OrderJourney } from "../domain/orderJourney";

export const demoOrderId = "ORD-2026-0042";

export const demoJourney: OrderJourney = {
  orderId: demoOrderId,
  customerName: "Alex Morgan",
  currentStatus: "shipped",
  updatedAt: "2026-06-02T15:35:00.000Z",
  timeline: [
    {
      id: "evt-order-created",
      status: "created",
      title: "Order received",
      description: "We received your order and started preparing it.",
      occurredAt: "2026-06-02T12:15:00.000Z",
    },
    {
      id: "evt-payment-approved",
      status: "payment_approved",
      title: "Payment approved",
      description: "Your payment was confirmed successfully.",
      occurredAt: "2026-06-02T12:18:00.000Z",
    },
    {
      id: "evt-order-shipped",
      status: "shipped",
      title: "Order shipped",
      description: "Your package is on its way.",
      occurredAt: "2026-06-02T15:35:00.000Z",
    },
  ],
};
