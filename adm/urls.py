# adm/urls.py
from django.urls import path
from adm import views

app_name = 'adm'

urlpatterns = [
    # Авторизация
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('', views.dashboard, name='dashboard'),



    # Экспонаттар
    path('exhibits/', views.exhibit_list, name='exhibit_list'),
    path('exhibits/create/', views.exhibit_create, name='exhibit_create'),
    path('exhibits/<int:pk>/edit/', views.exhibit_edit, name='exhibit_edit'),
    path('exhibits/<int:pk>/delete/', views.exhibit_delete, name='exhibit_delete'),
    path('exhibits/<int:pk>/qr/', views.exhibit_qr, name='exhibit_qr'),
    path('exhibits/<str:slug>/qr/', views.download_qr, name='download_qr'),
    
    # Аудиодорожкалар
    path('audio/', views.audio_list, name='audio_all'),
    path('exhibits/<int:exhibit_pk>/audio/', views.audio_list, name='audio_list'),
    path('exhibits/<int:exhibit_pk>/audio/create/', views.audio_create, name='audio_create'),
    path('audio/create/', views.audio_create, name='audio_create_standalone'),
    path('audio/<int:pk>/edit/', views.audio_edit, name='audio_edit'),
    path('audio/<int:pk>/delete/', views.audio_delete, name='audio_delete'),
]