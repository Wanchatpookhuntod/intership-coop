DEFAULT_FILENAME = "data/db_students.json"

PROGRESS_ITEMS = [
    ("report_2m", "1. รายงาน 2 เดือน"),
    ("supervision_1", "2. นิเทศ #1"),
    ("supervision_2", "3. นิเทศ #2"),
    ("project", "4. โครงงาน"),
    ("report_send", "5. ส่งเล่ม"),
    ("final_present", "6. ปัจฉิมฯ")
]

GRADES = ["-", "A+", "A", "B+", "B", "C+", "C", "D+", "D", "F"]

MODERN_STYLESHEET = """
    QMainWindow, QDialog, QWidget#CentralWidget { background-color: #F0F4F8; }
    QWidget { font-family: "Sarabun", "Helvetica Neue", Arial, sans-serif; font-size: 14px; color: #1F2937; }
    QFrame#CardFrame { background-color: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 10px; }
    QLineEdit, QTextEdit, QComboBox { background-color: #FFFFFF; border: 1px solid #D1D5DB; border-radius: 6px; padding: 8px; }
    QLineEdit:focus, QTextEdit:focus, QComboBox:focus { border: 2px solid #2563EB; }
    QPushButton { border-radius: 6px; padding: 8px 12px; font-weight: bold; border: none; }
    QPushButton:hover { opacity: 0.9; }
    QPushButton:pressed { opacity: 0.8; }
    QTableWidget { background-color: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 8px; gridline-color: transparent; selection-background-color: #EFF6FF; selection-color: #1E3A8A; }
    QHeaderView::section { background-color: #F9FAFB; padding: 10px; border: none; border-bottom: 2px solid #E5E7EB; font-weight: bold; color: #4B5563; text-transform: uppercase; font-size: 12px; }
    QTableWidget::item { padding: 8px; border-bottom: 1px solid #F3F4F6; }
    QTabWidget::pane { border: 1px solid #E5E7EB; background: #FFFFFF; border-radius: 8px; }
    QTabBar::tab { background: #E5E7EB; color: #6B7280; padding: 10px 20px; border-top-left-radius: 6px; border-top-right-radius: 6px; margin-right: 2px; font-weight: bold; }
    QTabBar::tab:selected { background: #FFFFFF; color: #2563EB; border-bottom: 3px solid #2563EB; }

    /* Scrollbars (Vertical) */
    QScrollBar:vertical {
        border: none;
        background: #f3f4f6;
        width: 10px;
        border-radius: 5px;
        margin: 0px 0px 0px 0px;
    }
    QScrollBar::handle:vertical {
        background: #cbd5e1;
        min-height: 20px;
        border-radius: 5px;
    }
    QScrollBar::handle:vertical:hover { background: #94a3b8; }
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
        border: none; background: none;
        height: 0px;
    }
    QScrollBar::up-arrow:vertical, QScrollBar::down-arrow:vertical {
        background: none;
    }
    QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
        background: none;
    }

    /* Scrollbars (Horizontal) */
    QScrollBar:horizontal {
        border: none;
        background: #f3f4f6;
        height: 10px;
        border-radius: 5px;
        margin: 0px 0px 0px 0px;
    }
    QScrollBar::handle:horizontal {
        background: #cbd5e1;
        min-width: 20px;
        border-radius: 5px;
    }
    QScrollBar::handle:horizontal:hover { background: #94a3b8; }
    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
        border: none; background: none;
        width: 0px;
    }
    QScrollBar::left-arrow:horizontal, QScrollBar::right-arrow:horizontal {
        background: none;
    }
    QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {
        background: none;
    }

    /* Card Styles (from modern_scenario_widget) */
    QFrame#ScenarioCard {
        background-color: #FFFFFF;
        border: 1px solid #E0E0E0;
        border-radius: 14px;
    }

    QFrame#ScenarioCard:hover {
        border: 1px solid #1967D2;
    }

    QLabel#CardId {
        color: #999999;
        font-size: 12px;
        font-weight: bold;
    }

    QLabel#CardRole {
        color: #1967D2;
        font-family: 'Prompt';
        font-size: 18px;
        font-weight: bold;
    }

    QLabel#CardLabel {
        color: #5F6368;
        font-size: 12px;
        font-weight: bold;
        text-transform: uppercase;
    }

    QLabel#CardContent {
        color: #333333;
        font-size: 16px;
        line-height: 1.4;
    }
"""
