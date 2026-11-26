"""Главный модуль приложения «Реестр судебных дел»."""
import sys
import csv
from PyQt5.QtWidgets import (QApplication, QMainWindow, QTableWidgetItem,
                              QDialog, QMessageBox, QFileDialog, QHeaderView,
                              QShortcut, QToolTip)
from PyQt5.QtGui import QKeySequence, QIcon, QColor, QBrush
from PyQt5.QtCore import Qt, QEvent

from ui_py.main_window_ui import Ui_MainWindow
from ui_py.case_dialog_ui import Ui_Dialog
from stats_dialog import StatsDialog  # ← Импорт окна статистики
import database
import styles


class CaseDialog(QDialog, Ui_Dialog):
    """Диалог добавления/редактирования дела."""
    
    def __init__(self, case_data=None):
        super().__init__()
        self.setupUi(self)
        self.setStyleSheet(styles.DIALOG_STYLE)
        self.case_data = case_data
        
        if case_data:
            self.setWindowTitle("Редактирование дела")
            self.edit_number.setText(case_data["number"])
            self.edit_article.setText(case_data["article"] or "")
            self.edit_court.setText(case_data["court"] or "")
            self.edit_status.setCurrentText(case_data["status"] or "В работе")
        else:
            self.setWindowTitle("Новое дело")
        
        self.btn_ok.clicked.connect(self.save)
        self.btn_cancel.clicked.connect(self.reject)
    
    def save(self):
        """Проверяет поля и сохраняет."""
        number = self.edit_number.text().strip()
        if not number:
            QMessageBox.warning(self, "Ошибка", "Введите номер дела!")
            return
        self.accept()
    
    def get_data(self):
        """Возвращает данные из полей."""
        return {
            "number": self.edit_number.text().strip(),
            "article": self.edit_article.text().strip(),
            "court": self.edit_court.text().strip(),
            "date": self.edit_date.date().toString("yyyy-MM-dd"),
            "status": self.edit_status.currentText(),
        }


