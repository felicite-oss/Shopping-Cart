import reflex as rx
from ..state import AppState
from ..components.navbar import navbar


def cart_item_row(item: dict) -> rx.Component:
    return rx.hstack(
        rx.center(
            rx.icon("apple", size=26, color="#c4b5fd"),
            width="60px",
            height="60px",
            bg="radial-gradient(circle, rgba(139, 92, 246, 0.3), rgba(24, 24, 27, 0.9))",
            border_radius="12px",
            border="1px solid rgba(139, 92, 246, 0.35)",
            flex_shrink="0",
        ),
        rx.vstack(
            rx.text(item["name"], weight="bold", size="3", color="#fafafa"),
            rx.text(item["description"], size="1", color="#71717a"),
            rx.text(f"${item['price']} each", size="2", color="#a78bfa", weight="bold"),
            spacing="1",
        ),
        rx.spacer(),
        rx.hstack(
            rx.button(
                "-",
                size="1",
                variant="ghost",
                color_scheme="violet",
                on_click=lambda: AppState.decrement_cart(item["id"].to(int)),
                cursor="pointer",
            ),
            rx.text(item["qty"], size="2", weight="bold", min_width="24px", align="center", color="#fafafa"),
            rx.button(
                "+",
                size="1",
                variant="ghost",
                color_scheme="violet",
                on_click=lambda: AppState.increment_cart(item["id"].to(int)),
                cursor="pointer",
            ),
            bg="rgba(139, 92, 246, 0.15)",
            border="1px solid rgba(139, 92, 246, 0.4)",
            border_radius="10px",
            padding="2px",
            align="center",
        ),
        rx.text(
            f"${item['subtotal']}",
            weight="bold",
            size="3",
            min_width="85px",
            align="right",
            color="#4ade80",
            font_family="'JetBrains Mono', monospace",
        ),
        rx.button(
            rx.icon("trash-2", size=16),
            size="2",
            color_scheme="red",
            variant="ghost",
            on_click=lambda: AppState.remove_from_cart(item["id"].to(int)),
            cursor="pointer",
        ),
        width="100%",
        align="center",
        spacing="4",
        padding_y="1.1em",
        border_bottom="1px solid rgba(139, 92, 246, 0.15)",
    )


