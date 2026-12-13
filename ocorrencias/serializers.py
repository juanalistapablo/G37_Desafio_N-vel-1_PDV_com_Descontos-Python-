from rest_framework import serializers

from condominio.models import Apartamento, Morador, Sindico
from .models import Ocorrencia


class OcorrenciaSerializer(serializers.ModelSerializer):
    morador = serializers.PrimaryKeyRelatedField(
        queryset=Morador.objects.all(),
        error_messages={
            "does_not_exist": "Morador com o ID {pk_value} nao existe.",
            "incorrect_type": "Informe um ID numerico valido para o morador.",
            "required": "Informe o morador responsavel pela ocorrencia.",
        },
    )
    apartamento = serializers.PrimaryKeyRelatedField(
        queryset=Apartamento.objects.all(),
        error_messages={
            "does_not_exist": "Apartamento com o ID {pk_value} nao existe.",
            "incorrect_type": "Informe um ID numerico valido para o apartamento.",
            "required": "Informe o apartamento da ocorrencia.",
        },
    )
    sindico = serializers.PrimaryKeyRelatedField(
        queryset=Sindico.objects.all(),
        required=False,
        allow_null=True,
        error_messages={
            "does_not_exist": "Sindico com o ID {pk_value} nao existe.",
            "incorrect_type": "Informe um ID numerico valido para o sindico.",
        },
    )

    morador_nome = serializers.CharField(source="morador.nome", read_only=True)
    apartamento_numero = serializers.CharField(
        source="apartamento.numero", read_only=True
    )
    apartamento_andar = serializers.IntegerField(
        source="apartamento.andar", read_only=True
    )
    bloco_codigo = serializers.CharField(
        source="apartamento.bloco.codigo", read_only=True
    )
    sindico_nome = serializers.CharField(
        source="sindico.nome", read_only=True, default=None
    )

    class Meta:
        model = Ocorrencia
        fields = [
            "id",
            "morador",
            "morador_nome",
            "apartamento",
            "apartamento_numero",
            "apartamento_andar",
            "bloco_codigo",
            "sindico",
            "sindico_nome",
            "tipo",
            "descricao",
            "status",
            "data_abertura",
            "resposta",
        ]
        read_only_fields = [
            "id",
            "data_abertura",
            "resposta",
            "morador_nome",
            "apartamento_numero",
            "apartamento_andar",
            "bloco_codigo",
            "sindico_nome",
        ]

    def validate_descricao(self, valor):
        valor_limpo = valor.strip()
        if len(valor_limpo) < 10:
            raise serializers.ValidationError(
                "Escreva pelo menos 10 caracteres na descricao."
            )
        return valor_limpo

    def validate_status(self, valor):
        if self.instance and self.instance.status == Ocorrencia.Status.RESOLVIDA:
            if valor != self.instance.status:
                raise serializers.ValidationError("Esta ocorrencia ja foi encerrada.")
        elif valor == Ocorrencia.Status.RESOLVIDA:
            raise serializers.ValidationError(
                "Use a acao resolver e informe uma resposta."
            )
        return valor


class ResolucaoSerializer(serializers.Serializer):
    resposta = serializers.CharField(
        error_messages={
            "required": "Informe a resposta para resolver a ocorrencia.",
            "blank": "A resposta nao pode estar em branco.",
            "null": "Informe uma resposta em texto.",
        }
    )