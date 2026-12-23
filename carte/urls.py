from django.urls import path

from . import views

app_name = "carte"

urlpatterns = [
    path("", views.jeu, name="jeu"),
    path("aller/<int:indice>/", views.aller, name="aller"),
    path("minicarte.png", views.minicarte, name="minicarte"),
    path("monde.png", views.planisphere, name="planisphere"),
]
