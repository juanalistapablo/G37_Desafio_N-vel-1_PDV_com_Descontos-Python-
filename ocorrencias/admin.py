from django.contrib import admin
from .models import Ocorrencia


@admin.register(Ocorrencia)
class OcorrenciaAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "apartamento",
        "morador",
        "sindico",
        "tipo",
        "status",
        "data_abertura",
    ]
    list_filter = ["tipo", "status", "apartamento__bloco", "sindico"]
    search_fields = [
        "descricao",
        "morador__nome",
        "apartamento__numero",
        "apartamento__bloco__codigo",
    ]
    readonly_fields = ["data_abertura", "resposta", "status"]