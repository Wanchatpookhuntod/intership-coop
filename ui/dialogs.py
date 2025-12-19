from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QFormLayout, QLineEdit, QComboBox,
    QTextEdit, QHBoxLayout, QPushButton, QCheckBox, QGroupBox, QGridLayout
)

from utils import create_card


MODERN_DIALOG_QSS = """
/* ----- Dialog base ----- */
QDialog {
    background: #F8FAFC; /* slate-50 */
    font-size: 13px;
}

/* ----- Card container (your create_card should return a QFrame/QWidget) ----- */
QFrame {
    background: #FFFFFF;

    border-radius: 16px;
}

/* ----- Labels in QFormLayout ----- */
QLabel {
    color: #374151; /* gray-700 */
    font-weight: 600;
}

/* ----- Inputs: line edit / combo / text edit ----- */
QLineEdit, QComboBox, QTextEdit {
    background: #FFFFFF;
    border: 1px solid #E5E7EB;
    border-radius: 12px;
    padding: 8px 12px;
    color: #111827; /* gray-900 */
}

QLineEdit:focus, QComboBox:focus, QTextEdit:focus {
    border: 1px solid #2563EB; /* blue-600 */
}

/* subtle placeholder */
QLineEdit[placeholderText], QTextEdit {
    selection-background-color: #2563EB;
}

/* ----- ComboBox drop-down ----- */
QComboBox {
    padding-right: 28px; /* space for arrow */
}
QComboBox::drop-down {
    width: 28px;
    border: none;
}
QComboBox::down-arrow {
    /* use default arrow; keep clean */
}

/* Popup list */
QComboBox QAbstractItemView {
    background: #FFFFFF;
    border: 1px solid #E5E7EB;
    border-radius: 10px;
    padding: 6px;
    selection-background-color: #2563EB;
    selection-color: #FFFFFF;
    outline: 0;
}

/* ----- GroupBox ----- */
QGroupBox {
    margin-top: 10px;
    border: 1px solid #E5E7EB;
    border-radius: 14px;
    padding: 14px 12px 12px 12px;
    background: #FFFFFF;
    font-weight: 700;
    color: #111827;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
    color: #374151;
    background: #FFFFFF;
}

/* ----- CheckBox ----- */
QCheckBox {
    spacing: 10px;
    color: #111827;
}
QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border-radius: 6px;
    border: 1px solid #D1D5DB; /* gray-300 */
    background: #FFFFFF;
}
QCheckBox::indicator:checked {
    background: #2563EB;
    border: 1px solid #2563EB;
    image: url(assets/check.svg);
}

/* ----- Buttons ----- */
QPushButton {
    border-radius: 12px;
    height: 38px;
    padding: 0 14px;
    font-weight: 700;
}
QPushButton#primaryBtn {
    background: #2563EB;
    color: white;
    border: none;
}
QPushButton#primaryBtn:hover {
    background: #1D4ED8; /* blue-700 */
}
QPushButton#secondaryBtn {
    background: #F3F4F6; /* gray-100 */
    color: #374151;
    border: 1px solid #E5E7EB;
}
QPushButton#secondaryBtn:hover {
    background: #E5E7EB;
}
"""


