
from django import forms

class UploadFileForm(forms.Form):
    file = forms.FileField(label='Выбрать PDF файл')

    def clean_file(self):
        file = self.cleaned_data["file"]

        if file.content_type != "application/pdf":
            raise forms.ValidationError("Разрешены только PDF файлы")

        return file
