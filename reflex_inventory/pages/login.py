import reflex as rx
from ..state import AppState

def login_page() -> rx.Component:
    return rx.center(
        rx.box(
            # --- SWEET ALERT OVERLAY (Loading/Success/Error) ---
            rx.dialog.root(
                rx.dialog.content(
                    rx.vstack(
                        # Loading State
                        rx.cond(
                            AppState.auth_loading_status == "loading",
                            rx.vstack(
                                rx.spinner(size="3", color="violet", margin_y="1em"),
                                rx.heading("Processing...", size="4", weight="bold", color="white"),
                                rx.text("Verifying your credentials...", size="2", color="#a1a1aa"),
                                align="center",
                                spacing="3",
                            ),
                        ),
                        # Success State
                        rx.cond(
                            AppState.auth_loading_status == "success",
                            rx.vstack(
                                rx.center(
                                    rx.icon("circle-check", size=40, color="#4ade80"),
                                    bg="rgba(74, 222, 128, 0.15)",
                                    border_radius="full",
                                    padding="1em",
                                    margin_y="0.5em",
                                    box_shadow="0 0 20px rgba(74, 222, 128, 0.4)",
                                ),
                                rx.heading("Success!", size="5", weight="bold", color="white"),
                                rx.text("Welcome to FRUITiE.", size="2", color="#a1a1aa"),
                                align="center",
                                spacing="3",
                            ),
                        ),
                        # Error State
                        rx.cond(
                            AppState.auth_loading_status == "error",
                            rx.vstack(
                                rx.center(
                                    rx.icon("triangle-alert", size=40, color="#f87171"),
                                    bg="rgba(248, 113, 113, 0.15)",
                                    border_radius="full",
                                    padding="1em",
                                    margin_y="0.5em",
                                    box_shadow="0 0 20px rgba(248, 113, 113, 0.4)",
                                ),
                                rx.heading("Login Failed", size="5", weight="bold", color="white"),
                                rx.text("Invalid email or password.", size="2", color="#a1a1aa"),
                                align="center",
                                spacing="3",
                            ),
                        ),
                        align="center",
                        justify="center",
                        width="100%",
                    ),
                    bg="rgba(24, 24, 27, 0.95)",
                    border="1px solid rgba(139, 92, 246, 0.5)",
                    border_radius="16px",
                    box_shadow="0 0 50px rgba(139, 92, 246, 0.4)",
                    padding="2em",
                    max_width="320px",
                ),
                open=AppState.auth_loading_status != "",
            ),

            # --- MAIN LOGIN CARD ---
            rx.vstack(
                # ═══ FIXED HEIGHT WRAPPER FOR LOGO ═══
                rx.center(
                    rx.image(
                        src="/LOGO.png",
                        height="250px",  # You can adjust this freely
                        width="auto",
                        object_fit="contain",
                    ),
                    height="110px", # This reserves the space so the card doesn't move
                    width="100%",
                ),
                
                rx.vstack(
                    rx.heading("FRUITiE", size="7", weight="bold", letter_spacing="0.08em", color="#fafafa"),
                    rx.text(
                        "FRESH FRUIT MARKET • v1.0",
                        size="1",
                        color="#a78bfa",
                        weight="bold",
                        letter_spacing="0.15em",
                    ),
                    spacing="1",
                    align="center",
                ),
                rx.box(height="1px", width="100%", bg="rgba(139, 92, 246, 0.25)", margin_y="0.5em"),
                
                # --- LOGIN FORM ---
                rx.cond(
                    ~AppState.is_signup_mode,
                    rx.form(
                        rx.vstack(
                            rx.text("EMAIL", size="1", weight="bold", color="#a1a1aa", letter_spacing="0.1em"),
                            rx.input(
                                placeholder="Enter email",
                                value=AppState.login_username,
                                on_change=AppState.set_login_username,
                                size="3",
                                width="100%",
                                name="email",
                                type="email",
                            ),
                            
                            # Email Error
                            rx.cond(
                                AppState.login_error.contains("email"),
                                rx.text(AppState.login_error, color="#f87171", size="1", margin_top="-0.5em"),
                            ),

                            rx.text("PASSWORD", size="1", weight="bold", color="#a1a1aa", letter_spacing="0.1em", margin_top="0.5em"),
                            rx.input(
                                placeholder="Enter password",
                                type="password",
                                value=AppState.login_password,
                                on_change=AppState.set_login_password,
                                size="3",
                                width="100%",
                                name="password",
                            ),
                            
                            # General Error
                            rx.cond(
                                AppState.login_error != "" & ~AppState.login_error.contains("email"),
                                rx.text(AppState.login_error, color="#f87171", size="1", margin_top="-0.5em"),
                            ),
                            
                            # Success Message
                            rx.cond(
                                AppState.login_success != "",
                                rx.callout(
                                    AppState.login_success,
                                    icon="circle-check",
                                    color_scheme="green",
                                    size="1",
                                    width="100%",
                                ),
                            ),
                            
                            rx.button(
                                "LOG IN",
                                type="submit",
                                size="3",
                                width="100%",
                                margin_top="0.5em",
                                cursor="pointer",
                                bg="linear-gradient(135deg, #8b5cf6, #7c3aed)",
                                color="white",
                                weight="bold",
                                letter_spacing="0.1em",
                                border_radius="10px",
                                box_shadow="0 0 24px rgba(139, 92, 246, 0.5)",
                            ),
                            
                            rx.hstack(
                                rx.text("New customer?", size="2", color="#71717a"),
                                rx.link("Create an account", on_click=AppState.toggle_signup_mode, size="2", color="#a78bfa", weight="bold", cursor="pointer"),
                                justify="center",
                                width="100%",
                                margin_top="1em",
                            ),
                            spacing="2",
                            width="100%",
                        ),
                        on_submit=AppState.login,
                        width="100%",
                    ),
                    
                    # --- SIGNUP FORM ---
                    rx.form(
                        rx.vstack(
                            rx.text("NEW EMAIL", size="1", weight="bold", color="#a1a1aa", letter_spacing="0.1em"),
                            rx.input(
                                placeholder="Choose an email",
                                value=AppState.signup_username,
                                on_change=AppState.set_signup_username,
                                size="3",
                                width="100%",
                                name="email",
                                type="email",
                            ),

                            # Email Error
                            rx.cond(
                                AppState.signup_error.contains("email"),
                                rx.text(AppState.signup_error, color="#f87171", size="1", margin_top="-0.5em"),
                            ),

                            rx.text("NEW PASSWORD", size="1", weight="bold", color="#a1a1aa", letter_spacing="0.1em", margin_top="0.5em"),
                            rx.input(
                                placeholder="Create a password",
                                type="password",
                                value=AppState.signup_password,
                                on_change=AppState.set_signup_password,
                                size="3",
                                width="100%",
                                name="password",
                            ),

                            # General Error
                            rx.cond(
                                AppState.signup_error != "" & ~AppState.signup_error.contains("email"),
                                rx.text(AppState.signup_error, color="#f87171", size="1", margin_top="-0.5em"),
                            ),
                            
                            rx.button(
                                "CREATE ACCOUNT",
                                type="submit",
                                size="3",
                                width="100%",
                                margin_top="0.5em",
                                cursor="pointer",
                                bg="linear-gradient(135deg, #22c55e, #16a34a)",
                                color="white",
                                weight="bold",
                                letter_spacing="0.1em",
                                border_radius="10px",
                                box_shadow="0 0 24px rgba(34, 197, 94, 0.5)",
                            ),
                            rx.hstack(
                                rx.text("Already have an account?", size="2", color="#71717a"),
                                rx.link("Log in", on_click=AppState.toggle_signup_mode, size="2", color="#a78bfa", weight="bold", cursor="pointer"),
                                justify="center",
                                width="100%",
                                margin_top="0.5em",
                            ),
                            spacing="2",
                            width="100%",
                        ),
                        on_submit=AppState.signup,
                        width="100%",
                    )
                ),
                spacing="4",
                align="center",
                width="380px",
            ),
            padding="2.5em",
            bg="rgba(24, 24, 27, 0.85)",
            border="1px solid rgba(139, 92, 246, 0.35)",
            border_radius="20px",
            box_shadow="0 20px 60px -20px rgba(139, 92, 246, 0.5)",
            backdrop_filter="blur(20px)",
        ),
        min_height="100vh",
        padding="1em",
    )