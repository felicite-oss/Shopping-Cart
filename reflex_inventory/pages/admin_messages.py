import reflex as rx
from ..state import AppState
from ..components.navbar import navbar
from typing import Dict, Any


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


def admin_chat_list_item(thread: Dict[str, str]) -> rx.Component:
    return rx.hstack(
        rx.center(
            rx.icon(
                "user",
                color="#a78bfa",
                size=24,
                width=rx.breakpoints(initial="16px", sm="18px", md="20px", lg="24px"),
                height=rx.breakpoints(initial="16px", sm="18px", md="20px", lg="24px"),
            ),
            width=rx.breakpoints(initial="36px", sm="40px", md="46px", lg="50px"),
            height=rx.breakpoints(initial="36px", sm="40px", md="46px", lg="50px"),
            bg="rgba(139, 92, 246, 0.15)",
            border_radius="full",
            flex_shrink="0",
        ),
        rx.vstack(
            rx.hstack(
                rx.text(
                    thread["username"],
                    weight="bold",
                    size="2",
                    color="#fafafa",
                    overflow="hidden",
                    text_overflow="ellipsis",
                    white_space="nowrap",
                    font_size=rx.breakpoints(
                        initial="12px", sm="12px", md="13px", lg="13px", xl="14px"
                    ),
                ),
                rx.badge(
                    f"Order #{thread['order_id']}",
                    color_scheme="violet",
                    variant="outline",
                    size="1",
                    radius="full",
                    font_size=rx.breakpoints(initial="8px", sm="9px", md="9px", lg="10px"),
                    white_space="nowrap",
                ),
                rx.spacer(),
                rx.text(
                    thread["created_at"].to(str)[:10],
                    size="1",
                    color="#71717a",
                    flex_shrink="0",
                    font_size=rx.breakpoints(initial="9px", sm="10px", md="10px", lg="11px"),
                ),
                width="100%",
                align="center",
                spacing=rx.breakpoints(initial="1", md="2"),
                flex_wrap="wrap",
            ),
            rx.text(
                thread["content"].to(str),
                size="2",
                color="#a1a1aa",
                no_of_lines=1,
                font_size=rx.breakpoints(
                    initial="11px", sm="11px", md="12px", lg="12px", xl="13px"
                ),
                white_space="nowrap",
                overflow="hidden",
                text_overflow="ellipsis",
                width="100%",
            ),
            spacing="1",
            width="100%",
            min_width="0",
        ),
        on_click=lambda: AppState.set_active_admin_chat(thread["order_id"].to(int)),
        cursor="pointer",
        padding=rx.breakpoints(
            initial="0.75em",
            sm="0.85em",
            md="1em",
            lg="1.1em",
        ),
        width="100%",
        border_bottom="1px solid rgba(139, 92, 246, 0.1)",
        _hover={"bg": "rgba(139, 92, 246, 0.05)"},
        align="center",
        spacing=rx.breakpoints(initial="2", sm="3", md="4"),
    )


