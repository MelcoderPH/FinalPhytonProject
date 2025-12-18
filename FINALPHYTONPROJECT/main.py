import sys
from PyQt6.QtWidgets import QApplication
from ui.login import LoginWindow

# --- PROFESSIONAL STYLESHEET (High Contrast & Clean) ---
STYLESHEET = """
    /* 1. MAIN APPLICATION */
    QMainWindow, QWidget {
        background-color: #f1f5f9; /* Slate 100 - Soft Blue Grey */
        font-family: 'Segoe UI', sans-serif;
        font-size: 14px;
        color: #1e293b; /* Slate 800 - Very Dark Blue/Grey */
    }

    /* 2. HEADERS */
    QLabel#Header {
        font-size: 28px;
        font-weight: 800;
        color: #0f172a; /* Slate 900 */
        margin-bottom: 5px;
    }
    QLabel#SubTitle {
        font-size: 16px;
        color: #64748b; /* Slate 500 */
        margin-bottom: 15px;
    }
    QLabel#CardTitle {
        font-size: 18px;
        font-weight: 700;
        color: #009688; /* TEAL Primary */
        padding-bottom: 10px;
        border-bottom: 1px solid #e2e8f0;
        margin-bottom: 15px;
    }

    /* 3. CARDS (The white boxes) */
    QFrame#Card {
        background-color: #ffffff;
        border: 1px solid #cbd5e1; /* Slate 300 */
        border-radius: 12px;
    }

    /* 4. INPUT FIELDS (Modern & Chunky) */
    QLineEdit, QSpinBox, QTextEdit, QDateEdit {
        background-color: #ffffff;
        border: 1px solid #cbd5e1;
        border-radius: 8px;
        padding: 8px 12px;
        font-size: 14px;
        color: #334155;
        selection-background-color: #009688;
    }
    QLineEdit:focus, QSpinBox:focus, QTextEdit:focus, QDateEdit:focus {
        border: 2px solid #009688; /* Teal Focus */
        background-color: #f0fdfa; /* Very light teal bg */
    }

    /* 5. BUTTONS (Vibrant & Interactive) */
    QPushButton {
        background-color: #009688; /* TEAL */
        color: white;
        border-radius: 8px;
        padding: 0 20px;
        font-weight: 600;
        font-size: 14px;
        border: none;
        height: 40px; /* Consistent height */
    }
    QPushButton:hover { background-color: #00796b; margin-top: -1px; } /* Lift effect */
    QPushButton:pressed { background-color: #004d40; margin-top: 1px; }

    /* Danger Button */
    QPushButton#Danger { background-color: #ef4444; }
    QPushButton#Danger:hover { background-color: #dc2626; }

    /* Secondary/Gray Button */
    QPushButton#Secondary { 
        background-color: #ffffff;
        color: #475569; 
        border: 1px solid #cbd5e1; 
    }
    QPushButton#Secondary:hover { background-color: #f8fafc; border-color: #94a3b8; }

    /* Small Action Button (for Tables) */
    QPushButton#ActionBtn {
        height: 30px;
        padding: 0 10px;
        font-size: 12px;
        border-radius: 4px;
    }

    /* 6. TABS (Clean) */
    QTabWidget::pane { 
        border: 1px solid #cbd5e1;
        background: #ffffff; 
        border-bottom-left-radius: 8px;
        border-bottom-right-radius: 8px;
        top: -1px; 
    }
    QTabBar::tab {
        background: #e2e8f0;
        color: #64748b;
        padding: 12px 25px;
        margin-right: 4px;
        border-top-left-radius: 8px;
        border-top-right-radius: 8px;
        font-weight: 600;
    }
    QTabBar::tab:selected {
        background: #ffffff;
        color: #009688;
        border: 1px solid #cbd5e1;
        border-bottom: 1px solid #ffffff; /* Blend with pane */
    }

    /* 7. TABLES (SaaS Style) */
    QTableWidget {
        background-color: #ffffff;
        alternate-background-color: #ffffff; /* <--- THIS REMOVES THE PURPLE STRIPES */
        border: none;
        gridline-color: transparent; /* Remove ugly grid */
    }
    QHeaderView::section {
        background-color: #f1f5f9;
        color: #475569;
        padding: 12px;
        font-weight: 700;
        border: none;
        border-bottom: 2px solid #e2e8f0;
        text-transform: uppercase;
        font-size: 12px;
        letter-spacing: 0.5px;
    }
    QTableWidget::item {
        padding-left: 10px;
        border-bottom: 1px solid #f1f5f9;
        color: #334155; /* Ensure text is dark grey so it's visible on white */
    }

    /* Selection Highlight (Teal Background, White Text) */
    QTableWidget::item:selected {
        background-color: #009688;
        color: #ffffff;            
    }
"""

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLESHEET)
    window = LoginWindow()
    window.show()
    sys.exit(app.exec())