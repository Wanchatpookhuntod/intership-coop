import sys
import json
import re
from collections import Counter

from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                               QLabel, QPushButton, QFileDialog, QComboBox, QLineEdit, 
                               QTableWidget, QTableWidgetItem, QHeaderView, QFrame, QScrollArea,
                               QGridLayout, QMessageBox, QGraphicsDropShadowEffect, QListView, QDialog)
from PySide6.QtCore import QMargins, Qt, QSize, QPropertyAnimation, QEasingCurve, Signal
from PySide6.QtGui import QFont, QColor, QPalette, QPainter
from PySide6.QtCharts import (QChart, QChartView, QPieSeries, QPieSlice, 
                              QHorizontalBarSeries, QHorizontalStackedBarSeries, QStackedBarSeries, QBarSet, QBarCategoryAxis, QValueAxis, QScatterSeries)


# --- Custom Widgets ---
font_normal = QFont("Prompt", 11)

class KPICard(QFrame):
    doubleClicked = Signal()

    def __init__(self, title, color_hex, bg_color, parent=None):
        super().__init__(parent)
        self.setFrameShape(QFrame.StyledPanel)
        self.setStyleSheet(f"""
            KPICard {{
                background-color: {bg_color};
                border-radius: 16px;
                border: 1px solid #f3f4f6;
            }}
            QLabel {{ border: none; background: transparent; font-family: 'Prompt'; }}
        """)
        
        # Add Shadow
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(4)
        shadow.setColor(QColor(0, 0, 0, 15))
        self.setGraphicsEffect(shadow)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        self.title_label = QLabel(title)
        self.title_label.setStyleSheet(f"color: {color_hex}; font-size: 16px; font-weight: 600; font-family: 'Prompt';")
        
        self.value_label = QLabel("0")
        self.value_label.setStyleSheet(f"color: {color_hex}; font-size: 36px; font-weight: 800; font-family: 'Prompt';")
        
        self.unit_label = QLabel("")
        self.unit_label.setStyleSheet(f"color: {color_hex}; font-size: 14px; margin-bottom: 6px; font-family: 'sans-serif';")
        
        # Bottom row for value and unit
        value_layout = QHBoxLayout()
        value_layout.addWidget(self.value_label)
        value_layout.addWidget(self.unit_label)
        value_layout.addStretch()
        
        layout.addWidget(self.title_label)
        layout.addLayout(value_layout)

    def mouseDoubleClickEvent(self, event):
        self.doubleClicked.emit()
        super().mouseDoubleClickEvent(event)

    def update_value(self, value, unit=""):
        self.value_label.setText(str(value))
        self.unit_label.setText(unit)

class PopupCard(QFrame):
    def __init__(self, title, subtitle, color, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"""
            QFrame {{
                background-color: white;
                border: 1px solid #e5e7eb;
                border-radius: 12px;
            }}
            QLabel {{ border: none; background: transparent; font-family: 'Prompt'; }}
        """)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        
        # Color indicator
        indicator = QFrame()
        indicator.setFixedWidth(4)
        indicator.setStyleSheet(f"background-color: {color}; border-radius: 2px;")
        layout.addWidget(indicator)
        
        content = QVBoxLayout()
        content.setSpacing(4)
        
        t = QLabel(title)
        t.setStyleSheet("font-size: 16px; font-weight: 600; color: #1f2937;")
        t.setWordWrap(True)
        content.addWidget(t)
        
        if subtitle:
            s = QLabel(subtitle)
            s.setStyleSheet("font-size: 13px; color: #6b7280;")
            s.setWordWrap(True)
            content.addWidget(s)
            
        layout.addLayout(content)

