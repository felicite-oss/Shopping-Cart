import reflex as rx
from ..state import AppState
from ..components.navbar import navbar
from ..models import Product
from .admin_inventory import stock_badge
from typing import Dict, Any


# ── Responsive icon helper ──
def _r_icon(icon_name: str, color: str = "#a78bfa",
            initial: str = "14px", sm: str = "15px", md: str = "16px",
            lg: str = "18px", xl: str = "20px") -> rx.Component:
    return rx.icon(
        icon_name,
        color=color,
        size=20,
        width=rx.breakpoints(initial=initial, sm=sm, md=md, lg=lg, xl=xl),
        height=rx.breakpoints(initial=initial, sm=sm, md=md, lg=lg, xl=xl),
        flex_shrink="0",
    )


def loot_card(item: Dict[str, Any]) -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.box(
                rx.center(
                    rx.cond(
                        item["image_url"] != "",
                        rx.image(
                            src=rx.get_upload_url(item["image_url"].to(str)),
                            height="100%",
                            width="100%",
                            object_fit="cover",
                        ),
                        rx.icon(
                            "apple",
                            color="#c4b5fd",
                            opacity="0.85",
                            size=64,
                            width=rx.breakpoints(initial="42px", sm="50px", md="56px", lg="64px"),
                            height=rx.breakpoints(initial="42px", sm="50px", md="56px", lg="64px"),
                        ),
                    ),
                    height=rx.breakpoints(initial="140px", sm="150px", md="155px", lg="165px", xl="175px"),
                    width="100%",
                    bg="radial-gradient(circle at 50% 40%, rgba(139, 92, 246, 0.28) 0%, rgba(24, 24, 27, 0.9) 70%)",
                ),
                rx.box(
                    stock_badge(item["status_tag"]),
                    position="absolute",
                    top=rx.breakpoints(initial="8px", md="10px"),
                    right=rx.breakpoints(initial="8px", md="10px"),
                ),
                position="relative",
                width="100%",
            ),
            rx.vstack(
                rx.heading(
                    item["name"],
                    size="6",
                    weight="bold",
                    color="#fafafa",
                    trim="normal",
                    font_size=rx.breakpoints(
                        initial="16px", sm="18px", md="19px", lg="20px", xl="21px"
                    ),
                    line_height="1.15",
                ),
                rx.text(
                    item["description"],
                    size="3",
                    color="#a1a1aa",
                    line_height="1.4",
                    font_size=rx.breakpoints(
                        initial="12px", sm="12px", md="12px", lg="13px"
                    ),
                    min_height=rx.breakpoints(initial="38px", sm="40px", md="42px", lg="44px"),
                    no_of_lines=3,
                    overflow="hidden",
                    text_overflow="ellipsis",
                ),

                # ═══ Ratings and Sold Count ═══
                rx.hstack(
                    rx.hstack(
                        rx.foreach(
                            range(5),
                            lambda i: rx.icon(
                                "star",
                                size=16,
                                width=rx.breakpoints(initial="12px", sm="13px", md="14px", lg="16px"),
                                height=rx.breakpoints(initial="12px", sm="13px", md="14px", lg="16px"),
                                fill=rx.cond(i < item["avg_rating"].to(float), "currentColor", "none"),
                                color=rx.cond(i < item["avg_rating"].to(float), "#f59e0b", "#3f3f46"),
                            )
                        ),
                        spacing="1",
                    ),
                    rx.text(
                        item["avg_rating"].to_string() + " (" + item["review_count"].to_string() + ")",
                        size="2",
                        color="#a1a1aa",
                        weight="medium",
                        font_size=rx.breakpoints(
                            initial="11px", sm="12px", md="13px", lg="14px"
                        ),
                        white_space="nowrap",
                    ),
                    rx.spacer(),
                    rx.text(
                        item["total_sold"].to_string() + " sold",
                        size="2",
                        color="#4ade80",
                        weight="bold",
                        font_size=rx.breakpoints(
                            initial="11px", sm="12px", md="13px", lg="14px"
                        ),
                        white_space="nowrap",
                    ),
                    width="100%",
                    align="center",
                    padding_y="0.2em",
                    flex_wrap="wrap",
                    spacing="1",
                ),

                rx.box(height="1px", width="100%", bg="rgba(139, 92, 246, 0.2)"),

                rx.hstack(
                    rx.vstack(
                        rx.text(
                            "PRICE / KG",
                            size="2",
                            color="#71717a",
                            weight="bold",
                            letter_spacing="0.08em",
                            font_size=rx.breakpoints(initial="9px", sm="10px", md="11px", lg="12px"),
                        ),
                        rx.text(
                            "₱" + item["price"].to_string() + "/kg",
                            weight="bold",
                            size="7",
                            color="#fafafa",
                            font_family="'JetBrains Mono', monospace",
                            font_size=rx.breakpoints(
                                initial="18px", sm="20px", md="21px", lg="22px", xl="24px"
                            ),
                            white_space="nowrap",
                        ),
                        spacing="1",
                    ),
                    rx.spacer(),
                    rx.badge(
                        rx.cond(
                            item["stock"].to(float) > 0,
                            item["stock"].to_string() + " kg LEFT",
                            "OUT OF STOCK",
                        ),
                        color_scheme=rx.cond(
                            item["stock"].to(int) > 5,
                            "green",
                            rx.cond(item["stock"].to(int) > 0, "orange", "gray"),
                        ),
                        variant="solid",
                        size="2",
                        radius="full",
                        font_size=rx.breakpoints(
                            initial="10px", sm="11px", md="12px", lg="13px"
                        ),
                        white_space="nowrap",
                    ),
                    width="100%",
                    align="end",
                    flex_wrap="wrap",
                    spacing="2",
                ),

                # ═══ Push button to bottom ═══
                rx.box(
                    rx.button(
                        rx.icon(
                            "shopping-basket",
                            size=20,
                            width=rx.breakpoints(initial="15px", sm="17px", md="18px", lg="20px"),
                            height=rx.breakpoints(initial="15px", sm="17px", md="18px", lg="20px"),
                        ),
                        rx.cond(item["stock"].to(int) > 0, "ADD TO BASKET", "SOLD OUT"),
                        on_click=lambda: AppState.open_add_to_cart_modal(item["id"].to(int)),
                        disabled=item["stock"].to(int) <= 0,
                        width="100%",
                        size="4",
                        cursor="pointer",
                        bg=rx.cond(
                            item["stock"].to(int) > 0,
                            "linear-gradient(135deg, #8b5cf6, #7c3aed)",
                            "rgba(63, 63, 70, 0.6)",
                        ),
                        color="white",
                        weight="bold",
                        letter_spacing="0.06em",
                        border_radius=rx.breakpoints(initial="8px", md="10px"),
                        box_shadow=rx.cond(
                            item["stock"].to(int) > 0,
                            "0 0 20px rgba(139, 92, 246, 0.4)",
                            "none",
                        ),
                        font_size=rx.breakpoints(
                            initial="12px", sm="13px", md="13px", lg="14px"
                        ),
                        height=rx.breakpoints(
                            initial="36px", sm="40px", md="42px", lg="44px"
                        ),
                    ),
                    margin_top="auto",
                    padding_top=rx.breakpoints(initial="0.35em", md="0.45em"),
                    width="100%",
                ),
                padding=rx.breakpoints(
                    initial="0.9em", sm="1em", md="1.1em", lg="1.15em"
                ),
                spacing=rx.breakpoints(initial="1", sm="2", md="2"),
                width="100%",
                height="100%",
                flex="1",
            ),
            spacing="0",
            width="100%",
            height="100%",
            flex="1",
        ),
        bg="rgba(24, 24, 27, 0.7)",
        border="1px solid rgba(139, 92, 246, 0.2)",
        border_radius=rx.breakpoints(initial="12px", md="14px"),
        overflow="hidden",
        transition="all 0.22s ease",
        height="100%",
        display="flex",
        flex_direction="column",
        _hover={
            "transform": "translateY(-4px)",
            "border_color": "rgba(139, 92, 246, 0.7)",
            "box_shadow": "0 14px 32px -10px rgba(139, 92, 246, 0.45)",
        },
    )


