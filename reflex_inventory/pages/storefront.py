import reflex as rx
from ..state import AppState
from ..components.navbar import navbar
from ..models import Product
from .admin_inventory import stock_badge


def product_card(product: Product) -> rx.Component:
    return rx.box(
        rx.vstack(
            # --- Product Visual Thumbnail Area ---
            rx.box(
                rx.center(
                    rx.icon("package", size=44, color="var(--indigo-9)", opacity="0.75"),
                    height="150px",
                    width="100%",
                    bg="linear-gradient(135deg, var(--indigo-2) 0%, var(--slate-3) 100%)",
                    border_top_left_radius="12px",
                    border_top_right_radius="12px",
                ),
                rx.box(
                    stock_badge(product.status_tag),
                    position="absolute",
                    top="10px",
                    right="10px",
                ),
                position="relative",
                width="100%",
            ),
            # --- Product Details ---
            rx.vstack(
                rx.vstack(
                    rx.heading(product.name, size="4", weight="bold", trim="normal"),
                    rx.text(
                        product.description,
                        size="2",
                        color="var(--gray-10)",
                        min_height="38px",
                        line_height="1.4",
                    ),
                    spacing="1",
                    width="100%",
                ),
                rx.divider(margin_y="0.25em"),
                rx.hstack(
                    rx.vstack(
                        rx.text("Price", size="1", color="var(--gray-9)"),
                        rx.text(f"${product.price:.2f}", weight="bold", size="5", color="var(--gray-12)"),
                        spacing="0",
                    ),
                    rx.spacer(),
                    rx.badge(
                        rx.cond(product.stock > 0, f"{product.stock} available", "Out of stock"),
                        color_scheme=rx.cond(product.stock > 5, "green", rx.cond(product.stock > 0, "orange", "red")),
                        variant="soft",
                        size="1",
                    ),
                    width="100%",
                    align="end",
                ),
                rx.button(
                    rx.icon("shopping-cart", size=16),
                    rx.cond(product.stock > 0, "Add to Cart", "Out of Stock"),
                    on_click=lambda: AppState.add_to_cart(product.id),
                    disabled=product.stock <= 0,
                    width="100%",
                    size="3",
                    margin_top="0.5em",
                    cursor="pointer",
                ),
                padding="1.15em",
                spacing="3",
                width="100%",
            ),
            spacing="0",
            width="100%",
        ),
        bg="white",
        border="1px solid var(--gray-4)",
        border_radius="12px",
        overflow="hidden",
        box_shadow="0 2px 8px rgba(0, 0, 0, 0.04)",
        transition="all 0.2s ease",
        _hover={
            "transform": "translateY(-4px)",
            "box_shadow": "0 12px 24px -8px rgba(0, 0, 0, 0.12)",
            "border_color": "var(--indigo-6)",
        },
    )


def storefront_page() -> rx.Component:
    return rx.box(
        navbar("store"),
        rx.vstack(
            # --- Hero Store Banner ---
            rx.box(
                rx.hstack(
                    rx.vstack(
                        rx.badge("LIVE INVENTORY", color_scheme="indigo", variant="solid", size="1"),
                        rx.heading("Welcome to StockFlow Store", size="7", weight="bold", color="white"),
                        rx.text(
                            "Browse real-time available products. Every checkout updates inventory instantly.",
                            size="3",
                            color="rgba(255, 255, 255, 0.85)",
                        ),
                        spacing="2",
                    ),
                    rx.spacer(),
                    rx.link(
                        rx.button(
                            rx.icon("shopping-bag", size=18),
                            f"View Cart ({AppState.cart_count})",
                            size="3",
                            bg="white",
                            color="var(--indigo-11)",
                            _hover={"bg": "var(--gray-2)"},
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
                border_radius="16px",
                bg="linear-gradient(120deg, #312e81 0%, #4f46e5 60%, #6366f1 100%)",
                box_shadow="0 10px 25px -5px rgba(79, 70, 229, 0.25)",
            ),
            # --- Search & Filter Toolbar ---
            rx.hstack(
                rx.input(
                    rx.input.slot(rx.icon("search", size=16)),
                    placeholder="Search products by name or category...",
                    value=AppState.store_search,
                    on_change=AppState.set_store_search,
                    size="3",
                    width=rx.breakpoints(initial="100%", sm="360px"),
                    bg="white",
                ),
                rx.spacer(),
                rx.text(
                    f"Showing {AppState.filtered_store_products.length()} active products",
                    size="2",
                    color="var(--gray-10)",
                    weight="medium",
                ),
                width="100%",
                align="center",
                wrap="wrap",
                spacing="3",
            ),
            # --- Product Grid or Empty State ---
            rx.cond(
                AppState.filtered_store_products.length() > 0,
                rx.grid(
                    rx.foreach(AppState.filtered_store_products, product_card),
                    columns=rx.breakpoints(initial="1", sm="2", md="3", lg="4"),
                    spacing="5",
                    width="100%",
                ),
                rx.center(
                    rx.vstack(
                        rx.icon("package-open", size=42, color="var(--gray-8)"),
                        rx.heading("No products found", size="4", color="var(--gray-11)"),
                        rx.text("Try a different search term or check back later.", size="2", color="var(--gray-9)"),
                        align="center",
                        spacing="2",
                    ),
                    width="100%",
                    padding_y="5em",
                    bg="white",
                    border_radius="12px",
                    border="1px dashed var(--gray-6)",
                ),
            ),
            max_width="1360px",
            margin="0 auto",
            padding="2em",
            spacing="6",
            width="100%",
        ),
        min_height="100vh",
        bg="var(--gray-2)",
    )