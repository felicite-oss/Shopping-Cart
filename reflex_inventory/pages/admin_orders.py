import reflex as rx
from ..state import AppState
from ..components.navbar import navbar
from ..models import Order


def order_row(order: Order) -> rx.Component:
    return rx.table.row(
        rx.table.cell(rx.badge(f"#{order.id}", variant="outline")),
        rx.table.cell(rx.text(order.username, weight="medium")),
        rx.table.cell(order.items_summary),
        rx.table.cell(rx.text(f"${order.total_price:.2f}", weight="bold", color="green")),
        rx.table.cell(rx.text(order.created_at, size="2", color="gray")),
        align="center",
    )


def admin_orders_page() -> rx.Component:
    return rx.box(
        navbar("orders"),
        rx.vstack(
            rx.hstack(
                rx.vstack(
                    rx.heading("Incoming Order Logs", size="6", weight="bold"),
                    rx.text("Live record of all completed customer checkouts.", size="2", color="gray"),
                    spacing="1",
                ),
                rx.spacer(),
                rx.button(
                    rx.icon("refresh-cw", size=15),
                    "Sync Orders",
                    on_click=AppState.load_data,
                    variant="outline",
                    cursor="pointer",
                ),
                width="100%",
                align="center",
            ),
            rx.card(
                rx.table.root(
                    rx.table.header(
                        rx.table.row(
                            rx.table.column_header_cell("Order ID"),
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
                width="100%",
            ),
            max_width="1360px",
            margin="0 auto",
            padding="2em",
            spacing="6",
            width="100%",
        ),
        min_height="100vh",
        bg="var(--gray-2)",
    )