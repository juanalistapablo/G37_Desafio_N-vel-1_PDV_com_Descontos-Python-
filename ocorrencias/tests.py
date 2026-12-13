from datetime import date
from decimal import Decimal

from django.contrib import admin
from django.test import SimpleTestCase
from rest_framework.test import APITestCase

from condominio.models import Apartamento, Bloco, Morador, Sindico
from .models import Ocorrencia


class OcorrenciaAdminTest(SimpleTestCase):
    def test_ocorrencia_registrada_no_admin(self):
        self.assertIn(Ocorrencia, admin.site._registry)


class TestOcorrencias(APITestCase):
    lista = "/api/ocorrencias/"

    def setUp(self):
        self.bloco = Bloco.objects.create(
            codigo="A",
            nome="Bloco Aurora",
            total_andares=12,
            possui_elevador=True,
        )
        self.apartamento = Apartamento.objects.create(
            bloco=self.bloco,
            numero="101",
            andar=1,
            area_m2=Decimal("65.50"),
            taxa_condominio=Decimal("450.00"),
            ocupado=True,
        )
        self.morador = Morador.objects.create(
            apartamento=self.apartamento,
            nome="Ana Souza",
            cpf="111.222.333-44",
            email="ana.souza@example.com",
            telefone="11999990001",
            data_entrada=date(2025, 1, 10),
            proprietario=True,
        )
        self.sindico = Sindico.objects.create(
            bloco=self.bloco,
            nome="Carlos Sindico",
            cpf="555.666.777-88",
            email="sindico@example.com",
            telefone="11999990002",
            inicio_mandato=date(2025, 1, 1),
            ativo=True,
        )

        self.dados = {
            "morador": self.morador.pk,
            "apartamento": self.apartamento.pk,
            "sindico": self.sindico.pk,
            "tipo": "manutencao",
            "descricao": "A luz do corredor esta apagada.",
        }
        self.registro = Ocorrencia.objects.create(
            morador=self.morador,
            apartamento=self.apartamento,
            sindico=self.sindico,
            tipo="manutencao",
            descricao="A luz do corredor esta apagada.",
        )
        self.detalhe = f"{self.lista}{self.registro.pk}/"

    def test_crud_e_fk(self):
        resposta_post = self.client.post(self.lista, self.dados, format="json")
        self.assertEqual(resposta_post.status_code, 201)
        self.assertEqual(resposta_post.data["apartamento"], self.apartamento.pk)
        self.assertEqual(resposta_post.data["morador"], self.morador.pk)

        self.assertEqual(self.client.get(self.lista).data["count"], 2)
        self.assertEqual(self.client.get(self.detalhe).status_code, 200)
        self.assertEqual(
            self.client.put(self.detalhe, {"tipo": "outro"}, format="json").status_code,
            400,
        )
        self.assertEqual(
            self.client.put(self.detalhe, self.dados, format="json").status_code,
            200,
        )

        retorno = self.client.patch(
            self.detalhe, {"status": "em_analise"}, format="json"
        )
        self.assertEqual(retorno.status_code, 200)
        self.assertEqual(retorno.data["apartamento"], self.apartamento.pk)
        self.assertEqual(retorno.data["apartamento_numero"], "101")

        self.assertEqual(self.client.delete(self.detalhe).status_code, 204)
        self.assertEqual(self.client.get(self.detalhe).status_code, 404)

    def test_fk_inexistente_retorna_400(self):
        payload_invalido = {
            **self.dados,
            "apartamento": 99999,
        }
        resposta = self.client.post(self.lista, payload_invalido, format="json")
        self.assertEqual(resposta.status_code, 400)
        self.assertIn("apartamento", resposta.data)

    def test_campos_invalidos(self):
        for alteracao in (
            {"apartamento": 99999},
            {"descricao": "123456789"},
            {"tipo": "elevador"},
            {"status": "resolvida"},
        ):
            with self.subTest(alteracao=alteracao):
                self.assertEqual(
                    self.client.patch(self.detalhe, alteracao, format="json").status_code,
                    400,
                )

    def test_resolver(self):
        url = self.detalhe + "resolver/"
        for corpo in ({}, {"resposta": "  "}):
            self.assertEqual(
                self.client.post(url, corpo, format="json").status_code, 400
            )
        self.registro.refresh_from_db()
        self.assertEqual(self.registro.status, "aberta")

        resposta = self.client.post(
            url, {"resposta": "Lampada trocada."}, format="json"
        )
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.data["status"], "resolvida")
        self.registro.refresh_from_db()
        self.assertEqual(self.registro.resposta, "Lampada trocada.")

        self.assertEqual(
            self.client.post(url, {"resposta": "Outra."}, format="json").status_code,
            409,
        )

    def test_filtros_relacionamento_busca_ordenacao_e_paginacao(self):
        bloco_b = Bloco.objects.create(
            codigo="B",
            nome="Bloco Brisa",
            total_andares=15,
            possui_elevador=True,
        )
        for idx in range(2, 13):
            apto = Apartamento.objects.create(
                bloco=bloco_b,
                numero=f"{idx}01",
                andar=idx,
                area_m2=Decimal("70.00"),
                taxa_condominio=Decimal("500.00"),
                ocupado=True,
            )
            morador_extra = Morador.objects.create(
                apartamento=apto,
                nome=f"Morador {idx}",
                cpf=f"900.000.000-{idx:02d}",
                email=f"morador{idx}@example.com",
                telefone=f"119888800{idx:02d}",
                data_entrada=date(2025, 2, 1),
                proprietario=False,
            )
            Ocorrencia.objects.create(
                morador=morador_extra,
                apartamento=apto,
                sindico=self.sindico,
                tipo="outro",
                descricao="Ocorrencia de teste para paginacao e filtro.",
            )

        for filtros, total in [
            ({"tipo": "outro"}, 11),
            ({"status": "resolvida"}, 0),
            ({"tipo": "manutencao", "status": "aberta"}, 1),
            ({"apartamento": self.apartamento.pk}, 1),
            ({"bloco": bloco_b.pk}, 11),
            ({"search": "inexistente"}, 0),
        ]:
            self.assertEqual(
                self.client.get(self.lista, filtros).data["count"], total
            )

        pagina = self.client.get(self.lista, {"ordering": "-apartamento__andar"}).data
        self.assertEqual(pagina["results"][0]["apartamento_andar"], 12)
        self.assertEqual(len(pagina["results"]), 10)
        self.assertEqual(
            len(self.client.get(self.lista, {"page": 2}).data["results"]), 2
        )

    def test_excluir_registro_em_uso_protect_retorna_409(self):
        # Apagar o registro de ocorrencia libera o apartamento e o morador
        self.assertEqual(self.client.delete(self.detalhe).status_code, 204)

        # Cria uma nova ocorrencia vinculada ao apartamento e ao morador
        self.client.post(self.lista, self.dados, format="json")

        # Tentar apagar apartamento ou morador em uso deve retornar 409 (ou tratar ProtectedError)
        resp_apto = self.client.delete(f"/api/apartamentos/{self.apartamento.pk}/")
        self.assertIn(resp_apto.status_code, (400, 409))

    def test_resumo_e_verbo_invalido(self):
        url = self.lista + "resumo/"
        resumo_resp = self.client.get(url).data
        self.assertEqual(resumo_resp["total"], 1)
        self.assertEqual(
            resumo_resp["por_status"],
            {"aberta": 1, "em_analise": 0, "resolvida": 0},
        )
        self.assertEqual(self.client.post(url, {}, format="json").status_code, 405)