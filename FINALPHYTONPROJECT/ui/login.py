import sys
import os
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QLabel, QLineEdit,
    QPushButton, QFrame, QGraphicsDropShadowEffect,
    QDialog, QHBoxLayout
)
from PyQt6.QtCore import Qt, QTimer, QRectF
from PyQt6.QtGui import QColor, QPixmap, QFont, QPainter, QPainterPath, QPen
import database


class LoginWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("LOGIN WINDOW")
        self.showMaximized()

        # --- GLOBAL STYLES ---
        self.setStyleSheet("""
            QMainWindow {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #f3f4f6, stop:1 #e2e8f0);
            }
            QLabel { font-family: 'Segoe UI', sans-serif; }
            QLineEdit { font-family: 'Segoe UI', sans-serif; }
            QPushButton { font-family: 'Segoe UI', sans-serif; }
        """)

        # Ensure DB is ready
        database.initialize_db()

        self.mode = 'login'

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # --- MAIN CARD ---
        self.card = QFrame()
        self.card.setFixedSize(480, 680)
        self.card.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 24px;
                border: 1px solid #ffffff;
            }
        """)

        # Shadow Effect
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(50)
        shadow.setXOffset(0)
        shadow.setYOffset(15)
        shadow.setColor(QColor(0, 0, 0, 40))
        self.card.setGraphicsEffect(shadow)

        self.cl = QVBoxLayout(self.card)
        self.cl.setSpacing(20)
        self.cl.setContentsMargins(40, 50, 40, 50)

        # --- LOGO AREA (PAINTED) ---
        # We create a placeholder label
        self.lbl_logo = QLabel()
        self.lbl_logo.setFixedSize(400, 220)
        self.lbl_logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        # remove CSS styling for border to avoid conflicts
        self.lbl_logo.setStyleSheet("background: transparent; border: none;")

        # CALL THE CUSTOM PAINT FUNCTION
        self.set_rounded_logo("logo.png", 400, 220, 15)

        self.cl.addWidget(self.lbl_logo, alignment=Qt.AlignmentFlag.AlignCenter)
        self.cl.addSpacing(20)

        # --- INPUTS ---
        input_style = """
            QLineEdit { 
                background-color: #f8fafc; 
                border: 2px solid #e2e8f0; 
                border-radius: 12px; 
                padding: 0px 15px; 
                font-size: 15px; 
                color: #334155; 
            }
            QLineEdit:focus { 
                background-color: white; 
                border: 2px solid #0d9488; 
            }
        """

        self.fn = QLineEdit()
        self.fn.setPlaceholderText("Full Name")
        self.fn.setFixedHeight(55)
        self.fn.setStyleSheet(input_style)
        self.fn.returnPressed.connect(self.auth)
        self.fn.hide()
        self.cl.addWidget(self.fn)

        self.u = QLineEdit()
        self.u.setPlaceholderText("Username")
        self.u.setFixedHeight(55)
        self.u.setStyleSheet(input_style)
        self.u.returnPressed.connect(self.auth)
        self.cl.addWidget(self.u)

        self.p = QLineEdit()
        self.p.setPlaceholderText("Password")
        self.p.setEchoMode(QLineEdit.EchoMode.Password)
        self.p.setFixedHeight(55)
        self.p.setStyleSheet(input_style)
        self.p.returnPressed.connect(self.auth)
        self.cl.addWidget(self.p)

        self.cl.addSpacing(10)

        # --- BUTTONS ---
        self.btn = QPushButton("LOGIN")
        self.btn.setFixedHeight(55)
        self.btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn.setStyleSheet("""
            QPushButton { 
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0d9488, stop:1 #0f766e);
                color: white; 
                font-weight: bold; 
                font-size: 16px; 
                border-radius: 12px; 
                border: none; 
            }
            QPushButton:hover { 
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #14b8a6, stop:1 #0d9488);
            }
            QPushButton:pressed { 
                background-color: #0f172a; 
                margin-top: 2px;
            }
        """)
        self.btn.clicked.connect(self.auth)
        self.cl.addWidget(self.btn)

        self.toggle_btn = QPushButton("Don't have an account? Create one")
        self.toggle_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.toggle_btn.setStyleSheet("""
            QPushButton { 
                background: transparent; 
                color: #64748b; 
                font-weight: 600; 
                border: none; 
                font-size: 14px;
            }
            QPushButton:hover { 
                color: #0d9488; 
                text-decoration: underline; 
            }
        """)
        self.toggle_btn.clicked.connect(self.toggle_mode)
        self.cl.addWidget(self.toggle_btn)

        self.cl.addStretch()
        layout.addWidget(self.card)

    def set_rounded_logo(self, path, width, height, radius):
        """
        Manually paints the image into a rounded rectangle and draws a clean border on top.
        This fixes CSS glitching issues.
        """
        target_size = (width, height)

        # 1. Create a transparent canvas
        canvas = QPixmap(width, height)
        canvas.fill(Qt.GlobalColor.transparent)

        # 2. Setup Painter
        painter = QPainter(canvas)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

        # 3. Create the rounded path
        path_rect = QRectF(0, 0, width, height)
        path_obj = QPainterPath()
        path_obj.addRoundedRect(path_rect, radius, radius)

        # 4. Clip to rounded shape and Draw Image
        painter.setClipPath(path_obj)

        src_pix = QPixmap(path)
        if not src_pix.isNull():
            # Scale image to fill the box entirely (IgnoreAspectRatio)
            scaled_pix = src_pix.scaled(width, height, Qt.AspectRatioMode.IgnoreAspectRatio,
                                        Qt.TransformationMode.SmoothTransformation)
            painter.drawPixmap(0, 0, scaled_pix)
        else:
            # Fallback if image not found: Draw grey background and text
            painter.fillRect(path_rect, QColor("#f8fafc"))
            painter.setPen(QColor("#94a3b8"))
            font = QFont("Segoe UI", 20, QFont.Weight.Bold)
            painter.setFont(font)
            painter.drawText(path_rect, Qt.AlignmentFlag.AlignCenter, "LOGO")

        # 5. Draw the Border ON TOP (reset clipping to allow drawing the stroke)
        painter.setClipping(False)

        # Create a thick pen for the border
        pen = QPen(QColor("#cbd5e1"))
        pen.setWidth(2)  # Border thickness
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)  # No fill, just border

        # Draw slightly inside so the stroke doesn't get cut off
        painter.drawRoundedRect(QRectF(1, 1, width - 2, height - 2), radius, radius)

        painter.end()

        # 6. Set final result to label
        self.lbl_logo.setPixmap(canvas)

    def toggle_mode(self):
        self.u.clear()
        self.p.clear()
        self.fn.clear()

        if self.mode == 'login':
            self.mode = 'register'
            self.fn.show()
            self.btn.setText("REGISTER")
            self.toggle_btn.setText("Already have an account? Login")
            self.fn.setFocus()
        else:
            self.mode = 'login'
            self.fn.hide()
            self.btn.setText("LOGIN")
            self.toggle_btn.setText("Don't have an account? Create one")
            self.u.setFocus()

    def auth(self):
        try:
            from ui.manager import ManagerWindow
            from ui.user import UserWindow
        except ImportError:
            try:
                from ui.user import UserWindow
            except:
                pass
            print("Import Error: check file structure.")
            return

        u_text = self.u.text().strip()
        p_text = self.p.text().strip()
        fn_text = self.fn.text().strip()

        if self.mode == 'login':
            user_data = database.check_login(u_text, p_text)
            if user_data:
                if user_data[1] == "manager":
                    self.win = ManagerWindow()
                else:
                    self.win = UserWindow(user_data[0], user_data[3], user_data[2])
                self.win.show()
                self.close()
            else:
                self.show_custom_error("Incorrect Username or Password", is_error=True)
        else:
            if not u_text or not p_text or not fn_text:
                self.show_custom_error("Please fill in all fields", is_error=True)
                return

            success, msg = database.register_user(u_text, p_text, fn_text)
            if success:
                self.show_custom_error("Account Created! Please Login.", is_error=False)
                self.toggle_mode()
            else:
                self.show_custom_error(msg, is_error=True)

    def show_custom_error(self, message, is_error=True):
        dlg = QDialog(self)
        dlg.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog)
        dlg.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        layout = QVBoxLayout(dlg)
        layout.setContentsMargins(0, 0, 0, 0)

        frame = QFrame()
        frame.setFixedSize(400, 60)

        bg_color = "#fef2f2" if is_error else "#f0fdf4"
        border_color = "#ef4444" if is_error else "#22c55e"
        text_color = "#b91c1c" if is_error else "#15803d"
        icon_char = "✕" if is_error else "✓"

        frame.setStyleSheet(f"""
            QFrame {{ 
                background-color: {bg_color}; 
                border: 1px solid {border_color}; 
                border-radius: 12px; 
            }}
        """)

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(0, 0, 0, 30))
        frame.setGraphicsEffect(shadow)

        fl = QHBoxLayout(frame)
        fl.setContentsMargins(20, 0, 20, 0)

        icon = QLabel(icon_char)
        icon.setStyleSheet(f"color: {border_color}; font-size: 20px; font-weight: 900; border: none;")

        text = QLabel(message)
        text.setStyleSheet(f"color: {text_color}; font-weight: 600; font-size: 14px; border: none;")
        text.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

        fl.addWidget(icon)
        fl.addSpacing(10)
        fl.addWidget(text)
        fl.addStretch()

        layout.addWidget(frame)
        QTimer.singleShot(2000, dlg.accept)
        dlg.exec()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    font = QFont("Segoe UI", 10)
    app.setFont(font)
    window = LoginWindow()
    window.show()
    sys.exit(app.exec())