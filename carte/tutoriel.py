"""Le tutoriel, première partie : le terrain d'entraînement.

Chaque race a son camp, avec un instructeur, un soigneur et ses petites bêtes
d'entraînement. Le joueur avance d'étape en étape en parlant aux PNJ, en se
déplaçant et en combattant. La seconde partie se fera en ville, en allant parler
aux PNJ un par un (à venir avec la ville explorable, ch. 13.1).

Les textes de l'époque sont perdus (table `texte_tutoriel` absente du dump) : ils
sont réécrits ici, à relire par l'utilisateur.
"""

from dataclasses import dataclass

FINI = 100  # tutoriel terminé (ou passé)
BETES_A_VAINCRE = 3
BETES_SUR_LE_TERRAIN = 7


@dataclass(frozen=True)
class Camp:
    nom: str
    a_lieu: str  # « à la Crypte des Novices », « au Camp de la Garde »…
    instructeur: str
    titre_instructeur: str
    image_instructeur: str
    soigneur: str
    titre_soigneur: str
    image_soigneur: str
    betes: tuple[str, ...]  # identifiants de PETITES_BETES


CAMPS = {
    "barbare": Camp("Camp des Glaces-Hurlantes", "au Camp des Glaces-Hurlantes",
                    "Hrolf Brise-Glace", "chasseur", "chasseur_barbare",
                    "Ingrid", "chamane", "shaman_barbare", ("lemming", "mouche_glaces")),
    "elfebois": Camp("Clairière des Premiers Pas", "à la Clairière des Premiers Pas",
                     "Thalion", "maître des lames", "prof_combat_edb",
                     "Ilyëa", "gardienne des sources", "prof_magie_edb", ("scarabee", "araignee_feuilles")),
    "elfehaut": Camp("Jardins de l'Académie", "aux Jardins de l'Académie",
                     "Aerendil", "maître des archives", "bilbiothecaire_elfehaut",
                     "Galathil", "alchimiste", "humain_alchimiste", ("souris_greniers", "mouche")),
    "humain": Camp("Camp de la Garde", "au Camp de la Garde",
                   "le sergent Aldric", "instructeur", "instructeur_humain",
                   "le frère Mathis", "apothicaire", "humain_alchimiste", ("mulot", "mouche")),
    "humainnoir": Camp("Cour des Recrues", "à la Cour des Recrues",
                       "Vesper", "mage de combat", "mage_combat_corrompu",
                       "Morwen la Sombre", "guérisseuse", "humainnoir_mage", ("rat_egout", "araignee")),
    "mortvivant": Camp("Cimetière d'entraînement", "au Cimetière d'entraînement",
                       "Malek le Décharné", "maître d'armes", "dresseur_mortvivant",
                       "Sire Grimm", "nécromant", "necromant", ("asticot", "mouche_charogne")),
    "nain": Camp("Galerie des Apprentis", "à la Galerie des Apprentis",
                 "Durgan Barbe-de-Fer", "instructeur", "instructeur_nain",
                 "Brunhilde Main-de-Rune", "guérisseuse", "mage_nain", ("rat_mines", "ver_de_terre")),
    "orc": Camp("Fosse aux Morveux", "à la Fosse aux Morveux",
                "Grukk le Balafré", "instructeur", "instructeur_orc",
                "Zogha", "chamane", "shaman_orc", ("ver_de_terre", "mouche")),
    "scavenger": Camp("Oasis des Novices", "à l'Oasis des Novices",
                      "Saïd des Dunes", "maître d'armes", "dresseur_scavenger",
                      "Nahla", "bâtisseuse et guérisseuse", "archi_scavenger", ("scorpion_dunes", "mouche_sables")),
    "troll": Camp("Mare aux Bosses", "à la Mare aux Bosses",
                  "Mok'tar le Cogneur", "instructeur", "instructeur_troll",
                  "Vazha", "chamane", "shaman_troll", ("limace", "araignee")),
    "vampire": Camp("Crypte des Novices", "à la Crypte des Novices",
                    "le comte Lazlo", "maître d'armes", "maitre_arme_vampire",
                    "Dame Séréna", "guérisseuse", "mage_vampire", ("chauve_souris", "araignee")),
}

