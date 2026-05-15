from datetime import timedelta
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase
from .models import Category, Task


class CategoryAPITest(APITestCase):
    def test_criar_e_listar_categoria(self):
        r = self.client.post("/api/categories/", {"name": "Trabalho"}, format="json")
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)
        self.assertEqual(r.data["name"], "Trabalho")

        r = self.client.get("/api/categories/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)


class TaskAPITest(APITestCase):
    def setUp(self):
        self.cat = Category.objects.create(name="Trabalho")

    # ── CRUD básico (slide) ──────────────────────────────────────────────
    def test_listar_tasks(self):
        Task.objects.create(title="Task 1")
        r = self.client.get("/api/tasks/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)

    def test_criar_task(self):
        payload = {"title": "Estudar DRF", "priority": "MED", "category": self.cat.id}
        r = self.client.post("/api/tasks/", payload, format="json")
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)

    def test_detalhar_task(self):
        t = Task.objects.create(title="Ver detalhe")
        r = self.client.get(f"/api/tasks/{t.id}/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)

    def test_put_task(self):
        t = Task.objects.create(title="Original")
        payload = {"title": "Atualizado", "priority": "LOW", "is_done": False}
        r = self.client.put(f"/api/tasks/{t.id}/", payload, format="json")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(r.data["title"], "Atualizado")

    def test_patch_task(self):
        t = Task.objects.create(title="Patch me")
        r = self.client.patch(f"/api/tasks/{t.id}/", {"is_done": True}, format="json")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertTrue(r.data["is_done"])

    def test_delete_task(self):
        t = Task.objects.create(title="Deletar")
        r = self.client.delete(f"/api/tasks/{t.id}/")
        self.assertEqual(r.status_code, status.HTTP_204_NO_CONTENT)

    def test_concluir_action(self):
        t = Task.objects.create(title="Concluir")
        r = self.client.post(f"/api/tasks/{t.id}/concluir/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertIn("tarefa concluída", r.data["status"])

    # ── Slide pág. 26 — validações ───────────────────────────────────────
    def test_titulo_curto_retorna_400(self):
        r = self.client.post("/api/tasks/", {"title": "ab"}, format="json")
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)

    def test_high_is_done_retorna_400(self):
        payload = {"title": "Alta concluída", "priority": "HIGH", "is_done": True}
        r = self.client.post("/api/tasks/", payload, format="json")
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)

    # ── Desafio 01 — category_name legível ──────────────────────────────
    def test_category_name_no_response(self):
        t = Task.objects.create(title="Com cat", category=self.cat)
        r = self.client.get(f"/api/tasks/{t.id}/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(r.data["category_name"], "Trabalho")

    # ── Desafio 02 — tarefas atrasadas ───────────────────────────────────
    def test_atrasadas(self):
        # velha, não concluída → deve aparecer
        t_old = Task.objects.create(title="Atrasada")
        Task.objects.filter(pk=t_old.pk).update(
            created_at=timezone.now() - timedelta(days=10)
        )
        # recente → NÃO deve aparecer
        Task.objects.create(title="Recente")
        # velha, concluída → NÃO deve aparecer
        t_done = Task.objects.create(title="Feita", is_done=True)
        Task.objects.filter(pk=t_done.pk).update(
            created_at=timezone.now() - timedelta(days=10)
        )
        r = self.client.get("/api/tasks/atrasadas/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(r.data["count"], 1)
        self.assertEqual(r.data["results"][0]["title"], "Atrasada")

    # ── Desafio 03 — limite de 3 tarefas HIGH ────────────────────────────
    def test_limite_tres_tarefas_high(self):
        for i in range(3):
            Task.objects.create(title=f"Alta {i}", priority="HIGH", is_done=False)
        r = self.client.post(
            "/api/tasks/", {"title": "Mais uma", "priority": "HIGH"}, format="json"
        )
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)

    def test_high_concluidas_nao_contam(self):
        for i in range(3):
            Task.objects.create(title=f"Alta {i}", priority="HIGH", is_done=True)
        r = self.client.post(
            "/api/tasks/", {"title": "Nova alta", "priority": "HIGH"}, format="json"
        )
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)

    # ── Slide pág. 25 — filtros e busca ──────────────────────────────────
    def test_filtrar_por_priority(self):
        Task.objects.create(title="Baixa", priority="LOW")
        Task.objects.create(title="Alta",  priority="HIGH")
        r = self.client.get("/api/tasks/?priority=LOW")
        results = r.data["results"]
        self.assertTrue(all(t["priority"] == "LOW" for t in results))

    def test_busca_por_titulo(self):
        Task.objects.create(title="Estudar Python")
        Task.objects.create(title="Fazer compras")
        r = self.client.get("/api/tasks/?search=Python")
        self.assertEqual(r.data["results"][0]["title"], "Estudar Python")