class StudentCard(QFrame):
    def __init__(self, data, parent=None):
        super().__init__(parent)
        self.setFrameShape(QFrame.StyledPanel)
        self.data = data
        
        # Determine job opportunity status
        job_keywords = re.compile(r"(ทำงานต่อ|ได้งาน|พูดคุยเรื่องอยากให้ นศ ทำงานต่อ)", re.IGNORECASE)
        report = data.get('progress', {}).get('report_2m', {})
        note = report.get('note', '') or '-'
        has_opp = bool(note and job_keywords.search(note))
        
        # Style
        border_color = "#10b981" if has_opp else "#e5e7eb" 
        bg_color = "#f0fdf4" if has_opp else "white" 

        self.setStyleSheet(f"""
            StudentCard {{
                background-color: {bg_color};
                border-radius: 12px;
                border: 1px solid {border_color};
            }}
            QLabel {{ border: none; background: transparent; }}
        """)
        
        # Shadow
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(10)
        shadow.setXOffset(0)
        shadow.setYOffset(2)
        shadow.setColor(QColor(0, 0, 0, 10))
        self.setGraphicsEffect(shadow)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(24, 24, 24, 24)
        
        # 1. Header: Name, ID, Job Badge
        header_layout = QHBoxLayout()
        name_lbl = QLabel(f"{data.get('name', '-')}  <span style='color:#6b7280; font-size:14px;'>({data.get('student_id', '-')})</span>")
        name_lbl.setStyleSheet("font-size: 18px; font-weight: 700; color: #111827;")
        header_layout.addWidget(name_lbl)
        header_layout.addStretch()
        
        if has_opp:
            opp_badge = QLabel("✨ มีโอกาสได้งาน")
            opp_badge.setStyleSheet("""
                background-color: #dcfce7; color: #15803d;
                padding: 6px 12px; border-radius: 20px; font-size: 13px; font-weight: 600;
            """)
            header_layout.addWidget(opp_badge)
        
        layout.addLayout(header_layout)
        
        # Separator line
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet("background-color: #e5e7eb; max-height: 1px;")
        layout.addWidget(line)
        
        # 2. Details Grid (Location, Sector, Dept, Scope)
        grid = QGridLayout()
        grid.setVerticalSpacing(15)
        grid.setHorizontalSpacing(24)
        
        # Set column widths (ratio: 25 : 15 : 20 : 40)
        grid.setColumnStretch(0, 25)
        grid.setColumnStretch(1, 15)
        grid.setColumnStretch(2, 20)
        grid.setColumnStretch(3, 40)
        
        def add_field(row, col, label, value):
            lbl = QLabel(f"{label}")
            lbl.setStyleSheet("color: #6b7280; font-weight: 600; font-size: 13px;")
            val = QLabel(str(value))
            val.setStyleSheet("color: #374151; font-size: 14px;")
            val.setWordWrap(True)
            grid.addWidget(lbl, row, col)
            grid.addWidget(val, row+1, col)

        add_field(0, 0, "สถานที่ฝึก", data.get('location', '-'))
        add_field(0, 1, "ประเภทองค์กร", data.get('sector', '-'))
        add_field(0, 2, "แผนก", data.get('department', '-'))
        add_field(0, 3, "ขอบเขตงาน", data.get('scope', '-'))
        
        layout.addLayout(grid)
        
        # 3. Footer: Grade & Note
        footer_bg = QFrame()
        footer_bg.setStyleSheet("background-color: rgba(243, 244, 246, 0.5); border-radius: 8px;")
        footer_layout = QVBoxLayout(footer_bg)
        
        grade_row = QHBoxLayout()
        grade_lbl = QLabel("ผลการประเมิน (2 เดือน):")
        grade_lbl.setStyleSheet("font-weight: 600; color: #4b5563;")
        grade_val = QLabel(report.get('grade', '-'))
        
        # Grade Color
        g = report.get('grade', '-').upper()
        g_color = "#10b981" if g in ['A', 'A+'] else "#f59e0b" if g in ['B', 'B+'] else "#6b7280"
        grade_val.setStyleSheet(f"font-weight: 800; font-size: 16px; color: {g_color};")
        
        grade_row.addWidget(grade_lbl)
        grade_row.addWidget(grade_val)
        grade_row.addStretch()
        
        note_lbl = QLabel(f"<b>หมายเหตุ:</b> {note}")
        note_lbl.setWordWrap(True)
        note_lbl.setStyleSheet("color: #4b5563; margin-top: 4px; line-height: 1.4;")
        
        footer_layout.addLayout(grade_row)
        footer_layout.addWidget(note_lbl)
        
        layout.addWidget(footer_bg)

# --- Main Application ---