# Petites bêtes d'entraînement : niveau 0, quelques PV, presque pas de défense.
# (nom, image, PV, mêlée, esquive, force, dextérité, XP)
PETITES_BETES = {
    "lemming": ("Lemming des neiges", "souris", 14, 2, 2, 3, 4, 15),
    "mouche_glaces": ("Mouche des glaces", "nuee_de_moustiques", 10, 1, 3, 2, 6, 12),
    "scarabee": ("Scarabée des sous-bois", "scarabee_geant", 18, 2, 1, 3, 3, 15),
    "araignee_feuilles": ("Araignée des feuilles", "araignee", 12, 2, 2, 3, 5, 14),
    "souris_greniers": ("Souris des greniers", "souris", 12, 1, 2, 2, 5, 12),
    "mouche": ("Mouche", "nuee_de_moustiques", 10, 1, 3, 2, 6, 12),
    "mulot": ("Mulot", "souris", 14, 2, 2, 3, 4, 15),
    "rat_egout": ("Rat d'égout", "souris", 16, 2, 2, 3, 4, 15),
    "araignee": ("Araignée", "araignee", 12, 2, 2, 3, 5, 14),
    "asticot": ("Asticot", "ver_sable", 16, 1, 1, 2, 2, 12),
    "mouche_charogne": ("Mouche à charogne", "nuee_de_moustiques", 10, 1, 3, 2, 6, 12),
    "rat_mines": ("Rat des mines", "souris", 16, 2, 2, 3, 4, 15),
    "ver_de_terre": ("Ver de terre", "ver_sable", 14, 1, 1, 2, 2, 12),
    "scorpion_dunes": ("Petit scorpion des dunes", "petit_scorpion", 12, 2, 2, 3, 5, 15),
    "mouche_sables": ("Mouche des sables", "nuee_de_moustiques", 10, 1, 3, 2, 6, 12),
    "limace": ("Limace", "ver_sable", 18, 1, 1, 2, 1, 12),
    "chauve_souris": ("Chauve-souris", "chauve_souris", 12, 2, 3, 2, 6, 15),
}


PLURIELS = {
    "lemming": "lemmings des neiges", "mouche_glaces": "mouches des glaces", "scarabee": "scarabées des sous-bois",
    "araignee_feuilles": "araignées des feuilles", "souris_greniers": "souris des greniers", "mouche": "mouches",
    "mulot": "mulots", "rat_egout": "rats d'égout", "araignee": "araignées", "asticot": "asticots",
    "mouche_charogne": "mouches à charogne", "rat_mines": "rats des mines", "ver_de_terre": "vers de terre",
    "scorpion_dunes": "petits scorpions des dunes", "mouche_sables": "mouches des sables", "limace": "limaces",
    "chauve_souris": "chauves-souris",
}


def a_nom(nom):
    """« à » devant un nom : « au comte Lazlo », « à Dame Séréna »."""
    if nom.startswith("le "):
        return "au " + nom[3:]
    if nom.startswith("les "):
        return "aux " + nom[4:]
    return "à " + nom


def majuscule(texte):
    return texte[:1].upper() + texte[1:]


def assurer_petites_betes():
    """Ajoute les petites bêtes au catalogue des monstres (identifiants à partir de 1001)."""
    from catalogue.models import Monstre

    betes = {}
    for k, (code, (nom, image, pv, melee, esquive, force, dex, xp)) in enumerate(sorted(PETITES_BETES.items())):
        betes[code], _ = Monstre.objects.update_or_create(
            id=1001 + k,
            defaults=dict(
                lib=f"tuto_{code}", nom=nom, type="bete", niveau=0, hp=pv, pp=0, pm=0, force=force,
                dexterite=dex, puissance=1, volonte=1, energie=1, melee=melee, esquive=esquive,
                incantation=0, blocage=0, sort_vie=0, sort_mort=0, sort_element=0, xp=xp, star=1,
                apparition=0, dressage=999999, description="Une petite bête du terrain d'entraînement.",
                origine={"tutoriel": True, "image": image},
            ),
        )
    return betes


# L'intendant remet à chaque recrue son paquetage (objets portables dès le niveau 1).
PAQUETAGE = (("arme", "Couteau"), ("armure", "Pantalon en lin"))
INTENDANT = ("l'intendant du camp", "quartier-maître", "marchand_douteux")

