from django.contrib import admin

from .models import Partie


@admin.register(Partie)
class PartieAdmin(admin.ModelAdmin):
    list_display = ("__str__", "races", "active", "creee_le")
    readonly_fields = ("graine", "n", "races", "capitales", "creee_le")
