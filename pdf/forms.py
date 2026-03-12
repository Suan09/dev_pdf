from django import forms
from django.conf import settings
from django.core.exceptions import ValidationError


class UploadFileForm(forms.Form):
    file = forms.FileField(label='Выбрать PDF файл')

    def clean_file(self):
        file = self.cleaned_data["file"]

        # Проверка типа файла
        if file.content_type != "application/pdf":
            raise forms.ValidationError("Разрешены только PDF файлы")

        # Проверка размера файла
        max_size = getattr(settings, 'MAX_UPLOAD_SIZE', 50 * 1024 * 1024)  # 50MB по умолчанию
        if file.size > max_size:
            max_size_mb = max_size / (1024 * 1024)
            raise forms.ValidationError(
                f"Размер файла превышает максимально допустимый ({max_size_mb:.0f} МБ)"
            )

        # Дополнительная проверка: читаем первые байты для проверки PDF сигнатуры
        file.seek(0)
        header = file.read(4)
        file.seek(0)  # Возвращаем указатель в начало
        
        if header[:4] != b'%PDF':
            raise forms.ValidationError("Файл не является корректным PDF документом")

        return file
