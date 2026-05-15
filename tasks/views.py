from datetime import timedelta

from django.utils import timezone
from rest_framework import filters, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Category, Task
from .serializers import CategorySerializer, TaskSerializer


# ─── CategoryViewSet ─────────────────────────────────────────────────────────
class CategoryViewSet(viewsets.ModelViewSet):
    """CRUD completo para categorias."""
    queryset         = Category.objects.all()
    serializer_class = CategorySerializer
    filter_backends  = [filters.SearchFilter, filters.OrderingFilter]
    search_fields    = ["name"]
    ordering_fields  = ["name"]
    ordering         = ["name"]


# ─── TaskViewSet ─────────────────────────────────────────────────────────────
class TaskViewSet(viewsets.ModelViewSet):
    """
    ViewSet que fornece automaticamente as ações:
    list, create, retrieve, update, partial_update, destroy.
    (slide pág. 17)
    """
    queryset         = Task.objects.select_related("category").all().order_by("-created_at")
    serializer_class = TaskSerializer
    filter_backends  = [filters.SearchFilter, filters.OrderingFilter]
    search_fields    = ["title", "description"]   # slide pág. 25
    ordering_fields  = ["created_at", "priority"] # slide pág. 25
    ordering         = ["-created_at"]

    def get_queryset(self):
        """Filtros extras via query params: ?priority= &is_done= &category="""
        qs       = super().get_queryset()
        priority = self.request.query_params.get("priority")
        is_done  = self.request.query_params.get("is_done")
        category = self.request.query_params.get("category")

        if priority:
            qs = qs.filter(priority=priority)
        if is_done is not None:
            qs = qs.filter(is_done=is_done.lower() == "true")
        if category:
            qs = qs.filter(category__id=category)
        return qs

    # ── action do slide (pág. 17) ────────────────────────────────────────
    @action(detail=True, methods=["post"])
    def concluir(self, request, pk=None):
        """POST /api/tasks/{id}/concluir/  →  marca como concluída."""
        task         = self.get_object()
        task.is_done = True
        task.save()
        return Response({"status": "tarefa concluída", "id": task.id})

    # ── Desafio 02 — tarefas atrasadas ───────────────────────────────────
    @action(detail=False, methods=["get"], url_path="atrasadas")
    def atrasadas(self, request):
        """
        GET /api/tasks/atrasadas/
        Retorna tarefas não concluídas criadas há mais de 7 dias.
        """
        limite  = timezone.now() - timedelta(days=7)
        tarefas = Task.objects.filter(
            is_done=False,
            created_at__lt=limite,
        ).select_related("category")

        serializer = self.get_serializer(tarefas, many=True)
        return Response({"count": tarefas.count(), "results": serializer.data})
