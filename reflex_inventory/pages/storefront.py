import reflex as rx
from ..state import AppState
from ..components.navbar import navbar
from ..models import Product
from .admin_inventory import stock_badge
from typing import Dict, Any

def loot_card(item: Dict[str, Any]) -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.box(
                rx.center(
                    rx.cond(
                        item["image_url"] != "",
                        rx.image(src=rx.get_upload_url(item["image_url"].to(str)), height="210px", width="100%", object_fit="cover"),
                        rx.icon("apple", size=64, color="#c4b5fd", opacity="0.85")
                    ),
                    height="210px",
                    width="100%",
                    bg="radial-gradient(circle at 50% 40%, rgba(139, 92, 246, 0.28) 0%, rgba(24, 24, 27, 0.9) 70%)",
                ),
                rx.box(stock_badge(item["status_tag"]), position="absolute", top="10px", right="10px"),
                position="relative",
                width="100%",
            ),
            rx.vstack(
                rx.heading(item["name"], size="6", font_size="22px", weight="bold", color="#fafafa", trim="normal"),
                rx.text(item["description"], size="3", font_size="14px", color="#a1a1aa", min_height="60px", line_height="1.5"),
                
                # ═══ Ratings and Sold Count ═══
                rx.hstack(
                    rx.hstack(
                        rx.foreach(
                            range(5),
                            lambda i: rx.icon(
                                "star",
                                size=16,
                                fill=rx.cond(i < item["avg_rating"].to(float), "currentColor", "none"),
                                color=rx.cond(i < item["avg_rating"].to(float), "#f59e0b", "#3f3f46"),
                            )
                        ),
                        spacing="1",
                    ),
                    rx.text(item["avg_rating"].to_string() + " (" + item["review_count"].to_string() + ")", size="2", font_size="14px", color="#a1a1aa", weight="medium"),
                    rx.spacer(),
                    rx.text(item["total_sold"].to_string() + " sold", size="2", font_size="14px", color="#4ade80", weight="bold"),
                    width="100%",
                    align="center",
                    padding_y="0.2em",
                ),
                
                rx.box(height="1px", width="100%", bg="rgba(139, 92, 246, 0.2)"),
                rx.hstack(
                    rx.vstack(
                        rx.text("PRICE / KG", size="2", font_size="12px", color="#71717a", weight="bold", letter_spacing="0.08em"),
                        rx.text("₱" + item["price"].to_string() + "/kg", weight="bold", size="7", font_size="26px", color="#fafafa", font_family="'JetBrains Mono', monospace"),
                        spacing="1",
                    ),
                    rx.spacer(),
                    rx.badge(
                        rx.cond(
                            item["stock"].to(float) > 0, 
                            item["stock"].to_string() + " kg LEFT", 
                            "OUT OF STOCK"
                        ),
                        color_scheme=rx.cond(item["stock"].to(int) > 5, "green", rx.cond(item["stock"].to(int) > 0, "orange", "gray")),
                        variant="solid",
                        size="2",
                        font_size="13px",
                        radius="full",
                    ),
                    width="100%",
                    align="end",
                ),
                rx.button(
                    rx.icon("shopping-basket", size=20),
                    rx.cond(item["stock"].to(int) > 0, "ADD TO BASKET", "SOLD OUT"),
                    on_click=lambda: AppState.open_add_to_cart_modal(item["id"].to(int)),
                    disabled=item["stock"].to(int) <= 0,
                    width="100%",
                    size="4",
                    font_size="15px",
                    height="48px",
                    margin_top="0.6em",
                    cursor="pointer",
                    bg=rx.cond(item["stock"].to(int) > 0, "linear-gradient(135deg, #8b5cf6, #7c3aed)", "rgba(63, 63, 70, 0.6)"),
                    color="white",
                    weight="bold",
                    letter_spacing="0.06em",
                    border_radius="10px",
                    box_shadow=rx.cond(item["stock"].to(int) > 0, "0 0 20px rgba(139, 92, 246, 0.4)", "none"),
                ),
                padding="1.5em",
                spacing="3",
                width="100%",
            ),
            spacing="0",
            width="100%",
        ),
        bg="rgba(24, 24, 27, 0.7)",
        border="1px solid rgba(139, 92, 246, 0.2)",
        border_radius="14px",
        overflow="hidden",
        transition="all 0.22s ease",
        _hover={
            "transform": "translateY(-4px)",
            "border_color": "rgba(139, 92, 246, 0.7)",
            "box_shadow": "0 14px 32px -10px rgba(139, 92, 246, 0.45)",
        },
    )

