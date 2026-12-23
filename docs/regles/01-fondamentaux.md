# Livre des règles — Chapitre 1 : fondamentaux du personnage

Sources : dépôt `Starshine-Online` (master, 2019). Chaque règle indique son fichier d'origine.
Statut : 🟡 à discuter · 🟢 validé · 🔴 à changer

---

## 1.1 Races 🟢

Source : `inc/race.inc.php`

| Race | Vie | For | Dex | Puis | Vol | Éner | Aff. Vie | Aff. Élém. | Aff. Mort | Passif |
|---|---|---|---|---|---|---|---|---|---|---|
| Barbare | 16 | 18 | 11 | 10 | 10 | 11 | 4 | 4 | 4 | +30 % protection physique (+10 de base), +40 % dégâts physiques sur bâtiments, +10 % dégâts armes de siège |
| Elfe des bois | 13 | 11 | 17 | 10 | 11 | 14 | 7 | 4 | 1 | +10 % esquive, +10 % critique physique |
| Haut elfe | 11 | 10 | 12 | 13 | 18 | 12 | 4 | 7 | 1 | +10 % régén MP ; la nuit : +1 Dex, +1 Vol, +2 réserve de mana |
| Humain | 13 | 12 | 13 | 12 | 13 | 13 | 4 | 5 | 3 | +10 % apprentissage des compétences, +30 % drop sur monstres |
| Humain noir | 12 | 13 | 12 | 13 | 12 | 14 | 3 | 5 | 4 | +10 % apprentissage ; +10 % toucher physique jour/matin, +10 % toucher magique la nuit |
| Mort-vivant | 13 | 12 | 11 | 13 | 13 | 14 | 1 | 4 | 7 | +10 % HP/MP à la résurrection ; matin et soir : +30 % prot. physique, +15 % prot. magique |
| Nain | 18 | 17 | 13 | 7 | 13 | 9 | 6 | 3 | 1 | +10 % protection magique (+10 de base), +10 % or sur monstres, +5 % or sur quêtes |
| Orc | 15 | 18 | 14 | 10 | 10 | 10 | 2 | 5 | 3 | +1 round par combat, +5 % dégâts des critiques physiques |
| Scavenger | 13 | 11 | 16 | 12 | 12 | 12 | 4 | 4 | 4 | +15 % prot. physique, +5 % prot. magique ; +40 % forge/alchimie, +20 % architecture, +20 % soin des créatures |
| Troll | 17 | 19 | 11 | 10 | 9 | 11 | 4 | 4 | 2 | +20 % régén HP, −20 % critiques subis |
| Vampire | 13 | 11 | 13 | 16 | 11 | 11 | 3 | 6 | 6 | +2 réserve de mana ; nuit : +2 Dex, +2 Vol, +2 réserve ; jour : −1 Dex, −1 Vol, −1 réserve |

Affinités : 1 = exécrable … 4 = moyenne … 7 = superbe.

Remarques :
- Somme des caractéristiques : 76 pour la plupart des races, 77 pour Nain, Orc et Troll, 75 pour Vampire. Les écarts sont compensés par les passifs.
- Le numéro de race 5 n'existe pas (race retirée ?).

## 1.2 Points de vie et de mana 🟢

Sources : `index.php` (création), `class/perso.class.php` → `check_perso()`

| Règle | Formule | Exemple Vie 16 / Éner 11 |
|---|---|---|
| HP à la création | `floor(√Vie × 75)` | 300 |
| MP à la création | `Énergie × 10` | 110 |
| Croissance HP max, par période | `1,3 × Vie^0,9` | +15,8 |
| Plafond HP max | `120 × Vie^0,9` | 1 455 |
| Croissance MP max, par période | `Énergie^1,2 / 10` | +1,8 |
| Plafond MP max | `13 × Énergie^1,2` | 231 |
| Bonus de rattrapage pour les retardataires | croissance × `min(1 + âge / (âge_max × 2), 3)` | — |

Le HP/MP max **augmente avec le temps de présence** (pas avec le niveau) : c'est l'une des spécificités de SSO.

