import reflex as rx 

class User(rx.Model, table=True):
    """Registered player accounts."""
    username: str
    password: str
    role: str = "user"  # Default to customer. Use "admin" for admin accounts.

class Product(rx.Model, table=True):
    """Inventory item table."""
    name: str
    description: str
    price: float
    stock: int
    is_archived: bool = False
    status_tag: str = "Normal"

class Order(rx.Model, table=True):
    """Completed checkout logs table."""
    username: str
    items_summary: str
    total_price: float
    created_at: str