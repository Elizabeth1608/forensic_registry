"""Модуль со стилями интерфейса (QSS) для приложения."""

# 1. «Классический юридический» — синий + серый
MAIN_WINDOW_STYLE = """
QMainWindow {
    background-color: #F5F7FA;
}

QPushButton {
    background-color: #1F3A5F; /* Primary */
    color: #FFFFFF;
    border-radius: 6px;
    padding: 8px 16px;
    font-weight: bold;
    font-size: 13px;
}

QPushButton:hover {
    background-color: #3E5C82; /* Primary light */
}

QPushButton:pressed {
    background-color: #152740;
}

QTableWidget {
    background-color: #FFFFFF; /* Surface */
    color: #1A2433; /* Text primary */
    border: 1px solid #D6DEE8; /* Border */
    border-radius: 8px;
    gridline-color: #D6DEE8;
    font-size: 13px;
    selection-background-color: #E8EDF5;
    selection-color: #1A2433;
}

QHeaderView::section {
    background-color: #1F3A5F;
    color: #FFFFFF;
    font-weight: bold;
    padding: 6px;
    border: 1px solid #3E5C82;
}

QLabel {
    font-size: 14px;
    font-weight: bold;
    color: #1A2433;
}

QStatusBar {
    background-color: #1F3A5F;
    color: #FFFFFF;
}
"""

# Стиль для диалога (светлый)
DIALOG_STYLE = """
QDialog {
    background-color: #F5F7FA;
}
QPushButton {
    background-color: #1F3A5F;
    color: white;
    border-radius: 5px;
    padding: 6px 12px;
    font-weight: bold;
}
QPushButton:hover {
    background-color: #3E5C82;
}
QLineEdit, QComboBox, QDateEdit {
    background-color: #FFFFFF;
    border: 1px solid #D6DEE8;
    border-radius: 4px;
    padding: 5px;
    color: #1A2433;
}
QLabel {
    color: #1A2433;
}
"""