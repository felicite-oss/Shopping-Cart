import reflex as rx
from ..state import AppState
from ..components.navbar import navbar
from typing import Dict, Any


# ── Responsive icon helper ──
def _r_icon(icon_name: str, color: str = "#a78bfa",
            initial: str = "12px", sm: str = "13px", md: str = "14px",
            lg: str = "15px", xl: str = "16px") -> rx.Component:
    return rx.icon(
        icon_name,
        color=color,
        size=16,
        width=rx.breakpoints(initial=initial, sm=sm, md=md, lg=lg, xl=xl),
        height=rx.breakpoints(initial=initial, sm=sm, md=md, lg=lg, xl=xl),
        flex_shrink="0",
    )


def status_tab(label: str, icon_name: str) -> rx.Component:
    is_active = AppState.current_order_tab == label

    return rx.hstack(
        rx.icon(
            icon_name,
            color=rx.cond(is_active, "#a78bfa", "#71717a"),
            size=14,
            width=rx.breakpoints(initial="11px", sm="12px", md="13px", lg="14px"),
            height=rx.breakpoints(initial="11px", sm="12px", md="13px", lg="14px"),
            flex_shrink="0",
        ),
        rx.text(
            label,
            size="1",
            white_space="nowrap",
            weight=rx.cond(is_active, "bold", "medium"),
            color=rx.cond(is_active, "#fafafa", "#a1a1aa"),
            font_size=rx.breakpoints(initial="10px", sm="11px", md="12px", lg="12px"),
        ),
        spacing="1",
        padding=rx.breakpoints(
            initial="0.5em 0.55em",
            sm="0.6em 0.65em",
            md="0.7em 0.5em",
            lg="0.75em 0.6em",
        ),
        border_bottom=rx.cond(is_active, "2px solid #8b5cf6", "2px solid transparent"),
        cursor="pointer",
        _hover={"bg": "rgba(139, 92, 246, 0.05)"},
        transition="all 0.2s ease",
        on_click=lambda: AppState.set_current_order_tab(label),
        flex="1",
        justify="center",
        align="center",
        min_width="max-content",
        border_radius=rx.breakpoints(initial="6px", md="0"),
    )


def rating_stars(value) -> rx.Component:
    val = value.to(int)
    return rx.hstack(
        rx.foreach(
            range(5),
            lambda i: rx.icon(
                "star",
                size=11,
                width=rx.breakpoints(initial="9px", sm="10px", md="11px", lg="12px"),
                height=rx.breakpoints(initial="9px", sm="10px", md="11px", lg="12px"),
                fill=rx.cond(i < val, "currentColor", "none"),
                color=rx.cond(i < val, "#f59e0b", "#3f3f46"),
            ),
        ),
        spacing="0",
    )


