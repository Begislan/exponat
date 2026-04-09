# adm/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.urls import reverse
from django.http import HttpResponse
import qrcode
from io import BytesIO
from django.conf import settings
import os
from django.contrib.auth.decorators import login_required 

from exhibits.models import Exhibit, ExhibitAudio
from adm.forms import ExhibitForm, ExhibitAudioForm


# ========== ЭКСПОНАТТАР ==========
@login_required(login_url='adm:login')
def exhibit_list(request):
    """Экспонаттардын тизмеси"""
    query = request.GET.get('q', '')
    exhibits = Exhibit.objects.all()
    
    if query:
        exhibits = exhibits.filter(
            Q(title_ky__icontains=query) |
            Q(title_ru__icontains=query) |
            Q(title_en__icontains=query) |
            Q(slug__icontains=query)
        )
    
    paginator = Paginator(exhibits, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'query': query,
        'section': 'exhibits',
    }
    return render(request, 'adm/exhibit_list.html', context)

@login_required(login_url='adm:login')
def exhibit_create(request):
    """Жаңы экспонат кошуу"""
    if request.method == 'POST':
        form = ExhibitForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Экспонат ийгиликтүү кошулду!')
            return redirect('adm:exhibit_list')
    else:
        form = ExhibitForm()
    
    context = {
        'form': form,
        'title': 'Жаңы экспонат кошуу',
        'section': 'exhibits',
    }
    return render(request, 'adm/exhibit_form.html', context)

@login_required(login_url='adm:login')
def exhibit_edit(request, pk):
    """Экспонатты өзгөртүү"""
    exhibit = get_object_or_404(Exhibit, pk=pk)
    
    if request.method == 'POST':
        form = ExhibitForm(request.POST, instance=exhibit)
        if form.is_valid():
            form.save()
            messages.success(request, 'Экспонат ийгиликтүү жаңыртылды!')
            return redirect('adm:exhibit_list')
    else:
        form = ExhibitForm(instance=exhibit)
    
    context = {
        'form': form,
        'title': 'Экспонатты өзгөртүү',
        'exhibit': exhibit,
        'section': 'exhibits',
    }
    return render(request, 'adm/exhibit_form.html', context)

@login_required(login_url='adm:login')
def exhibit_delete(request, pk):
    """Экспонатты өчүрүү"""
    exhibit = get_object_or_404(Exhibit, pk=pk)
    
    if request.method == 'POST':
        exhibit.delete()
        messages.success(request, 'Экспонат ийгиликтүү өчүрүлдү!')
        return redirect('adm:exhibit_list')
    
    context = {
        'exhibit': exhibit,
        'section': 'exhibits',
    }
    return render(request, 'adm/exhibit_confirm_delete.html', context)

@login_required(login_url='adm:login')
def exhibit_qr(request, pk):
    """Экспонаттын QR кодуна веб-баракчаны көрсөтүү"""
    exhibit = get_object_or_404(Exhibit, pk=pk)
    
    context = {
        'exhibit': exhibit,
        'section': 'exhibits',
    }
    return render(request, 'adm/exhibit_qr.html', context)

@login_required(login_url='adm:login')
def download_qr(request, slug):
    """QR кодду сүрөт катары жүктөп алуу"""
    exhibit = get_object_or_404(Exhibit, slug=slug)
    
    # Толук URLди түзүү (тил тандоо баракчасы)
    # Бул жерде сиздин museum appтин language_choice viewине URL керек
    # Эгерде мындай view жок болсо, убактылуу төмөнкүдөй кылыңыз:
    language_choice_url = request.build_absolute_uri(
        f'/e/{exhibit.slug}/'  # Убактылуу URL
    )
    
    # QR кодду генерациялоо
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(language_choice_url)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Сүрөттү HTTP ответке салуу
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    
    response = HttpResponse(buffer, content_type='image/png')
    response['Content-Disposition'] = f'attachment; filename="qr_{exhibit.slug}.png"'
    return response


