import reflex as rx
from ..state import AppState
from ..components.navbar import navbar
from ..models import Product
from .admin_inventory import stock_badge

def loot_card(product: Product) -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.box(
                rx.center(
                    rx.icon("apple", size=48, color="#c4b5fd", opacity="0.85"),
                    height="150px",
                    width="100%",
                    bg="radial-gradient(circle at 50% 40%, rgba(139, 92, 246, 0.28) 0%, rgba(24, 24, 27, 0.9) 70%)",
                ),
                rx.box(stock_badge(product.status_tag), position="absolute", top="10px", right="10px"),
                position="relative",
                width="100%",
            ),
            rx.vstack(
                rx.heading(product.name, size="4", weight="bold", color="#fafafa", trim="normal"),
                rx.text(product.description, size="2", color="#a1a1aa", min_height="38px", line_height="1.4"),
                rx.box(height="1px", width="100%", bg="rgba(139, 92, 246, 0.2)"),
                rx.hstack(
                    rx.vstack(
                        rx.text("PRICE", size="1", color="#71717a", weight="bold", letter_spacing="0.1em"),
                        rx.text(f"${product.price:.2f}", weight="bold", size="5", color="#fafafa", font_family="'JetBrains Mono', monospace"),
                        spacing="0",
                    ),
                    rx.spacer(),
                    rx.badge(
                        rx.cond(product.stock > 0, f"{product.stock} IN STOCK", "OUT OF STOCK"),
                        color_scheme=rx.cond(product.stock > 5, "green", rx.cond(product.stock > 0, "orange", "red")),
                        variant="solid",
                        size="1",
                        radius="full",
                    ),
                    width="100%",
                    align="end",
                ),
                rx.button(
                    rx.icon("shopping-basket", size=16),
                    rx.cond(product.stock > 0, "ADD TO BASKET", "SOLD OUT"),
                    on_click=lambda: AppState.add_to_cart(product.id),
                    disabled=product.stock <= 0,
                    width="100%",
                    size="3",
                    margin_top="0.5em",
                    cursor="pointer",
                    bg=rx.cond(product.stock > 0, "linear-gradient(135deg, #8b5cf6, #7c3aed)", "rgba(63, 63, 70, 0.6)"),
                    color="white",
                    weight="bold",
                    letter_spacing="0.08em",
                    border_radius="10px",
                    box_shadow=rx.cond(product.stock > 0, "0 0 20px rgba(139, 92, 246, 0.4)", "none"),
                ),
                padding="1.15em",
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


def storefront_page() -> rx.Component:
    return rx.box(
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
                    f"{AppState.filtered_store_products.length()} ITEMS AVAILABLE",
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
                AppState.filtered_store_products.length() > 0,
                rx.grid(
                    rx.foreach(AppState.filtered_store_products, loot_card),
                    columns=rx.breakpoints(initial="1", sm="2", md="3", lg="4"),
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
            padding_x="4em",
            margin="0 auto",
            padding_y="2em",
            spacing="6",
            width="100%",
        ),
        
        # --- NEW: CART SWEET ALERT OVERLAY ---
        # Moved above min_height to fix SyntaxError
        rx.dialog.root(
            rx.dialog.content(
                rx.vstack(
                    # Success State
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
                    # Error State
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
        
        min_height="100vh", # <--- Now placed safely at the end
    )