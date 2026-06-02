import { useEffect, useMemo, useState } from "react";
import { mockOperatorApi, type OperatorApi } from "./api";
import type { DashboardProjection, OrderCommand, OrderProjection, OrderStatus } from "./models";
import "./styles.css";

const money = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" });
const time = (value: string) => new Intl.DateTimeFormat("en-US", { hour: "numeric", minute: "2-digit" }).format(new Date(value));
const statusLabel: Record<OrderStatus, string> = { CREATED: "Awaiting payment", PAYMENT_APPROVED: "Ready to ship", SHIPPED: "Shipped" };

const StatusPill = ({ status }: { status: OrderStatus }) => <span className={`pill ${status.toLowerCase()}`}>{statusLabel[status]}</span>;

export function App({ api = mockOperatorApi }: { api?: OperatorApi }) {
  const [dashboard, setDashboard] = useState<DashboardProjection>();
  const [selectedId, setSelectedId] = useState("ORD-1048");
  const [notice, setNotice] = useState("Static demo projection loaded");

  const refresh = async () => setDashboard(await api.getDashboard());
  useEffect(() => void refresh(), []);

  const orders = dashboard?.orders ?? [];
  const selected = orders.find((order) => order.id === selectedId) ?? orders[0];
  const delayed = orders.filter((order) => order.delayed).length;
  const revenue = useMemo(() => orders.reduce((total, order) => total + order.total, 0), [orders]);

  const dispatch = async (command: OrderCommand) => {
    const receipt = await api.dispatch(command);
    setNotice(`${command.type} accepted · ${receipt.correlationId}`);
    await refresh();
    setSelectedId(receipt.orderId);
  };

  const createOrder = () =>
    void dispatch({ type: "CreateOrder", customerId: "CUS-OLIVIA-MARTIN" });

  return (
    <main>
      <header className="topbar">
        <div className="brand"><span className="logo">N</span><div><strong>NORTHSTAR</strong><small>ORDER OPERATIONS</small></div></div>
        <div className="header-actions"><span className="live"><i /> Demo projection</span><button className="primary" onClick={createOrder}>+ New order</button><span className="avatar">LS</span></div>
      </header>

      <section className="hero">
        <div><p className="eyebrow">OPERATIONS CENTER</p><h1>Order journey overview</h1><p>Monitor projected state, resolve delayed handoffs, and follow every event.</p></div>
        <span className="updated">Last projection <strong>{dashboard ? time(dashboard.lastProjectedAt) : "—"}</strong></span>
      </section>

      <section className="metrics">
        <Metric label="ACTIVE ORDERS" value={String(orders.length)} note="+12% this week" tone="blue" />
        <Metric label="REVENUE IN VIEW" value={money.format(revenue)} note="Projected total" tone="violet" />
        <Metric label="REQUIRES ATTENTION" value={String(delayed)} note="Outside expected window" tone="amber" />
        <Metric label="EVENT PIPELINE" value="Demo signal" note="Runtime status not verified" tone="green" />
      </section>

      <section className="incident">
        <span className="spark">✦</span><div><p className="eyebrow">INCIDENT SUMMARY · DETERMINISTIC FALLBACK</p><strong>{dashboard?.summary.headline ?? "Loading incident summary…"}</strong><p>{dashboard?.summary.detail}</p></div><button>Review delayed orders</button>
      </section>

      <section className="workspace">
        <div className="panel orders">
          <div className="panel-head"><div><p className="eyebrow">READ MODEL</p><h2>Order projections</h2></div><button className="icon" aria-label="Refresh projections" onClick={() => void refresh()}>↻</button></div>
          <table>
            <thead><tr><th>ORDER</th><th>CUSTOMER</th><th>STATUS</th><th>TOTAL</th><th>ACTION</th></tr></thead>
            <tbody>{orders.map((order) => <OrderRow key={order.id} order={order} active={selected?.id === order.id} select={() => setSelectedId(order.id)} dispatch={dispatch} />)}</tbody>
          </table>
        </div>

        <aside className="panel detail">
          <div className="panel-head"><div><p className="eyebrow">EVENT JOURNEY</p><h2>{selected?.id ?? "Select an order"}</h2></div>{selected && <StatusPill status={selected.status} />}</div>
          {selected && <>
            <div className="customer"><div><small>CUSTOMER</small><strong>{selected.customer}</strong></div><div><small>DESTINATION</small><strong>{selected.destination}</strong></div></div>
            <ol className="timeline">{selected.timeline.map((event) => <li key={event.id}><span /><div><strong>{event.label}</strong><small>{time(event.occurredAt)} · {event.type}</small><p>{event.detail}</p></div></li>)}</ol>
            <div className="trace"><small>CORRELATION ID</small><code>{selected.correlationId}</code></div>
          </>}
        </aside>
      </section>

      <footer><span><i /> {notice}</span><span>Static demo · CQRS projection shape · trace propagation not runtime-verified</span></footer>
    </main>
  );
}

function Metric({ label, value, note, tone }: { label: string; value: string; note: string; tone: string }) {
  return <article className={`metric ${tone}`}><span /><small>{label}</small><strong>{value}</strong><p>{note}</p></article>;
}

function OrderRow({ order, active, select, dispatch }: { order: OrderProjection; active: boolean; select(): void; dispatch(command: OrderCommand): Promise<void> }) {
  const action = order.status === "CREATED" ? "Approve" : order.status === "PAYMENT_APPROVED" ? "Ship" : "View";
  const command = order.status === "CREATED" ? { type: "ApprovePayment" as const, orderId: order.id } : { type: "ShipOrder" as const, orderId: order.id };
  return <tr className={active ? "active" : ""} onClick={select}><td><strong>{order.id}</strong>{order.delayed && <em>DELAYED</em>}</td><td>{order.customer}<small>{order.destination}</small></td><td><StatusPill status={order.status} /></td><td>{money.format(order.total)}</td><td><button className="row-action" onClick={(event) => { event.stopPropagation(); order.status === "SHIPPED" ? select() : void dispatch(command); }}>{action}</button></td></tr>;
}
