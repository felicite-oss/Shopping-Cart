import reflex as rx
from ..state import AppState
from ..components.navbar import navbar
from ..models import Order

def status_badge(status: str) -> rx.Component:
    return rx.badge(
        status,
        color_scheme=rx.match(
            status,
            ("To Pay", "orange"),
            ("To Ship", "blue"),
            ("To Receive", "violet"),
            ("Complete", "green"),
            "gray"
        ),
        variant="solid",
        size="1",
        radius="full",
    )

def rating_display(rating: int) -> rx.Component:
    return rx.cond(
        rating > 0,
        rx.hstack(
            rx.foreach(
                range(5),
                lambda i: rx.icon(
                    "star", 
                    size=14, 
                    fill=rx.cond(i < rating, "currentColor", "none"),
                    color=rx.cond(i < rating, "#f59e0b", "#3f3f46"),
                )
            ),
            spacing="0",
        ),
        rx.text("Unrated", size="1", color="#71717a"),
    )

def order_row(order: Order) -> rx.Component:
    return rx.table.row(
        rx.table.cell(rx.badge(f"#{order.id}", color_scheme="violet", variant="outline", size="1")),
        rx.table.cell(
            rx.vstack(
                rx.text(order.username, weight="bold", color="#fafafa", size="2"),
                rx.text(order.created_at, size="1", color="#71717a"),
                spacing="0",
            )
        ),
        rx.table.cell(rx.text(order.items_summary, color="#a1a1aa", size="2")),
        rx.table.cell(rx.text(f"₱{order.total_price:.2f}", weight="bold", color="#4ade80", font_family="'JetBrains Mono', monospace")),
        rx.table.cell(status_badge(order.status)),
        rx.table.cell(rating_display(order.rating)),
        rx.table.cell(
            rx.select(
                ["To Pay", "To Ship", "To Receive", "Complete"],
                value=order.status,
                on_change=lambda val: AppState.update_order_status(order.id, val),
                size="1",
                width="130px",
            )
        ),
        align="center",
    )

def admin_orders_page() -> rx.Component:
    return rx.box(
        # ═══ AUTO SYNC MAGIC ═══
        rx.moment(
    date="2024-01-01",
    interval=3000,
    on_change=AppState.load_data,
    style={"display": "none"},
),
        
        navbar("orders"),
        rx.vstack(
            rx.hstack(
                rx.vstack(
                    rx.hstack(
                        rx.icon("scroll-text", size=20, color="#a78bfa"),
                        rx.heading("ORDER MONITORING", size="8", weight="bold", letter_spacing="0.02em", color="#fafafa"),
                        spacing="2",
                        align="center",
                    ),
                    rx.text("Track order statuses, update shipping progress, and view customer ratings.", size="2", color="#a1a1aa"),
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
                            rx.table.column_header_cell("Order ID"),
                            rx.table.column_header_cell("Customer"),
                            rx.table.column_header_cell("Items Purchased"),
                            rx.table.column_header_cell("Total"),
                            rx.table.column_header_cell("Status"),
                            rx.table.column_header_cell("Rating"),
                            rx.table.column_header_cell("Update Status"),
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
            max_width="100%",
            padding_x="4em",
            margin="0 auto",
            padding_y="2em",
            spacing="6",
            width="100%",
        ),
        min_height="100vh",
    )