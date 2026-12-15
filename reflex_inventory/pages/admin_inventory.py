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


def stock_badge(tag: str) -> rx.Component:
    fs = rx.breakpoints(initial="8px", sm="9px", md="9px", lg="10px")
    return rx.match(
        tag,
        ("Out of Stock", rx.badge("NO STOCK", color_scheme="gray", variant="solid", size="1", radius="full", font_size=fs)),
        ("Low Stock", rx.badge("LOW STOCK", color_scheme="red", variant="solid", size="1", radius="full", font_size=fs)),
        ("Overstock", rx.badge("HIGH STOCK", color_scheme="blue", variant="solid", size="1", radius="full", font_size=fs)),
        rx.badge("NORMAL", color_scheme="green", variant="solid", size="1", radius="full", font_size=fs),
    )


# ═══ MOBILE CARD VIEW (phones only) ═══
def product_card(product) -> rx.Component:
    return rx.box(
        rx.vstack(
            # Top: image + name/description + status badge
            rx.hstack(
                rx.cond(
                    product["image_url"].to(str) != "",
                    rx.image(
                        src=rx.get_upload_url(product["image_url"].to(str)),
                        width="44px",
                        height="44px",
                        border_radius="8px",
                        object_fit="cover",
                        flex_shrink="0",
                    ),
                    rx.icon("apple", color="#a78bfa", size=22, width="22px", height="22px"),
                ),
                rx.vstack(
                    rx.hstack(
                        rx.text(
                            product["name"].to(str),
                            weight="bold",
                            size="3",
                            color="#fafafa",
                            font_size="14px",
                            white_space="normal",
                        ),
                        rx.cond(
                            product["is_archived"].to(bool),
                            rx.badge("ARCHIVED", color_scheme="gray", variant="surface", size="1", radius="full", font_size="8px"),
                            rx.badge("ACTIVE", color_scheme="violet", variant="solid", size="1", radius="full", font_size="8px"),
                        ),
                        spacing="2",
                        align="center",
                        flex_wrap="wrap",
                        width="100%",
                    ),
                    rx.text(
                        product["description"].to(str),
                        size="1",
                        color="#71717a",
                        font_size="11px",
                        white_space="normal",
                        line_height="1.35",
                    ),
                    spacing="1",
                    align="start",
                    min_width="0",
                    width="100%",
                ),
                spacing="3",
                align="start",
                width="100%",
            ),
            rx.box(height="1px", width="100%", bg="rgba(139, 92, 246, 0.15)"),
            # Price + Stock
            rx.grid(
                rx.vstack(
                    rx.text("PRICE", size="1", color="#71717a", weight="bold", font_size="9px"),
                    rx.text(
                        f"₱{product['price'].to(float):.2f} / kg",
                        weight="bold",
                        color="#fafafa",
                        font_family="'JetBrains Mono', monospace",
                        font_size="13px",
                        white_space="normal",
                    ),
                    spacing="0",
                    align="start",
                ),
                rx.vstack(
                    rx.text("STOCK", size="1", color="#71717a", weight="bold", font_size="9px"),
                    rx.text(
                        product["stock"].to(float).to_string() + " kg",
                        weight="bold",
                        color=rx.cond(
                            product["stock"].to(float) <= 0,
                            "#a1a1aa",
                            rx.cond(product["stock"].to(float) <= 5, "#f87171", "#fafafa"),
                        ),
                        font_family="'JetBrains Mono', monospace",
                        font_size="13px",
                    ),
                    spacing="0",
                    align="start",
                ),
                columns="2",
                spacing="3",
                width="100%",
            ),
            # Auto stock tag (read-only)
            rx.hstack(
                rx.text("Tag:", size="1", color="#a1a1aa", weight="bold", font_size="10px", flex_shrink="0"),
                stock_badge(product["status_tag"].to(str)),
                spacing="2",
                align="center",
                width="auto",
            ),
            # Actions
            rx.hstack(
                rx.button(
                    rx.icon("pencil", size=12, width="12px", height="12px"),
                    rx.text("Edit", font_size="11px"),
                    size="1",
                    variant="soft",
                    color_scheme="violet",
                    on_click=lambda: AppState.open_edit_modal(product["id"].to(int)),
                    cursor="pointer",
                    flex="1",
                    height="30px",
                ),
                rx.button(
                    rx.cond(product["is_archived"].to(bool), "RESTORE", "ARCHIVE"),
                    size="1",
                    color_scheme=rx.cond(product["is_archived"].to(bool), "green", "orange"),
                    variant="soft",
                    on_click=lambda: AppState.toggle_archive(product["id"].to(int)),
                    cursor="pointer",
                    weight="bold",
                    font_size="10px",
                    flex="1",
                    height="30px",
                ),
                rx.button(
                    rx.icon("trash-2", size=12, width="12px", height="12px"),
                    size="1",
                    color_scheme="red",
                    variant="ghost",
                    on_click=lambda: AppState.prompt_delete(
                        product["id"].to(int),
                        product["name"].to(str),
                    ),
                    cursor="pointer",
                    height="30px",
                    padding_x="0.6em",
                ),
                spacing="2",
                width="100%",
            ),
            spacing="3",
            width="100%",
        ),
        padding="1em",
        bg="rgba(24, 24, 27, 0.75)",
        border="1px solid rgba(139, 92, 246, 0.25)",
        border_radius="12px",
        width="100%",
    )


