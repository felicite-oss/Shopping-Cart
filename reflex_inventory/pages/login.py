import reflex as rx
from ..state import AppState


def login_page() -> rx.Component:
    return rx.center(
        rx.card(
            rx.vstack(
                rx.center(
                    rx.icon("boxes", size=28, color="white"),
                    bg="var(--indigo-9)",
                    padding="0.8em",
                    border_radius="12px",
                ),
                rx.vstack(
                    rx.heading("StockFlow", size="6", weight="bold"),
                    rx.text(
                        "Inventory Management & Storefront System",
                        size="2",
                        color="gray",
                        align="center",
                    ),
                    spacing="1",
                    align="center",
                ),
                rx.divider(margin_y="0.5em"),
                rx.vstack(
                    rx.text("Username", size="2", weight="medium"),
                    rx.input(
                        placeholder="Enter username",
                        value=AppState.login_username,
                        on_change=AppState.set_login_username,
                        size="3",
                        width="100%",
                    ),
                    rx.text("Password", size="2", weight="medium", margin_top="0.5em"),
                    rx.input(
                        placeholder="Enter password",
                        type="password",
                        value=AppState.login_password,
                        on_change=AppState.set_login_password,
                        size="3",
                        width="100%",
                    ),
                    rx.cond(
                        AppState.login_error != "",
                        rx.callout(
                            AppState.login_error,
                            icon="triangle-alert",
                            color_scheme="red",
                            size="1",
                            width="100%",
                        ),
                    ),
                    rx.button(
                        "Sign In",
                        on_click=AppState.login,
                        size="3",
                        width="100%",
                        margin_top="0.5em",
                        cursor="pointer",
                    ),
                    spacing="2",
                    width="100%",
                ),
                rx.divider(margin_y="0.5em"),
                rx.vstack(
                    rx.text("Quick Demo Login:", size="1", color="gray", weight="medium"),
                    rx.hstack(
                        rx.button(
                            rx.icon("shield", size=14),
                            "Admin",
                            on_click=AppState.fill_admin_demo,
                            variant="outline",
                            size="2",
                            flex="1",
                            cursor="pointer",
                        ),
                        rx.button(
                            rx.icon("shopping-bag", size=14),
                            "Customer",
                            on_click=AppState.fill_user_demo,
                            variant="outline",
                            size="2",
                            flex="1",
                            cursor="pointer",
                        ),
                        width="100%",
                        spacing="2",
                    ),
                    width="100%",
                    align="center",
                    spacing="2",
                ),
                spacing="4",
                align="center",
                width="360px",
            ),
            padding="2.5em",
            box_shadow="0 10px 25px -5px rgba(0, 0, 0, 0.08)",
        ),
        min_height="100vh",
        bg="var(--gray-2)",
        padding="1em",
    )