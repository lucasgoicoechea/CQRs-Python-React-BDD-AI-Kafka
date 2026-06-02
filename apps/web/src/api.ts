import type {
  CommandReceipt,
  DashboardProjection,
  OrderCommand,
  OrderProjection,
  OrderStatus,
} from "./models";

export interface OperatorApi {
  getDashboard(): Promise<DashboardProjection>;
  dispatch(command: OrderCommand): Promise<CommandReceipt>;
}

type CommandReceiptWireDto = {
  order_id: string;
  status: unknown;
};

type DelayedOrderWireDto = {
  order_id: string;
  status: unknown;
  delayed_since: string;
};

type HttpOptions = {
  baseUrl: string;
  fetcher?: typeof fetch;
};

const wireStatuses: Record<string, OrderStatus> = {
  created: "CREATED",
  payment_approved: "PAYMENT_APPROVED",
  shipped: "SHIPPED",
};

export const normalizeWireStatus = (status: unknown): OrderStatus => {
  if (typeof status !== "string" || !(status in wireStatuses)) {
    throw new Error("Unsupported order status returned by the query API.");
  }
  return wireStatuses[status];
};

const toReceipt = (dto: CommandReceiptWireDto, response: Response): CommandReceipt => ({
  orderId: dto.order_id,
  status: normalizeWireStatus(dto.status),
  correlationId: response.headers.get("x-correlation-id") ?? "not-returned",
});

export const createHttpOperatorApi = ({ baseUrl, fetcher = fetch }: HttpOptions): OperatorApi => {
  const endpoint = baseUrl.replace(/\/$/, "");
  return {
    async getDashboard() {
      const response = await fetcher(`${endpoint}/orders?delayed=true`, { headers: { Accept: "application/json" } });
      if (!response.ok) throw new Error("Unable to load delayed order projections.");
      const delayed = (await response.json()) as DelayedOrderWireDto[];
      return {
        orders: delayed.map((order) => ({
          id: order.order_id,
          customer: "Available in full journey query",
          destination: "Projection detail deferred",
          total: 0,
          status: normalizeWireStatus(order.status),
          createdAt: order.delayed_since,
          delayed: true,
          correlationId: "Available in telemetry",
          timeline: [],
        })),
        lastProjectedAt: new Date().toISOString(),
        summary: {
          mode: "DETERMINISTIC_FALLBACK",
          headline: `${delayed.length} delayed orders returned by the query API`,
          detail: "This adapter renders the canonical delayed-order projection. Rich dashboard fields remain demo-only until the backend exposes a dashboard query.",
          generatedAt: new Date().toISOString(),
        },
      };
    },
    async dispatch(command) {
      const route =
        command.type === "CreateOrder"
          ? "/orders"
          : command.type === "ApprovePayment"
            ? `/orders/${encodeURIComponent(command.orderId)}/payment`
            : `/orders/${encodeURIComponent(command.orderId)}/shipment`;
      const response = await fetcher(`${endpoint}${route}`, {
        method: "POST",
        headers: { Accept: "application/json", "Content-Type": "application/json" },
        body: command.type === "CreateOrder" ? JSON.stringify({ customer_id: command.customerId }) : undefined,
      });
      if (!response.ok) throw new Error(`Command ${command.type} was rejected.`);
      return toReceipt((await response.json()) as CommandReceiptWireDto, response);
    },
  };
};

const now = new Date("2026-06-02T14:30:00Z");
const minutesAgo = (minutes: number) =>
  new Date(now.getTime() - minutes * 60_000).toISOString();

