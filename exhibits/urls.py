from django.urls import path

from . import views

urlpatterns = [
    path("", views.exhibit_list, name="exhibit_list"),
    path("e/<slug:slug>/", views.exhibit_audio_guide, name="exhibit_guide"),
    path("e/<slug:slug>/qr/", views.exhibit_qr_page, name="exhibit_qr"),
    path("e/<slug:slug>/qr.png", views.exhibit_qr_png, name="exhibit_qr_png"),
]
