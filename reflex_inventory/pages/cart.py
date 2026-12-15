import reflex as rx
from ..state import AppState
from ..components.navbar import navbar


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


# ═══ MOBILE CART ITEM CARD (phones only) ═══
def cart_item_card(item: dict) -> rx.Component:
    is_oos = item["current_stock"].to(int) <= 0
    is_selected = item["is_selected"].to(bool)

    return rx.box(
        rx.vstack(
            # Top row: checkbox + image + name/desc/price + delete
            rx.hstack(
                rx.box(
                    rx.cond(
                        is_selected,
                        rx.icon("check", size=12, color="white", width="12px", height="12px"),
                        rx.fragment()
                    ),
                    width="20px",
                    height="20px",
                    display="flex",
                    align_items="center",
                    justify_content="center",
                    bg=rx.cond(is_selected, "#8b5cf6", "transparent"),
                    border=rx.cond(is_selected, "1px solid #8b5cf6", "1px solid #52525b"),
                    border_radius="5px",
                    cursor=rx.cond(is_oos, "not-allowed", "pointer"),
                    on_click=lambda: AppState.toggle_item_selection(item["id"].to(int)),
                    opacity=rx.cond(is_oos, 0.5, 1.0),
                    transition="all 0.15s ease",
                    flex_shrink="0",
                ),
                rx.center(
                    rx.cond(
                        item["image_url"] != "",
                        rx.image(
                            src=rx.get_upload_url(item["image_url"].to(str)),
                            width="100%",
                            height="100%",
                            border_radius="8px",
                            object_fit="cover",
                        ),
                        rx.icon(
                            "apple",
                            color=rx.cond(is_oos, "#52525b", "#c4b5fd"),
                            size=22,
                            width="22px",
                            height="22px",
                        )
                    ),
                    width="46px",
                    height="46px",
                    bg=rx.cond(is_oos, "rgba(63, 63, 70, 0.5)", "radial-gradient(circle, rgba(139, 92, 246, 0.3), rgba(24, 24, 27, 0.9))"),
                    border=rx.cond(is_oos, "1px solid #52525b", "1px solid rgba(139, 92, 246, 0.35)"),
                    border_radius="8px",
                    flex_shrink="0",
                ),
                rx.vstack(
                    rx.hstack(
                        rx.text(
                            item["name"],
                            weight="bold",
                            size="3",
                            color=rx.cond(is_oos, "#71717a", "#fafafa"),
                            font_size="12px",
                            white_space="normal",
                        ),
                        rx.cond(
                            is_oos,
                            rx.badge(
                                "OUT OF STOCK",
                                color_scheme="red",
                                variant="solid",
                                size="1",
                                radius="full",
                                font_size="7px",
                            ),
                            rx.fragment()
                        ),
                        spacing="1",
                        align="center",
                        flex_wrap="wrap",
                    ),
                    rx.text(
                        item["description"],
                        size="1",
                        color="#71717a",
                        font_size="10px",
                        white_space="normal",
                        line_height="1.3",
                    ),
                    rx.text(
                        item["price"].to_string(),
                        size="2",
                        color=rx.cond(is_oos, "#71717a", "#a78bfa"),
                        weight="bold",
                        font_size="12px",
                    ),
                    spacing="1",
                    align="start",
                    min_width="0",
                    flex="1",
                ),
                rx.button(
                    rx.icon("trash-2", size=14, width="14px", height="14px"),
                    size="1",
                    color_scheme="red",
                    variant="ghost",
                    on_click=lambda: AppState.remove_from_cart(item["id"].to(int)),
                    cursor="pointer",
                    height="28px",
                    padding_x="0.45em",
                    flex_shrink="0",
                ),
                spacing="2",
                align="start",
                width="100%",
            ),

            rx.box(height="1px", width="100%", bg="rgba(139, 92, 246, 0.15)"),

            # Bottom row: qty controls + subtotal
            rx.hstack(
                rx.hstack(
                    rx.button(
                        "-",
                        size="1",
                        variant="ghost",
                        color_scheme="violet",
                        on_click=lambda: AppState.decrement_cart(item["id"].to(int)),
                        cursor="pointer",
                        height="26px",
                        width="26px",
                        padding="0",
                    ),
                    rx.text(
                        item["qty"],
                        size="2",
                        weight="bold",
                        min_width="28px",
                        text_align="center",
                        color="#fafafa",
                        font_size="12px",
                    ),
                    rx.button(
                        "+",
                        size="1",
                        variant="ghost",
                        color_scheme="violet",
                        on_click=lambda: AppState.increment_cart(item["id"].to(int)),
                        cursor="pointer",
                        height="26px",
                        width="26px",
                        padding="0",
                    ),
                    bg="rgba(139, 92, 246, 0.15)",
                    border="1px solid rgba(139, 92, 246, 0.4)",
                    border_radius="8px",
                    padding="2px",
                    align="center",
                    spacing="1",
                ),
                rx.spacer(),
                rx.text(
                    item["subtotal"].to_string(),
                    weight="bold",
                    size="3",
                    color="#4ade80",
                    font_family="'JetBrains Mono', monospace",
                    font_size="14px",
                    white_space="nowrap",
                ),
                width="100%",
                align="center",
                spacing="2",
            ),
            spacing="2",
            width="100%",
        ),
        padding="0.85em",
        bg="rgba(24, 24, 27, 0.5)",
        border="1px solid rgba(139, 92, 246, 0.15)",
        border_radius="12px",
        width="100%",
    )


