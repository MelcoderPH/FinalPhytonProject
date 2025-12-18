import re
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox, QTabWidget,
    QFrame, QDateEdit, QTextEdit, QComboBox, QAbstractItemView, QDialog,
    QSpinBox
)
from PyQt6.QtCore import Qt, QDate, QDateTime
from PyQt6.QtGui import QColor, QFont, QIcon

import database


# --- CUSTOM POPUP DIALOG FOR QUANTITY ---
class QuantityDialog(QDialog):
    def __init__(self, parent, product_name, stock_limit):
        super().__init__(parent)
        self.setWindowTitle("Add to Cart")
        self.setFixedSize(360, 240)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowType.WindowContextHelpButtonHint)
        self.setStyleSheet("""
            QDialog { background-color: white; border-radius: 8px; }
            QLabel { font-family: 'Segoe UI'; }
        """)

        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(30, 30, 30, 30)

        lbl_title = QLabel(f"Add {product_name}")
        lbl_title.setStyleSheet("font-size: 18px; font-weight: 800; color: #0f172a; background: transparent;")
        lbl_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_title.setWordWrap(True)
        layout.addWidget(lbl_title)

        lbl_stock = QLabel(f"Available Stock: {stock_limit}")
        lbl_stock.setStyleSheet("font-size: 14px; color: #64748b; font-weight: 500; background: transparent;")
        lbl_stock.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(lbl_stock)

        self.spin = QSpinBox()
        self.spin.setRange(1, stock_limit)
        self.spin.setValue(1)
        self.spin.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.spin.setFixedHeight(45)
        self.spin.setStyleSheet("""
            QSpinBox { 
                border: 2px solid #cbd5e1; 
                border-radius: 8px; 
                padding: 5px; 
                font-size: 18px; 
                font-weight: bold; 
                color: #334155;
                background-color: white; 
            }
            QSpinBox:focus { border: 2px solid #009688; }
            QSpinBox::up-button, QSpinBox::down-button { width: 30px; }
        """)
        layout.addWidget(self.spin)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        btn_cancel = QPushButton("Cancel")
        btn_cancel.setFixedHeight(40)
        btn_cancel.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_cancel.setStyleSheet("""
            QPushButton {
                background-color: white; 
                border: 1px solid #cbd5e1; 
                color: #64748b; 
                border-radius: 6px; 
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover { background-color: #f1f5f9; color: #334155; }
        """)
        btn_cancel.clicked.connect(self.reject)

        btn_confirm = QPushButton("Add to Cart")
        btn_confirm.setFixedHeight(40)
        btn_confirm.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_confirm.setStyleSheet("""
            QPushButton {
                background-color: #009688; 
                border: none; 
                color: white; 
                border-radius: 6px; 
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover { background-color: #00796b; }
        """)
        btn_confirm.clicked.connect(self.accept)

        btn_layout.addWidget(btn_cancel)
        btn_layout.addWidget(btn_confirm)
        layout.addLayout(btn_layout)

    def get_qty(self):
        return self.spin.value()


# --- RECEIPT WINDOW ---
class ReceiptWindow(QDialog):
    def __init__(self, parent, receipt_text):
        super().__init__(parent)
        self.setWindowTitle("Official Receipt")
        self.setFixedSize(420, 600)
        self.setStyleSheet("background-color: #f8fafc;")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        # Title
        lbl = QLabel("✅ Transaction Complete")
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl.setStyleSheet("color: #059669; font-size: 18px; font-weight: bold; margin-bottom: 10px;")
        layout.addWidget(lbl)

        # Receipt Area
        self.text_area = QTextEdit()
        self.text_area.setReadOnly(True)
        self.text_area.setText(receipt_text)
        # Monospace font for alignment
        font = QFont("Courier New", 10)
        font.setStyleHint(QFont.StyleHint.Monospace)
        self.text_area.setFont(font)
        self.text_area.setStyleSheet("""
            QTextEdit {
                background-color: white;
                border: 1px solid #cbd5e1;
                border-radius: 8px;
                padding: 10px;
                color: #334155;
            }
        """)
        layout.addWidget(self.text_area)

        # Close Button
        btn_close = QPushButton("Close")
        btn_close.setFixedHeight(40)
        btn_close.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_close.setStyleSheet("""
            QPushButton {
                background-color: #009688; 
                color: white; 
                border-radius: 6px; 
                font-weight: bold;
            }
            QPushButton:hover { background-color: #00796b; }
        """)
        btn_close.clicked.connect(self.accept)
        layout.addWidget(btn_close)


