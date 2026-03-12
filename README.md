# PDF Tools - Django приложение для работы с PDF

Учебный Веб-приложение для работы с PDF файлами: сжатие, разделение на страницы, конвертация в DOCX с поддержкой OCR.

## Возможности

- ✂️ **Разделение PDF** - разделение документа на отдельные страницы
- 📄 **Конвертация PDF в DOCX** - преобразование PDF в редактируемый Word документ
- 🔍 **OCR поддержка** - автоматическое распознавание текста в отсканированных PDF

## Требования

- Python 3.8+
- Django 5.1+
- Tesseract OCR
- Ghostscript (для некоторых операций)

## Установка

1. Клонируйте репозиторий:
```bash
git clone <repository-url>
cd conf
```

2. Создайте виртуальное окружение:
```bash
python -m venv venv
venv\Scripts\activate  # Windows
# или
source venv/bin/activate  # Linux/Mac
```

3. Установите зависимости:
```bash
pip install -r requirements.txt
```

4. Создайте файл `.env` в корне проекта (скопируйте из `.env.example`):
```env
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
MAX_UPLOAD_SIZE=52428800
TESSERACT_CMD=C:\path\to\tesseract.exe
OCR_LANGUAGES=rus+eng
OCR_TIMEOUT=60
```

5. Создайте директорию для логов:
```bash
mkdir logs
```

6. Выполните миграции:
```bash
python manage.py migrate
```

7. Создайте суперпользователя:
```bash
python manage.py createsuperuser
```

8. Запустите сервер разработки:
```bash
python manage.py runserver
```

## Настройка

### Переменные окружения (.env файл)

- `SECRET_KEY` - секретный ключ Django (обязательно измените в продакшене!)
- `DEBUG` - режим отладки (True/False)
- `ALLOWED_HOSTS` - список разрешенных хостов через запятую
- `MAX_UPLOAD_SIZE` - максимальный размер загружаемого файла в байтах (по умолчанию 50MB)
- `TESSERACT_CMD` - путь к исполняемому файлу Tesseract OCR
- `OCR_LANGUAGES` - языки для OCR (например: rus+eng)
- `OCR_TIMEOUT` - таймаут для OCR операций в секундах

## Использование

1. Откройте браузер и перейдите на `http://127.0.0.1:8000/`
2. Выберите нужную операцию:
   - Сжать PDF
   - Разделить PDF
   - PDF в WORD
3. Загрузите PDF файл
4. Скачайте обработанный файл

## Безопасность

⚠️ **ВАЖНО**: Перед развертыванием в продакшене:

1. Измените `SECRET_KEY` в `.env` файле
2. Установите `DEBUG=False`
3. Настройте `ALLOWED_HOSTS` для вашего домена
4. Настройте безопасные настройки для статических файлов
5. Используйте HTTPS

## Структура проекта

```
conf/
├── conf/          # Настройки проекта
├── pdf/           # Приложение для работы с PDF
├── users/         # Приложение пользователей
├── utils/         # Утилиты (OCR)
├── templates/     # Шаблоны
├── static/        # Статические файлы
├── media/         # Загруженные файлы
└── logs/          # Логи приложения
```

## Разработка

### Запуск тестов
```bash
python manage.py test
```

### Создание миграций
```bash
python manage.py makemigrations
python manage.py migrate
```

## Автор

Разработано для работы с PDF файлами
"# dev_pdf" 
