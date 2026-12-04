from django.contrib import admin
from django.test import SimpleTestCase
from .models import Ocorrencia


class OcorrenciaAdminTest(SimpleTestCase):
    def test_ocorrencia_registrada_no_admin(self):
        self.assertIn(Ocorrencia, admin.site._registry)

    def test_instancia_ocorrencia_status_padrao(self):
        ocorrencia = Ocorrencia(
            morador_nome="Mariana Silva",
            apartamento="204",
            tipo=Ocorrencia.Tipo.BARULHO,
            descricao="Som alto no corredor após as 22h.",
        )
        self.assertEqual(ocorrencia.status, Ocorrencia.Status.ABERTA)
        self.assertEqual(ocorrencia.apartamento, "204")

    def test_str_ocorrencia_retorna_texto_legivel(self):
        ocorrencia = Ocorrencia(
            morador_nome="Carlos Lima",
            apartamento="101",
            tipo=Ocorrencia.Tipo.BARULHO,
            descricao="Barulho na área comum.",
        )
        self.assertTrue(len(str(ocorrencia)) > 0)