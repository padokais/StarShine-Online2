from django.urls import path

from . import views

app_name = "carte"

urlpatterns = [
    path("", views.jeu, name="jeu"),
    path("aller/<int:indice>/", views.aller, name="aller"),
]
