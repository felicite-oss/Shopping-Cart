import reflex as rx
from ..state import AppState
from ..components.navbar import navbar


def xp_stat_card(title: str, value, icon_name: str, color: str, tag: str = "") -> rx.Component:
    return rx.box(
        rx.hstack(
            rx.vstack(
                rx.hstack(
                    rx.text(title.upper(), size="1", color="#a1a1aa", weight="bold", letter_spacing="0.08em"),
                    rx.cond(tag != "", rx.badge(tag, color_scheme="violet", variant="solid", size="1", radius="full")),
                    spacing="2",
                    align="center",
                ),
                rx.heading(value, size="7", weight="bold", color="#fafafa"),
                spacing="1",
            ),
            rx.spacer(),
            rx.center(
                rx.icon(icon_name, size=24, color="#09090b"),
                bg=f"linear-gradient(135deg, var(--{color}-4), var(--{color}-8))",
                padding="0.75em",
                border_radius="12px",
                box_shadow=f"0 0 22px var(--{color}-7)",
            ),
            align="center",
            width="100%",
        ),
        padding="1.25em",
        bg="rgba(24, 24, 27, 0.7)",
        border="1px solid rgba(139, 92, 246, 0.2)",
        border_radius="14px",
        transition="all 0.22s ease",
        _hover={
            "transform": "translateY(-3px)",
            "border_color": "rgba(139, 92, 246, 0.6)",
            "box_shadow": "0 10px 30px -10px rgba(139, 92, 246, 0.4)",
        },
    )


