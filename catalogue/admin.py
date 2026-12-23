from django.contrib import admin

from .models import Arme, Armure, Batiment, Classe, ClasseDon, ClassePlafond, ClasseRequis, Monstre


@admin.register(Monstre)
class MonstreAdmin(admin.ModelAdmin):
    list_display = ("nom", "lib", "id", "niveau", "type", "hp", "xp", "star", "dressage")
    list_filter = ("type", "niveau")
    search_fields = ("nom", "lib")


class RequisInline(admin.TabularInline):
    model = ClasseRequis
    extra = 0


class PlafondInline(admin.TabularInline):
    model = ClassePlafond
    extra = 0


class DonInline(admin.TabularInline):
    model = ClasseDon
    extra = 0


@admin.register(Classe)
class ClasseAdmin(admin.ModelAdmin):
    list_display = ("nom", "rang", "type", "precedente")
    list_filter = ("rang", "type")
    inlines = [RequisInline, PlafondInline, DonInline]


@admin.register(Batiment)
class BatimentAdmin(admin.ModelAdmin):
    list_display = ("nom", "type", "hp", "pp", "pm", "cout", "point_victoire")
    list_filter = ("type",)
    search_fields = ("nom",)


@admin.register(Arme)
class ArmeAdmin(admin.ModelAdmin):
    list_display = ("nom", "type", "degat", "coefficient", "mains", "prix", "niveau_boutique")
    list_filter = ("type", "niveau_boutique")
    search_fields = ("nom",)


@admin.register(Armure)
class ArmureAdmin(admin.ModelAdmin):
    list_display = ("nom", "type", "pp", "pm", "force", "niveau", "prix", "niveau_boutique")
    list_filter = ("type", "niveau_boutique")
    search_fields = ("nom",)
