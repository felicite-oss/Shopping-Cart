import asyncio
import re
import json
from datetime import datetime
from typing import Dict, List, Any
import reflex as rx
from sqlmodel import select
from .models import Product, Order, User, Message

def _is_valid_email(email: str) -> bool:
    pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    return re.match(pattern, email) is not None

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

    # --- Data State ---
    products: List[Product] = []
    orders: List[Order] = []
    my_orders: List[Order] = []
    my_messages: List[Message] = []

    # --- Search State ---
    admin_search: str = ""
    store_search: str = ""

    # --- Modal & Alert Dialog States ---
    is_add_open: bool = False
    is_edit_open: bool = False
    is_logout_open: bool = False
    is_delete_open: bool = False
    is_checkout_open: bool = False

    # --- Rating modal state ---
    is_rate_open: bool = False
    rating_order_id: int = 0
    rating_value: int = 0

    # --- Contact Seller States ---
    is_contact_open: bool = False
    contact_order_id: int = 0
    contact_message: str = ""
    all_messages: List[Message] = []

    # ═══ NEW: Reply Modal State ═══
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

    # --- Cart State ---
    cart: Dict[int, int] = {}
    last_order_message: str = ""

    # --- Cart Alert State ---
    cart_alert_status: str = ""
    cart_alert_message: str = ""

    # --- Checkout State (Shopee-style) ---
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
    def set_is_add_open(self, value: bool): self.is_add_open = value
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
    def set_current_order_tab(self, tab: str): self.current_order_tab = tab

    # --- Rating modal handlers ---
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

    def submit_rating(self):
        if self.rating_value < 1 or self.rating_order_id == 0:
            return
        order_id = self.rating_order_id
        rating = self.rating_value
        self.is_rate_open = False
        self.rating_value = 0
        self.rating_order_id = 0
        return self.rate_order(order_id, rating)

    # --- Contact Seller Handlers ---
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

    def send_message(self):
        if not self.contact_message.strip():
            return rx.toast.error("Message cannot be empty.")
            
        with rx.session() as session:
            new_msg = Message(
                order_id=self.contact_order_id,
                username=self.username,
                content=self.contact_message.strip(),
                created_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            )
            session.add(new_msg)
            session.commit()

        self.is_contact_open = False
        self.contact_message = ""
        self.contact_order_id = 0
        self.load_data()
        return rx.toast.success("Message sent to seller!")

    # ═══ NEW: Admin Reply Handlers ═══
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

    def submit_reply(self):
        if not self.reply_content.strip():
            return rx.toast.error("Reply cannot be empty.")
            
        with rx.session() as session:
            msg = session.get(Message, self.reply_message_id)
            if msg:
                msg.reply = self.reply_content.strip()
                msg.replied_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                session.add(msg)
                session.commit()

        self.is_reply_open = False
        self.reply_content = ""
        self.reply_message_id = 0
        self.load_data()
        return rx.toast.success("Reply sent to buyer!")

    def _get_auto_tag(self, stock: int) -> str:
        if stock <= 5: return "Low Stock"
        elif stock >= 50: return "Overstock"
        return "Normal"

    # ================= CHECKOUT SETTERS =================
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

    # ================= AUTHENTICATION =================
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
            with rx.session() as session:
                db_user = session.exec(select(User).where(User.username == email, User.password == pwd)).first()
                if db_user:
                    is_valid, role, name = True, db_user.role, db_user.username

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

        with rx.session() as session:
            existing = session.exec(select(User).where(User.username == email)).first()
            if existing:
                self.signup_error = "Email is already registered."
                self.auth_loading_status = "error"
                yield
                await asyncio.sleep(2)
                self.auth_loading_status = ""
                yield
                return

            new_user = User(username=email, password=pwd, role="user")
            session.add(new_user)
            session.commit()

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
        self.cart = {}
        self.last_order_message = ""
        self.login_success = ""
        return rx.redirect("/login")

    def check_admin_auth(self):
        if not self.is_authenticated:
            return rx.redirect("/login")
        if self.role != "admin":
            return rx.redirect("/store")
        self.load_data()

    def check_user_auth(self):
        if not self.is_authenticated:
            return rx.redirect("/login")
        if self.role == "admin":
            return rx.redirect("/admin")
        self.load_data()

    # ================= DATA LOADING & COMPUTED VARS =================
    def load_data(self):
        with rx.session() as session:
            self.products = list(session.exec(select(Product).order_by(Product.id.desc())).all())
            self.orders = list(session.exec(select(Order).order_by(Order.id.desc())).all())
            
            # Load messages for admin
            self.all_messages = list(session.exec(select(Message).order_by(Message.id.desc())).all())

            if self.username:
                self.my_orders = list(
                    session.exec(
                        select(Order)
                        .where(Order.username == self.username)
                        .order_by(Order.id.desc())
                    ).all()
                )
                # Load messages for this specific buyer
                self.my_messages = list(
                    session.exec(
                        select(Message)
                        .where(Message.username == self.username)
                        .order_by(Message.id.desc())
                    ).all()
                )

    # ═══ UPDATED: Include reply details ═══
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

    @rx.var
    def low_stock_products(self) -> List[Product]:
        return [p for p in self.products if p.status_tag == "Low Stock" and not p.is_archived]

    @rx.var
    def recent_orders(self) -> List[Order]:
        return self.orders[:5]

    @rx.var
    def total_products_count(self) -> int: return len(self.products)
    @rx.var
    def low_stock_count(self) -> int: return len(self.low_stock_products)
    @rx.var
    def total_orders_count(self) -> int: return len(self.orders)
    @rx.var
    def total_revenue(self) -> str: return f"{sum(o.total_price for o in self.orders):,.2f}"

    # ================= ADMIN CRUD =================
    def add_product(self, form_data: dict):
        try:
            name = form_data.get("name", "").strip()
            desc = form_data.get("description", "").strip()
            price = float(form_data.get("price", 0))
            stock = int(form_data.get("stock", 0))
            if not name or price < 0 or stock < 0:
                return rx.toast.error("Please enter valid product details.")
        except ValueError:
            return rx.toast.error("Price and Stock must be valid numbers.")
        tag = "Low Stock" if stock <= 5 else ("Overstock" if stock >= 50 else "Normal")
        with rx.session() as session:
            new_item = Product(name=name, description=desc, price=price, stock=stock, is_archived=False, status_tag=tag)
            session.add(new_item)
            session.commit()
        self.is_add_open = False
        self.load_data()
        return rx.toast.success(f"Added '{name}' to inventory.")

    def open_edit_modal(self, product_id: int):
        for p in self.products:
            if p.id == product_id:
                self.edit_id = p.id
                self.edit_name = p.name
                self.edit_description = p.description
                self.edit_price = str(p.price)
                self.edit_stock = str(p.stock)
                self.edit_tag = p.status_tag
                self.is_edit_open = True
                break

    def save_edit(self):
        try:
            price = float(self.edit_price)
            stock = int(self.edit_stock)
            if not self.edit_name.strip() or price < 0 or stock < 0:
                return rx.toast.error("Please enter valid product details.")
        except ValueError:
            return rx.toast.error("Price and Stock must be valid numbers.")
        with rx.session() as session:
            product = session.get(Product, self.edit_id)
            if product:
                product.name = self.edit_name.strip()
                product.description = self.edit_description.strip()
                product.price = price
                product.stock = stock
                product.status_tag = self.edit_tag
                session.add(product)
                session.commit()
        self.is_edit_open = False
        self.load_data()
        return rx.toast.success("Product updated successfully.")

    def toggle_archive(self, product_id: int):
        status = "updated"
        with rx.session() as session:
            product = session.get(Product, product_id)
            if product:
                product.is_archived = not product.is_archived
                session.add(product)
                session.commit()
                status = "archived" if product.is_archived else "restored"
        self.load_data()
        return rx.toast.info(f"Product {status}.")

    def prompt_delete(self, product_id: int, product_name: str):
        self.delete_target_id = product_id
        self.delete_target_name = product_name
        self.is_delete_open = True

    def confirm_delete(self):
        with rx.session() as session:
            product = session.get(Product, self.delete_target_id)
            if product:
                session.delete(product)
                session.commit()
        self.is_delete_open = False
        self.load_data()
        return rx.toast.warning(f"Deleted '{self.delete_target_name}'.")

    def set_stock_tag(self, product_id: int, new_tag: str):
        with rx.session() as session:
            product = session.get(Product, product_id)
            if product:
                product.status_tag = new_tag
                session.add(product)
                session.commit()
        self.load_data()
        return rx.toast.info(f"Stock status set to {new_tag}.")

    # ================= SHOPPING CART & CHECKOUT =================
    async def add_to_cart(self, product_id: int):
        self.last_order_message = ""
        with rx.session() as session:
            product = session.get(Product, product_id)

            if not product or product.is_archived:
                self.cart_alert_status = "error"
                self.cart_alert_message = "Item is no longer available."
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
            self.cart_alert_status = "success"
            self.cart_alert_message = f"Added {product.name} to basket!"
            yield
            await asyncio.sleep(2)
            self.cart_alert_status = ""

    def increment_cart(self, product_id: int):
        return self.add_to_cart(product_id)

    def decrement_cart(self, product_id: int):
        if product_id in self.cart:
            if self.cart[product_id] > 1:
                self.cart[product_id] -= 1
            else:
                del self.cart[product_id]

    def remove_from_cart(self, product_id: int):
        if product_id in self.cart:
            del self.cart[product_id]
            return rx.toast.info("Item removed from cart.")

    @rx.var
    def cart_count(self) -> int:
        return sum(self.cart.values())

    @rx.var
    def cart_items_detailed(self) -> List[Dict[str, str]]:
        items = []
        product_map = {p.id: p for p in self.products}
        for pid, qty in self.cart.items():
            if pid in product_map:
                p = product_map[pid]
                items.append({
                    "id": str(p.id),
                    "name": p.name,
                    "description": p.description,
                    "price": f"{p.price:,.2f}",
                    "qty": str(qty),
                    "subtotal": f"{p.price * qty:,.2f}",
                })
        return items

    @rx.var
    def cart_total(self) -> str:
        total = 0.0
        product_map = {p.id: p for p in self.products}
        for pid, qty in self.cart.items():
            if pid in product_map:
                total += product_map[pid].price * qty
        return f"{total:,.2f}"

    def place_order(self):
        if not self.checkout_name.strip() or not self.checkout_address.strip() or not self.checkout_phone.strip():
            return rx.toast.error("Please fill in all shipping details.")

        if not self.cart:
            return rx.toast.error("Your cart is empty.")

        if self.checkout_payment_method != "Cash on Delivery":
            self.checkout_step = "payment"
            return

        self.finalize_order()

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
            return

        self.checkout_step = "processing"
        yield
        await asyncio.sleep(2)
        self.finalize_order()
        yield

    def finalize_order(self):
        with rx.session() as session:
            for pid, qty in self.cart.items():
                product = session.get(Product, pid)
                if not product or product.is_archived or product.stock < qty:
                    self.checkout_step = "form"
                    return rx.toast.error(f"Insufficient stock for {product.name if product else 'item'}.")

        import random
        self.last_order_id = f"SHP-{random.randint(100000, 999999)}"

        order_items = []
        product_map = {p.id: p for p in self.products}
        for pid, qty in self.cart.items():
            if pid in product_map:
                p = product_map[pid]
                order_items.append({
                    "name": p.name,
                    "qty": qty,
                    "price": p.price,
                    "subtotal": p.price * qty
                })

        with rx.session() as session:
            summary_parts = []
            total_cost = 0.0
            for pid, qty in self.cart.items():
                product = session.get(Product, pid)
                product.stock -= qty
                product.status_tag = self._get_auto_tag(product.stock)
                session.add(product)
                summary_parts.append(f"{qty}x {product.name}")
                total_cost += product.price * qty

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
            session.commit()

        self.checkout_step = "success"
        self.last_order_message = f"Order {self.last_order_id} placed successfully!"
        self.cart = {}
        self.load_data()
        self.checkout_name = ""
        self.checkout_address = ""
        self.checkout_phone = ""

    def confirm_checkout(self):
        return self.place_order()

    # ================= ADMIN: UPDATE ORDER STATUS =================
    def update_order_status(self, order_id: int, new_status: str):
        with rx.session() as session:
            order = session.get(Order, order_id)
            if order:
                order.status = new_status
                session.add(order)
                session.commit()
        self.load_data()
        return rx.toast.success(f"Order #{order_id} status updated to {new_status}.")

    # ================= CUSTOMER: RATE ORDER =================
    def rate_order(self, order_id: int, rating: int):
        with rx.session() as session:
            order = session.get(Order, order_id)
            if order:
                order.rating = rating
                order.status = "Complete"
                session.add(order)
                session.commit()
        self.load_data()
        return rx.toast.success("Thank you for your rating!")

    # ================= CANCEL ORDER =================
    def cancel_order(self, order_id: int):
        with rx.session() as session:
            order = session.get(Order, order_id)
            if order:
                raw_items = json.loads(order.items_json) if order.items_json else []
                for item in raw_items:
                    product = session.exec(select(Product).where(Product.name == item["name"])).first()
                    if product:
                        product.stock += item["qty"]
                        product.status_tag = self._get_auto_tag(product.stock)
                        session.add(product)

                order.status = "Cancelled"
                order.cancellation_details = f"Cancelled by user on {datetime.now().strftime('%b %d, %Y at %I:%M %p')}"
                session.add(order)
                session.commit()

        self.load_data()
        return rx.toast.success(f"Order #{order_id} has been cancelled.")

    # ================= BUY AGAIN =================
    def buy_again(self, order_id: int):
        with rx.session() as session:
            order = session.get(Order, order_id)
            if order:
                raw_items = json.loads(order.items_json) if order.items_json else []
                added_count = 0
                for item in raw_items:
                    product = session.exec(select(Product).where(Product.name == item["name"])).first()
                    if product and not product.is_archived and product.stock >= item["qty"]:
                        current_qty = self.cart.get(product.id, 0)
                        self.cart[product.id] = current_qty + item["qty"]
                        added_count += 1

                if added_count > 0:
                    return rx.redirect("/cart")
                else:
                    return rx.toast.error("Items are currently out of stock or unavailable.")
        return rx.toast.error("Could not process request.")

    # ================= PARSED ORDERS FOR FRONTEND =================
    @rx.var
    def my_orders_with_items(self) -> List[Dict[str, Any]]:
        parsed_orders = []
        tab = self.current_order_tab
        for order in self.my_orders:
            raw_items = json.loads(order.items_json) if order.items_json else []

            items_text = ""
            for item in raw_items:
                items_text += f"{item.get('qty', 0)}x {item.get('name', '')} - ${item.get('subtotal', 0):,.2f}\n"

            payment_status = f"PAID via {order.payment_method}" if order.payment_method != "Cash on Delivery" else "Cash on Delivery"

            if tab == "All":
                show = True
            elif tab == "To Rate":
                show = (order.status == "To Receive") and (order.rating == 0)
            else:
                show = tab == order.status

            if show:
                parsed_orders.append({
                    "id": order.id,
                    "created_at": order.created_at,
                    "total_price": f"{order.total_price:,.2f}",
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