def rate_dialog() -> rx.Component:
    return rx.dialog.root(
        rx.dialog.content(
            rx.vstack(
                rx.hstack(
                    rx.center(
                        rx.icon(
                            "star",
                            color="#09090b",
                            size=20,
                            width=rx.breakpoints(initial="14px", sm="16px", md="18px", lg="20px"),
                            height=rx.breakpoints(initial="14px", sm="16px", md="18px", lg="20px"),
                        ),
                        bg="linear-gradient(135deg, #f59e0b, #d97706)",
                        padding=rx.breakpoints(initial="0.45em", md="0.6em"),
                        border_radius=rx.breakpoints(initial="8px", md="10px"),
                        flex_shrink="0",
                    ),
                    rx.vstack(
                        rx.text(
                            "RATE YOUR ORDER",
                            size="4",
                            weight="bold",
                            color="#fafafa",
                            letter_spacing="0.04em",
                            font_size=rx.breakpoints(initial="13px", sm="14px", md="16px", lg="18px"),
                        ),
                        rx.text(
                            "How was your fruit? Tap a star.",
                            size="1",
                            color="#a1a1aa",
                            font_size=rx.breakpoints(initial="10px", md="11px", lg="12px"),
                        ),
                        spacing="0",
                        align="start",
                    ),
                    spacing="3",
                    align="center",
                    width="100%",
                ),
                rx.hstack(
                    rx.foreach(
                        range(5),
                        lambda i: rx.icon(
                            "star",
                            cursor="pointer",
                            size=38,
                            width=rx.breakpoints(initial="26px", sm="30px", md="34px", lg="38px"),
                            height=rx.breakpoints(initial="26px", sm="30px", md="34px", lg="38px"),
                            color=rx.cond(i < AppState.rating_value, "#f59e0b", "#3f3f46"),
                            fill=rx.cond(i < AppState.rating_value, "currentColor", "none"),
                            on_click=lambda: AppState.set_rating_value(i + 1),
                            transition="all 0.15s ease",
                            _hover={"transform": "scale(1.15)"},
                        ),
                    ),
                    spacing=rx.breakpoints(initial="1", md="2"),
                    justify="center",
                    width="100%",
                    padding_y=rx.breakpoints(initial="0.8em", md="1.2em"),
                ),
                rx.text(
                    rx.cond(
                        AppState.rating_value == 0, "Select a rating",
                        rx.cond(
                            AppState.rating_value == 1, "😞 Poor",
                            rx.cond(
                                AppState.rating_value == 2, "😐 Fair",
                                rx.cond(
                                    AppState.rating_value == 3, "🙂 Good",
                                    rx.cond(AppState.rating_value == 4, "😃 Very Good", "🤩 Excellent!"),
                                ),
                            ),
                        ),
                    ),
                    size="2",
                    color=rx.cond(AppState.rating_value > 0, "#f59e0b", "#71717a"),
                    weight="bold",
                    text_align="center",
                    width="100%",
                    font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                ),
                rx.hstack(
                    rx.button(
                        "Cancel",
                        variant="soft",
                        color_scheme="gray",
                        on_click=AppState.close_rate_modal,
                        cursor="pointer",
                        font_size=rx.breakpoints(initial="11px", md="12px"),
                        height=rx.breakpoints(initial="32px", md="36px"),
                    ),
                    rx.button(
                        rx.icon(
                            "send",
                            size=14,
                            width=rx.breakpoints(initial="11px", md="12px", lg="14px"),
                            height=rx.breakpoints(initial="11px", md="12px", lg="14px"),
                        ),
                        "SUBMIT RATING",
                        on_click=AppState.submit_rating,
                        disabled=AppState.rating_value == 0,
                        bg="linear-gradient(135deg, #f59e0b, #d97706)",
                        color="white",
                        weight="bold",
                        cursor="pointer",
                        box_shadow="0 0 18px rgba(245, 158, 11, 0.35)",
                        font_size=rx.breakpoints(initial="11px", md="12px"),
                        height=rx.breakpoints(initial="32px", md="36px"),
                    ),
                    spacing="3",
                    justify="end",
                    width="100%",
                    margin_top="1em",
                    flex_wrap="wrap",
                ),
                spacing="2",
                width="100%",
            ),
            max_width="min(92vw, 420px)",
            width="100%",
            bg="rgba(24, 24, 27, 0.98)",
            border="1px solid rgba(245, 158, 11, 0.35)",
            border_radius=rx.breakpoints(initial="12px", md="16px"),
            padding=rx.breakpoints(initial="1em", md="1.4em", lg="1.6em"),
        ),
        open=AppState.is_rate_open,
        on_open_change=AppState.set_is_rate_open,
    )


