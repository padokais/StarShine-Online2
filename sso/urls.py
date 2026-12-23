from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("jeu/equipement/", include("equipement.urls")),
    path("jeu/", include("carte.urls")),
    path("", include("comptes.urls")),
]
