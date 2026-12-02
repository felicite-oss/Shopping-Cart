import reflex as rx
from .state import AppState
from .pages.login import login_page
from .pages.admin_dashboard import admin_dashboard_page
from .pages.admin_inventory import admin_inventory_page
from .pages.admin_orders import admin_orders_page
from .pages.storefront import storefront_page
from .pages.cart import cart_page
from .pages.my_orders import my_orders_page
from .pages.admin_messages import admin_messages_page
from .pages.customer_messages import customer_messages_page  # ═══ NEW ═══

# Gamified violet theme — dark, high contrast, arcade-inspired
theme = rx.theme(
    appearance="dark",
    accent_color="violet",
    gray_color="mauve",
    radius="large",
    panel_background="solid",
    scaling="105%",
)

GLOBAL_STYLE = {
    "background": "radial-gradient(ellipse at top, #1a0b2e 0%, #09090b 55%)",
    "color": "#fafafa",
    "min_height": "100vh",
    "font_family": "'Inter', system-ui, sans-serif",
}

app = rx.App(
    theme=theme,
    style=GLOBAL_STYLE,
    stylesheets=[
        "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&family=JetBrains+Mono:wght@500;700&display=swap",
        "/styles.css",
    ],
)

# Auth
app.add_page(login_page, route="/", title="Login | FRUITiE")
app.add_page(login_page, route="/login", title="Login | FRUITiE")

# Admin
app.add_page(admin_dashboard_page, route="/admin", on_load=AppState.check_admin_auth, title="Admin Dashboard | FRUITiE")
app.add_page(admin_inventory_page, route="/admin/inventory", on_load=AppState.check_admin_auth, title="Fruit Inventory | FRUITiE")
app.add_page(admin_orders_page, route="/admin/orders", on_load=AppState.check_admin_auth, title="Sales Log | FRUITiE")
app.add_page(admin_messages_page, route="/admin/messages", on_load=AppState.check_admin_auth, title="Inbox | FRUITiE")

# Customer
app.add_page(storefront_page, route="/store", on_load=AppState.check_user_auth, title="Fresh Fruits | FRUITiE")
app.add_page(cart_page, route="/cart", on_load=AppState.check_user_auth, title="My Basket | FRUITiE")
app.add_page(my_orders_page, route="/my-orders", on_load=AppState.check_user_auth, title="My Orders | FRUITiE")
# ═══ NEW: Customer Messages Route ═══
app.add_page(customer_messages_page, route="/my-inbox", on_load=AppState.check_user_auth, title="My Inbox | FRUITiE")