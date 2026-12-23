from django.contrib import admin

from .models import Alerte, AutorisationIP, Connexion, Personnage


@admin.register(Personnage)
class PersonnageAdmin(admin.ModelAdmin):
    list_display = ("nom", "compte", "race", "classe", "cree_le")
    list_filter = ("race", "classe")
    search_fields = ("nom", "compte__username")


@admin.register(Connexion)
class ConnexionAdmin(admin.ModelAdmin):
    list_display = ("compte", "ip", "premiere", "derniere", "visites")
    search_fields = ("compte__username", "ip")
    readonly_fields = ("compte", "ip", "navigateur", "premiere", "derniere", "visites")


@admin.register(AutorisationIP)
class AutorisationIPAdmin(admin.ModelAdmin):
    list_display = ("ip", "accordee_par", "accordee_le")
    filter_horizontal = ("comptes",)
    readonly_fields = ("accordee_par",)

    def save_model(self, request, obj, form, change):
        if not obj.accordee_par:
            obj.accordee_par = request.user
        super().save_model(request, obj, form, change)


@admin.register(Alerte)
class AlerteAdmin(admin.ModelAdmin):
    list_display = ("__str__", "type", "ip", "liste_comptes", "traitee")
    list_filter = ("traitee", "type")
    actions = ["marquer_traitee"]

    @admin.display(description="Comptes")
    def liste_comptes(self, obj):
        return ", ".join(c.username for c in obj.comptes.all())

    @admin.action(description="Marquer comme traitée")
    def marquer_traitee(self, request, queryset):
        queryset.update(traitee=True)


def nombre_alertes_ouvertes():
    return Alerte.objects.filter(traitee=False).count()


# Bandeau d'avertissement sur l'accueil de l'administration.
_index = admin.site.index


def index_avec_alertes(request, extra_context=None):
    extra_context = extra_context or {}
    extra_context["alertes_ouvertes"] = nombre_alertes_ouvertes()
    return _index(request, extra_context)


admin.site.index = index_avec_alertes
admin.site.site_header = "Administration de StarShine-Online2"
