from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('cortes/', views.listar_cortes, name='cortes'),
    path('contato/', views.contato, name='contato'),
    path('agendamento/', views.agendamento, name='agendamento'),
    path('login/', views.login_barbeiro, name='login'),
    path('sair/', views.sair, name='sair'),
    path('painel/', views.painel, name='painel'),
    path('painel/cortes/novo/', views.cadastrar_corte, name='cadastrar_corte'),
    path('painel/cortes/<int:pk>/editar/', views.editar_corte, name='editar_corte'),
    path('painel/cortes/<int:pk>/alternar/', views.alternar_corte, name='alternar_corte'),
    path('painel/cortes/<int:pk>/excluir/', views.excluir_corte, name='excluir_corte'),
    path(
    'disponibilidade/',
    views.disponibilidade,
    name='disponibilidade'
),
]