# ═══ TABLET / DESKTOP CART ITEM ROW ═══
def cart_item_row(item: dict) -> rx.Component:
    is_oos = item["current_stock"].to(int) <= 0
    is_selected = item["is_selected"].to(bool)

    return rx.hstack(
        # Custom Checkbox
        rx.box(
            rx.cond(
                is_selected,
                rx.icon("check", size=14, color="white",
                        width=rx.breakpoints(initial="12px", md="14px"),
                        height=rx.breakpoints(initial="12px", md="14px")),
                rx.fragment()
            ),
            width=rx.breakpoints(initial="20px", md="22px"),
            height=rx.breakpoints(initial="20px", md="22px"),
            display="flex",
            align_items="center",
            justify_content="center",
            bg=rx.cond(is_selected, "#8b5cf6", "transparent"),
            border=rx.cond(is_selected, "1px solid #8b5cf6", "1px solid #52525b"),
            border_radius=rx.breakpoints(initial="5px", md="6px"),
            cursor=rx.cond(is_oos, "not-allowed", "pointer"),
            on_click=lambda: AppState.toggle_item_selection(item["id"].to(int)),
            opacity=rx.cond(is_oos, 0.5, 1.0),
            transition="all 0.15s ease",
            flex_shrink="0",
        ),

        rx.center(
            rx.cond(
                item["image_url"] != "",
                rx.image(
                    src=rx.get_upload_url(item["image_url"].to(str)),
                    width="100%",
                    height="100%",
                    border_radius=rx.breakpoints(initial="8px", md="12px"),
                    object_fit="cover",
                ),
                rx.icon(
                    "apple",
                    color=rx.cond(is_oos, "#52525b", "#c4b5fd"),
                    size=26,
                    width=rx.breakpoints(initial="20px", sm="22px", md="26px"),
                    height=rx.breakpoints(initial="20px", sm="22px", md="26px"),
                )
            ),
            width=rx.breakpoints(initial="48px", sm="54px", md="60px"),
            height=rx.breakpoints(initial="48px", sm="54px", md="60px"),
            bg=rx.cond(is_oos, "rgba(63, 63, 70, 0.5)", "radial-gradient(circle, rgba(139, 92, 246, 0.3), rgba(24, 24, 27, 0.9))"),
            border=rx.cond(is_oos, "1px solid #52525b", "1px solid rgba(139, 92, 246, 0.35)"),
            border_radius=rx.breakpoints(initial="8px", md="12px"),
            flex_shrink="0",
        ),

        rx.vstack(
            rx.hstack(
                rx.text(
                    item["name"],
                    weight="bold",
                    size="3",
                    color=rx.cond(is_oos, "#71717a", "#fafafa"),
                    font_size=rx.breakpoints(initial="12px", sm="13px", md="14px", lg="15px"),
                    white_space="normal",
                ),
                rx.cond(
                    is_oos,
                    rx.badge(
                        "OUT OF STOCK",
                        color_scheme="red",
                        variant="solid",
                        size="1",
                        radius="full",
                        font_size=rx.breakpoints(initial="8px", md="9px"),
                    ),
                    rx.fragment()
                ),
                spacing="2",
                align="center",
                flex_wrap="wrap",
            ),
            rx.text(
                item["description"],
                size="1",
                color="#71717a",
                font_size=rx.breakpoints(initial="10px", md="11px", lg="12px"),
                white_space="normal",
                line_height="1.35",
            ),
            rx.text(
                item["price"].to_string(),
                size="2",
                color=rx.cond(is_oos, "#71717a", "#a78bfa"),
                weight="bold",
                font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
            ),
            spacing="1",
            align="start",
            min_width="0",
            flex="1",
        ),

        rx.spacer(display=rx.breakpoints(initial="none", md="flex")),

        rx.hstack(
            rx.button(
                "-",
                size="1",
                variant="ghost",
                color_scheme="violet",
                on_click=lambda: AppState.decrement_cart(item["id"].to(int)),
                cursor="pointer",
                height=rx.breakpoints(initial="24px", md="26px", lg="28px"),
                width=rx.breakpoints(initial="24px", md="26px", lg="28px"),
                padding="0",
            ),
            rx.text(
                item["qty"],
                size="2",
                weight="bold",
                min_width=rx.breakpoints(initial="26px", md="30px"),
                text_align="center",
                color="#fafafa",
                font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
            ),
            rx.button(
                "+",
                size="1",
                variant="ghost",
                color_scheme="violet",
                on_click=lambda: AppState.increment_cart(item["id"].to(int)),
                cursor="pointer",
                height=rx.breakpoints(initial="24px", md="26px", lg="28px"),
                width=rx.breakpoints(initial="24px", md="26px", lg="28px"),
                padding="0",
            ),
            bg="rgba(139, 92, 246, 0.15)",
            border="1px solid rgba(139, 92, 246, 0.4)",
            border_radius=rx.breakpoints(initial="8px", md="10px"),
            padding="2px",
            align="center",
            spacing="1",
        ),

        rx.text(
            item["subtotal"].to_string(),
            weight="bold",
            size="3",
            min_width=rx.breakpoints(initial="70px", sm="76px", md="85px"),
            align="right",
            color="#4ade80",
            font_family="'JetBrains Mono', monospace",
            font_size=rx.breakpoints(initial="12px", md="13px", lg="14px"),
            white_space="nowrap",
        ),

        rx.button(
            rx.icon(
                "trash-2",
                size=16,
                width=rx.breakpoints(initial="13px", md="15px", lg="16px"),
                height=rx.breakpoints(initial="13px", md="15px", lg="16px"),
            ),
            size="2",
            color_scheme="red",
            variant="ghost",
            on_click=lambda: AppState.remove_from_cart(item["id"].to(int)),
            cursor="pointer",
            height=rx.breakpoints(initial="28px", md="32px"),
            padding_x=rx.breakpoints(initial="0.45em", md="0.65em"),
        ),
        width="100%",
        align="center",
        spacing=rx.breakpoints(initial="2", sm="3", md="4"),
        padding_y=rx.breakpoints(initial="0.8em", sm="0.95em", md="1.1em"),
        border_bottom="1px solid rgba(139, 92, 246, 0.15)",
        flex_wrap="wrap",
    )


