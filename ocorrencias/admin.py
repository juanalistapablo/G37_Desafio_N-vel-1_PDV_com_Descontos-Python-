from django.contrib import admin

from .models import Ocorrencia


@admin.register(Ocorrencia)
class OcorrenciaAdmin(admin.ModelAdmin):
    list_display = ["id", "apartamento", "morador_nome", "tipo", "status", "data_abertura"]
    list_filter = ["tipo", "status"]
    search_fields = ["morador_nome", "apartamento", "descricao"]
    readonly_fields = ["data_abertura", "resposta", "status"]
