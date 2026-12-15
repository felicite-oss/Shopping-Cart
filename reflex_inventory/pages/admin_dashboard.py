import reflex as rx
from ..state import AppState
from ..analytics_state import AnalyticsState
from ..components.navbar import navbar


# ── KPI stat card (responsive when sidebar is open) ──
def xp_stat_card(title: str, value, icon_name: str, color: str, tag: str = "") -> rx.Component:
    return rx.box(
        rx.hstack(
            rx.vstack(
                rx.hstack(
                    rx.text(
                        title.upper(),
                        size="1",
                        color="#a1a1aa",
                        weight="bold",
                        letter_spacing="0.06em",
                        white_space="nowrap",
                        overflow="hidden",
                        text_overflow="ellipsis",
                    ),
                    rx.cond(
                        tag != "",
                        rx.badge(
                            tag,
                            color_scheme="violet",
                            variant="solid",
                            size="1",
                            radius="full",
                            flex_shrink="0",
                        ),
                    ),
                    spacing="2",
                    align="center",
                    width="100%",
                    flex_wrap="wrap",
                ),
                rx.heading(
                    value,
                    size=rx.cond(AppState.is_sidebar_open, "5", "7"),
                    weight="bold",
                    color="#fafafa",
                    white_space="nowrap",
                    overflow="hidden",
                    text_overflow="ellipsis",
                ),
                spacing="1",
                align="start",
                min_width="0",
                flex="1",
                width="100%",
            ),
            rx.center(
                rx.icon(
                    icon_name,
                    size=rx.cond(AppState.is_sidebar_open, 18, 24),
                    color="#09090b",
                ),
                bg=f"linear-gradient(135deg, var(--{color}-4), var(--{color}-8))",
                padding=rx.cond(AppState.is_sidebar_open, "0.5em", "0.75em"),
                border_radius="12px",
                box_shadow=f"0 0 22px var(--{color}-7)",
                flex_shrink="0",
            ),
            align="center",
            width="100%",
            spacing="2",
        ),
        padding=rx.cond(AppState.is_sidebar_open, "0.9em", "1.25em"),
        bg="rgba(24, 24, 27, 0.7)",
        border="1px solid rgba(139, 92, 246, 0.2)",
        border_radius="14px",
        min_width="0",
        overflow="hidden",
        transition="all 0.22s ease",
        _hover={
            "transform": "translateY(-3px)",
            "border_color": "rgba(139, 92, 246, 0.6)",
            "box_shadow": "0 10px 30px -10px rgba(139, 92, 246, 0.4)",
        },
    )


# ── Reusable chart card wrapper ──
def chart_card(title: str, subtitle: str, icon_name: str, body: rx.Component) -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.hstack(
                    rx.icon(icon_name, size=18, color="#a78bfa", flex_shrink="0"),
                    rx.vstack(
                        rx.heading(
                            title,
                            size="3",
                            weight="bold",
                            color="#fafafa",
                            letter_spacing="0.05em",
                            white_space="nowrap",
                            overflow="hidden",
                            text_overflow="ellipsis",
                        ),
                        rx.text(
                            subtitle,
                            size="1",
                            color="#71717a",
                            white_space="nowrap",
                            overflow="hidden",
                            text_overflow="ellipsis",
                        ),
                        spacing="0",
                        align="start",
                        min_width="0",
                    ),
                    spacing="2",
                    align="center",
                    min_width="0",
                    flex="1",
                ),
                rx.badge(
                    "● LIVE",
                    color_scheme="green",
                    variant="solid",
                    size="1",
                    radius="full",
                    flex_shrink="0",
                ),
                width="100%",
                align="center",
                spacing="2",
            ),
            rx.box(height="1px", width="100%", bg="rgba(139, 92, 246, 0.25)"),
            rx.box(
                body,
                width="100%",
                min_width="0",
                overflow="hidden",
            ),
            spacing="3",
            width="100%",
            min_width="0",
        ),
        padding=rx.cond(AppState.is_sidebar_open, "1.1em", "1.5em"),
        bg="rgba(24, 24, 27, 0.7)",
        border="1px solid rgba(139, 92, 246, 0.25)",
        border_radius="14px",
        width="100%",
        min_width="0",
        overflow="hidden",
    )