def cart_page() -> rx.Component:
    return rx.box(
        rx.moment(
            date="2024-01-01",
            interval=3000,
            on_change=AppState.load_data,
            style={"display": "none"},
        ),

        navbar("cart"),
        rx.vstack(
            # ── Header ──
            rx.hstack(
                rx.vstack(
                    rx.hstack(
                        _r_icon("shopping-basket", "#a78bfa", initial="16px", sm="18px", md="20px"),
                        rx.heading(
                            "MY BASKET",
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
                        "Review your items and proceed to checkout.",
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
                            "CONTINUE SHOPPING",
                            font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                        ),
                        variant="outline",
                        color_scheme="violet",
                        cursor="pointer",
                        border_radius=rx.breakpoints(initial="8px", md="10px"),
                        height=rx.breakpoints(initial="32px", md="36px"),
                        padding_x=rx.breakpoints(initial="0.6em", md="0.9em"),
                    ),
                    href="/store",
                    underline="none",
                ),
                width="100%",
                align=rx.breakpoints(initial="start", md="center"),
                spacing="3",
                flex_wrap="wrap",
            ),

            rx.cond(
                AppState.cart_has_out_of_stock,
                rx.callout(
                    "Some selected items are currently out of stock. Please unselect them to proceed.",
                    icon="triangle-alert",
                    color_scheme="red",
                    size="2",
                    width="100%",
                    font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                ),
            ),

            rx.cond(
                AppState.last_order_message != "",
                rx.callout(
                    AppState.last_order_message,
                    icon="circle-check",
                    color_scheme="green",
                    size="2",
                    width="100%",
                    font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                ),
            ),

            # ── Main Split: Cart Items + Order Summary ──
            rx.hstack(
                # Left box: Cart items
                rx.box(
                    rx.cond(
                        AppState.cart_count > 0,
                        rx.vstack(
                            # Select All Header
                            rx.hstack(
                                rx.checkbox(
                                    is_checked=AppState.is_all_selected,
                                    on_change=AppState.toggle_select_all,
                                    size="2",
                                    color_scheme="violet",
                                    cursor="pointer",
                                ),
                                rx.text(
                                    "Select All",
                                    size="2",
                                    weight="medium",
                                    color="#fafafa",
                                    font_size=rx.breakpoints(initial="12px", md="13px", lg="14px"),
                                ),
                                width="100%",
                                padding_y="0.5em",
                                border_bottom="2px solid rgba(139, 92, 246, 0.2)",
                                margin_bottom="0.5em",
                            ),

                            # Mobile card list
                            rx.vstack(
                                rx.foreach(AppState.cart_items_detailed, cart_item_card),
                                display=rx.breakpoints(initial="flex", md="none"),
                                width="100%",
                                spacing="2",
                            ),

                            # Tablet / Desktop row list
                            rx.vstack(
                                rx.foreach(AppState.cart_items_detailed, cart_item_row),
                                display=rx.breakpoints(initial="none", md="flex"),
                                width="100%",
                                spacing="0",
                            ),

                            width="100%",
                            spacing="0",
                        ),
                        # Empty state
                        rx.center(
                            rx.vstack(
                                rx.center(
                                    rx.icon(
                                        "shopping-basket",
                                        color="#71717a",
                                        size=34,
                                        width=rx.breakpoints(initial="26px", sm="30px", md="34px"),
                                        height=rx.breakpoints(initial="26px", sm="30px", md="34px"),
                                    ),
                                    bg="rgba(139, 92, 246, 0.12)",
                                    padding=rx.breakpoints(initial="0.9em", md="1.2em"),
                                    border_radius="full",
                                ),
                                rx.heading(
                                    "YOUR BASKET IS EMPTY",
                                    size="5",
                                    weight="bold",
                                    color="#a1a1aa",
                                    font_size=rx.breakpoints(initial="15px", md="17px", lg="20px"),
                                    text_align="center",
                                ),
                                rx.text(
                                    "Add some fresh fruits to get started.",
                                    size="2",
                                    color="#71717a",
                                    font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                                    text_align="center",
                                ),
                                rx.link(
                                    rx.button(
                                        "BROWSE PRODUCTS",
                                        size="3",
                                        margin_top="0.5em",
                                        bg="linear-gradient(135deg, #8b5cf6, #7c3aed)",
                                        color="white",
                                        weight="bold",
                                        letter_spacing="0.06em",
                                        border_radius=rx.breakpoints(initial="8px", md="10px"),
                                        cursor="pointer",
                                        font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                                        height=rx.breakpoints(initial="36px", md="40px"),
                                        padding_x=rx.breakpoints(initial="0.85em", md="1.1em"),
                                    ),
                                    href="/store",
                                    underline="none",
                                ),
                                align="center",
                                spacing="2",
                            ),
                            padding_y=rx.breakpoints(initial="3em", md="4.5em"),
                            width="100%",
                        ),
                    ),
                    flex=rx.breakpoints(initial="none", md="1"),
                    min_width="0",
                    width=rx.breakpoints(initial="100%", md="auto"),
                    padding=rx.breakpoints(initial="1em", sm="1.2em", md="1.35em", lg="1.5em"),
                    bg="rgba(24, 24, 27, 0.7)",
                    border="1px solid rgba(139, 92, 246, 0.25)",
                    border_radius=rx.breakpoints(initial="12px", md="14px"),
                ),

                # Right box: Order Summary
                rx.box(
                    rx.vstack(
                        rx.hstack(
                            _r_icon("receipt", "#a78bfa", initial="15px", md="17px", lg="18px"),
                            rx.heading(
                                "ORDER SUMMARY",
                                size="4",
                                weight="bold",
                                letter_spacing="0.05em",
                                color="#fafafa",
                                font_size=rx.breakpoints(initial="14px", md="15px", lg="17px"),
                            ),
                            spacing="2",
                            align="center",
                        ),
                        rx.box(height="1px", width="100%", bg="rgba(139, 92, 246, 0.25)"),
                        rx.hstack(
                            rx.text("Selected Items", size="2", color="#a1a1aa",
                                    font_size=rx.breakpoints(initial="11px", md="12px", lg="13px")),
                            rx.spacer(),
                            rx.text(
                                AppState.selected_cart_count,
                                weight="bold",
                                size="2",
                                color="#fafafa",
                                font_size=rx.breakpoints(initial="12px", md="13px", lg="14px"),
                            ),
                            width="100%",
                        ),
                        rx.hstack(
                            rx.text("Subtotal", size="2", color="#a1a1aa",
                                    font_size=rx.breakpoints(initial="11px", md="12px", lg="13px")),
                            rx.spacer(),
                            rx.text(
                                AppState.selected_cart_total,
                                weight="bold",
                                size="2",
                                color="#fafafa",
                                font_family="'JetBrains Mono', monospace",
                                font_size=rx.breakpoints(initial="12px", md="13px", lg="14px"),
                            ),
                            width="100%",
                        ),
                        rx.hstack(
                            rx.text("Shipping", size="2", color="#a1a1aa",
                                    font_size=rx.breakpoints(initial="11px", md="12px", lg="13px")),
                            rx.spacer(),
                            rx.badge(
                                "FREE",
                                color_scheme="green",
                                variant="solid",
                                size="1",
                                radius="full",
                                font_size=rx.breakpoints(initial="8px", md="9px", lg="10px"),
                            ),
                            width="100%",
                        ),
                        rx.box(height="1px", width="100%", bg="rgba(139, 92, 246, 0.25)"),
                        rx.hstack(
                            rx.text(
                                "TOTAL",
                                weight="bold",
                                size="3",
                                color="#fafafa",
                                letter_spacing="0.05em",
                                font_size=rx.breakpoints(initial="12px", md="13px", lg="14px"),
                            ),
                            rx.spacer(),
                            rx.text(
                                AppState.selected_cart_total,
                                weight="bold",
                                size="6",
                                color="#a78bfa",
                                font_family="'JetBrains Mono', monospace",
                                font_size=rx.breakpoints(
                                    initial="18px", sm="20px", md="22px", lg="26px"
                                ),
                            ),
                            width="100%",
                            align="center",
                        ),
                        rx.button(
                            rx.icon(
                                "lock",
                                size=15,
                                width=rx.breakpoints(initial="12px", md="14px", lg="15px"),
                                height=rx.breakpoints(initial="12px", md="14px", lg="15px"),
                            ),
                            rx.text(
                                "CHECKOUT (" + AppState.selected_cart_count.to_string() + ")",
                                font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                            ),
                            on_click=AppState.open_checkout,
                            size="3",
                            width="100%",
                            disabled=(AppState.selected_cart_count == 0) | AppState.cart_has_out_of_stock,
                            margin_top="0.75em",
                            cursor=rx.cond(
                                (AppState.selected_cart_count == 0) | AppState.cart_has_out_of_stock,
                                "not-allowed",
                                "pointer",
                            ),
                            bg=rx.cond(
                                (AppState.selected_cart_count == 0) | AppState.cart_has_out_of_stock,
                                "rgba(63, 63, 70, 0.6)",
                                "linear-gradient(135deg, #22c55e, #16a34a)",
                            ),
                            color="white",
                            weight="bold",
                            letter_spacing="0.08em",
                            border_radius=rx.breakpoints(initial="8px", md="10px"),
                            box_shadow=rx.cond(
                                (AppState.selected_cart_count == 0) | AppState.cart_has_out_of_stock,
                                "none",
                                "0 0 22px rgba(34, 197, 94, 0.4)",
                            ),
                            height=rx.breakpoints(initial="38px", md="42px", lg="46px"),
                        ),
                        rx.hstack(
                            _r_icon("shield-check", "#71717a", initial="11px", md="13px", lg="14px"),
                            rx.text(
                                "Secure checkout",
                                size="1",
                                color="#71717a",
                                font_size=rx.breakpoints(initial="9px", md="10px", lg="11px"),
                            ),
                            justify="center",
                            align="center",
                            width="100%",
                            padding_top="0.5em",
                            spacing="1",
                        ),
                        spacing=rx.breakpoints(initial="2", md="3"),
                        width="100%",
                    ),
                    width=rx.breakpoints(initial="100%", md="34%", lg="32%"),
                    flex_shrink="0",
                    padding=rx.breakpoints(initial="1em", sm="1.2em", md="1.35em", lg="1.5em"),
                    bg="rgba(24, 24, 27, 0.7)",
                    border="1px solid rgba(139, 92, 246, 0.35)",
                    border_radius=rx.breakpoints(initial="12px", md="14px"),
                    position=rx.breakpoints(initial="static", lg="sticky"),
                    top="90px",
                    box_shadow="0 10px 30px -10px rgba(139, 92, 246, 0.3)",
                ),

                align="start",
                spacing=rx.breakpoints(initial="4", md="5", lg="6"),
                width="100%",
                flex_direction=rx.breakpoints(initial="column", md="row"),
            ),

            # --- CHECKOUT MODAL ---
            rx.dialog.root(
                rx.dialog.content(
                    # 1. SUCCESS VIEW
                    rx.cond(
                        AppState.checkout_step == "success",
                        rx.vstack(
                            rx.center(
                                rx.icon(
                                    "circle-check",
                                    color="#4ade80",
                                    size=50,
                                    width=rx.breakpoints(initial="34px", sm="40px", md="46px", lg="50px"),
                                    height=rx.breakpoints(initial="34px", sm="40px", md="46px", lg="50px"),
                                ),
                                bg="rgba(74, 222, 128, 0.1)",
                                padding=rx.breakpoints(initial="1em", md="1.35em", lg="1.5em"),
                                border_radius="full",
                            ),
                            rx.heading(
                                "Order Placed Successfully!",
                                size="6",
                                color="#fafafa",
                                text_align="center",
                                font_size=rx.breakpoints(initial="16px", sm="18px", md="20px", lg="22px"),
                            ),
                            rx.text(
                                "Order ID: " + AppState.last_order_id,
                                color="#a1a1aa",
                                font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                                text_align="center",
                            ),
                            rx.text(
                                "Your items are on the way. We will notify you once they are shipped.",
                                color="#a1a1aa",
                                text_align="center",
                                font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                            ),
                            rx.hstack(
                                rx.button(
                                    "Close",
                                    variant="outline",
                                    color_scheme="violet",
                                    on_click=AppState.close_checkout,
                                    font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                                    height=rx.breakpoints(initial="32px", md="36px"),
                                ),
                                rx.link(
                                    rx.button(
                                        "Return to Store",
                                        bg="linear-gradient(135deg, #8b5cf6, #7c3aed)",
                                        color="white",
                                        weight="bold",
                                        font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                                        height=rx.breakpoints(initial="32px", md="36px"),
                                    ),
                                    href="/store",
                                    underline="none",
                                ),
                                spacing="3",
                                margin_top="1em",
                                flex_wrap="wrap",
                                justify="center",
                            ),
                            spacing=rx.breakpoints(initial="2", md="3", lg="4"),
                            align="center",
                            padding_y=rx.breakpoints(initial="1em", md="1.5em", lg="2em"),
                        ),
                    ),

                    # 2. PROCESSING VIEW
                    rx.cond(
                        AppState.checkout_step == "processing",
                        rx.vstack(
                            rx.spinner(
                                color="violet",
                                margin_y=rx.breakpoints(initial="0.5em", md="1em"),
                                width=rx.breakpoints(initial="24px", md="32px"),
                                height=rx.breakpoints(initial="24px", md="32px"),
                            ),
                            rx.heading(
                                "Processing Payment...",
                                size="5",
                                color="white",
                                font_size=rx.breakpoints(initial="15px", md="18px", lg="20px"),
                            ),
                            rx.text(
                                "Please do not close this window.",
                                size="2",
                                color="#a1a1aa",
                                font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                                text_align="center",
                            ),
                            align="center",
                            spacing="3",
                            padding_y=rx.breakpoints(initial="1.5em", md="2.25em", lg="3em"),
                        ),
                    ),

                    # 3. PAYMENT GATEWAY VIEW
                    rx.cond(
                        AppState.checkout_step == "payment",
                        rx.vstack(
                            rx.dialog.title(
                                "Payment Gateway",
                                font_size=rx.breakpoints(initial="16px", md="18px"),
                            ),
                            rx.text(
                                "Paying via " + AppState.checkout_payment_method,
                                size="2",
                                color="#a1a1aa",
                                font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                            ),

                            rx.cond(
                                AppState.checkout_payment_method == "Credit Card",
                                rx.vstack(
                                    rx.vstack(
                                        rx.input(
                                            placeholder="Card Number",
                                            value=AppState.card_number,
                                            on_change=AppState.set_card_number,
                                            width="100%",
                                            font_size=rx.breakpoints(initial="12px", md="13px"),
                                            height=rx.breakpoints(initial="34px", md="38px"),
                                        ),
                                        rx.cond(
                                            AppState.error_card_number != "",
                                            rx.text(
                                                AppState.error_card_number,
                                                color="#f87171",
                                                size="1",
                                                font_size=rx.breakpoints(initial="10px", md="11px"),
                                            ),
                                        ),
                                        width="100%",
                                        spacing="1",
                                    ),
                                    rx.hstack(
                                        rx.vstack(
                                            rx.input(
                                                placeholder="MM/YY",
                                                value=AppState.card_expiry,
                                                on_change=AppState.set_card_expiry,
                                                width="100%",
                                                font_size=rx.breakpoints(initial="12px", md="13px"),
                                                height=rx.breakpoints(initial="34px", md="38px"),
                                            ),
                                            rx.cond(
                                                AppState.error_card_expiry != "",
                                                rx.text(
                                                    AppState.error_card_expiry,
                                                    color="#f87171",
                                                    size="1",
                                                    font_size=rx.breakpoints(initial="10px", md="11px"),
                                                ),
                                            ),
                                            width="50%",
                                            spacing="1",
                                        ),
                                        rx.vstack(
                                            rx.input(
                                                placeholder="CVV",
                                                value=AppState.card_cvv,
                                                on_change=AppState.set_card_cvv,
                                                width="100%",
                                                font_size=rx.breakpoints(initial="12px", md="13px"),
                                                height=rx.breakpoints(initial="34px", md="38px"),
                                            ),
                                            rx.cond(
                                                AppState.error_card_cvv != "",
                                                rx.text(
                                                    AppState.error_card_cvv,
                                                    color="#f87171",
                                                    size="1",
                                                    font_size=rx.breakpoints(initial="10px", md="11px"),
                                                ),
                                            ),
                                            width="50%",
                                            spacing="1",
                                        ),
                                        spacing="2",
                                        width="100%",
                                    ),
                                    spacing="2",
                                    width="100%",
                                    margin_y=rx.breakpoints(initial="0.6em", md="1em"),
                                ),
                                rx.vstack(
                                    rx.input(
                                        placeholder="GCash Mobile Number",
                                        value=AppState.gcash_number,
                                        on_change=AppState.set_gcash_number,
                                        width="100%",
                                        font_size=rx.breakpoints(initial="12px", md="13px"),
                                        height=rx.breakpoints(initial="34px", md="38px"),
                                    ),
                                    rx.cond(
                                        AppState.error_gcash != "",
                                        rx.text(
                                            AppState.error_gcash,
                                            color="#f87171",
                                            size="1",
                                            font_size=rx.breakpoints(initial="10px", md="11px"),
                                        ),
                                    ),
                                    spacing="1",
                                    width="100%",
                                    margin_y=rx.breakpoints(initial="0.6em", md="1em"),
                                ),
                            ),

                            rx.box(height="1px", width="100%", bg="rgba(139, 92, 246, 0.25)",
                                   margin_y=rx.breakpoints(initial="0.6em", md="1em")),
                            rx.hstack(
                                rx.text(
                                    "Total to Pay",
                                    weight="bold",
                                    size="2",
                                    color="#fafafa",
                                    font_size=rx.breakpoints(initial="12px", md="13px", lg="14px"),
                                ),
                                rx.spacer(),
                                rx.text(
                                    AppState.selected_cart_total,
                                    weight="bold",
                                    size="4",
                                    color="#a78bfa",
                                    font_size=rx.breakpoints(initial="15px", md="17px", lg="19px"),
                                ),
                                width="100%",
                            ),

                            rx.hstack(
                                rx.button(
                                    "Cancel",
                                    variant="soft",
                                    color_scheme="gray",
                                    on_click=AppState.close_checkout,
                                    font_size=rx.breakpoints(initial="11px", md="12px"),
                                    height=rx.breakpoints(initial="32px", md="36px"),
                                ),
                                rx.button(
                                    "PAY " + AppState.selected_cart_total,
                                    on_click=AppState.process_payment,
                                    bg="linear-gradient(135deg, #22c55e, #16a34a)",
                                    color="white",
                                    weight="bold",
                                    font_size=rx.breakpoints(initial="11px", md="12px"),
                                    height=rx.breakpoints(initial="32px", md="36px"),
                                ),
                                spacing="3",
                                justify="end",
                                width="100%",
                                margin_top="1em",
                                flex_wrap="wrap",
                            ),
                            spacing=rx.breakpoints(initial="2", md="3", lg="4"),
                            width="100%",
                        ),
                    ),

                    # 4. FORM VIEW
                    rx.cond(
                        AppState.checkout_step == "form",
                        rx.vstack(
                            rx.dialog.title(
                                "Secure Checkout",
                                font_size=rx.breakpoints(initial="16px", md="18px"),
                            ),
                            rx.text(
                                "Please provide your shipping details.",
                                size="2",
                                color="#a1a1aa",
                                font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                            ),

                            # Shipping Form
                            rx.vstack(
                                rx.text(
                                    "Shipping Information",
                                    weight="bold",
                                    size="2",
                                    color="#fafafa",
                                    font_size=rx.breakpoints(initial="12px", md="13px"),
                                ),
                                rx.input(
                                    placeholder="Full Name",
                                    value=AppState.checkout_name,
                                    on_change=AppState.set_checkout_name,
                                    width="100%",
                                    font_size=rx.breakpoints(initial="12px", md="13px"),
                                    height=rx.breakpoints(initial="34px", md="38px"),
                                ),
                                rx.input(
                                    placeholder="Delivery Address",
                                    value=AppState.checkout_address,
                                    on_change=AppState.set_checkout_address,
                                    width="100%",
                                    font_size=rx.breakpoints(initial="12px", md="13px"),
                                    height=rx.breakpoints(initial="34px", md="38px"),
                                ),
                                rx.input(
                                    placeholder="Phone Number",
                                    value=AppState.checkout_phone,
                                    on_change=AppState.set_checkout_phone,
                                    width="100%",
                                    font_size=rx.breakpoints(initial="12px", md="13px"),
                                    height=rx.breakpoints(initial="34px", md="38px"),
                                ),
                                spacing="2",
                                width="100%",
                                margin_top=rx.breakpoints(initial="0.6em", md="1em"),
                            ),

                            # Payment Method
                            rx.vstack(
                                rx.text(
                                    "Payment Method",
                                    weight="bold",
                                    size="2",
                                    color="#fafafa",
                                    font_size=rx.breakpoints(initial="12px", md="13px"),
                                ),
                                rx.select(
                                    ["Cash on Delivery", "Credit Card", "GCash"],
                                    value=AppState.checkout_payment_method,
                                    on_change=AppState.set_checkout_payment_method,
                                    width="100%",
                                    font_size=rx.breakpoints(initial="12px", md="13px"),
                                    height=rx.breakpoints(initial="34px", md="38px"),
                                ),
                                spacing="2",
                                width="100%",
                                margin_top=rx.breakpoints(initial="0.6em", md="1em"),
                            ),

                            rx.box(height="1px", width="100%", bg="rgba(139, 92, 246, 0.25)",
                                   margin_y=rx.breakpoints(initial="0.6em", md="1em")),
                            rx.hstack(
                                rx.text(
                                    "Total to Pay",
                                    weight="bold",
                                    size="2",
                                    color="#fafafa",
                                    font_size=rx.breakpoints(initial="12px", md="13px", lg="14px"),
                                ),
                                rx.spacer(),
                                rx.text(
                                    AppState.selected_cart_total,
                                    weight="bold",
                                    size="4",
                                    color="#a78bfa",
                                    font_size=rx.breakpoints(initial="15px", md="17px", lg="19px"),
                                ),
                                width="100%",
                            ),

                            rx.hstack(
                                rx.button(
                                    "Cancel",
                                    variant="soft",
                                    color_scheme="gray",
                                    cursor="pointer",
                                    on_click=AppState.close_checkout,
                                    font_size=rx.breakpoints(initial="11px", md="12px"),
                                    height=rx.breakpoints(initial="32px", md="36px"),
                                ),
                                rx.button(
                                    "PLACE ORDER",
                                    on_click=AppState.place_order,
                                    bg="linear-gradient(135deg, #22c55e, #16a34a)",
                                    color="white",
                                    weight="bold",
                                    cursor="pointer",
                                    font_size=rx.breakpoints(initial="11px", md="12px"),
                                    height=rx.breakpoints(initial="32px", md="36px"),
                                ),
                                spacing="3",
                                justify="end",
                                width="100%",
                                margin_top="1em",
                                flex_wrap="wrap",
                            ),
                            spacing=rx.breakpoints(initial="2", md="3", lg="4"),
                            width="100%",
                        ),
                    ),

                    width="100%",
                    max_width="min(92vw, 520px)",
                    max_height="88vh",
                    overflow_y="auto",
                    padding=rx.breakpoints(initial="1.1em", sm="1.3em", md="1.5em", lg="1.75em"),
                    border_radius=rx.breakpoints(initial="12px", md="16px"),
                ),
                open=AppState.is_checkout_open,
                on_open_change=AppState.set_is_checkout_open,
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