import reflex as rx
from ..state import AppState
from ..components.navbar import navbar
from typing import Dict, Any
from ..models import Notification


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


# ── Responsive SVG wrapper (replaces fixed px SVGs) ──
def _svg_box(svg_inner: str, color: str = "#a78bfa",
             initial: str = "13px", sm: str = "14px", md: str = "15px",
             lg: str = "16px", xl: str = "18px") -> rx.Component:
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%" '
        f'viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" '
        f'stroke-linecap="round" stroke-linejoin="round">{svg_inner}</svg>'
    )
    return rx.box(
        rx.html(svg),
        width=rx.breakpoints(initial=initial, sm=sm, md=md, lg=lg, xl=xl),
        height=rx.breakpoints(initial=initial, sm=sm, md=md, lg=lg, xl=xl),
        display="flex",
        align_items="center",
        justify_content="center",
        flex_shrink="0",
    )


def notification_title(title: rx.Var[str]) -> rx.Component:
    """Replaces emojis in the title with responsive SVG icons."""
    return rx.hstack(
        rx.cond(
            title.contains("🍎"),
            _svg_box(
                '<path d="M12 20.94c1.5 0 2.75 1.06 4 1.06 3 0 6-8 6-12.22A4.91 4.91 0 0 0 17 5c-2.22 0-4 1.44-5 2-1-.56-2.78-2-5-2a4.9 4.9 0 0 0-5 4.78C2 14 5 22 8 22c1.25 0 2.5-1.06 4-1.06Z"/><path d="M10 2c1 .5 2 2 2 5"/>',
                color="#ef4444",
                initial="12px", sm="13px", md="14px", lg="15px", xl="16px",
            ),
            rx.fragment()
        ),
        rx.cond(
            title.contains("⚠️"),
            _svg_box(
                '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
                color="#facc15",
                initial="12px", sm="13px", md="14px", lg="15px", xl="16px",
            ),
            rx.fragment()
        ),
        rx.cond(
            title.contains("🎉"),
            _svg_box(
                '<path d="m12 3-1.912 5.813a2 2 0 0 1-1.275 1.275L3 12l5.813 1.912a2 2 0 0 1 1.275 1.275L12 21l1.912-5.813a2 2 0 0 1 1.275-1.275L21 12l-5.813-1.912a2 2 0 0 1-1.275-1.275L12 3Z"/><path d="M5 3v4"/><path d="M19 17v4"/><path d="M3 5h4"/><path d="M17 19h4"/>',
                color="#a78bfa",
                initial="12px", sm="13px", md="14px", lg="15px", xl="16px",
            ),
            rx.fragment()
        ),
        rx.cond(
            title.contains("📦"),
            _svg_box(
                '<path d="m7.5 4.27 9 5.15"/><path d="M21 8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16Z"/><path d="m3.3 7 8.7 5 8.7-5"/><path d="M12 22V12"/>',
                color="#f59e0b",
                initial="12px", sm="13px", md="14px", lg="15px", xl="16px",
            ),
            rx.fragment()
        ),
        rx.text(
            title.replace("🍎", "").replace("⚠️", "").replace("🎉", "").replace("📦", "").strip(),
            size="2",
            weight="bold",
            color="#fafafa",
            font_size=rx.breakpoints(
                initial="12px", sm="12px", md="13px", lg="13px", xl="14px"
            ),
            white_space="normal",
        ),
        spacing=rx.breakpoints(initial="1", md="2"),
        align="center",
        flex_wrap="wrap",
        min_width="0",
    )


