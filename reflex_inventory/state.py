import asyncio
import re
from datetime import datetime
from typing import Dict, List
import reflex as rx
from sqlmodel import select
from .models import Product, Order, User

def _is_valid_email(email: str) -> bool:
    """Simple regex to check if the string is a valid email format."""
    pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    return re.match(pattern, email) is not None

class AppState(rx.State):
    # --- Auth State ---
    is_authenticated: bool = False
    role: str = ""  # "admin" or "user"
    username: str = "" # Stores the email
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

    # --- Search State ---
    admin_search: str = ""
    store_search: str = ""

    # --- Modal & Alert Dialog States ---
    is_add_open: bool = False
    is_edit_open: bool = False
    is_logout_open: bool = False
    is_delete_open: bool = False
    is_checkout_open: bool = False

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
    
    def _get_auto_tag(self, stock: int) -> str:
        if stock <= 5: return "Low Stock"
        elif stock >= 50: return "Overstock"
        return "Normal"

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
        """Opens the mock Google Account Picker"""
        self.login_error = ""
        self.login_success = ""
        self.is_google_open = True

    async def select_google_account(self, email: str, name: str):
        """Triggered when a user clicks an account in the Google popup"""
        self.is_google_open = False
        
        # 1. Show Loading Overlay
        self.auth_loading_status = "loading"
        yield
        
        # 2. Artificial delay to simulate OAuth
        await asyncio.sleep(1.5)
        
        # 3. Log them in
        self.auth_loading_status = "success"
        self._set_logged_in("user", name) 
        self.username = email 
        yield
        
        await asyncio.sleep(1.5)
        
        # 4. Close overlay and redirect
        self.auth_loading_status = ""
        yield rx.redirect("/store")

    async def login(self):
        email = self.login_username.strip()
        pwd = self.login_password.strip()

        self.login_error = ""
        self.login_success = ""

        # 1. Validate Email Format
        if not _is_valid_email(email):
            if "@" not in email:
                self.login_error = f"Please enter a valid email (e.g., {email}@gmail.com)."
            else:
                self.login_error = "Please enter a valid email address."
            yield
            return

        # 2. Show Custom SweetAlert Loading Overlay
        self.auth_loading_status = "loading"
        yield

        # 3. Artificial 3-second loading delay
        await asyncio.sleep(3)

        # 4. Validate credentials
        is_valid = False
        role = "user"
        name = ""

        # --- UPDATED CREDENTIALS ---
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
            self.auth_loading_status = "" # Close overlay
            yield
            return

        # 5. Success! Show success state in overlay
        self.auth_loading_status = "success"
        self._set_logged_in(role, name)
        yield

        # 6. Wait a moment for the user to see the success message
        await asyncio.sleep(1.5)

        # 7. Close overlay and redirect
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
        
        # 1. Validate Email Format
        if not _is_valid_email(email):
            if "@" not in email:
                self.signup_error = f"Please enter a valid email (e.g., {email}@gmail.com)."
            else:
                self.signup_error = "Please enter a valid email address."
            yield
            return

        # 2. Validate Password Length (8 chars)
        if len(pwd) < 8:
            self.signup_error = "Password must be at least 8 characters."
            yield
            return

        # 3. Show Custom SweetAlert Loading Overlay
        self.auth_loading_status = "loading"
        yield

        # 4. Artificial 3-second loading delay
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

        # 5. Success! Show success state in overlay
        self.auth_loading_status = "success"
        self.is_signup_mode = False
        self.login_username = email      
        self.login_password = ""        
        self.login_success = "Account created! Please log in."
        self.signup_username = ""
        self.signup_password = ""
        yield

        # 6. Wait a moment for the user to see the success message
        await asyncio.sleep(1.5)

        # 7. Close overlay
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
    def add_to_cart(self, product_id: int):
        self.last_order_message = ""
        with rx.session() as session:
            product = session.get(Product, product_id)
            if not product or product.is_archived:
                return rx.toast.error("Item is no longer available.")
            current_qty = self.cart.get(product_id, 0)
            if current_qty + 1 > product.stock:
                return rx.toast.error(f"Cannot exceed available stock ({product.stock}).")
            self.cart[product_id] = current_qty + 1
            return rx.toast.success(f"Added {product.name} to cart.")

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

    def confirm_checkout(self):
        self.is_checkout_open = False
        if not self.cart:
            return rx.toast.error("Your cart is empty.")
        with rx.session() as session:
            summary_parts = []
            total_cost = 0.0
            for pid, qty in self.cart.items():
                product = session.get(Product, pid)
                if not product or product.is_archived or product.stock < qty:
                    return rx.toast.error(f"Insufficient stock for {product.name if product else 'item'}.")
            for pid, qty in self.cart.items():
                product = session.get(Product, pid)
                product.stock -= qty
                product.status_tag = self._get_auto_tag(product.stock)
                session.add(product)
                summary_parts.append(f"{qty}x {product.name}")
                total_cost += product.price * qty
            new_order = Order(
                username=self.username,
                items_summary=", ".join(summary_parts),
                total_price=total_cost,
                created_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            )
            session.add(new_order)
            session.commit()
        self.cart = {}
        self.load_data()
        self.last_order_message = f"Order confirmed! Total paid: ${total_cost:,.2f}"
        return rx.toast.success(self.last_order_message)