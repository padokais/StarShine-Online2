from django.urls import path

from . import views

app_name = "equipement"

urlpatterns = [
    path("", views.page, name="page"),
    path("acheter/<str:genre>/<int:id_modele>/", views.acheter, name="acheter"),
    path("vendre/<int:id_objet>/", views.vendre, name="vendre"),
    path("equiper/<int:id_objet>/", views.equiper, name="equiper"),
    path("desequiper/<int:id_objet>/", views.desequiper, name="desequiper"),
]
