import reflex as rx
from ..state import AppState
from ..components.navbar import navbar
from ..models import Product, Order


def stock_badge(tag: str) -> rx.Component:
    return rx.match(
        tag,
        ("Low Stock", rx.badge("Low Stock", color_scheme="red", variant="soft")),
        ("Overstock", rx.badge("Overstock", color_scheme="blue", variant="soft")),
        rx.badge("Normal", color_scheme="green", variant="soft"),
    )


def stat_card(title: str, value, icon_name: str, color: str) -> rx.Component:
    return rx.card(
        rx.hstack(
            rx.vstack(
                rx.text(title, size="2", color="gray", weight="medium"),
                rx.heading(value, size="6", weight="bold"),
                spacing="1",
            ),
            rx.spacer(),
            rx.center(
                rx.icon(icon_name, size=22),
                bg=f"var(--{color}-3)",
                color=f"var(--{color}-11)",
                padding="0.7em",
                border_radius="10px",
            ),
            align="center",
            width="100%",
        ),
        padding="1.25em",
    )


def product_row(product: Product) -> rx.Component:
    return rx.table.row(
        rx.table.cell(
            rx.vstack(
                rx.text(product.name, weight="bold", size="2"),
                rx.text(product.description, size="1", color="gray"),
                spacing="0",
            )
        ),
        rx.table.cell(rx.text(f"${product.price:.2f}", weight="medium")),
        rx.table.cell(
            rx.text(
                product.stock,
                weight="bold",
                color=rx.cond(product.stock <= 5, "red", "inherit"),
            )
        ),
        rx.table.cell(
            rx.select(
                ["Normal", "Low Stock", "Overstock"],
                value=product.status_tag,
                on_change=lambda val: AppState.set_stock_tag(product.id, val),
                size="1",
            )
        ),
        rx.table.cell(
            rx.cond(
                product.is_archived,
                rx.badge("Archived", color_scheme="gray", variant="surface"),
                rx.badge("Active", color_scheme="green", variant="soft"),
            )
        ),
        rx.table.cell(
            rx.hstack(
                rx.button(
                    rx.icon("pencil", size=14),
                    "Edit",
                    size="1",
                    variant="soft",
                    on_click=lambda: AppState.open_edit_modal(product.id),
                    cursor="pointer",
                ),
                rx.button(
                    rx.cond(product.is_archived, "Restore", "Archive"),
                    size="1",
                    color_scheme=rx.cond(product.is_archived, "green", "orange"),
                    variant="soft",
                    on_click=lambda: AppState.toggle_archive(product.id),
                    cursor="pointer",
                ),
                rx.button(
                    rx.icon("trash-2", size=14),
                    size="1",
                    color_scheme="red",
                    variant="ghost",
                    # FIXED: Using the correct function from your state
                    on_click=lambda: AppState.prompt_delete(product.id, product.name),
                    cursor="pointer",
                ),
                spacing="2",
            )
        ),
        align="center",
    )


def order_row(order: Order) -> rx.Component:
    return rx.table.row(
        rx.table.cell(rx.badge(f"#{order.id}", variant="outline")),
        rx.table.cell(rx.text(order.username, weight="medium")),
        rx.table.cell(order.items_summary),
        rx.table.cell(rx.text(f"${order.total_price:.2f}", weight="bold", color="green")),
        rx.table.cell(rx.text(order.created_at, size="2", color="gray")),
        align="center",
    )