⚠️ La période vaut `7 jours / 7` dans le fichier de config d'exemple, donc 1 jour. Le « / 7 » ressemble à un serveur de test accéléré : en production, c'était probablement **une fois par semaine**. À confirmer.

## 1.3 Régénération 🟢

Source : `check_perso()`

- Toutes les **8 h** (config d'exemple : 8 h / 7) : +10 % des HP max et +35 % des MP max.
- Troll : régénération HP × 1,2. Haut elfe : régénération MP × 1,1.
- Modificateurs : gemme du troll (avance la régénération, minimum 1 h), buff « préparation du camp » (bonus proportionnel), bonus d'armes et d'accessoires, potions, maladies (régénération négative, mort à la prochaine régénération, régénération ×3).

## 1.4 Points d'action (PA) 🟢

Sources : `inc/variable.inc.php.sample`, `check_perso()`

- **Maximum 180 PA**. Un nouveau personnage commence à 180.
- **+1 PA toutes les 10 min** (confirmé ; la config d'exemple `10 min / 7` était celle du serveur de test accéléré), soit **30 h pour remplir la jauge**.
- Coût des actions : attaquer un monstre **7 PA**, un joueur **12 PA**, un bâtiment **10 PA**.

## 1.5 Déplacement 🟢

Source : `fonction/base.inc.php` → `cout_pa()`, `cout_pa2()`

Coût de base par terrain :

| Terrain | PA | Race avantagée (−1) |
|---|---|---|
| Route | 2 | |
| Plaine | 4 | |
| Désert | 5 | Scavenger (4) |
| Glace | 5 | Barbare (4) |
| Marais | 5 | Mort-vivant (4) |
| Terre maudite | 5 | Vampire (4) |
| Forêt | 6 | Elfes des bois et hauts elfes (5) |
| Montagne | 6 | Nain (5) |
| Mer | 6 | |
| Eau, mur de donjon | infranchissable | |
| Terrain inconnu | 6 | |

Modificateurs, appliqués dans cet ordre :
1. Sur une case de son royaume : −1 (si le coût est > 2).
2. Buff « rapide comme le vent », enchantement « course » ou « rush » : −1 (si le coût est > 2).
3. ~~Diagonale : +1.~~ Supprimé : la carte devient un globe en hexagones, sans diagonale (ch. 9.6).
4. Mal de résurrection : × effet. Maladies : ÷ ou × effet. Enracinement : + effet.
5. Bâtiment ennemi sur la case (ex. mur) : × `augmentation_pa`.
6. Arrondi vers le bas (règle de l'ancienne ligne droite).
7. Minimum : 2 PA.

Ordre de grandeur : traverser 20 cases de plaine hors royaume coûte 80 PA (≈ 13 h de régénération si 1 PA = 10 min).

## 1.6 Expérience et niveaux 🟢 (version jusqu'en 2015, conservée ; rattrapage des retardataires : [annexe des sources](annexe-sources.md), S2)

Source : `fonction/base.inc.php` → `prochain_level()`

- XP totale pour atteindre le niveau suivant `n + 1` : `n × (n + 1) / 2 × 8 000`.
  - Niveau 2 : 8 000 · niveau 5 : 80 000 · niveau 10 : 360 000 · niveau 20 : 1 520 000.
- XP de base : victoire 1 000, défense 2, défaite 10 (max 350). Honneur : victoire 10, défense 2, défaite 1 (max 4).
- Écart de niveau pris en compte : 5 niveaux.

---

## Décisions et idées

- 2026-12-17 : règles du chapitre validées telles que codées. 1 PA = 10 min confirmé.
- Idée à étudier (chapitre royaumes) : **nombre de races jouables proportionnel au nombre de joueurs**, avec ouverture de nouvelles races en cas de forte affluence. Constat de fin de vie du jeu : avec peu de joueurs, certaines races étaient dépeuplées.

## Questions ouvertes

1. Race n° 5 : jamais présente dans le code versionné (numéros 1 à 4 et 6 à 12). Nom à retrouver.
