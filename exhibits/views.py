import io

import qrcode
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from .models import Exhibit



from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse, HttpResponseNotFound
import os


def ios_audio_page(request, audio_id):
    """Специальная страница для iOS с нативным аудиоплеером"""
    audio = get_object_or_404(Exhibit, id=audio_id)

    return render(request, 'exhibits/ios_audio_player.html', {
        'audio': audio,
        'exhibit': audio.exhibit,
    })


def serve_audio_for_ios(request, audio_id):
    """Отдаем аудиофайл с правильными заголовками для iOS"""
    audio = get_object_or_404(Exhibit, id=audio_id)
    audio_path = audio.audio.path

    if not os.path.exists(audio_path):
        return HttpResponseNotFound("Audio file not found")

    # Читаем файл
    with open(audio_path, 'rb') as f:
        audio_data = f.read()

    # Создаем ответ с правильным MIME-типом для iOS
    response = HttpResponse(audio_data, content_type='audio/mpeg')
    response['Content-Length'] = os.path.getsize(audio_path)
    response['Content-Disposition'] = 'inline; filename="audio.mp3"'
    response['Accept-Ranges'] = 'bytes'
    response['Cache-Control'] = 'public, max-age=86400'

    return response



def _guide_absolute_url(request, slug: str) -> str:
    return request.build_absolute_uri(reverse("exhibit_guide", kwargs={"slug": slug}))


def exhibit_qr_png(request, slug):
    get_object_or_404(Exhibit, slug=slug)
    payload = _guide_absolute_url(request, slug)
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=11,
        border=2,
    )
    qr.add_data(payload)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return HttpResponse(buf.getvalue(), content_type="image/png")


def exhibit_qr_page(request, slug):
    exhibit = get_object_or_404(Exhibit, slug=slug)
    return render(
        request,
        "exhibits/exhibit_qr.html",
        {
            "exhibit": exhibit,
            "guide_url": _guide_absolute_url(request, exhibit.slug),
        },
    )


def exhibit_list(request):
    exhibits = Exhibit.objects.prefetch_related("tracks").all()
    return render(request, "exhibits/exhibit_list.html", {"exhibits": exhibits})


def exhibit_audio_guide(request, slug):
    exhibit = get_object_or_404(
        Exhibit.objects.prefetch_related("tracks"),
        slug=slug,
    )
    tracks = list(exhibit.tracks.all())
    if not tracks:
        return render(
            request,
            "exhibits/exhibit_guide.html",
            {
                "exhibit": exhibit,
                "tracks": tracks,
                "current_track": None,
                "selected_lang": None,
                "no_audio": True,
            },
        )

    lang = request.GET.get("lang")
    current = None
    if lang:
        for t in tracks:
            if t.language_code == lang:
                current = t
                break
        if current is None:
            raise Http404("Нет аудио для выбранного языка")

    return render(
        request,
        "exhibits/exhibit_guide.html",
        {
            "exhibit": exhibit,
            "tracks": tracks,
            "current_track": current,
            "selected_lang": lang,
            "no_audio": False,
        },
    )




# /views.py
from django.shortcuts import render, get_object_or_404
from .models import Exhibit

def exhibit_detail(request, slug):
    """Экспонаттын детал баракчасы"""
    exhibit = get_object_or_404(Exhibit, slug=slug)
    tracks = exhibit.tracks.all()
    return render(request, 'exhibits/exhibit_detail.html', {
        'exhibit': exhibit,
        'tracks': tracks,
    })