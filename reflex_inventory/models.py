from sqlmodel import SQLModel, Field

class User(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    username: str
    password: str
    role: str = "user"

class Product(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str
    description: str
    price: float
    stock: float = 0.0
    image_url: str = ""
    is_archived: bool = False
    status_tag: str = "Normal"
    is_gallery_only: bool = False

class Order(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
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

class Message(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    order_id: int
    username: str
    content: str
    created_at: str
    reply: str = ""
    replied_at: str = ""
    is_archived: bool = False

class Notification(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    username: str
    title: str
    content: str
    created_at: str
    is_read: bool = False
    is_archived: bool = False