class DashboardApp(QWidget):
    def __init__(self):
        super().__init__()
        
        # Data
        self.all_students = []
        
        # Modern UI Stylesheet
        self.setStyleSheet("""
            QWidget { font-family: 'Inter', 'Segoe UI', sans-serif; }
            
            /* Typography */
            QLabel { color: #1f2937; }
            
            /* Inputs & Dropdowns */
            QComboBox, QLineEdit {
                padding: 10px 12px;
                border: 1px solid #e5e7eb;
                border-radius: 8px;
                background-color: white;
                color: #374151;
                font-size: 16px;
                min-height: 24px;
            }
            QComboBox:focus, QLineEdit:focus {
                border-color: #3b82f6;
                outline: none;
            }
            QComboBox::drop-down {
                subcontrol-origin: padding;
                subcontrol-position: top right;
                width: 30px;
                border-left-width: 0px;
                border-top-right-radius: 8px;
                border-bottom-right-radius: 8px;

            }
            QComboBox QAbstractItemView {
                border: 1px solid #e5e7eb;
                background-color: white;
                selection-background-color: #eff6ff;
                selection-color: #1d4ed8;
                padding: 4px;
                border-radius: 8px;
                outline: 0px;
            }
            QComboBox QAbstractItemView::item {
                padding: 2px 10px;
                margin: 2px 0px;
                min-height: 24px;
            }
            
            /* Buttons */
            QPushButton {
                background-color: #3b82f6; 
                color: white;
                padding: 10px 20px;
                border-radius: 8px;
                font-weight: 600;
                font-size: 14px;
                border: none;
            }
            QPushButton:hover { background-color: #2563eb; cursor: pointer; }
            QPushButton:pressed { background-color: #1d4ed8; }
            
            /* Tables */
            QTableWidget {
                background-color: white;
                border: 1px solid #e5e7eb;
                border-radius: 12px;
                gridline-color: transparent; /* Remove grid lines for cleaner look */
                selection-background-color: #eff6ff;
                selection-color: #1e3a8a;
            }
            QHeaderView::section {
                background-color: #f9fafb;
                padding: 12px;
                border: none;
                border-bottom: 2px solid #e5e7eb;
                font-weight: 700;
                color: #6b7280;
                font-size: 12px;
                text-transform: uppercase;
                letter-spacing: 0.5px;
            }
            
            /* Frames / Cards */
            QFrame { border: none; } /* Default no border */
            
            /* Scrollbars */
            QScrollBar:vertical {
                border: none;
                background: #f3f4f6;
                width: 10px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background: #cbd5e1;
                min-height: 20px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical:hover { background: #94a3b8; }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                border: none; background: none;
            }
        """)

        # Main Layout
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0) # Use ScrollArea for margins
        
        # Scroll Area for the whole page
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("background: transparent;") # Transparent to show window bg
        
        content_widget = QWidget()
        content_widget.setObjectName("content")
        # content_widget.setStyleSheet("#content { background-color: #f3f4f6; }")
        
        scroll.setWidget(content_widget)
        self.content_layout = QVBoxLayout(content_widget)
        self.content_layout.setSpacing(24)
        self.content_layout.setContentsMargins(32, 32, 32, 32)
        
        self.main_layout.addWidget(scroll)

        # 1. Header Section
        self.setup_header()
        
        # 2. Filters Section
        self.setup_filters()
        
        # 3. KPI Cards Section
        self.setup_kpis()
        
        # 4. Charts Section
        self.setup_charts()
        
        # 5. Card Grid Section
        self.setup_card_grid()

        # Initial State
        self.set_ui_enabled(True)
        self.all_students = []

    def setup_header(self):
        header_layout = QHBoxLayout()
        
        title = QLabel("Dashboard")
        title.setStyleSheet("font-family: Prompt; font-size: 28px; font-weight: bold; color: #1d4ed8; border: none;")
        
        header_layout.addWidget(title)
        header_layout.addStretch()
        
        self.content_layout.addLayout(header_layout)

    def update_data(self, records):
        """Receive data from MainWindow and update dashboard"""
        self.all_students = records
        self.populate_filters()
        self.apply_filters()
        self.set_ui_enabled(True)

    def setup_filters(self):
        filter_group = QFrame()
        filter_group.setStyleSheet("background-color: white; border-radius: 12px; solid #e5e7eb; border: 1px solid #e5e7eb;")
        f_layout = QVBoxLayout(filter_group)
        f_layout.setContentsMargins(20, 20, 20, 20)
        
        # Grid for filters
        grid = QGridLayout()
        grid.setSpacing(15)
        
        # Row 1
        bg_color = "background-color: #f7f8fa;"
        f_color = "border:none; color: #919194; font-family: Prompt;"
        n = QLabel("ชื่อ-รหัสนักศึกษา")
        n.setStyleSheet(f_color)
        grid.addWidget(n, 0, 0)
        self.cb_student = QComboBox()
        self.cb_student.setStyleSheet(bg_color)
        self.cb_student.setView(QListView())
        self.cb_student.addItem("ทั้งหมด", None)
        self.cb_student.currentIndexChanged.connect(self.apply_filters)
        grid.addWidget(self.cb_student, 1, 0)
        
        p = QLabel("สถานที่ฝึก")
        p.setStyleSheet(f_color)
        grid.addWidget(p, 0, 1)
        self.cb_location = QComboBox()
        self.cb_location.setStyleSheet(bg_color)
        self.cb_location.setView(QListView())
        self.cb_location.addItem("ทั้งหมด")
        self.cb_location.currentIndexChanged.connect(self.apply_filters)
        grid.addWidget(self.cb_location, 1, 1)

        o = QLabel("ประเภทองค์กร")
        o.setStyleSheet(f_color)
        grid.addWidget(o, 0, 2)
        self.cb_sector = QComboBox()
        self.cb_sector.setStyleSheet(bg_color)
        self.cb_sector.setView(QListView())
        self.cb_sector.addItem("ทั้งหมด")
        self.cb_sector.currentIndexChanged.connect(self.apply_filters)
        grid.addWidget(self.cb_sector, 1, 2)

        j = QLabel("กลุ่มงาน (Job Group)")
        j.setStyleSheet(f_color)
        grid.addWidget(j, 0, 3)
        self.cb_job_group = QComboBox()
        self.cb_job_group.setStyleSheet(bg_color)
        self.cb_job_group.setView(QListView())
        self.cb_job_group.addItem("ทั้งหมด")
        self.cb_job_group.currentIndexChanged.connect(self.apply_filters)
        grid.addWidget(self.cb_job_group, 1, 3)

        # Row 2
        s = QLabel("คำค้น (Department, Scope, Note)")
        s.setStyleSheet(f_color)
        grid.addWidget(s, 2, 0, 1, 2)
        self.txt_search = QLineEdit()
        self.txt_search.setStyleSheet(bg_color)
        self.txt_search.setPlaceholderText("ค้นหา...")
        self.txt_search.textChanged.connect(self.apply_filters)
        grid.addWidget(self.txt_search, 3, 0, 1, 2)
        
        w = QLabel("โอกาสได้งาน")
        w.setStyleSheet(f_color)
        grid.addWidget(w, 2, 2)
        self.cb_job = QComboBox()
        self.cb_job.setStyleSheet(bg_color)
        self.cb_job.setView(QListView())
        self.cb_job.addItem("ทั้งหมด", "all")
        self.cb_job.addItem("มีโอกาสได้งาน", "has_opportunity")
        self.cb_job.addItem("ไม่มีโอกาส/ไม่ชัดเจน", "no_opportunity")
        self.cb_job.currentIndexChanged.connect(self.apply_filters)
        grid.addWidget(self.cb_job, 3, 2)

        # Grade Filter
        g = QLabel("เกรด (Grade)")
        g.setStyleSheet(f_color)
        grid.addWidget(g, 2, 3)
        self.cb_grade = QComboBox()
        self.cb_grade.setStyleSheet(bg_color)
        self.cb_grade.setView(QListView())
        self.cb_grade.addItem("ทั้งหมด")
        self.cb_grade.currentIndexChanged.connect(self.apply_filters)
        grid.addWidget(self.cb_grade, 3, 3)

        f_layout.addLayout(grid)
        self.content_layout.addWidget(filter_group)

    def setup_kpis(self):
        kpi_layout = QGridLayout()
        kpi_layout.setSpacing(20)
        
        self.kpi_total = KPICard("จำนวนนักศึกษาทั้งหมด","#ffffff", "#3b82f6") # Blue
        self.kpi_locs = KPICard("จำนวนสถานที่ฝึก (แห่ง)","#ffffff", "#10b981") # Green
        self.kpi_grade = KPICard("นศ. เกรด A/A+ (2M)","#ffffff", "#f59e0b") # Yellow
        self.kpi_job = KPICard("นศ. มีโอกาสได้งานต่อ","#ffffff", "#ef4444") # Red
        
        # Connect signals
        self.kpi_total.doubleClicked.connect(self.show_total_details)
        self.kpi_locs.doubleClicked.connect(self.show_location_details)
        self.kpi_grade.doubleClicked.connect(self.show_grade_details)
        self.kpi_job.doubleClicked.connect(self.show_job_details)

        kpi_layout.addWidget(self.kpi_total, 0, 0)
        kpi_layout.addWidget(self.kpi_locs, 0, 1)
        kpi_layout.addWidget(self.kpi_grade, 0, 2)
        kpi_layout.addWidget(self.kpi_job, 0, 3)
        
        self.content_layout.addLayout(kpi_layout)

    def show_detail_popup(self, title, data_list, color="#3b82f6"):
        dialog = QDialog(self)
        dialog.setWindowTitle(title)
        dialog.resize(500, 600)
        dialog.setStyleSheet("background-color: #f9fafb;")
        
        layout = QVBoxLayout(dialog)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("background: transparent;")
        
        container = QWidget()
        container_layout = QVBoxLayout(container)
        container_layout.setSpacing(12)
        container_layout.setContentsMargins(10, 10, 10, 10)
        container_layout.setAlignment(Qt.AlignTop)
        
        for item in data_list:
            card = PopupCard(item['title'], item['subtitle'], color)
            container_layout.addWidget(card)
            
        scroll.setWidget(container)
        layout.addWidget(scroll)
        
        btn_close = QPushButton("ปิด")
        btn_close.clicked.connect(dialog.accept)
        btn_close.setStyleSheet("""
            QPushButton {
                background-color: #e5e7eb; color: #374151; 
                border: none; padding: 8px 16px; border-radius: 6px; font-family: 'Prompt';
            }
            QPushButton:hover { background-color: #d1d5db; }
        """)
        layout.addWidget(btn_close)
        
        dialog.exec()

    def show_total_details(self):
        if not self.all_students: return
        data = getattr(self, 'current_data', self.all_students)
        
        items = []
        for s in data:
            items.append({
                'title': f"{s.get('name', '-')} ({s.get('student_id', '-')})",
                'subtitle': f"{s.get('location', '-')} | {s.get('sector', '-')}"
            })
        
        self.show_detail_popup("รายชื่อนักศึกษาทั้งหมด", items, "#3b82f6")

    def show_location_details(self):
        if not self.all_students: return
        data = getattr(self, 'current_data', self.all_students)
        
        # Group students by location
        loc_students = {}
        for s in data:
            loc = s.get('location')
            if loc:
                if loc not in loc_students:
                    loc_students[loc] = []
                loc_students[loc].append(s.get('name', '-'))
        
        items = []
        for loc, students in sorted(loc_students.items()):
            student_list = ", ".join(students)
            items.append({
                'title': loc,
                'subtitle': f"นักศึกษา: {student_list}"
            })
            
        self.show_detail_popup("รายชื่อสถานที่ฝึกงานและนักศึกษา", items, "#10b981")

    def show_grade_details(self):
        if not self.all_students: return
        data = getattr(self, 'current_data', self.all_students)
        
        items = []
        for s in data:
            report = s.get('progress', {}).get('report_2m', {})
            grade = report.get('grade', '').upper()
            if grade in ['A', 'A+']:
                items.append({
                    'title': f"{s.get('name', '-')} ({s.get('student_id', '-')})",
                    'subtitle': f"เกรด: {grade} | {s.get('location', '-')}"
                })
        
        self.show_detail_popup("นักศึกษาที่ได้เกรด A/A+", items, "#f59e0b")

    def show_job_details(self):
        if not self.all_students: return
        data = getattr(self, 'current_data', self.all_students)
        job_keywords = re.compile(r"(ทำงานต่อ|ได้งาน|พูดคุยเรื่องอยากให้ นศ ทำงานต่อ)", re.IGNORECASE)
        
        items = []
        for s in data:
            report = s.get('progress', {}).get('report_2m', {})
            note = report.get('note', '')
            if note and job_keywords.search(note):
                items.append({
                    'title': f"{s.get('name', '-')} ({s.get('student_id', '-')})",
                    'subtitle': f"{note}"
                })
        
        self.show_detail_popup("รายชื่อนักศึกษาที่มีโอกาสได้งาน", items, "#ef4444")

    def setup_charts(self):
        charts_wrapper = QVBoxLayout()
        charts_wrapper.setSpacing(20)

        w_bar = 260

        # --- Row 1 ---
        row1_layout = QHBoxLayout()
        row1_layout.setSpacing(20)
        
        # --- Chart 1: Sector (Donut) ---
        self.chart_sector_frame = QFrame()
        self.chart_sector_frame.setStyleSheet("background-color: white; border-radius: 12px; border: 1px solid #e5e7eb;")
        l1 = QVBoxLayout(self.chart_sector_frame)
        l_type = QLabel("สัดส่วนนักศึกษาตามประเภทองค์กร")
        l_type.setStyleSheet("border: none; font-family: 'Prompt'; padding: 0px")
        l1.addWidget(l_type)
        
        self.chart_sector = QChart()
        self.chart_sector.setAnimationOptions(QChart.SeriesAnimations)
        self.chart_sector.legend().setAlignment(Qt.AlignRight)
        
        self.view_sector = QChartView(self.chart_sector)
        self.view_sector.setRenderHint(QPainter.Antialiasing)
        self.view_sector.setMinimumHeight(w_bar)
        self.view_sector.setStyleSheet("border:none; margin-bottom: 20px")
        l1.addWidget(self.view_sector)
        
        # --- Chart 2: Grades (Horizontal Bar) ---
        self.chart_grade_frame = QFrame()
        self.chart_grade_frame.setStyleSheet("background-color: white; border-radius: 12px; border: 1px solid #e5e7eb;")
        l2 = QVBoxLayout(self.chart_grade_frame)
        l_grade = QLabel("ผลประเมิน (เกรด)")
        l_grade.setStyleSheet("border:none; font-family: 'Prompt';")
        l2.addWidget(l_grade)
        
        self.chart_grade = QChart()
        self.chart_grade.setAnimationOptions(QChart.SeriesAnimations)
        self.chart_grade.legend().setVisible(False)
        
        self.view_grade = QChartView(self.chart_grade)
        self.view_grade.setRenderHint(QPainter.Antialiasing)
        self.view_grade.setMinimumHeight(w_bar)
        self.view_grade.setStyleSheet("border:none; font-family: 'Prompt';")
        l2.addWidget(self.view_grade)

        # --- Chart 3: Job Groups ---
        self.chart_group_frame = QFrame()
        self.chart_group_frame.setStyleSheet("background-color: white; border-radius: 12px; border: 1px solid #e5e7eb;")
        l3 = QVBoxLayout(self.chart_group_frame)
        l_group = QLabel("กลุ่มงาน (Job Groups)")
        l_group.setStyleSheet("border:none; font-family: 'Prompt';")
        l3.addWidget(l_group)
        
        self.chart_group = QChart()
        self.chart_group.setAnimationOptions(QChart.SeriesAnimations)
        self.chart_group.legend().setVisible(False)
        
        self.view_group = QChartView(self.chart_group)
        self.view_group.setRenderHint(QPainter.Antialiasing)
        self.view_group.setMinimumHeight(w_bar)
        self.view_group.setStyleSheet("border:none; font-family: 'Prompt';")
        l3.addWidget(self.view_group)
        


        row1_layout.addWidget(self.chart_sector_frame, 1)
        row1_layout.addWidget(self.chart_grade_frame, 1)
        row1_layout.addWidget(self.chart_group_frame, 1)
        charts_wrapper.addLayout(row1_layout)

        self.content_layout.addLayout(charts_wrapper)



    def setup_card_grid(self):
        # Frame to hold the grid
        self.grid_container = QWidget()
        self.grid_container.setStyleSheet("background-color: transparent;")
        
        self.card_grid_layout = QGridLayout(self.grid_container)
        self.card_grid_layout.setSpacing(24)
        self.card_grid_layout.setContentsMargins(0, 0, 0, 0)
        self.card_grid_layout.setAlignment(Qt.AlignTop)
        
        lbl = QLabel("ข้อมูลนักศึกษา (รายบุคคล)")
        lbl.setStyleSheet("font-family:Prompt; font-size: 24px; font-weight: bold; color: #1d4ed8; margin-bottom: 6px; margin-top: 16px;")
        
        wrapper = QVBoxLayout()
        wrapper.addWidget(lbl)
        wrapper.addWidget(self.grid_container)
        
        self.content_layout.addLayout(wrapper)

    def set_ui_enabled(self, enabled):
        self.cb_student.setEnabled(enabled)
        self.cb_location.setEnabled(enabled)
        self.cb_sector.setEnabled(enabled)
        self.cb_job_group.setEnabled(enabled)
        self.cb_job.setEnabled(enabled)
        self.cb_grade.setEnabled(enabled)
        self.txt_search.setEnabled(enabled)

    def populate_filters(self):
        self.cb_student.blockSignals(True)
        self.cb_location.blockSignals(True)
        self.cb_sector.blockSignals(True)
        self.cb_job_group.blockSignals(True)
        self.cb_grade.blockSignals(True)
        
        self.cb_student.clear()
        self.cb_student.addItem("ทั้งหมด", None)
        self.cb_location.clear()
        self.cb_location.addItem("ทั้งหมด")
        self.cb_sector.clear()
        self.cb_sector.addItem("ทั้งหมด")
        self.cb_job_group.clear()
        self.cb_job_group.addItem("ทั้งหมด")
        self.cb_grade.clear()
        self.cb_grade.addItem("ทั้งหมด")
        
        locations = set()
        sectors = set()
        job_groups = set()
        grades = set()
        
        for s in self.all_students:
            # Student
            display = f"{s.get('name', '')} ({s.get('student_id', '')})"
            self.cb_student.addItem(display, s.get('student_id'))
            
            # Location
            loc = s.get('location')
            if loc: locations.add(loc)
            
            # Sector
            sec = s.get('sector')
            if sec: sectors.add(sec)

            # Job Groups
            groups = s.get('job_groups')
            if groups:
                for g in groups:
                    job_groups.add(g)
            
            # Grade
            report = s.get('progress', {}).get('report_2m', {})
            g = report.get('grade')
            if g and g != "-":
                grades.add(g)
            
        for loc in sorted(locations):
            self.cb_location.addItem(loc)
            
        for sec in sorted(sectors):
            self.cb_sector.addItem(sec)

        for grp in sorted(job_groups):
            self.cb_job_group.addItem(grp)

        for g in sorted(grades):
            self.cb_grade.addItem(g)

        self.cb_student.blockSignals(False)
        self.cb_location.blockSignals(False)
        self.cb_sector.blockSignals(False)
        self.cb_job_group.blockSignals(False)
        self.cb_grade.blockSignals(False)

    def apply_filters(self):
        if not self.all_students:
            return

        # Get filter values
        sel_student_id = self.cb_student.currentData()
        sel_location = self.cb_location.currentText()
        sel_sector = self.cb_sector.currentText()
        sel_job_group = self.cb_job_group.currentText()
        sel_grade = self.cb_grade.currentText()
        sel_job_mode = self.cb_job.currentData()
        search_txt = self.txt_search.text().lower().strip()

        job_keywords = re.compile(r"(ทำงานต่อ|ได้งาน|พูดคุยเรื่องอยากให้ นศ ทำงานต่อ)", re.IGNORECASE)

        filtered = []
        for s in self.all_students:
            # 1. Student
            if sel_student_id and s.get('student_id') != sel_student_id:
                continue
            
            # 2. Location
            if sel_location != "ทั้งหมด" and s.get('location') != sel_location:
                continue
            
            # 3. Sector
            if sel_sector != "ทั้งหมด" and s.get('sector') != sel_sector:
                continue

            # 4. Job Group
            if sel_job_group != "ทั้งหมด":
                groups = s.get('job_groups')
                if not groups or sel_job_group not in groups:
                    continue
            
            # 5. Grade
            if sel_grade != "ทั้งหมด":
                report = s.get('progress', {}).get('report_2m', {})
                grade = report.get('grade', '-')
                if grade != sel_grade:
                    continue

            # 6. Search
            if search_txt:
                report = s.get('progress', {}).get('report_2m', {})
                note = report.get('note', '') if report else ''
                combined = f"{s.get('name','')} {s.get('student_id','')} {s.get('department','')} {s.get('scope','')} {note}".lower()
                if search_txt not in combined:
                    continue
            
            # 7. Job
            report = s.get('progress', {}).get('report_2m', {})
            note = report.get('note', '') if report else ''
            has_job_opp = bool(job_keywords.search(note)) if note else False
            
            if sel_job_mode == "has_opportunity" and not has_job_opp:
                continue
            if sel_job_mode == "no_opportunity" and has_job_opp:
                continue
                
            filtered.append(s)

        self.update_dashboard(filtered)

    def update_dashboard(self, data):
        self.current_data = data
        self.update_kpis(data)
        self.update_card_grid(data)
        self.update_charts(data)

    def update_kpis(self, data):
        total = len(data)
        locs = len(set(s.get('location') for s in data if s.get('location')))
        a_grade = 0
        job_ops = 0
        job_keywords = re.compile(r"(ทำงานต่อ|ได้งาน|พูดคุยเรื่องอยากให้ นศ ทำงานต่อ)", re.IGNORECASE)
        
        for s in data:
            report = s.get('progress', {}).get('report_2m', {})
            if not report.get('status'): continue
            
            grade = report.get('grade', '').upper()
            if grade in ['A', 'A+']:
                a_grade += 1
                
            note = report.get('note', '')
            if note and job_keywords.search(note):
                job_ops += 1

        self.kpi_total.update_value(total, "คน")
        self.kpi_locs.update_value(locs, "แห่ง")
        self.kpi_grade.update_value(a_grade, "คน")
        self.kpi_job.update_value(job_ops, "คน")

    def update_card_grid(self, data):
        # Clear existing items
        while self.card_grid_layout.count():
            item = self.card_grid_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()
        
        # Populate
        columns = 1 
        for i, student in enumerate(data):
            row = i // columns
            col = i % columns
            card = StudentCard(student)
            # card.setFixedHeight(220) # REMOVE FIXED HEIGHT
            self.card_grid_layout.addWidget(card, row, col)

    def update_charts(self, data):
        self.update_sector_chart(data)
        self.update_grade_chart(data)
        self.update_job_group_chart(data)

    def update_job_group_chart(self, data):
        self.chart_group.removeAllSeries()
        for axis in self.chart_group.axes():
            self.chart_group.removeAxis(axis)
            
        # Count groups
        group_counts = Counter()
        for s in data:
            groups = s.get('job_groups')
            if groups is None: groups = []
            for g in groups:
                group_counts[g] += 1
                
        if not group_counts:
            return

        # Sort by count
        sorted_groups = group_counts.most_common()
        
        # Use StackedBarSeries to allow different colors per bar
        series = QHorizontalStackedBarSeries()
        series.setBarWidth(0.8)
        
        # Color Palette
        colors = [
            "#3b82f6", "#8b5cf6", "#ec4899", "#ef4444", "#f97316", 
            "#eab308", "#14b8a6", "#06b6d4"
        ]
        
        categories = []
        max_val = 0
        
        # Prepare categories (Reverse order for display)
        for group, count in reversed(sorted_groups):
            categories.append(group)
            if count > max_val: max_val = count
            
        # Create sets
        for i, group in enumerate(categories):
            count = group_counts[group]
            bar_set = QBarSet(group)
            bar_set.setColor(QColor(colors[i % len(colors)]))
            
            values = [0] * len(categories)
            values[i] = count
            bar_set.append(values)
            series.append(bar_set)

        self.chart_group.addSeries(series)
        
        # Axes
        axis_y = QBarCategoryAxis()
        axis_y.append(categories)
        axis_y.setGridLineVisible(False)
        self.chart_group.addAxis(axis_y, Qt.AlignLeft)
        series.attachAxis(axis_y)
        
        # Calculate ranges for axes
        max_val = max([group_counts[g] for g in categories]) if categories else 0
        if max_val == 0: max_val = 1
        
        # Top range with padding (20% + 1 unit)
        top_range = max_val * 1.2 + 1
        
        # Axis X (Values) - Main Axis for Bars
        axis_x = QValueAxis()
        axis_x.setRange(0, top_range)
        axis_x.setLabelFormat("%d")
        axis_x.setGridLineVisible(False)
        axis_x.setLabelsVisible(False)
        axis_x.setLineVisible(False)

        self.chart_group.addAxis(axis_x, Qt.AlignBottom)
        series.attachAxis(axis_x)

        # Add Labels using ScatterSeries
        lbl_series = QScatterSeries()
        lbl_series.setPointLabelsVisible(True)
        lbl_series.setPointLabelsFormat("@xPoint คน")
        lbl_series.setPointLabelsClipping(False)
        lbl_series.setMarkerSize(1)
        lbl_series.setColor(QColor("transparent"))
        lbl_series.setBorderColor(QColor("transparent"))

        font = QFont()
        font.setFamily("Arial") 
        font.setPointSize(12) 
        lbl_series.setPointLabelsFont(font)
        
        # Secondary Axis for Labels (Shifted)
        offset = top_range * 0.05 
        axis_x_lbl = QValueAxis()
        axis_x_lbl.setRange(-offset, top_range - offset)
        axis_x_lbl.setVisible(False)
        self.chart_group.addAxis(axis_x_lbl, Qt.AlignBottom)
        
        for i, group in enumerate(categories):
            count = group_counts[group]
            if count > 0:
                lbl_series.append(count, i)
                
        self.chart_group.addSeries(lbl_series)
        lbl_series.attachAxis(axis_x_lbl)
        lbl_series.attachAxis(axis_y)


        

    def update_sector_chart(self, data):
        self.chart_sector.removeAllSeries()
        
        series = QPieSeries()
        series.setHoleSize(0.35)
        
        counts = Counter(s.get('sector', 'ไม่ระบุ') for s in data)
        
        # Colors: Blue, Yellow, Red, Green, Gray
        colors = [QColor('#3b82f6'), QColor('#f59e0b'), QColor('#ef4444'), QColor('#10b981'), QColor('#6b7280')]
        
        for i, (sector, count) in enumerate(counts.items()):
            slice_ = series.append(f"{sector} ({count})", count)
            slice_.setLabelVisible(True)
            slice_.setColor(colors[i % len(colors)])
        
        self.chart_sector.legend().setVisible(False)  
        self.chart_sector.addSeries(series)

    def update_grade_chart(self, data):
        self.chart_grade.removeAllSeries()
        # Remove old axes
        for axis in self.chart_grade.axes():
            self.chart_grade.removeAxis(axis)
            
        # Use StackedBarSeries (Vertical)
        series = QStackedBarSeries()
        series.setBarWidth(0.6)
        
        grade_order = ['N/A', 'F', 'D', 'C', 'B', 'A', 'A+']
        grade_counts = Counter()
        for s in data:
            report = s.get('progress', {}).get('report_2m', {})
            if report.get('status'):
                grade_counts[report.get('grade', 'N/A').upper()] += 1
            else:
                grade_counts['N/A'] += 1
        
        # Filter only grades with data
        categories = [g for g in grade_order if grade_counts[g] > 0]
        
        # Color Map
        color_map = {
            'A+': "#069c6a", 'A': '#10b981',  # Green
            'B+': '#3b82f6', 'B': '#3b82f6',  # Yellow
            'C+': '#f59e0b', 'C': '#f59e0b',  # Yellow
            'D+': '#f97316', 'D': '#f97316',  # Orange
            'F': '#dc2626',                   # Dark Red
            'N/A': "#adb3bd"                  # Gray
        }
        
        # Create one set per category (grade) to assign color
        for i, grade in enumerate(categories):
            bar_set = QBarSet(grade)
            bar_set.setColor(QColor(color_map.get(grade, '#6b7280')))
            
            # Values: 0 for other categories, count for this category
            values = [0] * len(categories)
            values[i] = grade_counts[grade]
            bar_set.append(values)
            
            series.append(bar_set)
        
        self.chart_grade.addSeries(series)
        
        # Axis X (Categories) - Bottom
        axis_x = QBarCategoryAxis()
        axis_x.append(categories)
        axis_x.setGridLineVisible(False)
        self.chart_grade.addAxis(axis_x, Qt.AlignBottom)
        series.attachAxis(axis_x)
        
        # Calculate ranges for axes
        max_val = max([grade_counts[g] for g in categories]) if categories else 0
        if max_val == 0: max_val = 1
        
        # Top range with padding (20% + 1 unit)
        top_range = max_val * 1.2 + 1
        
        # Limit Y-axis to not exceed 50 (User Request)
        if top_range > 50:
            top_range = 50

        # Axis Y (Values) - Left
        axis_y = QValueAxis()
        axis_y.setRange(0, top_range)
        axis_y.setLabelFormat("%d")
        axis_y.setGridLineVisible(False)
        axis_y.setLabelsVisible(False)
        axis_y.setLineVisible(False)

        self.chart_grade.addAxis(axis_y, Qt.AlignLeft)
        series.attachAxis(axis_y)

        # Add Labels using ScatterSeries
        lbl_series = QScatterSeries()
        lbl_series.setPointLabelsVisible(True)
        lbl_series.setPointLabelsFormat("@yPoint คน")
        lbl_series.setPointLabelsClipping(False)
        lbl_series.setMarkerSize(1)
        lbl_series.setColor(QColor("transparent"))
        lbl_series.setBorderColor(QColor("transparent"))

        font = QFont()
        font.setFamily("Arial") 
        font.setPointSize(12) 

        lbl_series.setPointLabelsFont(font)
            
        
        # Secondary Axis for Labels (Shifted Upwards)
        # Shift points UP by 5% of the total range
        offset = top_range * 0.05 
        axis_y_lbl = QValueAxis()
        axis_y_lbl.setRange(-offset, top_range - offset)
        axis_y_lbl.setVisible(False)
        self.chart_grade.addAxis(axis_y_lbl, Qt.AlignLeft)
        
        for i, grade in enumerate(categories):
            count = grade_counts[grade]
            if count > 0:
                lbl_series.append(i, count)
                
        self.chart_grade.addSeries(lbl_series)
        lbl_series.attachAxis(axis_x)
        lbl_series.attachAxis(axis_y_lbl)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # Global Font
    font = QFont("Inter", 10)
    font.setStyleHint(QFont.SansSerif)
    app.setFont(font)
    
    window = DashboardApp()
    window.show()
    sys.exit(app.exec())
