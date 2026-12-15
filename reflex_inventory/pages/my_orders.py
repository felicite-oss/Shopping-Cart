import reflex as rx
from ..state import AppState
from ..components.navbar import navbar
from typing import Dict, Any


def status_tab(label: str, icon_name: str) -> rx.Component:
    is_active = AppState.current_order_tab == label

    return rx.hstack(
        rx.icon(
            icon_name,
            size=14,
            color=rx.cond(is_active, "#a78bfa", "#71717a"),
            flex_shrink="0",
        ),
        rx.text(
            label,
            size="1",
            font_size="12px",
            white_space="nowrap",
            weight=rx.cond(is_active, "bold", "medium"),
            color=rx.cond(is_active, "#fafafa", "#a1a1aa"),
        ),
        spacing="1",
        padding="0.75em 0.4em",
        border_bottom=rx.cond(is_active, "2px solid #8b5cf6", "2px solid transparent"),
        cursor="pointer",
        _hover={"bg": "rgba(139, 92, 246, 0.05)"},
        transition="all 0.2s ease",
        on_click=lambda: AppState.set_current_order_tab(label),
        flex="1",
        justify="center",
        align="center",
        min_width="max-content",
    )


def rating_stars(value) -> rx.Component:
    val = value.to(int)
    return rx.hstack(
        rx.foreach(
            range(5),
            lambda i: rx.icon(
                "star",
                size=11,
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
                        rx.icon("star", size=20, color="#09090b"),
                        bg="linear-gradient(135deg, #f59e0b, #d97706)",
                        padding="0.6em",
                        border_radius="10px",
                        flex_shrink="0",
                    ),
                    rx.vstack(
                        rx.text("RATE YOUR ORDER", size="4", weight="bold", color="#fafafa", letter_spacing="0.04em"),
                        rx.text("How was your fruit? Tap a star.", size="1", color="#a1a1aa"),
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
                            size=38,
                            cursor="pointer",
                            color=rx.cond(i < AppState.rating_value, "#f59e0b", "#3f3f46"),
                            fill=rx.cond(i < AppState.rating_value, "currentColor", "none"),
                            on_click=lambda: AppState.set_rating_value(i + 1),
                            transition="all 0.15s ease",
                            _hover={"transform": "scale(1.15)"},
                        ),
                    ),
                    spacing="2",
                    justify="center",
                    width="100%",
                    padding_y="1.2em",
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
                ),
                rx.hstack(
                    rx.button(
                        "Cancel",
                        variant="soft",
                        color_scheme="gray",
                        on_click=AppState.close_rate_modal,
                        cursor="pointer",
                    ),
                    rx.button(
                        rx.icon("send", size=14),
                        "SUBMIT RATING",
                        on_click=AppState.submit_rating,
                        disabled=AppState.rating_value == 0,
                        bg="linear-gradient(135deg, #f59e0b, #d97706)",
                        color="white",
                        weight="bold",
                        cursor="pointer",
                        box_shadow="0 0 18px rgba(245, 158, 11, 0.35)",
                    ),
                    spacing="3",
                    justify="end",
                    width="100%",
                    margin_top="1em",
                ),
                spacing="2",
                width="100%",
            ),
            max_width="420px",
            bg="rgba(24, 24, 27, 0.98)",
            border="1px solid rgba(245, 158, 11, 0.35)",
            border_radius="16px",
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
                        rx.icon("message-square", size=20, color="#09090b"),
                        bg="linear-gradient(135deg, #8b5cf6, #7c3aed)",
                        padding="0.6em",
                        border_radius="10px",
                        flex_shrink="0",
                    ),
                    rx.vstack(
                        rx.text("CONTACT SELLER", size="4", weight="bold", color="#fafafa", letter_spacing="0.04em"),
                        rx.text("Order #" + AppState.contact_order_id.to_string(), size="1", color="#a1a1aa"),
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
                    height="120px",
                    margin_top="1em",
                    bg="rgba(0,0,0,0.2)",
                    border="1px solid rgba(139, 92, 246, 0.3)",
                    color="#fafafa",
                    _focus={"border_color": "#8b5cf6", "box_shadow": "0 0 0 1px #8b5cf6"},
                ),
                rx.hstack(
                    rx.button(
                        "Cancel",
                        variant="soft",
                        color_scheme="gray",
                        on_click=AppState.close_contact_modal,
                        cursor="pointer",
                    ),
                    rx.button(
                        rx.icon("send", size=14),
                        "SEND MESSAGE",
                        on_click=AppState.send_message,
                        disabled=AppState.contact_message == "",
                        bg="linear-gradient(135deg, #8b5cf6, #7c3aed)",
                        color="white",
                        weight="bold",
                        cursor="pointer",
                        box_shadow="0 0 18px rgba(139, 92, 246, 0.35)",
                    ),
                    spacing="3",
                    justify="end",
                    width="100%",
                    margin_top="1em",
                ),
                spacing="2",
                width="100%",
            ),
            max_width="420px",
            bg="rgba(24, 24, 27, 0.98)",
            border="1px solid rgba(139, 92, 246, 0.35)",
            border_radius="16px",
        ),
        open=AppState.is_contact_open,
        on_open_change=AppState.set_is_contact_open,
    )


