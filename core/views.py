from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.views.decorators.http import require_POST

from .models import Corte
from .forms import AgendamentoForm

def home(request):
    return render(request, 'core/home.html')


def listar_cortes(request):
    cortes = Corte.objects.filter(ativo=True)

    return render(request, 'core/cortes.html', {
        'cortes': cortes
    })

def contato(request):
    return render(request, 'core/contato.html')

def agendamento(request):
    if request.method == 'POST':
        form = AgendamentoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Agendamento realizado com sucesso!')
            return redirect('agendamento')
    else:
        form = AgendamentoForm()

    return render(request, 'core/agendamento.html', {'form': form})
def login_barbeiro(request):
    if request.user.is_authenticated and request.user.is_staff:
        return redirect('painel')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        usuario = authenticate(
            request,
            username=username,
            password=password
        )

        if usuario is not None and usuario.is_staff:
            login(request, usuario)
            messages.success(request, 'Login realizado com sucesso!')
            return redirect('painel')

        messages.error(
            request,
            'Usuário ou senha incorretos, ou acesso não autorizado.'
        )

    return render(request, 'core/login.html')


@require_POST
def sair(request):
    logout(request)
    messages.success(request, 'Você saiu da sua conta.')
    return redirect('home')