def cart_page() -> rx.Component:
    return rx.box(
        navbar("cart"),
        rx.vstack(
            rx.hstack(
                rx.vstack(
                    rx.hstack(
                        rx.icon("shopping-basket", size=20, color="#a78bfa"),
                        rx.heading("MY BASKET", size="8", weight="bold", letter_spacing="0.02em", color="#fafafa"),
                        spacing="2",
                        align="center",
                    ),
                    rx.text("Review your items and proceed to checkout.", size="2", color="#a1a1aa"),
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
            ),
            rx.cond(
                AppState.last_order_message != "",
                rx.callout(
                    AppState.last_order_message,
                    icon="circle-check",
                    color_scheme="green",
                    size="2",
                    width="100%",
                ),
            ),
            rx.hstack(
                rx.box(
                    rx.cond(
                        AppState.cart_count > 0,
                        rx.vstack(rx.foreach(AppState.cart_items_detailed, cart_item_row), width="100%", spacing="0"),
                        rx.center(
                            rx.vstack(
                                rx.center(
                                    rx.icon("shopping-basket", size=34, color="#71717a"),
                                    bg="rgba(139, 92, 246, 0.12)",
                                    padding="1.2em",
                                    border_radius="full",
                                ),
                                rx.heading("YOUR BASKET IS EMPTY", size="5", weight="bold", color="#a1a1aa"),
                                rx.text("Add some fresh fruits to get started.", size="2", color="#71717a"),
                                rx.link(
                                    rx.button(
                                        "BROWSE PRODUCTS",
                                        size="3",
                                        margin_top="0.5em",
                                        bg="linear-gradient(135deg, #8b5cf6, #7c3aed)",
                                        color="white",
                                        weight="bold",
                                        letter_spacing="0.06em",
                                        border_radius="10px",
                                        cursor="pointer",
                                    ),
                                    href="/store",
                                    underline="none",
                                ),
                                align="center",
                                spacing="2",
                            ),
                            padding_y="4.5em",
                            width="100%",
                        ),
                    ),
                    width=rx.breakpoints(initial="100%", md="68%"),
                    padding="1.5em",
                    bg="rgba(24, 24, 27, 0.7)",
                    border="1px solid rgba(139, 92, 246, 0.25)",
                    border_radius="14px",
                ),
                rx.box(
                    rx.vstack(
                        rx.hstack(
                            rx.icon("receipt", size=18, color="#a78bfa"),
                            rx.heading("ORDER SUMMARY", size="4", weight="bold", letter_spacing="0.05em", color="#fafafa"),
                            spacing="2",
                            align="center",
                        ),
                        rx.box(height="1px", width="100%", bg="rgba(139, 92, 246, 0.25)"),
                        rx.hstack(
                            rx.text("Items", size="2", color="#a1a1aa"),
                            rx.spacer(),
                            rx.text(AppState.cart_count, weight="bold", size="2", color="#fafafa"),
                            width="100%",
                        ),
                        rx.hstack(
                            rx.text("Subtotal", size="2", color="#a1a1aa"),
                            rx.spacer(),
                            rx.text(f"${AppState.cart_total}", weight="bold", size="2", color="#fafafa", font_family="'JetBrains Mono', monospace"),
                            width="100%",
                        ),
                        rx.hstack(
                            rx.text("Shipping", size="2", color="#a1a1aa"),
                            rx.spacer(),
                            rx.badge("FREE", color_scheme="green", variant="solid", size="1", radius="full"),
                            width="100%",
                        ),
                        rx.box(height="1px", width="100%", bg="rgba(139, 92, 246, 0.25)"),
                        rx.hstack(
                            rx.text("TOTAL", weight="bold", size="3", color="#fafafa", letter_spacing="0.05em"),
                            rx.spacer(),
                            rx.text(f"${AppState.cart_total}", weight="bold", size="6", color="#a78bfa", font_family="'JetBrains Mono', monospace"),
                            width="100%",
                            align="center",
                        ),
                        rx.button(
                            rx.icon("lock", size=15),
                            "CHECKOUT",
                            on_click=lambda: AppState.set_is_checkout_open(True),
                            size="3",
                            width="100%",
                            disabled=AppState.cart_count == 0,
                            margin_top="0.75em",
                            cursor="pointer",
                            bg="linear-gradient(135deg, #22c55e, #16a34a)",
                            color="white",
                            weight="bold",
                            letter_spacing="0.08em",
                            border_radius="10px",
                            box_shadow="0 0 22px rgba(34, 197, 94, 0.4)",
                        ),
                        rx.hstack(
                            rx.icon("shield-check", size=14, color="#71717a"),
                            rx.text("Secure checkout", size="1", color="#71717a"),
                            justify="center",
                            align="center",
                            width="100%",
                            padding_top="0.5em",
                        ),
                        spacing="3",
                        width="100%",
                    ),
                    width=rx.breakpoints(initial="100%", md="32%"),
                    padding="1.5em",
                    bg="rgba(24, 24, 27, 0.7)",
                    border="1px solid rgba(139, 92, 246, 0.35)",
                    border_radius="14px",
                    position="sticky",
                    top="90px",
                    box_shadow="0 10px 30px -10px rgba(139, 92, 246, 0.3)",
                ),
                align="start",
                spacing="6",
                width="100%",
                flex_direction=rx.breakpoints(initial="column", md="row"),
            ),
            rx.alert_dialog.root(
                rx.alert_dialog.content(
                    rx.alert_dialog.title("Confirm Order"),
                    rx.alert_dialog.description(
                        f"Are you sure you want to place this order for ${AppState.cart_total}?",
                        size="2",
                    ),
                    rx.hstack(
                        rx.alert_dialog.cancel(
                            rx.button("Cancel", variant="soft", color_scheme="gray", cursor="pointer")
                        ),
                        rx.alert_dialog.action(
                            rx.button(
                                "CONFIRM",
                                on_click=AppState.confirm_checkout,
                                cursor="pointer",
                                bg="linear-gradient(135deg, #22c55e, #16a34a)",
                                color="white",
                                weight="bold",
                            )
                        ),
                        spacing="3",
                        justify="end",
                        margin_top="1.2em",
                    ),
                ),
                open=AppState.is_checkout_open,
                on_open_change=AppState.set_is_checkout_open,
            ),
            max_width="100%",       # <--- CHANGED: Stretches to fill screen
            padding_x="4em",        # <--- CHANGED: Added side padding
            margin="0 auto",
            padding_y="2em",
            spacing="6",
            width="100%",
        ),
        min_height="100vh",
    )