from django.contrib import admin
from .models import Apartamento, Bloco, Morador, Sindico


class ApartamentoInline(admin.TabularInline):
    model = Apartamento
    extra = 0
    fields = ["numero", "andar", "area_m2", "taxa_condominio", "ocupado"]


class MoradorInline(admin.TabularInline):
    model = Morador
    extra = 0
    fields = ["nome", "cpf", "email", "telefone", "proprietario"]


@admin.register(Bloco)
class BlocoAdmin(admin.ModelAdmin):
    list_display = ["id", "codigo", "nome", "total_andares", "possui_elevador", "criado_em"]
    list_filter = ["possui_elevador"]
    search_fields = ["codigo", "nome"]
    readonly_fields = ["criado_em"]
    inlines = [ApartamentoInline]


@admin.register(Apartamento)
class ApartamentoAdmin(admin.ModelAdmin):
    list_display = ["id", "numero", "bloco", "andar", "area_m2", "taxa_condominio", "ocupado"]
    list_filter = ["bloco", "ocupado", "andar"]
    search_fields = ["numero", "bloco__codigo", "bloco__nome"]
    inlines = [MoradorInline]


@admin.register(Morador)
class MoradorAdmin(admin.ModelAdmin):
    list_display = ["id", "nome", "apartamento", "cpf", "email", "proprietario", "data_entrada"]
    list_filter = ["proprietario", "apartamento__bloco"]
    search_fields = ["nome", "cpf", "email", "apartamento__numero"]


@admin.register(Sindico)
class SindicoAdmin(admin.ModelAdmin):
    list_display = ["id", "nome", "bloco", "cpf", "email", "inicio_mandato", "fim_mandato", "ativo"]
    list_filter = ["ativo", "bloco"]
    search_fields = ["nome", "cpf", "email"]