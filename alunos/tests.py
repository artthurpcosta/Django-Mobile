import json
from decimal import Decimal

from django.test import Client, TestCase
from django.urls import reverse

from .models import Aluno


class AlunosApiTests(TestCase):
    def setUp(self):
        self.url = reverse("alunos_api")

    def postar(self, dados, **extra):
        corpo = dados if isinstance(dados, str) else json.dumps(dados)
        return self.client.post(
            self.url, corpo, content_type="application/json", **extra
        )

    def test_pagina_inicial_tem_formulario_e_token_csrf(self):
        resposta = self.client.get(reverse("index"))
        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, 'id="formulario"')
        self.assertContains(resposta, "csrfmiddlewaretoken")

    def test_lista_vazia(self):
        resposta = self.client.get(self.url)
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json(), [])

    def test_lista_mais_recentes_primeiro(self):
        Aluno.objects.create(nome="Ana", turma="1º A", nota=Decimal("7"))
        Aluno.objects.create(nome="Bruno", turma="1º B", nota=Decimal("8.5"))
        nomes = [a["nome"] for a in self.client.get(self.url).json()]
        self.assertEqual(nomes, ["Bruno", "Ana"])

    def test_cadastra_aluno(self):
        resposta = self.postar({"nome": "Ana", "turma": "1º A", "nota": "9.5"})
        self.assertEqual(resposta.status_code, 201)
        aluno = Aluno.objects.get(pk=resposta.json()["id"])
        self.assertEqual(aluno.nome, "Ana")
        self.assertEqual(aluno.nota, Decimal("9.50"))

    def test_recusa_nota_acima_de_10(self):
        resposta = self.postar({"nome": "Ana", "turma": "1º A", "nota": "11"})
        self.assertEqual(resposta.status_code, 400)
        self.assertIn("erro", resposta.json())
        self.assertFalse(Aluno.objects.exists())

    def test_recusa_nota_negativa(self):
        resposta = self.postar({"nome": "Ana", "turma": "1º A", "nota": "-1"})
        self.assertEqual(resposta.status_code, 400)

    def test_recusa_campos_obrigatorios_vazios(self):
        resposta = self.postar({"nome": "", "turma": "", "nota": ""})
        self.assertEqual(resposta.status_code, 400)
        self.assertFalse(Aluno.objects.exists())

    def test_recusa_json_invalido(self):
        resposta = self.postar("isso não é json")
        self.assertEqual(resposta.status_code, 400)
        self.assertEqual(resposta.json()["erro"], "Envie um JSON válido.")

    def test_recusa_json_que_nao_e_objeto(self):
        resposta = self.postar([1, 2, 3])
        self.assertEqual(resposta.status_code, 400)
        self.assertEqual(resposta.json()["erro"], "Envie um objeto JSON.")

    def test_recusa_metodo_nao_permitido(self):
        resposta = self.client.put(self.url)
        self.assertEqual(resposta.status_code, 405)

    def test_post_sem_token_csrf_e_bloqueado(self):
        cliente = Client(enforce_csrf_checks=True)
        resposta = cliente.post(
            self.url,
            json.dumps({"nome": "Ana", "turma": "1º A", "nota": "9"}),
            content_type="application/json",
        )
        self.assertEqual(resposta.status_code, 403)


class ExcluirApiTests(TestCase):
    def test_exclui_aluno(self):
        aluno = Aluno.objects.create(nome="Ana", turma="1º A", nota=Decimal("7"))
        resposta = self.client.delete(reverse("excluir_api", args=[aluno.pk]))
        self.assertEqual(resposta.status_code, 200)
        self.assertFalse(Aluno.objects.filter(pk=aluno.pk).exists())

    def test_aluno_inexistente_retorna_404(self):
        resposta = self.client.delete(reverse("excluir_api", args=[999]))
        self.assertEqual(resposta.status_code, 404)
        self.assertEqual(resposta.json()["erro"], "Aluno não encontrado.")

    def test_get_nao_exclui(self):
        aluno = Aluno.objects.create(nome="Ana", turma="1º A", nota=Decimal("7"))
        resposta = self.client.get(reverse("excluir_api", args=[aluno.pk]))
        self.assertEqual(resposta.status_code, 405)
        self.assertTrue(Aluno.objects.filter(pk=aluno.pk).exists())


class AdminTests(TestCase):
    def test_aluno_aparece_no_admin(self):
        from django.contrib.auth.models import User

        admin = User.objects.create_superuser("admin", "", "senha-de-teste")
        self.client.force_login(admin)
        Aluno.objects.create(nome="Ana", turma="1º A", nota=Decimal("7"))
        resposta = self.client.get(reverse("admin:alunos_aluno_changelist"))
        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "Ana")
