
import json
import os
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import Paragraph, SimpleDocTemplate, Table, TableStyle, Spacer, PageBreak, Image

# Load JSON data
def load_data(json_path):
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data

# Register Thai Font
def register_font():
    font_path = 'assets/THSarabunNew.ttf'
    if not os.path.exists(font_path):
        print(f"Error: Font file '{font_path}' not found.")
        return False
    pdfmetrics.registerFont(TTFont('THSarabunNew', font_path))
    return True

# Clean text to remove problem characters like zero-width space
def clean_text(text):
    if not text:
        return "-"
    if isinstance(text, str):
        return text.replace('\u200b', '').strip()
    return str(text)

def create_student_story(student, styles):
    story = []
    
    # Extract Data
    student_id = clean_text(student.get('student_id', 'unknown'))
    name = clean_text(student.get('name', 'unknown'))

    # Add Icon
    if os.path.exists('assets/icon.png'):
        im = Image('assets/icon.png')
        # Scale image if needed (maintain aspect ratio)
        # Check image size? For now, let's constrain height to approx 2.5cm
        im_height = 2.5 * cm
        im_width = im.drawWidth * (im_height / im.drawHeight)
        im.drawHeight = im_height
        im.drawWidth = im_width
        story.append(im)
        story.append(Spacer(1, 0.2*cm))

    # Header
    story.append(Paragraph("รายงานผลการฝึกประสบการณ์/สหกิจศึกษา", styles['ThaiTitle']))
    story.append(Spacer(1, 0.3*cm))
    
    story.append(Paragraph(f"<b>ชื่อ-สกุล:</b> {name}", styles['ThaiInfoBig']))
    story.append(Paragraph(f"<b>รหัสนักศึกษา:</b> {student_id}", styles['ThaiInfoBig']))
    
    # Line Separator (using a Table to mimic a line is one way, or just an HR Flowable if custom defined)
    # Simple HR using Table
    story.append(Spacer(1, 0.2*cm))
    hr_data = [[""]]
    hr_table = Table(hr_data, colWidths=[17*cm], rowHeights=[1]) # 1 point high
    hr_table.setStyle(TableStyle([
        ('LINEBELOW', (0,0), (-1,-1), 1, colors.black),
    ]))
    story.append(hr_table)
    story.append(Spacer(1, 0.5*cm))

    # Internship Info Table (Layout for Label: Value)
    # We use a table for the form-like layout to ensure alignment
    info_style = styles['ThaiLabelValue']
    
    def info_row(label, value):
        return [
            Paragraph(f"{label}:", styles['ThaiLabel']),
            Paragraph(clean_text(value), styles['ThaiValue'])
        ]

    info_data = []
    info_data.append(info_row("สถานประกอบการ", student.get('location')))
    info_data.append(info_row("ประเภทกิจการ", student.get('sector')))
    info_data.append(info_row("แผนก", student.get('department')))
    info_data.append(info_row("ขอบเขตงาน", student.get('scope')))
    
    job_groups = student.get('job_groups', [])
    info_data.append(info_row("กลุ่มงาน", ", ".join(job_groups)))
    
    info_table = Table(info_data, colWidths=[3.5*cm, 13.5*cm])
    info_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 0),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 1*cm))

    # Progress Section
    story.append(Paragraph("ความก้าวหน้าการฝึกงาน", styles['ThaiHeader']))
    story.append(Spacer(1, 0.2*cm))
    
    # Progress Table
    progress = student.get('progress', {})
    sections = [
        ('report_2m', "รายงาน 2 เดือน"),
        ('supervision_1', "นิเทศครั้งที่ 1"),
        ('supervision_2', "นิเทศครั้งที่ 2"),
        ('project', "โครงงาน"),
        ('report_send', "ส่งเล่มรายงาน"),
        ('final_present', "สอบนำเสนอ")
    ]
    
    table_headers = ["รายการ", "สถานะ", "เกรด", "หมายเหตุ"]
    table_data = []
    
    # Header Row
    table_data.append([
        Paragraph(h, styles['TableHeader']) for h in table_headers
    ])
    
    for key, label in sections:
        item = progress.get(key, {})
        status = "ผ่าน" if item.get('status') else "ไม่ผ่าน/ยังไม่ส่ง"
        grade = item.get('grade', '-')
        note = item.get('note', '')
        
        row = [
            Paragraph(label, styles['TableCell']),
            Paragraph(status, styles['TableCellCenter']),
            Paragraph(grade, styles['TableCellCenter']),
            Paragraph(clean_text(note), styles['TableCell'])
        ]
        table_data.append(row)
        
    prog_table = Table(table_data, colWidths=[4*cm, 3*cm, 2*cm, 8*cm], repeatRows=1)
    prog_table.setStyle(TableStyle([
        ('FONT', (0, 0), (-1, -1), 'THSarabunNew', 16),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
        ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('PADDING', (0, 0), (-1, -1), 6),
    ]))
    
    story.append(prog_table)
    story.append(PageBreak())
    
    return story

