import io

import qrcode
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from .models import Exhibit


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
