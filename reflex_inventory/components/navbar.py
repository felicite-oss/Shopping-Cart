import reflex as rx
from ..state import AppState


def _nav_item(label: str, href: str, icon_name: str, active: bool = False, badge: str = "") -> rx.Component:
    return rx.link(
        rx.hstack(
            rx.icon(icon_name, size=16),
            rx.text(label, size="2", weight="bold", letter_spacing="0.02em"),
            rx.cond(badge != "", rx.badge(badge, color_scheme="violet", variant="solid", size="1", radius="full")),
            spacing="2",
            align="center",
            padding="0.55em 1em",
            border_radius="10px",
            bg=rx.cond(active, "rgba(139, 92, 246, 0.18)", "transparent"),
            border=rx.cond(active, "1px solid rgba(139, 92, 246, 0.55)", "1px solid transparent"),
            color=rx.cond(active, "#c4b5fd", "#a1a1aa"),
            box_shadow=rx.cond(active, "0 0 18px rgba(139, 92, 246, 0.35)", "none"),
            transition="all 0.2s ease",
            _hover={
                "bg": "rgba(139, 92, 246, 0.1)",
                "color": "#ede9fe",
                "border_color": "rgba(139, 92, 246, 0.4)",
            },
        ),
        href=href,
        underline="none",
    )


def _level_ring() -> rx.Component:
    return rx.hstack(
        rx.box(
            rx.text("LV", size="1", weight="bold", color="#09090b"),
            bg="linear-gradient(135deg, #a78bfa, #7c3aed)",
            padding="0.35em 0.6em",
            border_radius="8px",
            box_shadow="0 0 14px rgba(139, 92, 246, 0.6)",
        ),
        rx.vstack(
            rx.text(AppState.username, size="2", weight="bold", color="#fafafa"),
            rx.text("Role: User", size="1", color="#a78bfa", weight="medium"),
            spacing="0",
            align="start",
        ),
        spacing="2",
        align="center",
    )


def navbar(active_page: str = "") -> rx.Component:
    return rx.box(
        rx.hstack(
            # Brand with icon
            rx.hstack(
                rx.center(
                    rx.icon("apple", size=20, color="#09090b"),
                    bg="linear-gradient(135deg, #c4b5fd, #7c3aed)",
                    padding="0.5em",
                    border_radius="10px",
                    box_shadow="0 0 20px rgba(139, 92, 246, 0.5)",
                ),
                rx.heading(
                    "FRUITiE",
                    size="4",
                    weight="bold",
                    letter_spacing="0.08em",
                    color="#fafafa",
                ),
                spacing="2",
                align="center",
            ),
            # Role-based nav
            rx.cond(
                AppState.role == "admin",
                rx.hstack(
                    _nav_item("Dashboard", "/admin", "layout-dashboard", active_page == "dashboard"),
                    _nav_item("Inventory", "/admin/inventory", "package", active_page == "inventory"),
                    _nav_item("Sales Log", "/admin/orders", "scroll-text", active_page == "orders"),
                    _nav_item("Inbox", "/admin/messages", "message-square", active_page == "messages"),
                    spacing="2",
                    margin_left="2em",
                ),
                rx.hstack(
                    _nav_item("Shop", "/store", "store", active_page == "store"),
                    rx.link(
                        rx.hstack(
                            rx.icon("shopping-basket", size=16),
                            rx.text("My Basket", size="2", weight="bold"),
                            rx.badge(AppState.cart_count, color_scheme="violet", variant="solid", size="1", radius="full"),
                            spacing="2",
                            align="center",
                            padding="0.55em 1em",
                            border_radius="10px",
                            bg=rx.cond(active_page == "cart", "rgba(139, 92, 246, 0.18)", "transparent"),
                            border=rx.cond(active_page == "cart", "1px solid rgba(139, 92, 246, 0.55)", "1px solid transparent"),
                            color=rx.cond(active_page == "cart", "#c4b5fd", "#a1a1aa"),
                            _hover={"bg": "rgba(139, 92, 246, 0.1)", "color": "#ede9fe"},
                            transition="all 0.2s ease",
                        ),
                        href="/cart",
                        underline="none",
                    ),
                    _nav_item("My Orders", "/my-orders", "package-check", active_page == "my_orders"),
                    # ═══ NEW: Buyer Inbox ═══
                    _nav_item("Inbox", "/my-inbox", "mail", active_page == "my_inbox"),
                    spacing="2",
                    margin_left="2em",
                ),
            ),
            rx.spacer(),
            # Player badge + logout
            rx.hstack(
                _level_ring(),
                rx.button(
                    rx.icon("power", size=15),
                    "Logout",
                    on_click=lambda: AppState.set_is_logout_open(True),
                    variant="soft",
                    color_scheme="red",
                    size="2",
                    cursor="pointer",
                    border_radius="10px",
                ),
                spacing="3",
                align="center",
            ),
            width="100%",
            max_width="100%",
            padding_x="4em",
            padding_y="0.85em",
            margin="0 auto",
            align="center",
        ),
        # Logout dialog
        rx.alert_dialog.root(
            rx.alert_dialog.content(
                rx.alert_dialog.title("Confirm Logout"),
                rx.alert_dialog.description(
                    "Are you sure you want to log out? Your basket will be cleared.",
                    size="2",
                ),
                rx.hstack(
                    rx.alert_dialog.cancel(
                        rx.button("Cancel", variant="soft", color_scheme="gray", cursor="pointer")
                    ),
                    rx.alert_dialog.action(
                        rx.button("Yes, Logout", color_scheme="red", on_click=AppState.confirm_logout, cursor="pointer")
                    ),
                    spacing="3",
                    justify="end",
                    margin_top="1.2em",
                ),
            ),
            open=AppState.is_logout_open,
            on_open_change=AppState.set_is_logout_open,
        ),
        width="100%",
        bg="rgba(9, 9, 11, 0.85)",
        backdrop_filter="blur(16px)",
        border_bottom="1px solid rgba(139, 92, 246, 0.25)",
        position="sticky",
        top="0",
        z_index="50",
    )