# ... (add_to_cart_dialog remains the same)

def add_to_cart_dialog() -> rx.Component:
    return rx.dialog.root(
        rx.dialog.content(
            rx.vstack(
                rx.hstack(
                    rx.text("Add to Basket", size="4", weight="bold", color="#fafafa"),
                    rx.spacer(),
                    rx.icon(
                        "x", 
                        size=20, 
                        color="#a1a1aa", 
                        cursor="pointer", 
                        on_click=AppState.close_add_to_cart_modal,
                        _hover={"color": "#fafafa"}
                    ),
                    width="100%",
                    align="center",
                    padding_bottom="1em",
                    border_bottom="1px solid rgba(139, 92, 246, 0.2)",
                ),
                rx.hstack(
                    rx.center(
                        rx.cond(
                            AppState.selected_product_image_url != "",
                            rx.image(src=rx.get_upload_url(AppState.selected_product_image_url), width="100px", height="100px", border_radius="10px", object_fit="cover"),
                            rx.icon("apple", size=40, color="#c4b5fd"),
                        ),
                        width="100px",
                        height="100px",
                        bg="radial-gradient(circle, rgba(139, 92, 246, 0.2), rgba(24, 24, 27, 0.9))",
                        border_radius="10px",
                        border="1px solid rgba(139, 92, 246, 0.3)",
                        flex_shrink="0",
                    ),
                    rx.vstack(
                        rx.text(f"₱{AppState.selected_product_price:.2f} / kg", weight="bold", size="6", color="#f87171"),
                        rx.text(f"Stock: {AppState.selected_product_stock} kg left", size="2", color="#a1a1aa"),
                        rx.text(AppState.selected_product_name, size="2", color="#fafafa", weight="medium"),
                        spacing="1",
                        align="start",
                    ),
                    spacing="4",
                    width="100%",
                    padding_y="1em",
                ),
                rx.hstack(
                    rx.icon("truck", size=18, color="#4ade80"),
                    rx.text("Estimated Delivery: 3 - 5 Days", size="2", color="#fafafa"),
                    spacing="2",
                    align="center",
                    width="100%",
                    padding_y="1em",
                    border_top="1px solid rgba(139, 92, 246, 0.1)",
                    border_bottom="1px solid rgba(139, 92, 246, 0.1)",
                ),
                rx.hstack(
                    rx.text("Weight (kg)", size="3", color="#fafafa"),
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
                        ),
                        rx.text(
                            AppState.temp_quantity, 
                            size="3", 
                            weight="bold", 
                            color="#fafafa", 
                            width="40px", 
                            text_align="center"
                        ),
                        rx.button(
                            "+",
                            variant="outline",
                            color_scheme="gray",
                            size="1",
                            on_click=AppState.inc_temp_qty,
                            disabled=AppState.temp_quantity >= AppState.selected_product_stock,
                            cursor=rx.cond(AppState.temp_quantity >= AppState.selected_product_stock, "not-allowed", "pointer"),
                        ),
                        spacing="2",
                        align="center",
                        bg="rgba(0,0,0,0.2)",
                        padding="0.5em",
                        border_radius="10px",
                        border="1px solid rgba(139, 92, 246, 0.2)",
                    ),
                    width="100%",
                    align="center",
                    padding_y="1.5em",
                ),
                rx.button(
                    "Add to Cart",
                    on_click=AppState.confirm_add_to_cart,
                    width="100%",
                    size="3",
                    bg="#f87171",
                    color="white",
                    weight="bold",
                    border_radius="10px",
                    _hover={"bg": "#ef4444"},
                    cursor="pointer",
                ),
                spacing="0",
                width="100%",
            ),
            max_width="420px",
            bg="rgba(24, 24, 27, 0.98)",
            border="1px solid rgba(139, 92, 246, 0.35)",
            border_radius="16px",
            padding="1.5em",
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
            rx.box(
                rx.hstack(
                    rx.vstack(
                        rx.hstack(
                            rx.badge("● IN SEASON", color_scheme="green", variant="solid", size="1", radius="full"),
                            rx.badge("FRESH", color_scheme="violet", variant="solid", size="1", radius="full"),
                            spacing="2",
                        ),
                        rx.heading("FRESH FRUITS", size="8", weight="bold", color="white", letter_spacing="0.02em"),
                        rx.text(
                            "Browse our selection of fresh, high-quality fruits.",
                            size="3",
                            color="rgba(255, 255, 255, 0.85)",
                        ),
                        spacing="2",
                    ),
                    rx.spacer(),
                    rx.link(
                        rx.button(
                            rx.icon("shopping-basket", size=18),
                            f"MY BASKET ({AppState.cart_count})",
                            size="3",
                            bg="white",
                            color="#7c3aed",
                            weight="bold",
                            letter_spacing="0.06em",
                            border_radius="10px",
                            _hover={"bg": "#ede9fe"},
                            cursor="pointer",
                        ),
                        href="/cart",
                        underline="none",
                    ),
                    align="center",
                    width="100%",
                    wrap="wrap",
                    spacing="4",
                ),
                width="100%",
                padding="2.25em 2.5em",
                border_radius="18px",
                bg="linear-gradient(120deg, #1e1b4b 0%, #4c1d95 50%, #7c3aed 100%)",
                border="1px solid rgba(139, 92, 246, 0.5)",
                box_shadow="0 20px 50px -20px rgba(139, 92, 246, 0.6)",
            ),
            rx.hstack(
                rx.input(
                    rx.input.slot(rx.icon("search", size=16)),
                    placeholder="Search for fruits...",
                    value=AppState.store_search,
                    on_change=AppState.set_store_search,
                    size="3",
                    width=rx.breakpoints(initial="100%", sm="360px"),
                ),
                rx.spacer(),
                rx.badge(
                    f"{AppState.store_products_with_stats.length()} ITEMS AVAILABLE",
                    color_scheme="violet",
                    variant="solid",
                    size="2",
                    radius="full",
                ),
                width="100%",
                align="center",
                wrap="wrap",
                spacing="3",
            ),
            rx.cond(
                AppState.store_products_with_stats.length() > 0,
                rx.grid(
                    rx.foreach(AppState.store_products_with_stats, loot_card),
                    columns="repeat(auto-fill, minmax(300px, 1fr))",
                    spacing="5",
                    width="100%",
                ),
                rx.center(
                    rx.vstack(
                        rx.icon("package-x", size=42, color="#71717a"),
                        rx.heading("NO PRODUCTS FOUND", size="5", weight="bold", color="#a1a1aa"),
                        rx.text("Try adjusting your search.", size="2", color="#71717a"),
                        align="center",
                        spacing="2",
                    ),
                    width="100%",
                    padding_y="5em",
                    bg="rgba(24, 24, 27, 0.7)",
                    border_radius="14px",
                    border="1px dashed rgba(139, 92, 246, 0.3)",
                ),
            ),
            max_width="100%",
            padding_x=rx.breakpoints(initial="1em", md="4em"),
            margin_left=rx.breakpoints(
                initial="0",
                md=rx.cond(
                    AppState.role != "admin",
                    rx.cond(AppState.is_sidebar_open, "18rem", "5rem"),
                    "0",
                ),
            ),
            margin_right="0",
            margin_top="0",
            margin_bottom="0",
            padding_y="2em",
            spacing="6",
            width=rx.breakpoints(
                initial="100%",
                md=rx.cond(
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

        rx.dialog.root(
            rx.dialog.content(
                rx.vstack(
                    rx.cond(
                        AppState.cart_alert_status == "success",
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
                            rx.text(AppState.cart_alert_message, size="2", color="#a1a1aa", text_align="center"),
                            align="center",
                            spacing="3",
                        ),
                    ),
                    rx.cond(
                        AppState.cart_alert_status == "error",
                        rx.vstack(
                            rx.center(
                                rx.icon("triangle-alert", size=40, color="#f87171"),
                                bg="rgba(248, 113, 113, 0.15)",
                                border_radius="full",
                                padding="1em",
                                margin_y="0.5em",
                                box_shadow="0 0 20px rgba(248, 113, 113, 0.4)",
                            ),
                            rx.heading("Oops!", size="5", weight="bold", color="white"),
                            rx.text(AppState.cart_alert_message, size="2", color="#a1a1aa", text_align="center"),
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
            open=AppState.cart_alert_status != "",
        ),
        
        min_height="100vh", 
    )