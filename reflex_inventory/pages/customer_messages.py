import reflex as rx
from ..state import AppState
from ..components.navbar import navbar
from typing import Dict, Any
from ..models import Notification


def notification_title(title: rx.Var[str]) -> rx.Component:
    """Replaces emojis in the title with SVG icons."""
    return rx.hstack(
        rx.cond(
            title.contains("🍎"),
            rx.html('<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#ef4444" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20.94c1.5 0 2.75 1.06 4 1.06 3 0 6-8 6-12.22A4.91 4.91 0 0 0 17 5c-2.22 0-4 1.44-5 2-1-.56-2.78-2-5-2a4.9 4.9 0 0 0-5 4.78C2 14 5 22 8 22c1.25 0 2.5-1.06 4-1.06Z"/><path d="M10 2c1 .5 2 2 2 5"/></svg>'),
            rx.fragment()
        ),
        rx.cond(
            title.contains("⚠️"),
            rx.html('<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#facc15" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/><path d="M12 9v4"/><path d="M12 17h.01"/></svg>'),
            rx.fragment()
        ),
        rx.cond(
            title.contains("🎉"),
            rx.html('<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#a78bfa" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m12 3-1.912 5.813a2 2 0 0 1-1.275 1.275L3 12l5.813 1.912a2 2 0 0 1 1.275 1.275L12 21l1.912-5.813a2 2 0 0 1 1.275-1.275L21 12l-5.813-1.912a2 2 0 0 1-1.275-1.275L12 3Z"/><path d="M5 3v4"/><path d="M19 17v4"/><path d="M3 5h4"/><path d="M17 19h4"/></svg>'),
            rx.fragment()
        ),
        rx.cond(
            title.contains("📦"),
            rx.html('<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#f59e0b" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m7.5 4.27 9 5.15"/><path d="M21 8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16Z"/><path d="m3.3 7 8.7 5 8.7-5"/><path d="M12 22V12"/></svg>'),
            rx.fragment()
        ),
        rx.text(
            title.replace("🍎", "").replace("⚠️", "").replace("🎉", "").replace("📦", "").strip(),
            size="2", weight="bold", color="#fafafa"
        ),
        spacing="2",
        align="center",
    )


def notification_card(notif: Notification) -> rx.Component:
    return rx.box(
        rx.hstack(
            rx.center(
                rx.html('<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#a78bfa" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9" /><path d="M10.3 21a1.94 1.94 0 0 0 3.4 0" /></svg>'),
                bg="rgba(139, 92, 246, 0.15)",
                padding="0.5em",
                border_radius="full",
                flex_shrink="0",
            ),
            rx.vstack(
                rx.hstack(
                    notification_title(notif.title),
                    rx.spacer(),
                    rx.text(notif.created_at, size="1", color="#71717a"),
                    rx.button(
                        rx.icon("archive", size=13),
                        size="1",
                        variant="ghost",
                        color_scheme="gray",
                        on_click=lambda: AppState.archive_notification(notif.id),
                        cursor="pointer",
                    ),
                    rx.button(
                        rx.icon("trash-2", size=13),
                        size="1",
                        variant="ghost",
                        color_scheme="red",
                        on_click=lambda: AppState.delete_notification(notif.id),
                        cursor="pointer",
                    ),
                    width="100%",
                    align="center",
                    spacing="2",
                ),
                rx.text(notif.content, size="2", color="#a1a1aa", margin_top="0.2em"),
                spacing="1",
                align="start",
                width="100%",
            ),
            spacing="3",
            width="100%",
            align="start",
        ),
        padding="1em",
        bg="rgba(24, 24, 27, 0.7)",
        border="1px solid rgba(139, 92, 246, 0.2)",
        border_radius="10px",
        width="100%",
        margin_bottom="0.8em",
    )


