import reflex as rx
from ..state import AppState
from ..components.navbar import navbar
from ..models import Order


def order_row(order: Order) -> rx.Component:
    return rx.table.row(
        rx.table.cell(rx.badge(f"#{order.id}", color_scheme="violet", variant="solid", size="1", radius="full")),
        rx.table.cell(rx.text(order.username, weight="bold", color="#fafafa")),
        rx.table.cell(rx.text(order.items_summary, color="#a1a1aa", size="2")),
        rx.table.cell(rx.text(f"+${order.total_price:.2f}", weight="bold", color="#4ade80", font_family="'JetBrains Mono', monospace")),
        rx.table.cell(rx.text(order.created_at, size="2", color="#71717a")),
        align="center",
    )


def admin_orders_page() -> rx.Component:
    return rx.box(
        navbar("orders"),
        rx.vstack(
            rx.hstack(
                rx.vstack(
                    rx.hstack(
                        rx.icon("scroll-text", size=20, color="#a78bfa"),
                        rx.heading("ORDER HISTORY", size="8", weight="bold", letter_spacing="0.02em", color="#fafafa"),
                        spacing="2",
                        align="center",
                    ),
                    rx.text("A record of all completed customer orders.", size="2", color="#a1a1aa"),
                    spacing="1",
                ),
                rx.spacer(),
                rx.button(
                    rx.icon("rotate-cw", size=15),
                    "Sync",
                    on_click=AppState.load_data,
                    variant="outline",
                    color_scheme="violet",
                    cursor="pointer",
                    border_radius="10px",
                ),
                width="100%",
                align="end",
            ),
            rx.box(
                rx.table.root(
                    rx.table.header(
                        rx.table.row(
                            rx.table.column_header_cell("Order"),
                            rx.table.column_header_cell("Customer"),
                            rx.table.column_header_cell("Items Purchased"),
                            rx.table.column_header_cell("Total"),
                            rx.table.column_header_cell("Timestamp"),
                        )
                    ),
                    rx.table.body(rx.foreach(AppState.orders, order_row)),
                    width="100%",
                    variant="surface",
                ),
                padding="1.5em",
                bg="rgba(24, 24, 27, 0.7)",
                border="1px solid rgba(139, 92, 246, 0.25)",
                border_radius="14px",
                width="100%",
            ),
            max_width="100%",     # <--- CHANGED to stretch
            padding_x="4em",      # <--- CHANGED horizontal padding
            margin="0 auto",
            padding_y="2em",
            spacing="6",
            width="100%",
        ),
        min_height="100vh",
    )