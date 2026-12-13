from datetime import date
from decimal import Decimal
from rest_framework.test import APITestCase

from .models import Apartamento, Bloco, Morador, Sindico
from ocorrencias.models import Ocorrencia


class TestCondominioEntidades(APITestCase):
    def setUp(self):
        self.bloco = Bloco.objects.create(
            codigo="BL-A",
            nome="Bloco A - Ipe",
            total_andares=8,
            possui_elevador=True,
        )
        self.apartamento = Apartamento.objects.create(
            bloco=self.bloco,
            numero="101A",
            andar=1,
            area_m2=Decimal("68.50"),
            taxa_condominio=Decimal("450.00"),
            ocupado=True,
        )
        self.morador = Morador.objects.create(
            apartamento=self.apartamento,
            nome="Ana Silva",
            cpf="111.222.333-44",
            email="ana.silva@email.com",
            telefone="98999990001",
            data_entrada=date(2025, 3, 10),
            proprietario=True,
        )
        self.sindico = Sindico.objects.create(
            bloco=self.bloco,
            nome="Carlos Mendes",
            cpf="555.666.777-88",
            email="carlos.sindico@email.com",
            telefone="98988880001",
            inicio_mandato=date(2025, 1, 1),
            ativo=True,
        )

    def test_crud_bloco(self):
        novo = {
            "codigo": "BL-B",
            "nome": "Bloco B - Palmeira",
            "total_andares": 6,
            "possui_elevador": False,
        }
        resp = self.client.post("/api/blocos/", novo)
        self.assertEqual(resp.status_code, 201)
        bloco_id = resp.data["id"]

        self.assertEqual(self.client.get(f"/api/blocos/{bloco_id}/").status_code, 200)
        self.assertEqual(
            self.client.patch(f"/api/blocos/{bloco_id}/", {"total_andares": 7}).status_code,
            200,
        )
        # Bloco sem apartamentos pode ser excluido (204)
        self.assertEqual(self.client.delete(f"/api/blocos/{bloco_id}/").status_code, 204)

    def test_unicidade_e_fk_invalida(self):
        # Codigo duplicado de bloco -> 400
        self.assertEqual(
            self.client.post(
                "/api/blocos/",
                {"codigo": "BL-A", "nome": "Duplicado", "total_andares": 4},
            ).status_code,
            400,
        )
        # Apartamento com bloco inexistente -> 400
        resp_fk = self.client.post(
            "/api/apartamentos/",
            {
                "bloco": 9999,
                "numero": "202A",
                "andar": 2,
                "area_m2": "70.00",
                "taxa_condominio": "500.00",
            },
        )
        self.assertEqual(resp_fk.status_code, 400)
        self.assertIn("bloco", resp_fk.data)

        # Apartamento duplicado no mesmo bloco -> 400
        self.assertEqual(
            self.client.post(
                "/api/apartamentos/",
                {
                    "bloco": self.bloco.id,
                    "numero": "101A",
                    "andar": 1,
                    "area_m2": "68.50",
                    "taxa_condominio": "450.00",
                },
            ).status_code,
            400,
        )

        # Morador com CPF duplicado -> 400
        self.assertEqual(
            self.client.post(
                "/api/moradores/",
                {
                    "apartamento": self.apartamento.id,
                    "nome": "Outro Morador",
                    "cpf": "111.222.333-44",
                    "email": "outro@email.com",
                    "telefone": "98999990009",
                    "data_entrada": "2026-01-10",
                },
            ).status_code,
            400,
        )

    def test_exclusao_protegida_retorna_409(self):
        # Bloco com apartamento vinculado -> 409
        resp_bloco = self.client.delete(f"/api/blocos/{self.bloco.id}/")
        self.assertEqual(resp_bloco.status_code, 409)
        self.assertIn("detail", resp_bloco.data)

        # Apartamento com morador vinculado -> 409
        resp_apto = self.client.delete(f"/api/apartamentos/{self.apartamento.id}/")
        self.assertEqual(resp_apto.status_code, 409)
        self.assertIn("detail", resp_apto.data)

    def test_exclusao_sindico_aplica_set_null_na_ocorrencia(self):
        ocorrencia = Ocorrencia.objects.create(
            morador=self.morador,
            apartamento=self.apartamento,
            sindico=self.sindico,
            tipo="manutencao",
            descricao="Vazamento no registro principal do corredor.",
        )
        resp = self.client.delete(f"/api/sindicos/{self.sindico.id}/")
        self.assertEqual(resp.status_code, 204)
        ocorrencia.refresh_from_db()
        self.assertIsNone(ocorrencia.sindico)