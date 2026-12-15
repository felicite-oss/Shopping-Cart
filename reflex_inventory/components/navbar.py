import reflex as rx
from ..state import AppState


def _sidebar_item(label, desc, href, icon_name, active=False, badge=""):
    return rx.link(
        rx.hstack(
            rx.cond(
                active,
                rx.box(position="absolute", left="0", top="0", bottom="0", width="6px",
                       bg="#a78bfa", border_radius="0 4px 4px 0"),
                rx.fragment(),
            ),
            rx.center(
                rx.icon(
                    icon_name,
                    color="white",
                    size=18,
                    width=rx.breakpoints(initial="18px", lg="18px", xl="20px"),
                    height=rx.breakpoints(initial="18px", lg="18px", xl="20px"),
                ),
                width=rx.breakpoints(initial="40px", lg="40px", xl="42px"),
                height=rx.breakpoints(initial="40px", lg="40px", xl="42px"),
                bg=rx.cond(active, "#7c3aed", "rgba(139, 92, 246, 0.22)"),
                border=rx.cond(active, "2px solid #a78bfa", "2px solid rgba(139, 92, 246, 0.35)"),
                border_radius="10px", flex_shrink="0",
                transition="all 0.3s ease-in-out",
            ),
            rx.hstack(
                rx.vstack(
                    rx.text(label, size="3", weight="bold",
                            color=rx.cond(active, "#fafafa", "#d4d4d8"), white_space="nowrap",
                            font_size=rx.breakpoints(initial="14px", lg="14px", xl="15px")),
                    rx.text(desc, size="1", weight="medium", color="#a1a1aa", white_space="nowrap",
                            font_size=rx.breakpoints(initial="10px", lg="10px", xl="11px")),
                    spacing="0", align="start",
                    flex=rx.cond(AppState.is_sidebar_open, "1", "none"),
                    overflow="hidden",
                ),
                rx.cond(badge != "",
                        rx.badge(badge, color_scheme="violet", variant="solid", size="1", radius="full",
                                 font_size=rx.breakpoints(initial="9px", md="9px", lg="10px"))),
                rx.center(
                    rx.icon("chevron-right", color=rx.cond(active, "#c4b5fd", "#71717a"), size=16,
                            width=rx.breakpoints(initial="16px", lg="16px", xl="18px"),
                            height=rx.breakpoints(initial="16px", lg="16px", xl="18px")),
                    width=rx.cond(AppState.is_sidebar_open, "1rem", "0rem"),
                    height=rx.cond(AppState.is_sidebar_open, "1rem", "0rem"),
                    opacity=rx.cond(AppState.is_sidebar_open, "1", "0"),
                    margin_left=rx.cond(AppState.is_sidebar_open, "0.5rem", "0rem"),
                    overflow="hidden", flex_shrink="0",
                    transition="all 0.3s ease-in-out",
                ),
                spacing="2", align="center",
                flex=rx.cond(AppState.is_sidebar_open, "1", "none"),
                max_width=rx.cond(AppState.is_sidebar_open, "150px", "0px"),
                opacity=rx.cond(AppState.is_sidebar_open, "1", "0"),
                margin_left=rx.cond(AppState.is_sidebar_open, "0.875rem", "0rem"),
                overflow="hidden", white_space="nowrap",
                transition="all 0.3s ease-in-out",
            ),
            spacing="0", align="center",
            justify=rx.cond(AppState.is_sidebar_open, "start", "center"),
            width="100%",
            padding=rx.breakpoints(
                initial="0.85em 0",
                lg=rx.cond(AppState.is_sidebar_open, "0.85em 0.875em 0.85em 1em", "0.85em 0"),
                xl=rx.cond(AppState.is_sidebar_open, "0.9em 1em 0.9em 1.1em", "0.9em 0"),
            ),
            border_radius=rx.breakpoints(initial="12px", xl="13px"),
            bg=rx.cond(active, "rgba(139, 92, 246, 0.2)", "rgba(24, 24, 27, 0.65)"),
            border=rx.cond(active, "2px solid rgba(139, 92, 246, 0.75)", "2px solid rgba(139, 92, 246, 0.18)"),
            box_shadow=rx.cond(active, "0 0 18px rgba(139, 92, 246, 0.3)", "none"),
            transition="all 0.3s ease-in-out",
            position="relative", overflow="hidden",
            _hover={"bg": "rgba(139, 92, 246, 0.14)", "border_color": "rgba(139, 92, 246, 0.5)"},
        ),
        href=href, on_click=AppState.close_mobile_menu, underline="none", width="100%",
    )


