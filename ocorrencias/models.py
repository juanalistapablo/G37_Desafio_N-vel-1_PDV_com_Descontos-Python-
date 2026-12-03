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

    morador_nome = models.CharField(max_length=120)
    apartamento = models.CharField(max_length=20)
    andar = models.SmallIntegerField(null=True, blank=True)
    tipo = models.CharField(max_length=16, choices=Tipo.choices)
    descricao = models.TextField()
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.ABERTA)
    data_abertura = models.DateTimeField(auto_now_add=True)
    resposta = models.TextField(blank=True)

    class Meta:
        ordering = ["-data_abertura", "-id"]
        constraints = [
            models.CheckConstraint(
                condition=~models.Q(status="resolvida") | ~models.Q(resposta=""),
                name="resolvida_exige_resposta",
            )
        ]

    def __str__(self):
        return f"{self.apartamento} — {self.get_tipo_display()} ({self.get_status_display()})"
