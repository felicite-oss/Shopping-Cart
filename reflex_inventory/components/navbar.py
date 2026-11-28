import reflex as rx
from ..state import AppState


def nav_link(label: str, href: str, icon_name: str, active: bool = False) -> rx.Component:
    return rx.link(
        rx.hstack(
            rx.icon(icon_name, size=16),
            rx.text(label, size="2", weight="medium"),
            spacing="2",
            align="center",
            padding="0.5em 0.9em",
            border_radius="8px",
            bg="var(--indigo-3)" if active else "transparent",
            color="var(--indigo-11)" if active else "var(--gray-11)",
            _hover={"bg": "var(--gray-3)"},
        ),
        href=href,
        underline="none",
    )


def navbar(active_page: str = "") -> rx.Component:
    return rx.box(
        rx.hstack(
            # Brand
            rx.hstack(
                rx.center(
                    rx.icon("boxes", size=20, color="white"),
                    bg="var(--indigo-9)",
                    padding="0.5em",
                    border_radius="8px",
                ),
                rx.heading("StockFlow", size="4", weight="bold"),
                spacing="2",
                align="center",
            ),
            # Role-Based Navigation Links
            rx.cond(
                AppState.role == "admin",
                rx.hstack(
                    nav_link("Dashboard", "/admin", "layout-dashboard", active_page == "dashboard"),
                    nav_link("Inventory", "/admin/inventory", "package", active_page == "inventory"),
                    nav_link("Order Logs", "/admin/orders", "receipt", active_page == "orders"),
                    spacing="2",
                    margin_left="2em",
                ),
                rx.hstack(
                    nav_link("Storefront", "/store", "store", active_page == "store"),
                    rx.link(
                        rx.hstack(
                            rx.icon("shopping-cart", size=16),
                            rx.text("My Cart", size="2", weight="medium"),
                            rx.badge(AppState.cart_count, color_scheme="indigo", variant="solid", radius="full"),
                            spacing="2",
                            align="center",
                            padding="0.5em 0.9em",
                            border_radius="8px",
                            bg="var(--indigo-3)" if active_page == "cart" else "transparent",
                            color="var(--indigo-11)" if active_page == "cart" else "var(--gray-11)",
                            _hover={"bg": "var(--gray-3)"},
                        ),
                        href="/cart",
                        underline="none",
                    ),
                    spacing="2",
                    margin_left="2em",
                ),
            ),
            rx.spacer(),
            # User Badge & Logout Trigger
            rx.hstack(
                rx.badge(
                    rx.icon("user", size=14),
                    AppState.username,
                    color_scheme="indigo",
                    variant="soft",
                    size="2",
                ),
                rx.button(
                    rx.icon("log-out", size=15),
                    "Logout",
                    on_click=lambda: AppState.set_is_logout_open(True),
                    color_scheme="red",
                    variant="soft",
                    size="2",
                    cursor="pointer",
                ),
                spacing="3",
                align="center",
            ),
            width="100%",
            max_width="1360px",
            margin="0 auto",
            padding="0.85em 2em",
            align="center",
        ),
        # --- Logout Confirmation Alert Dialog ---
        rx.alert_dialog.root(
            rx.alert_dialog.content(
                rx.alert_dialog.title("Confirm Logout"),
                rx.alert_dialog.description(
                    "Are you sure you want to log out? Any unsaved cart items will be cleared.",
                    size="2",
                ),
                rx.hstack(
                    rx.alert_dialog.cancel(
                        rx.button("No, Stay", variant="soft", color_scheme="gray", cursor="pointer")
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
        bg="white",
        border_bottom="1px solid var(--gray-4)",
        position="sticky",
        top="0",
        z_index="50",
    )