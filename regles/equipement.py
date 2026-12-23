"""Porter des armes et des armures (ch. 2.3, règles d'origine de 2016)."""

PLACES_SAC = 20
ENCOMBREMENT_MAX = 200
NIVEAU_BOUTIQUES_DEPART = 1  # forgeron et armurerie de niveau 1 au début de la partie
TYPES_MELEE = ("epee", "hache", "dague")

EMPLACEMENTS = [
    ("main_droite", "Main droite"), ("main_gauche", "Main gauche"), ("tete", "Tête"), ("torse", "Torse"),
    ("main", "Mains"), ("ceinture", "Ceinture"), ("jambe", "Jambes"), ("chaussure", "Pieds"),
    ("dos", "Dos"), ("cou", "Cou"), ("doigt", "Doigt"),
]


def coefficient(type_arme, force, dexterite, puissance, melee, distance, blocage, incantation):
    """Coefficient du personnage pour un type d'arme."""
    if type_arme in TYPES_MELEE:
        return force * melee
    if type_arme == "arc":
        return round((force + dexterite) / 2) * distance
    if type_arme == "bouclier":
        return round((force + dexterite) / 2) * blocage
    if type_arme == "baton":
        return puissance * incantation
    return 0


def competence_de_toucher(type_arme):
    """Compétence qui sert à toucher avec l'arme (ch. 2.3)."""
    return {"arc": "distance", "baton": "incantation"}.get(type_arme, "melee")


def emplacements_arme(mains):
    """Une arme à deux mains occupe les deux ; sinon la main indiquée (la droite par défaut)."""
    return mains.split(";") if ";" in mains else [mains or "main_droite"]
