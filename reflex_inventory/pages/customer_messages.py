import reflex as rx
from ..state import AppState
from ..components.navbar import navbar
from typing import Dict, Any

def buyer_message_card(msg: Dict[str, Any]) -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.badge(f"Order #{msg['order_id']}", color_scheme="violet", variant="outline", size="1"),
                rx.spacer(),
                rx.text(msg["created_at"], size="1", color="#71717a"),
                width="100%",
                align="center",
            ),
            rx.box(
                rx.hstack(
                    rx.icon("package", size=14, color="#a78bfa"),
                    rx.text(msg["items_summary"], size="2", color="#fafafa", weight="bold"),
                    spacing="2",
                    align="center",
                ),
                padding="0.8em",
                bg="rgba(139, 92, 246, 0.1)",
                border_radius="8px",
                width="100%",
                margin_y="0.5em",
            ),
            rx.text("Your Message:", size="1", color="#a1a1aa", weight="bold"),
            rx.text(
                msg["content"], 
                size="2", 
                color="#fafafa",
                font_family="'JetBrains Mono', monospace",
                padding="1em",
                bg="rgba(0,0,0,0.3)",
                border_radius="8px",
                width="100%",
            ),
            # ═══ NEW: Display Admin Reply ═══
            rx.cond(
                msg["reply"] != "",
                rx.vstack(
                    rx.text("Seller Reply:", size="1", color="#4ade80", weight="bold", margin_top="0.5em"),
                    rx.text(
                        msg["reply"], 
                        size="2", 
                        color="#4ade80",
                        padding="1em",
                        bg="rgba(74, 222, 128, 0.1)",
                        border="1px solid rgba(74, 222, 128, 0.2)",
                        border_radius="8px",
                        width="100%",
                    ),
                    rx.text(msg["replied_at"], size="1", color="#71717a"),
                    spacing="1",
                    width="100%",
                ),
                rx.text("Awaiting seller reply...", size="1", color="#71717a", font_style="italic", margin_top="0.5em")
            ),
            spacing="2",
            width="100%",
        ),
        padding="1.5em",
        bg="rgba(24, 24, 27, 0.7)",
        border="1px solid rgba(139, 92, 246, 0.25)",
        border_radius="14px",
        width="100%",
        margin_bottom="1em",
    )

def customer_messages_page() -> rx.Component:
    return rx.box(
        navbar("my_inbox"),
        rx.vstack(
            rx.hstack(
                rx.vstack(
                    rx.hstack(
                        rx.icon("mail", size=20, color="#a78bfa"),
                        rx.heading("MY INBOX", size="8", weight="bold", letter_spacing="0.02em", color="#fafafa"),
                        spacing="2",
                        align="center",
                    ),
                    rx.text("View the messages you've sent to the seller.", size="2", color="#a1a1aa"),
                    spacing="1",
                ),
                rx.spacer(),
                rx.link(
                    rx.button(
                        rx.icon("arrow-left", size=15),
                        "BACK TO ORDERS",
                        variant="outline",
                        color_scheme="violet",
                        cursor="pointer",
                        border_radius="10px",
                    ),
                    href="/my-orders",
                    underline="none",
                ),
                width="100%",
                align="center",
                margin_bottom="2em",
            ),
            rx.cond(
                AppState.my_messages_with_details.length() > 0,
                rx.vstack(
                    rx.foreach(
                        AppState.my_messages_with_details,
                        lambda msg: buyer_message_card(msg)
                    ),
                    width="100%",
                    spacing="4",
                ),
                rx.center(
                    rx.vstack(
                        rx.center(
                            rx.icon("mail-open", size=40, color="#71717a"),
                            bg="rgba(139, 92, 246, 0.12)",
                            padding="1.2em",
                            border_radius="full",
                        ),
                        rx.heading("NO MESSAGES", size="5", weight="bold", color="#a1a1aa"), 
                        rx.text("You haven't contacted the seller yet.", size="2", color="#71717a"),
                        align="center",
                        spacing="2",
                    ),
                    padding_y="5em",
                    width="100%",
                ),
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