# --- MAIN USER WINDOW ---
class UserWindow(QMainWindow):
    def __init__(self, user_id, username, full_name):
        super().__init__()

        self.user_id = user_id
        self.username = username
        self.real_name = full_name
        self.cart = []

        self.setWindowTitle(f"Customer Window ")
        self.resize(1200, 800)

        self.setStyleSheet("""
            QMainWindow { background-color: #f1f5f9; }
            QLabel { font-family: 'Segoe UI'; color: #1e293b; }
            QTableWidget { 
                background-color: white; 
                border: 1px solid #cbd5e1; 
                border-radius: 8px; 
            }
        """)

        self.btn_primary = """
            QPushButton { 
                background-color: #009688; 
                color: white; 
                border-radius: 6px; 
                font-weight: bold; 
                padding: 6px 12px; 
            }
            QPushButton:hover { background-color: #00796b; }
        """

        self.btn_secondary = """
            QPushButton { 
                background: white; 
                border: 1px solid #cbd5e1; 
                border-radius: 6px; 
                padding: 6px 12px; 
                color: #475569; 
                font-weight: bold; 
            }
            QPushButton:hover { background: #f1f5f9; color: #0f172a; border-color: #94a3b8; }
        """

        self.input_style = """
            background-color: white; border: 1px solid #cbd5e1; border-radius: 4px; padding: 6px; color: #334155;
        """

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        # --- HEADER ---
        top = QHBoxLayout()
        t_layout = QVBoxLayout()

        title = QLabel(f"Customer Dashboard")
        title.setStyleSheet("font-size: 30px; font-weight: 800; color: #0f172a;")

        sub = QLabel("Premium Computer Parts & Professional Services")
        sub.setStyleSheet("font-size: 16px; color: #64748b;")

        # ✅ NEW: Contact Info
        contact = QLabel("📧 melcomshopandservices@gmail.com   |   📞 (0912) 345-6789")
        contact.setStyleSheet("font-size: 14px; color: #009688; font-weight: bold; margin-top: 4px;")

        t_layout.addWidget(title)
        t_layout.addWidget(sub)
        t_layout.addWidget(contact)

        self.prof_btn = QPushButton(f"  👤 {self.real_name}")
        self.prof_btn.setStyleSheet("""
            QPushButton { 
                background: transparent; 
                border: none; 
                color: #334155; 
                font-size: 15px; 
                font-weight: bold; 
                padding: 5px 15px;
                text-align: right;
            }
        """)

        logout = QPushButton("Sign Out")
        logout.setFixedWidth(120)
        logout.setStyleSheet(self.btn_secondary)
        logout.clicked.connect(self.logout)

        top.addLayout(t_layout)
        top.addStretch()
        top.addWidget(self.prof_btn)
        top.addWidget(logout)
        layout.addLayout(top)

        # --- TABS ---
        self.tabs = QTabWidget()

        # Disable focus so no orange/yellow border appears on click
        self.tabs.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        layout.addWidget(self.tabs)

        self.init_shop()
        self.init_cart()
        self.init_orders()
        self.init_booking()
        self.init_my_bookings()

    def logout(self):
        try:
            from ui.login import LoginWindow
            self.w = LoginWindow()
            self.w.show()
            self.close()
        except ImportError:
            try:
                from login import LoginWindow
                self.w = LoginWindow()
                self.w.show()
                self.close()
            except:
                self.close()

    # --- 1. SHOP TAB ---
    def init_shop(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(30, 30, 30, 30)

        self.shop_table = QTableWidget()

        # ✅ UPDATED: Changed from 6 to 5 columns
        self.shop_table.setColumnCount(5)
        # ✅ UPDATED: Removed "CATEGORY"
        self.shop_table.setHorizontalHeaderLabels(["PRODUCT CODE:", "PRODUCT NAME:", "PRICE:", "STOCK STATUS:", "ACTION:"])

        header = self.shop_table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        # ✅ UPDATED: Action column is now index 4
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)

        self.shop_table.setAlternatingRowColors(True)
        self.shop_table.verticalHeader().setVisible(False)
        self.shop_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.shop_table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        layout.addWidget(self.shop_table)

        btn = QPushButton("🔁 Refresh")
        btn.setFixedWidth(150)
        btn.setStyleSheet(self.btn_secondary)
        btn.clicked.connect(self.refresh_shop)

        bl = QHBoxLayout()
        bl.addStretch()
        bl.addWidget(btn)
        layout.addLayout(bl)

        self.tabs.addTab(tab, "  🛒 Shop Products  ")
        self.refresh_shop()

    # --- 2. CART TAB ---
    def init_cart(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(30, 30, 30, 30)

        self.cart_table = QTableWidget()
        self.cart_table.setColumnCount(4)
        self.cart_table.setHorizontalHeaderLabels(["PRODUCT NAME:", "PRICE:", "QTY:", "TOTAL:"])
        self.cart_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.cart_table.verticalHeader().setVisible(False)
        self.cart_table.setAlternatingRowColors(True)
        self.cart_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.cart_table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        layout.addWidget(self.cart_table)

        bottom_box = QHBoxLayout()

        btn_clear = QPushButton("Clear Cart")
        btn_clear.setFixedWidth(120)
        btn_clear.setStyleSheet("""
            QPushButton { 
                background-color: #fee2e2; 
                color: #b91c1c; 
                border: 1px solid #fecaca; 
                border-radius: 6px; 
                font-weight: bold; 
                padding: 6px 12px; 
            }
            QPushButton:hover { background-color: #fca5a5; }
        """)
        btn_clear.clicked.connect(self.clear_cart)

        self.lbl_total = QLabel("Total: ₱0.00")
        self.lbl_total.setStyleSheet("font-size: 24px; font-weight: 900; color: #1e293b;")

        btn_checkout = QPushButton("Checkout Now")
        btn_checkout.setFixedWidth(180)
        btn_checkout.setFixedHeight(40)
        btn_checkout.setStyleSheet(self.btn_primary)
        btn_checkout.clicked.connect(self.process_checkout)

        bottom_box.addWidget(btn_clear)
        bottom_box.addStretch()
        bottom_box.addWidget(self.lbl_total)
        bottom_box.addWidget(btn_checkout)

        layout.addLayout(bottom_box)
        self.tabs.addTab(tab, "  🛍️ My Cart  ")

    # --- 3. ORDERS TAB ---
    def init_orders(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(30, 30, 30, 30)

        self.orders_table = QTableWidget()
        self.orders_table.setColumnCount(4)
        self.orders_table.setHorizontalHeaderLabels(["DATE:", "PRODUCT CODE:", "QTY:", "SUBTOTAL:"])
        self.orders_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.orders_table.verticalHeader().setVisible(False)
        self.orders_table.setAlternatingRowColors(True)
        self.orders_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.orders_table.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        layout.addWidget(self.orders_table)

        btn = QPushButton("🔁 Refresh")
        btn.setFixedWidth(150)
        btn.setStyleSheet(self.btn_secondary)
        btn.clicked.connect(self.refresh_orders)

        bl = QHBoxLayout()
        bl.addStretch()
        bl.addWidget(btn)
        layout.addLayout(bl)

        self.tabs.addTab(tab, "  📦 My Orders  ")
        self.refresh_orders()

    # --- 4. BOOKING TAB ---
    def init_booking(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        card = QFrame()
        card.setFixedWidth(500)
        card.setStyleSheet("QFrame { background: white; border: 1px solid #cbd5e1; border-radius: 12px; }")
        cl = QVBoxLayout(card)
        cl.setSpacing(15)
        cl.setContentsMargins(40, 40, 40, 40)

        cl.addWidget(
            QLabel("📅 Book Service Appointment",
                   styleSheet="font-size: 20px; font-weight: bold; color: #1e293b; border:none;"))

        cl.addWidget(QLabel("Select Service:", styleSheet="border:none; font-weight:bold; color: #334155;"))
        self.service_combo = QComboBox()
        self.service_combo.setStyleSheet(self.input_style)

        services = [
            "System Reformat (₱500.00)",
            "Deep Cleaning / Dust Removal (₱350.00)",
            "Hardware Installation (₱300.00)",
            "Troubleshooting / Diagnostics (₱250.00)",
            "Thermal Paste Repasting (₱200.00)",
            "Software Installation (₱150.00)"
        ]
        self.service_combo.addItems(services)
        cl.addWidget(self.service_combo)

        cl.addWidget(QLabel("Preferred Date:", styleSheet="border:none; font-weight:bold; color: #334155;"))
        self.bk_date = QDateEdit()
        self.bk_date.setDate(QDate.currentDate())
        self.bk_date.setCalendarPopup(True)
        self.bk_date.setDisplayFormat("yyyy-MM-dd")
        self.bk_date.setStyleSheet(self.input_style)
        cl.addWidget(self.bk_date)

        cl.addWidget(QLabel("Additional Notes:", styleSheet="border:none; font-weight:bold; color: #334155;"))
        self.bk_detail = QTextEdit()
        self.bk_detail.setPlaceholderText("Specific issues or requests...")
        self.bk_detail.setFixedHeight(80)
        self.bk_detail.setStyleSheet(self.input_style)
        cl.addWidget(self.bk_detail)

        btn = QPushButton("Submit Booking")
        btn.setFixedHeight(45)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setStyleSheet(self.btn_primary)
        btn.clicked.connect(self.submit_booking)
        cl.addWidget(btn)

        layout.addWidget(card)
        self.tabs.addTab(tab, "  📅 Request Service  ")

    # --- 5. MY BOOKINGS ---
    def init_my_bookings(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(30, 30, 30, 30)

        self.bookings_table = QTableWidget()
        self.bookings_table.setColumnCount(5)
        self.bookings_table.setHorizontalHeaderLabels(
            ["SERVICE:", "SCHEDULED DATE:", "ISSUE / PRICE:", "STATUS:", "ACTION:"])
        self.bookings_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.bookings_table.verticalHeader().setVisible(False)
        self.bookings_table.setAlternatingRowColors(True)
        self.bookings_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.bookings_table.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        layout.addWidget(self.bookings_table)

        btn = QPushButton("🔁 Refresh")
        btn.setFixedWidth(150)
        btn.setStyleSheet(self.btn_secondary)
        btn.clicked.connect(self.refresh_my_bookings)

        bl = QHBoxLayout()
        bl.addStretch()
        bl.addWidget(btn)
        layout.addLayout(bl)

        self.tabs.addTab(tab, "  📂 My Bookings  ")
        self.refresh_my_bookings()

    # --- LOGIC ---

    def refresh_shop(self):
        self.shop_table.setRowCount(0)
        try:
            products = database.get_products()
        except Exception as e:
            print("DB Error:", e)
            return

        for row_data in products:
            try:
                pid, code, name, price, stock = row_data
            except ValueError:
                continue

            r = self.shop_table.rowCount()
            self.shop_table.insertRow(r)

            def make_item(val):
                i = QTableWidgetItem(str(val))
                i.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                return i

            self.shop_table.setItem(r, 0, make_item(code))
            self.shop_table.setItem(r, 1, make_item(name))

            # ✅ UPDATED: Removed Category column assignment
            self.shop_table.setItem(r, 2, make_item(f"₱{price:,.2f}"))

            if stock > 0:
                s_text = f"INSTOCK ({stock})"
                s_color = QColor("#10b981")
            else:
                s_text = "SOLD OUT"
                s_color = QColor("#ef4444")

            s_item = QTableWidgetItem(s_text)
            s_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            s_item.setForeground(s_color)
            s_item.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            self.shop_table.setItem(r, 3, s_item)

            btn = QPushButton("Add")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)

            if stock > 0:
                btn.setStyleSheet(self.btn_primary)
                btn.clicked.connect(lambda _, c=code, n=name, p=price, s=stock: self.ask_quantity_dialog(c, n, p, s))
            else:
                btn.setEnabled(False)
                btn.setStyleSheet("""
                    background: transparent; 
                    color: #cbd5e1; 
                    border: 1px solid #e2e8f0; 
                    border-radius: 6px; 
                    padding: 6px;
                """)

            w_btn = QWidget()
            w_btn.setStyleSheet("background: transparent; border: none;")
            l_btn = QHBoxLayout(w_btn)
            l_btn.setContentsMargins(5, 2, 5, 2)
            l_btn.addWidget(btn)

            # ✅ UPDATED: Index is now 4
            self.shop_table.setCellWidget(r, 4, w_btn)

    def ask_quantity_dialog(self, code, name, price, max_stock):
        dlg = QuantityDialog(self, name, max_stock)
        if dlg.exec():
            qty = dlg.get_qty()
            self.add_item_to_cart(code, name, price, max_stock, qty)

    def add_item_to_cart(self, code, name, price, max_stock, qty_requested):
        if qty_requested <= 0:
            return

        for item in self.cart:
            if item['code'] == code:
                if item['qty'] + qty_requested > max_stock:
                    QMessageBox.warning(self, "Limit", f"Stock limit reached. You have {item['qty']} in cart.")
                    return
                item['qty'] += qty_requested
                item['total'] = item['qty'] * item['price']
                self.refresh_cart()
                QMessageBox.information(self, "Cart", f"Added {qty_requested} more of {name}")
                return

        self.cart.append({
            "code": code,
            "name": name,
            "price": price,
            "qty": qty_requested,
            "total": price * qty_requested
        })
        self.refresh_cart()
        QMessageBox.information(self, "Cart", f"Added {qty_requested} x {name}")

    def refresh_cart(self):
        self.cart_table.setRowCount(0)
        total_val = 0
        for item in self.cart:
            r = self.cart_table.rowCount()
            self.cart_table.insertRow(r)

            def make_item(val):
                i = QTableWidgetItem(str(val))
                i.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                return i

            self.cart_table.setItem(r, 0, make_item(item['name']))
            self.cart_table.setItem(r, 1, make_item(f"₱{item['price']:,.2f}"))
            self.cart_table.setItem(r, 2, make_item(str(item['qty'])))
            self.cart_table.setItem(r, 3, make_item(f"₱{item['total']:,.2f}"))
            total_val += item['total']
        self.lbl_total.setText(f"Total: ₱{total_val:,.2f}")

    def clear_cart(self):
        self.cart = []
        self.refresh_cart()

    def process_checkout(self):
        if not self.cart:
            QMessageBox.warning(self, "Empty", "Cart is empty.")
            return

        # 1. Snapshot items
        receipt_items = list(self.cart)
        grand_total = sum(i['total'] for i in receipt_items)

        # 2. Perform DB Transaction
        result = database.checkout_cart(self.username, self.cart)

        if result == "Success":
            # 3. Generate Receipt String
            timestamp = QDateTime.currentDateTime().toString("yyyy-MM-dd hh:mm AP")

            line = "-" * 35
            dbl_line = "=" * 35

            txt = f"""
{dbl_line}
          OFFICIAL RECEIPT
{dbl_line}
Date:     {timestamp}
Customer: {self.real_name}
{line}
{'ITEM':<16} {'QTY':>3} {'PRICE':>6} {'TOTAL':>7}
{line}
"""
            for item in receipt_items:
                name = item['name'][:14] + "." if len(item['name']) > 15 else item['name']
                qty = item['qty']
                price = item['price']
                total = item['total']
                txt += f"{name:<16} {qty:>3} {price:>6.0f} {total:>7.0f}\n"

            txt += f"""
{line}
GRAND TOTAL: {'₱' + f'{grand_total:,.2f}':>21}
{dbl_line}
      THANK YOU FOR SHOPPING!
{dbl_line}
"""
            # 4. Show Receipt Dialog
            dlg = ReceiptWindow(self, txt)
            dlg.exec()

            # 5. Clear Cart
            self.cart = []
            self.refresh_cart()
            self.refresh_shop()
            self.refresh_orders()
        else:
            QMessageBox.critical(self, "Error", f"Checkout Failed:\n{result}")

    def refresh_orders(self):
        self.orders_table.setRowCount(0)
        try:
            sales = database.get_user_sales(self.username)
            for row in sales:
                d, prod_name, qty, sub = row
                r = self.orders_table.rowCount()
                self.orders_table.insertRow(r)

                def make_item(val):
                    i = QTableWidgetItem(str(val))
                    i.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    return i

                self.orders_table.setItem(r, 0, make_item(str(d)))
                self.orders_table.setItem(r, 1, make_item(prod_name))
                self.orders_table.setItem(r, 2, make_item(str(qty)))
                self.orders_table.setItem(r, 3, make_item(f"₱{sub:,.2f}"))
        except Exception as e:
            print("Order history error:", e)

    def submit_booking(self):
        note = self.bk_detail.toPlainText()
        service_info = self.service_combo.currentText()
        pref_date = self.bk_date.date().toString("yyyy-MM-dd")

        full_desc = f"[{service_info}] [Scheduled: {pref_date}] {note}"

        try:
            database.book_service(self.username, full_desc)
            QMessageBox.information(self, "Success", f"Service booked for {pref_date}!")
            self.bk_detail.clear()
            self.refresh_my_bookings()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def refresh_my_bookings(self):
        self.bookings_table.setRowCount(0)
        try:
            rows = database.get_user_services(self.username)

            for row in rows:
                sid, submitted_date, raw_desc, status = row

                service_name = "Service"
                price_info = ""
                scheduled_display = "TBD"

                date_match = re.search(r'\[Scheduled: (.*?)\]', raw_desc)
                if date_match:
                    scheduled_display = date_match.group(1)
                    raw_desc = raw_desc.replace(date_match.group(0), "").strip()

                service_match = re.search(r'\[(.*?)\]', raw_desc)
                if service_match:
                    full_service_str = service_match.group(1)
                    raw_desc = raw_desc.replace(service_match.group(0), "").strip()
                    if "(" in full_service_str:
                        parts = full_service_str.split("(")
                        service_name = parts[0].strip()
                        price_info = "(" + parts[1].strip()
                    else:
                        service_name = full_service_str

                issue_display = raw_desc
                if price_info:
                    issue_display = f"{issue_display}  {price_info}"

                r = self.bookings_table.rowCount()
                self.bookings_table.insertRow(r)

                self.bookings_table.setRowHeight(r, 50)

                def make_item(val):
                    i = QTableWidgetItem(str(val))
                    i.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    return i

                self.bookings_table.setItem(r, 0, make_item(service_name))
                self.bookings_table.setItem(r, 1, make_item(scheduled_display))
                self.bookings_table.setItem(r, 2, make_item(issue_display))

                container = QWidget()
                container.setStyleSheet("background: transparent;")
                clayout = QHBoxLayout(container)
                clayout.setContentsMargins(10, 5, 10, 5)
                clayout.setAlignment(Qt.AlignmentFlag.AlignCenter)

                lbl_status = QLabel(status)
                lbl_status.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))

                if status == "Pending":
                    lbl_status.setStyleSheet("color: #f97316; background: transparent; font-weight: 800;")
                elif status == "Completed":
                    lbl_status.setStyleSheet("color: #059669; background: transparent; font-weight: 800;")
                else:
                    lbl_status.setStyleSheet("color: #64748b; background: transparent;")

                clayout.addWidget(lbl_status)
                self.bookings_table.setCellWidget(r, 3, container)

                # --- CANCEL BUTTON ---
                if status == "Pending":
                    btn = QPushButton("Cancel")
                    btn.setFixedSize(90, 32)
                    btn.setCursor(Qt.CursorShape.PointingHandCursor)
                    btn.setStyleSheet("""
                        QPushButton {
                            background-color: white; 
                            border: 1px solid #ef4444; 
                            color: #ef4444; 
                            border-radius: 6px; 
                            font-weight: bold;
                            font-size: 13px;
                        }
                        QPushButton:hover { 
                            background-color: #fef2f2; 
                            border-color: #b91c1c; 
                            color: #b91c1c; 
                        }
                    """)
                    btn.clicked.connect(lambda _, x=sid: self.cancel_service(x))

                    w = QWidget()
                    w.setStyleSheet("background: transparent; border: none;")
                    wl = QHBoxLayout(w)
                    wl.setContentsMargins(0, 0, 0, 0)
                    wl.setAlignment(Qt.AlignmentFlag.AlignCenter)
                    wl.addWidget(btn)
                    self.bookings_table.setCellWidget(r, 4, w)
        except Exception as e:
            print("Booking fetch error:", e)

    def cancel_service(self, sid):
        if QMessageBox.question(self, "Cancel", "Cancel this appointment?") == QMessageBox.StandardButton.Yes:
            database.delete_service(sid)
            self.refresh_my_bookings()