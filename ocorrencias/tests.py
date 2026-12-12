from rest_framework.test import APITestCase

from .models import Ocorrencia


class TestOcorrencias(APITestCase):
    lista = "/api/ocorrencias/"

    def setUp(self):
        self.dados = {
            "morador_nome": "Ana", "apartamento": "101A", "andar": 1,
            "tipo": "manutencao", "descricao": "A luz do corredor está apagada.",
        }
        self.registro = Ocorrencia.objects.create(**self.dados)
        self.detalhe = f"{self.lista}{self.registro.pk}/"

    def test_crud(self):
        self.assertEqual(self.client.post(self.lista, self.dados).status_code, 201)
        self.assertEqual(self.client.get(self.lista).data["count"], 2)
        self.assertEqual(self.client.get(self.detalhe).status_code, 200)
        self.assertEqual(self.client.put(self.detalhe, {"tipo": "outro"}).status_code, 400)
        self.assertEqual(self.client.put(self.detalhe, self.dados).status_code, 200)
        retorno = self.client.patch(self.detalhe, {"status": "em_analise"})
        self.assertEqual(retorno.status_code, 200)
        self.assertEqual(retorno.data["apartamento"], "101A")
        self.assertEqual(self.client.delete(self.detalhe).status_code, 204)
        self.assertEqual(self.client.get(self.detalhe).status_code, 404)

    def test_campos_invalidos(self):
        for alteracao in ({"apartamento": "  "}, {"descricao": "123456789"},
                          {"tipo": "elevador"}, {"status": "resolvida"}):
            with self.subTest(alteracao=alteracao):
                self.assertEqual(self.client.patch(self.detalhe, alteracao).status_code, 400)

    def test_resolver(self):
        url = self.detalhe + "resolver/"
        for corpo in ({}, {"resposta": "  "}):
            self.assertEqual(self.client.post(url, corpo).status_code, 400)
        self.registro.refresh_from_db()
        self.assertEqual(self.registro.status, "aberta")
        resposta = self.client.post(url, {"resposta": "Lâmpada trocada."})
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.data["status"], "resolvida")
        self.registro.refresh_from_db()
        self.assertEqual(self.registro.resposta, "Lâmpada trocada.")
        self.assertEqual(self.client.post(url, {"resposta": "Outra."}).status_code, 409)

    def test_filtros_busca_ordenacao_e_paginacao(self):
        for andar in range(2, 13):
            Ocorrencia.objects.create(**{**self.dados, "andar": andar, "tipo": "outro"})
        for filtros, total in [({"tipo": "outro"}, 11), ({"status": "resolvida"}, 0),
                               ({"tipo": "manutencao", "status": "aberta"}, 1),
                               ({"search": "inexistente"}, 0)]:
            self.assertEqual(self.client.get(self.lista, filtros).data["count"], total)
        pagina = self.client.get(self.lista, {"ordering": "-andar"}).data
        self.assertEqual(pagina["results"][0]["andar"], 12)
        self.assertEqual(len(pagina["results"]), 10)
        self.assertEqual(len(self.client.get(self.lista, {"page": 2}).data["results"]), 2)

    def test_resumo_e_verbo_invalido(self):
        url = self.lista + "resumo/"
        self.assertEqual(self.client.get(url).data, {
            "total": 1, "por_status": {"aberta": 1, "em_analise": 0, "resolvida": 0}
        })
        self.assertEqual(self.client.post(url, {}).status_code, 405)