let orders: OrderProjection[] = [
  {
    id: "ORD-1048",
    customer: "Amelia Stone",
    destination: "Austin, TX",
    total: 184.9,
    status: "PAYMENT_APPROVED",
    createdAt: minutesAgo(48),
    delayed: false,
    correlationId: "corr-e7c1a8",
    timeline: [
      { id: "evt-1048-1", type: "OrderCreated", occurredAt: minutesAgo(48), label: "Order created", detail: "Write model committed with an outbox event." },
      { id: "evt-1048-2", type: "PaymentApproved", occurredAt: minutesAgo(31), label: "Payment approved", detail: "Projection updated after event consumption." },
    ],
  },
  {
    id: "ORD-1047",
    customer: "Noah Williams",
    destination: "Seattle, WA",
    total: 329.5,
    status: "CREATED",
    createdAt: minutesAgo(167),
    delayed: true,
    correlationId: "corr-b204fd",
    timeline: [
      { id: "evt-1047-1", type: "OrderCreated", occurredAt: minutesAgo(167), label: "Order created", detail: "Awaiting payment approval beyond the expected window." },
    ],
  },
  {
    id: "ORD-1046",
    customer: "Mia Chen",
    destination: "Boston, MA",
    total: 92,
    status: "SHIPPED",
    createdAt: minutesAgo(214),
    delayed: false,
    correlationId: "corr-88ae20",
    timeline: [
      { id: "evt-1046-1", type: "OrderCreated", occurredAt: minutesAgo(214), label: "Order created", detail: "Write model committed with an outbox event." },
      { id: "evt-1046-2", type: "PaymentApproved", occurredAt: minutesAgo(198), label: "Payment approved", detail: "Payment transition accepted." },
      { id: "evt-1046-3", type: "OrderShipped", occurredAt: minutesAgo(125), label: "Order shipped", detail: "Journey projection marked as shipped." },
    ],
  },
  {
    id: "ORD-1045",
    customer: "Leo Garcia",
    destination: "Miami, FL",
    total: 241.75,
    status: "PAYMENT_APPROVED",
    createdAt: minutesAgo(322),
    delayed: true,
    correlationId: "corr-1da51f",
    timeline: [
      { id: "evt-1045-1", type: "OrderCreated", occurredAt: minutesAgo(322), label: "Order created", detail: "Write model committed with an outbox event." },
      { id: "evt-1045-2", type: "PaymentApproved", occurredAt: minutesAgo(288), label: "Payment approved", detail: "Shipment handoff has exceeded the expected window." },
    ],
  },
];

const nextStatus = (command: OrderCommand): OrderStatus =>
  command.type === "CreateOrder"
    ? "CREATED"
    : command.type === "ApprovePayment"
      ? "PAYMENT_APPROVED"
      : "SHIPPED";

export const mockOperatorApi: OperatorApi = {
  async getDashboard() {
    const delayed = orders.filter((order) => order.delayed);
    return {
      orders: structuredClone(orders),
      lastProjectedAt: now.toISOString(),
      summary: {
        mode: "DETERMINISTIC_FALLBACK",
        headline: `${delayed.length} orders require operator attention`,
        detail: "One payment approval and one shipment handoff are outside their expected processing windows. Prioritize the oldest projection first.",
        generatedAt: now.toISOString(),
      },
    };
  },
  async dispatch(command) {
    const status = nextStatus(command);
    const orderId =
      command.type === "CreateOrder" ? `ORD-${1049 + orders.length}` : command.orderId;
    const correlationId = `corr-demo-${orderId.toLowerCase()}`;

    if (command.type === "CreateOrder") {
      orders = [
        {
          id: orderId,
          customer: command.customerId,
          destination: "Demo fulfillment center",
          total: 156.25,
          status,
          createdAt: now.toISOString(),
          delayed: false,
          correlationId,
          timeline: [{ id: `evt-${orderId}-1`, type: "OrderCreated", occurredAt: now.toISOString(), label: "Order created", detail: "Command accepted; read projection shown optimistically for the static demo." }],
        },
        ...orders,
      ];
    } else {
      orders = orders.map((order) =>
        order.id === orderId ? { ...order, status, delayed: false } : order,
      );
    }

    return { orderId, status, correlationId };
  },
};
