import asyncio
import ssl
from collections import Counter
from datetime import datetime, timedelta
from typing import Any

import certifi
import httpx
import reflex as rx
import sqlalchemy.dialects.sqlite  # preload dialect to avoid blocking event loop
from sqlmodel import select

from .models import Order, Product

# ── Pre-warm SSL context + HTTP client OUTSIDE the event loop ──
# Creating httpx.AsyncClient() inside an event handler triggers
# ssl.create_default_context(cafile=certifi.where()), which loads
# the CA bundle from disk (~0.5s on Windows) and blocks the loop.
_SSL_CONTEXT = ssl.create_default_context(cafile=certifi.where())
_HTTP_CLIENT = httpx.AsyncClient(timeout=2.5, verify=_SSL_CONTEXT)

def _fetch_zen_sync() -> httpx.Response:
    """Synchronous HTTP call — safe to run in a worker thread."""
    return httpx.get(
        "https://api.github.com/zen",
        timeout=2.5,
        verify=_SSL_CONTEXT,
    )


class AnalyticsState(rx.State):
    """
    Isolated substate for Data Visualization & Streaming.
    Keeps chart-heavy state out of AppState so WebSocket payloads stay lean.
    """

    # ── Backend-only raw caches (`_` prefix = never serialized to browser) ──
    _raw_orders: list = []
    _raw_products: list = []

    # ── Streaming status flags (loading / error guards) ──
    stream_status: str = "idle"          # idle | loading | streaming | error
    stream_error: str = ""
    last_sync_ts: str = ""
    stream_ticks: int = 0
    live_feed_note: str = ""

    # ── Chart series (committed after each background compute) ──
    sales_day_labels: list[str] = []
    sales_day_values: list[float] = []
    revenue_day_labels: list[str] = []
    revenue_day_values: list[float] = []
    stock_bucket_labels: list[str] = []
    stock_bucket_values: list[int] = []
    top_products_labels: list[str] = []
    top_products_values: list[int] = []
    status_labels: list[str] = []
    status_values: list[int] = []

    # ─────────────────────────────────────────────────────────────
    # Cached computed vars — memoized so re-renders don't rebuild
    # the chart payloads on every WebSocket tick.
    # ─────────────────────────────────────────────────────────────
    @rx.var(cache=True)
    def sales_chart_data(self) -> list[dict[str, Any]]:
        return [
            {"day": d, "sales": int(v)}
            for d, v in zip(self.sales_day_labels, self.sales_day_values)
        ]

    @rx.var(cache=True)
    def revenue_chart_data(self) -> list[dict[str, Any]]:
        return [
            {"day": d, "revenue": round(float(v), 2)}
            for d, v in zip(self.revenue_day_labels, self.revenue_day_values)
        ]

    @rx.var(cache=True)
    def stock_chart_data(self) -> list[dict[str, Any]]:
        palette = {
            "Out (0)":        "#71717a",
            "Low (1-5)":      "#f87171",
            "Normal (6-20)":  "#a78bfa",
            "High (>20)":     "#4ade80",
        }
        return [
            {"name": n, "value": int(v), "fill": palette.get(n, "#8b5cf6")}
            for n, v in zip(self.stock_bucket_labels, self.stock_bucket_values)
        ]

    @rx.var(cache=True)
    def top_products_chart_data(self) -> list[dict[str, Any]]:
        return [
            {"name": n, "stock": int(v)}
            for n, v in zip(self.top_products_labels, self.top_products_values)
        ]

    @rx.var(cache=True)
    def status_chart_data(self) -> list[dict[str, Any]]:
        palette = {
            "To Pay":     "#f59e0b",
            "To Ship":    "#3b82f6",
            "To Receive": "#8b5cf6",
            "Complete":   "#22c55e",
            "Cancelled":  "#ef4444",
        }
        return [
            {"name": s, "value": int(v), "fill": palette.get(s, "#71717a")}
            for s, v in zip(self.status_labels, self.status_values)
        ]

    @rx.var(cache=True)
    def total_stream_revenue(self) -> float:
        return round(sum(self.revenue_day_values), 2)

    # ─────────────────────────────────────────────────────────────
    # Internal compute helper — called from inside the background
    # handler while the state lock is already held.
    # ─────────────────────────────────────────────────────────────
    async def _compute_metrics(self) -> None:
        async with rx.asession() as session:
            orders = (await session.exec(select(Order))).all()
            products = (await session.exec(select(Product))).all()

        # Keep raw snapshots in backend-only vars
        self._raw_orders = orders
        self._raw_products = products

        # 7-day rolling window
        today = datetime.now().date()
        days = [(today - timedelta(days=i)).isoformat() for i in range(6, -1, -1)]
        sales_map = {d: 0 for d in days}
        revenue_map = {d: 0.0 for d in days}
        status_counter: Counter = Counter()

        for o in orders:
            status_counter[o.status] += 1
            day = (o.created_at or "")[:10]
            if day in sales_map:
                sales_map[day] += 1
                revenue_map[day] += float(o.total_price or 0)

        # Stock buckets (only non-archived products)
        buckets = {"Out (0)": 0, "Low (1-5)": 0, "Normal (6-20)": 0, "High (>20)": 0}
        active_products = [p for p in products if not p.is_archived]
        for p in active_products:
            if p.stock <= 0:
                buckets["Out (0)"] += 1
            elif p.stock <= 5:
                buckets["Low (1-5)"] += 1
            elif p.stock <= 20:
                buckets["Normal (6-20)"] += 1
            else:
                buckets["High (>20)"] += 1

        top = sorted(active_products, key=lambda x: x.stock, reverse=True)[:6]

        # Commit reactive vars
        self.sales_day_labels = days
        self.sales_day_values = [float(sales_map[d]) for d in days]
        self.revenue_day_labels = days
        self.revenue_day_values = [round(revenue_map[d], 2) for d in days]
        self.stock_bucket_labels = list(buckets.keys())
        self.stock_bucket_values = list(buckets.values())
        self.top_products_labels = [p.name for p in top]
        self.top_products_values = [int(p.stock) for p in top]
        most_common = status_counter.most_common()
        self.status_labels = [s for s, _ in most_common]
        self.status_values = [int(c) for _, c in most_common]

    # ─────────────────────────────────────────────────────────────
    # Public background streaming handler.
    # Triggered by rx.moment interval on the admin dashboard.
    # ─────────────────────────────────────────────────────────────
    @rx.event(background=True)
    async def refresh_analytics(self):
        """
        Non-blocking background refresh with proper locking + guards.
        - `async with self:` guarantees concurrent ticks never race.
        - httpx call is awaited off the request loop (never blocks UI).
        - Errors are caught and surfaced through stream_error.
        """
        async with self:
            self.stream_status = "loading"
            self.stream_error = ""

        try:
            # 1) DB compute first so charts always have data
            async with self:
                await self._compute_metrics()
                self.stream_status = "streaming"
                self.last_sync_ts = datetime.now().strftime("%H:%M:%S")
                self.stream_ticks += 1
                self.stream_error = ""

            # 2) Optional external ping — uses pre-warmed client.
            #    Failure is absorbed so the dashboard never breaks.
            try:
                # Offload blocking HTTP work to a thread so the event loop stays free.
                resp = await asyncio.to_thread(_fetch_zen_sync)
                if resp.status_code == 200:
                    async with self:
                        self.live_feed_note = resp.text[:120]
            except Exception:
                pass

        except Exception as exc:
            async with self:
                self.stream_status = "error"
                self.stream_error = str(exc)