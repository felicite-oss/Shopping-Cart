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
                                rx.spinner(
                                    color="violet",
                                    margin_y=rx.breakpoints(initial="0.5em", md="1em"),
                                    width=rx.breakpoints(initial="24px", sm="28px", md="32px", lg="36px"),
                                    height=rx.breakpoints(initial="24px", sm="28px", md="32px", lg="36px"),
                                ),
                                rx.heading(
                                    "Processing...",
                                    size="4",
                                    weight="bold",
                                    color="white",
                                    font_size=rx.breakpoints(
                                        initial="15px", sm="16px", md="18px", lg="20px"
                                    ),
                                ),
                                rx.text(
                                    "Verifying your credentials...",
                                    size="2",
                                    color="#a1a1aa",
                                    font_size=rx.breakpoints(
                                        initial="11px", sm="12px", md="13px"
                                    ),
                                    text_align="center",
                                ),
                                align="center",
                                spacing=rx.breakpoints(initial="2", md="3"),
                            ),
                        ),
                        # Success State
                        rx.cond(
                            AppState.auth_loading_status == "success",
                            rx.vstack(
                                rx.center(
                                    rx.icon(
                                        "circle-check",
                                        color="#4ade80",
                                        size=40,
                                        width=rx.breakpoints(
                                            initial="28px", sm="34px", md="40px", lg="44px"
                                        ),
                                        height=rx.breakpoints(
                                            initial="28px", sm="34px", md="40px", lg="44px"
                                        ),
                                    ),
                                    bg="rgba(74, 222, 128, 0.15)",
                                    border_radius="full",
                                    padding=rx.breakpoints(
                                        initial="0.65em", sm="0.8em", md="1em"
                                    ),
                                    margin_y=rx.breakpoints(initial="0.25em", md="0.5em"),
                                    box_shadow="0 0 20px rgba(74, 222, 128, 0.4)",
                                ),
                                rx.heading(
                                    "Success!",
                                    size="5",
                                    weight="bold",
                                    color="white",
                                    font_size=rx.breakpoints(
                                        initial="16px", sm="18px", md="20px", lg="22px"
                                    ),
                                ),
                                rx.text(
                                    "Welcome to FRUITiE.",
                                    size="2",
                                    color="#a1a1aa",
                                    font_size=rx.breakpoints(
                                        initial="11px", sm="12px", md="13px"
                                    ),
                                    text_align="center",
                                ),
                                align="center",
                                spacing=rx.breakpoints(initial="2", md="3"),
                            ),
                        ),
                        # Error State
                        rx.cond(
                            AppState.auth_loading_status == "error",
                            rx.vstack(
                                rx.center(
                                    rx.icon(
                                        "triangle-alert",
                                        color="#f87171",
                                        size=40,
                                        width=rx.breakpoints(
                                            initial="28px", sm="34px", md="40px", lg="44px"
                                        ),
                                        height=rx.breakpoints(
                                            initial="28px", sm="34px", md="40px", lg="44px"
                                        ),
                                    ),
                                    bg="rgba(248, 113, 113, 0.15)",
                                    border_radius="full",
                                    padding=rx.breakpoints(
                                        initial="0.65em", sm="0.8em", md="1em"
                                    ),
                                    margin_y=rx.breakpoints(initial="0.25em", md="0.5em"),
                                    box_shadow="0 0 20px rgba(248, 113, 113, 0.4)",
                                ),
                                rx.heading(
                                    "Login Failed",
                                    size="5",
                                    weight="bold",
                                    color="white",
                                    font_size=rx.breakpoints(
                                        initial="16px", sm="18px", md="20px", lg="22px"
                                    ),
                                ),
                                rx.text(
                                    "Invalid email or password.",
                                    size="2",
                                    color="#a1a1aa",
                                    font_size=rx.breakpoints(
                                        initial="11px", sm="12px", md="13px"
                                    ),
                                    text_align="center",
                                ),
                                align="center",
                                spacing=rx.breakpoints(initial="2", md="3"),
                            ),
                        ),
                        align="center",
                        justify="center",
                        width="100%",
                    ),
                    bg="rgba(24, 24, 27, 0.95)",
                    border="1px solid rgba(139, 92, 246, 0.5)",
                    border_radius=rx.breakpoints(initial="12px", md="16px"),
                    box_shadow="0 0 50px rgba(139, 92, 246, 0.4)",
                    padding=rx.breakpoints(
                        initial="1.25em", sm="1.5em", md="1.8em", lg="2em"
                    ),
                    max_width=rx.breakpoints(
                        initial="min(90vw, 290px)",
                        sm="min(88vw, 310px)",
                        md="330px",
                        lg="340px",
                    ),
                ),
                open=AppState.auth_loading_status != "",
            ),

            # --- MAIN LOGIN CARD ---
            rx.vstack(
                # ═══ LOGO WRAPPER ═══
                rx.center(
                    rx.image(
                        src="/LOGODASH.png",
                        height=rx.breakpoints(
                            initial="110px", sm="135px", md="155px", lg="170px"
                        ),
                        width="auto",
                        object_fit="contain",
                    ),
                    width="100%",
                    margin_bottom=rx.breakpoints(initial="0.25em", md="0.5em"),
                ),

                rx.vstack(
                    rx.text(
                        "FRESH FRUIT MARKET • v1.0",
                        size="1",
                        color="#a78bfa",
                        weight="bold",
                        letter_spacing="0.15em",
                        font_size=rx.breakpoints(
                            initial="9px", sm="10px", md="11px", lg="12px"
                        ),
                        text_align="center",
                    ),
                    spacing="0",
                    align="center",
                ),
                rx.box(
                    height="1px",
                    width="100%",
                    bg="rgba(139, 92, 246, 0.25)",
                    margin_y=rx.breakpoints(initial="0.25em", md="0.5em"),
                ),

                # --- LOGIN FORM ---
                rx.cond(
                    ~AppState.is_signup_mode,
                    rx.form(
                        rx.vstack(
                            rx.text(
                                "EMAIL",
                                size="1",
                                weight="bold",
                                color="#a1a1aa",
                                letter_spacing="0.1em",
                                font_size=rx.breakpoints(initial="10px", md="11px"),
                            ),
                            rx.input(
                                placeholder="Enter email",
                                value=AppState.login_username,
                                on_change=AppState.set_login_username,
                                width="100%",
                                name="email",
                                type="email",
                                font_size=rx.breakpoints(
                                    initial="12px", sm="13px", md="14px"
                                ),
                                height=rx.breakpoints(
                                    initial="36px", sm="40px", md="44px"
                                ),
                                padding_x=rx.breakpoints(initial="0.6em", md="0.85em"),
                                border_radius=rx.breakpoints(initial="8px", md="10px"),
                            ),

                            # Email Error
                            rx.cond(
                                AppState.login_error.contains("email"),
                                rx.text(
                                    AppState.login_error,
                                    color="#f87171",
                                    size="1",
                                    margin_top="-0.5em",
                                    font_size=rx.breakpoints(initial="10px", md="11px"),
                                ),
                            ),

                            rx.text(
                                "PASSWORD",
                                size="1",
                                weight="bold",
                                color="#a1a1aa",
                                letter_spacing="0.1em",
                                margin_top=rx.breakpoints(initial="0.25em", md="0.5em"),
                                font_size=rx.breakpoints(initial="10px", md="11px"),
                            ),
                            rx.input(
                                placeholder="Enter password",
                                type="password",
                                value=AppState.login_password,
                                on_change=AppState.set_login_password,
                                width="100%",
                                name="password",
                                font_size=rx.breakpoints(
                                    initial="12px", sm="13px", md="14px"
                                ),
                                height=rx.breakpoints(
                                    initial="36px", sm="40px", md="44px"
                                ),
                                padding_x=rx.breakpoints(initial="0.6em", md="0.85em"),
                                border_radius=rx.breakpoints(initial="8px", md="10px"),
                            ),

                            # General Error
                            rx.cond(
                                AppState.login_error != ""
                                & ~AppState.login_error.contains("email"),
                                rx.text(
                                    AppState.login_error,
                                    color="#f87171",
                                    size="1",
                                    margin_top="-0.5em",
                                    font_size=rx.breakpoints(initial="10px", md="11px"),
                                ),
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
                                    font_size=rx.breakpoints(initial="10px", md="12px"),
                                ),
                            ),

                            rx.button(
                                "LOG IN",
                                type="submit",
                                width="100%",
                                margin_top=rx.breakpoints(initial="0.6em", md="0.75em"),
                                cursor="pointer",
                                bg="linear-gradient(135deg, #8b5cf6, #7c3aed)",
                                color="white",
                                weight="bold",
                                letter_spacing="0.1em",
                                border_radius=rx.breakpoints(initial="8px", md="10px"),
                                box_shadow="0 0 24px rgba(139, 92, 246, 0.5)",
                                font_size=rx.breakpoints(
                                    initial="12px", sm="13px", md="14px"
                                ),
                                height=rx.breakpoints(
                                    initial="38px", sm="42px", md="46px"
                                ),
                            ),

                            rx.hstack(
                                rx.text(
                                    "New customer?",
                                    size="2",
                                    color="#71717a",
                                    font_size=rx.breakpoints(
                                        initial="11px", md="12px", lg="13px"
                                    ),
                                ),
                                rx.link(
                                    "Create an account",
                                    on_click=AppState.toggle_signup_mode,
                                    size="2",
                                    color="#a78bfa",
                                    weight="bold",
                                    cursor="pointer",
                                    font_size=rx.breakpoints(
                                        initial="11px", md="12px", lg="13px"
                                    ),
                                ),
                                justify="center",
                                width="100%",
                                margin_top=rx.breakpoints(initial="0.75em", md="1em"),
                                spacing=rx.breakpoints(initial="1", md="2"),
                                flex_wrap="wrap",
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
                            rx.text(
                                "NEW EMAIL",
                                size="1",
                                weight="bold",
                                color="#a1a1aa",
                                letter_spacing="0.1em",
                                font_size=rx.breakpoints(initial="10px", md="11px"),
                            ),
                            rx.input(
                                placeholder="Choose an email",
                                value=AppState.signup_username,
                                on_change=AppState.set_signup_username,
                                width="100%",
                                name="email",
                                type="email",
                                font_size=rx.breakpoints(
                                    initial="12px", sm="13px", md="14px"
                                ),
                                height=rx.breakpoints(
                                    initial="36px", sm="40px", md="44px"
                                ),
                                padding_x=rx.breakpoints(initial="0.6em", md="0.85em"),
                                border_radius=rx.breakpoints(initial="8px", md="10px"),
                            ),

                            # Email Error
                            rx.cond(
                                AppState.signup_error.contains("email"),
                                rx.text(
                                    AppState.signup_error,
                                    color="#f87171",
                                    size="1",
                                    margin_top="-0.5em",
                                    font_size=rx.breakpoints(initial="10px", md="11px"),
                                ),
                            ),

                            rx.text(
                                "NEW PASSWORD",
                                size="1",
                                weight="bold",
                                color="#a1a1aa",
                                letter_spacing="0.1em",
                                margin_top=rx.breakpoints(initial="0.25em", md="0.5em"),
                                font_size=rx.breakpoints(initial="10px", md="11px"),
                            ),
                            rx.input(
                                placeholder="Create a password",
                                type="password",
                                value=AppState.signup_password,
                                on_change=AppState.set_signup_password,
                                width="100%",
                                name="password",
                                font_size=rx.breakpoints(
                                    initial="12px", sm="13px", md="14px"
                                ),
                                height=rx.breakpoints(
                                    initial="36px", sm="40px", md="44px"
                                ),
                                padding_x=rx.breakpoints(initial="0.6em", md="0.85em"),
                                border_radius=rx.breakpoints(initial="8px", md="10px"),
                            ),

                            # General Error
                            rx.cond(
                                AppState.signup_error != ""
                                & ~AppState.signup_error.contains("email"),
                                rx.text(
                                    AppState.signup_error,
                                    color="#f87171",
                                    size="1",
                                    margin_top="-0.5em",
                                    font_size=rx.breakpoints(initial="10px", md="11px"),
                                ),
                            ),

                            rx.button(
                                "CREATE ACCOUNT",
                                type="submit",
                                width="100%",
                                margin_top=rx.breakpoints(initial="0.6em", md="0.75em"),
                                cursor="pointer",
                                bg="linear-gradient(135deg, #22c55e, #16a34a)",
                                color="white",
                                weight="bold",
                                letter_spacing="0.1em",
                                border_radius=rx.breakpoints(initial="8px", md="10px"),
                                box_shadow="0 0 24px rgba(34, 197, 94, 0.5)",
                                font_size=rx.breakpoints(
                                    initial="12px", sm="13px", md="14px"
                                ),
                                height=rx.breakpoints(
                                    initial="38px", sm="42px", md="46px"
                                ),
                            ),
                            rx.hstack(
                                rx.text(
                                    "Already have an account?",
                                    size="2",
                                    color="#71717a",
                                    font_size=rx.breakpoints(
                                        initial="11px", md="12px", lg="13px"
                                    ),
                                ),
                                rx.link(
                                    "Log in",
                                    on_click=AppState.toggle_signup_mode,
                                    size="2",
                                    color="#a78bfa",
                                    weight="bold",
                                    cursor="pointer",
                                    font_size=rx.breakpoints(
                                        initial="11px", md="12px", lg="13px"
                                    ),
                                ),
                                justify="center",
                                width="100%",
                                margin_top=rx.breakpoints(initial="0.5em", md="0.75em"),
                                spacing=rx.breakpoints(initial="1", md="2"),
                                flex_wrap="wrap",
                            ),
                            spacing="2",
                            width="100%",
                        ),
                        on_submit=AppState.signup,
                        width="100%",
                    ),
                ),
                spacing=rx.breakpoints(initial="3", sm="3", md="4"),
                align="center",
                width="100%",
            ),
            padding=rx.breakpoints(
                initial="1.25em",
                sm="1.75em",
                md="2.1em",
                lg="2.5em",
                xl="2.75em",
            ),
            width=rx.breakpoints(
                initial="100%",
                sm="360px",
                md="390px",
                lg="410px",
                xl="430px",
            ),
            max_width="100%",
            bg="rgba(24, 24, 27, 0.85)",
            border="1px solid rgba(139, 92, 246, 0.35)",
            border_radius=rx.breakpoints(initial="14px", md="18px", lg="20px"),
            box_shadow="0 20px 60px -20px rgba(139, 92, 246, 0.5)",
            backdrop_filter="blur(20px)",
        ),
        min_height="100vh",
        padding=rx.breakpoints(
            initial="0.75em",
            sm="1em",
            md="1.5em",
            lg="2em",
        ),
        width="100%",
    )