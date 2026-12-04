from django.test import TestCase

from .serializers import OcorrenciaSerializer, ResolucaoSerializer


class OcorrenciaSerializerTest(TestCase):
    def dados(self, **extra):
        base = {
            "morador_nome": "Ana", "apartamento": "101A", "andar": 1,
            "tipo": "manutencao", "descricao": "A luz do corredor está apagada.",
        }
        base.update(extra)
        return base

    def test_dados_validos(self):
        serializer = OcorrenciaSerializer(data=self.dados())
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_apartamento_vazio_e_invalido(self):
        for valor in ("", "   "):
            serializer = OcorrenciaSerializer(data=self.dados(apartamento=valor))
            self.assertFalse(serializer.is_valid())
            self.assertIn("apartamento", serializer.errors)

    def test_apartamento_aceita_letra(self):
        serializer = OcorrenciaSerializer(data=self.dados(apartamento="203B"))
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_descricao_com_menos_de_10_caracteres(self):
        serializer = OcorrenciaSerializer(data=self.dados(descricao="123456789"))
        self.assertFalse(serializer.is_valid())
        self.assertIn("descricao", serializer.errors)

    def test_descricao_com_10_caracteres(self):
        serializer = OcorrenciaSerializer(data=self.dados(descricao="1234567890"))
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_tipo_fora_das_opcoes(self):
        serializer = OcorrenciaSerializer(data=self.dados(tipo="elevador"))
        self.assertFalse(serializer.is_valid())
        self.assertIn("tipo", serializer.errors)

    def test_nao_cria_ocorrencia_ja_resolvida(self):
        serializer = OcorrenciaSerializer(data=self.dados(status="resolvida"))
        self.assertFalse(serializer.is_valid())
        self.assertIn("status", serializer.errors)


class ResolucaoSerializerTest(TestCase):
    def test_resposta_obrigatoria(self):
        for corpo in ({}, {"resposta": ""}, {"resposta": "   "}):
            self.assertFalse(ResolucaoSerializer(data=corpo).is_valid())

    def test_resposta_valida(self):
        serializer = ResolucaoSerializer(data={"resposta": "Lâmpada trocada."})
        self.assertTrue(serializer.is_valid())
