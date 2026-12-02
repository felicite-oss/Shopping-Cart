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
                            on_click=AppState.open_checkout,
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

            # --- REALISTIC CHECKOUT MODAL ---
            rx.dialog.root(
                rx.dialog.content(
                    
                    # 1. SUCCESS VIEW
                    rx.cond(
                        AppState.checkout_step == "success",
                        rx.vstack(
                            rx.center(
                                rx.icon("circle-check", size=50, color="#4ade80"),
                                bg="rgba(74, 222, 128, 0.1)",
                                padding="1.5em",
                                border_radius="full",
                            ),
                            rx.heading("Order Placed Successfully!", size="6", color="#fafafa", text_align="center"),
                            rx.text(f"Order ID: {AppState.last_order_id}", color="#a1a1aa"),
                            rx.text("Your items are on the way. We will notify you once they are shipped.", color="#a1a1aa", text_align="center"),
                            rx.hstack(
                                rx.button(
                                    "Close",
                                    variant="outline",
                                    color_scheme="violet",
                                    on_click=AppState.close_checkout,
                                ),
                                rx.link(
                                    rx.button(
                                        "Return to Store",
                                        bg="linear-gradient(135deg, #8b5cf6, #7c3aed)",
                                        color="white",
                                        weight="bold",
                                    ),
                                    href="/store",
                                    underline="none",
                                ),
                                spacing="4",
                                margin_top="1em",
                            ),
                            spacing="4",
                            align="center",
                            padding_y="2em",
                        ),
                    ),

                    # 2. PROCESSING VIEW
                    rx.cond(
                        AppState.checkout_step == "processing",
                        rx.vstack(
                            rx.spinner(size="3", color="violet", margin_y="1em"),
                            rx.heading("Processing Payment...", size="5", color="white"),
                            rx.text("Please do not close this window.", size="2", color="#a1a1aa"),
                            align="center", spacing="3", padding_y="3em"
                        ),
                    ),

                    # 3. PAYMENT GATEWAY VIEW (UPDATED WITH BINDINGS & ERRORS)
                    rx.cond(
                        AppState.checkout_step == "payment",
                        rx.vstack(
                            rx.dialog.title("Payment Gateway"),
                            rx.text(f"Paying via {AppState.checkout_payment_method}", size="2", color="#a1a1aa"),
                            
                            rx.cond(
                                AppState.checkout_payment_method == "Credit Card",
                                rx.vstack(
                                    rx.vstack(
                                        rx.input(
                                            placeholder="Card Number", 
                                            value=AppState.card_number,
                                            on_change=AppState.set_card_number,
                                            width="100%"
                                        ),
                                        rx.cond(
                                            AppState.error_card_number != "",
                                            rx.text(AppState.error_card_number, color="#f87171", size="1")
                                        ),
                                        width="100%", spacing="1"
                                    ),
                                    rx.hstack(
                                        rx.vstack(
                                            rx.input(
                                                placeholder="MM/YY", 
                                                value=AppState.card_expiry,
                                                on_change=AppState.set_card_expiry,
                                                width="100%"
                                            ),
                                            rx.cond(
                                                AppState.error_card_expiry != "",
                                                rx.text(AppState.error_card_expiry, color="#f87171", size="1")
                                            ),
                                            width="50%", spacing="1"
                                        ),
                                        rx.vstack(
                                            rx.input(
                                                placeholder="CVV", 
                                                value=AppState.card_cvv,
                                                on_change=AppState.set_card_cvv,
                                                width="100%"
                                            ),
                                            rx.cond(
                                                AppState.error_card_cvv != "",
                                                rx.text(AppState.error_card_cvv, color="#f87171", size="1")
                                            ),
                                            width="50%", spacing="1"
                                        ),
                                        spacing="2", width="100%"
                                    ),
                                    spacing="2", width="100%", margin_y="1em"
                                ),
                                rx.vstack(
                                    rx.input(
                                        placeholder="GCash Mobile Number", 
                                        value=AppState.gcash_number,
                                        on_change=AppState.set_gcash_number,
                                        width="100%"
                                    ),
                                    rx.cond(
                                        AppState.error_gcash != "",
                                        rx.text(AppState.error_gcash, color="#f87171", size="1")
                                    ),
                                    spacing="1", width="100%", margin_y="1em"
                                )
                            ),
                            
                            rx.box(height="1px", width="100%", bg="rgba(139, 92, 246, 0.25)", margin_y="1em"),
                            rx.hstack(
                                rx.text("Total to Pay", weight="bold", size="2", color="#fafafa"),
                                rx.spacer(),
                                rx.text(f"${AppState.cart_total}", weight="bold", size="4", color="#a78bfa"),
                                width="100%",
                            ),
                            
                            rx.hstack(
                                rx.button(
                                    "Cancel", 
                                    variant="soft", 
                                    color_scheme="gray", 
                                    on_click=AppState.close_checkout
                                ),
                                rx.button(
                                    f"PAY ${AppState.cart_total}",
                                    on_click=AppState.process_payment,
                                    bg="linear-gradient(135deg, #22c55e, #16a34a)",
                                    color="white",
                                    weight="bold",
                                ),
                                spacing="3", justify="end", width="100%", margin_top="1em",
                            ),
                            spacing="4", width="100%",
                        ),
                    ),

                    # 4. FORM VIEW
                    rx.cond(
                        AppState.checkout_step == "form",
                        rx.vstack(
                            rx.dialog.title("Secure Checkout"),
                            rx.text("Please provide your shipping details.", size="2", color="#a1a1aa"),

                            # Shipping Form
                            rx.vstack(
                                rx.text("Shipping Information", weight="bold", size="2", color="#fafafa"),
                                rx.input(placeholder="Full Name", value=AppState.checkout_name, on_change=AppState.set_checkout_name, width="100%"),
                                rx.input(placeholder="Delivery Address", value=AppState.checkout_address, on_change=AppState.set_checkout_address, width="100%"),
                                rx.input(placeholder="Phone Number", value=AppState.checkout_phone, on_change=AppState.set_checkout_phone, width="100%"),
                                spacing="2",
                                width="100%",
                                margin_top="1em",
                            ),

                            # Payment Method
                            rx.vstack(
                                rx.text("Payment Method", weight="bold", size="2", color="#fafafa"),
                                rx.select(
                                    ["Cash on Delivery", "Credit Card", "GCash"],
                                    value=AppState.checkout_payment_method,
                                    on_change=AppState.set_checkout_payment_method,
                                    width="100%",
                                ),
                                spacing="2",
                                width="100%",
                                margin_top="1em",
                            ),

                            rx.box(height="1px", width="100%", bg="rgba(139, 92, 246, 0.25)", margin_y="1em"),
                            rx.hstack(
                                rx.text("Total to Pay", weight="bold", size="2", color="#fafafa"),
                                rx.spacer(),
                                rx.text(f"${AppState.cart_total}", weight="bold", size="4", color="#a78bfa"),
                                width="100%",
                            ),

                            rx.hstack(
                                rx.button("Cancel", variant="soft", color_scheme="gray", cursor="pointer", on_click=AppState.close_checkout),
                                rx.button(
                                    "PLACE ORDER",
                                    on_click=AppState.place_order,
                                    bg="linear-gradient(135deg, #22c55e, #16a34a)",
                                    color="white",
                                    weight="bold",
                                    cursor="pointer",
                                ),
                                spacing="3",
                                justify="end",
                                width="100%",
                                margin_top="1em",
                            ),
                            spacing="4",
                            width="100%",
                        ),
                    ),
                ),
                open=AppState.is_checkout_open,
                on_open_change=AppState.set_is_checkout_open,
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