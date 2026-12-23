from django.urls import path

from . import views

app_name = "carte"

urlpatterns = [
    path("", views.jeu, name="jeu"),
    path("aller/<int:indice>/", views.aller, name="aller"),
    path("monde.png", views.planisphere, name="planisphere"),
    path("attaquer/<int:id_monstre>/", views.attaquer, name="attaquer"),
    path("revenir/", views.revenir, name="revenir"),
    path("pas/<str:direction>/", views.pas, name="pas"),
    path("parler/<str:pnj>/", views.parler, name="parler"),
    path("sortir/", views.sortir, name="sortir"),
]