# ── Streaming status bar ──
def stream_status_bar() -> rx.Component:
    return rx.hstack(
        rx.cond(
            AnalyticsState.stream_status == "loading",
            rx.hstack(
                rx.spinner(size="1", color="violet"),
                rx.text("Syncing analytics…", size="2", color="#a1a1aa"),
                spacing="2", align="center",
            ),
        ),
        rx.cond(
            AnalyticsState.stream_status == "streaming",
            rx.hstack(
                rx.icon("wifi", size=14, color="#4ade80"),
                rx.text(
                    "Streaming • Last sync " + AnalyticsState.last_sync_ts,
                    size="2", color="#a1a1aa",
                ),
                spacing="2", align="center",
            ),
        ),
        rx.cond(
            AnalyticsState.stream_status == "error",
            rx.hstack(
                rx.icon("triangle-alert", size=14, color="#f87171"),
                rx.text("Stream error: " + AnalyticsState.stream_error, size="2", color="#f87171"),
                spacing="2", align="center",
            ),
        ),
        rx.cond(
            AnalyticsState.stream_status == "idle",
            rx.hstack(
                rx.icon("circle-dot", size=14, color="#71717a"),
                rx.text("Idle — waiting for first sync…", size="2", color="#71717a"),
                spacing="2", align="center",
            ),
        ),
        rx.spacer(),
        rx.cond(
            AnalyticsState.live_feed_note != "",
            rx.hstack(
                rx.icon("radio", size=12, color="#a78bfa"),
                rx.text(AnalyticsState.live_feed_note, size="1", color="#71717a", no_of_lines=1),
                spacing="1", align="center",
            ),
        ),
        rx.badge(
            "TICKS: " + AnalyticsState.stream_ticks.to_string(),
            color_scheme="violet", variant="outline", size="1", radius="full",
            flex_shrink="0",
        ),
        width="100%",
        padding="0.8em 1.2em",
        bg="rgba(24, 24, 27, 0.7)",
        border="1px solid rgba(139, 92, 246, 0.25)",
        border_radius="12px",
        align="center",
        spacing="3",
        flex_wrap="wrap",
    )


# ── Charts (compact when sidebar is open) ──
def sales_bar_chart() -> rx.Component:
    return rx.recharts.bar_chart(
        rx.recharts.cartesian_grid(stroke_dasharray="3 3", vertical=False, stroke="rgba(139,92,246,0.1)"),
        rx.recharts.x_axis(data_key="day", stroke="#71717a", font_size=10),
        rx.recharts.y_axis(stroke="#71717a", font_size=10, allow_decimals=False, width=30),
        rx.recharts.tooltip(),
        rx.recharts.bar(data_key="sales", fill="#8b5cf6", radius=[6, 6, 0, 0]),
        data=AnalyticsState.sales_chart_data,
        height=rx.cond(AppState.is_sidebar_open, 220, 260),
        margin={"top": 8, "right": 8, "left": -8, "bottom": 0},
    )


def revenue_line_chart() -> rx.Component:
    return rx.recharts.line_chart(
        rx.recharts.cartesian_grid(stroke_dasharray="3 3", vertical=False, stroke="rgba(139,92,246,0.1)"),
        rx.recharts.x_axis(data_key="day", stroke="#71717a", font_size=10),
        rx.recharts.y_axis(stroke="#71717a", font_size=10, width=34),
        rx.recharts.tooltip(),
        rx.recharts.line(
            data_key="revenue",
            stroke="#4ade80",
            stroke_width=3,
            type_="monotone",
            dot={"r": 4},
        ),
        data=AnalyticsState.revenue_chart_data,
        height=rx.cond(AppState.is_sidebar_open, 220, 260),
        margin={"top": 8, "right": 8, "left": -8, "bottom": 0},
    )


def stock_pie_chart() -> rx.Component:
    return rx.recharts.pie_chart(
        rx.recharts.pie(
            data=AnalyticsState.stock_chart_data,
            data_key="value",
            name_key="name",
            cx="50%",
            cy="44%",
            outer_radius=rx.cond(AppState.is_sidebar_open, 68, 84),
            inner_radius=rx.cond(AppState.is_sidebar_open, 38, 48),
            padding_angle=3,
            label=True,
            fill="#8b5cf6",
        ),
        rx.recharts.tooltip(),
        rx.recharts.legend(wrapper_style={"fontSize": "11px"}),
        height=rx.cond(AppState.is_sidebar_open, 230, 260),
        margin={"top": 4, "right": 8, "left": 8, "bottom": 0},
    )


