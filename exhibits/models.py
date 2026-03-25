from django.db import models


class Exhibit(models.Model):
    """Экспонат. QR-код ведёт на страницу выбора языка по полю slug."""

    title_ky = models.CharField("Название кырг", max_length=200)
    title_en = models.CharField("Название англ", max_length=200)
    title_ru = models.CharField("Название русс", max_length=200)
    slug = models.SlugField("Код в URL (для QR)", max_length=64, unique=True)

    class Meta:
        ordering = ["title_ky"]
        verbose_name = "Экспонат"
        verbose_name_plural = "Экспонаты"

    def __str__(self):
        return self.title_ky


class ExhibitAudio(models.Model):
    """Озвучка экспоната на одном языке."""

    exhibit = models.ForeignKey(
        Exhibit,
        on_delete=models.CASCADE,
        related_name="tracks",
        verbose_name="Экспонат",
    )
    language_code = models.CharField(
        "Код языка",
        max_length=10,
        help_text="Например: ru, en, de",
    )
    language_name = models.CharField(
        "Название для кнопки",
        max_length=64,
        help_text="Как подписать кнопку: «Русский», «English»",
    )
    audio = models.FileField("Аудиофайл", upload_to="exhibit_audio/%Y/%m/")
    sort_order = models.PositiveSmallIntegerField("Порядок", default=0)

    class Meta:
        ordering = ["sort_order", "language_name"]
        verbose_name = "Аудиодорожка"
        verbose_name_plural = "Аудиодорожки"
        constraints = [
            models.UniqueConstraint(
                fields=["exhibit", "language_code"],
                name="unique_exhibit_language_code",
            ),
        ]

    def __str__(self):
        return f"{self.exhibit.title_ky} — {self.language_name}"
