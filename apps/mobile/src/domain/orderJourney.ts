export type JourneyStatus = "created" | "payment_approved" | "shipped";

export type JourneyMilestone = {
  id: string;
  status: JourneyStatus;
  title: string;
  description: string;
  occurredAt: string;
};

export type OrderJourney = {
  orderId: string;
  customerName: string;
  currentStatus: JourneyStatus;
  updatedAt: string;
  timeline: JourneyMilestone[];
};

export const statusLabel: Record<JourneyStatus, string> = {
  created: "Order received",
  payment_approved: "Payment approved",
  shipped: "Shipped",
};