def top_products_bar_chart() -> rx.Component:
    return rx.recharts.bar_chart(
        rx.recharts.cartesian_grid(stroke_dasharray="3 3", vertical=False, stroke="rgba(139,92,246,0.1)"),
        rx.recharts.x_axis(
            data_key="name",
            stroke="#71717a",
            font_size=7,
            interval=0,
            angle=-25,
            text_anchor="end",
            height=55,
        ),
        rx.recharts.y_axis(stroke="#71717a", font_size=8, allow_decimals=False, width=26),
        rx.recharts.tooltip(),
        rx.recharts.bar(data_key="stock", fill="#a78bfa", radius=[6, 6, 0, 0]),
        data=AnalyticsState.top_products_chart_data,
        height=rx.cond(AppState.is_sidebar_open, 220, 260),
        margin={"top": 8, "right": 12, "left": 0, "bottom": 10},
    )


def order_status_pie_chart() -> rx.Component:
    return rx.recharts.pie_chart(
        rx.recharts.pie(
            data=AnalyticsState.status_chart_data,
            data_key="value",
            name_key="name",
            cx="50%",
            cy="44%",
            outer_radius=rx.cond(AppState.is_sidebar_open, 68, 84),
            label=True,
            fill="#f59e0b",
        ),
        rx.recharts.tooltip(),
        rx.recharts.legend(wrapper_style={"fontSize": "11px"}),
        height=rx.cond(AppState.is_sidebar_open, 230, 260),
        margin={"top": 4, "right": 8, "left": 8, "bottom": 0},
    )


