from django.db import models


# ─── Desafio 01 · Model Category ────────────────────────────────────────────
class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


# ─── Model principal (slide pág. 11) ────────────────────────────────────────
class Task(models.Model):
    PRIORITY_CHOICES = [
        ("LOW",  "Baixa"),
        ("MED",  "Média"),
        ("HIGH", "Alta"),
    ]

    title       = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    priority    = models.CharField(max_length=4, choices=PRIORITY_CHOICES, default="MED")
    is_done     = models.BooleanField(default=False)

    # Desafio 01 — ForeignKey para Category
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="tasks",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title