def contact_dialog() -> rx.Component:
    return rx.dialog.root(
        rx.dialog.content(
            rx.vstack(
                rx.hstack(
                    rx.center(
                        rx.icon(
                            "message-square",
                            color="#09090b",
                            size=20,
                            width=rx.breakpoints(initial="14px", sm="16px", md="18px", lg="20px"),
                            height=rx.breakpoints(initial="14px", sm="16px", md="18px", lg="20px"),
                        ),
                        bg="linear-gradient(135deg, #8b5cf6, #7c3aed)",
                        padding=rx.breakpoints(initial="0.45em", md="0.6em"),
                        border_radius=rx.breakpoints(initial="8px", md="10px"),
                        flex_shrink="0",
                    ),
                    rx.vstack(
                        rx.text(
                            "CONTACT SELLER",
                            size="4",
                            weight="bold",
                            color="#fafafa",
                            letter_spacing="0.04em",
                            font_size=rx.breakpoints(initial="13px", sm="14px", md="16px", lg="18px"),
                        ),
                        rx.text(
                            "Order #" + AppState.contact_order_id.to_string(),
                            size="1",
                            color="#a1a1aa",
                            font_size=rx.breakpoints(initial="10px", md="11px", lg="12px"),
                        ),
                        spacing="0",
                        align="start",
                    ),
                    spacing="3",
                    align="center",
                    width="100%",
                ),
                rx.text_area(
                    placeholder="Type your message here...",
                    value=AppState.contact_message,
                    on_change=AppState.set_contact_message,
                    width="100%",
                    height=rx.breakpoints(initial="95px", sm="105px", md="115px", lg="120px"),
                    margin_top=rx.breakpoints(initial="0.6em", md="1em"),
                    bg="rgba(0,0,0,0.2)",
                    border="1px solid rgba(139, 92, 246, 0.3)",
                    color="#fafafa",
                    font_size=rx.breakpoints(initial="12px", md="13px"),
                    _focus={"border_color": "#8b5cf6", "box_shadow": "0 0 0 1px #8b5cf6"},
                ),
                rx.hstack(
                    rx.button(
                        "Cancel",
                        variant="soft",
                        color_scheme="gray",
                        on_click=AppState.close_contact_modal,
                        cursor="pointer",
                        font_size=rx.breakpoints(initial="11px", md="12px"),
                        height=rx.breakpoints(initial="32px", md="36px"),
                    ),
                    rx.button(
                        rx.icon(
                            "send",
                            size=14,
                            width=rx.breakpoints(initial="11px", md="12px", lg="14px"),
                            height=rx.breakpoints(initial="11px", md="12px", lg="14px"),
                        ),
                        "SEND MESSAGE",
                        on_click=AppState.send_message,
                        disabled=AppState.contact_message == "",
                        bg="linear-gradient(135deg, #8b5cf6, #7c3aed)",
                        color="white",
                        weight="bold",
                        cursor="pointer",
                        box_shadow="0 0 18px rgba(139, 92, 246, 0.35)",
                        font_size=rx.breakpoints(initial="11px", md="12px"),
                        height=rx.breakpoints(initial="32px", md="36px"),
                    ),
                    spacing="3",
                    justify="end",
                    width="100%",
                    margin_top="1em",
                    flex_wrap="wrap",
                ),
                spacing="2",
                width="100%",
            ),
            max_width="min(92vw, 420px)",
            width="100%",
            bg="rgba(24, 24, 27, 0.98)",
            border="1px solid rgba(139, 92, 246, 0.35)",
            border_radius=rx.breakpoints(initial="12px", md="16px"),
            padding=rx.breakpoints(initial="1em", md="1.4em", lg="1.6em"),
        ),
        open=AppState.is_contact_open,
        on_open_change=AppState.set_is_contact_open,
    )