def order_row(order: Dict[str, Any]) -> rx.Component:
    return rx.table.row(
        # 1. Order Info
        rx.table.cell(
            rx.vstack(
                rx.badge("#" + order['id'].to_string(), color_scheme="violet", variant="outline", size="1"),
                rx.text(order['created_at'], size="1", color="#71717a"),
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
            )
        ),
        # 3. Shipping Details
        rx.table.cell(
            rx.vstack(
                rx.hstack(
                    rx.icon("map-pin", size=12, color="#71717a"),
                    rx.text(order['shipping_name'], size="1", color="#a1a1aa", weight="bold"),
                    spacing="1",
                    align="center",
                ),
                rx.text(order['shipping_address'], size="1", color="#71717a"),
                rx.hstack(
                    rx.icon("phone", size=12, color="#71717a"),
                    rx.text(order["shipping_phone"], size="1", color="#71717a"),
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
                                    rx.cond(order["status"] == "To Rate", "amber", 
                                        rx.cond(order["status"] == "Cancelled", "red", "green")
                                    )
                                )
                            )
                        ),
                        variant="solid",
                        size="1",
                        radius="full"
                    ),
                    rx.cond(order["rating"].to(int) > 0, rating_stars(order["rating"])),
                    spacing="2",
                    align="center",
                ),
                rx.text(
                    order["payment_status"],
                    size="1",
                    color=rx.cond((order["status"] != "To Pay") & (order["status"] != "Cancelled"), "#4ade80", "#a1a1aa"),
                    weight="bold"
                ),
                rx.cond(
                    order["status"] == "Cancelled",
                    rx.text(order["cancellation_details"], size="1", color="#f87171", weight="medium", margin_top="0.2em"),
                ),
                spacing="1",
                align="start",
            )
        ),
        # 5. Total Price 
        rx.table.cell(
            rx.text(order['total_price'], weight="bold", size="3", color="#4ade80")
        ),
        # 6. Actions
        rx.table.cell(
            rx.hstack(
                # ═══ "To Pay" -> Cancel ═══
                rx.cond(
                    order["status"] == "To Pay",
                    rx.button(
                        "Cancel",
                        variant="outline",
                        color_scheme="red",
                        size="1",
                        on_click=lambda: AppState.open_cancel_modal(order["id"]),
                        cursor="pointer",
                    ),
                ),
                
                # ═══ "To Ship" & "To Receive" -> Message ═══
                rx.cond(
                    (order["status"] == "To Ship") | (order["status"] == "To Receive"),
                    rx.button(
                        rx.icon("message-square", size=14),
                        "Message",
                        variant="soft",
                        color_scheme="violet",
                        size="1",
                        on_click=lambda: AppState.open_contact_modal(order["id"]),
                        cursor="pointer",
                    ),
                ),

                # ═══ "To Receive" -> Received ═══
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
                    ),
                ),
                
                # ═══ "To Rate" -> Rate ═══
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
                    ),
                ),

                # ═══ "Complete" or "Cancelled" -> Buy Again ═══
                rx.cond(
                    (order["status"] == "Complete") | (order["status"] == "Cancelled"),
                    rx.button(
                        "Buy Again",
                        size="1",
                        variant="soft",
                        color_scheme=rx.cond(order["status"] == "Complete", "green", "gray"),
                        cursor="pointer",
                        on_click=lambda: AppState.buy_again(order["id"]),
                    ),
                ),
                
                spacing="2",
                justify="end",
                width="100%",
            )
        ),
        align="center",
    )


