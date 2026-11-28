import reflex as rx
from ..state import AppState
from ..components.navbar import navbar


def cart_item_row(item: dict) -> rx.Component:
    return rx.hstack(
        # Mini Product Thumbnail
        rx.center(
            rx.icon("package", size=24, color="var(--indigo-9)"),
            width="60px",
            height="60px",
            bg="var(--indigo-2)",
            border_radius="10px",
            flex_shrink="0",
        ),
        # Item Info
        rx.vstack(
            rx.text(item["name"], weight="bold", size="3"),
            rx.text(item["description"], size="1", color="var(--gray-10)"),
            rx.text(f"${item['price']} each", size="2", color="var(--indigo-11)", weight="medium"),
            spacing="1",
        ),
        rx.spacer(),
        # Quantity Stepper Pill
        rx.hstack(
            rx.button(
                "-",
                size="1",
                variant="ghost",
                on_click=lambda: AppState.decrement_cart(item["id"].to(int)),
                cursor="pointer",
            ),
            rx.text(item["qty"], size="2", weight="bold", min_width="24px", align="center"),
            rx.button(
                "+",
                size="1",
                variant="ghost",
                on_click=lambda: AppState.increment_cart(item["id"].to(int)),
                cursor="pointer",
            ),
            bg="var(--gray-2)",
            border="1px solid var(--gray-4)",
            border_radius="8px",
            padding="2px",
            align="center",
        ),
        # Line Subtotal & Delete
        rx.text(f"${item['subtotal']}", weight="bold", size="3", min_width="85px", align="right"),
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
        border_bottom="1px solid var(--gray-4)",
    )


def cart_page() -> rx.Component:
    return rx.box(
        navbar("cart"),
        rx.vstack(
            rx.hstack(
                rx.vstack(
                    rx.heading("Shopping Cart", size="6", weight="bold"),
                    rx.text("Review your items and complete your order.", size="2", color="var(--gray-10)"),
                    spacing="1",
                ),
                rx.spacer(),
                rx.link(
                    rx.button(
                        rx.icon("arrow-left", size=15),
                        "Continue Shopping",
                        variant="outline",
                        cursor="pointer",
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
                # --- Left: Cart Items ---
                rx.card(
                    rx.cond(
                        AppState.cart_count > 0,
                        rx.vstack(
                            rx.foreach(AppState.cart_items_detailed, cart_item_row),
                            width="100%",
                            spacing="0",
                        ),
                        rx.center(
                            rx.vstack(
                                rx.center(
                                    rx.icon("shopping-cart", size=34, color="var(--gray-9)"),
                                    bg="var(--gray-3)",
                                    padding="1.2em",
                                    border_radius="full",
                                ),
                                rx.heading("Your cart is empty", size="4"),
                                rx.text("Add some products from the storefront to get started.", size="2", color="var(--gray-10)"),
                                rx.link(
                                    rx.button("Browse Storefront", size="3", margin_top="0.5em", cursor="pointer"),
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
                    bg="white",
                ),
                # --- Right: Order Summary Receipt ---
                rx.card(
                    rx.vstack(
                        rx.heading("Order Summary", size="4", weight="bold"),
                        rx.divider(),
                        rx.hstack(
                            rx.text("Items in Cart", size="2", color="var(--gray-10)"),
                            rx.spacer(),
                            rx.text(AppState.cart_count, weight="medium", size="2"),
                            width="100%",
                        ),
                        rx.hstack(
                            rx.text("Subtotal", size="2", color="var(--gray-10)"),
                            rx.spacer(),
                            rx.text(f"${AppState.cart_total}", weight="medium", size="2"),
                            width="100%",
                        ),
                        rx.hstack(
                            rx.text("Shipping", size="2", color="var(--gray-10)"),
                            rx.spacer(),
                            rx.badge("FREE", color_scheme="green", variant="soft"),
                            width="100%",
                        ),
                        rx.divider(),
                        rx.hstack(
                            rx.text("Total", weight="bold", size="4"),
                            rx.spacer(),
                            rx.text(f"${AppState.cart_total}", weight="bold", size="6", color="var(--indigo-11)"),
                            width="100%",
                            align="center",
                        ),
                        rx.button(
                            rx.icon("lock", size=15),
                            "Proceed to Checkout",
                            on_click=lambda: AppState.set_is_checkout_open(True),
                            color_scheme="green",
                            size="3",
                            width="100%",
                            disabled=AppState.cart_count == 0,
                            margin_top="0.75em",
                            cursor="pointer",
                        ),
                        rx.hstack(
                            rx.icon("shield-check", size=14, color="var(--gray-9)"),
                            rx.text("Real-time stock validation enabled", size="1", color="var(--gray-9)"),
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
                    bg="white",
                    position="sticky",
                    top="90px",
                ),
                align="start",
                spacing="6",
                width="100%",
                flex_direction=rx.breakpoints(initial="column", md="row"),
            ),
            # --- Checkout Confirmation Alert Dialog ---
            rx.alert_dialog.root(
                rx.alert_dialog.content(
                    rx.alert_dialog.title("Confirm Order"),
                    rx.alert_dialog.description(
                        f"Are you sure you want to place this order for ${AppState.cart_total}?",
                        size="2",
                    ),
                    rx.hstack(
                        rx.alert_dialog.cancel(
                            rx.button("No, Go Back", variant="soft", color_scheme="gray", cursor="pointer")
                        ),
                        rx.alert_dialog.action(
                            rx.button("Yes, Place Order", color_scheme="green", on_click=AppState.confirm_checkout, cursor="pointer")
                        ),
                        spacing="3",
                        justify="end",
                        margin_top="1.2em",
                    ),
                ),
                open=AppState.is_checkout_open,
                on_open_change=AppState.set_is_checkout_open,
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