# ═══ SHARED ORDER ACTION BUTTONS (used in both card & table) ═══
def order_actions(order: Dict[str, Any], mobile: bool = False) -> rx.Component:
    fs = "11px" if mobile else rx.breakpoints(initial="10px", md="11px", lg="12px")
    h = "30px" if mobile else rx.breakpoints(initial="26px", md="28px", lg="30px")
    return rx.hstack(
        # "To Pay" -> Cancel
        rx.cond(
            order["status"] == "To Pay",
            rx.button(
                "Cancel",
                variant="outline",
                color_scheme="red",
                size="1",
                on_click=lambda: AppState.open_cancel_modal(order["id"]),
                cursor="pointer",
                font_size=fs,
                height=h,
            ),
        ),
        # "To Ship" & "To Receive" -> Message
        rx.cond(
            (order["status"] == "To Ship") | (order["status"] == "To Receive"),
            rx.button(
                rx.icon(
                    "message-square",
                    size=14,
                    width=rx.breakpoints(initial="11px", md="12px", lg="14px"),
                    height=rx.breakpoints(initial="11px", md="12px", lg="14px"),
                ),
                "Message",
                variant="soft",
                color_scheme="violet",
                size="1",
                on_click=lambda: AppState.open_contact_modal(order["id"]),
                cursor="pointer",
                font_size=fs,
                height=h,
            ),
        ),
        # "To Receive" -> Received
        rx.cond(
            order["status"] == "To Receive",
            rx.button(
                "Received",
                size="1",
                bg="linear-gradient(135deg, #22c55e, #16a34a)",
                color="white",
                weight="bold",
                cursor="pointer",
                on_click=lambda: AppState.mark_as_received(order["id"]),
                font_size=fs,
                height=h,
            ),
        ),
        # "To Rate" -> Rate
        rx.cond(
            order["status"] == "To Rate",
            rx.button(
                "Rate",
                size="1",
                bg="linear-gradient(135deg, #f59e0b, #d97706)",
                color="white",
                weight="bold",
                cursor="pointer",
                on_click=lambda: AppState.open_rate_modal(order["id"]),
                font_size=fs,
                height=h,
            ),
        ),
        # "Complete" or "Cancelled" -> Buy Again
        rx.cond(
            (order["status"] == "Complete") | (order["status"] == "Cancelled"),
            rx.button(
                "Buy Again",
                size="1",
                variant="soft",
                color_scheme=rx.cond(order["status"] == "Complete", "green", "gray"),
                cursor="pointer",
                on_click=lambda: AppState.buy_again(order["id"]),
                font_size=fs,
                height=h,
            ),
        ),
        spacing="2",
        justify="end" if not mobile else "start",
        width="100%",
        flex_wrap="wrap",
    )


# ═══ MOBILE CARD VIEW (phones only) ═══
def order_card(order: Dict[str, Any]) -> rx.Component:
    return rx.box(
        rx.vstack(
            # Top: Order ID + date + Status
            rx.hstack(
                rx.badge(
                    "#" + order["id"].to_string(),
                    color_scheme="violet",
                    variant="outline",
                    size="1",
                    radius="full",
                    font_size="10px",
                ),
                rx.text(
                    order["created_at"],
                    size="1",
                    color="#71717a",
                    font_size="10px",
                ),
                rx.spacer(),
                rx.badge(
                    order["status"],
                    color_scheme=rx.cond(
                        order["status"] == "To Pay", "orange",
                        rx.cond(
                            order["status"] == "To Ship", "blue",
                            rx.cond(
                                order["status"] == "To Receive", "violet",
                                rx.cond(
                                    order["status"] == "To Rate", "amber",
                                    rx.cond(order["status"] == "Cancelled", "red", "green"),
                                ),
                            ),
                        ),
                    ),
                    variant="solid",
                    size="1",
                    radius="full",
                    font_size="9px",
                    white_space="nowrap",
                ),
                width="100%",
                align="center",
                spacing="2",
                flex_wrap="wrap",
            ),

            rx.box(height="1px", width="100%", bg="rgba(139, 92, 246, 0.15)"),

            # Items
            rx.vstack(
                rx.text("ITEMS", size="1", color="#71717a", weight="bold", font_size="9px"),
                rx.text(
                    order["items_display"],
                    size="2",
                    color="#fafafa",
                    white_space="pre-wrap",
                    font_family="'JetBrains Mono', monospace",
                    font_size="11px",
                    line_height="1.45",
                ),
                spacing="1",
                align="start",
                width="100%",
            ),

            # Shipping Details
            rx.vstack(
                rx.text("SHIPPING", size="1", color="#71717a", weight="bold", font_size="9px"),
                rx.hstack(
                    _r_icon("map-pin", "#71717a", initial="11px", md="12px"),
                    rx.text(order["shipping_name"], size="1", color="#a1a1aa", weight="bold", font_size="11px"),
                    spacing="1",
                    align="center",
                ),
                rx.text(order["shipping_address"], size="1", color="#71717a", font_size="11px", white_space="normal"),
                rx.hstack(
                    _r_icon("phone", "#71717a", initial="11px", md="12px"),
                    rx.text(order["shipping_phone"], size="1", color="#71717a", font_size="11px"),
                    spacing="1",
                    align="center",
                ),
                spacing="1",
                align="start",
                width="100%",
            ),

            rx.box(height="1px", width="100%", bg="rgba(139, 92, 246, 0.15)"),

            # Payment + Rating
            rx.vstack(
                rx.hstack(
                    rx.text(
                        order["payment_status"],
                        size="1",
                        color=rx.cond(
                            (order["status"] != "To Pay") & (order["status"] != "Cancelled"),
                            "#4ade80",
                            "#a1a1aa",
                        ),
                        weight="bold",
                        font_size="11px",
                    ),
                    rx.spacer(),
                    rx.cond(order["rating"].to(int) > 0, rating_stars(order["rating"])),
                    width="100%",
                    align="center",
                    spacing="2",
                ),
                rx.cond(
                    order["status"] == "Cancelled",
                    rx.text(
                        order["cancellation_details"],
                        size="1",
                        color="#f87171",
                        weight="medium",
                        font_size="10px",
                        white_space="normal",
                    ),
                ),
                spacing="1",
                align="start",
                width="100%",
            ),

            # Total
            rx.hstack(
                rx.text("TOTAL", size="1", color="#71717a", weight="bold", font_size="9px"),
                rx.spacer(),
                rx.text(
                    order["total_price"],
                    weight="bold",
                    size="3",
                    color="#4ade80",
                    font_size="17px",
                    font_family="'JetBrains Mono', monospace",
                ),
                width="100%",
                align="center",
            ),

            # Actions
            order_actions(order, mobile=True),

            spacing="3",
            width="100%",
        ),
        padding="0.9em",
        bg="rgba(24, 24, 27, 0.75)",
        border="1px solid rgba(139, 92, 246, 0.25)",
        border_radius="12px",
        width="100%",
    )


