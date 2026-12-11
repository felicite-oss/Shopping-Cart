import math
import asyncio
import re
import json
import bcrypt
from datetime import datetime
from typing import Dict, List, Any
import reflex as rx
from sqlmodel import select
from .models import Product, Order, User, Message, Notification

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

class AppState(rx.State):
    # --- Predefined Images List ---
    available_images: List[str] = [
        "/Orange.jpg", "/Strawberries.jpg", "/Grapes.jpg", "/Chontaduro.jpg",
        "/Green Ponkan.jpg", "/Yantok.jpg", "/Kamatsile.jpg", "/Macopa.jpg",
        "/Guava.jpg", "/Dalanghita.jpg", "/Suha.jpg", "/Melon.jpg",
        "/Avocado.jpg", "/Langka.jpg", "/Pakwan.jpg", "/Pinya.JPG",
        "/Peras.jpg", "/Apple.jpg", "/Dragon fruit.jpg", "/Mangosteen.jpg",
        "/Passion fruit.jpg", "/Camachile.jpg", "/Chico.jpg", "/Granada.jpg",
        "/Aratilis.jpg", "/Caimito.jpg", "/Papaya.jpg", "/Guyabano.jpg",
        "/Atis.jpg", "/Bayabas.jpg", "/Mango.jpg", "/Sampalok.jpg",
        "/Chesa.jpeg", "/Kamias.JPG", "/Santol.jpg", "/Marang.jpg",
        "/Buko.jpg", "/Saging.jpg", "/Kamagong.jpg", "/Longan.jpg",
        "/Durian.jpg", "/Lychee.jpg", "/Balimbing.jpg", "/Rambutan.jpg",
        "/Lanzones.jpg", "/Lukban.jpg", "/Dalandan.jpg", "/Dayap.jpg",
        "/kalamansi.jpg", "/Duhat.webp"
    ]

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

    # --- Data State ---
    products: List[Product] = []
    orders: List[Order] = []
    my_orders: List[Order] = []
    my_messages: List[Message] = []
    my_notifications: List[Notification] = []

    # --- Search State ---
    admin_search: str = ""
    store_search: str = ""

    # --- Modal & Alert Dialog States ---
    is_add_open: bool = False
    add_name: str = "" 
    is_add_dropdown_open: bool = False 
    is_edit_open: bool = False
    is_logout_open: bool = False
    is_delete_open: bool = False
    is_checkout_open: bool = False
    
    # --- NEW: Cancel Order Modal State ---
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
    all_messages: List[Message] = []

    # ═══ NEW: Customer Chat State ═══
    active_chat_order_id: int = 0

    def set_active_chat(self, order_id: int):
        self.active_chat_order_id = int(order_id)
        self.contact_order_id = int(order_id)
        self.contact_message = ""

    def close_active_chat(self):
        self.active_chat_order_id = 0

    @rx.var
    def chat_threads(self) -> List[Dict[str, str]]:
        threads_dict = {}
        for msg in self.my_messages: 
            if msg.order_id not in threads_dict:
                order = next((o for o in self.my_orders if o.id == msg.order_id), None)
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
            
        msgs = [m for m in reversed(self.my_messages) if m.order_id == self.active_chat_order_id]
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

    # ═══ NEW: Admin Chat State ═══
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
        for msg in self.all_messages: 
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
            
        msgs = [m for m in reversed(self.all_messages) if m.order_id == self.active_admin_chat_id]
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

    # --- Cart State ---
    cart: Dict[int, int] = {}
    selected_cart_ids: List[int] = []
    last_order_message: str = ""

    # --- Cart Alert State ---
    cart_alert_status: str = ""
    cart_alert_message: str = ""

    # --- Shopee-Style Add to Cart Modal State ---
    is_add_to_cart_open: bool = False
    selected_product_id: int = 0
    selected_product_name: str = ""
    selected_product_price: float = 0.0
    selected_product_stock: int = 0
    selected_product_image_url: str = ""
    temp_quantity: int = 1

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

    def set_admin_search(self, value: str): self.admin_search = value
    def set_store_search(self, value: str): self.store_search = value
    
    def set_is_add_open(self, value: bool): 
        self.is_add_open = value
        if not value:
            self.add_name = "" 
            self.is_add_dropdown_open = False 

    def set_add_name(self, value: str):
        self.add_name = value
        self.is_add_dropdown_open = bool(value) 

    # --- NEW: Cancel Order Modal Handlers ---
    def open_cancel_modal(self, order_id: int):
        self.cancel_order_id = int(order_id)
        self.is_cancel_open = True

    def close_cancel_modal(self):
        self.is_cancel_open = False
        self.cancel_order_id = 0

    # ═══ Auto-match image ═══
    @rx.var
    def add_matched_image(self) -> str:
        if not self.add_name:
            return ""
        
        typed = self.add_name.lower().replace(" ", "")
        
        # 1. Get list of all archived product names
        unavailable = [p.name for p in self.products if p.is_archived]
        
        # 2. Filter out archived images
        valid_images = [
            img for img in self.available_images 
            if img.split('/')[-1].split('.')[0].replace('_', ' ') not in unavailable
        ]
        
        # 3. Look for an EXACT match first
        for img in valid_images:
            img_name = img.split('/')[-1].split('.')[0].lower().replace(" ", "")
            if typed == img_name:
                return img
                
        # 4. Look for a "Starts With" match second
        for img in valid_images:
            img_name = img.split('/')[-1].split('.')[0].lower().replace(" ", "")
            if img_name.startswith(typed):
                return img

        # 5. Look for a partial match last
        for img in valid_images:
            img_name = img.split('/')[-1].split('.')[0].lower().replace(" ", "")
            if typed in img_name:
                return img

        return ""

    # ═══ NEW: Toggle Availability ═══
    async def toggle_availability(self, name: str):
        async with rx.asession() as session:
            # Find product by name
            product = (await session.exec(select(Product).where(Product.name == name))).first()
            
            if product:
                if product.is_archived or product.stock <= 0:
                    # Make available
                    product.is_archived = False
                    if product.stock <= 0:
                        product.stock = 10
                    product.status_tag = self._get_auto_tag(product.stock)
                else:
                    # Make unavailable
                    product.is_archived = True
                    product.stock = 0
                    product.status_tag = "Out of Stock"
                session.add(product)
            else:
                # Product doesn't exist, create it as available
                img_url = ""
                for img in self.available_images:
                    if img.split('/')[-1].split('.')[0].replace('_', ' ') == name:
                        img_url = img
                        break
                
                new_product = Product(
                    name=name,
                    description="",
                    price=0.0,
                    stock=10,
                    image_url=img_url,
                    is_archived=False,
                    status_tag="Normal"
                )
                session.add(new_product)
            
            await session.commit()
        
        await self._load_data_internal()
        yield
        yield rx.toast.info(f"Updated availability for {name}")

    # ═══ Filter for Dropdown (Hides Unavailable Items) ═══
    @rx.var
    def filtered_available_fruits(self) -> List[str]:
        # 1. Get list of all archived product names
        unavailable = [p.name for p in self.products if p.is_archived]
        
        # 2. Filter out archived images
        valid_images = [
            img for img in self.available_images 
            if img.split('/')[-1].split('.')[0].replace('_', ' ') not in unavailable
        ]
        
        # 3. Apply search typing filter
        if not self.add_name:
            return valid_images
            
        typed = self.add_name.lower().replace(" ", "")
        return [
            img for img in valid_images 
            if typed in img.split('/')[-1].split('.')[0].lower().replace(" ", "")
        ]

    # ═══ NEW: Gallery Items with Status ═══
    @rx.var
    def gallery_items(self) -> List[Dict[str, Any]]:
        items = []
        product_map = {p.name: p for p in self.products}
        for img in self.available_images:
            name = img.split('/')[-1].split('.')[0].replace('_', ' ')
            p = product_map.get(name)
            
            # If product doesn't exist in DB, consider it available.
            # If it exists, check if it's NOT archived and has stock.
            is_avail = True
            if p:
                is_avail = (not p.is_archived) and (p.stock > 0)
                
            items.append({
                "image": img,
                "name": name,
                "is_available": is_avail,
            })
        return items

    # ═══ Function to handle clicking an item in the dropdown ═══
    def select_fruit_from_dropdown(self, image_url: str):
        fruit_name = image_url.split('/')[-1].split('.')[0].replace('_', ' ')
        self.add_name = fruit_name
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
        try: self.edit_tag = self._get_auto_tag(int(value))
        except ValueError: pass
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
        if self.temp_quantity < self.selected_product_stock:
            self.temp_quantity += 1

    def dec_temp_qty(self):
        if self.temp_quantity > 1:
            self.temp_quantity -= 1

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
        self.cart_alert_message = f"Added {self.temp_quantity}x {self.selected_product_name} to basket!"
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
            product_map = {p.id: p for p in self.products}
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
        product_map = {p.id: p for p in self.products}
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

    def _get_auto_tag(self, stock: int) -> str:
        if stock == 0: return "Out of Stock"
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
        await asyncio.sleep(3)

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
        # REMOVED: self.cart = {} 
        # REMOVED: self.selected_cart_ids = []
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
        async with rx.asession() as session:
            self.products = list((await session.exec(select(Product).order_by(Product.id.desc()))).all())
            self.orders = list((await session.exec(select(Order).order_by(Order.id.desc()))).all())
            self.all_messages = list((await session.exec(select(Message).order_by(Message.id.desc()))).all())
            
            if self.username:
                self.my_orders = list(
                    (await session.exec(select(Order).where(Order.username == self.username).order_by(Order.id.desc()))).all()
                )
                self.my_messages = list(
                    (await session.exec(select(Message).where(Message.username == self.username).order_by(Message.id.desc()))).all()
                )
                self.my_notifications = list(
                    (await session.exec(
                        select(Notification)
                        .where((Notification.username == self.username) | (Notification.username == "all"))
                        .order_by(Notification.id.desc())
                        .limit(50)
                    )).all()
                )
            else:
                self.my_orders = []
                self.my_messages = []
                self.my_notifications = []

    async def load_data(self):
        await self._load_data_internal()
        yield

    @rx.var
    def my_messages_with_details(self) -> List[Dict[str, Any]]:
        msgs = []
        for msg in self.my_messages:
            order = next((o for o in self.my_orders if o.id == msg.order_id), None)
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
    def filtered_admin_products(self) -> List[Product]:
        q = self.admin_search.strip().lower()
        if not q: return self.products
        return [p for p in self.products if q in p.name.lower() or q in p.description.lower() or q in p.status_tag.lower()]

    @rx.var
    def filtered_store_products(self) -> List[Product]:
        q = self.store_search.strip().lower()
        active = [p for p in self.products if not p.is_archived]
        if not q: return active
        return [p for p in active if q in p.name.lower() or q in p.description.lower()]

    # ═══ NEW: Calculate Sold Count and Ratings for Storefront ═══
    @rx.var
    def store_products_with_stats(self) -> List[Dict[str, Any]]:
        q = self.store_search.strip().lower()
        active_products = [p for p in self.products if not p.is_archived]
        
        if q:
            active_products = [p for p in active_products if q in p.name.lower() or q in p.description.lower()]

        result = []
        for p in active_products:
            total_sold = 0
            ratings = []
            
            # Loop through all orders to find this product
            for order in self.orders:
                if order.status == "Cancelled":
                    continue
                    
                raw_items = json.loads(order.items_json) if order.items_json else []
                for item in raw_items:
                    if item.get("name") == p.name:
                        total_sold += item.get("qty", 0)
                        if order.rating and order.rating > 0:
                            ratings.append(order.rating)
                        break # Move to next order
            
            avg_rating = sum(ratings) / len(ratings) if ratings else 0.0
            review_count = len(ratings)

            # Append product data with stats
            result.append({
                "id": p.id,
                "name": p.name,
                "description": p.description,
                "price": p.price,
                "stock": p.stock,
                "image_url": p.image_url,
                "status_tag": p.status_tag,
                "total_sold": total_sold,
                "avg_rating": round(avg_rating, 1),
                "review_count": review_count
            })
        return result

    @rx.var
    def low_stock_products(self) -> List[Product]:
        return [p for p in self.products if p.status_tag == "Low Stock" and not p.is_archived]

    @rx.var
    def out_of_stock_products(self) -> List[Product]:
        return [p for p in self.products if p.status_tag == "Out of Stock" and not p.is_archived]

    @rx.var
    def recent_orders(self) -> List[Order]:
        return self.orders[:5]

    @rx.var
    def total_products_count(self) -> int: return len(self.products)
    @rx.var
    def low_stock_count(self) -> int: return len(self.low_stock_products)
    @rx.var
    def out_of_stock_count(self) -> int: return len(self.out_of_stock_products)
    @rx.var
    def total_orders_count(self) -> int: return len(self.orders)
    @rx.var
    def total_revenue(self) -> str: return f"{sum(o.total_price for o in self.orders):,.2f}"

    # ================= ADMIN CRUD =================
    async def add_product(self, form_data: dict):
        try:
            name = form_data.get("name", "").strip()
            desc = form_data.get("description", "").strip()
            price = float(form_data.get("price", 0))
            stock = int(form_data.get("stock", 0))
            
            image_url = self.add_matched_image
            if not image_url and self.available_images:
                image_url = self.available_images[0]
                
            if not name or price < 0 or stock < 0:
                yield rx.toast.error("Please enter valid product details.")
                return
        except ValueError:
            yield rx.toast.error("Price and Stock must be valid numbers.")
            return
        tag = self._get_auto_tag(stock)
        async with rx.asession() as session:
            # Check if product already exists
            existing = (await session.exec(select(Product).where(Product.name == name))).first()
            if existing:
                existing.description = desc
                existing.price = price
                existing.stock += stock
                existing.image_url = image_url
                existing.is_archived = False
                existing.status_tag = self._get_auto_tag(existing.stock)
                session.add(existing)
            else:
                new_item = Product(name=name, description=desc, price=price, stock=stock, image_url=image_url, is_archived=False, status_tag=tag)
                session.add(new_item)
                
            self._create_notification(session, "all", "New Item Alert! 🎉", f"A new fruit '{name}' is now available for ₱{price:.2f}!")
            await session.commit()
        
        self.is_add_open = False
        self.add_name = "" 
        await self._load_data_internal()
        yield
        yield rx.toast.success(f"Added '{name}' to inventory.")

    def open_edit_modal(self, product_id: int):
        for p in self.products:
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
            stock = int(self.edit_stock)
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

    async def set_stock_tag(self, product_id: int, new_tag: str):
        async with rx.asession() as session:
            product = await session.get(Product, product_id)
            if product:
                product.status_tag = new_tag
                session.add(product)
                await session.commit()
        await self._load_data_internal()
        yield
        yield rx.toast.info(f"Stock status set to {new_tag}.")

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
            if self.cart[product_id] > 1:
                self.cart[product_id] -= 1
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
    def cart_count(self) -> int:
        return sum(self.cart.values())

    @rx.var
    def cart_items_detailed(self) -> List[Dict[str, Any]]:
        items = []
        product_map = {p.id: p for p in self.products}
        for pid, qty in self.cart.items():
            if pid in product_map:
                p = product_map[pid]
                items.append({
                    "id": str(p.id),
                    "name": p.name,
                    "description": p.description,
                    "price": f"₱{p.price:,.2f}",
                    "qty": str(qty),
                    "subtotal": f"₱{p.price * qty:,.2f}",
                    "current_stock": str(p.stock),
                    "is_selected": pid in self.selected_cart_ids,
                    "image_url": p.image_url,
                })
        return items

    @rx.var
    def cart_has_out_of_stock(self) -> bool:
        product_map = {p.id: p for p in self.products}
        for pid, qty in self.cart.items():
            if pid in self.selected_cart_ids and pid in product_map and product_map[pid].stock <= 0:
                return True
        return False

    @rx.var
    def selected_cart_total(self) -> str:
        total = 0.0
        product_map = {p.id: p for p in self.products}
        for pid, qty in self.cart.items():
            if pid in self.selected_cart_ids and pid in product_map:
                total += product_map[pid].price * qty
        return f"₱{total:,.2f}"

    @rx.var
    def selected_cart_count(self) -> int:
        return sum(qty for pid, qty in self.cart.items() if pid in self.selected_cart_ids)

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
        product_map = {p.id: p for p in self.products}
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
                    summary_parts.append(f"{qty}x {product.name}")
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

    # ═══ NEW: Mark Order as Received ═══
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

    # ═══ UPDATED: cancel_order now uses the state variable ═══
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
        for order in self.my_orders:
            raw_items = json.loads(order.items_json) if order.items_json else []
            items_text = ""
            for item in raw_items:
                items_text += f"{item.get('qty', 0)}x {item.get('name', '')} - ₱{item.get('subtotal', 0):,.2f}\n"
            payment_status = f"PAID via {order.payment_method}" if order.payment_method != "Cash on Delivery" else "Cash on Delivery"
            if tab == "All":
                show = True
            elif tab == "To Rate":
                show = (order.status == "To Rate") and (order.rating == 0) # <-- UPDATED to "To Rate"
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