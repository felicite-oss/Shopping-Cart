import reflex as rx
from typing import Optional

class User(rx.Model, table=True):
    username: str
    password: str
    role: str = "user"

class Product(rx.Model, table=True):
    name: str
    description: str
    price: float
    stock: int
    image_url: str = ""  # <--- ADDED THIS LINE
    is_archived: bool = False
    status_tag: str = "Normal"

class Order(rx.Model, table=True):
    username: str
    items_summary: str
    total_price: float
    created_at: str
    shipping_name: str = ""
    shipping_address: str = ""
    shipping_phone: str = ""
    payment_method: str = ""
    items_json: str = "[]"
    status: str = "To Pay"
    rating: int = 0
    cancellation_details: str = ""

class Message(rx.Model, table=True):
    order_id: int
    username: str
    content: str
    created_at: str
    reply: str = ""
    replied_at: str = ""

class Notification(rx.Model, table=True):
    username: str
    title: str
    content: str
    created_at: str
    is_read: bool = False