import math
import asyncio
import re
import json
import base64
import os
import bcrypt
from datetime import datetime
from typing import Dict, List, Any
import reflex as rx
import mimetypes
import sqlalchemy.dialects.sqlite  # preload dialect to avoid blocking event loop
from sqlalchemy import text
from sqlmodel import select
from .models import Product, Order, User, Message, Notification

# Preload Windows registry mimetypes before event loop starts
mimetypes.init()

# Run schema check + legacy image migration only once per process
_SCHEMA_READY = False
_MIGRATION_DONE = False


def _is_valid_email(email: str) -> bool:
    pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    return re.match(pattern, email) is not None


def hash_password(password: str) -> str:
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))
    except ValueError:
        return False


def _lists_differ(old_list, new_list) -> bool:
    if len(old_list) != len(new_list):
        return True
    for a, b in zip(old_list, new_list):
        if a != b:
            return True
    return False


class AppState(rx.State):
    # --- Auth State ---
    is_authenticated: bool = False
    role: str = ""
    username: str = ""
    login_username: str = ""
    login_password: str = ""
    login_error: str = ""
    login_success: str = ""
    auth_loading_status: str = ""

    # --- Signup State ---
    is_signup_mode: bool = False
    signup_username: str = ""
    signup_password: str = ""
    signup_error: str = ""

    # --- Google Popup State ---
    is_google_open: bool = False

    # --- Backend-only Data State (underscore prefix = not serialized to browser) ---
    _products: List[Product] = []
    _orders: List[Order] = []
    _my_orders: List[Order] = []
    _my_messages: List[Message] = []
    _my_notifications: List[Notification] = []
    _all_messages: List[Message] = []
    _archived_my_messages: List[Message] = []
    _archived_my_notifications: List[Notification] = []

    # --- Search State ---
    admin_search: str = ""
    store_search: str = ""

    # --- Modal & Alert Dialog States ---
    is_sidebar_open: bool = True
    is_mobile_menu_open: bool = False
    is_add_open: bool = False
    add_name: str = ""
    is_add_dropdown_open: bool = False
    add_mode: str = "product"  # "product" (full form) or "item" (gallery quick add)

    # Backend-only uploaded image path (e.g. /uploads/xxx.png) — exposed via add_preview_image
    _uploaded_image_data: str = ""

    is_edit_open: bool = False
    is_logout_open: bool = False
    is_delete_open: bool = False
    is_checkout_open: bool = False

    # --- Cancel Order Modal State ---
    is_cancel_open: bool = False
    cancel_order_id: int = 0

    # --- Rating modal state ---
    is_rate_open: bool = False
    rating_order_id: int = 0
    rating_value: int = 0

    # --- Contact Seller States ---
    is_contact_open: bool = False
    contact_order_id: int = 0
    contact_message: str = ""

    # ═══ Customer Chat State ═══
    active_chat_order_id: int = 0

    def set_active_chat(self, order_id: int):
        self.active_chat_order_id = int(order_id)
        self.contact_order_id = int(order_id)
        self.contact_message = ""

    def close_active_chat(self):
        self.active_chat_order_id = 0

    # ═══ Notification Archive / Delete ═══
    async def archive_notification(self, notif_id: int):
        async with rx.asession() as session:
            notif = await session.get(Notification, notif_id)
            if notif:
                notif.is_archived = True
                session.add(notif)
                await session.commit()
        await self._load_data_internal()
        yield rx.toast.info("Notification archived.")

    async def delete_notification(self, notif_id: int):
        async with rx.asession() as session:
            notif = await session.get(Notification, notif_id)
            if notif:
                await session.delete(notif)
                await session.commit()
        await self._load_data_internal()
        yield rx.toast.warning("Notification deleted.")

    # ═══ Customer Message Thread Archive / Delete ═══
    async def archive_message_thread(self, order_id: int):
        async with rx.asession() as session:
            msgs = (await session.exec(
                select(Message).where(
                    Message.order_id == order_id,
                    Message.username == self.username,
                )
            )).all()
            for m in msgs:
                m.is_archived = True
                session.add(m)
            await session.commit()
        if self.active_chat_order_id == order_id:
            self.active_chat_order_id = 0
        await self._load_data_internal()
        yield rx.toast.info("Conversation archived.")

    async def delete_message_thread(self, order_id: int):
        async with rx.asession() as session:
            msgs = (await session.exec(
                select(Message).where(
                    Message.order_id == order_id,
                    Message.username == self.username,
                )
            )).all()
            for m in msgs:
                await session.delete(m)
            await session.commit()
        if self.active_chat_order_id == order_id:
            self.active_chat_order_id = 0
        await self._load_data_internal()
        yield rx.toast.warning("Conversation deleted.")

    # ═══ Unarchive Handlers ═══
    async def unarchive_notification(self, notif_id: int):
        async with rx.asession() as session:
            notif = await session.get(Notification, notif_id)
            if notif:
                notif.is_archived = False
                session.add(notif)
                await session.commit()
        await self._load_data_internal()
        yield rx.toast.info("Notification restored.")

    async def unarchive_message_thread(self, order_id: int):
        async with rx.asession() as session:
            msgs = (await session.exec(
                select(Message).where(
                    Message.order_id == order_id,
                    Message.username == self.username,
                )
            )).all()
            for m in msgs:
                m.is_archived = False
                session.add(m)
            await session.commit()
        await self._load_data_internal()
        yield rx.toast.info("Conversation restored.")

    # ═══ Public wrappers for backend-only lists (keeps other pages working) ═══
    @rx.var
    def products(self) -> List[Product]:
        return self._products

    @rx.var
    def orders(self) -> List[Order]:
        return self._orders

    @rx.var
    def my_orders(self) -> List[Order]:
        return self._my_orders

    @rx.var
    def my_messages(self) -> List[Message]:
        return self._my_messages

    @rx.var
    def my_notifications(self) -> List[Notification]:
        return self._my_notifications

    @rx.var
    def all_messages(self) -> List[Message]:
        return self._all_messages

    async def _save_data_uri_to_file(self, data_uri: str) -> str:
        """Convert a base64 data URI into a file under assets/uploads and return the filename."""
        try:
            header, b64data = data_uri.split(",", 1)
            mime = header.split(";")[0].replace("data:", "")
            ext_map = {
                "image/png": ".png",
                "image/jpeg": ".jpg",
                "image/jpg": ".jpg",
                "image/gif": ".gif",
                "image/webp": ".webp",
            }
            ext = ext_map.get(mime, ".png")

            def _write() -> str:
                raw = base64.b64decode(b64data)
                upload_dir = rx.get_upload_dir()
                os.makedirs(upload_dir, exist_ok=True)
                fname = f"img_{int(datetime.now().timestamp() * 1000)}_{os.urandom(4).hex()}{ext}"
                with open(os.path.join(upload_dir, fname), "wb") as f:
                    f.write(raw)
                return fname

            return await asyncio.to_thread(_write)
        except Exception:
            return data_uri

    @rx.var
    def chat_threads(self) -> List[Dict[str, str]]:
        threads_dict = {}
        for msg in self._my_messages:
            if msg.order_id not in threads_dict:
                order = next((o for o in self._my_orders if o.id == msg.order_id), None)
                items_summary = order.items_summary if order else "Unknown Items"
                threads_dict[msg.order_id] = {
                    "order_id": str(msg.order_id),
                    "content": msg.reply if msg.reply else msg.content,
                    "created_at": msg.replied_at if msg.replied_at else msg.created_at,
                    "items_summary": items_summary
                }
        return list(threads_dict.values())

    @rx.var
    def active_chat_thread(self) -> List[Dict[str, str]]:
        if self.active_chat_order_id == 0:
            return []

        msgs = [m for m in reversed(self._my_messages) if m.order_id == self.active_chat_order_id]
        formatted = []
        for m in msgs:
            formatted.append({
                "sender": "buyer",
                "content": m.content,
                "time": m.created_at
            })
            if m.reply:
                formatted.append({
                    "sender": "seller",
                    "content": m.reply,
                    "time": m.replied_at
                })
        return formatted

    @rx.var
    def archived_my_messages(self) -> List[Message]:
        return self._archived_my_messages

    @rx.var
    def archived_my_notifications(self) -> List[Notification]:
        return self._archived_my_notifications

    @rx.var
    def archived_chat_threads(self) -> List[Dict[str, str]]:
        threads_dict = {}
        for msg in self._archived_my_messages:
            if msg.order_id not in threads_dict:
                order = next((o for o in self._my_orders if o.id == msg.order_id), None)
                items_summary = order.items_summary if order else "Unknown Items"
                threads_dict[msg.order_id] = {
                    "order_id": str(msg.order_id),
                    "content": msg.reply if msg.reply else msg.content,
                    "created_at": msg.replied_at if msg.replied_at else msg.created_at,
                    "items_summary": items_summary
                }
        return list(threads_dict.values())

    # ═══ Admin Chat State ═══
    active_admin_chat_id: int = 0
    admin_contact_message: str = ""

    def set_active_admin_chat(self, order_id: int):
        self.active_admin_chat_id = int(order_id)
        self.admin_contact_message = ""

    def close_active_admin_chat(self):
        self.active_admin_chat_id = 0

    def set_admin_contact_message(self, value: str):
        self.admin_contact_message = value

    @rx.var
    def admin_chat_threads(self) -> List[Dict[str, str]]:
        threads_dict = {}
        for msg in self._all_messages:
            if msg.order_id not in threads_dict:
                threads_dict[msg.order_id] = {
                    "order_id": str(msg.order_id),
                    "username": msg.username,
                    "content": msg.reply if msg.reply else msg.content,
                    "created_at": msg.replied_at if msg.replied_at else msg.created_at,
                }
        return list(threads_dict.values())

    @rx.var
    def active_admin_chat_thread(self) -> List[Dict[str, str]]:
        if self.active_admin_chat_id == 0:
            return []

        msgs = [m for m in reversed(self._all_messages) if m.order_id == self.active_admin_chat_id]
        formatted = []
        for m in msgs:
            if m.content:
                formatted.append({
                    "sender": "buyer",
                    "content": m.content,
                    "time": m.created_at
                })
            if m.reply:
                formatted.append({
                    "sender": "admin",
                    "content": m.reply,
                    "time": m.replied_at
                })
        return formatted

    @rx.var
    def active_admin_chat_username(self) -> str:
        if self.active_admin_chat_id == 0:
            return ""
        for msg in self._all_messages:
            if msg.order_id == self.active_admin_chat_id:
                return msg.username
        return "Customer"

    async def send_admin_reply(self, form_data: dict = None):
        if not self.admin_contact_message.strip():
            yield rx.toast.error("Message cannot be empty.")
            return

        async with rx.asession() as session:
            latest_msg = (await session.exec(
                select(Message).where(Message.order_id == self.active_admin_chat_id).order_by(Message.id.desc())
            )).first()

            if latest_msg and not latest_msg.reply:
                latest_msg.reply = self.admin_contact_message.strip()
                latest_msg.replied_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                session.add(latest_msg)
            else:
                buyer_username = latest_msg.username if latest_msg else "Unknown"
                new_msg = Message(
                    order_id=self.active_admin_chat_id,
                    username=buyer_username,
                    content="",
                    created_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    reply=self.admin_contact_message.strip(),
                    replied_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                )
                session.add(new_msg)

            await session.commit()

        self.admin_contact_message = ""
        await self._load_data_internal()
        yield
        yield rx.toast.success("Reply sent!")

    # --- Reply Modal State ---
    is_reply_open: bool = False
    reply_message_id: int = 0
    reply_content: str = ""

    # --- Delete Target State ---
    delete_target_id: int = 0
    delete_target_name: str = ""

    # --- Edit Product State ---
    edit_id: int = 0
    edit_name: str = ""
    edit_description: str = ""
    edit_price: str = ""
    edit_stock: str = ""
    edit_tag: str = "Normal"
    edit_image_url: str = ""

    def set_edit_image_url(self, val: str):
        self.edit_image_url = val

    # --- Cart State (quantities in kg) ---
    cart: Dict[int, float] = {}
    selected_cart_ids: List[int] = []
    last_order_message: str = ""

    # --- Cart Alert State ---
    cart_alert_status: str = ""
    cart_alert_message: str = ""

    # --- Add to Cart Modal State ---
    is_add_to_cart_open: bool = False
    selected_product_id: int = 0
    selected_product_name: str = ""
    selected_product_price: float = 0.0
    selected_product_stock: float = 0.0
    selected_product_image_url: str = ""
    temp_quantity: float = 1.0

    # --- Checkout State ---
    checkout_step: str = "form"
    checkout_name: str = ""
    checkout_address: str = ""
    checkout_phone: str = ""
    checkout_payment_method: str = "Cash on Delivery"
    last_order_id: str = ""

    # --- Payment Inputs & Errors ---
    card_number: str = ""
    card_expiry: str = ""
    card_cvv: str = ""
    gcash_number: str = ""
    error_card_number: str = ""
    error_card_expiry: str = ""
    error_card_cvv: str = ""
    error_gcash: str = ""

    # --- Order Tab State ---
    current_order_tab: str = "To Pay"
    current_page: int = 1

    # --- Admin Inventory Pagination ---
    admin_inventory_page: int = 1

    # --- Admin Gallery Pagination ---
    admin_gallery_page: int = 1

    # --- Admin Orders Pagination ---
    admin_orders_page: int = 1

    # ================= HELPER: Create Notification =================
    def _create_notification(self, session, username: str, title: str, content: str):
        notif = Notification(
            username=username,
            title=title,
            content=content,
            created_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )
        session.add(notif)

    # ================= EXPLICIT SETTERS =================
    def set_login_username(self, value: str): self.login_username = value
    def set_login_password(self, value: str): self.login_password = value
    def set_signup_username(self, value: str): self.signup_username = value
    def set_signup_password(self, value: str): self.signup_password = value
    def set_is_google_open(self, value: bool): self.is_google_open = value

    def toggle_signup_mode(self):
        self.is_signup_mode = not self.is_signup_mode
        self.login_error = ""
        self.signup_error = ""
        self.login_success = ""

    def set_admin_search(self, value: str):
        self.admin_search = value
        self.admin_inventory_page = 1
    def set_store_search(self, value: str): self.store_search = value

    def toggle_sidebar(self):
        self.is_sidebar_open = not self.is_sidebar_open

    def set_is_sidebar_open(self, value: bool):
        self.is_sidebar_open = value

    def close_sidebar(self):
        self.is_sidebar_open = False

    def toggle_mobile_menu(self):
        self.is_mobile_menu_open = not self.is_mobile_menu_open

    def close_mobile_menu(self):
        self.is_mobile_menu_open = False

    def set_is_add_open(self, value: bool):
        self.is_add_open = value
        if not value:
            self.add_name = ""
            self.is_add_dropdown_open = False
            self._uploaded_image_data = ""
            self.add_mode = "product"

    def open_add_item_modal(self):
        self.add_mode = "item"
        self.add_name = ""
        self.is_add_dropdown_open = False
        self._uploaded_image_data = ""
        self.is_add_open = True

    def open_add_product_modal(self):
        self.add_mode = "product"
        self.add_name = ""
        self.is_add_dropdown_open = False
        self._uploaded_image_data = ""
        self.is_add_open = True

    def set_add_name(self, value: str):
        self.add_name = value
        self.is_add_dropdown_open = bool(value)

    # ═══ Handle uploaded image — saves to Reflex upload dir (served at /uploads/...) ═══
    @rx.event
    async def handle_upload_image(self, files: list[rx.UploadFile]):
        if not files:
            return
        file = files[0]
        data = await file.read()
        filename = file.filename or "image.png"
        ext = os.path.splitext(filename)[1].lower()
        if ext not in {".png", ".jpg", ".jpeg", ".gif", ".webp"}:
            ext = ".png"

        def _write() -> str:
            upload_dir = rx.get_upload_dir()
            os.makedirs(upload_dir, exist_ok=True)
            fname = f"img_{int(datetime.now().timestamp() * 1000)}_{os.urandom(3).hex()}{ext}"
            with open(os.path.join(upload_dir, fname), "wb") as f:
                f.write(data)
            return fname

        self._uploaded_image_data = await asyncio.to_thread(_write)

        if not self.add_name:
            clean = (
                os.path.splitext(os.path.basename(filename))[0]
                .replace("_", " ")
                .replace("-", " ")
                .title()
            )
            if clean:
                self.add_name = clean
                self.is_add_dropdown_open = False

    # ═══ Preview — ADD ITEM uses only uploaded image; ADD PRODUCT falls back to matched ═══
    @rx.var
    def add_preview_image(self) -> str:
        if self.add_mode == "item":
            return self._uploaded_image_data
        if self._uploaded_image_data:
            return self._uploaded_image_data
        return self.add_matched_image

    # --- Cancel Order Modal Handlers ---
    def open_cancel_modal(self, order_id: int):
        self.cancel_order_id = int(order_id)
        self.is_cancel_open = True

    def close_cancel_modal(self):
        self.is_cancel_open = False
        self.cancel_order_id = 0

    # ═══ Auto-match image — removed (no asset images) ═══
    @rx.var
    def add_matched_image(self) -> str:
        return ""

    # ═══ Toggle Availability ═══
    async def toggle_availability(self, name: str):
        async with rx.asession() as session:
            product = (await session.exec(select(Product).where(Product.name == name))).first()

            if product:
                if product.is_archived or product.stock <= 0:
                    product.is_archived = False
                    if product.stock <= 0:
                        product.stock = 10
                    product.status_tag = self._get_auto_tag(product.stock)
                else:
                    product.is_archived = True
                    product.stock = 0
                    product.status_tag = "Out of Stock"
                session.add(product)
            else:
                new_product = Product(
                    name=name,
                    description="",
                    price=0.0,
                    stock=10,
                    image_url="",
                    is_archived=False,
                    status_tag="Normal",
                    is_gallery_only=True
                )
                session.add(new_product)

            await session.commit()

        await self._load_data_internal()
        yield
        yield rx.toast.info(f"Updated availability for {name}")

    # ═══ Filter for Dropdown (legacy) ═══
    @rx.var
    def filtered_available_fruits(self) -> List[str]:
        return [p.name for p in self._products if not p.is_archived]

    # ═══ Dropdown options for Add Product modal (DB products only) ═══
    @rx.var
    def add_modal_dropdown_options(self) -> List[Dict[str, str]]:
        seen = set()
        options = []

        for p in self._products:
            if p.name.lower() in seen:
                continue
            is_avail = bool(p.image_url) and (not p.is_archived) and (p.stock > 0)
            options.append({
                "name": p.name,
                "image": p.image_url if p.image_url else "",
                "is_available": "1" if is_avail else "0",
            })
            seen.add(p.name.lower())

        return options

    @rx.var
    def filtered_add_modal_options(self) -> List[Dict[str, str]]:
        opts = self.add_modal_dropdown_options
        if not self.add_name:
            return opts
        typed = self.add_name.lower().replace(" ", "")
        return [o for o in opts if typed in o["name"].lower().replace(" ", "")]

    @rx.var
    def add_name_is_available(self) -> bool:
        """True only if typed fruit exists in 'Available Fruits Today' and is available."""
        typed = self.add_name.strip().lower()
        if not typed:
            return False
        for p in self._products:
            if p.name.strip().lower() == typed:
                # Must have an uploaded gallery image and be active/in-stock
                return bool(p.image_url) and (not p.is_archived) and (p.stock > 0)
        return False

    # ═══ Gallery Items — only user-uploaded items ═══
    @rx.var
    def gallery_items(self) -> List[Dict[str, Any]]:
        items = []
        for p in self._products:
            if not p.image_url:
                continue
            is_avail = (not p.is_archived) and (p.stock > 0)
            items.append({
                "image": p.image_url,
                "name": p.name,
                "is_available": is_avail,
            })
        return items

    def select_fruit_from_dropdown(self, name: str):
        self.add_name = name
        self.is_add_dropdown_open = False

    def set_is_edit_open(self, value: bool): self.is_edit_open = value
    def set_is_logout_open(self, value: bool): self.is_logout_open = value
    def set_is_delete_open(self, value: bool): self.is_delete_open = value
    def set_is_checkout_open(self, value: bool): self.is_checkout_open = value
    def set_edit_name(self, value: str): self.edit_name = value
    def set_edit_description(self, value: str): self.edit_description = value
    def set_edit_price(self, value: str): self.edit_price = value

    def set_edit_stock(self, value: str):
        self.edit_stock = value
        try:
            self.edit_tag = self._get_auto_tag(float(value))
        except ValueError:
            pass

    def set_edit_tag(self, value: str): self.edit_tag = value

    def set_current_order_tab(self, tab: str):
        self.current_order_tab = tab
        self.current_page = 1

    def next_page(self):
        if self.current_page < self.total_pages:
            self.current_page += 1

    def prev_page(self):
        if self.current_page > 1:
            self.current_page -= 1

    def next_admin_inventory_page(self):
        if self.admin_inventory_page < self.admin_inventory_total_pages:
            self.admin_inventory_page += 1

    def prev_admin_inventory_page(self):
        if self.admin_inventory_page > 1:
            self.admin_inventory_page -= 1

    def next_admin_gallery_page(self):
        if self.admin_gallery_page < self.admin_gallery_total_pages:
            self.admin_gallery_page += 1

    def prev_admin_gallery_page(self):
        if self.admin_gallery_page > 1:
            self.admin_gallery_page -= 1

    def next_admin_orders_page(self):
        if self.admin_orders_page < self.admin_orders_total_pages:
            self.admin_orders_page += 1

    def prev_admin_orders_page(self):
        if self.admin_orders_page > 1:
            self.admin_orders_page -= 1

    # --- Add to Cart Modal Handlers ---
    async def open_add_to_cart_modal(self, product_id: int):
        async with rx.asession() as session:
            product = await session.get(Product, product_id)
            if product and not product.is_archived and product.stock > 0:
                self.selected_product_id = product.id
                self.selected_product_name = product.name
                self.selected_product_price = product.price
                self.selected_product_stock = product.stock
                self.selected_product_image_url = product.image_url
                self.temp_quantity = 1
                self.is_add_to_cart_open = True
            elif product and product.stock <= 0:
                self.cart_alert_status = "error"
                self.cart_alert_message = "This item is currently out of stock."

    def close_add_to_cart_modal(self):
        self.is_add_to_cart_open = False
        self.selected_product_id = 0

    def inc_temp_qty(self):
        if self.temp_quantity + 0.5 <= self.selected_product_stock:
            self.temp_quantity += 0.5

    def dec_temp_qty(self):
        if self.temp_quantity > 0.5:
            self.temp_quantity -= 0.5

    async def confirm_add_to_cart(self):
        if self.selected_product_id == 0:
            return

        current_qty = self.cart.get(self.selected_product_id, 0)
        if current_qty + self.temp_quantity > self.selected_product_stock:
            self.is_add_to_cart_open = False
            self.cart_alert_status = "error"
            self.cart_alert_message = f"Cannot exceed available stock ({self.selected_product_stock})."
            yield
            await asyncio.sleep(2)
            self.cart_alert_status = ""
            return

        self.cart[self.selected_product_id] = current_qty + self.temp_quantity

        if self.selected_product_id not in self.selected_cart_ids:
            self.selected_cart_ids.append(self.selected_product_id)

        self.is_add_to_cart_open = False
        self.cart_alert_status = "success"
        self.cart_alert_message = f"Added {self.temp_quantity:g} kg of {self.selected_product_name} to basket!"
        yield
        await asyncio.sleep(2)
        self.cart_alert_status = ""

    # ═══ Checkbox Selection Handlers ═══
    async def toggle_item_selection(self, product_id: int):
        if product_id in self.selected_cart_ids:
            self.selected_cart_ids.remove(product_id)
        else:
            self.selected_cart_ids.append(product_id)
        yield

    async def toggle_select_all(self, is_checked: bool):
        if is_checked:
            product_map = {p.id: p for p in self._products}
            self.selected_cart_ids = [
                pid for pid in self.cart.keys()
                if pid in product_map and product_map[pid].stock > 0
            ]
        else:
            self.selected_cart_ids = []
        yield

    @rx.var
    def is_all_selected(self) -> bool:
        if not self.cart:
            return False
        product_map = {p.id: p for p in self._products}
        in_stock_ids = [pid for pid in self.cart.keys() if pid in product_map and product_map[pid].stock > 0]
        if not in_stock_ids:
            return False
        return all(pid in self.selected_cart_ids for pid in in_stock_ids)

    def set_is_rate_open(self, value: bool):
        self.is_rate_open = value
        if not value:
            self.rating_value = 0
            self.rating_order_id = 0

    def open_rate_modal(self, order_id: int):
        self.rating_order_id = int(order_id)
        self.rating_value = 0
        self.is_rate_open = True

    def close_rate_modal(self):
        self.is_rate_open = False
        self.rating_value = 0
        self.rating_order_id = 0

    def set_rating_value(self, value: int):
        self.rating_value = int(value)

    async def submit_rating(self):
        if self.rating_value < 1 or self.rating_order_id == 0:
            yield
            return
        order_id = self.rating_order_id
        rating = self.rating_value
        self.is_rate_open = False
        self.rating_value = 0
        self.rating_order_id = 0
        async with rx.asession() as session:
            order = await session.get(Order, order_id)
            if order:
                order.rating = rating
                order.status = "Complete"
                session.add(order)
                await session.commit()
        await self._load_data_internal()
        yield
        yield rx.toast.success("Thank you for your rating!")

    def set_is_contact_open(self, value: bool):
        self.is_contact_open = value
        if not value:
            self.contact_message = ""
            self.contact_order_id = 0

    def open_contact_modal(self, order_id: int):
        self.contact_order_id = int(order_id)
        self.contact_message = ""
        self.is_contact_open = True

    def close_contact_modal(self):
        self.is_contact_open = False
        self.contact_message = ""
        self.contact_order_id = 0

    def set_contact_message(self, value: str):
        self.contact_message = value

    async def send_message(self, form_data: dict = None):
        if not self.contact_message.strip():
            yield rx.toast.error("Message cannot be empty.")
            return

        target_order_id = self.active_chat_order_id if self.active_chat_order_id > 0 else self.contact_order_id

        if target_order_id == 0:
            return

        async with rx.asession() as session:
            new_msg = Message(
                order_id=target_order_id,
                username=self.username,
                content=self.contact_message.strip(),
                created_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            )
            session.add(new_msg)
            await session.commit()

        self.is_contact_open = False
        self.contact_message = ""

        if self.active_chat_order_id == 0:
            self.contact_order_id = 0

        await self._load_data_internal()
        yield
        yield rx.toast.success("Message sent to seller!")

    def set_is_reply_open(self, value: bool):
        self.is_reply_open = value
        if not value:
            self.reply_content = ""
            self.reply_message_id = 0

    def open_reply_modal(self, msg_id: int, existing_reply: str):
        self.reply_message_id = msg_id
        self.reply_content = existing_reply
        self.is_reply_open = True

    def close_reply_modal(self):
        self.is_reply_open = False
        self.reply_content = ""
        self.reply_message_id = 0

    def set_reply_content(self, value: str):
        self.reply_content = value

    async def submit_reply(self):
        if not self.reply_content.strip():
            yield rx.toast.error("Reply cannot be empty.")
            return
        async with rx.asession() as session:
            msg = await session.get(Message, self.reply_message_id)
            if msg:
                msg.reply = self.reply_content.strip()
                msg.replied_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                session.add(msg)
                await session.commit()

        self.is_reply_open = False
        self.reply_content = ""
        self.reply_message_id = 0
        await self._load_data_internal()
        yield
        yield rx.toast.success("Reply sent to buyer!")

    def _get_auto_tag(self, stock: float) -> str:
        if stock <= 0: return "Out of Stock"
        if stock <= 5: return "Low Stock"
        elif stock >= 50: return "Overstock"
        return "Normal"

    def set_checkout_name(self, val: str): self.checkout_name = val
    def set_checkout_address(self, val: str): self.checkout_address = val
    def set_checkout_phone(self, val: str): self.checkout_phone = val
    def set_checkout_payment_method(self, val: str): self.checkout_payment_method = val

    def set_card_number(self, val: str):
        self.card_number = val
        self.error_card_number = ""

    def set_card_expiry(self, val: str):
        self.card_expiry = val
        self.error_card_expiry = ""

    def set_card_cvv(self, val: str):
        self.card_cvv = val
        self.error_card_cvv = ""

    def set_gcash_number(self, val: str):
        self.gcash_number = val
        self.error_gcash = ""

    def open_checkout(self):
        if self.selected_cart_count == 0:
            return rx.toast.error("Please select items to checkout.")
        if self.cart_has_out_of_stock:
            return rx.toast.error("Remove out-of-stock items from selection to proceed.")

        self.checkout_step = "form"
        self.is_checkout_open = True
        self.card_number = ""
        self.card_expiry = ""
        self.card_cvv = ""
        self.gcash_number = ""
        self.error_card_number = ""
        self.error_card_expiry = ""
        self.error_card_cvv = ""
        self.error_gcash = ""

    def close_checkout(self):
        self.is_checkout_open = False
        self.checkout_step = "form"

    def fill_admin_demo(self):
        self.login_username = "admin@gmail.com"
        self.login_password = "admin123"
        self.login_error = ""
        self.login_success = ""
        self.is_signup_mode = False

    def fill_user_demo(self):
        self.login_username = "customer@gmail.com"
        self.login_password = "user12345"
        self.login_error = ""
        self.login_success = ""
        self.is_signup_mode = False

    def login_with_google(self):
        self.login_error = ""
        self.login_success = ""
        self.is_google_open = True

    async def select_google_account(self, email: str, name: str):
        self.is_google_open = False
        self.auth_loading_status = "loading"
        yield
        await asyncio.sleep(1.5)
        self.auth_loading_status = "success"
        self._set_logged_in("user", name)
        self.username = email
        yield
        await asyncio.sleep(1.5)
        self.auth_loading_status = ""
        yield rx.redirect("/store")

    async def login(self):
        email = self.login_username.strip()
        pwd = self.login_password.strip()

        self.login_error = ""
        self.login_success = ""

        if not _is_valid_email(email):
            if "@" not in email:
                self.login_error = f"Please enter a valid email (e.g., {email}@gmail.com)."
            else:
                self.login_error = "Please enter a valid email address."
            yield
            return

        self.auth_loading_status = "loading"
        yield
        await asyncio.sleep(0.5)

        is_valid = False
        role = "user"
        name = ""

        if email == "admin@gmail.com" and pwd == "admin123":
            is_valid, role, name = True, "admin", "Admin"
        elif email == "customer@gmail.com" and pwd == "user12345":
            is_valid, role, name = True, "user", "Customer"
        else:
            db_password_hash = None
            db_role = None
            db_username = None
            async with rx.asession() as session:
                db_user = (await session.exec(select(User).where(User.username == email))).first()
                if db_user:
                    db_password_hash = db_user.password
                    db_role = db_user.role
                    db_username = db_user.username

            if db_password_hash:
                pwd_ok = await asyncio.to_thread(verify_password, pwd, db_password_hash)
                if pwd_ok:
                    is_valid, role, name = True, db_role, db_username

        if not is_valid:
            self.login_error = "Invalid email or password."
            self.auth_loading_status = "error"
            yield
            await asyncio.sleep(2)
            self.auth_loading_status = ""
            yield
            return

        self.auth_loading_status = "success"
        self._set_logged_in(role, name)
        yield
        await asyncio.sleep(1.5)
        self.auth_loading_status = ""
        yield

        if role == "admin":
            yield rx.redirect("/admin")
        else:
            yield rx.redirect("/store")

    async def signup(self):
        email = self.signup_username.strip()
        pwd = self.signup_password.strip()

        self.signup_error = ""

        if not _is_valid_email(email):
            if "@" not in email:
                self.signup_error = f"Please enter a valid email (e.g., {email}@gmail.com)."
            else:
                self.signup_error = "Please enter a valid email address."
            yield
            return

        if len(pwd) < 8:
            self.signup_error = "Password must be at least 8 characters."
            yield
            return

        self.auth_loading_status = "loading"
        yield
        await asyncio.sleep(3)

        async with rx.asession() as session:
            existing = (await session.exec(select(User).where(User.username == email))).first()
            if existing:
                self.signup_error = "Email is already registered."
                self.auth_loading_status = "error"
                yield
                await asyncio.sleep(2)
                self.auth_loading_status = ""
                yield
                return

        hashed_pwd = await asyncio.to_thread(hash_password, pwd)
        async with rx.asession() as session:
            new_user = User(username=email, password=hashed_pwd, role="user")
            session.add(new_user)
            await session.commit()

        self.auth_loading_status = "success"
        self.is_signup_mode = False
        self.login_username = email
        self.login_password = ""
        self.login_success = "Account created! Please log in."
        self.signup_username = ""
        self.signup_password = ""
        yield
        await asyncio.sleep(1.5)
        self.auth_loading_status = ""
        yield

    def _set_logged_in(self, role: str, name: str):
        self.is_authenticated = True
        self.role = role
        self.username = name
        self.login_error = ""
        self.login_success = ""
        self.signup_error = ""
        self.login_password = ""
        self.signup_password = ""

    def confirm_logout(self):
        self.is_logout_open = False
        self.is_authenticated = False
        self.role = ""
        self.username = ""
        self.last_order_message = ""
        self.login_success = ""
        return rx.redirect("/login")

    async def check_admin_auth(self):
        if not self.is_authenticated:
            yield rx.redirect("/login")
            return
        if self.role != "admin":
            yield rx.redirect("/store")
            return
        await self._load_data_internal()
        yield

    async def check_user_auth(self):
        if not self.is_authenticated:
            yield rx.redirect("/login")
            return
        if self.role == "admin":
            yield rx.redirect("/admin")
            return
        await self._load_data_internal()
        yield

    async def _load_data_internal(self):
        global _SCHEMA_READY, _MIGRATION_DONE
        async with rx.asession() as session:
            # Ensure is_archived exists on existing SQLite tables (no data loss)
            if not _SCHEMA_READY:
                for tbl in ("message", "notification"):
                    try:
                        res = await session.execute(text(f"PRAGMA table_info({tbl})"))
                        cols = [row[1] for row in res.fetchall()]
                        if "is_archived" not in cols:
                            await session.execute(
                                text(f"ALTER TABLE {tbl} ADD COLUMN is_archived BOOLEAN DEFAULT 0")
                            )
                    except Exception:
                        pass
                await session.commit()
                _SCHEMA_READY = True

            new_products = list((await session.exec(select(Product).order_by(Product.id.desc()))).all())

            # Auto-sync status_tag with actual stock quantity
            tags_changed = False
            for p in new_products:
                auto_tag = self._get_auto_tag(p.stock)
                if p.status_tag != auto_tag:
                    p.status_tag = auto_tag
                    session.add(p)
                    tags_changed = True
            if tags_changed:
                await session.commit()

            new_orders = list((await session.exec(select(Order).order_by(Order.id.desc()))).all())
            new_all_messages = list((await session.exec(select(Message).order_by(Message.id.desc()))).all())

            # One-time migration: normalize image_url to plain filename
            if not _MIGRATION_DONE:
                migrated = False
                for p in new_products:
                    if not p.image_url:
                        continue
                    if p.image_url.startswith("data:image/"):
                        p.image_url = await self._save_data_uri_to_file(p.image_url)
                        session.add(p)
                        migrated = True
                    elif 'getBackendURL(env.UPLOAD)+"/' in p.image_url:
                        p.image_url = p.image_url.split('getBackendURL(env.UPLOAD)+"/', 1)[1].rstrip('")')
                        session.add(p)
                        migrated = True
                    elif "/uploads/" in p.image_url:
                        p.image_url = p.image_url.split("/uploads/", 1)[1]
                        session.add(p)
                        migrated = True
                    elif "/_upload/" in p.image_url:
                        p.image_url = p.image_url.split("/_upload/", 1)[1]
                        session.add(p)
                        migrated = True
                    elif p.image_url.startswith("/"):
                        p.image_url = p.image_url.lstrip("/")
                        session.add(p)
                        migrated = True
                if migrated:
                    await session.commit()
                _MIGRATION_DONE = True

            if _lists_differ(self._products, new_products):
                self._products = new_products
            if _lists_differ(self._orders, new_orders):
                self._orders = new_orders
            if _lists_differ(self._all_messages, new_all_messages):
                self._all_messages = new_all_messages

            if self.username:
                new_my_orders = list(
                    (await session.exec(select(Order).where(Order.username == self.username).order_by(Order.id.desc()))).all()
                )
                new_my_messages = list(
                    (await session.exec(
                        select(Message)
                        .where(Message.username == self.username, Message.is_archived == False)
                        .order_by(Message.id.desc())
                    )).all()
                )
                new_my_notifications = list(
                    (await session.exec(
                        select(Notification)
                        .where(
                            ((Notification.username == self.username) | (Notification.username == "all")),
                            Notification.is_archived == False,
                        )
                        .order_by(Notification.id.desc())
                        .limit(50)
                    )).all()
                )
                new_archived_messages = list(
                    (await session.exec(
                        select(Message)
                        .where(Message.username == self.username, Message.is_archived == True)
                        .order_by(Message.id.desc())
                    )).all()
                )
                new_archived_notifications = list(
                    (await session.exec(
                        select(Notification)
                        .where(
                            ((Notification.username == self.username) | (Notification.username == "all")),
                            Notification.is_archived == True,
                        )
                        .order_by(Notification.id.desc())
                        .limit(50)
                    )).all()
                )
                if _lists_differ(self._my_orders, new_my_orders):
                    self._my_orders = new_my_orders
                if _lists_differ(self._my_messages, new_my_messages):
                    self._my_messages = new_my_messages
                if _lists_differ(self._my_notifications, new_my_notifications):
                    self._my_notifications = new_my_notifications
                if _lists_differ(self._archived_my_messages, new_archived_messages):
                    self._archived_my_messages = new_archived_messages
                if _lists_differ(self._archived_my_notifications, new_archived_notifications):
                    self._archived_my_notifications = new_archived_notifications
            else:
                if self._my_orders:
                    self._my_orders = []
                if self._my_messages:
                    self._my_messages = []
                if self._my_notifications:
                    self._my_notifications = []
                if self._archived_my_messages:
                    self._archived_my_messages = []
                if self._archived_my_notifications:
                    self._archived_my_notifications = []

    async def load_data(self):
        await self._load_data_internal()
        yield

    @rx.var
    def my_messages_with_details(self) -> List[Dict[str, Any]]:
        msgs = []
        for msg in self._my_messages:
            order = next((o for o in self._my_orders if o.id == msg.order_id), None)
            items_summary = order.items_summary if order else "Unknown Items"
            msgs.append({
                "id": msg.id,
                "order_id": msg.order_id,
                "content": msg.content,
                "created_at": msg.created_at,
                "items_summary": items_summary,
                "reply": msg.reply,
                "replied_at": msg.replied_at
            })
        return msgs

    @rx.var
    def filtered_admin_products(self) -> List[Dict[str, Any]]:
        base = [p for p in self._products if not p.is_gallery_only]
        q = self.admin_search.strip().lower()
        if q:
            base = [
                p for p in base
                if q in p.name.lower()
                or q in p.description.lower()
                or q in self._get_auto_tag(p.stock).lower()
            ]
        return [
            {
                "id": p.id,
                "name": p.name,
                "description": p.description,
                "price": p.price,
                "stock": p.stock,
                "image_url": p.image_url,
                "status_tag": self._get_auto_tag(p.stock),
                "is_archived": p.is_archived,
            }
            for p in base
        ]

    @rx.var
    def filtered_store_products(self) -> List[Product]:
        q = self.store_search.strip().lower()
        active = [p for p in self._products if not p.is_archived and not p.is_gallery_only]
        if q:
            active = [p for p in active if q in p.name.lower() or q in p.description.lower()]
        return active

    @rx.var
    def store_products_with_stats(self) -> List[Dict[str, Any]]:
        q = self.store_search.strip().lower()
        active_products = [p for p in self._products if not p.is_archived and not p.is_gallery_only]

        if q:
            active_products = [p for p in active_products if q in p.name.lower() or q in p.description.lower()]

        result = []
        for p in active_products:
            total_sold = 0
            ratings = []

            for order in self._orders:
                if order.status == "Cancelled":
                    continue

                raw_items = json.loads(order.items_json) if order.items_json else []
                for item in raw_items:
                    if item.get("name") == p.name:
                        total_sold += item.get("qty", 0)
                        if order.rating and order.rating > 0:
                            ratings.append(order.rating)
                        break

            avg_rating = sum(ratings) / len(ratings) if ratings else 0.0
            review_count = len(ratings)

            result.append({
                "id": p.id,
                "name": p.name,
                "description": p.description,
                "price": p.price,
                "stock": p.stock,
                "image_url": p.image_url,
                "status_tag": self._get_auto_tag(p.stock),
                "total_sold": total_sold,
                "avg_rating": round(avg_rating, 1),
                "review_count": review_count
            })
        return result

    @rx.var
    def low_stock_products(self) -> List[Product]:
        return [
            p for p in self._products
            if self._get_auto_tag(p.stock) == "Low Stock" and not p.is_archived
        ]

    @rx.var
    def out_of_stock_products(self) -> List[Product]:
        return [
            p for p in self._products
            if self._get_auto_tag(p.stock) == "Out of Stock" and not p.is_archived
        ]

    @rx.var
    def recent_orders(self) -> List[Order]:
        return self._orders[:5]

    @rx.var
    def total_products_count(self) -> int: return len(self._products)

    @rx.var
    def low_stock_count(self) -> int: return len(self.low_stock_products)

    @rx.var
    def out_of_stock_count(self) -> int: return len(self.out_of_stock_products)

    @rx.var
    def total_orders_count(self) -> int: return len(self._orders)

    @rx.var
    def total_revenue(self) -> str: return f"{sum(o.total_price for o in self._orders):,.2f}"

    # ================= ADMIN CRUD =================
    async def add_product(self, form_data: dict):
        try:
            name = form_data.get("name", "").strip()
            if self.add_mode == "item":
                desc = form_data.get("description", "").strip() or "Available Today"
                price = float(form_data.get("price", 0) or 0)
                stock = float(form_data.get("stock", 10) or 10)
            else:
                desc = form_data.get("description", "").strip()
                price = float(form_data.get("price", 0))
                stock = float(form_data.get("stock", 0))

            uploaded_or_matched = self._uploaded_image_data

            if not name or price < 0 or stock < 0:
                yield rx.toast.error("Please enter valid product details.")
                return
        except ValueError:
            yield rx.toast.error("Price and Stock must be valid numbers.")
            return

        tag = self._get_auto_tag(stock)
        async with rx.asession() as session:
            existing = (await session.exec(select(Product).where(Product.name.ilike(name)))).first()

            if self.add_mode == "product":
                # Must already exist in Available Fruits Today (has image, active, in stock)
                if not existing or not existing.image_url or existing.is_archived or existing.stock <= 0:
                    yield rx.toast.error(
                        f"'{name}' is not in 'Available Fruits Today'. Please click ADD ITEM first to add it."
                    )
                    return

                existing.description = desc
                existing.price = price
                existing.stock += stock
                existing.is_archived = False
                existing.status_tag = self._get_auto_tag(existing.stock)
                existing.is_gallery_only = False
                session.add(existing)

                self._create_notification(
                    session, "all", "New Item Alert! 🎉",
                    f"A new fruit '{name}' is now available for ₱{price:.2f}!"
                )
            else:
                # ADD ITEM mode (gallery quick add)
                if existing:
                    existing.description = desc
                    existing.price = price
                    existing.stock += stock
                    if uploaded_or_matched:
                        existing.image_url = uploaded_or_matched
                    existing.is_archived = False
                    existing.status_tag = self._get_auto_tag(existing.stock)
                    session.add(existing)
                else:
                    new_item = Product(
                        name=name,
                        description=desc,
                        price=price,
                        stock=stock,
                        image_url=uploaded_or_matched,
                        is_archived=False,
                        status_tag=tag,
                        is_gallery_only=True
                    )
                    session.add(new_item)

            if self.add_mode == "product":
                self._create_notification(session, "all", "New Item Alert! 🎉", f"A new fruit '{name}' is now available for ₱{price:.2f}!")
            await session.commit()

        self.is_add_open = False
        self.add_name = ""
        self.is_add_dropdown_open = False
        self._uploaded_image_data = ""
        self.add_mode = "product"
        await self._load_data_internal()
        yield
        yield rx.toast.success(f"Added '{name}' to inventory.")

    def open_edit_modal(self, product_id: int):
        for p in self._products:
            if p.id == product_id:
                self.edit_id = p.id
                self.edit_name = p.name
                self.edit_description = p.description
                self.edit_price = str(p.price)
                self.edit_stock = str(p.stock)
                self.edit_tag = p.status_tag
                self.edit_image_url = p.image_url
                self.is_edit_open = True
                break

    async def save_edit(self):
        try:
            price = float(self.edit_price)
            stock = float(self.edit_stock)
            if not self.edit_name.strip() or price < 0 or stock < 0:
                yield rx.toast.error("Please enter valid product details.")
                return
        except ValueError:
            yield rx.toast.error("Price and Stock must be valid numbers.")
            return
        async with rx.asession() as session:
            product = await session.get(Product, self.edit_id)
            if product:
                old_stock = product.stock
                product.name = self.edit_name.strip()
                product.description = self.edit_description.strip()
                product.price = price
                product.stock = stock
                product.image_url = self.edit_image_url
                product.status_tag = self._get_auto_tag(stock)
                session.add(product)

                if old_stock <= 0 and stock > 0:
                    self._create_notification(session, "all", "Restock Alert! 🍎", f"'{product.name}' is back in stock!")
                elif stock <= 0 and old_stock > 0:
                    self._create_notification(session, "all", "Out of Stock ⚠️", f"'{product.name}' is now out of stock.")
                elif stock <= 5 and old_stock > 5:
                    self._create_notification(session, "all", "Low Stock Alert ⚠️", f"'{product.name}' is running low on stock. Grab yours now!")

                await session.commit()
        self.is_edit_open = False
        await self._load_data_internal()
        yield
        yield rx.toast.success("Product updated successfully.")

    async def toggle_archive(self, product_id: int):
        status = "updated"
        async with rx.asession() as session:
            product = await session.get(Product, product_id)
            if product:
                product.is_archived = not product.is_archived
                session.add(product)
                await session.commit()
                status = "archived" if product.is_archived else "restored"
        await self._load_data_internal()
        yield
        yield rx.toast.info(f"Product {status}.")

    def prompt_delete(self, product_id: int, product_name: str):
        self.delete_target_id = product_id
        self.delete_target_name = product_name
        self.is_delete_open = True

    async def confirm_delete(self):
        async with rx.asession() as session:
            product = await session.get(Product, self.delete_target_id)
            if product:
                await session.delete(product)
                await session.commit()
        self.is_delete_open = False
        await self._load_data_internal()
        yield
        yield rx.toast.warning(f"Deleted '{self.delete_target_name}'.")

    async def set_stock_tag(self, product_id: int, new_tag: str = ""):
        # Manual override is ignored — tag is always derived from stock quantity
        auto_tag = "Normal"
        async with rx.asession() as session:
            product = await session.get(Product, product_id)
            if product:
                product.status_tag = self._get_auto_tag(product.stock)
                auto_tag = product.status_tag
                session.add(product)
                await session.commit()
        await self._load_data_internal()
        yield
        yield rx.toast.info(f"Stock tag auto-updated to {auto_tag}.")

    # ================= SHOPPING CART =================
    async def add_to_cart(self, product_id: int):
        self.last_order_message = ""
        async with rx.asession() as session:
            product = await session.get(Product, product_id)
            if not product or product.is_archived or product.stock <= 0:
                self.cart_alert_status = "error"
                self.cart_alert_message = "Item is no longer available or out of stock."
                yield
                await asyncio.sleep(2)
                self.cart_alert_status = ""
                return
            current_qty = self.cart.get(product_id, 0)
            if current_qty + 0.5 > product.stock:
                self.cart_alert_status = "error"
                self.cart_alert_message = f"Cannot exceed available stock ({product.stock:g} kg)."
                yield
                await asyncio.sleep(2)
                self.cart_alert_status = ""
                return
            self.cart[product_id] = current_qty + 0.5
            if product_id not in self.selected_cart_ids:
                self.selected_cart_ids.append(product_id)
            self.cart_alert_status = "success"
            self.cart_alert_message = f"Added 0.5 kg of {product.name} to basket!"
            yield
            await asyncio.sleep(2)
            self.cart_alert_status = ""

    async def increment_cart(self, product_id: int):
        self.last_order_message = ""
        async with rx.asession() as session:
            product = await session.get(Product, product_id)
            if not product or product.is_archived or product.stock <= 0:
                self.cart_alert_status = "error"
                self.cart_alert_message = "Item is no longer available or out of stock."
                yield
                await asyncio.sleep(2)
                self.cart_alert_status = ""
                return
            current_qty = self.cart.get(product_id, 0)
            if current_qty + 1 > product.stock:
                self.cart_alert_status = "error"
                self.cart_alert_message = f"Cannot exceed available stock ({product.stock})."
                yield
                await asyncio.sleep(2)
                self.cart_alert_status = ""
                return
            self.cart[product_id] = current_qty + 1
            if product_id not in self.selected_cart_ids:
                self.selected_cart_ids.append(product_id)
            self.cart_alert_status = "success"
            self.cart_alert_message = f"Added {product.name} to basket!"
            yield
            await asyncio.sleep(2)
            self.cart_alert_status = ""

    async def decrement_cart(self, product_id: int):
        if product_id in self.cart:
            if self.cart[product_id] > 0.5:
                self.cart[product_id] -= 0.5
            else:
                del self.cart[product_id]
                if product_id in self.selected_cart_ids:
                    self.selected_cart_ids.remove(product_id)
        yield

    def remove_from_cart(self, product_id: int):
        if product_id in self.cart:
            del self.cart[product_id]
            if product_id in self.selected_cart_ids:
                self.selected_cart_ids.remove(product_id)
            return rx.toast.info("Item removed from cart.")

    @rx.var
    def cart_count(self) -> float:
        return sum(self.cart.values(), 0.0)

    @rx.var
    def cart_items_detailed(self) -> List[Dict[str, Any]]:
        items = []
        product_map = {p.id: p for p in self._products}
        for pid, qty in self.cart.items():
            if pid in product_map:
                p = product_map[pid]
                items.append({
                    "id": str(p.id),
                    "name": p.name,
                    "description": p.description,
                    "price": f"₱{p.price:,.2f}/kg",
                    "qty": f"{qty:g} kg",
                    "subtotal": f"₱{p.price * qty:,.2f}",
                    "current_stock": str(p.stock),
                    "is_selected": pid in self.selected_cart_ids,
                    "image_url": p.image_url,
                })
        return items

    @rx.var
    def cart_has_out_of_stock(self) -> bool:
        product_map = {p.id: p for p in self._products}
        for pid, qty in self.cart.items():
            if pid in self.selected_cart_ids and pid in product_map and product_map[pid].stock <= 0:
                return True
        return False

    @rx.var
    def selected_cart_total(self) -> str:
        total = 0.0
        product_map = {p.id: p for p in self._products}
        for pid, qty in self.cart.items():
            if pid in self.selected_cart_ids and pid in product_map:
                total += product_map[pid].price * qty
        return f"₱{total:,.2f}"

    @rx.var
    def selected_cart_count(self) -> float:
        return sum((qty for pid, qty in self.cart.items() if pid in self.selected_cart_ids), 0.0)

    # ================= CHECKOUT =================
    async def place_order(self):
        if not self.checkout_name.strip() or not self.checkout_address.strip() or not self.checkout_phone.strip():
            yield rx.toast.error("Please fill in all shipping details.")
            return
        if self.selected_cart_count == 0:
            yield rx.toast.error("Please select at least one item to checkout.")
            return
        if self.checkout_payment_method != "Cash on Delivery":
            self.checkout_step = "payment"
            yield
            return
        yield AppState.finalize_order

    async def process_payment(self):
        is_valid = True
        if self.checkout_payment_method == "Credit Card":
            if not self.card_number.strip():
                self.error_card_number = "Card number is required."
                is_valid = False
            if not self.card_expiry.strip():
                self.error_card_expiry = "Expiry date is required."
                is_valid = False
            if not self.card_cvv.strip():
                self.error_card_cvv = "CVV is required."
                is_valid = False
        elif self.checkout_payment_method == "GCash":
            if not self.gcash_number.strip():
                self.error_gcash = "GCash number is required."
                is_valid = False
        if not is_valid:
            yield
            return
        self.checkout_step = "processing"
        yield
        await asyncio.sleep(2)
        yield AppState.finalize_order

    async def finalize_order(self):
        async with rx.asession() as session:
            for pid, qty in self.cart.items():
                if pid in self.selected_cart_ids:
                    product = await session.get(Product, pid)
                    if not product or product.is_archived or product.stock < qty:
                        self.checkout_step = "form"
                        yield rx.toast.error(f"Insufficient stock for {product.name if product else 'item'}.")
                        return

        import random
        self.last_order_id = f"SHP-{random.randint(100000, 999999)}"

        order_items = []
        product_map = {p.id: p for p in self._products}
        for pid, qty in self.cart.items():
            if pid in self.selected_cart_ids and pid in product_map:
                p = product_map[pid]
                order_items.append({
                    "name": p.name,
                    "qty": qty,
                    "price": p.price,
                    "subtotal": p.price * qty
                })

        async with rx.asession() as session:
            summary_parts = []
            total_cost = 0.0
            for pid, qty in self.cart.items():
                if pid in self.selected_cart_ids:
                    product = await session.get(Product, pid)
                    old_stock = product.stock
                    product.stock -= qty
                    product.status_tag = self._get_auto_tag(product.stock)
                    session.add(product)
                    summary_parts.append(f"{qty:g} kg {product.name}")
                    total_cost += product.price * qty

                    if product.stock <= 0 and old_stock > 0:
                        self._create_notification(session, "all", "Out of Stock ⚠️", f"'{product.name}' just sold out.")
                    elif product.stock <= 5 and old_stock > 5:
                        self._create_notification(session, "all", "Low Stock Alert ⚠️", f"'{product.name}' is running low on stock.")

            initial_status = "To Ship" if self.checkout_payment_method != "Cash on Delivery" else "To Pay"

            new_order = Order(
                username=self.username,
                items_summary=", ".join(summary_parts),
                total_price=total_cost,
                created_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                status=initial_status,
                rating=0,
                shipping_name=self.checkout_name,
                shipping_address=self.checkout_address,
                shipping_phone=self.checkout_phone,
                payment_method=self.checkout_payment_method,
                items_json=json.dumps(order_items)
            )
            session.add(new_order)

            self._create_notification(session, self.username, "Order Placed 🛍️", f"Your order {self.last_order_id} for ₱{total_cost:,.2f} has been placed successfully!")

            await session.commit()

        self.checkout_step = "success"
        self.last_order_message = f"Order {self.last_order_id} placed successfully!"

        for pid in list(self.selected_cart_ids):
            if pid in self.cart:
                del self.cart[pid]
        self.selected_cart_ids = []

        self.checkout_name = ""
        self.checkout_address = ""
        self.checkout_phone = ""
        await self._load_data_internal()
        yield

    async def confirm_checkout(self):
        yield AppState.place_order

    # ================= ADMIN: UPDATE ORDER STATUS =================
    async def update_order_status(self, order_id: int, new_status: str):
        async with rx.asession() as session:
            order = await session.get(Order, order_id)
            if order:
                order.status = new_status
                session.add(order)
                self._create_notification(session, order.username, f"Order #{order_id} Update 📦", f"Your order status has been updated to '{new_status}'.")
                await session.commit()
        await self._load_data_internal()
        yield
        yield rx.toast.success(f"Order #{order_id} status updated to {new_status}.")

    # ================= CUSTOMER: RATE / CANCEL =================
    async def rate_order(self, order_id: int, rating: int):
        async with rx.asession() as session:
            order = await session.get(Order, order_id)
            if order:
                order.rating = rating
                order.status = "Complete"
                session.add(order)
                await session.commit()
        await self._load_data_internal()
        yield
        yield rx.toast.success("Thank you for your rating!")

    async def mark_as_received(self, order_id: int):
        async with rx.asession() as session:
            order = await session.get(Order, order_id)
            if order:
                order.status = "To Rate"
                session.add(order)
                await session.commit()
        await self._load_data_internal()
        yield
        yield rx.toast.success("Order received! You can now rate it.")

    async def cancel_order(self):
        if self.cancel_order_id == 0:
            return

        order_id = self.cancel_order_id
        self.is_cancel_open = False
        self.cancel_order_id = 0

        async with rx.asession() as session:
            order = await session.get(Order, order_id)
            if order:
                raw_items = json.loads(order.items_json) if order.items_json else []
                for item in raw_items:
                    product = (await session.exec(select(Product).where(Product.name == item["name"]))).first()
                    if product:
                        old_stock = product.stock
                        product.stock += item["qty"]
                        product.status_tag = self._get_auto_tag(product.stock)
                        session.add(product)

                        if old_stock <= 0 and product.stock > 0:
                            self._create_notification(session, "all", "Restock Alert! 🍎", f"'{product.name}' is back in stock due to an order cancellation.")

                order.status = "Cancelled"
                order.cancellation_details = f"Cancelled by user on {datetime.now().strftime('%b %d, %Y at %I:%M %p')}"
                session.add(order)
                self._create_notification(session, self.username, f"Order #{order_id} Cancelled ❌", f"You have successfully cancelled your order.")
                await session.commit()
        await self._load_data_internal()
        yield
        yield rx.toast.success(f"Order #{order_id} has been cancelled.")

    # ================= BUY AGAIN =================
    async def buy_again(self, order_id: int):
        async with rx.asession() as session:
            order = await session.get(Order, order_id)
            if order:
                raw_items = json.loads(order.items_json) if order.items_json else []
                added_count = 0
                for item in raw_items:
                    product = (await session.exec(select(Product).where(Product.name == item["name"]))).first()
                    if product and not product.is_archived and product.stock >= item["qty"]:
                        current_qty = self.cart.get(product.id, 0)
                        self.cart[product.id] = current_qty + item["qty"]
                        if product.id not in self.selected_cart_ids:
                            self.selected_cart_ids.append(product.id)
                        added_count += 1
                if added_count > 0:
                    yield rx.redirect("/cart")
                    return
                else:
                    yield rx.toast.error("Items are currently out of stock or unavailable.")
                    return
        yield rx.toast.error("Could not process request.")

    @rx.var
    def my_orders_with_items(self) -> List[Dict[str, Any]]:
        parsed_orders = []
        tab = self.current_order_tab
        for order in self._my_orders:
            raw_items = json.loads(order.items_json) if order.items_json else []
            items_text = ""
            for item in raw_items:
                items_text += f"{item.get('qty', 0):g} kg {item.get('name', '')} - ₱{item.get('subtotal', 0):,.2f}\n"
            payment_status = f"PAID via {order.payment_method}" if order.payment_method != "Cash on Delivery" else "Cash on Delivery"
            if tab == "All":
                show = True
            elif tab == "To Rate":
                show = (order.status == "To Rate") and (order.rating == 0)
            elif tab == "Completed":
                show = order.status == "Complete"
            else:
                show = tab == order.status
            if show:
                parsed_orders.append({
                    "id": order.id,
                    "created_at": order.created_at,
                    "total_price": f"₱{order.total_price:,.2f}",
                    "payment_method": order.payment_method,
                    "payment_status": payment_status,
                    "shipping_name": order.shipping_name,
                    "shipping_address": order.shipping_address,
                    "shipping_phone": order.shipping_phone,
                    "status": order.status,
                    "rating": order.rating,
                    "cancellation_details": order.cancellation_details,
                    "items_display": items_text.strip()
                })
        return parsed_orders

    # ================= PAGINATION HELPERS =================
    @rx.var
    def total_pages(self) -> int:
        total_items = len(self.my_orders_with_items)
        return max(1, math.ceil(total_items / 10))

    @rx.var
    def paginated_my_orders(self) -> List[Dict[str, Any]]:
        start = (self.current_page - 1) * 10
        end = start + 10
        return self.my_orders_with_items[start:end]

    @rx.var
    def admin_inventory_total_pages(self) -> int:
        total_items = len(self.filtered_admin_products)
        return max(1, math.ceil(total_items / 10))

    @rx.var
    def paginated_admin_products(self) -> List[Dict[str, Any]]:
        items = self.filtered_admin_products
        total_pages = max(1, math.ceil(len(items) / 10))
        page = min(max(1, self.admin_inventory_page), total_pages)
        start = (page - 1) * 10
        end = start + 10
        return items[start:end]

    @rx.var
    def admin_gallery_total_pages(self) -> int:
        total_items = len(self.gallery_items)
        return max(1, math.ceil(total_items / 10))

    @rx.var
    def paginated_gallery_items(self) -> List[Dict[str, Any]]:
        items = self.gallery_items
        total_pages = max(1, math.ceil(len(items) / 10))
        page = min(max(1, self.admin_gallery_page), total_pages)
        start = (page - 1) * 10
        end = start + 10
        return items[start:end]

    @rx.var
    def admin_orders_total_pages(self) -> int:
        total_items = len(self._orders)
        return max(1, math.ceil(total_items / 10))

    @rx.var
    def paginated_admin_orders(self) -> List[Order]:
        items = self._orders
        total_pages = max(1, math.ceil(len(items) / 10))
        page = min(max(1, self.admin_orders_page), total_pages)
        start = (page - 1) * 10
        end = start + 10
        return items[start:end]