def order_row(order: Dict[str, Any]) -> rx.Component:
    return rx.table.row(
        # 1. Order Info
        rx.table.cell(
            rx.vstack(
                rx.badge(
                    "#" + order['id'].to_string(),
                    color_scheme="violet",
                    variant="outline",
                    size="1",
                    radius="full",
                    font_size=rx.breakpoints(initial="9px", md="10px", lg="11px"),
                ),
                rx.text(
                    order['created_at'],
                    size="1",
                    color="#71717a",
                    font_size=rx.breakpoints(initial="10px", md="11px"),
                    white_space="nowrap",
                ),
                spacing="1",
                align="start",
            )
        ),
        # 2. Items
        rx.table.cell(
            rx.text(
                order["items_display"],
                size="2",
                color="#fafafa",
                white_space="pre-wrap",
                font_family="'JetBrains Mono', monospace",
                font_size=rx.breakpoints(initial="11px", md="12px", lg="12px"),
            )
        ),
        # 3. Shipping Details
        rx.table.cell(
            rx.vstack(
                rx.hstack(
                    _r_icon("map-pin", "#71717a"),
                    rx.text(
                        order['shipping_name'],
                        size="1",
                        color="#a1a1aa",
                        weight="bold",
                        font_size=rx.breakpoints(initial="10px", md="11px"),
                    ),
                    spacing="1",
                    align="center",
                ),
                rx.text(
                    order['shipping_address'],
                    size="1",
                    color="#71717a",
                    font_size=rx.breakpoints(initial="10px", md="11px"),
                    white_space="normal",
                ),
                rx.hstack(
                    _r_icon("phone", "#71717a"),
                    rx.text(
                        order["shipping_phone"],
                        size="1",
                        color="#71717a",
                        font_size=rx.breakpoints(initial="10px", md="11px"),
                    ),
                    spacing="1",
                    align="center",
                ),
                spacing="1",
                align="start",
            )
        ),
        # 4. Status, Payment & Rating
        rx.table.cell(
            rx.vstack(
                rx.hstack(
                    rx.badge(
                        order["status"],
                        color_scheme=rx.cond(
                            order["status"] == "To Pay", "orange",
                            rx.cond(
                                order["status"] == "To Ship", "blue",
                                rx.cond(
                                    order["status"] == "To Receive", "violet",
                                    rx.cond(
                                        order["status"] == "To Rate", "amber",
                                        rx.cond(order["status"] == "Cancelled", "red", "green"),
                                    ),
                                ),
                            ),
                        ),
                        variant="solid",
                        size="1",
                        radius="full",
                        font_size=rx.breakpoints(initial="9px", md="10px"),
                    ),
                    rx.cond(order["rating"].to(int) > 0, rating_stars(order["rating"])),
                    spacing="2",
                    align="center",
                    flex_wrap="wrap",
                ),
                rx.text(
                    order["payment_status"],
                    size="1",
                    color=rx.cond(
                        (order["status"] != "To Pay") & (order["status"] != "Cancelled"),
                        "#4ade80",
                        "#a1a1aa",
                    ),
                    weight="bold",
                    font_size=rx.breakpoints(initial="10px", md="11px"),
                ),
                rx.cond(
                    order["status"] == "Cancelled",
                    rx.text(
                        order["cancellation_details"],
                        size="1",
                        color="#f87171",
                        weight="medium",
                        margin_top="0.2em",
                        font_size=rx.breakpoints(initial="10px", md="11px"),
                    ),
                ),
                spacing="1",
                align="start",
            )
        ),
        # 5. Total Price
        rx.table.cell(
            rx.text(
                order['total_price'],
                weight="bold",
                size="3",
                color="#4ade80",
                font_size=rx.breakpoints(initial="12px", md="13px", lg="14px"),
                white_space="nowrap",
            )
        ),
        # 6. Actions
        rx.table.cell(order_actions(order, mobile=False)),
        align="center",
    )