def admin_page() -> rx.Component:
    return rx.box(
        # ═══ AUTO SYNC MAGIC ═══
        # This updates the data every 3 seconds automatically without page refresh
        rx.timer(interval=3000, on_tick=AppState.load_data),
        
        # FIXED: Matches your navbar component signature
        navbar("dashboard"), 
        
        rx.vstack(
            # --- KPI Summary Cards ---
            rx.grid(
                stat_card("Total Products", AppState.total_products_count, "package", "indigo"),
                stat_card("Low Stock Alerts", AppState.low_stock_count, "triangle-alert", "red"),
                stat_card("Total Orders", AppState.total_orders_count, "shopping-cart", "blue"),
                stat_card("Total Revenue", f"${AppState.total_revenue}", "dollar-sign", "green"),
                columns=rx.breakpoints(initial="1", sm="2", lg="4"),
                spacing="4",
                width="100%",
            ),
            # --- Main Tabs: Inventory & Order Logs ---
            rx.tabs.root(
                rx.hstack(
                    rx.tabs.list(
                        rx.tabs.trigger("Inventory Management", value="inventory", cursor="pointer"),
                        rx.tabs.trigger("Incoming Order Logs", value="orders", cursor="pointer"),
                    ),
                    rx.spacer(),
                    rx.hstack(
                        rx.button(
                            rx.icon("refresh-cw", size=15),
                            "Sync Live Data",
                            on_click=AppState.load_data, # Manual sync still works
                            variant="outline",
                            size="2",
                            cursor="pointer",
                        ),
                        rx.button(
                            rx.icon("plus", size=15),
                            "Add Product",
                            on_click=lambda: AppState.set_is_add_open(True),
                            size="2",
                            cursor="pointer",
                        ),
                        spacing="2",
                    ),
                    width="100%",
                    align="center",
                    margin_bottom="1em",
                ),
                # --- Tab 1: Inventory ---
                rx.tabs.content(
                    rx.card(
                        rx.vstack(
                            rx.hstack(
                                rx.input(
                                    rx.input.slot(rx.icon("search", size=16)),
                                    placeholder="Search products by name, description, or tag...",
                                    value=AppState.admin_search,
                                    on_change=AppState.set_admin_search,
                                    width="340px",
                                ),
                                rx.spacer(),
                                rx.text(
                                    f"Showing {AppState.filtered_admin_products.length()} items",
                                    size="2",
                                    color="gray",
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
                                        rx.table.column_header_cell("Stock Tag"),
                                        rx.table.column_header_cell("Visibility"),
                                        rx.table.column_header_cell("Actions"),
                                    )
                                ),
                                rx.table.body(rx.foreach(AppState.filtered_admin_products, product_row)),
                                width="100%",
                                variant="surface",
                            ),
                            spacing="4",
                            width="100%",
                        ),
                        padding="1.5em",
                    ),
                    value="inventory",
                ),
                # --- Tab 2: Incoming Orders ---
                rx.tabs.content(
                    rx.card(
                        rx.vstack(
                            rx.heading("Recent Customer Checkouts", size="4"),
                            rx.table.root(
                                rx.table.header(
                                    rx.table.row(
                                        rx.table.column_header_cell("Order ID"),
                                        rx.table.column_header_cell("Customer"),
                                        rx.table.column_header_cell("Items Purchased"),
                                        rx.table.column_header_cell("Total"),
                                        rx.table.column_header_cell("Timestamp"),
                                    )
                                ),
                                rx.table.body(rx.foreach(AppState.orders, order_row)),
                                width="100%",
                                variant="surface",
                            ),
                            spacing="4",
                            width="100%",
                        ),
                        padding="1.5em",
                    ),
                    value="orders",
                ),
                default_value="inventory",
                width="100%",
            ),
            # --- Add Product Modal ---
            rx.dialog.root(
                rx.dialog.content(
                    rx.dialog.title("Add New Product"),
                    rx.dialog.description("Enter the product details to add it to live inventory.", size="2"),
                    rx.form(
                        rx.vstack(
                            rx.input(placeholder="Item Name", name="name", required=True, width="100%"),
                            rx.input(placeholder="Category / Description", name="description", required=True, width="100%"),
                            rx.hstack(
                                rx.input(placeholder="Price ($)", name="price", type="number", step="0.01", required=True, width="100%"),
                                rx.input(placeholder="Stock Qty", name="stock", type="number", required=True, width="100%"),
                                spacing="3",
                                width="100%",
                            ),
                            rx.hstack(
                                rx.button("Cancel", type="button", variant="soft", color_scheme="gray", on_click=lambda: AppState.set_is_add_open(False)),
                                rx.button("Create Product", type="submit"),
                                spacing="3",
                                justify="end",
                                width="100%",
                                margin_top="0.5em",
                            ),
                            spacing="3",
                            margin_top="1em",
                        ),
                        on_submit=AppState.add_product,
                        reset_on_submit=True,
                    ),
                ),
                open=AppState.is_add_open,
                on_open_change=AppState.set_is_add_open,
            ),
            # --- Edit Product Modal ---
            rx.dialog.root(
                rx.dialog.content(
                    rx.dialog.title("Edit Product"),
                    rx.vstack(
                        rx.text("Item Name", size="2", weight="medium"),
                        rx.input(value=AppState.edit_name, on_change=AppState.set_edit_name, width="100%"),
                        rx.text("Category / Description", size="2", weight="medium"),
                        rx.input(value=AppState.edit_description, on_change=AppState.set_edit_description, width="100%"),
                        rx.hstack(
                            rx.vstack(
                                rx.text("Price ($)", size="2", weight="medium"),
                                rx.input(value=AppState.edit_price, on_change=AppState.set_edit_price, width="100%"),
                                width="100%",
                                spacing="1",
                            ),
                            rx.vstack(
                                rx.text("Stock Quantity", size="2", weight="medium"),
                                rx.input(value=AppState.edit_stock, on_change=AppState.set_edit_stock, width="100%"),
                                width="100%",
                                spacing="1",
                            ),
                            spacing="3",
                            width="100%",
                        ),
                        rx.text("Stock Status Tag", size="2", weight="medium"),
                        rx.select(
                            ["Normal", "Low Stock", "Overstock"],
                            value=AppState.edit_tag,
                            on_change=AppState.set_edit_tag,
                            width="100%",
                        ),
                        rx.hstack(
                            rx.button("Cancel", variant="soft", color_scheme="gray", on_click=lambda: AppState.set_is_edit_open(False)),
                            rx.button("Save Changes", on_click=AppState.save_edit),
                            spacing="3",
                            justify="end",
                            width="100%",
                            margin_top="0.5em",
                        ),
                        spacing="2",
                        margin_top="1em",
                    ),
                ),
                open=AppState.is_edit_open,
                on_open_change=AppState.set_is_edit_open,
            ),
            
            # --- Delete Confirmation Dialog (NEW) ---
            rx.alert_dialog.root(
                rx.alert_dialog.content(
                    rx.alert_dialog.title("Delete Product"),
                    rx.alert_dialog.description(
                        f"Are you sure you want to permanently delete '{AppState.delete_target_name}'? This action cannot be undone.",
                        size="2",
                    ),
                    rx.hstack(
                        rx.alert_dialog.cancel(
                            rx.button("Cancel", variant="soft", color_scheme="gray", on_click=lambda: AppState.set_is_delete_open(False))
                        ),
                        rx.alert_dialog.action(
                            rx.button("Delete", color_scheme="red", on_click=AppState.confirm_delete)
                        ),
                        spacing="3",
                        justify="end",
                        margin_top="1.2em",
                    ),
                ),
                open=AppState.is_delete_open,
                on_open_change=AppState.set_is_delete_open,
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