def _sidebar_logout_item() -> rx.Component:
    return rx.box(
        rx.hstack(
            rx.center(
                rx.icon(
                    "power",
                    color="#f87171",
                    size=18,
                    width=rx.breakpoints(initial="18px", lg="18px", xl="20px"),
                    height=rx.breakpoints(initial="18px", lg="18px", xl="20px"),
                ),
                width=rx.breakpoints(initial="40px", lg="40px", xl="42px"),
                height=rx.breakpoints(initial="40px", lg="40px", xl="42px"),
                bg="rgba(239, 68, 68, 0.18)",
                border="2px solid rgba(239, 68, 68, 0.45)",
                border_radius="10px", flex_shrink="0",
                transition="all 0.3s ease-in-out",
            ),
            rx.hstack(
                rx.vstack(
                    rx.text(
                        "Logout",
                        size="3",
                        weight="bold",
                        color="#f87171",
                        white_space="nowrap",
                        font_size=rx.breakpoints(initial="14px", lg="14px", xl="15px"),
                    ),
                    rx.text(
                        "Sign out",
                        size="1",
                        weight="medium",
                        color="#a1a1aa",
                        white_space="nowrap",
                        font_size=rx.breakpoints(initial="10px", lg="10px", xl="11px"),
                    ),
                    spacing="0", align="start",
                    flex=rx.cond(AppState.is_sidebar_open, "1", "none"),
                    overflow="hidden",
                ),
                rx.center(
                    rx.icon(
                        "log-out",
                        color="#f87171",
                        size=16,
                        width=rx.breakpoints(initial="16px", lg="16px", xl="18px"),
                        height=rx.breakpoints(initial="16px", lg="16px", xl="18px"),
                    ),
                    width=rx.cond(AppState.is_sidebar_open, "1rem", "0rem"),
                    height=rx.cond(AppState.is_sidebar_open, "1rem", "0rem"),
                    opacity=rx.cond(AppState.is_sidebar_open, "1", "0"),
                    margin_left=rx.cond(AppState.is_sidebar_open, "0.5rem", "0rem"),
                    overflow="hidden", flex_shrink="0",
                    transition="all 0.3s ease-in-out",
                ),
                spacing="2", align="center",
                flex=rx.cond(AppState.is_sidebar_open, "1", "none"),
                max_width=rx.cond(AppState.is_sidebar_open, "150px", "0px"),
                opacity=rx.cond(AppState.is_sidebar_open, "1", "0"),
                margin_left=rx.cond(AppState.is_sidebar_open, "0.875rem", "0rem"),
                overflow="hidden", white_space="nowrap",
                transition="all 0.3s ease-in-out",
            ),
            spacing="0", align="center",
            justify=rx.cond(AppState.is_sidebar_open, "start", "center"),
            width="100%",
            padding=rx.breakpoints(
                initial="0.85em 0",
                lg=rx.cond(AppState.is_sidebar_open, "0.85em 0.875em 0.85em 1em", "0.85em 0"),
                xl=rx.cond(AppState.is_sidebar_open, "0.9em 1em 0.9em 1.1em", "0.9em 0"),
            ),
            border_radius=rx.breakpoints(initial="12px", xl="13px"),
            bg="rgba(24, 24, 27, 0.65)",
            border="2px solid rgba(239, 68, 68, 0.22)",
            transition="all 0.3s ease-in-out",
            position="relative", overflow="hidden",
            _hover={
                "bg": "rgba(239, 68, 68, 0.14)",
                "border_color": "rgba(239, 68, 68, 0.55)",
            },
            cursor="pointer",
            on_click=lambda: AppState.set_is_logout_open(True),
        ),
        width="100%",
    )


