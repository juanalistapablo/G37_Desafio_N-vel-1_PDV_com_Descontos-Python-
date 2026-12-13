from django.db.models import Count
from rest_framework import filters, status
from rest_framework.decorators import action, api_view
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from .models import Ocorrencia
from .serializers import OcorrenciaSerializer, ResolucaoSerializer


class OcorrenciaViewSet(ModelViewSet):
    queryset = Ocorrencia.objects.select_related(
        "morador",
        "apartamento",
        "apartamento__bloco",
        "sindico",
    ).all()
    serializer_class = OcorrenciaSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = [
        "descricao",
        "morador__nome",
        "apartamento__numero",
        "apartamento__bloco__codigo",
    ]
    ordering_fields = [
        "data_abertura",
        "apartamento__numero",
        "apartamento__andar",
        "id",
    ]

    def get_queryset(self):
        registros = super().get_queryset()
        if self.action == "list":
            for campo in ("tipo", "status"):
                valor = self.request.query_params.get(campo)
                if valor:
                    registros = registros.filter(**{campo: valor})

            filtros_fk = {
                "morador": "morador_id",
                "apartamento": "apartamento_id",
                "sindico": "sindico_id",
                "bloco": "apartamento__bloco_id",
            }
            for param, lookup in filtros_fk.items():
                valor = self.request.query_params.get(param)
                if valor:
                    if valor.isdigit():
                        registros = registros.filter(**{lookup: int(valor)})
                    else:
                        return registros.none()
        return registros

    @action(detail=True, methods=["post"])
    def resolver(self, request, pk=None):
        registro = self.get_object()
        entrada = ResolucaoSerializer(data=request.data)
        entrada.is_valid(raise_exception=True)
        alterados = (
            Ocorrencia.objects.filter(pk=registro.pk)
            .exclude(status=Ocorrencia.Status.RESOLVIDA)
            .update(
                status=Ocorrencia.Status.RESOLVIDA,
                resposta=entrada.validated_data["resposta"],
            )
        )
        if not alterados:
            return Response(
                {"detail": "Ocorrencia ja resolvida."},
                status=status.HTTP_409_CONFLICT,
            )
        registro.refresh_from_db()
        return Response(self.get_serializer(registro).data)


@api_view(["GET"])
def resumo(request):
    por_status = dict.fromkeys(Ocorrencia.Status.values, 0)
    for linha in Ocorrencia.objects.values("status").annotate(total=Count("id")):
        por_status[linha["status"]] = linha["total"]

    por_tipo = dict.fromkeys(Ocorrencia.Tipo.values, 0)
    for linha in Ocorrencia.objects.values("tipo").annotate(total=Count("id")):
        por_tipo[linha["tipo"]] = linha["total"]

    por_bloco = list(
        Ocorrencia.objects.values("apartamento__bloco__codigo")
        .annotate(total=Count("id"))
        .order_by("apartamento__bloco__codigo")
    )
    resumo_blocos = [
        {"bloco": item["apartamento__bloco__codigo"], "total": item["total"]}
        for item in por_bloco
    ]

    return Response(
        {
            "total": sum(por_status.values()),
            "por_status": por_status,
            "por_tipo": por_tipo,
            "por_bloco": resumo_blocos,
        }
    )