def notification_card(notif: Notification) -> rx.Component:
    return rx.box(
        rx.hstack(
            rx.center(
                _svg_box(
                    '<path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9" /><path d="M10.3 21a1.94 1.94 0 0 0 3.4 0" />',
                    color="#a78bfa",
                    initial="16px", sm="18px", md="19px", lg="20px",
                ),
                bg="rgba(139, 92, 246, 0.15)",
                padding=rx.breakpoints(initial="0.45em", md="0.5em"),
                border_radius="full",
                flex_shrink="0",
            ),
            rx.vstack(
                rx.hstack(
                    notification_title(notif.title),
                    rx.spacer(),
                    rx.text(
                        notif.created_at,
                        size="1",
                        color="#71717a",
                        font_size=rx.breakpoints(initial="9px", md="10px", lg="11px"),
                        white_space="nowrap",
                        flex_shrink="0",
                    ),
                    rx.hstack(
                        rx.button(
                            rx.icon(
                                "archive",
                                size=13,
                                width=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                                height=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                            ),
                            size="1",
                            variant="ghost",
                            color_scheme="gray",
                            on_click=lambda: AppState.archive_notification(notif.id),
                            cursor="pointer",
                            height=rx.breakpoints(initial="26px", md="28px"),
                            padding_x=rx.breakpoints(initial="0.4em", md="0.55em"),
                        ),
                        rx.button(
                            rx.icon(
                                "trash-2",
                                size=13,
                                width=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                                height=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                            ),
                            size="1",
                            variant="ghost",
                            color_scheme="red",
                            on_click=lambda: AppState.delete_notification(notif.id),
                            cursor="pointer",
                            height=rx.breakpoints(initial="26px", md="28px"),
                            padding_x=rx.breakpoints(initial="0.4em", md="0.55em"),
                        ),
                        spacing=rx.breakpoints(initial="1", md="2"),
                        align="center",
                        flex_shrink="0",
                    ),
                    width="100%",
                    align="center",
                    spacing=rx.breakpoints(initial="1", md="2"),
                    flex_wrap="wrap",
                ),
                rx.text(
                    notif.content,
                    size="2",
                    color="#a1a1aa",
                    margin_top="0.2em",
                    font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                    white_space="normal",
                    line_height="1.4",
                ),
                spacing="1",
                align="start",
                width="100%",
                min_width="0",
            ),
            spacing=rx.breakpoints(initial="2", sm="3", md="3"),
            width="100%",
            align="start",
            min_width="0",
        ),
        padding=rx.breakpoints(
            initial="0.8em", sm="0.9em", md="1em", lg="1.1em"
        ),
        bg="rgba(24, 24, 27, 0.7)",
        border="1px solid rgba(139, 92, 246, 0.2)",
        border_radius=rx.breakpoints(initial="8px", md="10px"),
        width="100%",
        margin_bottom=rx.breakpoints(initial="0.6em", md="0.8em"),
    )


def chat_list_item(thread: Dict[str, Any]) -> rx.Component:
    return rx.hstack(
        rx.center(
            rx.icon(
                "store",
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
                    font_size=rx.breakpoints(
                        initial="12px", sm="12px", md="13px", lg="13px", xl="14px"
                    ),
                    white_space="normal",
                    min_width="0",
                ),
                rx.text(
                    thread["created_at"].to_string()[:10],
                    size="1",
                    color="#71717a",
                    font_size=rx.breakpoints(initial="9px", md="10px", lg="11px"),
                    white_space="nowrap",
                    flex_shrink="0",
                ),
                rx.hstack(
                    rx.button(
                        rx.icon(
                            "archive",
                            size=13,
                            width=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                            height=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                        ),
                        size="1",
                        variant="ghost",
                        color_scheme="gray",
                        on_click=lambda: AppState.archive_message_thread(thread["order_id"].to(int)),
                        cursor="pointer",
                        height=rx.breakpoints(initial="26px", md="28px"),
                        padding_x=rx.breakpoints(initial="0.4em", md="0.55em"),
                    ),
                    rx.button(
                        rx.icon(
                            "trash-2",
                            size=13,
                            width=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                            height=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                        ),
                        size="1",
                        variant="ghost",
                        color_scheme="red",
                        on_click=lambda: AppState.delete_message_thread(thread["order_id"].to(int)),
                        cursor="pointer",
                        height=rx.breakpoints(initial="26px", md="28px"),
                        padding_x=rx.breakpoints(initial="0.4em", md="0.55em"),
                    ),
                    spacing=rx.breakpoints(initial="1", md="2"),
                    align="center",
                    flex_shrink="0",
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
                on_click=lambda: AppState.set_active_chat(thread["order_id"].to(int)),
                cursor="pointer",
                width="100%",
                font_size=rx.breakpoints(
                    initial="11px", sm="11px", md="12px", lg="12px", xl="13px"
                ),
                white_space="nowrap",
                overflow="hidden",
                text_overflow="ellipsis",
            ),
            spacing="1",
            width="100%",
            min_width="0",
        ),
        padding=rx.breakpoints(
            initial="0.75em", sm="0.85em", md="1em", lg="1.1em"
        ),
        width="100%",
        border_bottom="1px solid rgba(139, 92, 246, 0.1)",
        _hover={"bg": "rgba(139, 92, 246, 0.05)"},
        align="center",
        spacing=rx.breakpoints(initial="2", sm="3", md="4"),
    )


