from PySide6.QtWidgets import QWidget, QVBoxLayout, QScrollArea
from PySide6.QtCore import Qt
from .scenario_card import ScenarioCard

class CardListWidget(QScrollArea):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setFrameShape(QScrollArea.Shape.NoFrame)
        
        self.container = QWidget()
        self.container.setStyleSheet("background-color: #F0F4F8;;")
        
        self.layout = QVBoxLayout(self.container)
        self.layout.setSpacing(15)
        self.layout.setContentsMargins(0, 0, 20, 0) # Right margin for scrollbar
        self.layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        self.setWidget(self.container)

    def load_data(self, data):
        # Clear existing items
        while self.layout.count():
            item = self.layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()
        
        # Add new cards
        for item in data:
            card = ScenarioCard(item)
            self.layout.addWidget(card)
