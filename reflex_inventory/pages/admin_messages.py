import reflex as rx
from ..state import AppState
from ..components.navbar import navbar
from typing import Dict, Any

def admin_chat_list_item(thread: Dict[str, str]) -> rx.Component:
    return rx.hstack(
        rx.center(
            rx.icon("user", size=24, color="#a78bfa"),
            width="50px", height="50px",
            bg="rgba(139, 92, 246, 0.15)",
            border_radius="full",
            flex_shrink="0",
        ),
        rx.vstack(
            rx.hstack(
                rx.text(thread["username"], weight="bold", size="2", color="#fafafa"),
                rx.badge(f"Order #{thread['order_id']}", color_scheme="violet", variant="outline", size="1"),
                rx.spacer(),
                rx.text(thread["created_at"].to(str)[:10], size="1", color="#71717a"),
                width="100%",
                align="center",
            ),
            rx.text(thread["content"].to(str), size="2", color="#a1a1aa", no_of_lines=1),
            spacing="1",
            width="100%",
        ),
        on_click=lambda: AppState.set_active_admin_chat(thread["order_id"].to(int)),
        cursor="pointer",
        padding="1em",
        width="100%",
        border_bottom="1px solid rgba(139, 92, 246, 0.1)",
        _hover={"bg": "rgba(139, 92, 246, 0.05)"},
        align="center",
        spacing="4",
    )

def admin_chat_detail_view() -> rx.Component:
    # ═══ FIXED: Safely getting the active username ═══
    active_thread_username = rx.foreach(
        AppState.admin_chat_threads,
        lambda t: rx.cond(
            t["order_id"].to(int) == AppState.active_admin_chat_id,
            rx.text(t["username"], weight="bold", size="3", color="#fafafa"),
            rx.fragment()
        )
    )

    return rx.vstack(
        # Header
        rx.hstack(
            rx.icon("arrow-left", size=20, color="#a78bfa", on_click=AppState.close_active_admin_chat, cursor="pointer"),
            rx.center(
                rx.icon("user", size=16, color="#a78bfa"),
                width="30px", height="30px",
                bg="rgba(139, 92, 246, 0.15)",
                border_radius="full",
            ),
            active_thread_username,
            spacing="3",
            align="center",
            width="100%",
            padding="1em",
            border_bottom="1px solid rgba(139, 92, 246, 0.2)",
            bg="rgba(24, 24, 27, 0.95)",
        ),
        
        # Messages Area
        rx.vstack(
            rx.foreach(
                AppState.active_admin_chat_thread,
                lambda m: rx.vstack(
                    rx.box(
                        rx.text(m["content"].to(str), size="2", color="white"),
                        padding="0.8em 1em",
                        bg=rx.cond(m["sender"] == "admin", "#8b5cf6", "#27272a"),
                        border_radius="16px",
                        border_bottom_right_radius=rx.cond(m["sender"] == "admin", "4px", "16px"),
                        border_bottom_left_radius=rx.cond(m["sender"] == "admin", "16px", "4px"),
                        max_width="85%",
                    ),
                    rx.text(m["time"].to(str), size="1", color="#71717a"),
                    width="100%",
                    align=rx.cond(m["sender"] == "admin", "end", "start"),
                    spacing="1",
                    margin_bottom="1em",
                )
            ),
            padding="1.5em",
            height="400px",
            overflow_y="auto",
            width="100%",
            bg="rgba(24, 24, 27, 0.7)",
        ),
        
        # Input Area
        rx.form(
            rx.hstack(
                rx.input(
                    placeholder="Type a reply...",
                    value=AppState.admin_contact_message,
                    on_change=AppState.set_admin_contact_message,
                    width="100%",
                    bg="rgba(0,0,0,0.2)",
                    border="1px solid rgba(139, 92, 246, 0.3)",
                    color="white",
                ),
                rx.button(
                    rx.icon("send", size=16),
                    type="submit",
                    bg="#8b5cf6",
                    color="white",
                    cursor="pointer",
                ),
                padding="1em",
                width="100%",
                bg="rgba(24, 24, 27, 0.95)",
                border_top="1px solid rgba(139, 92, 246, 0.2)",
            ),
            on_submit=AppState.send_admin_reply,
            width="100%",
        ),
        width="100%",
        height="550px",
        bg="rgba(24, 24, 27, 0.7)",
        border="1px solid rgba(139, 92, 246, 0.2)",
        border_radius="14px",
        overflow="hidden",
    )

def admin_messages_page() -> rx.Component:
    return rx.box(
        rx.moment(
            date="2024-01-01",
            interval=3000,
            on_change=AppState.load_data,
            style={"display": "none"},
        ),
        
        navbar("messages"),
        rx.vstack(
            rx.box(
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
                width="100%",
                padding="2.25em 2.5em",
                border_radius="18px",
                bg="linear-gradient(120deg, #1e1b4b 0%, #4c1d95 50%, #7c3aed 100%)",
                border="1px solid rgba(139, 92, 246, 0.5)",
                box_shadow="0 20px 50px -20px rgba(139, 92, 246, 0.6)",
                margin_bottom="2em",
            ),
            
            # ═══ CHAT INTERFACE ═══
            rx.cond(
                AppState.active_admin_chat_id > 0,
                admin_chat_detail_view(),
                rx.box(
                    rx.cond(
                        AppState.admin_chat_threads.length() > 0,
                        rx.vstack(
                            rx.foreach(
                                AppState.admin_chat_threads,
                                lambda thread: admin_chat_list_item(thread)
                            ),
                            width="100%",
                            spacing="0",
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
                                rx.text("No customer messages yet.", size="2", color="#71717a"),
                                align="center",
                                spacing="2",
                            ),
                            padding_y="5em",
                            width="100%",
                        ),
                    ),
                    width="100%",
                    bg="rgba(24, 24, 27, 0.7)",
                    border="1px solid rgba(139, 92, 246, 0.2)",
                    border_radius="14px",
                    overflow="hidden",
                ),
            ),
            
            max_width="100%",
            padding_x=rx.breakpoints(initial="1em", md="4em"),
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