def _mobile_menu_item(label, href, icon_name, active=False, badge=""):
    return rx.link(
        rx.hstack(
            rx.cond(
                active,
                rx.box(position="absolute", left="0", top="0", bottom="0", width="5px",
                       bg="#a78bfa", border_radius="0 4px 4px 0"),
                rx.fragment(),
            ),
            rx.center(
                rx.icon(
                    icon_name,
                    color="white",
                    size=16,
                    width=rx.breakpoints(initial="14px", sm="15px", md="18px"),
                    height=rx.breakpoints(initial="14px", sm="15px", md="18px"),
                ),
                padding=rx.breakpoints(initial="0.4em", sm="0.45em", md="0.5em"),
                bg=rx.cond(active, "#7c3aed", "rgba(139, 92, 246, 0.25)"),
                border="2px solid rgba(139, 92, 246, 0.5)",
                border_radius=rx.breakpoints(initial="7px", md="8px"), flex_shrink="0",
            ),
            rx.spacer(),
            rx.text(label, size="3", weight="bold", color="#fafafa",
                    font_size=rx.breakpoints(initial="13px", sm="14px", md="15px")),
            rx.cond(badge != "",
                    rx.badge(badge, color_scheme="violet", variant="solid", size="1", radius="full",
                             font_size=rx.breakpoints(initial="9px", md="10px"))),
            rx.spacer(),
            rx.icon("chevron-right", color="#a78bfa", size=15,
                    width=rx.breakpoints(initial="14px", md="15px"),
                    height=rx.breakpoints(initial="14px", md="15px")),
            spacing="2", align="center", width="100%",
            padding=rx.breakpoints(initial="0.6em 0.75em", sm="0.65em 0.8em", md="0.7em 0.85em"),
            border_radius=rx.breakpoints(initial="9px", md="10px"),
            bg=rx.cond(active, "rgba(139, 92, 246, 0.22)", "rgba(24, 24, 27, 0.85)"),
            border=rx.cond(active, "2px solid rgba(139, 92, 246, 0.75)", "2px solid rgba(139, 92, 246, 0.2)"),
            position="relative", overflow="hidden",
            _hover={"bg": "rgba(139, 92, 246, 0.14)"},
        ),
        href=href, on_click=AppState.close_mobile_menu, underline="none", width="100%",
    )


def _mobile_logout_item() -> rx.Component:
    return rx.box(
        rx.hstack(
            rx.center(
                rx.icon(
                    "power",
                    color="white",
                    size=16,
                    width=rx.breakpoints(initial="14px", sm="15px", md="18px"),
                    height=rx.breakpoints(initial="14px", sm="15px", md="18px"),
                ),
                padding=rx.breakpoints(initial="0.4em", sm="0.45em", md="0.5em"),
                bg="rgba(239, 68, 68, 0.25)",
                border="2px solid rgba(239, 68, 68, 0.5)",
                border_radius=rx.breakpoints(initial="7px", md="8px"), flex_shrink="0",
            ),
            rx.spacer(),
            rx.text(
                "Logout",
                size="3",
                weight="bold",
                color="#f87171",
                font_size=rx.breakpoints(initial="13px", sm="14px", md="15px"),
            ),
            rx.spacer(),
            rx.icon(
                "log-out",
                color="#f87171",
                size=15,
                width=rx.breakpoints(initial="14px", md="15px"),
                height=rx.breakpoints(initial="14px", md="15px"),
            ),
            spacing="2",
            align="center",
            width="100%",
            padding=rx.breakpoints(initial="0.6em 0.75em", sm="0.65em 0.8em", md="0.7em 0.85em"),
            border_radius=rx.breakpoints(initial="9px", md="10px"),
            bg="rgba(24, 24, 27, 0.85)",
            border="2px solid rgba(239, 68, 68, 0.2)",
            _hover={"bg": "rgba(239, 68, 68, 0.14)", "border_color": "rgba(239, 68, 68, 0.5)"},
            cursor="pointer",
            on_click=[AppState.close_mobile_menu, lambda: AppState.set_is_logout_open(True)],
        ),
        width="100%",
    )


