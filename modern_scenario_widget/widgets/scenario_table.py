from PySide6.QtWidgets import QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor

class ScenarioTableWidget(QTableWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setColumnCount(4)
        self.setHorizontalHeaderLabels([
            "Users", 
            "ลักษณะงานและโครงงาน\n(User/Project)", 
            "เหตุการณ์สมมติ (Scenario)", 
            "ผลลัพธ์ที่คาดว่าจะได้รับ\n(Output)"
        ])
        
        self.setup_ui()

    def setup_ui(self):
        # Header configuration
        header = self.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents) # ID
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Interactive)      # User Role
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)          # Scenario
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)          # Result
        
        header.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        header.setFixedHeight(60)

        # Table configuration
        self.verticalHeader().setVisible(False)
        self.setShowGrid(True)
        self.setAlternatingRowColors(False)
        self.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.setWordWrap(True)
        
        # Set initial column widths
        self.setColumnWidth(1, 200)

    def load_data(self, data):
        self.setRowCount(len(data))
        
        for row, item in enumerate(data):
            # ID
            id_item = QTableWidgetItem(f"{item['id']}")
            id_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignTop)
            self.setItem(row, 0, id_item)
            
            # User Role
            role_item = QTableWidgetItem(item['user_role'])
            role_item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
            self.setItem(row, 1, role_item)
            
            # Scenario
            scenario_item = QTableWidgetItem(item['scenario'])
            scenario_item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
            self.setItem(row, 2, scenario_item)
            
            # Expected Result
            result_item = QTableWidgetItem(item['expected_result'])
            result_item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
            self.setItem(row, 3, result_item)
            
        self.resizeRowsToContents()
