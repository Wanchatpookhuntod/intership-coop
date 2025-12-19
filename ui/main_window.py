import os
import json
import csv
from PySide6.QtWidgets import (QMainWindow, QApplication, QWidget, QVBoxLayout, QHBoxLayout, 
                               QLabel, QPushButton, QStackedWidget, 
                               QMessageBox, QFileDialog, QFrame, QDialog, QButtonGroup)
from PySide6.QtCore import Qt, QMarginsF, QDate, Signal, QPropertyAnimation, QEasingCurve, QSize
from PySide6.QtGui import QIcon, QPixmap, QTextDocument, QPageSize, QPageLayout, QAction
from PySide6.QtPrintSupport import QPrinter
from constants import DEFAULT_FILENAME, MODERN_STYLESHEET, PROGRESS_ITEMS
from ui.management_tab import ManagementTab
from ui.overview_tab import OverviewTab
from ui.progress_page import ProgressPage
from ui.dialogs import AddStudentDialog
from export_pdf import export_to_pdf
from dashboard_intership.dashboard import DashboardApp
from modern_scenario_widget.widgets.card_list import CardListWidget
from modern_scenario_widget.data import SCENARIO_DATA

class SidebarButton(QPushButton):
    def __init__(self, text, icon_path=None, parent=None):
        super().__init__(text, parent)
        self.setCheckable(True)
        self.setFixedHeight(50)
        self.setCursor(Qt.PointingHandCursor)
        self.setStyleSheet("""
            QPushButton {
                text-align: left;
                padding-left: 20px;
                border: none;
                background-color: transparent;
                color: #64748B;
                font-family: 'Prompt';
                font-size: 16px;
                font-weight: 500;
                border-radius: 8px;
            }
            QPushButton:checked {
                background-color: #EFF6FF;
                color: #2563EB;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #F1F5F9;
                color: #334155;
            }
        """)

