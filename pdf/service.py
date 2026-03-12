import zipfile
import PyPDF2
import fitz
import io
import tempfile
import subprocess
import os
import logging
from django.conf import settings

try:
    from docx import Document
    from docx.shared import Inches, Pt
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False

logger = logging.getLogger('pdf')


def split_pdf(upload_file):
    """
    Разделяет PDF файл на отдельные страницы.
    
    Args:
        upload_file: загруженный файл
        
    Returns:
        BytesIO: ZIP архив с отдельными страницами
        
    Raises:
        ValueError: если файл не может быть обработан
    """
    try:
        zip_buffer = io.BytesIO()
        upload_file.seek(0)  # Убеждаемся, что файл в начале
        pdf_reader = PyPDF2.PdfReader(upload_file)

        if len(pdf_reader.pages) == 0:
            raise ValueError("PDF файл не содержит страниц")

        with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
            for page_num in range(len(pdf_reader.pages)):
                page = pdf_reader.pages[page_num]
                pdf_writer = PyPDF2.PdfWriter()
                pdf_page_buffer = io.BytesIO()

                pdf_writer.add_page(page)
                pdf_writer.write(pdf_page_buffer)

                pdf_page_buffer.seek(0)
                zip_file.writestr(f"page_{page_num + 1}.pdf", pdf_page_buffer.read())
                
        zip_buffer.seek(0)
        logger.info(f"PDF файл успешно разделен на {len(pdf_reader.pages)} страниц")
        return zip_buffer
    except Exception as e:
        logger.error(f"Ошибка при разделении PDF: {str(e)}")
        raise ValueError(f"Не удалось разделить PDF файл: {str(e)}")


def convert_pdf_to_docx(upload_file):
    """
    Конвертирует PDF файл в DOCX.
    
    Args:
        upload_file: загруженный файл
        
    Returns:
        BytesIO: DOCX файл
        
    Raises:
        ValueError: если файл не может быть обработан
    """
    upload_file.seek(0)  # Убеждаемся, что файл в начале
    temp_pdf = None
    temp_docx = None
    pdf_path = None
    docx_path = None
    ocr_pdf_path = None
    
    try:
        # создаем временный pdf файл 
        temp_pdf = tempfile.NamedTemporaryFile(suffix='.pdf', delete=False)
        temp_pdf.write(upload_file.read())
        temp_pdf.close()
        pdf_path = temp_pdf.name

        # создаем временный docx файл
        temp_docx = tempfile.NamedTemporaryFile(suffix='.docx', delete=False)
        temp_docx.close()
        docx_path = temp_docx.name

        # проверяем, является ли pdf файл отсканированным
        is_scan = is_scan_pdf(pdf_path)
        if is_scan:
            logger.info("Обнаружен отсканированный PDF, выполняется OCR")
            # Выполняем OCR и используем обработанный файл
            ocr_pdf_path = ocr(pdf_path)
            # Удаляем исходный файл и используем OCR-версию
            if os.path.exists(pdf_path):
                os.remove(pdf_path)
            pdf_path = ocr_pdf_path

        # Извлекаем текст из PDF (после OCR, если нужно)
        pages_text = extract_text_from_pdf(pdf_path)
        
        # Создаем редактируемый DOCX из извлеченного текста
        create_editable_docx_from_text(pages_text, docx_path)

        # сохраняем в память
        with open(docx_path, 'rb') as f:
            docx_bytes = f.read()

        logger.info(f"PDF успешно конвертирован в DOCX. Размер: {len(docx_bytes)} байт")
        return io.BytesIO(docx_bytes)
    
    except Exception as e:
        logger.error(f"Ошибка при конвертации PDF в DOCX: {str(e)}")
        raise ValueError(f"Не удалось конвертировать PDF в DOCX: {str(e)}")
    
    finally:
        # удаляем временные файлы
        for file_path in [pdf_path, docx_path, ocr_pdf_path]:
            if file_path and os.path.exists(file_path):
                try:
                    os.remove(file_path)
                except Exception as e:
                    logger.warning(f"Не удалось удалить временный файл {file_path}: {str(e)}")