def chat_list_item(thread: Dict[str, Any]) -> rx.Component:
    return rx.hstack(
        rx.center(
            rx.icon("store", size=24, color="#a78bfa"),
            width="50px", height="50px",
            bg="rgba(139, 92, 246, 0.15)",
            border_radius="full",
            flex_shrink="0",
            on_click=lambda: AppState.set_active_chat(thread["order_id"].to(int)),
            cursor="pointer",
        ),
        rx.vstack(
            rx.hstack(
                rx.text(
                    "FRUITiE Official Store",
                    weight="bold",
                    size="2",
                    color="#fafafa",
                    on_click=lambda: AppState.set_active_chat(thread["order_id"].to(int)),
                    cursor="pointer",
                    flex="1",
                ),
                rx.text(thread["created_at"].to_string()[:10], size="1", color="#71717a"),
                rx.button(
                    rx.icon("archive", size=13),
                    size="1",
                    variant="ghost",
                    color_scheme="gray",
                    on_click=lambda: AppState.archive_message_thread(thread["order_id"].to(int)),
                    cursor="pointer",
                ),
                rx.button(
                    rx.icon("trash-2", size=13),
                    size="1",
                    variant="ghost",
                    color_scheme="red",
                    on_click=lambda: AppState.delete_message_thread(thread["order_id"].to(int)),
                    cursor="pointer",
                ),
                width="100%",
                align="center",
                spacing="2",
            ),
            rx.text(
                thread["content"].to(str),
                size="2",
                color="#a1a1aa",
                no_of_lines=1,
                on_click=lambda: AppState.set_active_chat(thread["order_id"].to(int)),
                cursor="pointer",
                width="100%",
            ),
            spacing="1",
            width="100%",
        ),
        padding="1em",
        width="100%",
        border_bottom="1px solid rgba(139, 92, 246, 0.1)",
        _hover={"bg": "rgba(139, 92, 246, 0.05)"},
        align="center",
        spacing="4",
    )


# ═══ ARCHIVED HELPERS MERGED HERE ═══
def archived_notification_card(notif: Notification) -> rx.Component:
    return rx.box(
        rx.hstack(
            rx.center(
                rx.icon("archive", size=18, color="#a78bfa"),
                bg="rgba(139, 92, 246, 0.15)",
                padding="0.5em",
                border_radius="full",
                flex_shrink="0",
            ),
            rx.vstack(
                rx.hstack(
                    notification_title(notif.title),
                    rx.spacer(),
                    rx.text(notif.created_at, size="1", color="#71717a"),
                    rx.button(
                        rx.icon("archive-restore", size=13),
                        "Restore",
                        size="1",
                        variant="soft",
                        color_scheme="violet",
                        on_click=lambda: AppState.unarchive_notification(notif.id),
                        cursor="pointer",
                    ),
                    rx.button(
                        rx.icon("trash-2", size=13),
                        size="1",
                        variant="ghost",
                        color_scheme="red",
                        on_click=lambda: AppState.delete_notification(notif.id),
                        cursor="pointer",
                    ),
                    width="100%",
                    align="center",
                    spacing="2",
                ),
                rx.text(notif.content, size="2", color="#a1a1aa", margin_top="0.2em"),
                spacing="1",
                align="start",
                width="100%",
            ),
            spacing="3",
            width="100%",
            align="start",
        ),
        padding="1em",
        bg="rgba(24, 24, 27, 0.45)",
        border="1px dashed rgba(139, 92, 246, 0.25)",
        border_radius="10px",
        width="100%",
        margin_bottom="0.8em",
    )


def archived_chat_list_item(thread: Dict[str, Any]) -> rx.Component:
    return rx.hstack(
        rx.center(
            rx.icon("store", size=24, color="#71717a"),
            width="50px",
            height="50px",
            bg="rgba(139, 92, 246, 0.1)",
            border_radius="full",
            flex_shrink="0",
        ),
        rx.vstack(
            rx.hstack(
                rx.text("FRUITiE Official Store", weight="bold", size="2", color="#a1a1aa", flex="1"),
                rx.text(thread["created_at"].to_string()[:10], size="1", color="#71717a"),
                rx.button(
                    rx.icon("archive-restore", size=13),
                    "Unarchive",
                    size="1",
                    variant="soft",
                    color_scheme="violet",
                    on_click=lambda: AppState.unarchive_message_thread(thread["order_id"].to(int)),
                    cursor="pointer",
                ),
                rx.button(
                    rx.icon("trash-2", size=13),
                    size="1",
                    variant="ghost",
                    color_scheme="red",
                    on_click=lambda: AppState.delete_message_thread(thread["order_id"].to(int)),
                    cursor="pointer",
                ),
                width="100%",
                align="center",
                spacing="2",
            ),
            rx.text(thread["content"].to(str), size="2", color="#71717a", no_of_lines=1),
            spacing="1",
            width="100%",
        ),
        padding="1em",
        width="100%",
        border_bottom="1px solid rgba(139, 92, 246, 0.08)",
        align="center",
        spacing="4",
    )


