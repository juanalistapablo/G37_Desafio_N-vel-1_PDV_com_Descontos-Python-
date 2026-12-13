from rest_framework import serializers
from .models import Apartamento, Bloco, Morador, Sindico


class BlocoSerializer(serializers.ModelSerializer):
    codigo = serializers.CharField(
        max_length=20,
        error_messages={"blank": "Informe o codigo do bloco."},
    )

    class Meta:
        model = Bloco
        fields = [
            "id",
            "codigo",
            "nome",
            "total_andares",
            "possui_elevador",
            "criado_em",
        ]
        read_only_fields = ["id", "criado_em"]

    def validate_codigo(self, valor):
        valor_limpo = valor.strip().upper()
        if not valor_limpo:
            raise serializers.ValidationError("Informe o codigo do bloco.")
        qs = Bloco.objects.filter(codigo=valor_limpo)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("Ja existe um bloco com este codigo.")
        return valor_limpo

    def validate_total_andares(self, valor):
        if valor < 1:
            raise serializers.ValidationError(
                "O total de andares deve ser maior ou igual a 1."
            )
        return valor


class ApartamentoSerializer(serializers.ModelSerializer):
    bloco = serializers.PrimaryKeyRelatedField(
        queryset=Bloco.objects.all(),
        error_messages={
            "does_not_exist": "Bloco com o ID {pk_value} nao existe.",
            "incorrect_type": "Informe um ID numerico valido para o bloco.",
            "required": "Informe o bloco do apartamento.",
        },
    )
    bloco_codigo = serializers.CharField(source="bloco.codigo", read_only=True)
    numero = serializers.CharField(
        max_length=20,
        error_messages={"blank": "Informe o numero do apartamento."},
    )

    class Meta:
        model = Apartamento
        fields = [
            "id",
            "bloco",
            "bloco_codigo",
            "numero",
            "andar",
            "area_m2",
            "taxa_condominio",
            "ocupado",
        ]
        read_only_fields = ["id", "bloco_codigo"]

    def validate_numero(self, valor):
        valor_limpo = valor.strip()
        if not valor_limpo:
            raise serializers.ValidationError("Informe o numero do apartamento.")
        return valor_limpo

    def validate_area_m2(self, valor):
        if valor <= 0:
            raise serializers.ValidationError("A area em m2 deve ser maior que zero.")
        return valor

    def validate_taxa_condominio(self, valor):
        if valor < 0:
            raise serializers.ValidationError(
                "A taxa de condominio nao pode ser negativa."
            )
        return valor

    def validate(self, attrs):
        bloco = attrs.get("bloco", getattr(self.instance, "bloco", None))
        numero = attrs.get("numero", getattr(self.instance, "numero", None))
        if bloco and numero:
            qs = Apartamento.objects.filter(bloco=bloco, numero=numero)
            if self.instance:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise serializers.ValidationError(
                    {"numero": "Ja existe um apartamento com este numero neste bloco."}
                )
        return attrs


class MoradorSerializer(serializers.ModelSerializer):
    apartamento = serializers.PrimaryKeyRelatedField(
        queryset=Apartamento.objects.all(),
        error_messages={
            "does_not_exist": "Apartamento com o ID {pk_value} nao existe.",
            "incorrect_type": "Informe um ID numerico valido para o apartamento.",
            "required": "Informe o apartamento do morador.",
        },
    )
    apartamento_numero = serializers.CharField(
        source="apartamento.numero", read_only=True
    )
    bloco_codigo = serializers.CharField(
        source="apartamento.bloco.codigo", read_only=True
    )

    class Meta:
        model = Morador
        fields = [
            "id",
            "apartamento",
            "apartamento_numero",
            "bloco_codigo",
            "nome",
            "cpf",
            "email",
            "telefone",
            "data_entrada",
            "proprietario",
        ]
        read_only_fields = ["id", "apartamento_numero", "bloco_codigo"]

    def validate_cpf(self, valor):
        valor_limpo = valor.strip()
        if len(valor_limpo) < 11:
            raise serializers.ValidationError("Informe um CPF valido.")
        return valor_limpo


class SindicoSerializer(serializers.ModelSerializer):
    bloco = serializers.PrimaryKeyRelatedField(
        queryset=Bloco.objects.all(),
        required=False,
        allow_null=True,
        error_messages={
            "does_not_exist": "Bloco com o ID {pk_value} nao existe.",
            "incorrect_type": "Informe um ID numerico valido para o bloco.",
        },
    )
    bloco_codigo = serializers.CharField(
        source="bloco.codigo", read_only=True, default=None
    )

    class Meta:
        model = Sindico
        fields = [
            "id",
            "bloco",
            "bloco_codigo",
            "nome",
            "cpf",
            "email",
            "telefone",
            "inicio_mandato",
            "fim_mandato",
            "ativo",
        ]
        read_only_fields = ["id", "bloco_codigo"]

    def validate(self, attrs):
        inicio = attrs.get(
            "inicio_mandato", getattr(self.instance, "inicio_mandato", None)
        )
        fim = attrs.get("fim_mandato", getattr(self.instance, "fim_mandato", None))
        if inicio and fim and fim < inicio:
            raise serializers.ValidationError(
                {"fim_mandato": "A data de fim de mandato deve ser posterior ao inicio."}
            )
        return attrs