def admin_dashboard_page() -> rx.Component:
    return rx.box(
        rx.moment(
            date="2024-01-01",
            interval=3000,
            on_change=AppState.load_data,
            style={"display": "none"},
        ),
        rx.moment(
            date="2024-01-01",
            interval=5000,
            on_change=AnalyticsState.refresh_analytics,
            style={"display": "none"},
        ),

        navbar("dashboard"),
        rx.vstack(
            # ── Header ──
            rx.box(
                rx.hstack(
                    rx.vstack(
                        rx.hstack(
                            rx.badge("● LIVE", color_scheme="green", variant="solid", size="1", radius="full"),
                            rx.badge("ADMIN", color_scheme="violet", variant="solid", size="1", radius="full"),
                            spacing="2",
                        ),
                        rx.heading(
                            "DASHBOARD",
                            size=rx.cond(AppState.is_sidebar_open, "7", "8"),
                            weight="bold",
                            letter_spacing="0.02em",
                            color="#fafafa",
                        ),
                        rx.text("Real-time overview of your fruit inventory and orders.", size="2", color="#a1a1aa"),
                        spacing="2",
                    ),
                    rx.spacer(),
                    rx.hstack(
                        rx.button(
                            rx.icon("rotate-cw", size=14),
                            "Refresh Data",
                            on_click=AppState.load_data,
                            variant="outline",
                            color_scheme="violet",
                            cursor="pointer",
                            border_radius="10px",
                            size="2",
                            flex_shrink="0",
                        ),
                        rx.button(
                            rx.icon("radio", size=14),
                            "Refresh Analytics",
                            on_click=AnalyticsState.refresh_analytics,
                            variant="outline",
                            color_scheme="green",
                            cursor="pointer",
                            border_radius="10px",
                            size="2",
                            flex_shrink="0",
                        ),
                        spacing="2",
                        flex_wrap="wrap",
                    ),
                    width="100%",
                    align="end",
                    spacing="4",
                    flex_wrap="wrap",
                ),
                width="100%",
                padding=rx.cond(AppState.is_sidebar_open, "1.5em", "2.25em 2.5em"),
                border_radius="18px",
                bg="linear-gradient(120deg, #1e1b4b 0%, #4c1d95 50%, #7c3aed 100%)",
                border="1px solid rgba(139, 92, 246, 0.5)",
                box_shadow="0 20px 50px -20px rgba(139, 92, 246, 0.6)",
            ),

            stream_status_bar(),

            # ── KPI Grid: auto-fit so cards never overflow when sidebar is open ──
            rx.grid(
                xp_stat_card("Total Fruits", AppState.total_products_count, "apple", "violet", "INV"),
                xp_stat_card("Low Stock", AppState.low_stock_count, "zap", "orange", "WARN"),
                xp_stat_card("Out of Stock", AppState.out_of_stock_count, "package-x", "gray", "OOS"),
                xp_stat_card("Total Orders", AppState.total_orders_count, "shopping-basket", "blue", "ORD"),
                xp_stat_card("Revenue", f"₱{AppState.total_revenue}", "gem", "green", "REV"),
                columns="repeat(auto-fit, minmax(165px, 1fr))",
                spacing="4",
                width="100%",
            ),

            # ── Analytics Section ──
            rx.vstack(
                rx.hstack(
                    rx.icon("bar-chart-3", size=18, color="#a78bfa"),
                    rx.heading("ANALYTICS", size="5", weight="bold", color="#fafafa", letter_spacing="0.05em"),
                    rx.spacer(),
                    rx.badge("rx.recharts", color_scheme="violet", variant="soft", size="1", radius="full"),
                    rx.badge(
                        "7d Revenue: ₱" + AnalyticsState.total_stream_revenue.to_string(),
                        color_scheme="green", variant="soft", size="1", radius="full",
                    ),
                    width="100%",
                    align="center",
                    flex_wrap="wrap",
                    spacing="2",
                ),
                rx.grid(
                    chart_card("ORDERS (7 DAYS)", "Daily order volume", "shopping-basket", sales_bar_chart()),
                    chart_card("REVENUE (7 DAYS)", "Daily revenue trend", "trending-up", revenue_line_chart()),
                    columns="repeat(auto-fit, minmax(280px, 1fr))",
                    spacing="4",
                    width="100%",
                ),
                rx.grid(
                    chart_card("STOCK DISTRIBUTION", "Products by stock level", "package", stock_pie_chart()),
                    chart_card("TOP PRODUCTS", "Highest inventory items", "layers", top_products_bar_chart()),
                    chart_card("ORDER STATUS", "Breakdown by status", "list-checks", order_status_pie_chart()),
                    columns="repeat(auto-fit, minmax(250px, 1fr))",
                    spacing="4",
                    width="100%",
                ),
                spacing="4",
                width="100%",
            ),

            # ── Split Panels ──
            rx.grid(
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
                            rx.link("→ Manage Inventory", href="/admin/inventory", size="2", color="#a78bfa", weight="bold"),
                            width="100%",
                            align="center",
                        ),
                        rx.box(height="1px", width="100%", bg="rgba(139, 92, 246, 0.25)"),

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
                                            spacing="2", align="center",
                                        ),
                                        rx.spacer(),
                                        rx.badge("0 LEFT", color_scheme="gray", variant="solid", size="1", radius="full"),
                                        width="100%", padding_y="0.4em",
                                    ),
                                ),
                                width="100%", align="start", spacing="1",
                            ),
                            rx.text("No out of stock items.", size="2", color="#4ade80"),
                        ),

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
                                            spacing="2", align="center",
                                        ),
                                        rx.spacer(),
                                        rx.badge(p.stock.to_string() + " LEFT", color_scheme="red", variant="solid", size="1", radius="full"),
                                        width="100%", padding_y="0.4em",
                                    ),
                                ),
                                width="100%", align="start", spacing="1",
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
                    min_width="0",
                ),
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
                                        rx.text(o.username, weight="bold", size="2", color="#fafafa", overflow="hidden", text_overflow="ellipsis"),
                                        spacing="2",
                                        align="center",
                                    ),
                                    rx.text(o.items_summary, size="1", color="#71717a"),
                                    spacing="0",
                                    min_width="0",
                                ),
                                rx.spacer(),
                                rx.text("+₱", o.total_price.to_string(), weight="bold", color="#4ade80", size="3", flex_shrink="0"),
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
                    min_width="0",
                ),
                columns="repeat(auto-fit, minmax(300px, 1fr))",
                spacing="4",
                width="100%",
            ),
            max_width="100%",
            padding_x=rx.breakpoints(
                initial="1em",
                md=rx.cond(AppState.is_sidebar_open, "1.5em", "4em"),
            ),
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