def product_row(product) -> rx.Component:
    return rx.table.row(
        rx.table.cell(
            rx.hstack(
                rx.cond(
                    product["image_url"].to(str) != "",
                    rx.image(
                        src=rx.get_upload_url(product["image_url"].to(str)),
                        width=rx.breakpoints(initial="32px", sm="36px", md="40px", lg="40px", xl="44px"),
                        height=rx.breakpoints(initial="32px", sm="36px", md="40px", lg="40px", xl="44px"),
                        border_radius=rx.breakpoints(initial="6px", md="8px"),
                        object_fit="cover",
                        flex_shrink="0",
                    ),
                    rx.icon("apple", color="#a78bfa", size=20,
                            width=rx.breakpoints(initial="16px", sm="18px", md="20px"),
                            height=rx.breakpoints(initial="16px", sm="18px", md="20px")),
                ),
                rx.vstack(
                    rx.text(product["name"].to(str), weight="bold", size="2", color="#fafafa",
                            font_size=rx.breakpoints(initial="12px", sm="12px", md="13px", lg="13px", xl="14px")),
                    rx.text(product["description"].to(str), size="1", color="#71717a",
                            font_size=rx.breakpoints(initial="10px", sm="10px", md="10px", lg="11px")),
                    spacing="0",
                    min_width="0",
                ),
                spacing=rx.breakpoints(initial="2", md="3"),
                align="center",
            )
        ),
        rx.table.cell(
            rx.text(
                f"₱{product['price'].to(float):.2f} / kg",
                weight="bold",
                color="#fafafa",
                font_family="'JetBrains Mono', monospace",
                font_size=rx.breakpoints(initial="11px", sm="12px", md="12px", lg="13px"),
                white_space="nowrap",
            )
        ),
        rx.table.cell(
            rx.text(
                product["stock"].to(float).to_string() + " kg",
                weight="bold",
                color=rx.cond(
                    product["stock"].to(float) <= 0,
                    "#a1a1aa",
                    rx.cond(product["stock"].to(float) <= 5, "#f87171", "#fafafa"),
                ),
                font_family="'JetBrains Mono', monospace",
                font_size=rx.breakpoints(initial="11px", sm="12px", md="12px", lg="13px"),
                white_space="nowrap",
            )
        ),
        rx.table.cell(
            stock_badge(product["status_tag"].to(str)),
        ),
        rx.table.cell(
            rx.cond(
                product["is_archived"].to(bool),
                rx.badge("ARCHIVED", color_scheme="gray", variant="surface", size="1", radius="full",
                         font_size=rx.breakpoints(initial="8px", md="9px")),
                rx.badge("ACTIVE", color_scheme="violet", variant="solid", size="1", radius="full",
                         font_size=rx.breakpoints(initial="8px", md="9px")),
            )
        ),
        rx.table.cell(
            rx.hstack(
                rx.button(
                    rx.icon("pencil", size=13,
                            width=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                            height=rx.breakpoints(initial="11px", md="12px", lg="13px")),
                    size="1",
                    variant="soft",
                    color_scheme="violet",
                    on_click=lambda: AppState.open_edit_modal(product["id"].to(int)),
                    cursor="pointer",
                    height=rx.breakpoints(initial="26px", md="28px"),
                    padding_x=rx.breakpoints(initial="0.4em", md="0.55em"),
                ),
                rx.button(
                    rx.cond(product["is_archived"].to(bool), "RESTORE", "ARCHIVE"),
                    size="1",
                    color_scheme=rx.cond(product["is_archived"].to(bool), "green", "orange"),
                    variant="soft",
                    on_click=lambda: AppState.toggle_archive(product["id"].to(int)),
                    cursor="pointer",
                    weight="bold",
                    font_size=rx.breakpoints(initial="9px", md="10px", lg="11px"),
                    height=rx.breakpoints(initial="26px", md="28px"),
                    padding_x=rx.breakpoints(initial="0.5em", md="0.65em"),
                ),
                rx.button(
                    rx.icon("trash-2", size=13,
                            width=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                            height=rx.breakpoints(initial="11px", md="12px", lg="13px")),
                    size="1",
                    color_scheme="red",
                    variant="ghost",
                    on_click=lambda: AppState.prompt_delete(
                        product["id"].to(int),
                        product["name"].to(str),
                    ),
                    cursor="pointer",
                    height=rx.breakpoints(initial="26px", md="28px"),
                    padding_x=rx.breakpoints(initial="0.4em", md="0.55em"),
                ),
                spacing=rx.breakpoints(initial="1", md="2"),
                flex_wrap="wrap",
            )
        ),
        align="center",
    )


