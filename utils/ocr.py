import pytesseract
from django.conf import settings

# Используем путь из настроек Django
pytesseract.pytesseract.tesseract_cmd = getattr(settings, 'TESSERACT_CMD', None)

