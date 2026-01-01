
from django.http import FileResponse, HttpResponse
from django.shortcuts import render
from pdf.forms import UploadFileForm
from pdf.service import compress_pdf
from pdf.service import split_pdf, convert_pdf_to_docx



def index(request): 
    return render(request, "pdf/index.html")


def compress(request):

    if request.method == "POST":
        form = UploadFileForm(request.POST, request.FILES)
        if form.is_valid():
            compressed_file = compress_pdf(request.FILES["file"])
            response = FileResponse(compressed_file, as_attachment=True, filename=request.FILES["file"].name)
            response['Content-Disposition'] = f'attachment; filename="{request.FILES["file"].name}"'
            return response
    else:
        form = UploadFileForm()

    return render(request, "pdf/compress.html", {"form": form})


def split(request):
    if request.method == "POST":
        form = UploadFileForm(request.POST, request.FILES)
        if form.is_valid():
            uploaded_file = request.FILES['file']
            split_files_zip = split_pdf(uploaded_file)
            response = FileResponse(split_files_zip, as_attachment=True, filename="pages.zip")
            return response
    else:
        form = UploadFileForm()

    
    return render(request, "pdf/split.html", {"form": form})


def convert(request):
    if request.method == "POST":
        form = UploadFileForm(request.POST, request.FILES)
        if form.is_valid():
            uploaded_file = request.FILES['file']
            docx_stream = convert_pdf_to_docx(uploaded_file)
            response = HttpResponse(
                docx_stream.getvalue(),
                content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            )
            response["Content-Disposition"] = 'attachment; filename="result.docx"'
            return response
    else:
        form = UploadFileForm()
    return render(request, 'pdf/convert.html', {'form': form})



    
        