class MainWindow(QMainWindow, Ui_MainWindow):
    """Главное окно приложения."""
    
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.setWindowTitle("Реестр судебных дел")
        self.setWindowIcon(QIcon("icons/app.png"))
        
        # Применяем стиль к главному окну
        self.setStyleSheet(styles.MAIN_WINDOW_STYLE)
        
        # Настройка таблицы
        self.table.setEditTriggers(self.table.NoEditTriggers)
        self.table.setSelectionBehavior(self.table.SelectRows)
        self.table.setSelectionMode(self.table.SingleSelection)
        
        # Настройка ширины столбцов
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.Stretch)  # Статья
        header.setSectionResizeMode(2, QHeaderView.Stretch)  # Суд
        
        # Включаем фильтр событий для подсказок
        self.table.viewport().installEventFilter(self)
        
        # Подключение кнопок
        self.btn_add.clicked.connect(self.add_case)
        self.btn_edit.clicked.connect(self.edit_case)
        self.btn_delete.clicked.connect(self.delete_case)
        self.btn_export.clicked.connect(self.export_csv)
        self.btn_stats.clicked.connect(self.show_stats)  # ← Кнопка статистики
        
        # Горячие клавиши
        self.setup_shortcuts()
        
        # Двойной клик по таблице = редактирование
        self.table.doubleClicked.connect(self.edit_case)
        
        # Загрузка данных
        self.load_data()
    
    def setup_shortcuts(self):
        """Настраивает горячие клавиши."""
        QShortcut(QKeySequence("Ctrl+N"), self, self.add_case)
        QShortcut(QKeySequence("Ctrl+E"), self, self.edit_case)
        QShortcut(QKeySequence("Delete"), self, self.delete_case)
        QShortcut(QKeySequence("Ctrl+S"), self, self.show_stats)  # ← Ctrl+S
    
    def eventFilter(self, source, event):
        """Показывает подсказку для иконок в таблице."""
        if source == self.table.viewport() and event.type() == QEvent.ToolTip:
            pos = event.pos()
            index = self.table.indexAt(pos)
            if index.isValid() and index.column() == 0:
                tooltip = self.table.item(index.row(), 0).toolTip()
                if tooltip:
                    QToolTip.showText(event.globalPos(), tooltip, self.table)
                    return True
        return super().eventFilter(source, event)
    
    def load_data(self):
        """Загружает дела из БД в таблицу."""
        cases = database.get_all_cases()
        self.table.setRowCount(len(cases))
        
        for i, case in enumerate(cases):
            # 1. Номер дела + иконка + подсказка
            item = QTableWidgetItem(case["number"])
            if case["status"] == "В работе":
                item.setIcon(QIcon("icons/computer.png"))
                item.setToolTip("Статус: В работе\nЭкспертиза: Компьютерно-техническая")
            elif case["status"] == "Завершено":
                item.setIcon(QIcon("icons/handwriting.png"))
                item.setToolTip("Статус: Завершено\nЭкспертиза: Почерковедческая")
            else:
                item.setIcon(QIcon("icons/ballistics.png"))
                item.setToolTip("Статус: Приостановлено\nЭкспертиза: Баллистическая")
            self.table.setItem(i, 0, item)
            
            # 2. Статья, Суд, Дата
            self.table.setItem(i, 1, QTableWidgetItem(case["article"] or ""))
            self.table.setItem(i, 2, QTableWidgetItem(case["court"] or ""))
            self.table.setItem(i, 3, QTableWidgetItem(case["date"] or ""))
            
            # 3. Статус с цветом
            status_item = QTableWidgetItem(case["status"] or "")
            if case["status"] == "В работе":
                status_item.setForeground(QBrush(QColor("#2E7D32")))  # Зелёный
            elif case["status"] == "Завершено":
                status_item.setForeground(QBrush(QColor("#5A6B80")))  # Серый
            elif case["status"] == "Приостановлено":
                status_item.setForeground(QBrush(QColor("#E6A700")))  # Янтарный
            elif case["status"] == "Обжаловано":
                status_item.setForeground(QBrush(QColor("#C62828")))  # Красный
            status_item.setToolTip(case["status"])
            self.table.setItem(i, 4, status_item)
            
            # Сохраняем ID в UserRole
            self.table.item(i, 0).setData(Qt.UserRole, case["id"])
        
        self.label_stats.setText(f"Статистика: {len(cases)} дел")
        self.statusbar.showMessage(f"Загружено дел: {len(cases)}")
    
    def show_stats(self):
        """Открывает окно статистики."""
        dlg = StatsDialog()
        dlg.exec_()
    
    def add_case(self):
        """Открывает диалог добавления."""
        dlg = CaseDialog()
        if dlg.exec_() == QDialog.Accepted:
            data = dlg.get_data()
            try:
                database.add_case(data["number"], data["article"],
                                  data["court"], data["date"], data["status"])
                self.load_data()
                self.statusbar.showMessage("Дело добавлено")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", str(e))
    
    def get_selected_case(self):
        """Возвращает данные выделенного дела."""
        row = self.table.currentRow()
        if row < 0:
            return None
        case_id = self.table.item(row, 0).data(Qt.UserRole)
        for case in database.get_all_cases():
            if case["id"] == case_id:
                return case
        return None
    
    def edit_case(self):
        """Открывает диалог редактирования."""
        case = self.get_selected_case()
        if not case:
            QMessageBox.warning(self, "Ошибка", "Выберите дело!")
            return
        
        dlg = CaseDialog(case)
        if dlg.exec_() == QDialog.Accepted:
            data = dlg.get_data()
            database.update_case(case["id"], data["number"], data["article"],
                                 data["court"], data["date"], data["status"])
            self.load_data()
            self.statusbar.showMessage("Дело изменено")
    
    def delete_case(self):
        """Удаляет выбранное дело."""
        case = self.get_selected_case()
        if not case:
            QMessageBox.warning(self, "Ошибка", "Выберите дело!")
            return
        
        reply = QMessageBox.question(self, "Удаление",
                                      f"Удалить дело {case['number']}?",
                                      QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            database.delete_case(case["id"])
            self.load_data()
            self.statusbar.showMessage("Дело удалено")
    
    def export_csv(self):
        """Экспортирует дела в CSV."""
        path, _ = QFileDialog.getSaveFileName(self, "Экспорт в CSV",
                                               "", "CSV (*.csv)")
        if not path:
            return
        
        cases = database.get_all_cases()
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["№ дела", "Статья", "Суд", "Дата", "Статус"])
            for case in cases:
                writer.writerow([case["number"], case["article"],
                                 case["court"], case["date"], case["status"]])
        
        self.statusbar.showMessage(f"Экспортировано: {path}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    database.init_db()
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())