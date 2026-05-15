from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView   # ← adicionar

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/",   include("tasks.urls")),
    path("",       RedirectView.as_view(url="/api/")),  # ← adicionar
]