def my_orders_page() -> rx.Component:
    return rx.box(
        rx.moment(
            date="2024-01-01",
            interval=3000,
            on_change=AppState.load_data,
            style={"display": "none"},
        ),

        navbar("my_orders"),
        rx.vstack(
            # ── Header ──
            rx.hstack(
                rx.vstack(
                    rx.hstack(
                        _r_icon("package-check", "#a78bfa", initial="16px", sm="18px", md="20px"),
                        rx.heading(
                            "MY ORDERS",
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
                        "Track your orders and manage your purchases.",
                        size="2",
                        color="#a1a1aa",
                        font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                    ),
                    spacing="1",
                ),
                rx.spacer(),
                rx.link(
                    rx.button(
                        rx.icon(
                            "arrow-left",
                            size=15,
                            width=rx.breakpoints(initial="12px", md="14px", lg="15px"),
                            height=rx.breakpoints(initial="12px", md="14px", lg="15px"),
                        ),
                        rx.text(
                            "CONTINUE SHOPPING",
                            font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                        ),
                        variant="outline",
                        color_scheme="violet",
                        cursor="pointer",
                        border_radius=rx.breakpoints(initial="8px", md="10px"),
                        height=rx.breakpoints(initial="32px", md="36px"),
                        padding_x=rx.breakpoints(initial="0.6em", md="0.9em"),
                    ),
                    href="/store",
                    underline="none",
                ),
                width="100%",
                align=rx.breakpoints(initial="start", md="center"),
                margin_bottom=rx.breakpoints(initial="0.75em", md="1em"),
                spacing="3",
                flex_wrap="wrap",
            ),

            # ── Status Tabs ──
            rx.box(
                rx.hstack(
                    status_tab("All", "layout-list"),
                    status_tab("To Pay", "credit-card"),
                    status_tab("To Ship", "package"),
                    status_tab("To Receive", "truck"),
                    status_tab("To Rate", "star"),
                    status_tab("Completed", "circle-check"),
                    status_tab("Cancelled", "circle-x"),
                    width="100%",
                    flex_wrap="wrap",
                    spacing="0",
                    align="center",
                ),
                width="100%",
                bg="rgba(24, 24, 27, 0.5)",
                border="1px solid rgba(139, 92, 246, 0.15)",
                border_radius=rx.breakpoints(initial="8px", md="10px"),
                padding_x=rx.breakpoints(initial="0.35em", md="0.75em", lg="1em"),
                margin_bottom=rx.breakpoints(initial="1em", md="1.5em"),
                overflow_x="auto",
            ),

            # ── Orders List ──
            rx.cond(
                AppState.my_orders_with_items.length() > 0,
                rx.box(
                    rx.vstack(
                        # ═══ MOBILE CARD LIST (phones only) ═══
                        rx.vstack(
                            rx.foreach(AppState.paginated_my_orders, order_card),
                            display=rx.breakpoints(initial="flex", md="none"),
                            width="100%",
                            spacing="3",
                        ),

                        # ═══ TABLET / DESKTOP TABLE (md and up) ═══
                        rx.box(
                            rx.table.root(
                                rx.table.header(
                                    rx.table.row(
                                        rx.table.column_header_cell("Order Info"),
                                        rx.table.column_header_cell("Items"),
                                        rx.table.column_header_cell("Shipping Details"),
                                        rx.table.column_header_cell("Status / Payment"),
                                        rx.table.column_header_cell("Total"),
                                        rx.table.column_header_cell("Actions", text_align="right"),
                                    )
                                ),
                                rx.table.body(
                                    rx.foreach(
                                        AppState.paginated_my_orders,
                                        lambda order: order_row(order)
                                    )
                                ),
                                width="100%",
                                min_width="900px",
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
                                rx.text(
                                    "Previous",
                                    font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                                ),
                                on_click=AppState.prev_page,
                                disabled=AppState.current_page == 1,
                                variant="soft",
                                color_scheme="violet",
                                size="2",
                                cursor=rx.cond(AppState.current_page == 1, "not-allowed", "pointer"),
                                height=rx.breakpoints(initial="32px", md="36px"),
                                padding_x=rx.breakpoints(initial="0.6em", md="0.85em"),
                            ),
                            rx.text(
                                "Page "
                                + AppState.current_page.to_string()
                                + " of "
                                + AppState.total_pages.to_string(),
                                size="2",
                                color="#a1a1aa",
                                weight="medium",
                                font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                            ),
                            rx.button(
                                rx.text(
                                    "Next",
                                    font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                                ),
                                rx.icon(
                                    "chevron-right",
                                    size=16,
                                    width=rx.breakpoints(initial="13px", md="15px", lg="16px"),
                                    height=rx.breakpoints(initial="13px", md="15px", lg="16px"),
                                ),
                                on_click=AppState.next_page,
                                disabled=AppState.current_page >= AppState.total_pages,
                                variant="soft",
                                color_scheme="violet",
                                size="2",
                                cursor=rx.cond(
                                    AppState.current_page >= AppState.total_pages,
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
                    padding=rx.breakpoints(
                        initial="1em", sm="1.2em", md="1.4em", lg="1.5em"
                    ),
                    bg="rgba(24, 24, 27, 0.7)",
                    border="1px solid rgba(139, 92, 246, 0.25)",
                    border_radius=rx.breakpoints(initial="12px", md="14px"),
                    width="100%",
                ),
                # ── Empty State ──
                rx.center(
                    rx.vstack(
                        rx.center(
                            rx.icon(
                                "package-x",
                                color="#71717a",
                                size=40,
                                width=rx.breakpoints(initial="28px", sm="34px", md="40px"),
                                height=rx.breakpoints(initial="28px", sm="34px", md="40px"),
                            ),
                            bg="rgba(139, 92, 246, 0.12)",
                            padding=rx.breakpoints(initial="0.9em", md="1.2em"),
                            border_radius="full",
                        ),
                        rx.heading(
                            "NO ORDERS YET",
                            size="5",
                            weight="bold",
                            color="#a1a1aa",
                            font_size=rx.breakpoints(initial="16px", md="18px", lg="20px"),
                        ),
                        rx.text(
                            "You haven't made any purchases yet.",
                            size="2",
                            color="#71717a",
                            font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                            text_align="center",
                        ),
                        rx.link(
                            rx.button(
                                "START SHOPPING",
                                size="3",
                                margin_top="0.5em",
                                bg="linear-gradient(135deg, #8b5cf6, #7c3aed)",
                                color="white",
                                weight="bold",
                                border_radius=rx.breakpoints(initial="8px", md="10px"),
                                font_size=rx.breakpoints(initial="12px", md="13px", lg="14px"),
                                height=rx.breakpoints(initial="36px", md="42px"),
                                padding_x=rx.breakpoints(initial="0.9em", md="1.2em"),
                            ),
                            href="/store",
                            underline="none",
                        ),
                        align="center",
                        spacing="2",
                    ),
                    padding_y=rx.breakpoints(initial="3em", md="4em", lg="5em"),
                    width="100%",
                ),
            ),

            rate_dialog(),
            contact_dialog(),

            # ═══ CANCEL CONFIRMATION DIALOG ═══
            rx.alert_dialog.root(
                rx.alert_dialog.content(
                    rx.alert_dialog.title(
                        "Cancel Order",
                        font_size=rx.breakpoints(initial="16px", md="18px"),
                    ),
                    rx.alert_dialog.description(
                        "Are you sure you want to cancel this order? This action cannot be undone.",
                        size="2",
                        font_size=rx.breakpoints(initial="12px", md="13px"),
                    ),
                    rx.hstack(
                        rx.alert_dialog.cancel(
                            rx.button(
                                "No, Keep Order",
                                variant="soft",
                                color_scheme="gray",
                                cursor="pointer",
                                on_click=AppState.close_cancel_modal,
                                font_size=rx.breakpoints(initial="11px", md="12px"),
                                height=rx.breakpoints(initial="32px", md="36px"),
                            )
                        ),
                        rx.alert_dialog.action(
                            rx.button(
                                "Yes, Cancel Order",
                                color_scheme="red",
                                on_click=AppState.cancel_order,
                                cursor="pointer",
                                font_size=rx.breakpoints(initial="11px", md="12px"),
                                height=rx.breakpoints(initial="32px", md="36px"),
                            )
                        ),
                        spacing="3",
                        justify="end",
                        margin_top="1.2em",
                        flex_wrap="wrap",
                    ),
                    width="100%",
                    max_width="min(92vw, 460px)",
                    padding=rx.breakpoints(initial="1em", md="1.5em"),
                    border_radius=rx.breakpoints(initial="12px", md="14px"),
                ),
                open=AppState.is_cancel_open,
                on_open_change=AppState.close_cancel_modal,
            ),

            max_width="100%",
            padding_x=rx.breakpoints(
                initial="0.75em",
                sm="1em",
                md="1.25em",
                lg=rx.cond(
                    AppState.role != "admin",
                    rx.cond(AppState.is_sidebar_open, "1em", "2em"),
                    "1em",
                ),
            ),
            margin_left=rx.breakpoints(
                initial="0",
                lg=rx.cond(
                    AppState.role != "admin",
                    rx.cond(AppState.is_sidebar_open, "18rem", "5rem"),
                    "0",
                ),
            ),
            margin_right="0",
            margin_top="0",
            margin_bottom="0",
            padding_y=rx.breakpoints(initial="1em", md="1.5em", lg="2em"),
            spacing=rx.breakpoints(initial="4", md="5", lg="6"),
            width=rx.breakpoints(
                initial="100%",
                lg=rx.cond(
                    AppState.role != "admin",
                    rx.cond(
                        AppState.is_sidebar_open,
                        "calc(100% - 18rem)",
                        "calc(100% - 5rem)",
                    ),
                    "100%",
                ),
            ),
            box_sizing="border-box",
            transition="all 0.3s ease-in-out",
        ),
        min_height="100vh",
    )