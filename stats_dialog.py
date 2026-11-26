"""Диалог статистики по делам."""
from PyQt5.QtWidgets import QDialog
from ui_py.stats_dialog_ui import Ui_Dialog
import database
import styles


class StatsDialog(QDialog, Ui_Dialog):
    """Окно статистики."""
    
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.setStyleSheet(styles.DIALOG_STYLE)
        self.setWindowTitle("Статистика")
        self.btn_close.clicked.connect(self.accept)
        self.load_stats()
    
    def load_stats(self):
        """Загружает статистику из БД."""
        cases = database.get_all_cases()
        total = len(cases)
        in_work = sum(1 for c in cases if c["status"] == "В работе")
        completed = sum(1 for c in cases if c["status"] == "Завершено")
        suspended = sum(1 for c in cases if c["status"] == "Приостановлено")
        
        self.label_total.setText(f"Всего дел: {total}")
        self.label_in_work.setText(f"В работе: {in_work}")
        self.label_completed.setText(f"Завершено: {completed}")
        self.label_suspended.setText(f"Приостановлено: {suspended}")