def export_to_pdf(data, output_path):
    if not register_font():
        return False, "Font not found"

    try:
        doc = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            rightMargin=2*cm,
            leftMargin=2*cm,
            topMargin=2*cm,
            bottomMargin=2*cm
        )
        
        # Define Styles
        styles = getSampleStyleSheet()
        # Adding custom Thai styles
        styles.add(ParagraphStyle(name='ThaiTitle', fontName='THSarabunNew', fontSize=20, alignment=1, leading=28))
        styles.add(ParagraphStyle(name='ThaiHeader', fontName='THSarabunNew', fontSize=18, leading=24))
        styles.add(ParagraphStyle(name='ThaiInfoBig', fontName='THSarabunNew', fontSize=18, leading=24, spaceAfter=6))
        styles.add(ParagraphStyle(name='ThaiLabel', fontName='THSarabunNew', fontSize=16, leading=18))
        styles.add(ParagraphStyle(name='ThaiValue', fontName='THSarabunNew', fontSize=16, leading=18))
        styles.add(ParagraphStyle(name='ThaiLabelValue', fontName='THSarabunNew', fontSize=16, leading=18))
        
        styles.add(ParagraphStyle(name='TableHeader', fontName='THSarabunNew', fontSize=16, leading=18, alignment=1))
        styles.add(ParagraphStyle(name='TableCell', fontName='THSarabunNew', fontSize=16, leading=18))
        styles.add(ParagraphStyle(name='TableCellCenter', fontName='THSarabunNew', fontSize=16, leading=18, alignment=1))
    
        full_story = []
        for student in data:
            full_story.extend(create_student_story(student, styles))
            
        doc.build(full_story)
        return True, f"Successfully exported to '{output_path}'"
    except Exception as e:
        return False, str(e)

# Import PySide6 for File Dialog
try:
    from PySide6.QtWidgets import QApplication, QFileDialog
    HAS_PYSIDE = True
except ImportError:
    HAS_PYSIDE = False
    print("Warning: PySide6 not found. Falling back to console input.")

# ... (rest of imports)

def main():
    if not register_font():
        return

    data = load_data('data/db_students.json')
    
    output_filename = 'all_students_report.pdf'
    full_output_path = ''

    if HAS_PYSIDE:
        # Use PySide6 File Dialog
        try:
            # Create hidden app
            app = QApplication([])
            
            # Options
            options = QFileDialog.Options()
            file_name, _ = QFileDialog.getSaveFileName(
                None,
                "Save Report As",
                "all_students_report.pdf",
                "PDF Files (*.pdf);;All Files (*)",
                options=options
            )
            
            if file_name:
                full_output_path = file_name
            else:
                print("Export cancelled.")
                return
                
        except Exception as e:
            print(f"Error using File Dialog: {e}")
            # Fallback could go here, but let's just exit or ask console
            return
            
    else:
        # Fallback to Console Input
        print("=== Export PDF Configuration ===")
        default_dir = os.getcwd()
        output_dir = input(f"Enter output directory (default '{default_dir}'): ").strip()
        if not output_dir:
            output_dir = default_dir
        
        default_filename = 'all_students_report.pdf'
        output_filename = input(f"Enter filename (default '{default_filename}'): ").strip()
        if not output_filename:
            output_filename = default_filename
            
        if not output_filename.lower().endswith('.pdf'):
            output_filename += '.pdf'
            
        full_output_path = os.path.join(output_dir, output_filename)
        
        if not os.path.exists(output_dir):
            try:
                os.makedirs(output_dir)
            except OSError as e:
                print(f"Error creating directory: {e}")
                return

    print(f"Generating PDF at: {full_output_path}")

    # Setup Document
    try:
        doc = SimpleDocTemplate(
            full_output_path,
            pagesize=A4,
            rightMargin=2*cm,
            leftMargin=2*cm,
            topMargin=2*cm,
            bottomMargin=2*cm
        )
        
        # Define Styles
        styles = getSampleStyleSheet()
        # Adding custom Thai styles
        styles.add(ParagraphStyle(name='ThaiTitle', fontName='THSarabunNew', fontSize=22, alignment=1, leading=28))
        styles.add(ParagraphStyle(name='ThaiHeader', fontName='THSarabunNew', fontSize=20, leading=24))
        styles.add(ParagraphStyle(name='ThaiInfoBig', fontName='THSarabunNew', fontSize=20, leading=24, spaceAfter=6))
        styles.add(ParagraphStyle(name='ThaiLabel', fontName='THSarabunNew', fontSize=16, leading=18))
        styles.add(ParagraphStyle(name='ThaiValue', fontName='THSarabunNew', fontSize=16, leading=18))
        styles.add(ParagraphStyle(name='ThaiLabelValue', fontName='THSarabunNew', fontSize=16, leading=18))
        
        styles.add(ParagraphStyle(name='TableHeader', fontName='THSarabunNew', fontSize=16, leading=18, alignment=1))
        styles.add(ParagraphStyle(name='TableCell', fontName='THSarabunNew', fontSize=16, leading=18))
        styles.add(ParagraphStyle(name='TableCellCenter', fontName='THSarabunNew', fontSize=16, leading=18, alignment=1))
    
        full_story = []
        for student in data:
            full_story.extend(create_student_story(student, styles))
            
        doc.build(full_story)
        print(f"Completed! Successfully exported to '{full_output_path}'.")
    except Exception as e:
        print(f"Error generating PDF: {e}")

if __name__ == "__main__":
    main()
