import logging
from django.http import FileResponse, HttpResponse
from django.shortcuts import render
from django.contrib import messages
from pdf.forms import UploadFileForm
from pdf.service import split_pdf, convert_pdf_to_docx
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy

logger = logging.getLogger('pdf')



def index(request): 
    return render(request, "pdf/index.html")


def split(request):
    if request.method == "POST":
        form = UploadFileForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                uploaded_file = request.FILES['file']
                split_files_zip = split_pdf(uploaded_file)
                response = FileResponse(split_files_zip, as_attachment=True, filename="pages.zip")
                return response
            except Exception as e:
                logger.error(f"Ошибка при разделении PDF: {str(e)}")
                messages.error(request, f"Ошибка при обработке файла: {str(e)}")
        else:
            messages.error(request, "Пожалуйста, исправьте ошибки в форме.")
    else:
        form = UploadFileForm()

    return render(request, "pdf/split.html", {"form": form})

@login_required(login_url=reverse_lazy('users:authorization'), redirect_field_name=None)
def convert(request):
    if request.method == "POST":
        form = UploadFileForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                uploaded_file = request.FILES['file']
                docx_stream = convert_pdf_to_docx(uploaded_file)
                original_filename = uploaded_file.name.replace('.pdf', '.docx')
                response = HttpResponse(
                    docx_stream.getvalue(),
                    content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                )
                response["Content-Disposition"] = f'attachment; filename="{original_filename}"'
                return response
            except Exception as e:
                logger.error(f"Ошибка при конвертации PDF в DOCX: {str(e)}")
                messages.error(request, f"Ошибка при обработке файла: {str(e)}")
        else:
            messages.error(request, "Пожалуйста, исправьте ошибки в форме.")
    else:
        form = UploadFileForm()
    return render(request, 'pdf/convert.html', {'form': form})



    
        