def _level_ring() -> rx.Component:
    return rx.hstack(
        rx.box(
            rx.text("LV", size="1", weight="bold", color="#09090b",
                    font_size=rx.breakpoints(initial="9px", sm="10px", md="11px")),
            bg="linear-gradient(135deg, #a78bfa, #7c3aed)",
            padding=rx.breakpoints(initial="0.3em 0.5em", sm="0.35em 0.55em", md="0.4em 0.6em"),
            border_radius=rx.breakpoints(initial="7px", md="8px"),
            box_shadow="0 0 14px rgba(139, 92, 246, 0.6)",
            flex_shrink="0",
        ),
        rx.vstack(
            rx.text(AppState.username, size="2", weight="bold", color="#fafafa",
                    white_space="nowrap", overflow="hidden", text_overflow="ellipsis",
                    max_width=rx.breakpoints(initial="90px", sm="140px", md="180px", lg="220px"),
                    font_size=rx.breakpoints(initial="12px", sm="13px", md="14px")),
            rx.text(
                rx.cond(AppState.role == "admin", "Role: Admin", "Role: User"),
                size="1", color="#a78bfa", weight="medium",
                font_size=rx.breakpoints(initial="10px", md="11px"),
            ),
            spacing="0", align="start", min_width="0",
            display=rx.breakpoints(initial="none", sm="flex"),
        ),
        spacing="2", align="center", min_width="0",
    )


