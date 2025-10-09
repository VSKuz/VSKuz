import sys
import os
import json
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QVBoxLayout, QWidget, 
    QPushButton, QScrollArea, QHBoxLayout, QStackedWidget,
    QTextEdit
)
from PyQt6.QtCore import Qt, QStandardPaths, QTimer
from widgets import NoteWidget, TaskWidget

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Task & Notes Manager")
        self.setGeometry(100, 100, 800, 900)
        
        # Главный контейнер
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QVBoxLayout(self.central_widget)
        
        # Кнопки переключения
        self.tab_buttons = QHBoxLayout()
        self.notes_btn = QPushButton("Заметки")
        self.tasks_btn = QPushButton("Задачи")
        self.tab_buttons.addWidget(self.notes_btn)
        self.tab_buttons.addWidget(self.tasks_btn)
        self.main_layout.addLayout(self.tab_buttons)
        
        # Область с вкладками
        self.stacked_widget = QStackedWidget()
        self.main_layout.addWidget(self.stacked_widget)
        
        # ===== Вкладка заметок =====
        self.notes_tab = QWidget()
        self.notes_layout = QVBoxLayout(self.notes_tab)
        
        # Активные заметки
        self.notes_scroll = QScrollArea()
        self.notes_content = QWidget()
        self.notes_content_layout = QVBoxLayout(self.notes_content)
        self.notes_content_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.notes_content_layout.setSpacing(10)
        self.notes_scroll.setWidget(self.notes_content)
        self.notes_scroll.setWidgetResizable(True)
        self.notes_layout.addWidget(self.notes_scroll)
        
        # Кнопка добавления заметки
        self.add_note_btn = QPushButton("Добавить заметку")
        self.add_note_btn.clicked.connect(self.add_empty_note)
        self.notes_layout.addWidget(self.add_note_btn)
        
        # Удаленные заметки
        self.deleted_notes_header = QPushButton("▼ Удалённые заметки")
        self.deleted_notes_header.setCheckable(True)
        self.deleted_notes_header.setChecked(False)
        self.deleted_notes_header.clicked.connect(self.toggle_deleted_notes)
        self.notes_layout.addWidget(self.deleted_notes_header)
        
        self.deleted_notes_widget = QWidget()
        self.deleted_notes_layout = QVBoxLayout(self.deleted_notes_widget)
        self.deleted_notes_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.deleted_notes_layout.setSpacing(10)
        self.deleted_notes_widget.setVisible(False)
        self.notes_layout.addWidget(self.deleted_notes_widget)
        
        # ===== Вкладка задач =====
        self.tasks_tab = QWidget()
        self.tasks_layout = QVBoxLayout(self.tasks_tab)
        
        # Активные задачи
        self.active_tasks_scroll = QScrollArea()
        self.active_tasks_content = QWidget()
        self.active_tasks_layout = QVBoxLayout(self.active_tasks_content)
        self.active_tasks_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.active_tasks_layout.setSpacing(10)
        self.active_tasks_scroll.setWidget(self.active_tasks_content)
        self.active_tasks_scroll.setWidgetResizable(True)
        self.tasks_layout.addWidget(self.active_tasks_scroll)
        
        # Кнопка добавления задачи
        self.add_task_btn = QPushButton("Добавить задачу")
        self.add_task_btn.clicked.connect(self.add_empty_task)
        self.tasks_layout.addWidget(self.add_task_btn)
        
        # Выполненные задачи
        self.completed_header = QPushButton("▼ Выполненные задачи")
        self.completed_header.setCheckable(True)
        self.completed_header.setChecked(False)
        self.completed_header.clicked.connect(self.toggle_completed)
        self.tasks_layout.addWidget(self.completed_header)
        
        self.completed_widget = QWidget()
        self.completed_layout = QVBoxLayout(self.completed_widget)
        self.completed_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.completed_layout.setSpacing(10)
        self.completed_widget.setVisible(False)
        self.tasks_layout.addWidget(self.completed_widget)
        
        # Добавляем вкладки
        self.stacked_widget.addWidget(self.notes_tab)
        self.stacked_widget.addWidget(self.tasks_tab)
        
        # Подключаем переключение вкладок
        self.notes_btn.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(0))
        self.tasks_btn.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(1))
        
        # Загрузка данных
        self.load_initial_data()
        
        # Автоматическая подстройка размера после загрузки
        QTimer.singleShot(200, self.setup_auto_size_on_startup)

    def setup_auto_size_on_startup(self):
        """Автоматически подстраивает размер всех виджетов при запуске"""
        print("Подстройка размеров при запуске...")
        
        # Просто вызываем adjustContentHeight для всех заметок
        for i in range(self.notes_content_layout.count()):
            widget = self.notes_content_layout.itemAt(i).widget()
            if isinstance(widget, NoteWidget):
                widget.adjustContentHeight()
        
        # Подстраиваем удаленные заметки
        for i in range(self.deleted_notes_layout.count()):
            widget = self.deleted_notes_layout.itemAt(i).widget()
            if isinstance(widget, NoteWidget):
                widget.adjustContentHeight()
        
        # Принудительное обновление layout
        self.notes_content.updateGeometry()
        self.notes_content_layout.update()
        self.deleted_notes_widget.updateGeometry()
        self.deleted_notes_layout.update()
        self.active_tasks_content.updateGeometry()
        self.active_tasks_layout.update()
        self.completed_widget.updateGeometry()
        self.completed_layout.update()

    def load_initial_data(self):
        data = self.load_data()
        
        # Загружаем заметки
        for note in data.get("notes", []):
            note_widget = self.add_note(
                title=str(note.get("title", "")),
                content=str(note.get("content", ""))
            )
        
        # Загружаем удаленные заметки
        for note in data.get("deleted_notes", []):
            note_widget = self.add_note(
                title=str(note.get("title", "")),
                content=str(note.get("content", ""))
            )
            self.notes_content_layout.removeWidget(note_widget)
            self.deleted_notes_layout.addWidget(note_widget)
        
        # Загружаем задачи
        for task in data.get("tasks", []):
            task_widget = self.add_task(
                text=str(task.get("text", "")),
                is_checked=bool(task.get("checked", False))
            )

    def add_empty_note(self):
        note_widget = self.add_note("Новая заметка", "")
        return note_widget

    def add_empty_task(self):
        task_widget = self.add_task("Новая задача", False)
        return task_widget

    def add_note(self, title, content):
        note = NoteWidget(title, content)
        note.delete_btn.clicked.connect(lambda: self.move_note_to_trash(note))
        self.notes_content_layout.insertWidget(0, note)
        return note

    def add_task(self, text, is_checked):
        task = TaskWidget(text, is_checked)
        task.delete_requested.connect(lambda: self.remove_task(task))
        task.checked.connect(lambda checked: self.on_task_checked(task, checked))
        
        if is_checked:
            self.completed_layout.addWidget(task)
        else:
            self.active_tasks_layout.insertWidget(0, task)
        return task

    def move_note_to_trash(self, note):
        """Перемещает заметку в корзину"""
        self.notes_content_layout.removeWidget(note)
        self.deleted_notes_layout.insertWidget(0, note)
        
        # Меняем кнопку на полное удаление
        note.delete_btn.clicked.disconnect()
        note.delete_btn.clicked.connect(lambda: self.permanently_delete_note(note))
        note.delete_btn.setText("🗑️")  # Иконка корзины

    def permanently_delete_note(self, note):
        """Полностью удаляет заметку из корзины"""
        self.deleted_notes_layout.removeWidget(note)
        note.deleteLater()

    def remove_task(self, task):
        """Полностью удаляет задачу"""
        if self.active_tasks_layout.indexOf(task) != -1:
            self.active_tasks_layout.removeWidget(task)
        else:
            self.completed_layout.removeWidget(task)
        task.deleteLater()

    def on_task_checked(self, task, is_checked):
        """Перемещает задачу между активными и выполненными"""
        if self.active_tasks_layout.indexOf(task) != -1:
            self.active_tasks_layout.removeWidget(task)
            self.completed_layout.addWidget(task)
        else:
            self.completed_layout.removeWidget(task)
            self.active_tasks_layout.insertWidget(0, task)

    def toggle_completed(self):
        """Переключает видимость выполненных задач"""
        is_visible = self.completed_header.isChecked()
        self.completed_widget.setVisible(is_visible)
        self.completed_header.setText(
            "▼ Выполненные задачи" if is_visible 
            else "▶ Выполненные задачи"
        )

    def toggle_deleted_notes(self):
        """Переключает видимость удаленных заметок"""
        is_visible = self.deleted_notes_header.isChecked()
        self.deleted_notes_widget.setVisible(is_visible)
        self.deleted_notes_header.setText(
            "▼ Удалённые заметки" if is_visible 
            else "▶ Удалённые заметки"
        )

    def load_data(self):
        """Загружает данные из файла"""
        config_dir = QStandardPaths.writableLocation(
            QStandardPaths.StandardLocation.AppConfigLocation
        )
        os.makedirs(config_dir, exist_ok=True)
        data_file = os.path.join(config_dir, "task_notes_data.json")
        
        try:
            with open(data_file, "r") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {
                "notes": [],
                "deleted_notes": [],
                "tasks": []
            }

    def save_data(self):
        """Сохраняет данные в файл"""
        data = {
            "notes": [],
            "tasks": []
        }
        
        # Сохраняем активные заметки
        for i in range(self.notes_content_layout.count()):
            widget = self.notes_content_layout.itemAt(i).widget()
            if isinstance(widget, NoteWidget):
                data["notes"].append({
                    "title": widget.title_edit.text(),
                    "content": widget.content_edit.toPlainText()
                })
        
        # Сохраняем удаленные заметки
        for i in range(self.deleted_notes_layout.count()):
            widget = self.deleted_notes_layout.itemAt(i).widget()
            if isinstance(widget, NoteWidget):
                data["deleted_notes"].append({
                    "title": widget.title_edit.text(),
                    "content": widget.content_edit.toPlainText()
                })
        
        # Сохраняем активные задачи
        for i in range(self.active_tasks_layout.count()):
            widget = self.active_tasks_layout.itemAt(i).widget()
            if isinstance(widget, TaskWidget):
                data["tasks"].append({
                    "text": widget.text_edit.text(),
                    "checked": widget.checkbox.isChecked()
                })
        
        # Сохраняем выполненные задачи
        for i in range(self.completed_layout.count()):
            widget = self.completed_layout.itemAt(i).widget()
            if isinstance(widget, TaskWidget):
                data["tasks"].append({
                    "text": widget.text_edit.text(),
                    "checked": True
                })
        
        # Записываем в файл
        try:
            config_dir = QStandardPaths.writableLocation(
                QStandardPaths.StandardLocation.AppConfigLocation
            )
            os.makedirs(config_dir, exist_ok=True)
            data_file = os.path.join(config_dir, "task_notes_data.json")
            
            with open(data_file, "w") as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"Ошибка сохранения: {e}")

    def closeEvent(self, event):
        self.save_data()
        super().closeEvent(event)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())