def add_to_cart_dialog() -> rx.Component:
    return rx.dialog.root(
        rx.dialog.content(
            rx.vstack(
                rx.hstack(
                    rx.text(
                        "Add to Basket",
                        size="4",
                        weight="bold",
                        color="#fafafa",
                        font_size=rx.breakpoints(initial="16px", sm="17px", md="18px", lg="20px"),
                    ),
                    rx.spacer(),
                    rx.icon(
                        "x",
                        size=20,
                        color="#a1a1aa",
                        cursor="pointer",
                        on_click=AppState.close_add_to_cart_modal,
                        _hover={"color": "#fafafa"},
                        width=rx.breakpoints(initial="16px", md="18px", lg="20px"),
                        height=rx.breakpoints(initial="16px", md="18px", lg="20px"),
                    ),
                    width="100%",
                    align="center",
                    padding_bottom=rx.breakpoints(initial="0.6em", md="1em"),
                    border_bottom="1px solid rgba(139, 92, 246, 0.2)",
                ),
                rx.hstack(
                    rx.center(
                        rx.cond(
                            AppState.selected_product_image_url != "",
                            rx.image(
                                src=rx.get_upload_url(AppState.selected_product_image_url),
                                width="100%",
                                height="100%",
                                border_radius=rx.breakpoints(initial="8px", md="10px"),
                                object_fit="cover",
                            ),
                            rx.icon(
                                "apple",
                                color="#c4b5fd",
                                size=40,
                                width=rx.breakpoints(initial="26px", md="34px", lg="40px"),
                                height=rx.breakpoints(initial="26px", md="34px", lg="40px"),
                            ),
                        ),
                        width=rx.breakpoints(initial="70px", sm="82px", md="92px", lg="100px"),
                        height=rx.breakpoints(initial="70px", sm="82px", md="92px", lg="100px"),
                        bg="radial-gradient(circle, rgba(139, 92, 246, 0.2), rgba(24, 24, 27, 0.9))",
                        border_radius=rx.breakpoints(initial="8px", md="10px"),
                        border="1px solid rgba(139, 92, 246, 0.3)",
                        flex_shrink="0",
                    ),
                    rx.vstack(
                        rx.text(
                            f"₱{AppState.selected_product_price:.2f} / kg",
                            weight="bold",
                            size="6",
                            color="#f87171",
                            font_size=rx.breakpoints(
                                initial="16px", sm="18px", md="19px", lg="21px"
                            ),
                        ),
                        rx.text(
                            f"Stock: {AppState.selected_product_stock} kg left",
                            size="2",
                            color="#a1a1aa",
                            font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                        ),
                        rx.text(
                            AppState.selected_product_name,
                            size="2",
                            color="#fafafa",
                            weight="medium",
                            font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                        ),
                        spacing="1",
                        align="start",
                        min_width="0",
                    ),
                    spacing=rx.breakpoints(initial="3", md="4"),
                    width="100%",
                    padding_y=rx.breakpoints(initial="0.75em", md="1em"),
                    align="center",
                ),
                rx.hstack(
                    _r_icon("truck", "#4ade80", initial="14px", sm="15px", md="16px", lg="18px"),
                    rx.text(
                        "Estimated Delivery: 3 - 5 Days",
                        size="2",
                        color="#fafafa",
                        font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                    ),
                    spacing="2",
                    align="center",
                    width="100%",
                    padding_y=rx.breakpoints(initial="0.75em", md="1em"),
                    border_top="1px solid rgba(139, 92, 246, 0.1)",
                    border_bottom="1px solid rgba(139, 92, 246, 0.1)",
                ),
                rx.hstack(
                    rx.text(
                        "Weight (kg)",
                        size="3",
                        color="#fafafa",
                        font_size=rx.breakpoints(initial="12px", md="13px", lg="14px"),
                    ),
                    rx.spacer(),
                    rx.hstack(
                        rx.button(
                            "-",
                            variant="outline",
                            color_scheme="gray",
                            size="1",
                            on_click=AppState.dec_temp_qty,
                            disabled=AppState.temp_quantity <= 1,
                            cursor=rx.cond(AppState.temp_quantity <= 1, "not-allowed", "pointer"),
                            height=rx.breakpoints(initial="26px", md="28px", lg="30px"),
                            width=rx.breakpoints(initial="26px", md="28px", lg="30px"),
                            padding="0",
                        ),
                        rx.text(
                            AppState.temp_quantity,
                            size="3",
                            weight="bold",
                            color="#fafafa",
                            text_align="center",
                            width=rx.breakpoints(initial="32px", md="40px"),
                            font_size=rx.breakpoints(initial="12px", md="13px", lg="14px"),
                        ),
                        rx.button(
                            "+",
                            variant="outline",
                            color_scheme="gray",
                            size="1",
                            on_click=AppState.inc_temp_qty,
                            disabled=AppState.temp_quantity >= AppState.selected_product_stock,
                            cursor=rx.cond(
                                AppState.temp_quantity >= AppState.selected_product_stock,
                                "not-allowed",
                                "pointer",
                            ),
                            height=rx.breakpoints(initial="26px", md="28px", lg="30px"),
                            width=rx.breakpoints(initial="26px", md="28px", lg="30px"),
                            padding="0",
                        ),
                        spacing="2",
                        align="center",
                        bg="rgba(0,0,0,0.2)",
                        padding=rx.breakpoints(initial="0.35em", md="0.5em"),
                        border_radius=rx.breakpoints(initial="8px", md="10px"),
                        border="1px solid rgba(139, 92, 246, 0.2)",
                    ),
                    width="100%",
                    align="center",
                    padding_y=rx.breakpoints(initial="0.9em", md="1.2em", lg="1.5em"),
                ),
                rx.button(
                    "Add to Cart",
                    on_click=AppState.confirm_add_to_cart,
                    width="100%",
                    size="3",
                    bg="#f87171",
                    color="white",
                    weight="bold",
                    border_radius=rx.breakpoints(initial="8px", md="10px"),
                    _hover={"bg": "#ef4444"},
                    cursor="pointer",
                    font_size=rx.breakpoints(initial="12px", md="13px", lg="14px"),
                    height=rx.breakpoints(initial="38px", md="42px", lg="46px"),
                ),
                spacing="0",
                width="100%",
            ),
            max_width="min(92vw, 420px)",
            width="100%",
            bg="rgba(24, 24, 27, 0.98)",
            border="1px solid rgba(139, 92, 246, 0.35)",
            border_radius=rx.breakpoints(initial="12px", md="16px"),
            padding=rx.breakpoints(initial="1.1em", sm="1.3em", md="1.5em"),
        ),
        open=AppState.is_add_to_cart_open,
        on_open_change=AppState.close_add_to_cart_modal,
    )


