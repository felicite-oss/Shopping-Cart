import reflex as rx
from ..state import AppState
from ..components.navbar import navbar


def stock_badge(tag: str) -> rx.Component:
    return rx.match(
        tag,
        ("Out of Stock", rx.badge("OUT", color_scheme="gray", variant="solid", size="1", radius="full")),
        ("Low Stock", rx.badge("LOW", color_scheme="red", variant="solid", size="1", radius="full")),
        ("Overstock", rx.badge("OVER", color_scheme="blue", variant="solid", size="1", radius="full")),
        rx.badge("OK", color_scheme="green", variant="solid", size="1", radius="full"),
    )


def product_row(product) -> rx.Component:
    return rx.table.row(
        rx.table.cell(
            rx.hstack(
                rx.cond(
                    product["image_url"].to(str) != "",
                    rx.image(
                        src=rx.get_upload_url(product["image_url"].to(str)),
                        width="40px",
                        height="40px",
                        border_radius="8px",
                        object_fit="cover",
                    ),
                    rx.icon("apple", size=20, color="#a78bfa"),
                ),
                rx.vstack(
                    rx.text(product["name"].to(str), weight="bold", size="2", color="#fafafa"),
                    rx.text(product["description"].to(str), size="1", color="#71717a"),
                    spacing="0",
                ),
                spacing="3",
                align="center",
            )
        ),
        rx.table.cell(
            rx.text(
                f"₱{product['price'].to(float):.2f} / kg",
                weight="bold",
                color="#fafafa",
                font_family="'JetBrains Mono', monospace",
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
            )
        ),
        rx.table.cell(
            rx.select(
                ["Normal", "Low Stock", "Overstock", "Out of Stock"],
                value=product["status_tag"].to(str),
                on_change=lambda val: AppState.set_stock_tag(product["id"].to(int), val),
                size="1",
            )
        ),
        rx.table.cell(
            rx.cond(
                product["is_archived"].to(bool),
                rx.badge("ARCHIVED", color_scheme="gray", variant="surface", size="1", radius="full"),
                rx.badge("ACTIVE", color_scheme="violet", variant="solid", size="1", radius="full"),
            )
        ),
        rx.table.cell(
            rx.hstack(
                rx.button(
                    rx.icon("pencil", size=13),
                    size="1",
                    variant="soft",
                    color_scheme="violet",
                    on_click=lambda: AppState.open_edit_modal(product["id"].to(int)),
                    cursor="pointer",
                ),
                rx.button(
                    rx.cond(product["is_archived"].to(bool), "RESTORE", "ARCHIVE"),
                    size="1",
                    color_scheme=rx.cond(product["is_archived"].to(bool), "green", "orange"),
                    variant="soft",
                    on_click=lambda: AppState.toggle_archive(product["id"].to(int)),
                    cursor="pointer",
                    weight="bold",
                ),
                rx.button(
                    rx.icon("trash-2", size=13),
                    size="1",
                    color_scheme="red",
                    variant="ghost",
                    on_click=lambda: AppState.prompt_delete(
                        product["id"].to(int),
                        product["name"].to(str),
                    ),
                    cursor="pointer",
                ),
                spacing="2",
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
            rx.box(
                rx.hstack(
                    rx.vstack(
                        rx.hstack(
                            rx.icon("package", size=20, color="#a78bfa"),
                            rx.heading("FRUIT INVENTORY", size="8", weight="bold", letter_spacing="0.02em", color="#fafafa"),
                            spacing="2",
                            align="center",
                        ),
                        rx.text("Add, edit, and manage your fruit products.", size="2", color="#a1a1aa"),
                        spacing="1",
                    ),
                    rx.spacer(),
                    rx.hstack(
                        rx.button(
                            rx.icon("rotate-cw", size=15),
                            "Sync",
                            on_click=AppState.load_data,
                            variant="outline",
                            color_scheme="violet",
                            cursor="pointer",
                            border_radius="10px",
                        ),
                        rx.button(
                            rx.icon("plus", size=15),
                            "ADD PRODUCT",
                            on_click=AppState.open_add_product_modal,
                            cursor="pointer",
                            bg="linear-gradient(135deg, #8b5cf6, #7c3aed)",
                            color="white",
                            weight="bold",
                            border_radius="10px",
                            box_shadow="0 0 20px rgba(139, 92, 246, 0.4)",
                        ),
                        spacing="2",
                    ),
                    width="100%",
                    align="end",
                ),
                width="100%",
                padding="2.25em 2.5em",
                border_radius="18px",
                bg="linear-gradient(120deg, #1e1b4b 0%, #4c1d95 50%, #7c3aed 100%)",
                border="1px solid rgba(139, 92, 246, 0.5)",
                box_shadow="0 20px 50px -20px rgba(139, 92, 246, 0.6)",
            ),
            rx.box(
                rx.vstack(
                    rx.hstack(
                        rx.input(
                            rx.input.slot(rx.icon("search", size=16)),
                            placeholder="Search products by name...",
                            value=AppState.admin_search,
                            on_change=AppState.set_admin_search,
                            width="340px",
                        ),
                        rx.spacer(),
                        rx.badge(
                            f"{AppState.filtered_admin_products.length()} ITEMS",
                            color_scheme="violet",
                            variant="solid",
                            size="2",
                            radius="full",
                        ),
                        width="100%",
                        align="center",
                    ),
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
                        variant="surface",
                    ),
                    rx.hstack(
                        rx.button(
                            rx.icon("chevron-left", size=16),
                            "Previous",
                            on_click=AppState.prev_admin_inventory_page,
                            disabled=AppState.admin_inventory_page == 1,
                            variant="soft",
                            color_scheme="violet",
                            size="2",
                            cursor=rx.cond(AppState.admin_inventory_page == 1, "not-allowed", "pointer"),
                        ),
                        rx.text(
                            "Page " + AppState.admin_inventory_page.to_string() + " of " + AppState.admin_inventory_total_pages.to_string(),
                            size="2",
                            color="#a1a1aa",
                            weight="medium",
                        ),
                        rx.button(
                            "Next",
                            rx.icon("chevron-right", size=16),
                            on_click=AppState.next_admin_inventory_page,
                            disabled=AppState.admin_inventory_page >= AppState.admin_inventory_total_pages,
                            variant="soft",
                            color_scheme="violet",
                            size="2",
                            cursor=rx.cond(AppState.admin_inventory_page >= AppState.admin_inventory_total_pages, "not-allowed", "pointer"),
                        ),
                        width="100%",
                        justify="between",
                        align="center",
                        margin_top="1em",
                        padding_x="1em",
                    ),
                    spacing="4",
                    width="100%",
                ),
                padding="1.5em",
                bg="rgba(24, 24, 27, 0.7)",
                border="1px solid rgba(139, 92, 246, 0.25)",
                border_radius="14px",
                width="100%",
            ),

            # ═══ Available Fruits Today (Assets Gallery) ═══
            rx.vstack(
                rx.hstack(
                    rx.icon("apple", size=20, color="#a78bfa"),
                    rx.heading("Available Fruits Today", size="6", weight="bold", color="#fafafa"),
                    spacing="2",
                    align="center",
                    margin_top="2em",
                ),
                rx.box(
                    rx.vstack(
                        # ═══ ADD ITEM BUTTON (top-right of card) ═══
                        rx.hstack(
                            rx.button(
                                rx.icon("plus", size=16),
                                "ADD ITEM",
                                on_click=AppState.open_add_item_modal,
                                cursor="pointer",
                                bg="linear-gradient(135deg, #8b5cf6, #7c3aed)",
                                color="white",
                                weight="bold",
                                border_radius="10px",
                                box_shadow="0 0 20px rgba(139, 92, 246, 0.4)",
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
                                        height="100px",
                                        object_fit="cover",
                                        border_radius="8px",
                                    ),
                                    rx.text(
                                        item["name"].to(str),
                                        size="2",
                                        color="#fafafa",
                                        weight="bold",
                                        text_align="center",
                                        width="100%",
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
                                    ),
                                    align="center",
                                    spacing="2",
                                ),
                            ),
                            columns="repeat(auto-fill, minmax(120px, 1fr))",
                            spacing="4",
                            width="100%",
                        ),
                        # ═══ GALLERY PAGINATION CONTROLS ═══
                        rx.hstack(
                            rx.button(
                                rx.icon("chevron-left", size=16),
                                "Previous",
                                on_click=AppState.prev_admin_gallery_page,
                                disabled=AppState.admin_gallery_page == 1,
                                variant="soft",
                                color_scheme="violet",
                                size="2",
                                cursor=rx.cond(AppState.admin_gallery_page == 1, "not-allowed", "pointer"),
                            ),
                            rx.text(
                                "Page " + AppState.admin_gallery_page.to_string() + " of " + AppState.admin_gallery_total_pages.to_string(),
                                size="2",
                                color="#a1a1aa",
                                weight="medium",
                            ),
                            rx.button(
                                "Next",
                                rx.icon("chevron-right", size=16),
                                on_click=AppState.next_admin_gallery_page,
                                disabled=AppState.admin_gallery_page >= AppState.admin_gallery_total_pages,
                                variant="soft",
                                color_scheme="violet",
                                size="2",
                                cursor=rx.cond(AppState.admin_gallery_page >= AppState.admin_gallery_total_pages, "not-allowed", "pointer"),
                            ),
                            width="100%",
                            justify="between",
                            align="center",
                            margin_top="1em",
                            padding_x="1em",
                        ),
                        spacing="3",
                        width="100%",
                    ),
                    padding="1.5em",
                    bg="rgba(24, 24, 27, 0.7)",
                    border="1px solid rgba(139, 92, 246, 0.25)",
                    border_radius="14px",
                    width="100%",
                ),
                width="100%",
                spacing="2",
                margin_bottom="2em",
            ),

            # ═══ CENTERED ADD MODAL ═══
            rx.dialog.root(
                rx.dialog.content(
                    rx.dialog.title(
                        rx.cond(AppState.add_mode == "item", "Add New Item", "Add New Product")
                    ),
                    rx.form(
                        rx.vstack(
                            # Product Name + dropdown
                            rx.box(
                                rx.input(
                                    placeholder="Product Name (e.g. Apple)",
                                    name="name",
                                    required=True,
                                    width="100%",
                                    value=AppState.add_name,
                                    on_change=AppState.set_add_name,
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
                                                            width="30px",
                                                            height="30px",
                                                            border_radius="4px",
                                                            object_fit="cover",
                                                        ),
                                                        rx.icon("apple", size=18, color="#a78bfa"),
                                                    ),
                                                    rx.text(item["name"].to(str), size="2", color="#fafafa"),
                                                    width="100%",
                                                    padding="0.5em",
                                                    cursor="pointer",
                                                    _hover={"bg": "rgba(139, 92, 246, 0.2)"},
                                                    on_click=lambda: AppState.select_fruit_from_dropdown(item["name"].to(str)),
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
                                        padding="0.5em",
                                        margin_top="0.2em",
                                    ),
                                ),
                                position="relative",
                                width="100%",
                            ),

                            # ═══ IMAGE UPLOAD BOX — only for ADD ITEM mode ═══
                            rx.cond(
                                AppState.add_mode == "item",
                                rx.vstack(
                                    rx.vstack(
                                        rx.text("Upload Product Image", size="2", color="#a1a1aa", weight="bold"),
                                        rx.upload(
                                            rx.vstack(
                                                rx.icon("image-plus", size=22, color="#a78bfa"),
                                                rx.text("Click or drop image here", size="2", color="#fafafa", weight="bold"),
                                                rx.text("PNG, JPG, WEBP — max 1 file", size="1", color="#71717a"),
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
                                            border_radius="10px",
                                            padding="1em",
                                            width="100%",
                                            bg="rgba(139, 92, 246, 0.06)",
                                        ),
                                        spacing="1",
                                        width="100%",
                                    ),

                                    # ═══ LIVE IMAGE PREVIEW ═══
                                    rx.cond(
                                        AppState.add_preview_image != "",
                                        rx.vstack(
                                            rx.text("Selected Image Preview:", size="1", color="#a1a1aa"),
                                            rx.image(
                                                src=rx.get_upload_url(AppState.add_preview_image),
                                                height="90px",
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

                            # ═══ DESCRIPTION / PRICE PER KILO / STOCK (KG) — only for ADD PRODUCT mode ═══
                            rx.cond(
                                AppState.add_mode == "product",
                                rx.vstack(
                                    rx.input(placeholder="Description / Category", name="description", required=True, width="100%"),
                                    rx.hstack(
                                        rx.input(placeholder="Price per Kilo (₱/kg)", name="price", type="number", step="0.01", required=True, width="100%"),
                                        rx.input(placeholder="Stock (kg left)", name="stock", type="number", step="0.1", required=True, width="100%"),
                                        spacing="3",
                                        width="100%",
                                    ),
                                    spacing="3",
                                    width="100%",
                                ),
                            ),

                            rx.hstack(
                                rx.button("Cancel", type="button", variant="soft", color_scheme="gray", on_click=lambda: AppState.set_is_add_open(False)),
                                rx.button("CREATE", type="submit", bg="linear-gradient(135deg, #8b5cf6, #7c3aed)", color="white", weight="bold"),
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
                ),
                open=AppState.is_add_open,
                on_open_change=AppState.set_is_add_open,
            ),

            # Edit modal
            rx.dialog.root(
                rx.dialog.content(
                    rx.dialog.title("Edit Product"),
                    rx.vstack(
                        rx.input(value=AppState.edit_name, on_change=AppState.set_edit_name, placeholder="Name", width="100%"),
                        rx.input(value=AppState.edit_description, on_change=AppState.set_edit_description, placeholder="Description", width="100%"),
                        rx.hstack(
                            rx.input(value=AppState.edit_price, on_change=AppState.set_edit_price, placeholder="Price per Kilo (₱/kg)", width="100%"),
                            rx.input(value=AppState.edit_stock, on_change=AppState.set_edit_stock, placeholder="Stock (kg left)", width="100%"),
                            spacing="3",
                            width="100%",
                        ),
                        rx.select(["Normal", "Low Stock", "Overstock", "Out of Stock"], value=AppState.edit_tag, on_change=AppState.set_edit_tag, width="100%"),
                        rx.hstack(
                            rx.button("Cancel", variant="soft", color_scheme="gray", on_click=lambda: AppState.set_is_edit_open(False)),
                            rx.button("SAVE", on_click=AppState.save_edit, bg="linear-gradient(135deg, #8b5cf6, #7c3aed)", color="white", weight="bold"),
                            spacing="3",
                            justify="end",
                            width="100%",
                        ),
                        spacing="3",
                        margin_top="1em",
                    ),
                ),
                open=AppState.is_edit_open,
                on_open_change=AppState.set_is_edit_open,
            ),

            # Delete alert
            rx.alert_dialog.root(
                rx.alert_dialog.content(
                    rx.alert_dialog.title("Delete Product"),
                    rx.alert_dialog.description(
                        f"Are you sure you want to delete '{AppState.delete_target_name}'?",
                        size="2",
                    ),
                    rx.hstack(
                        rx.alert_dialog.cancel(
                            rx.button("Cancel", variant="soft", color_scheme="gray", cursor="pointer")
                        ),
                        rx.alert_dialog.action(
                            rx.button("Yes, Delete", color_scheme="red", on_click=AppState.confirm_delete, cursor="pointer")
                        ),
                        spacing="3",
                        justify="end",
                        margin_top="1.2em",
                    ),
                ),
                open=AppState.is_delete_open,
                on_open_change=AppState.set_is_delete_open,
            ),
            max_width="100%",
            padding_x=rx.breakpoints(initial="1em", md="4em"),
            margin_left=rx.breakpoints(
                initial="0",
                md=rx.cond(AppState.is_sidebar_open, "18rem", "5rem"),
            ),
            margin_right="0",
            margin_top="0",
            margin_bottom="0",
            padding_y="2em",
            spacing="6",
            width=rx.breakpoints(
                initial="100%",
                md=rx.cond(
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