class AddStudentDialog(QDialog):
    def __init__(self, parent=None, title="เพิ่มข้อมูล"):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.job_group_checkboxes = []
        self.setStyleSheet(MODERN_DIALOG_QSS)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(14)

        form_frame = create_card()

        form = QFormLayout(form_frame)
        form.setSpacing(14)
        form.setContentsMargins(16, 16, 16, 16)

        self.i_id = QLineEdit()
        self.i_id.setPlaceholderText("เช่น 6501xxxxxx")

        self.i_name = QLineEdit()
        self.i_name.setPlaceholderText("ชื่อ - นามสกุล")
        self.i_name.setFixedWidth(340)

        self.i_loc = QLineEdit()
        self.i_loc.setPlaceholderText("ชื่อสถานที่/องค์กร")
        self.i_loc.setFixedWidth(340)

        self.i_sec = QComboBox()
        self.i_sec.setFixedWidth(160)
        self.i_sec.addItem("เลือกประเภท", None)
        self.i_sec.addItem("เอกชน", "PRIVATE")
        self.i_sec.addItem("ภาครัฐ", "GOV")

        self.i_dept = QLineEdit()
        self.i_dept.setPlaceholderText("แผนก/ฝ่าย")
        self.i_dept.setFixedWidth(340)

        self.i_addr = QTextEdit()
        self.i_addr.setPlaceholderText("ที่อยู่ / รายละเอียดสถานที่")
        self.i_addr.setFixedHeight(80)
        self.i_addr.setFixedWidth(340)

        self.i_scope = QTextEdit()
        self.i_scope.setPlaceholderText("ขอบเขตงานโดยย่อ")
        self.i_scope.setFixedHeight(100)
        self.i_scope.setFixedWidth(340)

        # Job Groups
        group_box = QGroupBox("กลุ่มงาน (Job Groups)")
        group_layout = QGridLayout(group_box)
        group_layout.setHorizontalSpacing(18)
        group_layout.setVerticalSpacing(10)

        job_groups = [
            "Graphic Design", "Photography", "Video Production",
            "Digital Content", "3D/2D Artist & Animation",
            "Game / Interactive", "Event / Technical Support"
        ]
        for i, group in enumerate(job_groups):
            cb = QCheckBox(group)
            self.job_group_checkboxes.append(cb)
            group_layout.addWidget(cb, i // 2, i % 2)

        form.addRow("รหัสนักศึกษา:", self.i_id)
        form.addRow("ชื่อ-นามสกุล:", self.i_name)
        form.addRow("สถานที่:", self.i_loc)
        form.addRow("ประเภท:", self.i_sec)
        form.addRow("แผนก:", self.i_dept)
        form.addRow("ที่ตั้ง:", self.i_addr)
        form.addRow("ขอบเขต:", self.i_scope)
        form.addRow(group_box)

        layout.addWidget(form_frame)

        btns = QHBoxLayout()
        btns.setSpacing(10)

        b_ok = QPushButton("บันทึก")
        b_ok.setObjectName("primaryBtn")
        b_ok.clicked.connect(self.accept)

        b_no = QPushButton("ยกเลิก")
        b_no.setObjectName("secondaryBtn")
        b_no.clicked.connect(self.reject)

        btns.addStretch(1)
        btns.addWidget(b_no)
        btns.addWidget(b_ok)

        layout.addLayout(btns)

    def set_data(self, d):
        self.i_id.setText(d.get("student_id", ""))
        self.i_name.setText(d.get("name", ""))
        self.i_loc.setText(d.get("location", ""))

        # รองรับทั้งค่าเดิมแบบข้อความ และแบบ data
        sector = d.get("sector", "เอกชน")
        if sector in ("PRIVATE", "GOV"):
            idx = self.i_sec.findData(sector)
            self.i_sec.setCurrentIndex(idx if idx >= 0 else 0)
        else:
            self.i_sec.setCurrentText(sector)

        self.i_dept.setText(d.get("department", ""))
        self.i_addr.setPlainText(d.get("address", ""))
        self.i_scope.setPlainText(d.get("scope", ""))

        saved_groups = d.get("job_groups") or []
        for cb in self.job_group_checkboxes:
            cb.setChecked(cb.text() in saved_groups)

    def get_data(self):
        selected_groups = [cb.text() for cb in self.job_group_checkboxes if cb.isChecked()]
        return {
            "student_id": self.i_id.text().strip(),
            "name": self.i_name.text().strip(),
            "location": self.i_loc.text().strip(),
            "sector": self.i_sec.currentData() or self.i_sec.currentText(),  # ได้ทั้ง code และ text
            "department": self.i_dept.text().strip(),
            "address": self.i_addr.toPlainText().strip(),
            "scope": self.i_scope.toPlainText().strip(),
            "job_groups": selected_groups
        }