def admin_chat_detail_view() -> rx.Component:
    # ═══ Safely getting the active username ═══
    active_thread_username = rx.foreach(
        AppState.admin_chat_threads,
        lambda t: rx.cond(
            t["order_id"].to(int) == AppState.active_admin_chat_id,
            rx.text(
                t["username"],
                weight="bold",
                size="3",
                color="#fafafa",
                font_size=rx.breakpoints(initial="13px", sm="14px", md="15px", lg="16px"),
                overflow="hidden",
                text_overflow="ellipsis",
                white_space="nowrap",
            ),
            rx.fragment()
        )
    )

    return rx.vstack(
        # Header
        rx.hstack(
            rx.icon(
                "arrow-left",
                color="#a78bfa",
                size=20,
                on_click=AppState.close_active_admin_chat,
                cursor="pointer",
                width=rx.breakpoints(initial="16px", sm="18px", md="20px"),
                height=rx.breakpoints(initial="16px", sm="18px", md="20px"),
                flex_shrink="0",
            ),
            rx.center(
                rx.icon(
                    "user",
                    color="#a78bfa",
                    size=16,
                    width=rx.breakpoints(initial="12px", md="14px", lg="16px"),
                    height=rx.breakpoints(initial="12px", md="14px", lg="16px"),
                ),
                width=rx.breakpoints(initial="24px", sm="26px", md="30px"),
                height=rx.breakpoints(initial="24px", sm="26px", md="30px"),
                bg="rgba(139, 92, 246, 0.15)",
                border_radius="full",
                flex_shrink="0",
            ),
            active_thread_username,
            spacing=rx.breakpoints(initial="2", md="3"),
            align="center",
            width="100%",
            min_width="0",
            padding=rx.breakpoints(
                initial="0.6em 0.75em",
                sm="0.7em 0.9em",
                md="0.8em 1em",
                lg="1em",
            ),
            border_bottom="1px solid rgba(139, 92, 246, 0.2)",
            bg="rgba(24, 24, 27, 0.95)",
        ),

        # Messages Area
        rx.vstack(
            rx.foreach(
                AppState.active_admin_chat_thread,
                lambda m: rx.vstack(
                    rx.box(
                        rx.text(
                            m["content"].to(str),
                            size="2",
                            color="white",
                            font_size=rx.breakpoints(
                                initial="11px", sm="12px", md="12px", lg="13px"
                            ),
                            white_space="normal",
                        ),
                        padding=rx.breakpoints(
                            initial="0.55em 0.8em",
                            sm="0.65em 0.9em",
                            md="0.8em 1em",
                        ),
                        bg=rx.cond(m["sender"] == "admin", "#8b5cf6", "#27272a"),
                        border_radius=rx.breakpoints(initial="12px", md="16px"),
                        border_bottom_right_radius=rx.cond(m["sender"] == "admin", "4px", "16px"),
                        border_bottom_left_radius=rx.cond(m["sender"] == "admin", "16px", "4px"),
                        max_width=rx.breakpoints(initial="90%", md="85%"),
                    ),
                    rx.text(
                        m["time"].to(str),
                        size="1",
                        color="#71717a",
                        font_size=rx.breakpoints(initial="9px", md="10px", lg="11px"),
                    ),
                    width="100%",
                    align=rx.cond(m["sender"] == "admin", "end", "start"),
                    spacing="1",
                    margin_bottom=rx.breakpoints(initial="0.7em", md="1em"),
                )
            ),
            padding=rx.breakpoints(
                initial="0.75em",
                sm="0.9em",
                md="1.2em",
                lg="1.5em",
            ),
            height=rx.breakpoints(
                initial="calc(65vh - 140px)",
                md="400px",
                lg="420px",
            ),
            min_height="200px",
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
                    flex="1",
                    width="100%",
                    min_width="0",
                    bg="rgba(0,0,0,0.2)",
                    border="1px solid rgba(139, 92, 246, 0.3)",
                    color="white",
                    font_size=rx.breakpoints(initial="12px", md="13px"),
                    height=rx.breakpoints(initial="34px", md="38px"),
                ),
                rx.button(
                    rx.icon(
                        "send",
                        size=16,
                        width=rx.breakpoints(initial="13px", md="15px", lg="16px"),
                        height=rx.breakpoints(initial="13px", md="15px", lg="16px"),
                    ),
                    type="submit",
                    bg="#8b5cf6",
                    color="white",
                    cursor="pointer",
                    flex_shrink="0",
                    height=rx.breakpoints(initial="34px", md="38px"),
                    width=rx.breakpoints(initial="38px", md="42px"),
                    padding="0",
                    border_radius=rx.breakpoints(initial="8px", md="10px"),
                ),
                padding=rx.breakpoints(
                    initial="0.6em 0.75em",
                    sm="0.75em 0.9em",
                    md="0.85em 1em",
                    lg="1em",
                ),
                width="100%",
                spacing="2",
                align="center",
                bg="rgba(24, 24, 27, 0.95)",
                border_top="1px solid rgba(139, 92, 246, 0.2)",
            ),
            on_submit=AppState.send_admin_reply,
            width="100%",
        ),
        width="100%",
        height=rx.breakpoints(
            initial="68vh",
            sm="65vh",
            md="550px",
            lg="560px",
        ),
        min_height="360px",
        bg="rgba(24, 24, 27, 0.7)",
        border="1px solid rgba(139, 92, 246, 0.2)",
        border_radius=rx.breakpoints(initial="12px", md="14px"),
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
            # ── Header ──
            rx.box(
                rx.hstack(
                    rx.vstack(
                        rx.hstack(
                            _r_icon("message-square", "#a78bfa", initial="16px", sm="18px", md="20px"),
                            rx.heading(
                                "MESSAGE INBOX",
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
                            "View and respond to inquiries sent by your customers.",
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
                margin_bottom=rx.breakpoints(initial="1.2em", md="2em"),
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
                                    rx.icon(
                                        "mail-open",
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
                                    "NO MESSAGES",
                                    size="5",
                                    weight="bold",
                                    color="#a1a1aa",
                                    font_size=rx.breakpoints(initial="16px", md="18px", lg="20px"),
                                ),
                                rx.text(
                                    "No customer messages yet.",
                                    size="2",
                                    color="#71717a",
                                    font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                                ),
                                align="center",
                                spacing="2",
                            ),
                            padding_y=rx.breakpoints(initial="3em", md="5em"),
                            width="100%",
                        ),
                    ),
                    width="100%",
                    bg="rgba(24, 24, 27, 0.7)",
                    border="1px solid rgba(139, 92, 246, 0.2)",
                    border_radius=rx.breakpoints(initial="12px", md="14px"),
                    overflow="hidden",
                ),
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