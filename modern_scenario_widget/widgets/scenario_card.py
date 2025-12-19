from PySide6.QtWidgets import QFrame, QGraphicsDropShadowEffect, QVBoxLayout, QHBoxLayout, QLabel, QSizePolicy
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPalette

class ScenarioCard(QFrame):
    def __init__(self, data, parent=None):
        super().__init__(parent)
        self.setObjectName("ScenarioCard")
        self.data = data
        self.setup_ui()
        self.setStyleSheet("background-color: white")
        # ใส่เงา
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(24)      # ความฟุ้งของเงา
        shadow.setXOffset(0)          # เงาแนวนอน
        shadow.setYOffset(4)          # เงาแนวตั้ง
        shadow.setColor(QColor(0, 0, 0, 40))  # สีเงา (โปร่งใส)

        self.setGraphicsEffect(shadow)
        
    def setup_ui(self):
        # Card Layout
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # --- Header Section (ID & Role) ---
        header_layout = QHBoxLayout()
        
        # ID Badge
        id_label = QLabel(f"#{self.data['id']}")
        id_label.setObjectName("CardId")
        header_layout.addWidget(id_label)
        
        # Role Label
        role_label = QLabel(self.data['user_role'])
        role_label.setObjectName("CardRole")
        role_label.setWordWrap(True)
        header_layout.addWidget(role_label, 1) # Stretch factor 1 to take remaining space
        
        layout.addLayout(header_layout)
        
        # Separator Line
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setFrameShadow(QFrame.Shadow.Sunken)
        line.setStyleSheet("background-color: #F0F0F0; max-height: 1px;")
        layout.addWidget(line)
        
        # --- Content Section (Scenario & Result) ---
        
        # Scenario
        self.add_section_label(layout, "เหตุการณ์สมมติ")
        self.add_content_label(layout, self.data['scenario'])
        
        # Spacing
        layout.addSpacing(8)
        
        # Result
        self.add_section_label(layout, "ตัวอย่างโครงการ")
        self.add_content_label(layout, self.data['expected_result'])
        
        # Set fixed width if needed, or let it be responsive
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)

    def add_section_label(self, layout, text):
        label = QLabel(text)
        label.setObjectName("CardLabel")
        layout.addWidget(label)
        layout.addSpacing(8)

    def add_content_label(self, layout, text):
        label = QLabel()
        label.setText(f"<p style='line-height:140%;'>{text}</p>")
        label.setObjectName("CardContent")
        label.setWordWrap(True)
        layout.addWidget(label)