def admin_dashboard_page() -> rx.Component:
    return rx.box(
        rx.moment(
            date="2024-01-01",
            interval=3000,
            on_change=AppState.load_data,
            style={"display": "none"},
        ),
        
        navbar("dashboard"),
        rx.vstack(
            rx.hstack(
                rx.vstack(
                    rx.hstack(
                        rx.badge("● LIVE", color_scheme="green", variant="solid", size="1", radius="full"),
                        rx.badge("ADMIN", color_scheme="violet", variant="solid", size="1", radius="full"),
                        spacing="2",
                    ),
                    rx.heading("DASHBOARD", size="8", weight="bold", letter_spacing="0.02em", color="#fafafa"),
                    rx.text("Real-time overview of your fruit inventory and orders.", size="2", color="#a1a1aa"),
                    spacing="2",
                ),
                rx.spacer(),
                rx.button(
                    rx.icon("rotate-cw", size=15),
                    "Refresh Data",
                    on_click=AppState.load_data,
                    variant="outline",
                    color_scheme="violet",
                    cursor="pointer",
                    border_radius="10px",
                ),
                width="100%",
                align="end",
            ),
            # KPI grid
            rx.grid(
                xp_stat_card("Total Fruits", AppState.total_products_count, "apple", "violet", "INV"),
                xp_stat_card("Low Stock", AppState.low_stock_count, "zap", "orange", "WARN"),
                xp_stat_card("Out of Stock", AppState.out_of_stock_count, "package-x", "gray", "OOS"),
                xp_stat_card("Total Orders", AppState.total_orders_count, "shopping-basket", "blue", "ORD"),
                xp_stat_card("Revenue", f"₱{AppState.total_revenue}", "gem", "green", "REV"),
                columns=rx.breakpoints(initial="1", sm="2", lg="5"),
                spacing="4",
                width="100%",
            ),
            # Split panels
            rx.grid(
                # Stock Alerts (Low & Out of Stock combined visually)
                rx.box(
                    rx.vstack(
                        rx.hstack(
                            rx.hstack(
                                rx.icon("triangle-alert", size=18, color="#f87171"),
                                rx.heading("STOCK ALERTS", size="4", weight="bold", letter_spacing="0.05em"),
                                spacing="2",
                                align="center",
                            ),
                            rx.spacer(),
                            rx.link(
                                "→ Manage Inventory",
                                href="/admin/inventory",
                                size="2",
                                color="#a78bfa",
                                weight="bold",
                            ),
                            width="100%",
                            align="center",
                        ),
                        rx.box(height="1px", width="100%", bg="rgba(139, 92, 246, 0.25)"),
                        
                        # Out of Stock Section
                        rx.cond(
                            AppState.out_of_stock_count > 0,
                            rx.vstack(
                                rx.text("OUT OF STOCK", size="1", color="#a1a1aa", weight="bold", margin_top="0.5em"),
                                rx.foreach(
                                    AppState.out_of_stock_products,
                                    lambda p: rx.hstack(
                                        rx.hstack(
                                            rx.icon("package-x", size=13, color="#a1a1aa"),
                                            rx.text(p.name, weight="bold", size="2", color="#fafafa"),
                                            spacing="2",
                                            align="center",
                                        ),
                                        rx.spacer(),
                                        rx.badge("0 LEFT", color_scheme="gray", variant="solid", size="1", radius="full"),
                                        width="100%",
                                        padding_y="0.4em",
                                    ),
                                ),
                                width="100%",
                                align="start",
                                spacing="1",
                            ),
                            rx.text("No out of stock items.", size="2", color="#4ade80"),
                        ),

                        # Low Stock Section
                        rx.cond(
                            AppState.low_stock_count > 0,
                            rx.vstack(
                                rx.text("LOW STOCK", size="1", color="#a1a1aa", weight="bold", margin_top="0.5em"),
                                rx.foreach(
                                    AppState.low_stock_products,
                                    lambda p: rx.hstack(
                                        rx.hstack(
                                            rx.icon("zap", size=13, color="#f87171"),
                                            rx.text(p.name, weight="bold", size="2", color="#fafafa"),
                                            spacing="2",
                                            align="center",
                                        ),
                                        rx.spacer(),
                                        rx.badge(f"{p.stock} LEFT", color_scheme="red", variant="solid", size="1", radius="full"),
                                        width="100%",
                                        padding_y="0.4em",
                                    ),
                                ),
                                width="100%",
                                align="start",
                                spacing="1",
                            ),
                            rx.fragment(),
                        ),
                        
                        rx.cond(
                            (AppState.out_of_stock_count == 0) & (AppState.low_stock_count == 0),
                            rx.text("All fruits are well stocked.", size="2", color="#4ade80"),
                        ),
                        
                        spacing="3",
                        width="100%",
                    ),
                    padding="1.5em",
                    bg="rgba(24, 24, 27, 0.7)",
                    border="1px solid rgba(248, 113, 113, 0.25)",
                    border_radius="14px",
                ),
                # Recent orders
                rx.box(
                    rx.vstack(
                        rx.hstack(
                            rx.hstack(
                                rx.icon("scroll-text", size=18, color="#a78bfa"),
                                rx.heading("RECENT ORDERS", size="4", weight="bold", letter_spacing="0.05em"),
                                spacing="2",
                                align="center",
                            ),
                            rx.spacer(),
                            rx.link(
                                "→ View All",
                                href="/admin/orders",
                                size="2",
                                color="#a78bfa",
                                weight="bold",
                            ),
                            width="100%",
                            align="center",
                        ),
                        rx.box(height="1px", width="100%", bg="rgba(139, 92, 246, 0.25)"),
                        rx.foreach(
                            AppState.recent_orders,
                            lambda o: rx.hstack(
                                rx.vstack(
                                    rx.hstack(
                                        rx.badge(f"#{o.id}", color_scheme="violet", variant="outline", size="1"),
                                        rx.text(o.username, weight="bold", size="2", color="#fafafa"),
                                        spacing="2",
                                        align="center",
                                    ),
                                    rx.text(o.items_summary, size="1", color="#71717a"),
                                    spacing="0",
                                ),
                                rx.spacer(),
                                # ═══ FIXED: Removed f-string formatting to avoid Var errors ═══
                                rx.text("+₱", o.total_price.to_string(), weight="bold", color="#4ade80", size="3"),
                                width="100%",
                                padding_y="0.4em",
                            ),
                        ),
                        spacing="3",
                        width="100%",
                    ),
                    padding="1.5em",
                    bg="rgba(24, 24, 27, 0.7)",
                    border="1px solid rgba(139, 92, 246, 0.25)",
                    border_radius="14px",
                ),
                columns=rx.breakpoints(initial="1", md="2"),
                spacing="4",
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