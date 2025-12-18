import re
import sys
from datetime import datetime
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                             QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox, QTabWidget,
                             QFrame, QLineEdit, QGridLayout, QAbstractItemView, QFileDialog, QDialog)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QColor, QFont, QTextDocument
from PyQt6.QtPrintSupport import QPrinter

import database


class ManagerWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Manager Window")
        self.resize(1200, 800)

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(30, 30, 30, 30)
        main_layout.setSpacing(20)

        # --- HEADER ---
        top = QHBoxLayout()
        tl = QVBoxLayout()
        t = QLabel("Manager Dashboard")
        t.setObjectName("Header")
        t.setStyleSheet("font-size: 30px; font-weight: bold; color: #1e293b;")
        s = QLabel("Manage inventory & services.")
        s.setObjectName("SubTitle")
        s.setStyleSheet("color: #64748b; font-size: 20px;")
        tl.addWidget(t)
        tl.addWidget(s)

        # --- PROFILE DISPLAY ---
        self.btn_profile = QPushButton("  👤 John Smith")
        self.btn_profile.setStyleSheet("""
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

        # Logout Button
        logout = QPushButton("Sign Out")
        logout.setObjectName("Secondary")
        logout.setFixedWidth(120)
        logout.setStyleSheet("""
            QPushButton { background: white; border: 1px solid #cbd5e1; border-radius: 6px; padding: 8px; color: #475569; font-weight: bold; }
            QPushButton:hover { background: #f1f5f9; color: #0f172a; }
        """)
        logout.clicked.connect(self.logout)

        top.addLayout(tl)
        top.addStretch()
        top.addWidget(self.btn_profile)
        top.addWidget(logout)
        main_layout.addLayout(top)

        # Stats
        stats = QHBoxLayout()
        stats.setSpacing(20)
        self.c1, self.l1 = self.stat_card("💰 Total Revenue", "#10b981")
        self.c2, self.l2 = self.stat_card("🧾 Total Orders", "#3b82f6")
        self.c3, self.l3 = self.stat_card("📦 Stock Count", "#f59e0b")
        stats.addWidget(self.c1)
        stats.addWidget(self.c2)
        stats.addWidget(self.c3)
        main_layout.addLayout(stats)

        # Tabs
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget::pane { border: 1px solid #e2e8f0; background: white; border-radius: 8px; }
            QTabBar::tab { background: #e2e8f0; padding: 10px 20px; margin-right: 4px; border-top-left-radius: 6px; border-top-right-radius: 6px; font-weight: bold; color: #64748b; }
            QTabBar::tab:selected { background: white; color: #0f172a; border-bottom: none; }
        """)
        main_layout.addWidget(self.tabs)

        self.init_inv()
        self.init_srv()
        self.init_history()
        self.init_sales()

        # SAFE LOADING
        QTimer.singleShot(100, self.refresh_all)

    def stat_card(self, title, color):
        f = QFrame()
        f.setStyleSheet(
            f"QFrame {{ background-color: white; border-radius: 12px; border: 1px solid #cbd5e1; border-left: 5px solid {color}; }}")
        f.setFixedHeight(100)
        l = QVBoxLayout(f)
        l.setContentsMargins(20, 15, 20, 15)
        t = QLabel(title)
        t.setStyleSheet("color: #64748b; font-weight: bold; border:none; background:transparent;")
        v = QLabel("0")
        v.setStyleSheet("color: #1e293b; font-size: 28px; font-weight: 900; border:none; background:transparent;")
        l.addWidget(t)
        l.addWidget(v)
        return f, v

    def logout(self):
        try:
            from ui.login import LoginWindow
            self.w = LoginWindow()
            self.w.show()
        except:
            pass
        self.close()

    def get_next_code(self):
        try:
            products = database.get_products()
        except:
            return "1001"
        if not products: return "1001"
        codes = []
        for p in products:
            try:
                if len(p) >= 2: codes.append(int(p[1]))
            except ValueError:
                continue
        return str(max(codes) + 1) if codes else "1001"

    # --- INVENTORY TAB ---
    def init_inv(self):
        tab = QWidget()
        l = QVBoxLayout(tab)
        l.setContentsMargins(30, 30, 30, 30)
        l.setSpacing(20)

        c = QFrame()
        c.setObjectName("Card")
        cl = QVBoxLayout(c)
        cl.setContentsMargins(20, 20, 20, 20)
        cl.addWidget(QLabel("➕ Add New Product",
                            styleSheet="font-size: 16px; font-weight: bold; color: #1e293b; background: transparent;"))
        g = QGridLayout()
        g.setVerticalSpacing(15)
        g.setHorizontalSpacing(20)

        self.ic = QLineEdit()
        self.ic.setPlaceholderText("Auto")
        self.ic.setReadOnly(True)
        self.ic.setStyleSheet(
            "QLineEdit { background-color: #f1f5f9; color: #64748b; border: 1px solid #cbd5e1; border-radius: 4px; padding: 4px; font-weight: bold; }")

        self.inm = QLineEdit(placeholderText="Name")
        self.ip = QLineEdit(placeholderText="0.00")
        self.is_ = QLineEdit(placeholderText="Qty")

        input_style = "QLineEdit { background-color: white; border: 1px solid #cbd5e1; border-radius: 4px; padding: 4px; }"
        for w in [self.inm, self.ip, self.is_]:
            w.setFixedHeight(40)
            w.setStyleSheet(input_style)

        self.ic.setFixedHeight(40)

        lbl_style = "background-color: transparent; font-weight: bold; color: #1e293b;"
        l_code = QLabel("Product Code:");
        l_code.setStyleSheet(lbl_style)
        l_name = QLabel("Product Name:");
        l_name.setStyleSheet(lbl_style)
        l_price = QLabel("Price:");
        l_price.setStyleSheet(lbl_style)
        l_stock = QLabel("Stock:");
        l_stock.setStyleSheet(lbl_style)

        g.addWidget(l_code, 0, 0);
        g.addWidget(self.ic, 1, 0)
        g.addWidget(l_name, 0, 1);
        g.addWidget(self.inm, 1, 1)
        g.addWidget(l_price, 0, 2);
        g.addWidget(self.ip, 1, 2)
        g.addWidget(l_stock, 0, 3);
        g.addWidget(self.is_, 1, 3)

        btn = QPushButton("➕ Add Product", cursor=Qt.CursorShape.PointingHandCursor)
        btn.setStyleSheet("background-color: #009688; color: white; border-radius: 6px; font-weight: bold;")
        btn.clicked.connect(self.add_prod)
        g.addWidget(btn, 1, 4)
        cl.addLayout(g)
        l.addWidget(c)

        self.inv_t = QTableWidget(0, 5)
        self.inv_t.setHorizontalHeaderLabels(["PRODUCT CODE:", "NAME:", "PRICE:", "STOCK:", "ACTION:"])
        self.inv_t.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.inv_t.setAlternatingRowColors(True)
        self.inv_t.verticalHeader().setVisible(False)
        self.inv_t.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.inv_t.setStyleSheet("QTableWidget { background: white; border: 1px solid #e2e8f0; }")
        l.addWidget(self.inv_t)
        self.tabs.addTab(tab, "  📦 Inventory  ")

    # --- ACTIVE SERVICE TAB ---
    def init_srv(self):
        tab = QWidget()
        l = QVBoxLayout(tab)
        l.setContentsMargins(30, 30, 30, 30)
        self.srv_t = QTableWidget(0, 6)
        self.srv_t.setHorizontalHeaderLabels(["CUSTOMER NAME:", "ISSUE & PRICE:", "DATE:", "STATUS:", "", ""])
        self.srv_t.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.srv_t.setAlternatingRowColors(True)
        self.srv_t.verticalHeader().setVisible(False)
        self.srv_t.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.srv_t.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.srv_t.setStyleSheet("QTableWidget { background: white; border: 1px solid #e2e8f0; }")
        l.addWidget(self.srv_t)

        bl = QHBoxLayout()
        br = QPushButton("🔁 Refresh")
        br.setObjectName("Secondary")
        br.setFixedWidth(150)
        br.clicked.connect(self.refresh_all)

        bl.addStretch()
        bl.addWidget(br)
        l.addLayout(bl)
        self.tabs.addTab(tab, "  🛠️ Pending Services  ")

    # --- HISTORY TAB ---
    def init_history(self):
        tab = QWidget()
        l = QVBoxLayout(tab)
        l.setContentsMargins(30, 30, 30, 30)

        self.hist_t = QTableWidget(0, 4)
        self.hist_t.setHorizontalHeaderLabels(["COMPLETED DATE:", "CUSTOMER:", "STATUS:", "STARTED ON:"])
        self.hist_t.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.hist_t.setAlternatingRowColors(True)
        self.hist_t.verticalHeader().setVisible(False)
        self.hist_t.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.hist_t.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.hist_t.setStyleSheet("QTableWidget { background: white; border: 1px solid #e2e8f0; }")
        l.addWidget(self.hist_t)

        # BUTTONS
        bl = QHBoxLayout()
        bp = QPushButton("📄 Export PDF")
        bp.setFixedWidth(150)
        bp.setCursor(Qt.CursorShape.PointingHandCursor)
        bp.clicked.connect(self.exp_hist)

        bl.addStretch()
        bl.addWidget(bp)
        l.addLayout(bl)

        self.tabs.addTab(tab, "  📜 Completed Services ")

    # --- SALES TAB ---
    def init_sales(self):
        tab = QWidget()
        l = QVBoxLayout(tab)
        l.setContentsMargins(30, 30, 30, 30)
        self.sal_t = QTableWidget(0, 5)
        self.sal_t.setHorizontalHeaderLabels(["DATE", "CUSTOMER", "ITEM", "QTY", "TOTAL"])
        self.sal_t.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.sal_t.setAlternatingRowColors(True)
        self.sal_t.verticalHeader().setVisible(False)
        self.sal_t.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.sal_t.setStyleSheet("QTableWidget { background: white; border: 1px solid #e2e8f0; }")
        l.addWidget(self.sal_t)

        bl = QHBoxLayout()
        bp = QPushButton("📄 Export PDF")
        bp.setFixedWidth(150)
        bp.clicked.connect(self.exp_sal)
        bl.addStretch()
        bl.addWidget(bp)
        l.addLayout(bl)
        self.tabs.addTab(tab, "  💰 Sales  ")

    def add_prod(self):
        next_code = self.get_next_code()
        if self.inm.text() and self.ip.text() and self.is_.text():
            try:
                database.add_product(next_code, self.inm.text(), float(self.ip.text()), int(self.is_.text()))
                self.inm.clear();
                self.ip.clear();
                self.is_.clear()
                self.refresh_all()
                QMessageBox.information(self, "Success", f"Product Added with Code: {next_code}")
            except Exception as e:
                QMessageBox.warning(self, "Error", f"Invalid Input: {e}")
        else:
            QMessageBox.warning(self, "Error", "Fill all fields")

    def refresh_all(self):
        # 1. Update Stats
        try:
            rev, orders, stk = database.get_stats()
            self.l1.setText(f"₱{rev:,.2f}")
            self.l2.setText(str(orders))
            self.l3.setText(str(stk))
        except:
            pass

        # 2. Update Next Code
        try:
            self.ic.setText(self.get_next_code())
        except:
            pass

        # 3. Update Inventory
        try:
            products = database.get_products()
            self.inv_t.setRowCount(0)
            for row_data in products:
                pid, code, name, price, stock = row_data
                r = self.inv_t.rowCount();
                self.inv_t.insertRow(r)

                def make_item(text):
                    it = QTableWidgetItem(str(text))
                    it.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    return it

                self.inv_t.setItem(r, 0, make_item(code))
                self.inv_t.setItem(r, 1, make_item(name))
                self.inv_t.setItem(r, 2, make_item(f"₱{price:,.2f}"))

                st = make_item(str(stock))
                if stock == 0:
                    st.setForeground(QColor("#ef4444"))
                    st.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
                else:
                    st.setForeground(QColor("#10b981"))
                self.inv_t.setItem(r, 3, st)

                b = QPushButton("Delete")
                b.setCursor(Qt.CursorShape.PointingHandCursor)
                b.setStyleSheet("background:#fee2e2; color:#b91c1c; border-radius: 4px; font-weight: bold;")
                b.clicked.connect(lambda _, x=pid: self.del_p(x))
                w = QWidget();
                l = QHBoxLayout(w);
                l.setContentsMargins(6, 2, 6, 2);
                l.addWidget(b)
                w.setStyleSheet("background:transparent;")
                self.inv_t.setCellWidget(r, 4, w)
        except Exception as e:
            print(e)

        # 4. Update Services
        try:
            services = database.get_all_services_joined()
            self.srv_t.setRowCount(0)
            for row_data in services:
                sid, cust, raw_desc, status = row_data

                if status == "Completed":
                    continue

                r = self.srv_t.rowCount();
                self.srv_t.insertRow(r)

                def make_item(text):
                    it = QTableWidgetItem(str(text))
                    it.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    return it

                self.srv_t.setItem(r, 0, make_item(cust))

                # Parsing
                full_info_str = "";
                scheduled_date = "TBD"
                date_match = re.search(r'\[Scheduled: (.*?)\]', raw_desc)
                if date_match:
                    scheduled_date = date_match.group(1)
                    raw_desc = raw_desc.replace(date_match.group(0), "").strip()
                svc_match = re.search(r'\[(.*?)\]', raw_desc)
                if svc_match:
                    full_info_str = svc_match.group(1)
                    raw_desc = raw_desc.replace(svc_match.group(0), "").strip()

                clean_issue = f"{full_info_str}: {raw_desc}" if full_info_str else raw_desc
                lbl_issue = QLabel(clean_issue)
                lbl_issue.setWordWrap(True)
                lbl_issue.setAlignment(Qt.AlignmentFlag.AlignCenter)
                lbl_issue.setStyleSheet("background-color: transparent; color: #1e293b; padding: 5px;")
                self.srv_t.setCellWidget(r, 1, lbl_issue)
                self.srv_t.setItem(r, 2, make_item(scheduled_date))

                lbl_status = QLabel(status)
                lbl_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
                lbl_status.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
                lbl_status.setStyleSheet("color: #f97316; background-color: transparent;")
                self.srv_t.setCellWidget(r, 3, lbl_status)

                # COMPLETE BUTTON
                b = QPushButton("Complete")
                b.setFixedSize(120, 35)
                b.setCursor(Qt.CursorShape.PointingHandCursor)
                b.setStyleSheet(
                    "background-color: #d1fae5; color: #047857; border: 1px solid #a7f3d0; font-weight: bold; border-radius: 6px;")
                b.clicked.connect(lambda _, x=sid: self.mark_d(x))
                w = QWidget();
                l = QHBoxLayout(w);
                l.setAlignment(Qt.AlignmentFlag.AlignCenter);
                l.setContentsMargins(0, 5, 0, 5);
                l.addWidget(b)
                w.setStyleSheet("background:transparent;")
                self.srv_t.setCellWidget(r, 4, w)

                # DELETE BUTTON
                bd = QPushButton("Delete")
                bd.setFixedSize(120, 35)
                bd.setCursor(Qt.CursorShape.PointingHandCursor)
                bd.setStyleSheet(
                    "background:#fee2e2; color:#b91c1c; border: 1px solid #fecaca; border-radius: 6px; font-weight: bold;")
                bd.clicked.connect(lambda _, x=sid: self.del_r(x))
                w2 = QWidget();
                l2 = QHBoxLayout(w2);
                l2.setAlignment(Qt.AlignmentFlag.AlignCenter);
                l2.setContentsMargins(0, 5, 0, 5);
                l2.addWidget(bd)
                w2.setStyleSheet("background:transparent;")
                self.srv_t.setCellWidget(r, 5, w2)
            self.srv_t.resizeRowsToContents()
        except Exception as e:
            print(e)

        # 5. Update Sales
        try:
            sales = database.get_all_sales()
            self.sal_t.setRowCount(0)
            for row_data in sales:
                date, cust, item, qty, total = row_data
                r = self.sal_t.rowCount();
                self.sal_t.insertRow(r)

                def make_item(text):
                    it = QTableWidgetItem(str(text))
                    it.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    return it

                self.sal_t.setItem(r, 0, make_item(str(date)))
                self.sal_t.setItem(r, 1, make_item(cust))
                self.sal_t.setItem(r, 2, make_item(item))
                self.sal_t.setItem(r, 3, make_item(str(qty)))
                self.sal_t.setItem(r, 4, make_item(f"₱{total:,.2f}"))
        except:
            pass

        # 6. Update History
        try:
            history = database.get_completed_services()
            self.hist_t.setRowCount(0)
            for row in history:
                cid, cname, desc, start, end = row
                r = self.hist_t.rowCount();
                self.hist_t.insertRow(r)

                def make_item(text):
                    it = QTableWidgetItem(str(text))
                    it.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    return it

                self.hist_t.setItem(r, 0, make_item(str(end)))
                self.hist_t.setItem(r, 1, make_item(cname))

                container = QWidget()
                container.setStyleSheet("background: transparent;")
                layout = QHBoxLayout(container)
                layout.setContentsMargins(10, 5, 10, 5)
                layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
                lbl_status = QLabel("Completed")
                lbl_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
                lbl_status.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
                lbl_status.setStyleSheet("""
                    QLabel {
                        background-color: #d1fae5; 
                        color: #047857; 
                        border-radius: 10px; 
                        padding: 4px 15px;
                    }
                """)
                layout.addWidget(lbl_status)
                self.hist_t.setCellWidget(r, 2, container)

                self.hist_t.setItem(r, 3, make_item(str(start)))
        except Exception as e:
            print("History Error:", e)

    def del_p(self, pid):
        if QMessageBox.question(self, "Confirm", "Delete this product?") == QMessageBox.StandardButton.Yes:
            database.delete_product(pid);
            self.refresh_all()

    def del_r(self, sid):
        if QMessageBox.question(self, "Confirm", "Delete this record?") == QMessageBox.StandardButton.Yes:
            database.delete_service(sid);
            self.refresh_all()

    def mark_d(self, sid):
        if QMessageBox.question(self, "Confirm",
                                "Mark as Completed?\nThis will move it to History.") == QMessageBox.StandardButton.Yes:
            database.update_service_status(sid, "Completed")
            self.refresh_all()

    def exp_sal(self):
        try:
            headers = ["Date", "Customer", "Item", "Qty", "Total"]
            self.pdf("Sales Report", headers, database.get_all_sales())
        except:
            pass

    def exp_hist(self):
        try:
            raw_data = database.get_completed_services()
            formatted_data = []
            for row in raw_data:
                formatted_data.append([row[4], row[1], "Completed", row[3]])

            headers = ["Date Completed", "Customer", "Status", "Date Started"]
            self.pdf("Completed Service History", headers, formatted_data)
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def pdf(self, title, headers, data):
        clean_title = title

        fn, _ = QFileDialog.getSaveFileName(self, "Export", f"{clean_title.replace(' ', '_')}.pdf", "PDF (*.pdf)")
        if fn:
            date_str = datetime.now().strftime("%B %d, %Y | %I:%M %p")

            # PDF GENERATION
            html = f"""
            <div style="font-family: 'Segoe UI', Helvetica, sans-serif; padding: 20px; color: #334155;">

                <div style="text-align: center; margin-bottom: 30px;">
                    <h1 style="color: #009688; margin: 0; padding: 0; font-size: 28px; font-weight: 800;">{clean_title}</h1>
                    <p style="color: #64748b; margin-top: 5px; font-size: 12px;">Generated on: {date_str}</p>
                </div>

                <table width="100%" cellpadding="10" cellspacing="0" style="border-collapse: collapse; border: 1px solid #e2e8f0; width: 100%;">
                    <thead>
                        <tr style="background-color: #f1f5f9; color: #1e293b;">
            """

            for h in headers:
                html += f"<th align='left' style='padding: 12px; font-weight: 700; border-bottom: 2px solid #e2e8f0; font-size: 12px; text-transform: uppercase; letter-spacing: 0.5px;'>{h}</th>"

            html += """
                        </tr>
                    </thead>
                    <tbody>
            """

            for i, row in enumerate(data):
                bg_color = "#ffffff" if i % 2 == 0 else "#f8fafc"

                html += f"<tr style='background-color: {bg_color};'>"
                for v in row:
                    html += f"<td style='padding: 12px; border-bottom: 1px solid #f1f5f9; color: #334155; font-size: 13px;'>{str(v)}</td>"
                html += "</tr>"

            html += """
                    </tbody>
                </table>
            </div>
            """

            doc = QTextDocument()
            doc.setHtml(html)
            p = QPrinter()
            p.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
            p.setOutputFileName(fn)
            doc.print(p)
            QMessageBox.information(self, "Saved", f"Exported to {fn}")