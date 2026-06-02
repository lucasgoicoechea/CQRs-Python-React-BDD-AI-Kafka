export type OrderStatus = "CREATED" | "PAYMENT_APPROVED" | "SHIPPED";

export type OrderEvent = {
  id: string;
  type: "OrderCreated" | "PaymentApproved" | "OrderShipped";
  occurredAt: string;
  label: string;
  detail: string;
};

export type OrderProjection = {
  id: string;
  customer: string;
  destination: string;
  total: number;
  status: OrderStatus;
  createdAt: string;
  delayed: boolean;
  correlationId: string;
  timeline: OrderEvent[];
};

export type IncidentSummary = {
  mode: "AI_ASSISTED" | "DETERMINISTIC_FALLBACK";
  headline: string;
  detail: string;
  generatedAt: string;
};

export type DashboardProjection = {
  orders: OrderProjection[];
  summary: IncidentSummary;
  lastProjectedAt: string;
};

export type CreateOrderCommand = {
  type: "CreateOrder";
  customerId: string;
};

export type OrderCommand =
  | CreateOrderCommand
  | { type: "ApprovePayment"; orderId: string }
  | { type: "ShipOrder"; orderId: string };

export type CommandReceipt = {
  orderId: string;
  status: OrderStatus;
  correlationId: string;
};