# ═══ ARCHIVED HELPERS ═══
def archived_notification_card(notif: Notification) -> rx.Component:
    return rx.box(
        rx.hstack(
            rx.center(
                rx.icon(
                    "archive",
                    color="#a78bfa",
                    size=18,
                    width=rx.breakpoints(initial="14px", md="16px", lg="18px"),
                    height=rx.breakpoints(initial="14px", md="16px", lg="18px"),
                ),
                bg="rgba(139, 92, 246, 0.15)",
                padding=rx.breakpoints(initial="0.45em", md="0.5em"),
                border_radius="full",
                flex_shrink="0",
            ),
            rx.vstack(
                rx.hstack(
                    notification_title(notif.title),
                    rx.spacer(),
                    rx.text(
                        notif.created_at,
                        size="1",
                        color="#71717a",
                        font_size=rx.breakpoints(initial="9px", md="10px", lg="11px"),
                        white_space="nowrap",
                        flex_shrink="0",
                    ),
                    rx.hstack(
                        rx.button(
                            rx.icon(
                                "archive-restore",
                                size=13,
                                width=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                                height=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                            ),
                            rx.text("Restore", font_size=rx.breakpoints(initial="9px", md="10px", lg="11px")),
                            size="1",
                            variant="soft",
                            color_scheme="violet",
                            on_click=lambda: AppState.unarchive_notification(notif.id),
                            cursor="pointer",
                            height=rx.breakpoints(initial="26px", md="28px"),
                            padding_x=rx.breakpoints(initial="0.45em", md="0.6em"),
                        ),
                        rx.button(
                            rx.icon(
                                "trash-2",
                                size=13,
                                width=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                                height=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                            ),
                            size="1",
                            variant="ghost",
                            color_scheme="red",
                            on_click=lambda: AppState.delete_notification(notif.id),
                            cursor="pointer",
                            height=rx.breakpoints(initial="26px", md="28px"),
                            padding_x=rx.breakpoints(initial="0.4em", md="0.55em"),
                        ),
                        spacing=rx.breakpoints(initial="1", md="2"),
                        align="center",
                        flex_shrink="0",
                    ),
                    width="100%",
                    align="center",
                    spacing=rx.breakpoints(initial="1", md="2"),
                    flex_wrap="wrap",
                ),
                rx.text(
                    notif.content,
                    size="2",
                    color="#a1a1aa",
                    margin_top="0.2em",
                    font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                    white_space="normal",
                    line_height="1.4",
                ),
                spacing="1",
                align="start",
                width="100%",
                min_width="0",
            ),
            spacing=rx.breakpoints(initial="2", sm="3"),
            width="100%",
            align="start",
            min_width="0",
        ),
        padding=rx.breakpoints(initial="0.8em", sm="0.9em", md="1em"),
        bg="rgba(24, 24, 27, 0.45)",
        border="1px dashed rgba(139, 92, 246, 0.25)",
        border_radius=rx.breakpoints(initial="8px", md="10px"),
        width="100%",
        margin_bottom=rx.breakpoints(initial="0.6em", md="0.8em"),
    )


