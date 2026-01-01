from django.urls import path
from users import views

app_name = 'users'

urlpatterns = [
    path('autorization/', views.autorization, name='autorization'),
    path('registration/', views.registration, name='registration'),
    path('logout/', views.logout_user, name='logout'),
]