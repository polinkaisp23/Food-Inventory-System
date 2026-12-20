"""Общий стиль приложения по руководству столовой."""

APP_STYLE = """
QMainWindow, QStackedWidget, QWidget#central_widget {
    background-color: #FFFFFF;
    color: #1B2B3D;
}
QWidget {
    color: #1B2B3D;
}
QFrame#header_frame {
    background-color: #264E3F;
    border: none;
}
QLabel#app_title_lbl, QLabel#fio_lbl, QLabel#role_lbl {
    color: white;
    background: transparent;
}
QLabel#app_title_lbl {
    font-size: 21pt;
    font-weight: bold;
}
QLabel#fio_lbl {
    font-size: 13pt;
    font-weight: bold;
}
QLabel#role_lbl {
    color: #DCEAF7;
    font-size: 10pt;
}
QFrame#auth_card {
    background: #F7FAFC;
    border: 1px solid #D5E1EB;
    border-radius: 12px;
}
QLabel#auth_title_lbl, QLabel#page_title_lbl {
    font-size: 19pt;
    font-weight: bold;
    color: #264E3F;
}
QLabel#auth_error_lbl {
    color: #A52A2A;
}
QPushButton {
    background-color: #3D7A5E;
    color: white;
    border: 1px solid #3D7A5E;
    border-radius: 5px;
    padding: 8px 14px;
    min-height: 23px;
}
QPushButton:hover {
    background-color: #2C6049;
    border-color: #2C6049;
}
QPushButton:pressed {
    background-color: #264E3F;
}
QPushButton:disabled {
    color: #697B8C;
    background-color: #EEF5EF;
    border-color: #D3DCE5;
}
QPushButton[secondary="true"] {
    background: white;
    color: #3D7A5E;
}
QPushButton[secondary="true"]:hover {
    background: #EEF5EF;
}
QPushButton[danger="true"] {
    color: #A52A2A;
    background: white;
    border-color: #BA5555;
}
QPushButton[danger="true"]:hover {
    background: #FCE7E7;
}
QLineEdit, QComboBox, QDateEdit, QSpinBox, QTextEdit, QPlainTextEdit {
    background-color: white;
    border: 1px solid #8EA3B9;
    border-radius: 4px;
    padding: 6px;
    selection-background-color: #3D7A5E;
    selection-color: white;
}
QLineEdit:read-only, QTextEdit:read-only, QPlainTextEdit:read-only {
    background-color: #F1F4F7;
}
QLineEdit:focus, QComboBox:focus, QTextEdit:focus, QPlainTextEdit:focus {
    border: 1px solid #3D7A5E;
}
QComboBox QAbstractItemView {
    background: white;
    selection-background-color: #3D7A5E;
    selection-color: white;
}
QTableWidget, QTableView {
    background: white;
    border: 1px solid #D5E1EB;
    gridline-color: #FFFFFF;
    alternate-background-color: #F4F7FA;
    selection-background-color: #3D7A5E;
    selection-color: white;
}
QHeaderView::section {
    background-color: #264E3F;
    color: white;
    font-weight: bold;
    padding: 8px 5px;
    border: 1px solid #D5E1EB;
}
QScrollBar:vertical {
    background: #F1F4F7;
    width: 12px;
}
QScrollBar::handle:vertical {
    background: #A7BBD0;
    min-height: 24px;
    border-radius: 5px;
}
QToolTip {
    background: #FFFBE8;
    color: #1B2B3D;
    border: 1px solid #A7BBD0;
}
"""
