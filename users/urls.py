from django.urls import path
from users import views

app_name = 'users'

urlpatterns = [
    path('authorization/', views.authorization, name='authorization'),
    path('autorization/', views.authorization, name='autorization'),  # Обратная совместимость
    path('registration/', views.registration, name='registration'),
    path('logout/', views.logout_user, name='logout'),
]