def archived_chat_list_item(thread: Dict[str, Any]) -> rx.Component:
    return rx.hstack(
        rx.center(
            rx.icon(
                "store",
                color="#71717a",
                size=24,
                width=rx.breakpoints(initial="16px", sm="18px", md="20px", lg="24px"),
                height=rx.breakpoints(initial="16px", sm="18px", md="20px", lg="24px"),
            ),
            width=rx.breakpoints(initial="36px", sm="40px", md="46px", lg="50px"),
            height=rx.breakpoints(initial="36px", sm="40px", md="46px", lg="50px"),
            bg="rgba(139, 92, 246, 0.1)",
            border_radius="full",
            flex_shrink="0",
        ),
        rx.vstack(
            rx.hstack(
                rx.text(
                    "FRUITiE Official Store",
                    weight="bold",
                    size="2",
                    color="#a1a1aa",
                    flex="1",
                    font_size=rx.breakpoints(
                        initial="12px", sm="12px", md="13px", lg="13px", xl="14px"
                    ),
                    white_space="normal",
                    min_width="0",
                ),
                rx.text(
                    thread["created_at"].to_string()[:10],
                    size="1",
                    color="#71717a",
                    font_size=rx.breakpoints(initial="9px", md="10px", lg="11px"),
                    white_space="nowrap",
                    flex_shrink="0",
                ),
                rx.hstack(
                    rx.button(
                        rx.icon(
                            "archive-restore",
                            size=13,
                            width=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                            height=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                        ),
                        rx.text("Unarchive", font_size=rx.breakpoints(initial="9px", md="10px", lg="11px")),
                        size="1",
                        variant="soft",
                        color_scheme="violet",
                        on_click=lambda: AppState.unarchive_message_thread(thread["order_id"].to(int)),
                        cursor="pointer",
                        height=rx.breakpoints(initial="26px", md="28px"),
                        padding_x=rx.breakpoints(initial="0.45em", md="0.6em"),
                    ),
                    rx.button(
                        rx.icon(
                            "trash-2",
                            size=13,
                            width=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                            height=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                        ),
                        size="1",
                        variant="ghost",
                        color_scheme="red",
                        on_click=lambda: AppState.delete_message_thread(thread["order_id"].to(int)),
                        cursor="pointer",
                        height=rx.breakpoints(initial="26px", md="28px"),
                        padding_x=rx.breakpoints(initial="0.4em", md="0.55em"),
                    ),
                    spacing=rx.breakpoints(initial="1", md="2"),
                    align="center",
                    flex_shrink="0",
                ),
                width="100%",
                align="center",
                spacing=rx.breakpoints(initial="1", md="2"),
                flex_wrap="wrap",
            ),
            rx.text(
                thread["content"].to(str),
                size="2",
                color="#71717a",
                no_of_lines=1,
                width="100%",
                font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                white_space="nowrap",
                overflow="hidden",
                text_overflow="ellipsis",
            ),
            spacing="1",
            width="100%",
            min_width="0",
        ),
        padding=rx.breakpoints(initial="0.75em", sm="0.85em", md="1em"),
        width="100%",
        border_bottom="1px solid rgba(139, 92, 246, 0.08)",
        align="center",
        spacing=rx.breakpoints(initial="2", sm="3", md="4"),
    )


