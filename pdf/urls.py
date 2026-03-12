


from django.urls import path
from pdf import views

app_name = 'pdf'

urlpatterns = [
    path('', views.index, name='index'),
    path('split/', views.split, name='split'),
    path('convert/', views.convert, name='convert'),
] 