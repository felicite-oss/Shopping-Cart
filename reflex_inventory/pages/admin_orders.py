import reflex as rx
from ..state import AppState
from ..components.navbar import navbar
from ..models import Order


# ── Responsive icon helper ──
def _r_icon(icon_name: str, color: str = "#a78bfa",
            initial: str = "13px", sm: str = "14px", md: str = "15px",
            lg: str = "16px", xl: str = "18px") -> rx.Component:
    return rx.icon(
        icon_name,
        color=color,
        size=18,
        width=rx.breakpoints(initial=initial, sm=sm, md=md, lg=lg, xl=xl),
        height=rx.breakpoints(initial=initial, sm=sm, md=md, lg=lg, xl=xl),
        flex_shrink="0",
    )


def status_badge(status: str) -> rx.Component:
    fs = rx.breakpoints(initial="8px", sm="9px", md="10px", lg="11px")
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
        font_size=fs,
        white_space="nowrap",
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
                    width=rx.breakpoints(initial="11px", sm="12px", md="13px", lg="14px"),
                    height=rx.breakpoints(initial="11px", sm="12px", md="13px", lg="14px"),
                    fill=rx.cond(i < rating, "currentColor", "none"),
                    color=rx.cond(i < rating, "#f59e0b", "#3f3f46"),
                )
            ),
            spacing="0",
            align="center",
        ),
        rx.text(
            "Unrated",
            size="1",
            color="#71717a",
            font_size=rx.breakpoints(initial="10px", md="11px"),
        ),
    )


# ═══ MOBILE CARD VIEW (phones only) ═══
def order_card(order: Order) -> rx.Component:
    return rx.box(
        rx.vstack(
            # Top: Order ID + Status + Rating
            rx.hstack(
                rx.badge(
                    f"#{order.id}",
                    color_scheme="violet",
                    variant="outline",
                    size="1",
                    radius="full",
                    font_size="10px",
                ),
                rx.spacer(),
                status_badge(order.status),
                spacing="2",
                align="center",
                width="100%",
                flex_wrap="wrap",
            ),

            # Customer + Date
            rx.hstack(
                rx.center(
                    rx.icon("user", color="#a78bfa", size=16, width="16px", height="16px"),
                    width="32px",
                    height="32px",
                    bg="rgba(139, 92, 246, 0.15)",
                    border_radius="full",
                    flex_shrink="0",
                ),
                rx.vstack(
                    rx.text(
                        order.username,
                        weight="bold",
                        size="3",
                        color="#fafafa",
                        font_size="13px",
                        white_space="normal",
                    ),
                    rx.text(
                        order.created_at,
                        size="1",
                        color="#71717a",
                        font_size="10px",
                    ),
                    spacing="0",
                    align="start",
                    min_width="0",
                ),
                spacing="3",
                align="center",
                width="100%",
            ),

            rx.box(height="1px", width="100%", bg="rgba(139, 92, 246, 0.15)"),

            # Items purchased
            rx.vstack(
                rx.text("ITEMS PURCHASED", size="1", color="#71717a", weight="bold", font_size="9px"),
                rx.text(
                    order.items_summary,
                    color="#d4d4d8",
                    size="2",
                    font_size="11px",
                    white_space="normal",
                    line_height="1.4",
                ),
                spacing="1",
                align="start",
                width="100%",
            ),

            # Total + Rating
            rx.hstack(
                rx.vstack(
                    rx.text("TOTAL", size="1", color="#71717a", weight="bold", font_size="9px"),
                    rx.text(
                        f"₱{order.total_price:.2f}",
                        weight="bold",
                        color="#4ade80",
                        font_family="'JetBrains Mono', monospace",
                        font_size="15px",
                    ),
                    spacing="0",
                    align="start",
                ),
                rx.spacer(),
                rx.vstack(
                    rx.text("RATING", size="1", color="#71717a", weight="bold", font_size="9px"),
                    rating_display(order.rating),
                    spacing="1",
                    align="end",
                ),
                align="end",
                width="100%",
                spacing="2",
            ),

             # Update status selector
            rx.hstack(
                rx.text("Status:", size="1", color="#a1a1aa", weight="bold", font_size="10px", flex_shrink="0"),
                rx.select(
                    ["To Pay", "To Ship", "To Receive", "Complete"],
                    value=order.status,
                    on_change=lambda val: AppState.update_order_status(order.id, val),
                    size="1",
                    width="130px",
                    max_width="140px",
                    font_size="10px",
                    height="24px",
                    padding_x="0.4em",
                    padding_y="0",
                    border_radius="6px",
                ),
                spacing="2",
                align="center",
                width="auto",
            ),
            spacing="3",
            width="100%",
        ),
        padding="1em",
        bg="rgba(24, 24, 27, 0.75)",
        border="1px solid rgba(139, 92, 246, 0.25)",
        border_radius="12px",
        width="100%",
    )


