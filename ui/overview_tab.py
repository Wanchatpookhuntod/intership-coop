from PySide6.QtWidgets import (
    QHBoxLayout, QWidget, QVBoxLayout, QLabel, QTableWidget, QHeaderView,
    QAbstractItemView, QTableWidgetItem, QDialog, QFrame, QTextEdit, QPushButton
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont
from constants import PROGRESS_ITEMS


class OverviewTab(QWidget):
    def __init__(self):
        super().__init__()
        self.records = []
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        lbl_head = QLabel("ภาพรวมความคืบหน้า")
        lbl_head.setStyleSheet("""font-family:Prompt; 
                                    font-size: 24px;
                                    font-weight: 600;
                                    color: #1d4ed8;
                                    padding-left: 10px;""")
        layout.addWidget(lbl_head)

        self.table = QTableWidget()
        cols = ["รหัส", "ชื่อ-นามสกุล", "สถานที่"] + [label for _, label in PROGRESS_ITEMS]
        self.table.setColumnCount(len(cols))
        self.table.setHorizontalHeaderLabels(cols)

        # ---- Behavior ----
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(46)
        self.table.setShowGrid(False)
        self.table.setFocusPolicy(Qt.NoFocus)
        self.table.setWordWrap(False)
        self.table.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.table.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOn)  # แล้วซ่อนด้วย QSS
        self.table.cellDoubleClicked.connect(self.on_cell_double_clicked)

        # ---- Header sizing ----
        h = self.table.horizontalHeader()
        h.setHighlightSections(False)
        h.setDefaultAlignment(Qt.AlignHCenter | Qt.AlignVCenter)

        # 0-2: ให้ดูบาลานซ์
        h.setSectionResizeMode(0, QHeaderView.ResizeToContents)  # รหัส
        h.setSectionResizeMode(1, QHeaderView.ResizeToContents)  # ชื่อ
        h.setSectionResizeMode(2, QHeaderView.Stretch)           # สถานที่

        # คอลัมน์ progress ให้ความกว้างคงที่ (อ่านง่าย)
        for i in range(3, len(cols)):
            self.table.setColumnWidth(i, 120)

        # ---- Modern style + hide scrollbar ----
        self.table.setStyleSheet("""
            /* ซ่อน scrollbar แต่ยังเลื่อนได้ */
            QScrollBar:vertical { width: 0px; background: transparent; }
            QScrollBar::handle:vertical { background: transparent; }

            QTableWidget {
                background: #FFFFFF;
                border: 1px solid #E5E7EB;
                border-radius: 14px;
                padding: 6px;
                alternate-background-color: #F9FAFB;
                selection-background-color: #DBEAFE;
                selection-color: #0F172A;
                outline: none;
            }

            QHeaderView::section {
                background: #F8FAFC;
                color: #64748B;
                font-weight: 800;
                border: none;
                padding: 10px 12px;
            }

            QTableWidget::item {
                padding: 10px 12px;
                border: none;
                color: #0F172A;
            }

            /* hover ให้รู้สึก modern */
            QTableWidget::item:hover {
                background: #F1F5F9;
                border-radius: 10px;
            }

            QTableWidget::item:selected {
                background: #DBEAFE;
                color: #1E3A8A;
            }
        """)

        layout.addWidget(self.table)

    # ------------------------------
    # Update data
    # ------------------------------
    def update_table(self, records):
        self.records = records or []
        self.table.setRowCount(0)

        def grade_style(grade: str):
            """คืนค่า (fg_color_hex, bg_color_hex) สำหรับเกรด"""
            mapping = {
                "A+": ("#065F46", "#D1FAE5"),
                "A":  ("#065F46", "#D1FAE5"),
                "B+": ("#1E3A8A", "#DBEAFE"),
                "B":  ("#1E3A8A", "#DBEAFE"),
                "C+": ("#92400E", "#FEF3C7"),
                "C":  ("#92400E", "#FEF3C7"),
                "D+": ("#9A3412", "#FFEDD5"),
                "D":  ("#9A3412", "#FFEDD5"),
                "F":  ("#991B1B", "#FEE2E2"),
            }
            return mapping.get(grade, ("#111827", "#E5E7EB"))

        for row_idx, data in enumerate(self.records):
            self.table.insertRow(row_idx)

            # --- Base columns ---
            self.table.setItem(row_idx, 0, QTableWidgetItem(data.get("student_id", "")))
            self.table.setItem(row_idx, 1, QTableWidgetItem(data.get("name", "")))
            self.table.setItem(row_idx, 2, QTableWidgetItem(data.get("location", "")))

            progress = data.get("progress", {}) or {}

            # --- Progress columns ---
            for col_offset, (key, _) in enumerate(PROGRESS_ITEMS):
                item_data = progress.get(key, {})
                is_done = item_data.get("status", False) if isinstance(item_data, dict) else bool(item_data)
                grade = item_data.get("grade", "-") if isinstance(item_data, dict) else "-"

                col = 3 + col_offset

                if is_done:
                    display_text = grade if grade != "-" else "✓"
                    item = QTableWidgetItem(display_text)
                    item.setTextAlignment(Qt.AlignCenter)

                    if grade != "-":
                        fg, bg = grade_style(grade)
                        item.setForeground(QColor(fg))
                        item.setBackground(QColor(bg))
                        item.setFont(QFont("Prompt", 11, QFont.Bold))
                    else:
                        item.setForeground(QColor("#059669"))
                        item.setFont(QFont("Prompt", 14, QFont.Bold))
                else:
                    item = QTableWidgetItem("—")
                    item.setTextAlignment(Qt.AlignCenter)
                    item.setForeground(QColor("#CBD5E1"))  # เทาอ่านง่ายกว่า E5E7EB

                self.table.setItem(row_idx, col, item)

    # ------------------------------
    # Double click detail
    # ------------------------------
    def on_cell_double_clicked(self, row, col):
        if col < 3 or row < 0 or row >= len(self.records):
            return

        student = self.records[row]
        progress_key, progress_label = PROGRESS_ITEMS[col - 3]

        progress_data = student.get("progress", {}).get(progress_key, {})

        if isinstance(progress_data, bool):
            status = progress_data
            grade = "-"
            note = ""
        else:
            status = progress_data.get("status", False)
            grade = progress_data.get("grade", "-")
            note = progress_data.get("note", "")

        scope = student.get("scope", "")
        self.show_detail_popup(student.get("name", "-"), progress_label, status, grade, note, scope)

    # ------------------------------
    # Popup
    # ------------------------------
    def show_detail_popup(self, student_name, title, status, grade, note, scope=""):
        dlg = QDialog(self)
        dlg.setWindowFlags(Qt.Dialog | Qt.CustomizeWindowHint | Qt.WindowTitleHint | Qt.WindowCloseButtonHint)
        dlg.setWindowTitle("รายละเอียด")
        dlg.setFixedSize(640, 560)

        # --- QSS: Modern dialog theme ---
        dlg.setStyleSheet("""
            QDialog {
                background: #F8FAFC;  /* slate-50 */
                font-family: 'Prompt';
            }
            QLabel {
                color: #0F172A; /* slate-900 */
            }
            QFrame#Card {
                background: #FFFFFF;
                border: 1px solid #E5E7EB;
                border-radius: 16px;
            }
            QTextEdit#NoteBox {
                background: #F9FAFB;
                border: 1px solid #E5E7EB;
                border-radius: 14px;
                color: #334155;
                padding: 10px 12px;
                selection-background-color: #2563EB;
            }
            /* ซ่อน scrollbar แต่ยังเลื่อนได้ */
            QScrollBar:vertical { width: 0px; background: transparent; }
            QScrollBar::handle:vertical { background: transparent; }

            QPushButton#PrimaryBtn {
                background: #2563EB;
                color: white;
                border: none;
                border-radius: 12px;
                padding: 10px 18px;
                font-weight: 800;
            }
            QPushButton#PrimaryBtn:hover { background: #1D4ED8; }
            QPushButton#GhostBtn {
                background: #F3F4F6;
                color: #374151;
                border: 1px solid #E5E7EB;
                border-radius: 12px;
                padding: 10px 18px;
                font-weight: 800;
            }
            QPushButton#GhostBtn:hover { background: #E5E7EB; }
        """)

        layout = QVBoxLayout(dlg)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        # ตัดเลขหัวข้อ เช่น "1. ..." ให้เหลือข้อความ
        if "." in title:
            title = title.split('.', 1)[1].strip()

        # ---------------------------
        # Header area
        # ---------------------------
        header = QFrame()
        header.setStyleSheet("background: transparent;")
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(6, 6, 6, 6)
        header_layout.setSpacing(6)

        lbl_title = QLabel(title)
        lbl_title.setWordWrap(True)
        lbl_title.setStyleSheet("font-size: 20px; font-weight: 900; color: #0F172A;")
        header_layout.addWidget(lbl_title)

        lbl_name = QLabel(student_name)
        lbl_name.setStyleSheet("font-size: 15px; font-weight: 800; color: #1D4ED8;")  # blue-700
        header_layout.addWidget(lbl_name)

        layout.addWidget(header)

        # ---------------------------
        # Scope block (small card)
        # ---------------------------
        scope_card = QFrame()
        scope_card.setObjectName("Card")
        scope_layout = QVBoxLayout(scope_card)
        scope_layout.setContentsMargins(14, 12, 14, 12)
        scope_layout.setSpacing(6)

        lbl_scope_title = QLabel("ขอบเขตงาน")
        lbl_scope_title.setStyleSheet("font-size: 13px; font-weight: 900; color: #64748B;")  # slate-500
        scope_layout.addWidget(lbl_scope_title)

        lbl_scope = QLabel(scope if scope else "— ไม่มีข้อมูล —")
        lbl_scope.setWordWrap(True)
        lbl_scope.setStyleSheet("font-size: 14px; font-weight: 600; color: #334155;")
        scope_layout.addWidget(lbl_scope)

        layout.addWidget(scope_card)

        # ---------------------------
        # Main detail card
        # ---------------------------
        card = QFrame()
        card.setObjectName("Card")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(16, 16, 16, 16)
        card_layout.setSpacing(10)

        # Status badge (pill)
        status_text = "เรียบร้อย" if status else "ยังไม่ทำ"
        status_bg = "#D1FAE5" if status else "#FEE2E2"
        status_fg = "#165F06" if status else "#991B1B"

        badge = QLabel(f"สถานะ: {status_text}")
        badge.setStyleSheet(
            f"""background: {status_bg}; color: {status_fg}; 
            padding: 6px 10px; border-radius: 12px; 
            font-weight: 900; font-size: 13px;"""
        )
        card_layout.addWidget(badge, alignment=Qt.AlignLeft)

        # Grade line (only if exists)
        if grade != "-":
            # map grade colors แบบเดียวกับตาราง (ดู consistent)
            grade_map = {
                "A+": ("#065F46", "#D1FAE5"),
                "A":  ("#065F46", "#D1FAE5"),
                "B+": ("#1E3A8A", "#DBEAFE"),
                "B":  ("#1E3A8A", "#DBEAFE"),
                "C+": ("#92400E", "#FEF3C7"),
                "C":  ("#92400E", "#FEF3C7"),
                "D+": ("#9A3412", "#FFEDD5"),
                "D":  ("#9A3412", "#FFEDD5"),
                "F":  ("#991B1B", "#FEE2E2"),
            }
            fg, bg = grade_map.get(grade, ("#334155", "#E5E7EB"))

            lbl_grade = QLabel(f"ผลการประเมิน: {grade}")
            lbl_grade.setStyleSheet(
                f"background: {bg}; color: {fg}; "
                "padding: 6px 10px; border-radius: 12px; font-weight: 900; font-size: 13px;"
            )
            card_layout.addWidget(lbl_grade, alignment=Qt.AlignLeft)

        # Note title
        lbl_note_title = QLabel("บันทึก / หมายเหตุ")
        lbl_note_title.setStyleSheet("font-size: 13px; font-weight: 900; color: #64748B;")
        card_layout.addWidget(lbl_note_title)

        # Note box
        txt_note = QTextEdit()
        txt_note.setObjectName("NoteBox")
        txt_note.setReadOnly(True)
        txt_note.setPlainText(note if note else "— ไม่มีบันทึก —")
        txt_note.setFixedHeight(160)
        txt_note.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOn)  # ซ่อนไว้ด้วย QSS
        card_layout.addWidget(txt_note)

        layout.addWidget(card)

        # ---------------------------
        # Footer buttons
        # ---------------------------
        footer = QHBoxLayout()
        footer.setSpacing(10)

        btn_close = QPushButton("ปิด")
        btn_close.setObjectName("PrimaryBtn")
        btn_close.setFixedHeight(42)
        btn_close.setMinimumWidth(160)
        btn_close.clicked.connect(dlg.accept)

        footer.addStretch(1)
        footer.addWidget(btn_close)
        footer.addStretch(1)

        layout.addLayout(footer)

        dlg.exec()

