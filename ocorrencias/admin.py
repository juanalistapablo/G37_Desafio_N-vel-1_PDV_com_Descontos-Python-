from django.contrib import admin
from .models import Ocorrencia


@admin.register(Ocorrencia)
class OcorrenciaAdmin(admin.ModelAdmin):
    list_display = ("id", "morador_nome", "apartamento", "andar", "tipo", "status", "data_abertura")
    list_filter = ("tipo", "status", "data_abertura")
    search_fields = ("morador_nome", "apartamento", "descricao")
    readonly_fields = ("data_abertura",)