def is_scan_pdf(temp_file):
    # проверяем, является ли pdf файл сканированным
    # сканированный PDF - это изображение, из него нельзя извлечь текст
    with open(temp_file, 'rb') as pdf_file:
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        text = ''
        for page_num in range(len(pdf_reader.pages)):
            page = pdf_reader.pages[page_num]
            text += page.extract_text() + '\n'
    
    # если текст извлекается и его достаточно много - это НЕ сканированный PDF
    # если текста мало или нет - это сканированный PDF
    text = text.strip()
    if len(text) == 0:  # если текста меньше 50 символов - считаем сканированным
        return True
    
    return False   

def ocr(temp_file):
    """
    Выполняет OCR (оптическое распознавание символов) для PDF файла.
    
    Args:
        temp_file: путь к входному PDF файлу
        
    Returns:
        str: путь к обработанному PDF файлу с распознанным текстом
        
    Raises:
        RuntimeError: если OCR не может быть выполнен
    """
    # Создаем временный файл для выходного PDF
    output_file = temp_file.replace('.pdf', '_ocr.pdf')
    
    # Получаем настройки из Django settings
    ocr_languages = getattr(settings, 'OCR_LANGUAGES', 'rus+eng')
    ocr_timeout = getattr(settings, 'OCR_TIMEOUT', 60)
    
    try:
        res = subprocess.run(
            [
                "ocrmypdf",
                "-l", ocr_languages,
                temp_file,
                output_file
            ],
            check=True,
            timeout=ocr_timeout,
            capture_output=True,
            text=True
        )
        
        # Проверяем, что выходной файл был создан
        if not os.path.exists(output_file):
            raise FileNotFoundError(f"OCR не создал выходной файл: {output_file}")
        
        logger.info(f"OCR успешно выполнен для файла: {temp_file}")
        return output_file
        
    except subprocess.TimeoutExpired:
        error_msg = f"OCR превысил таймаут ({ocr_timeout} секунд)"
        logger.error(error_msg)
        raise RuntimeError(error_msg)
    except subprocess.CalledProcessError as e:
        # Если ocrmypdf вернул ошибку
        error_msg = f"OCR ошибка: {e.stderr if e.stderr else 'неизвестная ошибка'}"
        logger.error(error_msg)
        raise RuntimeError(error_msg) from e
    except FileNotFoundError as e:
        # Если ocrmypdf не установлен
        error_msg = "ocrmypdf не найден. Установите его: pip install ocrmypdf"
        logger.error(error_msg)
        raise RuntimeError(error_msg) from e


def extract_text_from_pdf(pdf_path):
    """
    Извлекает текст из PDF файла постранично.
    
    Args:
        pdf_path: путь к PDF файлу
        
    Returns:
        list: список словарей с ключами 'page_num' и 'text' для каждой страницы
    """
    pages_text = []
    
    # Используем PyMuPDF (fitz) для более точного извлечения текста
    pdf_document = fitz.open(pdf_path)
    
    for page_num in range(len(pdf_document)):
        page = pdf_document[page_num]
        text = page.get_text()
        
        pages_text.append({
            'page_num': page_num + 1,
            'text': text.strip() if text else ''
        })
    
    pdf_document.close()
    
    return pages_text


def create_editable_docx_from_text(pages_text, output_path):
    """
    Создает редактируемый DOCX файл из извлеченного текста.
    
    Args:
        pages_text: список словарей с текстом страниц (из extract_text_from_pdf)
        output_path: путь для сохранения DOCX файла
    """
    if not DOCX_AVAILABLE:
        raise ImportError(
            "python-docx не установлен. Установите его: pip install python-docx"
        )
    
    # Создаем новый документ
    doc = Document()
    
    # Настраиваем стили по умолчанию
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Times New Roman'
    font.size = Pt(12)
    
    # Добавляем текст из каждой страницы
    for i, page_data in enumerate(pages_text):
        text = page_data['text']
        
        # Добавляем текст страницы
        if text:
            # Разбиваем текст на параграфы (по строкам)
            paragraphs = text.split('\n')
            
            for para_text in paragraphs:
                para_text = para_text.strip()
                if para_text:  # Пропускаем пустые строки
                    paragraph = doc.add_paragraph(para_text)
                    # Сохраняем форматирование (переносы строк)
                    paragraph.paragraph_format.space_after = Pt(6)
        
        # Добавляем разрыв страницы между страницами (кроме последней)
        if i < len(pages_text) - 1:
            doc.add_page_break()
    
    # Сохраняем документ
    doc.save(output_path)

