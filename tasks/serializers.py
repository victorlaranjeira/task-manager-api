from rest_framework import serializers
from .models import Category, Task


# ─── Serializer de Category ──────────────────────────────────────────────────
class CategorySerializer(serializers.ModelSerializer):
    task_count = serializers.SerializerMethodField()

    class Meta:
        model  = Category
        fields = ["id", "name", "task_count"]

    def get_task_count(self, obj):
        return obj.tasks.count()


# ─── Serializer de Task ──────────────────────────────────────────────────────
class TaskSerializer(serializers.ModelSerializer):

    # Desafio 01 — mostra o nome da categoria, não só o id
    category_name = serializers.CharField(source="category.name", read_only=True)

    class Meta:
        model  = Task
        fields = [
            "id",
            "title",
            "description",
            "priority",
            "is_done",
            "category",       # id (write)
            "category_name",  # nome legível (read)
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    # ── Validação de campo único (slide pág. 26) ──────────────────────────
    def validate_title(self, value):
        if len(value) < 3:
            raise serializers.ValidationError(
                "O título deve ter ao menos 3 caracteres."
            )
        return value

    # ── Validação cruzada (slide pág. 26) ────────────────────────────────
    def validate(self, data):
        # Regra do slide: HIGH + is_done=True ao mesmo tempo é inválido
        if data.get("priority") == "HIGH" and data.get("is_done"):
            raise serializers.ValidationError(
                "Tarefa de alta prioridade não pode já vir como concluída."
            )

        # ── Desafio 03 — limite de 3 tarefas HIGH não concluídas ─────────
        if data.get("priority") == "HIGH":
            qs = Task.objects.filter(priority="HIGH", is_done=False)
            if self.instance:          # em update, exclui a própria tarefa
                qs = qs.exclude(pk=self.instance.pk)
            if qs.count() >= 3:
                raise serializers.ValidationError(
                    {
                        "priority": (
                            "Não é possível criar uma tarefa de prioridade HIGH: "
                            "já existem 3 ou mais tarefas de alta prioridade não concluídas."
                        )
                    }
                )

        return data
