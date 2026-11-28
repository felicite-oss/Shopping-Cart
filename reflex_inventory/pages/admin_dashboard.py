import reflex as rx
from ..state import AppState
from ..components.navbar import navbar
from ..models import Product, Order


def stat_card(title: str, value, icon_name: str, color: str) -> rx.Component:
    return rx.card(
        rx.hstack(
            rx.vstack(
                rx.text(title, size="2", color="gray", weight="medium"),
                rx.heading(value, size="6", weight="bold"),
                spacing="1",
            ),
            rx.spacer(),
            rx.center(
                rx.icon(icon_name, size=22),
                bg=f"var(--{color}-3)",
                color=f"var(--{color}-11)",
                padding="0.7em",
                border_radius="10px",
            ),
            align="center",
            width="100%",
        ),
        padding="1.25em",
    )


def admin_dashboard_page() -> rx.Component:
    return rx.box(
        navbar("dashboard"),
        rx.vstack(
            rx.hstack(
                rx.vstack(
                    rx.heading("Admin Overview", size="6", weight="bold"),
                    rx.text("Real-time snapshot of your inventory and incoming orders.", size="2", color="gray"),
                    spacing="1",
                ),
                rx.spacer(),
                rx.button(
                    rx.icon("refresh-cw", size=15),
                    "Sync Live Data",
                    on_click=AppState.load_data,
                    variant="outline",
                    cursor="pointer",
                ),
                width="100%",
                align="center",
            ),
            rx.grid(
                stat_card("Total Products", AppState.total_products_count, "package", "indigo"),
                stat_card("Low Stock Alerts", AppState.low_stock_count, "triangle-alert", "red"),
                stat_card("Total Orders", AppState.total_orders_count, "shopping-cart", "blue"),
                stat_card("Total Revenue", f"${AppState.total_revenue}", "dollar-sign", "green"),
                columns=rx.breakpoints(initial="1", sm="2", lg="4"),
                spacing="4",
                width="100%",
            ),
            rx.grid(
                # Low Stock Alerts Card
                rx.card(
                    rx.vstack(
                        rx.hstack(
                            rx.heading("Low Stock Alerts", size="4"),
                            rx.spacer(),
                            rx.link("Manage Inventory →", href="/admin/inventory", size="2"),
                            width="100%",
                            align="center",
                        ),
                        rx.divider(),
                        rx.foreach(
                            AppState.low_stock_products,
                            lambda p: rx.hstack(
                                rx.text(p.name, weight="medium", size="2"),
                                rx.spacer(),
                                rx.badge(f"{p.stock} left", color_scheme="red", variant="soft"),
                                width="100%",
                                padding_y="0.3em",
                            ),
                        ),
                        spacing="2",
                        width="100%",
                    ),
                    padding="1.5em",
                ),
                # Recent Orders Card
                rx.card(
                    rx.vstack(
                        rx.hstack(
                            rx.heading("Recent Checkouts", size="4"),
                            rx.spacer(),
                            rx.link("View All Orders →", href="/admin/orders", size="2"),
                            width="100%",
                            align="center",
                        ),
                        rx.divider(),
                        rx.foreach(
                            AppState.recent_orders,
                            lambda o: rx.hstack(
                                rx.vstack(
                                    rx.text(f"Order #{o.id} • {o.username}", weight="medium", size="2"),
                                    rx.text(o.items_summary, size="1", color="gray"),
                                    spacing="0",
                                ),
                                rx.spacer(),
                                rx.text(f"${o.total_price:.2f}", weight="bold", color="green", size="2"),
                                width="100%",
                                padding_y="0.3em",
                            ),
                        ),
                        spacing="2",
                        width="100%",
                    ),
                    padding="1.5em",
                ),
                columns=rx.breakpoints(initial="1", md="2"),
                spacing="4",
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