from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from condominio.views import (
    ApartamentoViewSet,
    BlocoViewSet,
    MoradorViewSet,
    SindicoViewSet,
)
from ocorrencias.views import OcorrenciaViewSet, resumo

router = DefaultRouter()
router.register("blocos", BlocoViewSet)
router.register("apartamentos", ApartamentoViewSet)
router.register("moradores", MoradorViewSet)
router.register("sindicos", SindicoViewSet)
router.register("ocorrencias", OcorrenciaViewSet)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/ocorrencias/resumo/", resumo, name="ocorrencia-resumo"),
    path("api/", include(router.urls)),
]