# ========== АУДИОДОРОЖКАЛАР ==========
@login_required(login_url='adm:login')
def audio_list(request, exhibit_pk=None):
    """Аудиодорожкалардын тизмеси"""
    if exhibit_pk:
        exhibit = get_object_or_404(Exhibit, pk=exhibit_pk)
        tracks = exhibit.tracks.all()
    else:
        exhibit = None
        tracks = ExhibitAudio.objects.all()
    
    query = request.GET.get('q', '')
    if query:
        tracks = tracks.filter(
            Q(language_name__icontains=query) |
            Q(language_code__icontains=query)
        )
        if exhibit:
            tracks = tracks.filter(exhibit=exhibit)
    
    paginator = Paginator(tracks, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'exhibit': exhibit,
        'query': query,
        'section': 'audio',
    }
    return render(request, 'adm/audio_list.html', context)

@login_required(login_url='adm:login')
def audio_create(request, exhibit_pk=None):
    """Жаңы аудиодорожка кошуу"""
    if request.method == 'POST':
        form = ExhibitAudioForm(request.POST, request.FILES)
        if form.is_valid():
            audio = form.save(commit=False)
            if exhibit_pk:
                audio.exhibit = get_object_or_404(Exhibit, pk=exhibit_pk)
            audio.save()
            messages.success(request, 'Аудиодорожка ийгиликтүү кошулду!')
            if exhibit_pk:
                return redirect('adm:audio_list', exhibit_pk=exhibit_pk)
            return redirect('adm:audio_all')
    else:
        form = ExhibitAudioForm()
        if exhibit_pk:
            form.fields['exhibit'].initial = exhibit_pk
            form.fields['exhibit'].widget.attrs['readonly'] = True
    
    context = {
        'form': form,
        'title': 'Жаңы аудиодорожка кошуу',
        'section': 'audio',
        'exhibit_pk': exhibit_pk,
    }
    return render(request, 'adm/audio_form.html', context)

@login_required(login_url='adm:login')
def audio_edit(request, pk):
    """Аудиодорожканы өзгөртүү"""
    audio = get_object_or_404(ExhibitAudio, pk=pk)
    
    if request.method == 'POST':
        form = ExhibitAudioForm(request.POST, request.FILES, instance=audio)
        if form.is_valid():
            form.save()
            messages.success(request, 'Аудиодорожка ийгиликтүү жаңыртылды!')
            return redirect('adm:audio_all')
    else:
        form = ExhibitAudioForm(instance=audio)
    
    context = {
        'form': form,
        'title': 'Аудиодорожканы өзгөртүү',
        'audio': audio,
        'section': 'audio',
    }
    return render(request, 'adm/audio_form.html', context)

@login_required(login_url='adm:login')
def audio_delete(request, pk):
    """Аудиодорожканы өчүрүү"""
    audio = get_object_or_404(ExhibitAudio, pk=pk)
    exhibit_pk = audio.exhibit.pk
    
    if request.method == 'POST':
        # Файлды өчүрүү
        if audio.audio and os.path.isfile(audio.audio.path):
            os.remove(audio.audio.path)
        audio.delete()
        messages.success(request, 'Аудиодорожка ийгиликтүү өчүрүлдү!')
        return redirect('adm:audio_list', exhibit_pk=exhibit_pk)
    
    context = {
        'audio': audio,
        'section': 'audio',
    }
    return render(request, 'adm/audio_confirm_delete.html', context)










# adm/views.py - башына төмөнкүлөрдү кошуңуз
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages

from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from django.template.context_processors import csrf

# Логин үчүн view
@csrf_protect
def login_view(request):
    """Кирүү баракчасы"""
    if request.user.is_authenticated:
        return redirect('adm:dashboard')
    
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Кош келиңиз, {username}!')
                next_url = request.GET.get('next', 'adm:exhibit_list')
                return redirect(next_url)
            else:
                messages.error(request, 'Колдонуучу аты же пароль туура эмес!')
        else:
            messages.error(request, 'Колдонуучу аты же пароль туура эмес!')
    else:
        form = AuthenticationForm()
    
    return render(request, 'adm/login.html', {'form': form})

# Чыгуу үчүн view
def logout_view(request):
    """Чыгуу"""
    logout(request)
    messages.info(request, 'Сиз системадан ийгиликтүү чыктыңыз!')
    return redirect('adm:login')

# Башкы баракча (опционалдуу)
@login_required(login_url='adm:login')
def dashboard(request):
    """Башкы панель"""
    from exhibits.models import Exhibit, ExhibitAudio
    context = {
        'exhibits_count': Exhibit.objects.count(),
        'audio_count': ExhibitAudio.objects.count(),
        'section': 'dashboard',
    }
    return render(request, 'adm/dashboard.html', context)