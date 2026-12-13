from django.db import models


class Bloco(models.Model):
    codigo = models.CharField(max_length=20, unique=True)
    nome = models.CharField(max_length=100)
    total_andares = models.PositiveSmallIntegerField()
    possui_elevador = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["codigo", "id"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(total_andares__gte=1),
                name="bloco_total_andares_positivo",
            ),
        ]

    def __str__(self):
        return f"{self.codigo} - {self.nome}"


class Apartamento(models.Model):
    bloco = models.ForeignKey(
        Bloco,
        on_delete=models.PROTECT,
        related_name="apartamentos",
    )
    numero = models.CharField(max_length=20)
    andar = models.SmallIntegerField()
    area_m2 = models.DecimalField(max_digits=7, decimal_places=2)
    taxa_condominio = models.DecimalField(max_digits=10, decimal_places=2)
    ocupado = models.BooleanField(default=True)

    class Meta:
        ordering = ["bloco__codigo", "andar", "numero", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["bloco", "numero"],
                name="unique_apartamento_por_bloco",
            ),
            models.CheckConstraint(
                condition=models.Q(area_m2__gt=0),
                name="apartamento_area_positiva",
            ),
            models.CheckConstraint(
                condition=models.Q(taxa_condominio__gte=0),
                name="apartamento_taxa_nao_negativa",
            ),
        ]
        indexes = [
            models.Index(fields=["bloco", "andar"], name="idx_apto_bloco_andar"),
        ]

    def __str__(self):
        return f"Apto {self.numero} ({self.bloco.codigo})"


class Morador(models.Model):
    apartamento = models.ForeignKey(
        Apartamento,
        on_delete=models.PROTECT,
        related_name="moradores",
    )
    nome = models.CharField(max_length=120)
    cpf = models.CharField(max_length=14, unique=True)
    email = models.EmailField(unique=True)
    telefone = models.CharField(max_length=20)
    data_entrada = models.DateField()
    proprietario = models.BooleanField(default=False)

    class Meta:
        ordering = ["nome", "id"]
        indexes = [
            models.Index(
                fields=["apartamento", "proprietario"],
                name="idx_morador_apto_prop",
            ),
        ]

    def __str__(self):
        return f"{self.nome} - {self.apartamento}"


class Sindico(models.Model):
    bloco = models.ForeignKey(
        Bloco,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="sindicos",
    )
    nome = models.CharField(max_length=120)
    cpf = models.CharField(max_length=14, unique=True)
    email = models.EmailField(unique=True)
    telefone = models.CharField(max_length=20)
    inicio_mandato = models.DateField()
    fim_mandato = models.DateField(null=True, blank=True)
    ativo = models.BooleanField(default=True)

    class Meta:
        ordering = ["-ativo", "nome", "id"]

    def __str__(self):
        situacao = "Ativo" if self.ativo else "Inativo"
        return f"{self.nome} ({situacao})"