def storefront_page() -> rx.Component:
    return rx.box(
        rx.moment(
            date="2024-01-01",
            interval=3000,
            on_change=AppState.load_data,
            style={"display": "none"},
        ),

        navbar("store"),
        rx.vstack(
            # ── Header ──
            rx.box(
                rx.hstack(
                    rx.vstack(
                        rx.hstack(
                            rx.badge(
                                "● IN SEASON",
                                color_scheme="green",
                                variant="solid",
                                size="1",
                                radius="full",
                                font_size=rx.breakpoints(initial="8px", md="9px", lg="10px"),
                            ),
                            rx.badge(
                                "FRESH",
                                color_scheme="violet",
                                variant="solid",
                                size="1",
                                radius="full",
                                font_size=rx.breakpoints(initial="8px", md="9px", lg="10px"),
                            ),
                            spacing="2",
                        ),
                        rx.heading(
                            "FRESH FRUITS",
                            size="8",
                            weight="bold",
                            color="white",
                            letter_spacing="0.02em",
                            font_size=rx.breakpoints(
                                initial="20px", sm="24px", md="28px", lg="32px", xl="36px"
                            ),
                            line_height="1.1",
                        ),
                        rx.text(
                            "Browse our selection of fresh, high-quality fruits.",
                            size="3",
                            color="rgba(255, 255, 255, 0.85)",
                            font_size=rx.breakpoints(
                                initial="11px", sm="12px", md="13px", lg="15px"
                            ),
                        ),
                        spacing=rx.breakpoints(initial="1", md="2"),
                    ),
                    rx.spacer(),
                    rx.link(
                        rx.button(
                            rx.icon(
                                "shopping-basket",
                                size=18,
                                width=rx.breakpoints(initial="14px", sm="15px", md="16px", lg="18px"),
                                height=rx.breakpoints(initial="14px", sm="15px", md="16px", lg="18px"),
                            ),
                            f"MY BASKET ({AppState.cart_count})",
                            size="3",
                            bg="white",
                            color="#7c3aed",
                            weight="bold",
                            letter_spacing="0.06em",
                            border_radius=rx.breakpoints(initial="8px", md="10px"),
                            _hover={"bg": "#ede9fe"},
                            cursor="pointer",
                            font_size=rx.breakpoints(
                                initial="11px", sm="12px", md="13px", lg="14px"
                            ),
                            height=rx.breakpoints(
                                initial="34px", sm="36px", md="40px", lg="42px"
                            ),
                            padding_x=rx.breakpoints(initial="0.75em", md="1em"),
                        ),
                        href="/cart",
                        underline="none",
                    ),
                    align="center",
                    width="100%",
                    flex_wrap="wrap",
                    spacing=rx.breakpoints(initial="3", md="4"),
                ),
                width="100%",
                padding=rx.breakpoints(
                    initial="1em",
                    sm="1.25em",
                    md="1.5em",
                    lg="1.75em 2em",
                    xl="2.25em 2.5em",
                ),
                border_radius=rx.breakpoints(initial="14px", md="18px"),
                bg="linear-gradient(120deg, #1e1b4b 0%, #4c1d95 50%, #7c3aed 100%)",
                border="1px solid rgba(139, 92, 246, 0.5)",
                box_shadow="0 20px 50px -20px rgba(139, 92, 246, 0.6)",
            ),

            # ── Search + Count ──
            rx.hstack(
                rx.input(
                    rx.input.slot(
                        rx.icon(
                            "search",
                            size=16,
                            width=rx.breakpoints(initial="13px", md="15px", lg="16px"),
                            height=rx.breakpoints(initial="13px", md="15px", lg="16px"),
                        )
                    ),
                    placeholder="Search for fruits...",
                    value=AppState.store_search,
                    on_change=AppState.set_store_search,
                    size="3",
                    width=rx.breakpoints(initial="100%", sm="280px", md="340px", lg="380px"),
                    font_size=rx.breakpoints(initial="12px", md="13px", lg="14px"),
                    height=rx.breakpoints(initial="36px", md="40px", lg="44px"),
                ),
                rx.spacer(display=rx.breakpoints(initial="none", sm="flex")),
                rx.badge(
                    f"{AppState.store_products_with_stats.length()} ITEMS AVAILABLE",
                    color_scheme="violet",
                    variant="solid",
                    size="2",
                    radius="full",
                    font_size=rx.breakpoints(initial="10px", md="11px", lg="12px"),
                ),
                width="100%",
                align="center",
                flex_wrap="wrap",
                spacing=rx.breakpoints(initial="2", md="3"),
            ),

            # ── Product Grid / Empty State ──
            rx.cond(
                AppState.store_products_with_stats.length() > 0,
                rx.grid(
                    rx.foreach(AppState.store_products_with_stats, loot_card),
                    columns=rx.breakpoints(
                        initial="repeat(1, minmax(0, 1fr))",
                        sm="repeat(2, minmax(0, 1fr))",
                        md="repeat(2, minmax(0, 1fr))",
                        lg="repeat(3, minmax(0, 1fr))",
                        xl="repeat(3, minmax(0, 1fr))",
                    ),
                    spacing=rx.breakpoints(initial="3", sm="4", md="4", lg="4"),
                    width="100%",
                    max_width="1440px",
                    margin_x="auto",
                ),
                rx.center(
                    rx.vstack(
                        rx.icon(
                            "package-x",
                            color="#71717a",
                            size=42,
                            width=rx.breakpoints(initial="30px", sm="36px", md="40px", lg="42px"),
                            height=rx.breakpoints(initial="30px", sm="36px", md="40px", lg="42px"),
                        ),
                        rx.heading(
                            "NO PRODUCTS FOUND",
                            size="5",
                            weight="bold",
                            color="#a1a1aa",
                            font_size=rx.breakpoints(initial="16px", md="18px", lg="20px"),
                        ),
                        rx.text(
                            "Try adjusting your search.",
                            size="2",
                            color="#71717a",
                            font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                        ),
                        align="center",
                        spacing="2",
                    ),
                    width="100%",
                    padding_y=rx.breakpoints(initial="3em", md="4em", lg="5em"),
                    bg="rgba(24, 24, 27, 0.7)",
                    border_radius=rx.breakpoints(initial="12px", md="14px"),
                    border="1px dashed rgba(139, 92, 246, 0.3)",
                ),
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

        add_to_cart_dialog(),

        # ── Cart Alert Dialog ──
        rx.dialog.root(
            rx.dialog.content(
                rx.vstack(
                    rx.cond(
                        AppState.cart_alert_status == "success",
                        rx.vstack(
                            rx.center(
                                rx.icon(
                                    "circle-check",
                                    color="#4ade80",
                                    size=40,
                                    width=rx.breakpoints(initial="28px", sm="34px", md="40px"),
                                    height=rx.breakpoints(initial="28px", sm="34px", md="40px"),
                                ),
                                bg="rgba(74, 222, 128, 0.15)",
                                border_radius="full",
                                padding=rx.breakpoints(initial="0.65em", md="0.85em", lg="1em"),
                                margin_y=rx.breakpoints(initial="0.25em", md="0.5em"),
                                box_shadow="0 0 20px rgba(74, 222, 128, 0.4)",
                            ),
                            rx.heading(
                                "Success!",
                                size="5",
                                weight="bold",
                                color="white",
                                font_size=rx.breakpoints(initial="16px", md="18px", lg="20px"),
                            ),
                            rx.text(
                                AppState.cart_alert_message,
                                size="2",
                                color="#a1a1aa",
                                text_align="center",
                                font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                            ),
                            align="center",
                            spacing=rx.breakpoints(initial="2", md="3"),
                        ),
                    ),
                    rx.cond(
                        AppState.cart_alert_status == "error",
                        rx.vstack(
                            rx.center(
                                rx.icon(
                                    "triangle-alert",
                                    color="#f87171",
                                    size=40,
                                    width=rx.breakpoints(initial="28px", sm="34px", md="40px"),
                                    height=rx.breakpoints(initial="28px", sm="34px", md="40px"),
                                ),
                                bg="rgba(248, 113, 113, 0.15)",
                                border_radius="full",
                                padding=rx.breakpoints(initial="0.65em", md="0.85em", lg="1em"),
                                margin_y=rx.breakpoints(initial="0.25em", md="0.5em"),
                                box_shadow="0 0 20px rgba(248, 113, 113, 0.4)",
                            ),
                            rx.heading(
                                "Oops!",
                                size="5",
                                weight="bold",
                                color="white",
                                font_size=rx.breakpoints(initial="16px", md="18px", lg="20px"),
                            ),
                            rx.text(
                                AppState.cart_alert_message,
                                size="2",
                                color="#a1a1aa",
                                text_align="center",
                                font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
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
                padding=rx.breakpoints(initial="1.25em", sm="1.5em", md="1.8em", lg="2em"),
                max_width="min(90vw, 320px)",
                width="100%",
            ),
            open=AppState.cart_alert_status != "",
        ),

        min_height="100vh",
    )