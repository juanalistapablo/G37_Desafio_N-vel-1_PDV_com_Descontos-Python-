from rest_framework import serializers

from .models import Ocorrencia


class OcorrenciaSerializer(serializers.ModelSerializer):
    apartamento = serializers.CharField(
        max_length=20, error_messages={"blank": "Informe o apartamento."}
    )

    class Meta:
        model = Ocorrencia
        fields = [
            "id", "morador_nome", "apartamento", "andar", "tipo", "descricao",
            "status", "data_abertura", "resposta",
        ]
        read_only_fields = ["id", "data_abertura", "resposta"]

    def validate_descricao(self, valor):
        if len(valor) < 10:
            raise serializers.ValidationError("Escreva pelo menos 10 caracteres na descrição.")
        return valor

    def validate_status(self, valor):
        if self.instance and self.instance.status == Ocorrencia.Status.RESOLVIDA:
            if valor != self.instance.status:
                raise serializers.ValidationError("Esta ocorrência já foi encerrada.")
        elif valor == Ocorrencia.Status.RESOLVIDA:
            raise serializers.ValidationError("Use a ação resolver e informe uma resposta.")
        return valor


class ResolucaoSerializer(serializers.Serializer):
    resposta = serializers.CharField(error_messages={
        "required": "Informe a resposta para resolver a ocorrência.",
        "blank": "A resposta não pode estar em branco.",
        "null": "Informe uma resposta em texto.",
    })
