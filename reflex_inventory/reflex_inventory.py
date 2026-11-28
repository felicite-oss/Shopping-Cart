import reflex as rx
from .state import AppState
from .pages.login import login_page
from .pages.admin_dashboard import admin_dashboard_page
from .pages.admin_inventory import admin_inventory_page
from .pages.admin_orders import admin_orders_page
from .pages.storefront import storefront_page
from .pages.cart import cart_page

app = rx.App(
    theme=rx.theme(
        appearance="light",
        accent_color="indigo",
        radius="large",
    )
)

# Auth Routes
app.add_page(login_page, route="/", title="Login | StockFlow")
app.add_page(login_page, route="/login", title="Login | StockFlow")

# Admin Routes (Protected)
app.add_page(admin_dashboard_page, route="/admin", on_load=AppState.check_admin_auth, title="Dashboard | StockFlow")
app.add_page(admin_inventory_page, route="/admin/inventory", on_load=AppState.check_admin_auth, title="Inventory | StockFlow")
app.add_page(admin_orders_page, route="/admin/orders", on_load=AppState.check_admin_auth, title="Orders | StockFlow")

# Customer Routes (Protected)
app.add_page(storefront_page, route="/store", on_load=AppState.check_user_auth, title="Storefront | StockFlow")
app.add_page(cart_page, route="/cart", on_load=AppState.check_user_auth, title="Cart | StockFlow")