def admin_inventory_page() -> rx.Component:
    return rx.box(
        rx.moment(
            date="2024-01-01",
            interval=3000,
            on_change=AppState.load_data,
            style={"display": "none"},
        ),

        navbar("inventory"),
        rx.vstack(
            # ── Header ──
            rx.box(
                rx.hstack(
                    rx.vstack(
                        rx.hstack(
                            _r_icon("package", "#a78bfa", initial="16px", sm="18px", md="20px"),
                            rx.heading(
                                "FRUIT INVENTORY",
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
                            "Add, edit, and manage your fruit products.",
                            size="2",
                            color="#a1a1aa",
                            font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                        ),
                        spacing="1",
                    ),
                    rx.spacer(),
                    rx.hstack(
                        rx.button(
                            _r_icon("rotate-cw", "#a78bfa", initial="12px", md="14px", lg="15px"),
                            rx.text("Sync", font_size=rx.breakpoints(initial="11px", md="12px", lg="13px")),
                            on_click=AppState.load_data,
                            variant="outline",
                            color_scheme="violet",
                            cursor="pointer",
                            border_radius=rx.breakpoints(initial="8px", md="10px"),
                            height=rx.breakpoints(initial="32px", md="36px"),
                            padding_x=rx.breakpoints(initial="0.6em", md="0.9em"),
                        ),
                        rx.button(
                            _r_icon("plus", "#ffffff", initial="12px", md="14px", lg="15px"),
                            rx.text("ADD PRODUCT", font_size=rx.breakpoints(initial="11px", md="12px", lg="13px")),
                            on_click=AppState.open_add_product_modal,
                            cursor="pointer",
                            bg="linear-gradient(135deg, #8b5cf6, #7c3aed)",
                            color="white",
                            weight="bold",
                            border_radius=rx.breakpoints(initial="8px", md="10px"),
                            box_shadow="0 0 20px rgba(139, 92, 246, 0.4)",
                            height=rx.breakpoints(initial="32px", md="36px"),
                            padding_x=rx.breakpoints(initial="0.6em", md="0.9em"),
                        ),
                        spacing=rx.breakpoints(initial="1", md="2"),
                        flex_wrap="wrap",
                    ),
                    width="100%",
                    align=rx.breakpoints(initial="start", md="end"),
                    flex_wrap="wrap",
                    spacing="3",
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

            # ── Search + Product list card ──
            rx.box(
                rx.vstack(
                    rx.hstack(
                        rx.input(
                            rx.input.slot(_r_icon("search", "#71717a", initial="13px", md="15px", lg="16px")),
                            placeholder="Search products by name...",
                            value=AppState.admin_search,
                            on_change=AppState.set_admin_search,
                            width=rx.breakpoints(initial="100%", sm="300px", md="340px"),
                            font_size=rx.breakpoints(initial="12px", md="13px"),
                            height=rx.breakpoints(initial="34px", md="38px"),
                        ),
                        rx.spacer(display=rx.breakpoints(initial="none", sm="flex")),
                        rx.badge(
                            f"{AppState.filtered_admin_products.length()} ITEMS",
                            color_scheme="violet",
                            variant="solid",
                            size="2",
                            radius="full",
                            font_size=rx.breakpoints(initial="10px", md="11px", lg="12px"),
                        ),
                        width="100%",
                        align="center",
                        flex_wrap="wrap",
                        spacing="2",
                    ),

                    # ═══ MOBILE CARD LIST (phones only) ═══
                    rx.vstack(
                        rx.foreach(AppState.paginated_admin_products, product_card),
                        display=rx.breakpoints(initial="flex", md="none"),
                        width="100%",
                        spacing="3",
                    ),

                    # ═══ TABLET / DESKTOP TABLE (md and up) ═══
                    rx.box(
                        rx.table.root(
                            rx.table.header(
                                rx.table.row(
                                    rx.table.column_header_cell("Product"),
                                    rx.table.column_header_cell("Price"),
                                    rx.table.column_header_cell("Stock"),
                                    rx.table.column_header_cell("Tag"),
                                    rx.table.column_header_cell("Status"),
                                    rx.table.column_header_cell("Actions"),
                                )
                            ),
                            rx.table.body(rx.foreach(AppState.paginated_admin_products, product_row)),
                            width="100%",
                            min_width="720px",
                            variant="surface",
                        ),
                        display=rx.breakpoints(initial="none", md="block"),
                        width="100%",
                        overflow_x="auto",
                    ),

                    rx.hstack(
                        rx.button(
                            rx.icon("chevron-left", size=16,
                                    width=rx.breakpoints(initial="13px", md="15px", lg="16px"),
                                    height=rx.breakpoints(initial="13px", md="15px", lg="16px")),
                            rx.text("Previous", font_size=rx.breakpoints(initial="11px", md="12px", lg="13px")),
                            on_click=AppState.prev_admin_inventory_page,
                            disabled=AppState.admin_inventory_page == 1,
                            variant="soft",
                            color_scheme="violet",
                            size="2",
                            cursor=rx.cond(AppState.admin_inventory_page == 1, "not-allowed", "pointer"),
                            height=rx.breakpoints(initial="32px", md="36px"),
                            padding_x=rx.breakpoints(initial="0.6em", md="0.85em"),
                        ),
                        rx.text(
                            "Page " + AppState.admin_inventory_page.to_string() + " of " + AppState.admin_inventory_total_pages.to_string(),
                            size="2",
                            color="#a1a1aa",
                            weight="medium",
                            font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                        ),
                        rx.button(
                            rx.text("Next", font_size=rx.breakpoints(initial="11px", md="12px", lg="13px")),
                            rx.icon("chevron-right", size=16,
                                    width=rx.breakpoints(initial="13px", md="15px", lg="16px"),
                                    height=rx.breakpoints(initial="13px", md="15px", lg="16px")),
                            on_click=AppState.next_admin_inventory_page,
                            disabled=AppState.admin_inventory_page >= AppState.admin_inventory_total_pages,
                            variant="soft",
                            color_scheme="violet",
                            size="2",
                            cursor=rx.cond(AppState.admin_inventory_page >= AppState.admin_inventory_total_pages, "not-allowed", "pointer"),
                            height=rx.breakpoints(initial="32px", md="36px"),
                            padding_x=rx.breakpoints(initial="0.6em", md="0.85em"),
                        ),
                        width="100%",
                        justify="between",
                        align="center",
                        margin_top="1em",
                        padding_x=rx.breakpoints(initial="0", md="1em"),
                        flex_wrap="wrap",
                        spacing="2",
                    ),
                    spacing="4",
                    width="100%",
                ),
                padding=rx.breakpoints(initial="1em", sm="1.2em", md="1.4em", lg="1.5em"),
                bg="rgba(24, 24, 27, 0.7)",
                border="1px solid rgba(139, 92, 246, 0.25)",
                border_radius=rx.breakpoints(initial="12px", md="14px"),
                width="100%",
            ),

            # ═══ Available Fruits Today (Assets Gallery) ═══
            rx.vstack(
                rx.hstack(
                    _r_icon("apple", "#a78bfa", initial="16px", sm="18px", md="20px"),
                    rx.heading(
                        "Available Fruits Today",
                        size="6",
                        weight="bold",
                        color="#fafafa",
                        font_size=rx.breakpoints(initial="16px", sm="18px", md="20px", lg="22px"),
                    ),
                    spacing="2",
                    align="center",
                    margin_top=rx.breakpoints(initial="1.2em", md="2em"),
                ),
                rx.box(
                    rx.vstack(
                        rx.hstack(
                            rx.button(
                                _r_icon("plus", "#ffffff", initial="12px", md="14px", lg="16px"),
                                rx.text("ADD ITEM", font_size=rx.breakpoints(initial="11px", md="12px", lg="13px")),
                                on_click=AppState.open_add_item_modal,
                                cursor="pointer",
                                bg="linear-gradient(135deg, #8b5cf6, #7c3aed)",
                                color="white",
                                weight="bold",
                                border_radius=rx.breakpoints(initial="8px", md="10px"),
                                box_shadow="0 0 20px rgba(139, 92, 246, 0.4)",
                                height=rx.breakpoints(initial="32px", md="36px"),
                                padding_x=rx.breakpoints(initial="0.6em", md="0.9em"),
                            ),
                            justify="end",
                            width="100%",
                        ),
                        rx.grid(
                            rx.foreach(
                                AppState.paginated_gallery_items,
                                lambda item: rx.vstack(
                                    rx.image(
                                        src=rx.get_upload_url(item["image"].to(str)),
                                        width="100%",
                                        height=rx.breakpoints(initial="80px", sm="90px", md="100px", lg="110px"),
                                        object_fit="cover",
                                        border_radius=rx.breakpoints(initial="6px", md="8px"),
                                    ),
                                    rx.text(
                                        item["name"].to(str),
                                        size="2",
                                        color="#fafafa",
                                        weight="bold",
                                        text_align="center",
                                        width="100%",
                                        font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                                        white_space="nowrap",
                                        overflow="hidden",
                                        text_overflow="ellipsis",
                                    ),
                                    rx.button(
                                        rx.cond(item["is_available"].to(bool), "Available", "Not Available"),
                                        color_scheme=rx.cond(item["is_available"].to(bool), "green", "red"),
                                        variant=rx.cond(item["is_available"].to(bool), "solid", "soft"),
                                        size="1",
                                        width="100%",
                                        border_radius="6px",
                                        on_click=lambda: AppState.toggle_availability(item["name"].to(str)),
                                        cursor="pointer",
                                        font_size=rx.breakpoints(initial="9px", md="10px", lg="11px"),
                                        height=rx.breakpoints(initial="26px", md="28px"),
                                        padding_x="0.4em",
                                    ),
                                    align="center",
                                    spacing="2",
                                ),
                            ),
                            columns="repeat(auto-fill, minmax(min(100%, 100px), 1fr))",
                            spacing=rx.breakpoints(initial="2", md="3", lg="4"),
                            width="100%",
                        ),
                        rx.hstack(
                            rx.button(
                                rx.icon("chevron-left", size=16,
                                        width=rx.breakpoints(initial="13px", md="15px", lg="16px"),
                                        height=rx.breakpoints(initial="13px", md="15px", lg="16px")),
                                rx.text("Previous", font_size=rx.breakpoints(initial="11px", md="12px", lg="13px")),
                                on_click=AppState.prev_admin_gallery_page,
                                disabled=AppState.admin_gallery_page == 1,
                                variant="soft",
                                color_scheme="violet",
                                size="2",
                                cursor=rx.cond(AppState.admin_gallery_page == 1, "not-allowed", "pointer"),
                                height=rx.breakpoints(initial="32px", md="36px"),
                                padding_x=rx.breakpoints(initial="0.6em", md="0.85em"),
                            ),
                            rx.text(
                                "Page " + AppState.admin_gallery_page.to_string() + " of " + AppState.admin_gallery_total_pages.to_string(),
                                size="2",
                                color="#a1a1aa",
                                weight="medium",
                                font_size=rx.breakpoints(initial="11px", md="12px", lg="13px"),
                            ),
                            rx.button(
                                rx.text("Next", font_size=rx.breakpoints(initial="11px", md="12px", lg="13px")),
                                rx.icon("chevron-right", size=16,
                                        width=rx.breakpoints(initial="13px", md="15px", lg="16px"),
                                        height=rx.breakpoints(initial="13px", md="15px", lg="16px")),
                                on_click=AppState.next_admin_gallery_page,
                                disabled=AppState.admin_gallery_page >= AppState.admin_gallery_total_pages,
                                variant="soft",
                                color_scheme="violet",
                                size="2",
                                cursor=rx.cond(AppState.admin_gallery_page >= AppState.admin_gallery_total_pages, "not-allowed", "pointer"),
                                height=rx.breakpoints(initial="32px", md="36px"),
                                padding_x=rx.breakpoints(initial="0.6em", md="0.85em"),
                            ),
                            width="100%",
                            justify="between",
                            align="center",
                            margin_top="1em",
                            padding_x=rx.breakpoints(initial="0", md="1em"),
                            flex_wrap="wrap",
                            spacing="2",
                        ),
                        spacing="3",
                        width="100%",
                    ),
                    padding=rx.breakpoints(initial="1em", sm="1.2em", md="1.4em", lg="1.5em"),
                    bg="rgba(24, 24, 27, 0.7)",
                    border="1px solid rgba(139, 92, 246, 0.25)",
                    border_radius=rx.breakpoints(initial="12px", md="14px"),
                    width="100%",
                ),
                width="100%",
                spacing="2",
                margin_bottom=rx.breakpoints(initial="1.2em", md="2em"),
            ),

            # ═══ ADD MODAL ═══
            rx.dialog.root(
                rx.dialog.content(
                    rx.dialog.title(
                        rx.cond(AppState.add_mode == "item", "Add New Item", "Add New Product"),
                        font_size=rx.breakpoints(initial="16px", md="18px"),
                    ),
                    rx.form(
                        rx.vstack(
                            rx.box(
                                rx.input(
                                    placeholder="Product Name (e.g. Apple)",
                                    name="name",
                                    required=True,
                                    width="100%",
                                    value=AppState.add_name,
                                    on_change=AppState.set_add_name,
                                    font_size=rx.breakpoints(initial="12px", md="13px"),
                                    height=rx.breakpoints(initial="34px", md="38px"),
                                ),
                                # ═══ AVAILABILITY INDICATOR (ADD PRODUCT only) ═══
                                rx.cond(
                                    AppState.add_mode == "product",
                                    rx.box(
                                        rx.cond(
                                            AppState.add_name == "",
                                            rx.hstack(
                                                _r_icon("info", "#f59e0b", initial="13px", md="14px"),
                                                rx.text(
                                                    "Choose a fruit already in 'Available Fruits Today'. If missing, click ADD ITEM below first.",
                                                    size="1",
                                                    color="#f59e0b",
                                                    font_size=rx.breakpoints(initial="10px", md="11px"),
                                                    white_space="normal",
                                                ),
                                                spacing="2",
                                                align="center",
                                            ),
                                            rx.cond(
                                                AppState.add_name_is_available,
                                                rx.hstack(
                                                    _r_icon("circle-check", "#4ade80", initial="13px", md="14px"),
                                                    rx.text(
                                                        "Available in 'Available Fruits Today' — you can create this product.",
                                                        size="1",
                                                        color="#4ade80",
                                                        font_size=rx.breakpoints(initial="10px", md="11px"),
                                                        white_space="normal",
                                                    ),
                                                    spacing="2",
                                                    align="center",
                                                ),
                                                rx.hstack(
                                                    _r_icon("triangle-alert", "#f87171", initial="13px", md="14px"),
                                                    rx.text(
                                                        "Not in 'Available Fruits Today'. You cannot create this product yet — click ADD ITEM below first.",
                                                        size="1",
                                                        color="#f87171",
                                                        font_size=rx.breakpoints(initial="10px", md="11px"),
                                                        white_space="normal",
                                                    ),
                                                    spacing="2",
                                                    align="center",
                                                ),
                                            ),
                                        ),
                                        width="100%",
                                        padding=rx.breakpoints(initial="0.55em", md="0.7em"),
                                        margin_top="0.4em",
                                        bg=rx.cond(
                                            AppState.add_name == "",
                                            "rgba(245, 158, 11, 0.1)",
                                            rx.cond(
                                                AppState.add_name_is_available,
                                                "rgba(74, 222, 128, 0.1)",
                                                "rgba(248, 113, 113, 0.12)",
                                            ),
                                        ),
                                        border=rx.cond(
                                            AppState.add_name == "",
                                            "1px solid rgba(245, 158, 11, 0.4)",
                                            rx.cond(
                                                AppState.add_name_is_available,
                                                "1px solid rgba(74, 222, 128, 0.4)",
                                                "1px solid rgba(248, 113, 113, 0.5)",
                                            ),
                                        ),
                                        border_radius="8px",
                                    ),
                                ),
                                rx.cond(
                                    (AppState.add_mode == "product")
                                    & AppState.is_add_dropdown_open
                                    & (AppState.filtered_add_modal_options.length() > 0),
                                    rx.box(
                                        rx.vstack(
                                            rx.foreach(
                                                AppState.filtered_add_modal_options,
                                                lambda item: rx.hstack(
                                                    rx.cond(
                                                        item["image"].to(str) != "",
                                                        rx.image(
                                                            src=rx.get_upload_url(item["image"].to(str)),
                                                            width=rx.breakpoints(initial="26px", md="30px"),
                                                            height=rx.breakpoints(initial="26px", md="30px"),
                                                            border_radius="4px",
                                                            object_fit="cover",
                                                        ),
                                                        rx.icon("apple", size=18, color="#a78bfa",
                                                                width=rx.breakpoints(initial="14px", md="18px"),
                                                                height=rx.breakpoints(initial="14px", md="18px")),
                                                    ),
                                                    rx.text(item["name"].to(str), size="2", color="#fafafa",
                                                            font_size=rx.breakpoints(initial="12px", md="13px")),
                                                    rx.cond(
                                                        item["is_available"].to(str) == "1",
                                                        rx.badge(
                                                            "AVAILABLE",
                                                            color_scheme="green",
                                                            variant="solid",
                                                            size="1",
                                                            radius="full",
                                                            font_size="8px",
                                                        ),
                                                        rx.badge(
                                                            "NOT IN GALLERY",
                                                            color_scheme="red",
                                                            variant="soft",
                                                            size="1",
                                                            radius="full",
                                                            font_size="8px",
                                                        ),
                                                    ),
                                                    width="100%",
                                                    padding=rx.breakpoints(initial="0.4em", md="0.5em"),
                                                    cursor="pointer",
                                                    _hover={"bg": "rgba(139, 92, 246, 0.2)"},
                                                    on_click=lambda: AppState.select_fruit_from_dropdown(item["name"].to(str)),
                                                    spacing="2",
                                                    align="center",
                                                ),
                                            ),
                                            spacing="1",
                                            width="100%",
                                        ),
                                        position="absolute",
                                        top="100%",
                                        left="0",
                                        right="0",
                                        bg="#18181b",
                                        border="1px solid rgba(139, 92, 246, 0.5)",
                                        border_radius="8px",
                                        max_height="200px",
                                        overflow_y="auto",
                                        z_index="50",
                                        padding=rx.breakpoints(initial="0.35em", md="0.5em"),
                                        margin_top="0.2em",
                                    ),
                                ),
                                position="relative",
                                width="100%",
                            ),

                            rx.cond(
                                AppState.add_mode == "item",
                                rx.vstack(
                                    rx.vstack(
                                        rx.text("Upload Product Image", size="2", color="#a1a1aa", weight="bold",
                                                font_size=rx.breakpoints(initial="11px", md="12px")),
                                        rx.upload(
                                            rx.vstack(
                                                _r_icon("image-plus", "#a78bfa", initial="18px", md="20px", lg="22px"),
                                                rx.text("Click or drop image here", size="2", color="#fafafa", weight="bold",
                                                        font_size=rx.breakpoints(initial="11px", md="12px")),
                                                rx.text("PNG, JPG, WEBP — max 1 file", size="1", color="#71717a",
                                                        font_size=rx.breakpoints(initial="9px", md="10px")),
                                                align="center",
                                                spacing="1",
                                            ),
                                            id="add_product_image_upload",
                                            accept={
                                                "image/*": [".png", ".jpg", ".jpeg", ".webp", ".gif"],
                                            },
                                            max_files=1,
                                            on_drop=AppState.handle_upload_image(
                                                rx.upload_files(upload_id="add_product_image_upload")
                                            ),
                                            border="1px dashed rgba(139, 92, 246, 0.55)",
                                            border_radius=rx.breakpoints(initial="8px", md="10px"),
                                            padding=rx.breakpoints(initial="0.75em", md="1em"),
                                            width="100%",
                                            bg="rgba(139, 92, 246, 0.06)",
                                        ),
                                        spacing="1",
                                        width="100%",
                                    ),
                                    rx.cond(
                                        AppState.add_preview_image != "",
                                        rx.vstack(
                                            rx.text("Selected Image Preview:", size="1", color="#a1a1aa",
                                                    font_size=rx.breakpoints(initial="10px", md="11px")),
                                            rx.image(
                                                src=rx.get_upload_url(AppState.add_preview_image),
                                                height=rx.breakpoints(initial="70px", md="90px"),
                                                border_radius="8px",
                                                object_fit="cover",
                                            ),
                                            align="center",
                                            spacing="1",
                                            width="100%",
                                            padding_y="0.5em",
                                        ),
                                    ),
                                    spacing="3",
                                    width="100%",
                                ),
                            ),

                            rx.cond(
                                AppState.add_mode == "product",
                                rx.vstack(
                                    rx.input(placeholder="Description / Category", name="description",
                                             required=True, width="100%",
                                             font_size=rx.breakpoints(initial="12px", md="13px"),
                                             height=rx.breakpoints(initial="34px", md="38px")),
                                    rx.hstack(
                                        rx.input(placeholder="Price per Kilo (₱/kg)", name="price",
                                                 type="number", step="0.01", required=True,
                                                 width=rx.breakpoints(initial="100%", sm="50%"),
                                                 font_size=rx.breakpoints(initial="12px", md="13px"),
                                                 height=rx.breakpoints(initial="34px", md="38px")),
                                        rx.input(placeholder="Stock (kg left)", name="stock",
                                                 type="number", step="0.1", required=True,
                                                 width=rx.breakpoints(initial="100%", sm="50%"),
                                                 font_size=rx.breakpoints(initial="12px", md="13px"),
                                                 height=rx.breakpoints(initial="34px", md="38px")),
                                        spacing="3",
                                        width="100%",
                                        flex_wrap="wrap",
                                    ),
                                    rx.text(
                                        "Stock tag is set automatically: NO STOCK (0 kg), LOW STOCK (≤5 kg), NORMAL, HIGH STOCK (≥50 kg).",
                                        size="1",
                                        color="#71717a",
                                        font_size=rx.breakpoints(initial="9px", md="10px"),
                                        white_space="normal",
                                    ),
                                    spacing="3",
                                    width="100%",
                                ),
                            ),

                            rx.hstack(
                                rx.button("Cancel", type="button", variant="soft", color_scheme="gray",
                                          on_click=lambda: AppState.set_is_add_open(False),
                                          font_size=rx.breakpoints(initial="11px", md="12px"),
                                          height=rx.breakpoints(initial="32px", md="36px")),
                                rx.button("CREATE", type="submit",
                                          bg="linear-gradient(135deg, #8b5cf6, #7c3aed)",
                                          color="white", weight="bold",
                                          font_size=rx.breakpoints(initial="11px", md="12px"),
                                          height=rx.breakpoints(initial="32px", md="36px"),
                                          disabled=(AppState.add_mode == "product") & (~AppState.add_name_is_available),
                                          cursor=rx.cond(
                                              (AppState.add_mode == "product") & (~AppState.add_name_is_available),
                                              "not-allowed",
                                              "pointer",
                                          ),
                                          opacity=rx.cond(
                                              (AppState.add_mode == "product") & (~AppState.add_name_is_available),
                                              0.5,
                                              1.0,
                                          )),
                                spacing="3",
                                justify="end",
                                width="100%",
                            ),
                            spacing="3",
                            margin_top="1em",
                        ),
                        on_submit=AppState.add_product,
                        reset_on_submit=False,
                    ),
                    width="100%",
                    max_width="min(92vw, 520px)",
                    max_height="85vh",
                    overflow_y="auto",
                    padding=rx.breakpoints(initial="1em", md="1.5em"),
                    border_radius=rx.breakpoints(initial="12px", md="14px"),
                ),
                open=AppState.is_add_open,
                on_open_change=AppState.set_is_add_open,
            ),

            # Edit modal (no manual Tag selector anymore — auto-calculated from stock)
            rx.dialog.root(
                rx.dialog.content(
                    rx.dialog.title("Edit Product",
                                    font_size=rx.breakpoints(initial="16px", md="18px")),
                    rx.vstack(
                        rx.input(value=AppState.edit_name, on_change=AppState.set_edit_name, placeholder="Name", width="100%",
                                 font_size=rx.breakpoints(initial="12px", md="13px"),
                                 height=rx.breakpoints(initial="34px", md="38px")),
                        rx.input(value=AppState.edit_description, on_change=AppState.set_edit_description, placeholder="Description", width="100%",
                                 font_size=rx.breakpoints(initial="12px", md="13px"),
                                 height=rx.breakpoints(initial="34px", md="38px")),
                        rx.hstack(
                            rx.input(value=AppState.edit_price, on_change=AppState.set_edit_price, placeholder="Price per Kilo (₱/kg)",
                                     width=rx.breakpoints(initial="100%", sm="50%"),
                                     font_size=rx.breakpoints(initial="12px", md="13px"),
                                     height=rx.breakpoints(initial="34px", md="38px")),
                            rx.input(value=AppState.edit_stock, on_change=AppState.set_edit_stock, placeholder="Stock (kg left)",
                                     width=rx.breakpoints(initial="100%", sm="50%"),
                                     font_size=rx.breakpoints(initial="12px", md="13px"),
                                     height=rx.breakpoints(initial="34px", md="38px")),
                            spacing="3",
                            width="100%",
                            flex_wrap="wrap",
                        ),
                        rx.hstack(
                            rx.text("Auto Stock Tag:", size="1", color="#a1a1aa", weight="bold",
                                    font_size=rx.breakpoints(initial="10px", md="11px")),
                            stock_badge(AppState.edit_tag),
                            spacing="2",
                            align="center",
                            width="100%",
                        ),
                        rx.text(
                            "Tag updates automatically from the stock value.",
                            size="1",
                            color="#71717a",
                            font_size=rx.breakpoints(initial="9px", md="10px"),
                            white_space="normal",
                        ),
                        rx.hstack(
                            rx.button("Cancel", variant="soft", color_scheme="gray",
                                      on_click=lambda: AppState.set_is_edit_open(False),
                                      font_size=rx.breakpoints(initial="11px", md="12px"),
                                      height=rx.breakpoints(initial="32px", md="36px")),
                            rx.button("SAVE", on_click=AppState.save_edit,
                                      bg="linear-gradient(135deg, #8b5cf6, #7c3aed)",
                                      color="white", weight="bold",
                                      font_size=rx.breakpoints(initial="11px", md="12px"),
                                      height=rx.breakpoints(initial="32px", md="36px")),
                            spacing="3",
                            justify="end",
                            width="100%",
                        ),
                        spacing="3",
                        margin_top="1em",
                    ),
                    width="100%",
                    max_width="min(92vw, 520px)",
                    max_height="85vh",
                    overflow_y="auto",
                    padding=rx.breakpoints(initial="1em", md="1.5em"),
                    border_radius=rx.breakpoints(initial="12px", md="14px"),
                ),
                open=AppState.is_edit_open,
                on_open_change=AppState.set_is_edit_open,
            ),

            # Delete alert
            rx.alert_dialog.root(
                rx.alert_dialog.content(
                    rx.alert_dialog.title("Delete Product",
                                          font_size=rx.breakpoints(initial="16px", md="18px")),
                    rx.alert_dialog.description(
                        f"Are you sure you want to delete '{AppState.delete_target_name}'?",
                        size="2",
                        font_size=rx.breakpoints(initial="12px", md="13px"),
                    ),
                    rx.hstack(
                        rx.alert_dialog.cancel(
                            rx.button("Cancel", variant="soft", color_scheme="gray", cursor="pointer",
                                      font_size=rx.breakpoints(initial="11px", md="12px"),
                                      height=rx.breakpoints(initial="32px", md="36px"))
                        ),
                        rx.alert_dialog.action(
                            rx.button("Yes, Delete", color_scheme="red",
                                      on_click=AppState.confirm_delete, cursor="pointer",
                                      font_size=rx.breakpoints(initial="11px", md="12px"),
                                      height=rx.breakpoints(initial="32px", md="36px"))
                        ),
                        spacing="3",
                        justify="end",
                        margin_top="1.2em",
                        flex_wrap="wrap",
                    ),
                    width="100%",
                    max_width="min(92vw, 460px)",
                    padding=rx.breakpoints(initial="1em", md="1.5em"),
                    border_radius=rx.breakpoints(initial="12px", md="14px"),
                ),
                open=AppState.is_delete_open,
                on_open_change=AppState.set_is_delete_open,
            ),

            max_width="100%",
            padding_x=rx.breakpoints(
                initial="0.75em",
                sm="1em",
                md="1.25em",
                lg=rx.cond(AppState.is_sidebar_open, "1em", "2em"),
            ),
            margin_left=rx.breakpoints(
                initial="0",
                lg=rx.cond(AppState.is_sidebar_open, "18rem", "5rem"),
            ),
            margin_right="0",
            margin_top="0",
            margin_bottom="0",
            padding_y=rx.breakpoints(initial="1em", md="1.5em", lg="2em"),
            spacing=rx.breakpoints(initial="4", md="5", lg="6"),
            width=rx.breakpoints(
                initial="100%",
                lg=rx.cond(
                    AppState.is_sidebar_open,
                    "calc(100% - 18rem)",
                    "calc(100% - 5rem)",
                ),
            ),
            box_sizing="border-box",
            transition="all 0.3s ease-in-out",
        ),
        min_height="100vh",
    )