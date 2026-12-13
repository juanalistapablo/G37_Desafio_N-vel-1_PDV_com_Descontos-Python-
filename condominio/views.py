from rest_framework import filters
from rest_framework.viewsets import ModelViewSet

from config.mixins import ProtectedDeleteMixin
from .models import Apartamento, Bloco, Morador, Sindico
from .serializers import (
    ApartamentoSerializer,
    BlocoSerializer,
    MoradorSerializer,
    SindicoSerializer,
)


def _parse_bool(valor: str):
    if valor is None:
        return None
    normalizado = valor.strip().lower()
    if normalizado in ("true", "1", "sim"):
        return True
    if normalizado in ("false", "0", "nao"):
        return False
    return None


class BlocoViewSet(ProtectedDeleteMixin, ModelViewSet):
    queryset = Bloco.objects.all()
    serializer_class = BlocoSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["codigo", "nome"]
    ordering_fields = ["codigo", "nome", "total_andares", "id"]
    protected_delete_message = (
        "Nao e possivel excluir este bloco porque existem apartamentos vinculados a ele."
    )

    def get_queryset(self):
        registros = super().get_queryset()
        if self.action == "list":
            elevador = _parse_bool(self.request.query_params.get("possui_elevador"))
            if elevador is not None:
                registros = registros.filter(possui_elevador=elevador)
        return registros


class ApartamentoViewSet(ProtectedDeleteMixin, ModelViewSet):
    queryset = Apartamento.objects.select_related("bloco").all()
    serializer_class = ApartamentoSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["numero", "bloco__codigo", "bloco__nome"]
    ordering_fields = ["andar", "numero", "taxa_condominio", "area_m2", "id"]
    protected_delete_message = (
        "Nao e possivel excluir este apartamento porque existem moradores ou ocorrencias vinculados a ele."
    )

    def get_queryset(self):
        registros = super().get_queryset()
        if self.action == "list":
            bloco_id = self.request.query_params.get("bloco")
            if bloco_id:
                if bloco_id.isdigit():
                    registros = registros.filter(bloco_id=int(bloco_id))
                else:
                    return registros.none()

            andar = self.request.query_params.get("andar")
            if andar:
                try:
                    registros = registros.filter(andar=int(andar))
                except ValueError:
                    return registros.none()

            ocupado = _parse_bool(self.request.query_params.get("ocupado"))
            if ocupado is not None:
                registros = registros.filter(ocupado=ocupado)
        return registros


class MoradorViewSet(ProtectedDeleteMixin, ModelViewSet):
    queryset = Morador.objects.select_related(
        "apartamento", "apartamento__bloco"
    ).all()
    serializer_class = MoradorSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["nome", "cpf", "email", "apartamento__numero"]
    ordering_fields = ["nome", "data_entrada", "id"]
    protected_delete_message = (
        "Nao e possivel excluir este morador porque existem ocorrencias vinculadas a ele."
    )

    def get_queryset(self):
        registros = super().get_queryset()
        if self.action == "list":
            apartamento_id = self.request.query_params.get("apartamento")
            if apartamento_id:
                if apartamento_id.isdigit():
                    registros = registros.filter(apartamento_id=int(apartamento_id))
                else:
                    return registros.none()

            bloco_id = self.request.query_params.get("bloco")
            if bloco_id:
                if bloco_id.isdigit():
                    registros = registros.filter(apartamento__bloco_id=int(bloco_id))
                else:
                    return registros.none()

            proprietario = _parse_bool(self.request.query_params.get("proprietario"))
            if proprietario is not None:
                registros = registros.filter(proprietario=proprietario)
        return registros


class SindicoViewSet(ModelViewSet):
    queryset = Sindico.objects.select_related("bloco").all()
    serializer_class = SindicoSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["nome", "cpf", "email"]
    ordering_fields = ["nome", "inicio_mandato", "ativo", "id"]

    def get_queryset(self):
        registros = super().get_queryset()
        if self.action == "list":
            bloco_id = self.request.query_params.get("bloco")
            if bloco_id:
                if bloco_id.isdigit():
                    registros = registros.filter(bloco_id=int(bloco_id))
                else:
                    return registros.none()

            ativo = _parse_bool(self.request.query_params.get("ativo"))
            if ativo is not None:
                registros = registros.filter(ativo=ativo)
        return registros