def order_row(order: Order) -> rx.Component:
    return rx.table.row(
        rx.table.cell(
            rx.badge(
                f"#{order.id}",
                color_scheme="violet",
                variant="outline",
                size="1",
                radius="full",
                font_size=rx.breakpoints(initial="9px", md="10px", lg="11px"),
            )
        ),
        rx.table.cell(
            rx.vstack(
                rx.text(
                    order.username,
                    weight="bold",
                    color="#fafafa",
                    size="2",
                    font_size=rx.breakpoints(initial="12px", md="13px", lg="14px"),
                    white_space="nowrap",
                ),
                rx.text(
                    order.created_at,
                    size="1",
                    color="#71717a",
                    font_size=rx.breakpoints(initial="10px", md="11px"),
                    white_space="nowrap",
                ),
                spacing="0",
            )
        ),
        rx.table.cell(
            rx.text(
                order.items_summary,
                color="#a1a1aa",
                size="2",
                font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
            )
        ),
        rx.table.cell(
            rx.text(
                f"₱{order.total_price:.2f}",
                weight="bold",
                color="#4ade80",
                font_family="'JetBrains Mono', monospace",
                font_size=rx.breakpoints(initial="12px", md="13px", lg="14px"),
                white_space="nowrap",
            )
        ),
        rx.table.cell(status_badge(order.status)),
        rx.table.cell(rating_display(order.rating)),
        rx.table.cell(
            rx.select(
                ["To Pay", "To Ship", "To Receive", "Complete"],
                value=order.status,
                on_change=lambda val: AppState.update_order_status(order.id, val),
                size="1",
                width=rx.breakpoints(initial="110px", md="130px"),
                font_size=rx.breakpoints(initial="11px", md="12px"),
                height=rx.breakpoints(initial="28px", md="32px"),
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
            # ── Header ──
            rx.box(
                rx.hstack(
                    rx.vstack(
                        rx.hstack(
                            _r_icon("scroll-text", "#a78bfa", initial="16px", sm="18px", md="20px"),
                            rx.heading(
                                "ORDER MONITORING",
                                size="8",
                                weight="bold",
                                letter_spacing="0.02em",
                                color="#fafafa",
                                font_size=rx.breakpoints(
                                    initial="18px", sm="22px", md="26px", lg="28px", xl="30px"
                                ),
                                line_height="1.1",
                            ),
                            spacing="2",
                            align="center",
                            flex_wrap="wrap",
                        ),
                        rx.text(
                            "Track order statuses, update shipping progress, and view customer ratings.",
                            size="2",
                            color="#a1a1aa",
                            font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                        ),
                        spacing="1",
                    ),
                    rx.spacer(),
                    rx.button(
                        _r_icon("rotate-cw", "#a78bfa", initial="12px", md="14px", lg="15px"),
                        rx.text("Sync", font_size=rx.breakpoints(initial="11px", md="12px", lg="13px")),
                        on_click=AppState.load_data,
                        variant="outline",
                        color_scheme="violet",
                        cursor="pointer",
                        border_radius=rx.breakpoints(initial="8px", md="10px"),
                        height=rx.breakpoints(initial="32px", md="36px"),
                        padding_x=rx.breakpoints(initial="0.6em", md="0.9em"),
                    ),
                    width="100%",
                    align=rx.breakpoints(initial="start", md="end"),
                    flex_wrap="wrap",
                    spacing="3",
                ),
                width="100%",
                padding=rx.breakpoints(
                    initial="1em",
                    sm="1.25em",
                    md="1.5em",
                    lg="1.75em 2em",
                    xl="2.25em 2.5em",
                ),
                border_radius=rx.breakpoints(initial="14px", md="18px"),
                bg="linear-gradient(120deg, #1e1b4b 0%, #4c1d95 50%, #7c3aed 100%)",
                border="1px solid rgba(139, 92, 246, 0.5)",
                box_shadow="0 20px 50px -20px rgba(139, 92, 246, 0.6)",
            ),

            # ── Orders list card ──
            rx.box(
                rx.vstack(
                    # ═══ MOBILE CARD LIST (phones only) ═══
                    rx.vstack(
                        rx.foreach(AppState.paginated_admin_orders, order_card),
                        display=rx.breakpoints(initial="flex", md="none"),
                        width="100%",
                        spacing="3",
                    ),

                    # ═══ TABLET / DESKTOP TABLE (md and up) ═══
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
                            rx.table.body(
                                rx.foreach(AppState.paginated_admin_orders, order_row)
                            ),
                            width="100%",
                            min_width="860px",
                            variant="surface",
                        ),
                        display=rx.breakpoints(initial="none", md="block"),
                        width="100%",
                        overflow_x="auto",
                    ),

                    # ═══ PAGINATION CONTROLS ═══
                    rx.hstack(
                        rx.button(
                            rx.icon(
                                "chevron-left",
                                size=16,
                                width=rx.breakpoints(initial="13px", md="15px", lg="16px"),
                                height=rx.breakpoints(initial="13px", md="15px", lg="16px"),
                            ),
                            rx.text("Previous", font_size=rx.breakpoints(initial="11px", md="12px", lg="13px")),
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
                            height=rx.breakpoints(initial="32px", md="36px"),
                            padding_x=rx.breakpoints(initial="0.6em", md="0.85em"),
                        ),
                        rx.text(
                            "Page "
                            + AppState.admin_orders_page.to_string()
                            + " of "
                            + AppState.admin_orders_total_pages.to_string(),
                            size="2",
                            color="#a1a1aa",
                            weight="medium",
                            font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                        ),
                        rx.button(
                            rx.text("Next", font_size=rx.breakpoints(initial="11px", md="12px", lg="13px")),
                            rx.icon(
                                "chevron-right",
                                size=16,
                                width=rx.breakpoints(initial="13px", md="15px", lg="16px"),
                                height=rx.breakpoints(initial="13px", md="15px", lg="16px"),
                            ),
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
                            height=rx.breakpoints(initial="32px", md="36px"),
                            padding_x=rx.breakpoints(initial="0.6em", md="0.85em"),
                        ),
                        width="100%",
                        justify="between",
                        align="center",
                        margin_top="1em",
                        padding_x=rx.breakpoints(initial="0", md="1em"),
                        flex_wrap="wrap",
                        spacing="2",
                    ),
                    width="100%",
                    spacing="4",
                ),
                padding=rx.breakpoints(initial="1em", sm="1.2em", md="1.4em", lg="1.5em"),
                bg="rgba(24, 24, 27, 0.7)",
                border="1px solid rgba(139, 92, 246, 0.25)",
                border_radius=rx.breakpoints(initial="12px", md="14px"),
                width="100%",
            ),
            max_width="100%",
            padding_x=rx.breakpoints(
                initial="0.75em",
                sm="1em",
                md="1.25em",
                lg=rx.cond(AppState.is_sidebar_open, "1em", "2em"),
            ),
            margin_left=rx.breakpoints(
                initial="0",
                lg=rx.cond(AppState.is_sidebar_open, "18rem", "5rem"),
            ),
            margin_right="0",
            margin_top="0",
            margin_bottom="0",
            padding_y=rx.breakpoints(initial="1em", md="1.5em", lg="2em"),
            spacing=rx.breakpoints(initial="4", md="5", lg="6"),
            width=rx.breakpoints(
                initial="100%",
                lg=rx.cond(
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