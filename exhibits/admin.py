from django.contrib import admin

from .models import Exhibit, ExhibitAudio


class ExhibitAudioInline(admin.TabularInline):
    model = ExhibitAudio
    extra = 0


@admin.register(Exhibit)
class ExhibitAdmin(admin.ModelAdmin):
    list_display = ("title", "slug")
    prepopulated_fields = {"slug": ("title",)}
    search_fields = ("title", "slug")
    inlines = [ExhibitAudioInline]


@admin.register(ExhibitAudio)
class ExhibitAudioAdmin(admin.ModelAdmin):
    list_display = ("exhibit", "language_name", "language_code", "sort_order")
    list_filter = ("exhibit",)
    search_fields = ("language_name", "language_code")
