import sys
import json
from pathlib import Path
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *

SAVE_FILE = Path(__file__).parent / "canvas_save.json"


class ElementRect(QGraphicsRectItem):
    def __init__(self, x, y, w=50, h=50, text="", parent=None):
        super().__init__(0, 0, w, h, parent)
        self.setPos(x, y)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges, True)
        self.setAcceptHoverEvents(True)
        self._text = text
        self._editing = False
        self._edit_widget = None
        self._proxy = None
        self._update_size_from_text()

    def setText(self, text):
        self._text = text
        self._update_size_from_text()

    def text(self):
        return self._text

    def paint(self, painter, option, widget=None):
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        pen = QPen(QColor("#333"), 2)
        if self.isSelected():
            pen.setColor(QColor("#2196F3"))
            pen.setWidth(3)
        painter.setPen(pen)
        painter.setBrush(QColor("#FFFFFF"))
        painter.drawRoundedRect(self.rect(), 6, 6)
        if self._text:
            painter.setPen(QColor("#111111"))
            font = QFont("Segoe UI", 11)
            painter.setFont(font)
            # Рисуем текст с переносом строк
            text_rect = self.rect().adjusted(5, 5, -5, -5)
            painter.drawText(text_rect, Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap, self._text)

    def mouseDoubleClickEvent(self, event):
        if not self._editing:
            self.start_editing()
        super().mouseDoubleClickEvent(event)

    def start_editing(self):
        if self._editing:
            return
        self._editing = True
        
        # Создаем виджет редактирования
        self._edit_widget = QTextEdit()
        self._edit_widget.setPlainText(self._text)
        
        # Начальный размер
        initial_width = max(50, int(self.rect().width()))
        initial_height = max(50, int(self.rect().height()))
        self._edit_widget.setMinimumSize(50, 50)
        self._edit_widget.resize(initial_width, initial_height)
        
        # Стилизуем виджет
        self._edit_widget.setStyleSheet("""
            QTextEdit {
                background: #FFFFFF;
                border: 2px solid #2196F3;
                border-radius: 6px;
                color: #111111;
                font-size: 14px;
                padding: 8px;
                font-family: 'Segoe UI';
            }
            QScrollBar:vertical {
                width: 8px;
                background: transparent;
            }
            QScrollBar::handle:vertical {
                background: #BDC3C7;
                border-radius: 4px;
            }
        """)
        
        # Добавляем на сцену
        self._proxy = self.scene().addWidget(self._edit_widget)
        self._proxy.setPos(self.pos())
        self._proxy.setZValue(10)
        self._proxy.setMinimumSize(50, 50)
        
        # Подключаем обработчики
        self._edit_widget.focusOutEvent = self._on_focus_out
        self._edit_widget.textChanged.connect(self._on_text_changed)
        self._edit_widget.setFocus()
        
        # Скрываем оригинальный элемент
        self.hide()

    def _on_text_changed(self):
        """Обработчик изменения текста - масштабирует виджет в реальном времени"""
        if not self._edit_widget or not self._proxy:
            return
        
        # Получаем текст и рассчитываем размер
        text = self._edit_widget.toPlainText()
        font = QFont("Segoe UI", 14)
        fm = QFontMetrics(font)
        
        if text:
            lines = text.split('\n')
            # Ширина по самой длинной строке
            max_line_width = max(fm.horizontalAdvance(line) for line in lines) if lines else 0
            # Высота по количеству строк
            line_height = fm.height() + 4
            total_height = len(lines) * line_height
        else:
            max_line_width = 0
            total_height = 0
        
        # Добавляем отступы
        new_width = max(50, max_line_width + 30)
        new_height = max(50, total_height + 24)
        
        # Принудительно меняем размер виджета
        self._edit_widget.resize(int(new_width), int(new_height))
        
        # Обновляем геометрию прокси
        self._proxy.resize(QSizeF(new_width, new_height))
        
        # Форсируем обновление сцены
        self.scene().update()

    def _on_focus_out(self, event):
        QTextEdit.focusOutEvent(self._edit_widget, event)
        QTimer.singleShot(0, self.finish_editing)

    def finish_editing(self):
        if not self._editing:
            return
        
        new_text = self._edit_widget.toPlainText().strip()
        
        # Удаляем виджет редактирования
        self.scene().removeItem(self._proxy)
        self._edit_widget.deleteLater()
        self._edit_widget = None
        self._proxy = None
        self._editing = False
        
        # Обновляем текст и размер элемента
        self.setText(new_text)
        self.show()
        self.scene().update()

    def _update_size_from_text(self):
        font = QFont("Segoe UI", 11)
        fm = QFontMetrics(font)
        if self._text:
            lines = self._text.split('\n')
            max_width = max(fm.horizontalAdvance(line) for line in lines) + 40
            height = len(lines) * (fm.height() + 6) + 24
        else:
            max_width = 50
            height = 50
        width = max(50, max_width)
        height = max(50, height)
        self.setRect(0, 0, width, height)

    def itemChange(self, change, value):
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionChange:
            new_pos = QPointF(value)
            scene_rect = self.scene().sceneRect()
            
            # Ограничение границами сцены
            new_pos.setX(max(0, min(new_pos.x(), scene_rect.width() - self.rect().width())))
            new_pos.setY(max(0, min(new_pos.y(), scene_rect.height() - self.rect().height())))
            
            return new_pos
        
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionHasChanged:
            # Обновляем все связанные линии
            self._update_connected_lines()
        
        return super().itemChange(change, value)

    def _update_connected_lines(self):
        for item in self.scene().items():
            if isinstance(item, LineItem):
                if item._a is self or item._b is self:
                    item.update_position()


