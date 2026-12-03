from django.db.models import Count
from rest_framework import filters, status
from rest_framework.decorators import action, api_view
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from .models import Ocorrencia
from .serializers import OcorrenciaSerializer, ResolucaoSerializer


class OcorrenciaViewSet(ModelViewSet):
    queryset = Ocorrencia.objects.all()
    serializer_class = OcorrenciaSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["morador_nome", "apartamento", "descricao"]
    ordering_fields = ["data_abertura", "apartamento", "andar", "id"]

    def get_queryset(self):
        registros = super().get_queryset()
        if self.action == "list":
            for campo in ("tipo", "status"):
                valor = self.request.query_params.get(campo)
                if valor:
                    registros = registros.filter(**{campo: valor})
        return registros

    @action(detail=True, methods=["post"])
    def resolver(self, request, pk=None):
        registro = self.get_object()
        entrada = ResolucaoSerializer(data=request.data)
        entrada.is_valid(raise_exception=True)
        alterados = Ocorrencia.objects.filter(pk=registro.pk).exclude(
            status=Ocorrencia.Status.RESOLVIDA
        ).update(status=Ocorrencia.Status.RESOLVIDA, resposta=entrada.validated_data["resposta"])
        if not alterados:
            return Response({"detail": "Ocorrência já resolvida."}, status=status.HTTP_409_CONFLICT)
        registro.refresh_from_db()
        return Response(self.get_serializer(registro).data)


@api_view(["GET"])
def resumo(request):
    contagens = dict.fromkeys(Ocorrencia.Status.values, 0)
    totais = Ocorrencia.objects.values("status").annotate(total=Count("id"))
    for linha in totais:
        contagens[linha["status"]] = linha["total"]
    return Response({"total": sum(contagens.values()), "por_status": contagens})