def chat_detail_view() -> rx.Component:
    return rx.vstack(
        rx.hstack(
            rx.icon("arrow-left", size=20, color="#a78bfa", on_click=AppState.close_active_chat, cursor="pointer"),
            rx.center(
                rx.icon("store", size=16, color="#a78bfa"),
                width="30px", height="30px",
                bg="rgba(139, 92, 246, 0.15)",
                border_radius="full",
            ),
            rx.text("FRUITiE Official Store", weight="bold", size="3", color="#fafafa"),
            rx.spacer(),
            rx.button(
                rx.icon("archive", size=14),
                size="1",
                variant="soft",
                color_scheme="gray",
                on_click=lambda: AppState.archive_message_thread(AppState.active_chat_order_id),
                cursor="pointer",
            ),
            rx.button(
                rx.icon("trash-2", size=14),
                size="1",
                variant="soft",
                color_scheme="red",
                on_click=lambda: AppState.delete_message_thread(AppState.active_chat_order_id),
                cursor="pointer",
            ),
            spacing="3",
            align="center",
            width="100%",
            padding="1em",
            border_bottom="1px solid rgba(139, 92, 246, 0.2)",
            bg="rgba(24, 24, 27, 0.95)",
        ),
        rx.vstack(
            rx.foreach(
                AppState.active_chat_thread,
                lambda m: rx.vstack(
                    rx.box(
                        rx.text(m["content"].to(str), size="2", color="white"),
                        padding="0.8em 1em",
                        bg=rx.cond(m["sender"] == "buyer", "#8b5cf6", "#27272a"),
                        border_radius="16px",
                        border_bottom_right_radius=rx.cond(m["sender"] == "buyer", "4px", "16px"),
                        border_bottom_left_radius=rx.cond(m["sender"] == "buyer", "16px", "4px"),
                        max_width="85%",
                    ),
                    rx.text(m["time"].to(str), size="1", color="#71717a"),
                    width="100%",
                    align=rx.cond(m["sender"] == "buyer", "end", "start"),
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
        rx.form(
            rx.hstack(
                rx.input(
                    placeholder="Type a message...",
                    value=AppState.contact_message,
                    on_change=AppState.set_contact_message,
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
            on_submit=AppState.send_message,
            width="100%",
        ),
        width="100%",
        height="550px",
        bg="rgba(24, 24, 27, 0.7)",
        border="1px solid rgba(139, 92, 246, 0.2)",
        border_radius="14px",
        overflow="hidden",
    )


def customer_messages_page() -> rx.Component:
    return rx.box(
        rx.moment(
            date="2024-01-01",
            interval=3000,
            on_change=AppState.load_data,
            style={"display": "none"},
        ),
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
                    rx.text("View your system notifications and seller messages.", size="2", color="#a1a1aa"),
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
            rx.tabs.root(
                rx.tabs.list(
                    rx.tabs.trigger("Notifications", value="notifications", cursor="pointer"),
                    rx.tabs.trigger("My Messages", value="messages", cursor="pointer"),
                    rx.tabs.trigger("Archived", value="archived", cursor="pointer"),
                    width="100%",
                    margin_bottom="1.5em",
                ),
                rx.tabs.content(
                    rx.cond(
                        AppState.my_notifications.length() > 0,
                        rx.vstack(
                            rx.foreach(
                                AppState.my_notifications,
                                lambda notif: notification_card(notif)
                            ),
                            width="100%",
                            spacing="4",
                        ),
                        rx.center(
                            rx.vstack(
                                rx.center(
                                    rx.html("""
                                        <svg xmlns="http://www.w3.org/2000/svg" width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="#71717a" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                                            <path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9" />
                                            <path d="M10.3 21a1.94 1.94 0 0 0 3.4 0" />
                                            <line x1="2" y1="2" x2="22" y2="22" />
                                        </svg>
                                    """),
                                    bg="rgba(139, 92, 246, 0.12)",
                                    padding="1.2em",
                                    border_radius="full",
                                ),
                                rx.heading("NO NOTIFICATIONS", size="5", weight="bold", color="#a1a1aa"),
                                rx.text("You're all caught up!", size="2", color="#71717a"),
                                align="center",
                                spacing="2",
                            ),
                            padding_y="5em",
                            width="100%",
                        ),
                    ),
                    value="notifications",
                ),
                rx.tabs.content(
                    rx.cond(
                        AppState.active_chat_order_id > 0,
                        chat_detail_view(),
                        rx.box(
                            rx.cond(
                                AppState.chat_threads.length() > 0,
                                rx.vstack(
                                    rx.foreach(
                                        AppState.chat_threads,
                                        lambda thread: chat_list_item(thread)
                                    ),
                                    width="100%",
                                    spacing="0",
                                ),
                                rx.center(
                                    rx.vstack(
                                        rx.center(
                                            rx.html("""
                                                <svg xmlns="http://www.w3.org/2000/svg" width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="#71717a" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                                                    <rect width="20" height="16" x="2" y="4" rx="2" />
                                                    <path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7" />
                                                </svg>
                                            """),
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
                            width="100%",
                            bg="rgba(24, 24, 27, 0.7)",
                            border="1px solid rgba(139, 92, 246, 0.2)",
                            border_radius="14px",
                            overflow="hidden",
                        ),
                    ),
                    value="messages",
                ),
                rx.tabs.content(
                    rx.cond(
                        (AppState.archived_my_notifications.length() > 0)
                        | (AppState.archived_chat_threads.length() > 0),
                        rx.vstack(
                            rx.cond(
                                AppState.archived_chat_threads.length() > 0,
                                rx.vstack(
                                    rx.hstack(
                                        rx.icon("message-square", size=16, color="#a78bfa"),
                                        rx.text("ARCHIVED MESSAGES", size="3", weight="bold", color="#fafafa"),
                                        spacing="2",
                                        align="center",
                                    ),
                                    rx.box(
                                        rx.foreach(
                                            AppState.archived_chat_threads,
                                            lambda thread: archived_chat_list_item(thread),
                                        ),
                                        width="100%",
                                        bg="rgba(24, 24, 27, 0.7)",
                                        border="1px solid rgba(139, 92, 246, 0.2)",
                                        border_radius="14px",
                                        overflow="hidden",
                                    ),
                                    width="100%",
                                    spacing="2",
                                    margin_bottom="2em",
                                ),
                            ),
                            rx.cond(
                                AppState.archived_my_notifications.length() > 0,
                                rx.vstack(
                                    rx.hstack(
                                        rx.icon("bell", size=16, color="#a78bfa"),
                                        rx.text("ARCHIVED NOTIFICATIONS", size="3", weight="bold", color="#fafafa"),
                                        spacing="2",
                                        align="center",
                                    ),
                                    rx.vstack(
                                        rx.foreach(
                                            AppState.archived_my_notifications,
                                            lambda notif: archived_notification_card(notif),
                                        ),
                                        width="100%",
                                    ),
                                    width="100%",
                                    spacing="2",
                                ),
                            ),
                            width="100%",
                            spacing="4",
                        ),
                        rx.center(
                            rx.vstack(
                                rx.center(
                                    rx.icon("archive", size=40, color="#71717a"),
                                    bg="rgba(139, 92, 246, 0.12)",
                                    padding="1.2em",
                                    border_radius="full",
                                ),
                                rx.heading("NO ARCHIVED ITEMS", size="5", weight="bold", color="#a1a1aa"),
                                rx.text("Archived messages and notifications will appear here.", size="2", color="#71717a"),
                                align="center",
                                spacing="2",
                            ),
                            padding_y="5em",
                            width="100%",
                        ),
                    ),
                    value="archived",
                ),
                default_value="notifications",
                width="100%",
            ),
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