# Étapes : (condition pour passer à la suivante, objectif affiché, texte dit à l'arrivée à l'étape).
# Conditions : ("parler", pnj), ("equiper", None), ("atteindre", point), ("vaincre", nombre), ("sortir", point).
ETAPES = {
    1: (("parler", "instructeur"),
        "Va parler {a_instructeur} : rejoins sa case avec la rosace, puis clique sur « Parler ».",
        "Bienvenue, {nom} ! Tu viens d'arriver {a_lieu}. Avant de partir à l'aventure, il te faut "
        "apprendre les bases. {Instructeur}, {titre_instructeur}, t'attend un peu au nord, au bord de la route."),
    2: (("parler", "intendant"),
        "Va chercher ton paquetage auprès de l'intendant du camp, au sud-ouest de la route.",
        "{Instructeur} : « Ah, te voilà, {nom}. Pas question de t'entraîner les mains nues : va d'abord "
        "voir l'intendant du camp, au sud-ouest de la route. Il te donnera de quoi te battre et te protéger. »"),
    3: (("equiper", None),
        "Ouvre la page « Équipement » (en haut de la carte) et porte le couteau et le pantalon.",
        "L'intendant : « Voilà ton paquetage : un couteau et un pantalon en lin. Rien de luxueux, mais "
        "c'est mieux que tes poings et tes braies. Ouvre ton équipement et porte-les. Pour porter une "
        "arme, il faut un coefficient suffisant : ta force multipliée par ta compétence (la mêlée pour "
        "une épée, une hache ou une dague). Pour une armure, il faut un niveau et de la force. Plus tard, "
        "tu achèteras mieux chez le forgeron et à l'armurerie de ta capitale. »"),
    4: (("atteindre", "poteau"),
        "Rejoins le poteau d'entraînement, tout au nord de la route.",
        "{Instructeur} te fait signe : « Te voilà équipé ! Première leçon : marcher. Chaque pas coûte "
        "des points d'action, les PA. Sur la route, un pas coûte 2 PA ; dans l'herbe, 4 ; dans la forêt "
        "ou la montagne, 6. Tes PA remontent d'un point toutes les dix minutes, jusqu'à 180. Va jusqu'au "
        "poteau, au bout de la route. Et ne gaspille pas tes PA à couper par la forêt ! »"),
    5: (("vaincre", BETES_A_VAINCRE),
        "Vaincs {vaincre} petites bêtes du camp ({betes}). Il faut être sur leur case pour les attaquer.",
        "Une pancarte est clouée sur le poteau : « Deuxième leçon : se battre. Le camp grouille de "
        "{betes_de}. Pour attaquer une bête, mets-toi sur sa case et clique sur « Attaquer ». Un combat "
        "coûte 7 PA et dure dix rounds : tu frappes, elle riposte. Au début, tu manqueras souvent ta "
        "cible. C'est normal : chaque coup donné fait progresser ta mêlée, chaque coup reçu ton esquive. "
        "Une bête blessée le reste : reviens l'achever. — {Instructeur} »"),
    6: (("parler", "soigneur"),
        "Va voir {soigneur}, {titre_soigneur}, à l'ouest de la route, pour te faire soigner.",
        "{Instructeur} te crie de loin : « Pas mal du tout ! Tu as dû prendre quelques coups. Va voir "
        "{soigneur}, près de l'étang, on va arranger ça. »"),
    7: (("parler", "instructeur"),
        "Retourne voir {instructeur} pour ta dernière leçon.",
        "{Soigneur} : « Te voilà comme neuf. Écoute bien : si tes PV tombent à zéro, tu meurs. Tu pourras "
        "alors revenir à ta capitale avec un cinquième de tes forces, mais pendant douze heures, chaque "
        "pas te coûtera le double. Dehors, les monstres de tous niveaux se côtoient : regarde bien leur "
        "niveau avant de les attaquer. Et pour t'orienter, sers-toi du globe : il n'y a ni coordonnées ni "
        "boussole dans ce monde, seulement le paysage, les routes et les capitales. Retourne voir "
        "{instructeur}, il a un dernier mot pour toi. »"),
    8: (("sortir", "porte"),
        "Sors du camp par la porte, au sud de la route : elle mène à ta capitale.",
        "{Instructeur} : « Tu en sais assez pour faire tes premiers pas. Tu peux encore t'entraîner ici "
        "contre les petites bêtes aussi longtemps que tu veux. Quand tu te sentiras prêt, passe la porte "
        "au sud : elle mène à ta capitale. Que ta route soit longue, {nom}. »"),
}
PREMIERE_ETAPE, DERNIERE_ETAPE = 1, 8


def textes(perso, camp):
    """Objectif et dernier dialogue de l'étape en cours, mis en forme pour ce personnage."""
    etape = ETAPES.get(perso.tuto)
    if etape is None:
        return None
    betes = " et ".join(PLURIELS[b] for b in camp.betes)
    # « grouille de mulots et de mouches », « de chauves-souris et d'araignées »
    suite = [("d'" if PLURIELS[b][0] in "aeiouéèh" else "de ") + PLURIELS[b] for b in camp.betes[1:]]
    betes_de = " et ".join([PLURIELS[camp.betes[0]], *suite])
    valeurs = {"nom": perso.nom, "camp": camp.nom, "a_lieu": camp.a_lieu, "instructeur": camp.instructeur,
               "Instructeur": majuscule(camp.instructeur), "a_instructeur": a_nom(camp.instructeur),
               "Soigneur": majuscule(camp.soigneur),
               "titre_instructeur": camp.titre_instructeur, "soigneur": camp.soigneur,
               "titre_soigneur": camp.titre_soigneur, "betes": betes, "betes_de": betes_de, "vaincre": BETES_A_VAINCRE}
    condition, objectif, dialogue = etape
    return {"etape": perso.tuto, "total": DERNIERE_ETAPE, "objectif": objectif.format(**valeurs),
            "dialogue": dialogue.format(**valeurs), "compteur": perso.tuto_compteur,
            "a_vaincre": condition[1] if condition[0] == "vaincre" else None}
