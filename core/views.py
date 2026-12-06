from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import get_object_or_404
from .models import Corte, Agendamento
from .forms import AgendamentoForm, CorteForm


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

def barbeiro_autorizado(usuario):
    return usuario.is_authenticated and usuario.is_staff


painel_requer_autorizacao = user_passes_test(
    barbeiro_autorizado,
    login_url='login'
)

@painel_requer_autorizacao
def painel(request):
    agendamentos = Agendamento.objects.select_related(
        'corte'
    ).order_by('data', 'horario')

    cortes = Corte.objects.all()

    return render(request, 'core/painel.html', {
        'agendamentos': agendamentos,
        'cortes': cortes,
    })

@painel_requer_autorizacao
def cadastrar_corte(request):
    if request.method == 'POST':
        form = CorteForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, 'Corte cadastrado com sucesso!')
            return redirect('painel')
    else:
        form = CorteForm()

    return render(request, 'core/form_corte.html', {
        'form': form,
        'titulo': 'Cadastrar corte',
    })

@painel_requer_autorizacao
def editar_corte(request, pk):
    corte = get_object_or_404(Corte, pk=pk)

    if request.method == 'POST':
        form = CorteForm(request.POST, instance=corte)

        if form.is_valid():
            form.save()
            messages.success(request, 'Corte atualizado com sucesso!')
            return redirect('painel')
    else:
        form = CorteForm(instance=corte)

    return render(request, 'core/form_corte.html', {
        'form': form,
        'titulo': 'Editar corte',
    })

@painel_requer_autorizacao
@require_POST
def alternar_corte(request, pk):
    corte = get_object_or_404(Corte, pk=pk)

    corte.ativo = not corte.ativo
    corte.save(update_fields=['ativo'])

    messages.success(request, 'Disponibilidade do corte atualizada.')

    return redirect('painel')

@painel_requer_autorizacao
@require_POST
def excluir_corte(request, pk):
    corte = get_object_or_404(Corte, pk=pk)

    try:
        corte.delete()
        messages.success(request, 'Corte excluído com sucesso!')
    except Exception:
        messages.error(
            request,
            'Não foi possível excluir esse corte. '
            'Verifique se existem agendamentos vinculados.'
        )

    return redirect('painel')

