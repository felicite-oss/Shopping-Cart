import reflex as rx
from ..state import AppState
from ..components.navbar import navbar
from ..models import Message

def message_row(msg: Message) -> rx.Component:
    return rx.table.row(
        rx.table.cell(rx.badge(f"#{msg.order_id}", color_scheme="violet", variant="outline", size="1")),
        rx.table.cell(rx.text(msg.username, weight="bold", color="#fafafa", size="2")),
        rx.table.cell(rx.text(msg.content, color="#a1a1aa", size="2")),
        rx.table.cell(rx.text(msg.created_at, color="#71717a", size="1")),
        rx.table.cell(
            rx.cond(
                msg.reply != "",
                rx.vstack(
                    rx.text(msg.reply, color="#4ade80", size="1"),
                    rx.text(f"Sent: {msg.replied_at}", size="1", color="#71717a"),
                    spacing="0",
                ),
                rx.text("No reply yet", color="#71717a", size="1", font_style="italic")
            )
        ),
        rx.table.cell(
            rx.button(
                rx.icon("reply", size=13),
                "Reply",
                on_click=lambda: AppState.open_reply_modal(msg.id, msg.reply),
                size="1",
                variant="soft",
                color_scheme="violet",
                cursor="pointer",
            )
        ),
        align="center",
    )

def reply_dialog() -> rx.Component:
    return rx.dialog.root(
        rx.dialog.content(
            rx.vstack(
                rx.hstack(
                    rx.center(
                        rx.icon("reply", size=20, color="#09090b"),
                        bg="linear-gradient(135deg, #8b5cf6, #7c3aed)",
                        padding="0.6em",
                        border_radius="10px",
                    ),
                    rx.vstack(
                        rx.text("REPLY TO BUYER", size="4", weight="bold", color="#fafafa"),
                        rx.text(f"Message ID: {AppState.reply_message_id}", size="1", color="#a1a1aa"),
                        spacing="0",
                        align="start",
                    ),
                    spacing="3",
                    align="center",
                    width="100%",
                ),
                rx.text_area(
                    placeholder="Type your reply here...",
                    value=AppState.reply_content,
                    on_change=AppState.set_reply_content,
                    width="100%",
                    height="120px",
                    margin_top="1em",
                    bg="rgba(0,0,0,0.2)",
                    border="1px solid rgba(139, 92, 246, 0.3)",
                    color="#fafafa",
                ),
                rx.hstack(
                    rx.button(
                        "Cancel",
                        variant="soft",
                        color_scheme="gray",
                        on_click=AppState.close_reply_modal,
                        cursor="pointer",
                    ),
                    rx.button(
                        rx.icon("send", size=14),
                        "SEND REPLY",
                        on_click=AppState.submit_reply,
                        disabled=AppState.reply_content == "",
                        bg="linear-gradient(135deg, #8b5cf6, #7c3aed)",
                        color="white",
                        weight="bold",
                        cursor="pointer",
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
        open=AppState.is_reply_open,
        on_open_change=AppState.set_is_reply_open,
    )

def admin_messages_page() -> rx.Component:
    return rx.box(
        navbar("messages"),
        rx.vstack(
            rx.hstack(
                rx.vstack(
                    rx.hstack(
                        rx.icon("message-square", size=20, color="#a78bfa"),
                        rx.heading("MESSAGE INBOX", size="8", weight="bold", letter_spacing="0.02em", color="#fafafa"),
                        spacing="2",
                        align="center",
                    ),
                    rx.text("View and respond to inquiries sent by your customers.", size="2", color="#a1a1aa"),
                    spacing="1",
                ),
                rx.spacer(),
                rx.button(
                    rx.icon("rotate-cw", size=15),
                    "Sync",
                    on_click=AppState.load_data,
                    variant="outline",
                    color_scheme="violet",
                    cursor="pointer",
                    border_radius="10px",
                ),
                width="100%",
                align="end",
            ),
            rx.box(
                rx.table.root(
                    rx.table.header(
                        rx.table.row(
                            rx.table.column_header_cell("Order ID"),
                            rx.table.column_header_cell("Customer"),
                            rx.table.column_header_cell("Message"),
                            rx.table.column_header_cell("Received At"),
                            rx.table.column_header_cell("Admin Reply"),
                            rx.table.column_header_cell("Action"),
                        )
                    ),
                    rx.table.body(rx.foreach(AppState.all_messages, message_row)),
                    width="100%",
                    variant="surface",
                ),
                padding="1.5em",
                bg="rgba(24, 24, 27, 0.7)",
                border="1px solid rgba(139, 92, 246, 0.25)",
                border_radius="14px",
                width="100%",
            ),
            reply_dialog(),
            max_width="100%",
            padding_x="4em",
            margin="0 auto",
            padding_y="2em",
            spacing="6",
            width="100%",
        ),
        min_height="100vh",
    )