from datetime import datetime, time, timedelta

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import user_passes_test
from django.views.decorators.http import require_POST
from django.utils import timezone

from .models import Corte, Agendamento
from .forms import AgendamentoForm, CorteForm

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

def disponibilidade(request):

    cortes = Corte.objects.filter(ativo=True)

    data_selecionada = request.GET.get('data')
    corte_selecionado = request.GET.get('corte')

    horarios = []

    if data_selecionada and corte_selecionado:

        try:
            data = datetime.strptime(
                data_selecionada,
                '%Y-%m-%d'
            ).date()

            corte = cortes.get(pk=corte_selecionado)

            inicio_funcionamento = time(9, 0)
            fim_funcionamento = time(18, 0)

            inicio_expediente = datetime.combine(
                data,
                inicio_funcionamento
            )

            fim_expediente = datetime.combine(
                data,
                fim_funcionamento
            )

            agendamentos = Agendamento.objects.filter(
                data=data
            ).select_related('corte')

            agora = timezone.localtime()

            horario_atual = None

            if data == timezone.localdate():
                horario_atual = agora.replace(
                    second=0,
                    microsecond=0
                ).replace(tzinfo=None)

            intervalo = timedelta(minutes=30)
            duracao = timedelta(minutes=corte.duracao)

            horario = inicio_expediente

            while horario + duracao <= fim_expediente:

                fim_horario = horario + duracao

                ocupado = False

                for agendamento in agendamentos:

                    inicio_existente = datetime.combine(
                        agendamento.data,
                        agendamento.horario
                    )

                    fim_existente = inicio_existente + timedelta(
                        minutes=agendamento.corte.duracao
                    )

                    if (
                        horario < fim_existente
                        and fim_horario > inicio_existente
                    ):
                        ocupado = True
                        break

                if (
                    horario_atual
                    and horario <= horario_atual
                ):
                    ocupado = True

                horarios.append({
                    'horario': horario.time(),
                    'disponivel': not ocupado,
                })

                horario += intervalo

        except (ValueError, Corte.DoesNotExist):
            messages.error(
                request,
                'Selecione uma data e um corte válidos.'
            )

    return render(request, 'core/disponibilidade.html', {
        'cortes': cortes,
        'horarios': horarios,
        'data_selecionada': data_selecionada,
        'corte_selecionado': corte_selecionado,
    })