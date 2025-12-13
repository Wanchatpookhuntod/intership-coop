# Internship Management System (ระบบจัดการข้อมูลนักศึกษาฝึกประสบการณ์และสหกิจ สาขาเทคโนโลยีมัลติมีเดีย มรภ.เทพสตรี)

ระบบจัดการข้อมูลและติดตามความคืบหน้านักศึกษาฝึกประสบการณ์และสหกิจ พัฒนาด้วย Python (PySide6)

## ฟีเจอร์หลัก (Features)

- **จัดการข้อมูลนักศึกษา**: เพิ่ม, ลบ, แก้ไข ข้อมูลนักศึกษาฝึกงานและสหกิจศึกษา
- **ติดตามความคืบหน้า**: บันทึกสถานะการส่งงาน (รายงาน 2 เดือน, นิเทศ, โครงงาน ฯลฯ) พร้อมให้เกรดและหมายเหตุ
- **Dashboard**: แสดงกราฟสรุปข้อมูล (Job Groups, Grades) แบบ Interactive
- **Export Data**:
  - **CSV**: ส่งออกข้อมูลทั้งหมดเป็นไฟล์ CSV
  - **PDF**: สร้างรายงานสรุปผลรายบุคคลเป็นไฟล์ PDF (รองรับภาษาไทยด้วยฟอนต์ TH Sarabun New)

## การติดตั้งและใช้งาน (Installation & Usage)

1. **ติดตั้ง Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **รันโปรแกรม**:
   ```bash
   python main.py
   ```

## โครงสร้างโปรเจกต์ (Project Structure)

### Root Directory
- **`main.py`**: จุดเริ่มต้นของโปรแกรม (Entry Point)
- **`constants.py`**: ค่าคงที่และการตั้งค่าระบบ (เช่น รายชื่อวิชา, Path ไฟล์ข้อมูล)
- **`utils.py`**: ฟังก์ชันช่วยเหลือทั่วไป (เช่น UI Helpers)
- **`export_pdf.py`**: โมดูลสำหรับสร้างไฟล์ PDF รายงาน (ใช้ ReportLab)
- **`requirements.txt`**: รายชื่อ Library ที่ต้องใช้

### ui/ (User Interface)
- **`main_window.py`**: หน้าต่างหลัก เชื่อมต่อทุกส่วนเข้าด้วยกัน
- **`management_tab.py`**: แท็บจัดการข้อมูลนักศึกษา (CRUD)
- **`overview_tab.py`**: แท็บตารางสรุปภาพรวม
- **`progress_page.py`**: หน้าบันทึกรายละเอียดความคืบหน้า
- **`dialogs.py`**: หน้าต่าง Popup สำหรับกรอกข้อมูล

### dashboard_intership/
- **`dashboard.py`**: หน้า Dashboard แสดงกราฟและสถิติ

### assets/
- เก็บไฟล์ทรัพยากร เช่น รูปภาพ (`icon.png`) และฟอนต์ (`THSarabunNew.ttf`)

### data/
- **`db_students.json`**: ไฟล์ฐานข้อมูล JSON (ถูกสร้างอัตโนมัติเมื่อบันทึก)

---
Developed by Wanchatpookhuntod