def chat_detail_view() -> rx.Component:
    return rx.vstack(
        # Header
        rx.hstack(
            rx.icon(
                "arrow-left",
                color="#a78bfa",
                size=20,
                on_click=AppState.close_active_chat,
                cursor="pointer",
                width=rx.breakpoints(initial="16px", sm="18px", md="20px"),
                height=rx.breakpoints(initial="16px", sm="18px", md="20px"),
                flex_shrink="0",
            ),
            rx.center(
                rx.icon(
                    "store",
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
            rx.text(
                "FRUITiE Official Store",
                weight="bold",
                size="3",
                color="#fafafa",
                font_size=rx.breakpoints(initial="13px", sm="14px", md="15px", lg="16px"),
                overflow="hidden",
                text_overflow="ellipsis",
                white_space="nowrap",
                flex="1",
                min_width="0",
            ),
            rx.hstack(
                rx.button(
                    rx.icon(
                        "archive",
                        size=14,
                        width=rx.breakpoints(initial="11px", md="12px", lg="14px"),
                        height=rx.breakpoints(initial="11px", md="12px", lg="14px"),
                    ),
                    size="1",
                    variant="soft",
                    color_scheme="gray",
                    on_click=lambda: AppState.archive_message_thread(AppState.active_chat_order_id),
                    cursor="pointer",
                    height=rx.breakpoints(initial="28px", md="32px"),
                    padding_x=rx.breakpoints(initial="0.45em", md="0.65em"),
                ),
                rx.button(
                    rx.icon(
                        "trash-2",
                        size=14,
                        width=rx.breakpoints(initial="11px", md="12px", lg="14px"),
                        height=rx.breakpoints(initial="11px", md="12px", lg="14px"),
                    ),
                    size="1",
                    variant="soft",
                    color_scheme="red",
                    on_click=lambda: AppState.delete_message_thread(AppState.active_chat_order_id),
                    cursor="pointer",
                    height=rx.breakpoints(initial="28px", md="32px"),
                    padding_x=rx.breakpoints(initial="0.45em", md="0.65em"),
                ),
                spacing=rx.breakpoints(initial="1", md="2"),
                align="center",
                flex_shrink="0",
            ),
            spacing=rx.breakpoints(initial="2", md="3"),
            align="center",
            width="100%",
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
                AppState.active_chat_thread,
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
                        bg=rx.cond(m["sender"] == "buyer", "#8b5cf6", "#27272a"),
                        border_radius=rx.breakpoints(initial="12px", md="16px"),
                        border_bottom_right_radius=rx.cond(m["sender"] == "buyer", "4px", "16px"),
                        border_bottom_left_radius=rx.cond(m["sender"] == "buyer", "16px", "4px"),
                        max_width=rx.breakpoints(initial="90%", md="85%"),
                    ),
                    rx.text(
                        m["time"].to(str),
                        size="1",
                        color="#71717a",
                        font_size=rx.breakpoints(initial="9px", md="10px", lg="11px"),
                    ),
                    width="100%",
                    align=rx.cond(m["sender"] == "buyer", "end", "start"),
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
                    placeholder="Type a message...",
                    value=AppState.contact_message,
                    on_change=AppState.set_contact_message,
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
            on_submit=AppState.send_message,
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
            # ── Header ──
            rx.hstack(
                rx.vstack(
                    rx.hstack(
                        _r_icon("mail", "#a78bfa", initial="16px", sm="18px", md="20px"),
                        rx.heading(
                            "MY INBOX",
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
                        "View your system notifications and seller messages.",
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
                            "BACK TO ORDERS",
                            font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                        ),
                        variant="outline",
                        color_scheme="violet",
                        cursor="pointer",
                        border_radius=rx.breakpoints(initial="8px", md="10px"),
                        height=rx.breakpoints(initial="32px", md="36px"),
                        padding_x=rx.breakpoints(initial="0.6em", md="0.9em"),
                    ),
                    href="/my-orders",
                    underline="none",
                ),
                width="100%",
                align=rx.breakpoints(initial="start", md="center"),
                margin_bottom=rx.breakpoints(initial="1.2em", md="1.6em", lg="2em"),
                spacing="3",
                flex_wrap="wrap",
            ),

            # ── Tabs ──
            rx.tabs.root(
                rx.tabs.list(
                    rx.tabs.trigger(
                        "Notifications",
                        value="notifications",
                        cursor="pointer",
                        font_size=rx.breakpoints(initial="11px", sm="12px", md="13px", lg="14px"),
                    ),
                    rx.tabs.trigger(
                        "My Messages",
                        value="messages",
                        cursor="pointer",
                        font_size=rx.breakpoints(initial="11px", sm="12px", md="13px", lg="14px"),
                    ),
                    rx.tabs.trigger(
                        "Archived",
                        value="archived",
                        cursor="pointer",
                        font_size=rx.breakpoints(initial="11px", sm="12px", md="13px", lg="14px"),
                    ),
                    width="100%",
                    margin_bottom=rx.breakpoints(initial="1em", md="1.5em"),
                    overflow_x="auto",
                ),

                # Tab 1: Notifications
                rx.tabs.content(
                    rx.cond(
                        AppState.my_notifications.length() > 0,
                        rx.vstack(
                            rx.foreach(
                                AppState.my_notifications,
                                lambda notif: notification_card(notif)
                            ),
                            width="100%",
                            spacing=rx.breakpoints(initial="2", md="4"),
                        ),
                        rx.center(
                            rx.vstack(
                                rx.center(
                                    _svg_box(
                                        '<path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9" /><path d="M10.3 21a1.94 1.94 0 0 0 3.4 0" /><line x1="2" y1="2" x2="22" y2="22" />',
                                        color="#71717a",
                                        initial="28px", sm="34px", md="40px",
                                    ),
                                    bg="rgba(139, 92, 246, 0.12)",
                                    padding=rx.breakpoints(initial="0.9em", md="1.2em"),
                                    border_radius="full",
                                ),
                                rx.heading(
                                    "NO NOTIFICATIONS",
                                    size="5",
                                    weight="bold",
                                    color="#a1a1aa",
                                    font_size=rx.breakpoints(
                                        initial="15px", md="17px", lg="20px"
                                    ),
                                    text_align="center",
                                ),
                                rx.text(
                                    "You're all caught up!",
                                    size="2",
                                    color="#71717a",
                                    font_size=rx.breakpoints(
                                        initial="11px", md="12px", lg="13px"
                                    ),
                                    text_align="center",
                                ),
                                align="center",
                                spacing="2",
                            ),
                            padding_y=rx.breakpoints(initial="3em", md="5em"),
                            width="100%",
                        ),
                    ),
                    value="notifications",
                ),

                # Tab 2: My Messages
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
                                            _svg_box(
                                                '<rect width="20" height="16" x="2" y="4" rx="2" /><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7" />',
                                                color="#71717a",
                                                initial="28px", sm="34px", md="40px",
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
                                            font_size=rx.breakpoints(
                                                initial="15px", md="17px", lg="20px"
                                            ),
                                            text_align="center",
                                        ),
                                        rx.text(
                                            "You haven't contacted the seller yet.",
                                            size="2",
                                            color="#71717a",
                                            font_size=rx.breakpoints(
                                                initial="11px", md="12px", lg="13px"
                                            ),
                                            text_align="center",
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
                    value="messages",
                ),

                # Tab 3: Archived
                rx.tabs.content(
                    rx.cond(
                        (AppState.archived_my_notifications.length() > 0)
                        | (AppState.archived_chat_threads.length() > 0),
                        rx.vstack(
                            rx.cond(
                                AppState.archived_chat_threads.length() > 0,
                                rx.vstack(
                                    rx.hstack(
                                        rx.icon(
                                            "message-square",
                                            color="#a78bfa",
                                            size=16,
                                            width=rx.breakpoints(initial="13px", md="15px", lg="16px"),
                                            height=rx.breakpoints(initial="13px", md="15px", lg="16px"),
                                        ),
                                        rx.text(
                                            "ARCHIVED MESSAGES",
                                            size="3",
                                            weight="bold",
                                            color="#fafafa",
                                            font_size=rx.breakpoints(
                                                initial="12px", md="14px", lg="15px"
                                            ),
                                        ),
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
                                        border_radius=rx.breakpoints(initial="12px", md="14px"),
                                        overflow="hidden",
                                    ),
                                    width="100%",
                                    spacing="2",
                                    margin_bottom=rx.breakpoints(initial="1.2em", md="2em"),
                                ),
                            ),
                            rx.cond(
                                AppState.archived_my_notifications.length() > 0,
                                rx.vstack(
                                    rx.hstack(
                                        rx.icon(
                                            "bell",
                                            color="#a78bfa",
                                            size=16,
                                            width=rx.breakpoints(initial="13px", md="15px", lg="16px"),
                                            height=rx.breakpoints(initial="13px", md="15px", lg="16px"),
                                        ),
                                        rx.text(
                                            "ARCHIVED NOTIFICATIONS",
                                            size="3",
                                            weight="bold",
                                            color="#fafafa",
                                            font_size=rx.breakpoints(
                                                initial="12px", md="14px", lg="15px"
                                            ),
                                        ),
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
                            spacing=rx.breakpoints(initial="2", md="4"),
                        ),
                        rx.center(
                            rx.vstack(
                                rx.center(
                                    rx.icon(
                                        "archive",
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
                                    "NO ARCHIVED ITEMS",
                                    size="5",
                                    weight="bold",
                                    color="#a1a1aa",
                                    font_size=rx.breakpoints(
                                        initial="15px", md="17px", lg="20px"
                                    ),
                                    text_align="center",
                                ),
                                rx.text(
                                    "Archived messages and notifications will appear here.",
                                    size="2",
                                    color="#71717a",
                                    font_size=rx.breakpoints(
                                        initial="11px", md="12px", lg="13px"
                                    ),
                                    text_align="center",
                                ),
                                align="center",
                                spacing="2",
                            ),
                            padding_y=rx.breakpoints(initial="3em", md="5em"),
                            width="100%",
                        ),
                    ),
                    value="archived",
                ),
                default_value="notifications",
                width="100%",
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