class Sidebar(QFrame):
    page_changed = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.expanded_width = 250
        self.collapsed_width = 60
        
        self.setFixedWidth(self.expanded_width)
        self.setStyleSheet("background-color: #e9eef6; border-right: 1px solid #E2E8F0;")
        self.setAttribute(Qt.WA_StyledBackground, True)
        #f0f4f8

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 20, 10, 20)
        layout.setSpacing(5)

        # Toggle Button
        self.btn_toggle = QPushButton("☰")
        self.btn_toggle.setFixedSize(40, 40)
        self.btn_toggle.setStyleSheet("border: none; font-size: 24px; color: #64748B; background: transparent;")
        self.btn_toggle.setCursor(Qt.PointingHandCursor)
        self.btn_toggle.clicked.connect(self.toggle)
        layout.addWidget(self.btn_toggle)

        self.btn_group = QButtonGroup(self)
        self.btn_group.setExclusive(True)
        
        self.btn_mgmt = self.create_btn("จัดการข้อมูล", 0)
        self.btn_overview = self.create_btn("ภาพรวมความคืบหน้า", 1)
        self.btn_dashboard = self.create_btn("Dashboard", 2)
        self.btn_scenario = self.create_btn("ลักษณะงานและโครงงาน", 4)
        
        layout.addWidget(self.btn_mgmt)
        layout.addWidget(self.btn_overview)
        layout.addWidget(self.btn_dashboard)
        layout.addWidget(self.btn_scenario)
        layout.addStretch()
        
        # Default selection
        self.btn_mgmt.setChecked(True)
        
        # Animation
        self.animation = QPropertyAnimation(self, b"minimumWidth")
        self.animation.setDuration(300)
        self.animation.setEasingCurve(QEasingCurve.InOutQuart)

    def create_btn(self, text, index):
        btn = SidebarButton(text)
        self.btn_group.addButton(btn, index)
        btn.clicked.connect(lambda: self.page_changed.emit(index))
        return btn
        
    def toggle(self):
        width = self.width()
        
        if width < self.expanded_width:
            new_width = self.expanded_width
            for btn in self.btn_group.buttons():
                btn.setVisible(True)
        else:
            new_width = self.collapsed_width
            for btn in self.btn_group.buttons():
                btn.setVisible(False)
            
        self.animation.setStartValue(width)
        self.animation.setEndValue(new_width)
        self.animation.start()
        
        # Update maximum width after animation if collapsing, or before if expanding
        if new_width == self.collapsed_width:
            self.animation.finished.connect(lambda: self.setMaximumWidth(self.collapsed_width))
        else:
            self.setMaximumWidth(new_width)
            try: self.animation.finished.disconnect() 
            except: pass

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.title_window = "ระบบจัดการข้อมูลนักศึกษาฝึกงานและสหกิจศึกษา"
        self.records = []
        self.current_filename = DEFAULT_FILENAME
        
        app = QApplication.instance()
        app.setStyleSheet(MODERN_STYLESHEET)
        
        self.init_ui()
        self.load_initial_data()


    def init_ui(self):
        # กำหนด Flag เพื่อซ่อนไอคอนสำหรับหน้าต่างหลัก
        self.setWindowFlags(Qt.Window | Qt.CustomizeWindowHint | Qt.WindowTitleHint | Qt.WindowMinimizeButtonHint | Qt.WindowMaximizeButtonHint | Qt.WindowCloseButtonHint)
        
        # ใช้ไอคอนโปร่งใส
        p = QPixmap(1, 1)
        p.fill(Qt.transparent)
        self.setWindowIcon(QIcon(p))

        self.setWindowTitle(f"{self.title_window} *{self.current_filename}")
        self.resize(1200, 850)

        menubar = self.menuBar()
        file_menu = menubar.addMenu("ไฟล์ (File)")
        
        act_new = QAction("สร้างไฟล์ใหม่", self); act_new.setShortcut("Ctrl+N"); act_new.triggered.connect(self.new_file)
        act_open = QAction("เปิดไฟล์", self); act_open.setShortcut("Ctrl+O"); act_open.triggered.connect(self.open_file)
        act_save = QAction("บันทึก", self); act_save.setShortcut("Ctrl+S"); act_save.triggered.connect(self.save_file)
        act_save_as = QAction("บันทึกเป็น...", self); act_save_as.setShortcut("Ctrl+Shift+S"); act_save_as.triggered.connect(self.save_file_as)
        
        file_menu.addAction(act_new)
        file_menu.addAction(act_open)
        file_menu.addAction(act_save)
        file_menu.addAction(act_save_as)
        file_menu.addSeparator()
        file_menu.addAction(QAction("Export CSV", self, triggered=self.export_csv))
        file_menu.addAction(QAction("Export PDF", self, triggered=self.export_pdf))
        file_menu.addSeparator()
        file_menu.addAction(QAction("ออก", self, triggered=self.close))

        main_toolbar = QHBoxLayout()
        main_toolbar.setContentsMargins(15, 10, 15, 5)
        
        # lbl_brand = QLabel("Internship Manager")
        # lbl_brand.setStyleSheet("font-size: 18px; font-weight: bold; color: #2563EB;")

        lbl_brand = QLabel()
        lbl_brand.setStyleSheet("padding-top: 16px; padding-left: 30px")
        pixmap = QPixmap("assets/logo.svg")  # เปลี่ยน path ตามจริง
        pixmap = pixmap.scaled(
            42, 42, 
            Qt.KeepAspectRatio, 
            Qt.SmoothTransformation
        )
        lbl_brand.setPixmap(pixmap)
        lbl_brand.setAlignment(Qt.AlignVCenter | Qt.AlignLeft)




        
        btn_save = QPushButton("บันทึก"); btn_save.clicked.connect(self.save_file)
        btn_save.setStyleSheet("""
                               QPushButton{
                               font-family:Prompt; 
                               color: white; 
                               background-color: #2563EB; 
                               width: 100px;
                               border-radius: 10px;
                               }
                               QPushButton:hover { background-color: #1D4ED8; }
                               """)

        main_toolbar.addWidget(lbl_brand)
        main_toolbar.addStretch()
        main_toolbar.addWidget(btn_save)

        central = QWidget(); self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar
        self.sidebar = Sidebar()
        self.sidebar.page_changed.connect(self.on_sidebar_changed)
        main_layout.addWidget(self.sidebar)

        # Content Area
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)
        main_layout.addWidget(content_widget)
        
        # Wrap toolbar in a widget
        toolbar_wrapper = QWidget()
        toolbar_wrapper.setLayout(main_toolbar)
        toolbar_wrapper.setStyleSheet("background-color: #f0f4f8;")
        content_layout.addWidget(toolbar_wrapper)

        self.stack = QStackedWidget()
        
        # Pages
        self.tab_mgmt = ManagementTab()
        self.tab_view = OverviewTab()
        self.tab_dashboard = DashboardApp()
        self.page_progress = ProgressPage()
        
        # Scenario Page
        self.page_scenario = QWidget()
        scenario_layout = QVBoxLayout(self.page_scenario)
        scenario_layout.setContentsMargins(20, 20, 20, 20)
        scenario_title = QLabel("ลักษณะงานและโครงงาน")
        scenario_title.setStyleSheet("font-family: 'Prompt'; font-size: 28px; font-weight: bold; color: #1a73e8; margin-bottom: 10px;")
        scenario_layout.addWidget(scenario_title)
        self.card_list = CardListWidget()
        self.card_list.load_data(SCENARIO_DATA)
        scenario_layout.addWidget(self.card_list)

        self.stack.addWidget(self.tab_mgmt)      # Index 0
        self.stack.addWidget(self.tab_view)      # Index 1
        self.stack.addWidget(self.tab_dashboard) # Index 2
        self.stack.addWidget(self.page_progress) # Index 3
        self.stack.addWidget(self.page_scenario) # Index 4
        
        content_layout.addWidget(self.stack)

        # Connections
        self.tab_mgmt.request_add_signal.connect(self.add_record)
        self.tab_mgmt.request_edit_signal.connect(self.edit_record)
        self.tab_mgmt.request_delete_signal.connect(self.delete_record)
        self.tab_mgmt.request_track_signal.connect(self.switch_to_progress_page)

        self.page_progress.go_back_signal.connect(self.switch_to_tabs_page)
        self.page_progress.save_completed_signal.connect(self.on_progress_saved)

        self.status_label = QLabel("พร้อมทำงาน")
        self.status_label.setStyleSheet("padding: 5px; color: #666;")
        self.statusBar().addWidget(self.status_label)

    def switch_to_progress_page(self, row_idx):
        student = self.records[row_idx]
        self.page_progress.load_data(student)
        self.stack.setCurrentIndex(3)
        self.status_label.setText(f"กำลังบันทึกข้อมูลของ: {student['name']}")

    def switch_to_tabs_page(self):
        self.stack.setCurrentIndex(0)
        self.sidebar.btn_group.button(0).setChecked(True)
        self.status_label.setText("หน้าหลัก")

    def on_sidebar_changed(self, index):
        self.stack.setCurrentIndex(index)
        if index == 1:
            self.tab_view.update_table(self.records)
        elif index == 2:
            self.tab_dashboard.update_data(self.records)

    def on_progress_saved(self):
        self.tab_mgmt.update_list(self.records)
        if self.tab_mgmt.current_selected_row != -1:
             self.tab_mgmt.show_student_detail(self.tab_mgmt.current_selected_row)

    def load_initial_data(self):
        if os.path.exists(DEFAULT_FILENAME):
            self.load_json(DEFAULT_FILENAME)
    
    def load_json(self, filename):
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                self.records = json.load(f)
            self.current_filename = filename
            self.tab_mgmt.update_list(self.records)
            self.tab_view.update_table(self.records)
            self.tab_dashboard.update_data(self.records)
            self.setWindowTitle(f"{self.title_window} *{self.current_filename}")
        except: pass

    def new_file(self):
        if QMessageBox.question(self, "สร้างใหม่", "ข้อมูลที่ยังไม่บันทึกจะหายไป ยืนยัน?", QMessageBox.Yes|QMessageBox.No) == QMessageBox.Yes:
            self.records = []; self.current_filename = "Untitled.json"
            self.tab_mgmt.update_list(self.records)
            self.tab_view.update_table(self.records)
            self.tab_dashboard.update_data(self.records)
            self.setWindowTitle(f"- {self.current_filename}")

    def open_file(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open", "", "JSON (*.json)")
        if path: self.load_json(path)

    def save_file(self):
        if self.current_filename == "Untitled.json": self.save_file_as()
        else: self.save_to_path(self.current_filename)

    def save_file_as(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save As", "", "JSON (*.json)")
        if path: self.save_to_path(path)

    def save_to_path(self, filename):
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.records, f, ensure_ascii=False, indent=4)
            self.current_filename = filename
            self.setWindowTitle(f"ระบบจัดการข้อมูล - {self.current_filename}")
            QMessageBox.information(self, "สำเร็จ", "บันทึกเรียบร้อย")
        except Exception as e: QMessageBox.critical(self, "Error", str(e))

    def add_record(self):
        dialog = AddStudentDialog(self, "เพิ่มข้อมูล")
        if dialog.exec() == QDialog.Accepted:
            new_d = dialog.get_data(); new_d["progress"] = {}
            self.records.append(new_d)
            self.tab_mgmt.update_list(self.records)
            self.status_label.setText("เพิ่มข้อมูลแล้ว")

    def edit_record(self, row_idx):
        d = self.records[row_idx]
        dialog = AddStudentDialog(self, "แก้ไขข้อมูล")
        dialog.set_data(d)
        if dialog.exec() == QDialog.Accepted:
            new_d = dialog.get_data()
            new_d["progress"] = d.get("progress", {})
            self.records[row_idx] = new_d
            self.tab_mgmt.update_list(self.records)
            self.tab_mgmt.show_student_detail(row_idx)

    def delete_record(self, row_idx):
        name = self.records[row_idx]['name']
        if QMessageBox.question(self, "ลบ", f"ลบ {name}?", QMessageBox.Yes|QMessageBox.No) == QMessageBox.Yes:
            del self.records[row_idx]
            self.tab_mgmt.update_list(self.records)

    def export_csv(self):
        default_name = "students_data.csv"
        path, _ = QFileDialog.getSaveFileName(self, "Export CSV", default_name, "CSV (*.csv)")
        if path:
            try:
                with open(path, 'w', encoding='utf-8-sig', newline='') as f:
                    cols = ["student_id", "name", "location", "sector", "department", "address", "scope", "job_groups"]
                    for k,_ in PROGRESS_ITEMS: cols.extend([f"Status_{k}", f"Note_{k}"])
                    writer = csv.DictWriter(f, fieldnames=cols); writer.writeheader()
                    for r in self.records:
                        row = {c: r.get(c,"") for c in ["student_id", "name", "location", "sector", "department", "address", "scope"]}
                        
                        # Handle job_groups list -> string
                        groups = r.get("job_groups")
                        if groups is None: groups = []
                        row["job_groups"] = ", ".join(groups) if isinstance(groups, list) else str(groups)

                        prog = r.get("progress", {})
                        for k,_ in PROGRESS_ITEMS:
                            item = prog.get(k, {})
                            done = item.get("status", False) if isinstance(item, dict) else item
                            note = item.get("note", "") if isinstance(item, dict) else ""
                            row[f"Status_{k}"] = "1" if done else "0"
                            row[f"Note_{k}"] = note
                        writer.writerow(row)
                QMessageBox.information(self, "สำเร็จ", "Export CSV แล้ว")
            except Exception as e: QMessageBox.critical(self, "Error", str(e))

    def export_pdf(self):
        default_name = "internship_report.pdf"
        path, _ = QFileDialog.getSaveFileName(self, "Export PDF", default_name, "PDF (*.pdf)")
        if not path:
            return

        # Use the new export_to_pdf function from export_pdf.py
        success, message = export_to_pdf(self.records, path)
        
        if success:
            QMessageBox.information(self, "สำเร็จ", message)
        else:
            QMessageBox.critical(self, "Error", f"เกิดข้อผิดพลาด: {message}")