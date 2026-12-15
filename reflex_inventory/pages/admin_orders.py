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
            rx.box(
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
                width="100%",
                padding="2.25em 2.5em",
                border_radius="18px",
                bg="linear-gradient(120deg, #1e1b4b 0%, #4c1d95 50%, #7c3aed 100%)",
                border="1px solid rgba(139, 92, 246, 0.5)",
                box_shadow="0 20px 50px -20px rgba(139, 92, 246, 0.6)",
            ),
            rx.box(
                rx.vstack(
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
                        rx.table.body(
                            rx.foreach(AppState.paginated_admin_orders, order_row)
                        ),
                        width="100%",
                        variant="surface",
                    ),
                    # ═══ PAGINATION CONTROLS ═══
                    rx.hstack(
                        rx.button(
                            rx.icon("chevron-left", size=16),
                            "Previous",
                            on_click=AppState.prev_admin_orders_page,
                            disabled=AppState.admin_orders_page == 1,
                            variant="soft",
                            color_scheme="violet",
                            size="2",
                            cursor=rx.cond(
                                AppState.admin_orders_page == 1,
                                "not-allowed",
                                "pointer",
                            ),
                        ),
                        rx.text(
                            "Page "
                            + AppState.admin_orders_page.to_string()
                            + " of "
                            + AppState.admin_orders_total_pages.to_string(),
                            size="2",
                            color="#a1a1aa",
                            weight="medium",
                        ),
                        rx.button(
                            "Next",
                            rx.icon("chevron-right", size=16),
                            on_click=AppState.next_admin_orders_page,
                            disabled=AppState.admin_orders_page >= AppState.admin_orders_total_pages,
                            variant="soft",
                            color_scheme="violet",
                            size="2",
                            cursor=rx.cond(
                                AppState.admin_orders_page >= AppState.admin_orders_total_pages,
                                "not-allowed",
                                "pointer",
                            ),
                        ),
                        width="100%",
                        justify="between",
                        align="center",
                        margin_top="1em",
                        padding_x="1em",
                    ),
                    width="100%",
                    spacing="4",
                ),
                padding="1.5em",
                bg="rgba(24, 24, 27, 0.7)",
                border="1px solid rgba(139, 92, 246, 0.25)",
                border_radius="14px",
                width="100%",
            ),
            max_width="100%",
            padding_x=rx.breakpoints(initial="1em", md="4em"),
            margin_left=rx.breakpoints(
                initial="0",
                md=rx.cond(AppState.is_sidebar_open, "18rem", "5rem"),
            ),
            margin_right="0",
            margin_top="0",
            margin_bottom="0",
            padding_y="2em",
            spacing="6",
            width=rx.breakpoints(
                initial="100%",
                md=rx.cond(
                    AppState.is_sidebar_open,
                    "calc(100% - 18rem)",
                    "calc(100% - 5rem)",
                ),
            ),
            box_sizing="border-box",
            transition="all 0.3s ease-in-out",
        ),
        min_height="100vh",
    )