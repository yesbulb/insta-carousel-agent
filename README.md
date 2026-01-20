## Instagram Carousel Agent 🤖

Скрипт для автоматической генерации Instagram-каруселей из текста.
Берёт markdown-текст, автоматически подбирает уникальные фотографии и создаёт визуальные слайды с текстом поверх изображения.

---

## 📋 Требования

- Python 3.12+
- Windows или macOS
- Зависимости из `requirements.txt`
- Внешняя библиотека фотографий (вертикальные изображения)

---

## 🚀 Быстрый старт

### 1. Подготовка окружения

```bash
python -m venv venv
Windows

powershell
Copy code
venv\Scripts\activate
macOS / Linux

bash
Copy code
source venv/bin/activate
Установка зависимостей:

bash
Copy code
pip install -r requirements.txt
📁 Структура проекта
perl
Copy code
posts/
├── post_001/
│   └── text.md          # Текст поста (markdown)
├── post_002/
│   └── text.md
└── ...

output/
├── post_001/            # Готовые слайды (PNG)
├── post_002/
└── ...

assets/
└── fonts/               # Шрифты проекта (.ttf / .otf)

state/
└── used.json             # История использованных фото (не повторяются)
📝 Формат текста (text.md)
Один слайд = один блок текста

Разделитель слайдов — строка ---

Переносы строк внутри блока сохраняются

Курсив и markdown-разметка не используются

Пример:

md
Copy code
это первый слайд
вторая строка

---
второй слайд
---
третий слайд
🖼️ Фото
Фотографии не хранятся в репозитории.

Путь к папке с фотографиями задаётся через переменную окружения PHOTOS_DIR.

Windows (PowerShell):

powershell
Copy code
$env:PHOTOS_DIR="C:\path\to\photos\vertical"
macOS / Linux:

bash
Copy code
export PHOTOS_DIR="/Users/name/photos/vertical"
Бот автоматически:

подбирает фото под каждый слайд

не повторяет фото между разными постами

сохраняет состояние в state/used.json

▶️ Запуск
Сгенерировать конкретный пост:

bash
Copy code
python -m src.run --post post_001
Перегенерировать с перезаписью:

bash
Copy code
python -m src.run --post post_001 --overwrite
Если --post не указан, используется последний изменённый пост.

🎨 Настройка шрифта и стиля
Файл настроек:

arduino
Copy code
src/config.py
Основные параметры:

python
Copy code
font_path: Path = Path("assets/fonts/YourFont-Regular.ttf")
font_size_px: int = 45
line_height: float = 1.25
text_padding_px: int = 64
text_color: tuple[int, int, int] = (255, 255, 255)
text_bottom_padding_px: int = 64
fade_height_ratio: float = 0.60
backdrop_opacity: float = 1.0
Чтобы сменить шрифт:

Положите .ttf или .otf файл в assets/fonts/

Обновите font_path

Перезапустите генерацию с --overwrite

📦 Что не хранится в репозитории
venv/

output/

state/used.json

библиотека фотографий

Все эти файлы добавлены в .gitignore.

🐛 Возможные проблемы
Ошибка: no text.md or text.txt found
Проверьте, что в папке поста есть файл text.md.

Шрифт не применяется

Проверьте путь в font_path

Убедитесь, что файл существует

Перегенерируйте пост с --overwrite

Фото повторяются

Убедитесь, что state/used.json не удаляется между запусками

📄 Лицензия
Приватный проект.