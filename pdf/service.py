import zipfile
import PyPDF2
import fitz
import io
from pdf2docx import Converter
import tempfile
from PIL import Image
import pytesseract
import subprocess
try:
    from docx import Document
    from docx.shared import Inches, Pt
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False

def compress_pdf(uploaded_file):

    pdf_bytes = uploaded_file.read()
    pdf_document = fitz.open(stream=pdf_bytes)

    compressed_document = io.BytesIO()
    pdf_document.save(compressed_document, garbage=4, deflate=True)

    compressed_document.seek(0)

    return compressed_document


def split_pdf(upload_file):
    zip_buffer = io.BytesIO()

    pdf_reader = PyPDF2.PdfReader(upload_file)

    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:

        for page_num in range(len(pdf_reader.pages)):
            page = pdf_reader.pages[page_num]
            pdf_writer = PyPDF2.PdfWriter()
            pdf_page_buffer = io.BytesIO()

            pdf_writer.add_page(page)
            pdf_writer.write(pdf_page_buffer)

            pdf_page_buffer.seek(0)

            zip_file.writestr(f"page_{page_num}.pdf", pdf_page_buffer.read())
            
    zip_buffer.seek(0)
    return zip_buffer


def convert_pdf_to_docx(upload_file):
    # создаем временный pdf файл 
    with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as temp_pdf:
        temp_pdf.write(upload_file.read())
        pdf_path = temp_pdf.name

    # создаем временный docx файл
    with tempfile.NamedTemporaryFile(suffix='.docx', delete=False) as temp_docx:
        docx_path = temp_docx.name

    import os
    
    try:
        # проверяем, является ли pdf файл отсканированным
        is_scan = is_scan_pdf(pdf_path)
        if is_scan:
            # Выполняем OCR и используем обработанный файл
            ocr_pdf_path = ocr(pdf_path)
            # Удаляем исходный файл и используем OCR-версию
            os.remove(pdf_path)
            pdf_path = ocr_pdf_path

        # Извлекаем текст из PDF (после OCR, если нужно)
        pages_text = extract_text_from_pdf(pdf_path)
        
        # Создаем редактируемый DOCX из извлеченного текста
        create_editable_docx_from_text(pages_text, docx_path)

        # сохраняем в память
        with open(docx_path, 'rb') as f:
            docx_bytes = f.read()

        return io.BytesIO(docx_bytes)
    
    finally:
        # удаляем из памяти временные файлы
        if os.path.exists(pdf_path):
            os.remove(pdf_path)
        if os.path.exists(docx_path):
            os.remove(docx_path)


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
    if len(text) < 50:  # если текста меньше 50 символов - считаем сканированным
        return True
    
    return False   

def ocr(temp_file):
    """
    Выполняет OCR (оптическое распознавание символов) для PDF файла.
    
    Args:
        temp_file: путь к входному PDF файлу
        
    Returns:
        str: путь к обработанному PDF файлу с распознанным текстом
    """
    import os
    
    # Создаем временный файл для выходного PDF
    output_file = temp_file.replace('.pdf', '_ocr.pdf')
    
    try:
        res = subprocess.run(
            [
                "ocrmypdf",
                "-l", "rus+eng",
                temp_file,
                output_file
            ],
            check=True,
            timeout=60,  # секунд
            capture_output=True,  # захватываем stdout и stderr
            text=True  # автоматически декодируем в текст
        )
        
        # Проверяем, что выходной файл был создан
        if not os.path.exists(output_file):
            raise FileNotFoundError(f"OCR не создал выходной файл: {output_file}")
        
        return output_file
        
    except subprocess.CalledProcessError as e:
        # Если ocrmypdf вернул ошибку
        error_msg = f"OCR ошибка: {e.stderr if e.stderr else 'неизвестная ошибка'}"
        raise RuntimeError(error_msg) from e
    except FileNotFoundError:
        # Если ocrmypdf не установлен
        raise RuntimeError("ocrmypdf не найден. Установите его: pip install ocrmypdf") from None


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

