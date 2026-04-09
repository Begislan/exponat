# adm/forms.py
from django import forms
from exhibits.models import Exhibit, ExhibitAudio


class ExhibitForm(forms.ModelForm):
    class Meta:
        model = Exhibit
        fields = ['title_ky', 'title_en', 'title_ru', 'slug']
        widgets = {
            'title_ky': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Кыргызча аталышы'}),
            'title_en': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'English title'}),
            'title_ru': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Название на русском'}),
            'slug': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'url-slug (мисалы: manas-epos)'}),
        }


class ExhibitAudioForm(forms.ModelForm):
    class Meta:
        model = ExhibitAudio
        fields = ['exhibit', 'language_code', 'language_name', 'audio', 'sort_order']
        widgets = {
            'exhibit': forms.Select(attrs={'class': 'form-control'}),
            'language_code': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'ru, en, de, ky'}),
            'language_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Русский, English, Кыргызча'}),
            'audio': forms.FileInput(attrs={'class': 'form-control'}),
            'sort_order': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '0, 1, 2...'}),
        }