class LineItem(QGraphicsLineItem):
    def __init__(self, a, b, parent=None):
        super().__init__(parent)
        self._a = a
        self._b = b
        self.setPen(QPen(QColor("#666666"), 2, Qt.PenStyle.SolidLine))
        self.setZValue(-1)
        self.update_position()

    def update_position(self):
        p1 = self.closest_point(self._a, self._b)
        p2 = self.closest_point(self._b, self._a)
        self.setLine(QLineF(p1, p2))

    def closest_point(self, target, other):
        target_center = target.sceneBoundingRect().center()
        other_rect = other.sceneBoundingRect()
        return self._nearest_point_on_rect(target_center, other_rect)

    def _nearest_point_on_rect(self, point, rect):
        x = max(rect.left(), min(point.x(), rect.right()))
        y = max(rect.top(), min(point.y(), rect.bottom()))
        return QPointF(x, y)


class CanvasView(QGraphicsView):
    def __init__(self, scene):
        super().__init__(scene)
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setDragMode(QGraphicsView.DragMode.RubberBandDrag)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setStyleSheet("border: none; background: #F5F5F5;")
        self.setCursor(Qt.CursorShape.CrossCursor)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.scene().setSceneRect(0, 0, self.viewport().width(), self.viewport().height())


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("MindBoard")
        self.setStyleSheet("""
            QMainWindow {
                background: #F5F5F5;
            }
        """)
        
        self.scene = QGraphicsScene()
        self.view = CanvasView(self.scene)
        self.setCentralWidget(self.view)

        # Создаем тулбар
        self.toolbar = self.addToolBar("Tools")
        self.toolbar.setMovable(False)
        self.toolbar.setStyleSheet("""
            QToolBar {
                background: #2C3E50;
                border-bottom: 2px solid #34495E;
                spacing: 8px;
                padding: 8px;
            }
            QToolButton {
                background: #34495E;
                color: white;
                border: 1px solid #4A6785;
                border-radius: 6px;
                padding: 8px 16px;
                font-size: 13px;
                font-weight: bold;
            }
            QToolButton:hover {
                background: #4A6785;
            }
            QToolButton:pressed {
                background: #5B7FA0;
            }
            QToolButton:disabled {
                background: #2C3E50;
                color: #7F8C8D;
            }
            QToolBar::separator {
                width: 2px;
                background: #4A6785;
                margin: 4px 8px;
            }
        """)

        # Кнопка создания элемента
        add_btn = QToolButton()
        add_btn.setText("➕ Элемент")
        add_btn.setToolTip("Создать новый элемент")
        add_btn.clicked.connect(self.add_element)
        self.toolbar.addWidget(add_btn)

        # Кнопка удаления элемента
        delete_btn = QToolButton()
        delete_btn.setText("🗑️ Удалить")
        delete_btn.setToolTip("Удалить выделенные элементы")
        delete_btn.clicked.connect(self.delete_elements)
        self.toolbar.addWidget(delete_btn)

        self.toolbar.addSeparator()

        # Кнопка создания связи
        connect_btn = QToolButton()
        connect_btn.setText("🔗 Связать")
        connect_btn.setToolTip("Создать связи между выделенными элементами")
        connect_btn.clicked.connect(self.create_connections)
        self.toolbar.addWidget(connect_btn)

        # Кнопка удаления связи
        disconnect_btn = QToolButton()
        disconnect_btn.setText("✂️ Разорвать")
        disconnect_btn.setToolTip("Удалить связи между выделенными элементами")
        disconnect_btn.clicked.connect(self.delete_connections)
        self.toolbar.addWidget(disconnect_btn)

        # Загружаем сохранение
        self.load_save()

    def find_free_position(self):
        """Поиск свободного места для нового элемента"""
        step = 70
        view_rect = self.scene.sceneRect()
        
        for y in range(20, int(view_rect.height()), step):
            for x in range(20, int(view_rect.width()), step):
                test_rect = QRectF(x, y, 50, 50)
                occupied = False
                for item in self.scene.items():
                    if isinstance(item, ElementRect):
                        item_rect = QRectF(item.pos(), item.rect().size())
                        if test_rect.intersects(item_rect):
                            occupied = True
                            break
                if not occupied:
                    return x, y
        
        return 100, 100

    def add_element(self):
        x, y = self.find_free_position()
        rect = ElementRect(x, y)
        self.scene.addItem(rect)
        QTimer.singleShot(10, rect.start_editing)

    def delete_elements(self):
        selected = [item for item in self.scene.selectedItems() if isinstance(item, ElementRect)]
        if not selected:
            return
        
        # Удаляем связанные линии
        lines_to_remove = []
        for item in self.scene.items():
            if isinstance(item, LineItem):
                if item._a in selected or item._b in selected:
                    lines_to_remove.append(item)
        
        for line in lines_to_remove:
            self.scene.removeItem(line)
        
        # Удаляем элементы
        for item in selected:
            self.scene.removeItem(item)

    def create_connections(self):
        selected = [item for item in self.scene.selectedItems() if isinstance(item, ElementRect)]
        if len(selected) < 2:
            return
        
        # Проверяем существующие связи
        existing_pairs = set()
        for item in self.scene.items():
            if isinstance(item, LineItem):
                pair = (id(item._a), id(item._b))
                existing_pairs.add(pair)
                existing_pairs.add((id(item._b), id(item._a)))
        
        for i in range(len(selected)):
            for j in range(i + 1, len(selected)):
                pair = (id(selected[i]), id(selected[j]))
                if pair not in existing_pairs:
                    line = LineItem(selected[i], selected[j])
                    self.scene.addItem(line)

    def delete_connections(self):
        selected = [item for item in self.scene.selectedItems() if isinstance(item, ElementRect)]
        if len(selected) < 2:
            return
        
        to_remove = []
        for item in self.scene.items():
            if isinstance(item, LineItem):
                if item._a in selected and item._b in selected:
                    to_remove.append(item)
        
        for line in to_remove:
            self.scene.removeItem(line)

    def closeEvent(self, event):
        self.save_state()
        event.accept()

    def save_state(self):
        data = {"elements": [], "lines": []}
        id_map = {}
        
        for item in self.scene.items():
            if isinstance(item, ElementRect):
                eid = len(data["elements"])
                id_map[id(item)] = eid
                data["elements"].append({
                    "x": item.pos().x(),
                    "y": item.pos().y(),
                    "w": item.rect().width(),
                    "h": item.rect().height(),
                    "text": item.text()
                })
        
        for item in self.scene.items():
            if isinstance(item, LineItem):
                a_id = id(item._a)
                b_id = id(item._b)
                if a_id in id_map and b_id in id_map:
                    data["lines"].append([id_map[a_id], id_map[b_id]])
        
        with open(SAVE_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def load_save(self):
        if not SAVE_FILE.exists():
            return
        
        with open(SAVE_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        elements = []
        for edata in data.get("elements", []):
            rect = ElementRect(
                edata["x"], 
                edata["y"], 
                edata.get("w", 50), 
                edata.get("h", 50), 
                edata["text"]
            )
            self.scene.addItem(rect)
            elements.append(rect)
        
        for ldata in data.get("lines", []):
            if ldata[0] < len(elements) and ldata[1] < len(elements):
                line = LineItem(elements[ldata[0]], elements[ldata[1]])
                self.scene.addItem(line)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    
    win = MainWindow()
    win.showMaximized()
    sys.exit(app.exec())