def navbar(active_page: str = "") -> rx.Component:
    return rx.fragment(
        # ═══ FIXED HEADER ═══
        rx.box(
            rx.hstack(
                rx.hstack(
                    rx.image(
                        src="/LOGODASH.png",
                        height=rx.breakpoints(initial="40px", sm="48px", md="60px", lg="75px"),
                        width="auto",
                        object_fit="contain",
                    ),
                    spacing="2", align="center",
                ),
                rx.spacer(),
                rx.hstack(
                    _level_ring(),
                    # ═══ MOBILE/TABLET HAMBURGER ═══
                    rx.center(
                        rx.cond(
                            AppState.is_mobile_menu_open,
                            rx.icon("x", color="#fafafa", size=20,
                                    width=rx.breakpoints(initial="16px", sm="18px", md="20px"),
                                    height=rx.breakpoints(initial="16px", sm="18px", md="20px")),
                            rx.icon("menu", color="#fafafa", size=20,
                                    width=rx.breakpoints(initial="16px", sm="18px", md="20px"),
                                    height=rx.breakpoints(initial="16px", sm="18px", md="20px")),
                        ),
                        display=rx.breakpoints(initial="flex", lg="none"),
                        width=rx.breakpoints(initial="36px", sm="38px", md="40px"),
                        height=rx.breakpoints(initial="36px", sm="38px", md="40px"),
                        bg="rgba(139, 92, 246, 0.18)",
                        border="2px solid rgba(139, 92, 246, 0.4)",
                        border_radius=rx.breakpoints(initial="8px", md="10px"),
                        cursor="pointer",
                        on_click=AppState.toggle_mobile_menu,
                        flex_shrink="0",
                    ),
                    spacing="3", align="center",
                ),
                width="100%", max_width="100%",
                padding_left=rx.breakpoints(initial="0.75rem", sm="1rem", md="1.25rem"),
                padding_right=rx.breakpoints(initial="0.75rem", sm="1rem", md="1.5rem", lg="2rem"),
                height=rx.breakpoints(initial="60px", md="68px", lg="75px"),
                margin="0 auto", align="center",
            ),

            # ═══ MOBILE + TABLET SLIDE-DOWN MENU ═══
            rx.box(
                rx.vstack(
                    rx.cond(
                        AppState.role == "admin",
                        rx.vstack(
                            _mobile_menu_item("Dashboard", "/admin", "layout-dashboard", active_page == "dashboard"),
                            _mobile_menu_item("Inventory", "/admin/inventory", "package", active_page == "inventory"),
                            _mobile_menu_item("Sales Log", "/admin/orders", "scroll-text", active_page == "orders"),
                            _mobile_menu_item("Inbox", "/admin/messages", "message-square", active_page == "messages"),
                            spacing="2", width="100%",
                        ),
                        rx.vstack(
                            _mobile_menu_item("Shop", "/store", "store", active_page == "store"),
                            _mobile_menu_item("My Basket", "/cart", "shopping-basket", active_page == "cart", badge=AppState.cart_count.to_string()),
                            _mobile_menu_item("My Orders", "/my-orders", "package-check", active_page == "my_orders"),
                            _mobile_menu_item("Inbox", "/my-inbox", "mail", active_page == "my_inbox"),
                            spacing="2", width="100%",
                        ),
                    ),
                    rx.box(height="1px", width="100%", bg="rgba(139, 92, 246, 0.2)", margin_y="0.25em"),
                    _mobile_logout_item(),
                    spacing="2", width="100%",
                    padding=rx.breakpoints(initial="0.75em", sm="0.85em", md="1em"),
                ),
                display=rx.breakpoints(initial="block", lg="none"),
                position="absolute", top="100%", left="0", width="100%",
                overflow="hidden",
                max_height=rx.cond(AppState.is_mobile_menu_open, "500px", "0px"),
                opacity=rx.cond(AppState.is_mobile_menu_open, "1", "0"),
                transition="all 0.3s ease-in-out",
                bg="rgba(9, 9, 11, 0.98)", backdrop_filter="blur(16px)",
                border_bottom="2px solid rgba(139, 92, 246, 0.35)", z_index="45",
            ),

            width="100%", bg="rgba(9, 9, 11, 0.9)", backdrop_filter="blur(16px)",
            border_bottom="1px solid rgba(139, 92, 246, 0.25)",
            position="sticky", top="0", z_index="50",
        ),

        # ═══ DESKTOP COLLAPSIBLE SIDEBAR ═══
        rx.fragment(
            rx.cond(
                AppState.is_sidebar_open,
                rx.center(
                    rx.icon("chevron-right", color="#c4b5fd", size=18,
                            width=rx.breakpoints(initial="16px", lg="18px", xl="20px"),
                            height=rx.breakpoints(initial="16px", lg="18px", xl="20px")),
                    display=rx.breakpoints(initial="none", lg="flex"),
                    position="fixed", top="5rem", left="18rem",
                    width=rx.breakpoints(initial="1.75rem", xl="1.9rem"),
                    height=rx.breakpoints(initial="4rem", xl="4.25rem"), z_index="41",
                    border_radius="0 8px 8px 0",
                    border_top="2px solid rgba(139, 92, 246, 0.35)",
                    border_bottom="2px solid rgba(139, 92, 246, 0.35)",
                    border_right="2px solid rgba(139, 92, 246, 0.35)",
                    border_left="none",
                    bg="rgba(24, 24, 27, 0.95)", cursor="pointer",
                    box_shadow="4px 0 12px rgba(0,0,0,0.4)",
                    transition="all 0.3s ease-in-out",
                    _hover={"bg": "rgba(139, 92, 246, 0.25)"},
                    on_click=AppState.set_is_sidebar_open(False),
                ),
                rx.center(
                    rx.icon("menu", color="#c4b5fd", size=20,
                            width=rx.breakpoints(initial="18px", lg="20px", xl="22px"),
                            height=rx.breakpoints(initial="18px", lg="20px", xl="22px")),
                    display=rx.breakpoints(initial="none", lg="flex"),
                    position="fixed", top="5.25rem", left="1.125rem",
                    width=rx.breakpoints(initial="2.75rem", xl="3rem"),
                    height=rx.breakpoints(initial="2.75rem", xl="3rem"), z_index="41",
                    border_radius="10px",
                    border="2px solid rgba(139, 92, 246, 0.4)",
                    bg="rgba(24, 24, 27, 0.95)", cursor="pointer",
                    box_shadow="0 4px 14px rgba(0,0,0,0.45)",
                    transition="all 0.3s ease-in-out",
                    _hover={"bg": "rgba(139, 92, 246, 0.25)"},
                    on_click=AppState.set_is_sidebar_open(True),
                ),
            ),

            rx.vstack(
                rx.cond(
                    AppState.role == "admin",
                    rx.vstack(
                        _sidebar_item("Dashboard", "Analytics overview", "/admin", "layout-dashboard", active_page == "dashboard"),
                        _sidebar_item("Inventory", "Manage products", "/admin/inventory", "package", active_page == "inventory"),
                        _sidebar_item("Sales Log", "Order monitoring", "/admin/orders", "scroll-text", active_page == "orders"),
                        _sidebar_item("Inbox", "Customer messages", "/admin/messages", "message-square", active_page == "messages"),
                        spacing="3", width="100%", align="start",
                    ),
                    rx.vstack(
                        _sidebar_item("Shop", "Browse fruits", "/store", "store", active_page == "store"),
                        _sidebar_item("My Basket", "Your basket", "/cart", "shopping-basket", active_page == "cart", badge=AppState.cart_count.to_string()),
                        _sidebar_item("My Orders", "Your progress", "/my-orders", "package-check", active_page == "my_orders"),
                        _sidebar_item("Inbox", "Notifications", "/my-inbox", "mail", active_page == "my_inbox"),
                        spacing="3", width="100%", align="start",
                    ),
                ),
                rx.box(height="1px", width="100%", bg="rgba(139, 92, 246, 0.25)", margin_y="0.25em"),
                _sidebar_logout_item(),
                display=rx.breakpoints(initial="none", lg="flex"),
                position="fixed", top="75px", left="0",
                height="calc(100vh - 75px)",
                width=rx.cond(AppState.is_sidebar_open, "18rem", "5rem"),
                padding=rx.breakpoints(
                    initial="4rem 0.5rem 1rem 0.5rem",
                    lg=rx.cond(
                        AppState.is_sidebar_open,
                        "2.25rem 1rem 1rem 1rem",
                        "4rem 0.5rem 1rem 0.5rem",
                    ),
                    xl=rx.cond(
                        AppState.is_sidebar_open,
                        "2.25rem 1.1rem 1rem 1.1rem",
                        "4rem 0.6rem 1rem 0.6rem",
                    ),
                ),
                bg="rgba(9, 9, 11, 0.95)", backdrop_filter="blur(16px)",
                border_right="2px solid rgba(139, 92, 246, 0.25)",
                z_index="40", align="start",
                overflow_y="auto", overflow_x="hidden",
                box_sizing="border-box",
                transition="all 0.3s ease-in-out",
            ),
        ),

        # ═══ LOGOUT DIALOG ═══
        rx.alert_dialog.root(
            rx.alert_dialog.content(
                rx.alert_dialog.title("Confirm Logout",
                                      font_size=rx.breakpoints(initial="16px", md="18px")),
                rx.alert_dialog.description("Are you sure you want to log out?", size="2",
                                            font_size=rx.breakpoints(initial="12px", md="13px")),
                rx.hstack(
                    rx.alert_dialog.cancel(
                        rx.button("Cancel", variant="soft", color_scheme="gray", cursor="pointer",
                                  font_size=rx.breakpoints(initial="12px", md="13px"))
                    ),
                    rx.alert_dialog.action(
                        rx.button("Yes, Logout", color_scheme="red",
                                  on_click=AppState.confirm_logout, cursor="pointer",
                                  font_size=rx.breakpoints(initial="12px", md="13px"))
                    ),
                    spacing="3", justify="end", margin_top="1.2em", flex_wrap="wrap",
                ),
                width="100%",
                max_width="min(92vw, 460px)",
                padding=rx.breakpoints(initial="1em", md="1.5em"),
                border_radius=rx.breakpoints(initial="12px", md="14px"),
            ),
            open=AppState.is_logout_open,
            on_open_change=AppState.set_is_logout_open,
        ),
    )