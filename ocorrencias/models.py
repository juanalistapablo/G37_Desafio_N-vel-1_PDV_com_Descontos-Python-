from django.db import models


class Ocorrencia(models.Model):
    class Tipo(models.TextChoices):
        BARULHO = "barulho", "Barulho"
        MANUTENCAO = "manutencao", "Manutenção"
        SEGURANCA = "seguranca", "Segurança"
        OUTRO = "outro", "Outro"

    class Status(models.TextChoices):
        ABERTA = "aberta", "Aberta"
        EM_ANALISE = "em_analise", "Em análise"
        RESOLVIDA = "resolvida", "Resolvida"

    morador = models.ForeignKey(
        "condominio.Morador",
        on_delete=models.PROTECT,
        related_name="ocorrencias",
    )
    apartamento = models.ForeignKey(
        "condominio.Apartamento",
        on_delete=models.PROTECT,
        related_name="ocorrencias",
    )
    sindico = models.ForeignKey(
        "condominio.Sindico",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="ocorrencias",
    )
    tipo = models.CharField(max_length=16, choices=Tipo.choices)
    descricao = models.TextField()
    status = models.CharField(
        max_length=16,
        choices=Status.choices,
        default=Status.ABERTA,
    )
    data_abertura = models.DateTimeField(auto_now_add=True)
    resposta = models.TextField(blank=True)

    class Meta:
        ordering = ["-data_abertura", "id"]
        indexes = [
            models.Index(
                fields=["status", "tipo"],
                name="idx_ocorrencia_status_tipo",
            ),
        ]
        constraints = [
            models.CheckConstraint(
                condition=~models.Q(status="resolvida") | ~models.Q(resposta=""),
                name="resolvida_exige_resposta",
            ),
        ]

    def __str__(self):
        return f"{self.apartamento} - {self.get_tipo_display()} ({self.get_status_display()})"