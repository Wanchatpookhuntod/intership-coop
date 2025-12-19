
PADDING = 20
FONT_FAMILY = "Sarabun, Prompt, Segoe UI, sans-serif"

MODERN_STYLE = f"""
* {{
    font-family: "{FONT_FAMILY}";
    font-size: 14px;
    color: #333333;
}}

# QMainWindow {{
#     background-color: #F8F9FA;
# }}

QTableWidget {{
    background-color: #FFFFFF;
    border: 1px solid #E0E0E0;
    border-radius: 8px;
    gridline-color: #F0F0F0;
    selection-background-color: #E8F0FE;
    selection-color: #1967D2;
    outline: none;
}}

QTableWidget::item {{
    padding: 12px;
    border-bottom: 1px solid #F0F0F0;
}}

QHeaderView::section {{
    background-color: #FFFFFF;
    color: #5F6368;
    font-weight: bold;
    border: none;
    border-bottom: 2px solid #1967D2;
    padding: 12px;
    font-size: 15px;
}}

QScrollBar:vertical {{
    border: none;
    background: #F1F1F1;
    width: 10px;
    margin: 0px 0px 0px 0px;
    border-radius: 5px;
}}

QScrollBar::handle:vertical {{
    background: #C1C1C1;
    min-height: 20px;
    border-radius: 5px;
}}


QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    border: none;
    background: none;
}}

/* Card Styles */
QFrame#ScenarioCard {{
    background-color: white;
    border: 1px solid #E0E0E0;
    border-radius: 14px;
}}

QFrame#ScenarioCard:hover {{
    border: 1px solid #1967D2;
    background-color: white;
}}

QLabel#CardId {{
    color: white;
    font-size: 12px;
    font-weight: bold;
    background-color: white;
}}

QLabel#CardRole {{
    color: #1967D2;
    font-family: 'Prompt';
    font-size: 18px;
    font-weight: bold;
    background-color: white;
}}

QLabel#CardLabel {{
    color: #5F6368;
    font-size: 12px;
    font-weight: bold;
    text-transform: uppercase;
}}

QLabel#CardContent {{
    color: #333333;
    font-size: 16px;
    line-height: 1.4;
    background-color: white;
}}
"""
