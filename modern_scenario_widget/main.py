import sys
import os

# Ensure the current directory is in the path so imports work
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)

from PySide6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QLabel
from PySide6.QtCore import Qt

from widgets.card_list import CardListWidget
from data import SCENARIO_DATA
from styles import MODERN_STYLE

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Modern Scenario Widget")
        self.resize(1000, 600)
        
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Title
        title = QLabel("ลักษณะงานและโครงงาน")
        title.setStyleSheet("font-family: 'Prompt'; font-size: 28px; font-weight: bold; color: #1a73e8; margin-bottom: 10px;")
        layout.addWidget(title)
        
        # List Container
        self.card_list = CardListWidget()
        layout.addWidget(self.card_list)

    def load_data(self):
        self.card_list.load_data(SCENARIO_DATA)

def main():
    app = QApplication(sys.argv)
    
    # Apply modern stylesheet
    app.setStyleSheet(MODERN_STYLE)
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
