from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from ocorrencias.views import OcorrenciaViewSet, resumo

router = DefaultRouter()
router.register("ocorrencias", OcorrenciaViewSet)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/ocorrencias/resumo/", resumo, name="ocorrencia-resumo"),
    path("api/", include(router.urls)),
]
