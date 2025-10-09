import json
import os
from PyQt6.QtCore import QStandardPaths

def get_data_path():
    """Возвращает путь к файлу данных."""
    config_dir = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppConfigLocation)
    os.makedirs(config_dir, exist_ok=True)
    return os.path.join(config_dir, "task_notes_data.json")

def load_data():
    """Загружает данные из JSON-файла."""
    data_file = get_data_path()
    try:
        with open(data_file, "r") as f:
            data = json.load(f)
            # Возвращаем данные с проверкой структуры
            return {
                "notes": data.get("notes", []),
                "tasks": data.get("tasks", [])
            }
    except (FileNotFoundError, json.JSONDecodeError):
        return {"notes": [], "tasks": []}

def save_data(notes, tasks):
    """Сохраняет данные в JSON-файл с полной проверкой."""
    try:
        # Подготовка заметок
        prepared_notes = []
        for note in notes:
            prepared_notes.append({
                "title": str(note.get("title", "")) if isinstance(note, dict) else "",
                "content": str(note.get("content", "")) if isinstance(note, dict) else ""
            })
        
        # Подготовка задач
        prepared_tasks = []
        for task in tasks:
            prepared_tasks.append({
                "text": str(task.get("text", "")) if isinstance(task, dict) else "",
                "checked": bool(task.get("checked", False)) if isinstance(task, dict) else False
            })
        
        # Сохранение
        with open(get_data_path(), "w") as f:
            json.dump({
                "notes": prepared_notes,
                "tasks": prepared_tasks
            }, f, indent=4, ensure_ascii=False)
            
    except Exception as e:
        print(f"Ошибка сохранения: {e}")
        # Создаём резервную копию при ошибке
        try:
            backup_path = get_data_path() + ".bak"
            with open(backup_path, "w") as f:
                json.dump({"notes": [], "tasks": []}, f)
        except:
            pass