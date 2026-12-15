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
                rx.icon(icon_name, size=18, color="white"),
                width="40px", height="40px",
                bg=rx.cond(active, "#7c3aed", "rgba(139, 92, 246, 0.22)"),
                border=rx.cond(active, "2px solid #a78bfa", "2px solid rgba(139, 92, 246, 0.35)"),
                border_radius="10px", flex_shrink="0",
                transition="all 0.3s ease-in-out",
            ),
            rx.hstack(
                rx.vstack(
                    rx.text(label, size="3", weight="bold",
                            color=rx.cond(active, "#fafafa", "#d4d4d8"), white_space="nowrap"),
                    rx.text(desc, size="1", weight="medium", color="#a1a1aa", white_space="nowrap"),
                    spacing="0", align="start",
                    flex=rx.cond(AppState.is_sidebar_open, "1", "none"),
                    overflow="hidden",
                ),
                rx.cond(badge != "",
                        rx.badge(badge, color_scheme="violet", variant="solid", size="1", radius="full")),
                rx.center(
                    rx.icon("chevron-right", size=16, color=rx.cond(active, "#c4b5fd", "#71717a")),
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
            padding=rx.cond(AppState.is_sidebar_open, "0.85em 0.875em 0.85em 1em", "0.85em 0"),
            border_radius="12px",
            bg=rx.cond(active, "rgba(139, 92, 246, 0.2)", "rgba(24, 24, 27, 0.65)"),
            border=rx.cond(active, "2px solid rgba(139, 92, 246, 0.75)", "2px solid rgba(139, 92, 246, 0.18)"),
            box_shadow=rx.cond(active, "0 0 18px rgba(139, 92, 246, 0.3)", "none"),
            transition="all 0.3s ease-in-out",
            position="relative", overflow="hidden",
            _hover={"bg": "rgba(139, 92, 246, 0.14)", "border_color": "rgba(139, 92, 246, 0.5)"},
        ),
        href=href, on_click=AppState.close_mobile_menu, underline="none", width="100%",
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
                rx.icon(icon_name, size=16, color="white"), padding="0.45em",
                bg=rx.cond(active, "#7c3aed", "rgba(139, 92, 246, 0.25)"),
                border="2px solid rgba(139, 92, 246, 0.5)",
                border_radius="8px", flex_shrink="0",
            ),
            rx.spacer(),
            rx.text(label, size="3", weight="bold", color="#fafafa"),
            rx.cond(badge != "", rx.badge(badge, color_scheme="violet", variant="solid", size="1", radius="full")),
            rx.spacer(),
            rx.icon("chevron-right", size=15, color="#a78bfa"),
            spacing="2", align="center", width="100%", padding="0.7em 0.85em",
            border_radius="10px",
            bg=rx.cond(active, "rgba(139, 92, 246, 0.22)", "rgba(24, 24, 27, 0.85)"),
            border=rx.cond(active, "2px solid rgba(139, 92, 246, 0.75)", "2px solid rgba(139, 92, 246, 0.2)"),
            position="relative", overflow="hidden",
            _hover={"bg": "rgba(139, 92, 246, 0.14)"},
        ),
        href=href, on_click=AppState.close_mobile_menu, underline="none", width="100%",
    )


def _level_ring() -> rx.Component:
    return rx.hstack(
        rx.box(
            rx.text("LV", size="1", weight="bold", color="#09090b"),
            bg="linear-gradient(135deg, #a78bfa, #7c3aed)",
            padding="0.35em 0.6em", border_radius="8px",
            box_shadow="0 0 14px rgba(139, 92, 246, 0.6)",
        ),
        rx.vstack(
            rx.text(AppState.username, size="2", weight="bold", color="#fafafa"),
            rx.text(
                rx.cond(AppState.role == "admin", "Role: Admin", "Role: User"),
                size="1", color="#a78bfa", weight="medium",
            ),
            spacing="0", align="start",
        ),
        spacing="2", align="center",
    )


def navbar(active_page: str = "") -> rx.Component:
    return rx.fragment(
        # ═══ FIXED HEADER ═══
        rx.box(
            rx.hstack(
                rx.hstack(
                    rx.image(src="/LOGODASH.png", height="85px", width="auto", object_fit="contain"),
                    spacing="2", align="center",
                ),
                rx.spacer(),
                rx.hstack(
                    _level_ring(),
                    rx.button(
                        rx.icon("power", size=15), "Logout",
                        on_click=lambda: AppState.set_is_logout_open(True),
                        variant="soft", color_scheme="red", size="2",
                        cursor="pointer", border_radius="10px",
                    ),
                    # ═══ MOBILE HAMBURGER (both roles) ═══
                    rx.center(
                        rx.cond(
                            AppState.is_mobile_menu_open,
                            rx.icon("x", size=20, color="#fafafa"),
                            rx.icon("menu", size=20, color="#fafafa"),
                        ),
                        display=rx.breakpoints(initial="flex", md="none"),
                        width="40px", height="40px",
                        bg="rgba(139, 92, 246, 0.18)",
                        border="2px solid rgba(139, 92, 246, 0.4)",
                        border_radius="10px", cursor="pointer",
                        on_click=AppState.toggle_mobile_menu,
                        flex_shrink="0",
                    ),
                    spacing="3", align="center",
                ),
                width="100%", max_width="100%",
                padding_left=rx.breakpoints(initial="0.75rem", sm="1rem", md="1rem"),
                padding_right=rx.breakpoints(initial="0.75rem", sm="1rem", md="2rem"),
                height="75px", margin="0 auto", align="center",
            ),

            # ═══ MOBILE SLIDE-DOWN MENU (both roles) ═══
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
                    spacing="2", width="100%", padding="1em",
                ),
                display=rx.breakpoints(initial="block", md="none"),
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

        # ═══ DESKTOP COLLAPSIBLE SIDEBAR — BOTH ROLES ═══
        rx.fragment(
            rx.cond(
                AppState.is_sidebar_open,
                rx.center(
                    rx.icon("chevron-right", size=18, color="#c4b5fd"),
                    display=rx.breakpoints(initial="none", md="flex"),
                    position="fixed", top="5rem", left="18rem",
                    width="1.75rem", height="4rem", z_index="41",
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
                    rx.icon("menu", size=20, color="#c4b5fd"),
                    display=rx.breakpoints(initial="none", md="flex"),
                    position="fixed", top="5.25rem", left="1.125rem",
                    width="2.75rem", height="2.75rem", z_index="41",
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
                display=rx.breakpoints(initial="none", md="flex"),
                position="fixed", top="75px", left="0",
                height="calc(100vh - 75px)",
                width=rx.cond(AppState.is_sidebar_open, "18rem", "5rem"),
                padding=rx.cond(
                    AppState.is_sidebar_open,
                    "2.25rem 1rem 1rem 1rem",
                    "4rem 0.5rem 1rem 0.5rem",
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
                rx.alert_dialog.title("Confirm Logout"),
                rx.alert_dialog.description("Are you sure you want to log out?", size="2"),
                rx.hstack(
                    rx.alert_dialog.cancel(
                        rx.button("Cancel", variant="soft", color_scheme="gray", cursor="pointer")
                    ),
                    rx.alert_dialog.action(
                        rx.button("Yes, Logout", color_scheme="red",
                                  on_click=AppState.confirm_logout, cursor="pointer")
                    ),
                    spacing="3", justify="end", margin_top="1.2em",
                ),
            ),
            open=AppState.is_logout_open,
            on_open_change=AppState.set_is_logout_open,
        ),
    )