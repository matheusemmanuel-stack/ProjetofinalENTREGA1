from django import forms
from django.utils import timezone
from .models import Agendamento, Corte
from datetime import datetime, timedelta


class AgendamentoForm(forms.ModelForm):

    class Meta:
        model = Agendamento
        fields = ['nome_cliente', 'corte', 'data', 'horario']

        labels = {
            'nome_cliente': 'Nome completo',
            'corte': 'Corte desejado',
            'data': 'Data do agendamento',
            'horario': 'Horário desejado',
        }

        widgets = {
            'nome_cliente': forms.TextInput(attrs={
                'placeholder': 'Digite seu nome completo'
            }),
            'corte': forms.Select(),
            'data': forms.DateInput(attrs={
                'type': 'date'
            }),
            'horario': forms.TimeInput(attrs={
                'type': 'time'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['corte'].queryset = Corte.objects.filter(
            ativo=True
        )

    def clean(self):
        cleaned_data = super().clean()

        data = cleaned_data.get('data')
        horario = cleaned_data.get('horario')
        corte = cleaned_data.get('corte')

        if not data or not horario or not corte:
            return cleaned_data

        agora = timezone.localtime()

        if data < timezone.localdate():
            self.add_error(
                'data',
                'Não é possível agendar em uma data passada.'
            )
            return cleaned_data

        if data == timezone.localdate() and horario <= agora.time():
            self.add_error(
                'horario',
                'Não é possível agendar em um horário passado.'
            )
            return cleaned_data

        inicio_novo = datetime.combine(data, horario)

        fim_novo = inicio_novo + timedelta(
            minutes=corte.duracao
        )

        agendamentos = Agendamento.objects.filter(
            data=data
        ).exclude(
            pk=self.instance.pk
        ).select_related('corte')

        for agendamento in agendamentos:

            inicio_existente = datetime.combine(
                agendamento.data,
                agendamento.horario
            )

            fim_existente = inicio_existente + timedelta(
                minutes=agendamento.corte.duracao
            )

            if (
                inicio_novo < fim_existente
                and fim_novo > inicio_existente
            ):
                self.add_error(
                    'horario',
                    'Esse horário não está disponível. '
                    'Escolha outro horário.'
                )
                break

        return cleaned_data

class CorteForm(forms.ModelForm):
    class Meta:
        model = Corte
        fields = ['nome', 'descricao', 'preco', 'duracao', 'ativo']

        labels = {
            'nome': 'Nome do corte',
            'descricao': 'Descrição',
            'preco': 'Preço',
            'duracao': 'Duração em minutos',
            'ativo': 'Disponível para agendamento',
        }

        widgets = {
            'nome': forms.TextInput(),
            'descricao': forms.Textarea(),
            'preco': forms.NumberInput(attrs={
                'step': '0.01'
            }),
            'duracao': forms.NumberInput(),
        }