def my_orders_page() -> rx.Component:
    return rx.box(
        # ═══ AUTO SYNC MAGIC ═══
        rx.moment(
            date="2024-01-01",
            interval=3000,
            on_change=AppState.load_data,
            style={"display": "none"},
        ),
        
        navbar("my_orders"),
        rx.vstack(
            # Header
            rx.hstack(
                rx.vstack(
                    rx.hstack(
                        rx.icon("package-check", size=20, color="#a78bfa"),
                        rx.heading("MY ORDERS", size="8", weight="bold", letter_spacing="0.02em", color="#fafafa"),
                        spacing="2",
                        align="center",
                    ),
                    rx.text("Track your orders and manage your purchases.", size="2", color="#a1a1aa"),
                    spacing="1",
                ),
                rx.spacer(),
                rx.link(
                    rx.button(
                        rx.icon("arrow-left", size=15),
                        "CONTINUE SHOPPING",
                        variant="outline",
                        color_scheme="violet",
                        cursor="pointer",
                        border_radius="10px",
                    ),
                    href="/store",
                    underline="none",
                ),
                width="100%",
                align="center",
                margin_bottom="1em",
            ),

            # Status Tabs
            rx.hstack(
                status_tab("All", "layout-list"),
                status_tab("To Pay", "credit-card"),
                status_tab("To Ship", "package"),
                status_tab("To Receive", "truck"),
                status_tab("To Rate", "star"),
                status_tab("Completed", "circle-check"),
                status_tab("Cancelled", "circle-x"),
                width="100%",
                bg="rgba(24, 24, 27, 0.5)",
                border="1px solid rgba(139, 92, 246, 0.15)",
                border_radius="10px",
                padding_x="1em",
                margin_bottom="1.5em",
            ),

            # Orders List (Table Layout with Pagination)
            rx.cond(
                AppState.my_orders_with_items.length() > 0,
                rx.box(
                    rx.vstack(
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
                            variant="surface",
                        ),
                        # ═══ PAGINATION CONTROLS ═══
                        rx.hstack(
                            rx.button(
                                rx.icon("chevron-left", size=16),
                                "Previous",
                                on_click=AppState.prev_page,
                                disabled=AppState.current_page == 1,
                                variant="soft",
                                color_scheme="violet",
                                size="2",
                                cursor=rx.cond(AppState.current_page == 1, "not-allowed", "pointer"),
                            ),
                            rx.text(
                                "Page " + AppState.current_page.to_string() + " of " + AppState.total_pages.to_string(),
                                size="2",
                                color="#a1a1aa",
                                weight="medium",
                            ),
                            rx.button(
                                "Next",
                                rx.icon("chevron-right", size=16),
                                on_click=AppState.next_page,
                                disabled=AppState.current_page >= AppState.total_pages,
                                variant="soft",
                                color_scheme="violet",
                                size="2",
                                cursor=rx.cond(AppState.current_page >= AppState.total_pages, "not-allowed", "pointer"),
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
                rx.center(
                    rx.vstack(
                        rx.center(
                            rx.icon("package-x", size=40, color="#71717a"),
                            bg="rgba(139, 92, 246, 0.12)",
                            padding="1.2em",
                            border_radius="full",
                        ),
                        rx.heading("NO ORDERS YET", size="5", weight="bold", color="#a1a1aa"),
                        rx.text("You haven't made any purchases yet.", size="2", color="#71717a"),
                        rx.link(
                            rx.button(
                                "START SHOPPING",
                                size="3",
                                margin_top="0.5em",
                                bg="linear-gradient(135deg, #8b5cf6, #7c3aed)",
                                color="white",
                                weight="bold",
                                border_radius="10px",
                            ),
                            href="/store",
                            underline="none",
                        ),
                        align="center",
                        spacing="2",
                    ),
                    padding_y="5em",
                    width="100%",
                ),
            ),

            rate_dialog(),
            contact_dialog(),
            
            # ═══ CANCEL CONFIRMATION DIALOG ═══
            rx.alert_dialog.root(
                rx.alert_dialog.content(
                    rx.alert_dialog.title("Cancel Order"),
                    rx.alert_dialog.description(
                        "Are you sure you want to cancel this order? This action cannot be undone.",
                        size="2",
                    ),
                    rx.hstack(
                        rx.alert_dialog.cancel(
                            rx.button(
                                "No, Keep Order", 
                                variant="soft", 
                                color_scheme="gray", 
                                cursor="pointer",
                                on_click=AppState.close_cancel_modal
                            )
                        ),
                        rx.alert_dialog.action(
                            rx.button(
                                "Yes, Cancel Order", 
                                color_scheme="red", 
                                on_click=AppState.cancel_order, 
                                cursor="pointer"
                            )
                        ),
                        spacing="3",
                        justify="end",
                        margin_top="1.2em",
                    ),
                ),
                open=AppState.is_cancel_open,
                on_open_change=AppState.close_cancel_modal,
            ),
            # ═══ END CANCEL DIALOG ═══

            max_width="100%",
            padding_x=rx.breakpoints(initial="1em", md="4em"),
            margin_left=rx.breakpoints(
                initial="0",
                md=rx.cond(
                    AppState.role != "admin",
                    rx.cond(AppState.is_sidebar_open, "18rem", "5rem"),
                    "0",
                ),
            ),
            margin_right="0",
            margin_top="0",
            margin_bottom="0",
            padding_y="2em",
            spacing="6",
            width=rx.breakpoints(
                initial="100%",
                md=rx.cond(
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