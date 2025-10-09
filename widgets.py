from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, 
    QCheckBox, QLineEdit, QTextEdit, QPushButton, 
    QSizePolicy, QFrame
)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QFont

class NoteWidget(QWidget):
    def __init__(self, title="", content="", parent=None):
        super().__init__(parent)
        
        # Фиксированная ширина, но динамическая высота
        self.setFixedWidth(750)
        self.setMinimumHeight(170)  # Минимальная высота заметки
        
        # Основной контейнер с рамкой
        self.frame = QFrame()
        self.frame.setFrameShape(QFrame.Shape.StyledPanel)
        layout = QHBoxLayout(self)
        layout.addWidget(self.frame)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Внутренний layout
        inner_layout = QHBoxLayout(self.frame)
        inner_layout.setContentsMargins(10, 10, 10, 10)
        
        # Кнопка удаления
        self.delete_btn = QPushButton("×")
        self.delete_btn.setFixedSize(24, 24)
        self.delete_btn.setStyleSheet("""
            QPushButton {
                font-size: 16px;
                font-weight: bold;
                color: #999;
                border: none;
                background: transparent;
            }
            QPushButton:hover {
                color: red;
            }
        """)
        
        # Область содержимого
        content_layout = QVBoxLayout()
        content_layout.setSpacing(5)
        
        # Поле заголовка
        self.title_edit = QLineEdit(title)
        self.title_edit.setPlaceholderText("Заголовок")
        self.title_edit.setStyleSheet("""
            QLineEdit {
                font-weight: bold;
                border: 1px solid #ddd;
                border-radius: 3px;
                padding: 5px;
            }
        """)
        
        # Поле текста с автопереносом и динамической высотой
        self.content_edit = QTextEdit(content)
        self.content_edit.setPlaceholderText("Текст заметки...")
        self.content_edit.setLineWrapMode(QTextEdit.LineWrapMode.WidgetWidth)  # PyQt6 style
        self.content_edit.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.content_edit.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        
        # Подключаем обновление высоты при изменении текста
        self.content_edit.textChanged.connect(self.adjustContentHeight)
        
        # Добавление элементов
        content_layout.addWidget(self.title_edit)
        content_layout.addWidget(self.content_edit)
        
        inner_layout.addWidget(self.delete_btn)
        inner_layout.addLayout(content_layout)
        
        # Изначальная настройка высоты
        self.adjustContentHeight()
        
        # Отложенная подстройка размера при запуске
        QTimer.singleShot(100, self.adjustContentHeight)
    
    def adjustContentHeight(self):
        """Автоматически подстраивает высоту QTextEdit и всей заметки."""
        doc = self.content_edit.document()
        doc_height = doc.size().height() + 10  # + небольшой отступ
        
        # Устанавливаем новую высоту текстового поля
        self.content_edit.setFixedHeight(int(doc_height))
        
        # Обновляем высоту всей заметки
        new_note_height = 70 + int(doc_height)  # 70 ≈ высота заголовка + отступы
        self.setMinimumHeight(new_note_height)

class TaskWidget(QWidget):
    checked = pyqtSignal(bool)
    delete_requested = pyqtSignal()
    
    def __init__(self, text="", is_checked=False, parent=None):
        super().__init__(parent)
        self.setFixedWidth(600)  # Такая же ширина, как у заметок
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Контейнер с рамкой
        self.frame = QFrame()
        self.frame.setFrameShape(QFrame.Shape.StyledPanel)
        layout.addWidget(self.frame)
        
        inner_layout = QHBoxLayout(self.frame)
        inner_layout.setContentsMargins(10, 10, 10, 10)
        
        # Кнопка удаления
        self.delete_btn = QPushButton("×")
        self.delete_btn.setFixedSize(24, 24)
        self.delete_btn.setStyleSheet("""
            QPushButton {
                font-size: 16px;
                font-weight: bold;
                color: #999;
                border: none;
                background: transparent;
            }
            QPushButton:hover {
                color: red;
            }
        """)
        self.delete_btn.clicked.connect(self.delete_requested.emit)
        
        # Чекбокс
        self.checkbox = QCheckBox()
        self.checkbox.setFixedSize(24, 24)
        
        # Поле текста задачи
        self.text_edit = QLineEdit(text)
        self.text_edit.setPlaceholderText("Текст задачи...")
        self.text_edit.setStyleSheet("""
            QLineEdit {
                border: 1px solid #ddd;
                border-radius: 3px;
                padding: 5px;
            }
        """)
        
        inner_layout.addWidget(self.delete_btn)
        inner_layout.addWidget(self.checkbox)
        inner_layout.addWidget(self.text_edit)
        
        # Настройка состояния
        self.checkbox.setChecked(is_checked)
        self.set_checked(is_checked)
        self.checkbox.stateChanged.connect(self.on_checkbox_changed)

    def on_checkbox_changed(self, state):
        is_checked = state == Qt.CheckState.Checked.value
        self.set_checked(is_checked)
        self.checked.emit(is_checked)

    def set_checked(self, is_checked):
        font = self.text_edit.font()
        font.setStrikeOut(is_checked)
        self.text_edit.setFont(font)
        self.checkbox.setChecked(is_checked)