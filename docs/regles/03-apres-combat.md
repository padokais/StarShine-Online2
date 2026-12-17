# Livre des règles — Chapitre 3 : après le combat (XP, honneur, loot, mort)

Sources : `class/map_monstre.class.php` → `fin_defense()`, `class/perso.class.php` → `fin_combat_pvp()`, `class/groupe.class.php` → `get_share_xp()`, `fonction/attaque.inc.php` → `loot_item()`, `mort.php`, `class/crime.class.php`.
Statut : 🟡 à discuter · 🟢 validé · 🔴 à changer

---

## 3.1 Partage en groupe 🟢

Groupes de **4 joueurs maximum**. Les gains (XP, stars) sont **partagés**, pas multipliés.

Part de chaque membre :
- Ratio de niveau = `min(3 + niv_membre, 3 + niv_adversaire) / max(3 + niv_membre, 3 + niv_adversaire)`. Un membre de niveau très différent de la cible touche moins.
- Distance ≤ 10 cases : `100 × ratio`. Au-delà : `(100 − 2 × distance) × ratio`, donc rien au-delà de 50 cases.
- Chaque membre reçoit `gain × sa part / somme des parts`.

## 3.2 Victoire contre un monstre 🟢

**XP**
- XP de base = valeur `xp` du monstre (en base de données).
- Monstre tué : ×1. Monstre blessé mais vivant : `× 0,5 × dégâts infligés / HP du monstre`.
- Ajustement par membre : `× (1 + (niv_monstre − niv_membre) / 5)`. Monstre 5 niveaux au-dessus → ×2. Monstre 5 niveaux en dessous → 0 XP.

**Stars (or)**
- Tirage entre `star / 2` et `star` (valeur du monstre). Nain ×1,1. Buff « recherche du précieux ».
- **Taxe** du royaume sur lequel on se trouve (selon la diplomatie), versée à ce royaume.

**Objets (drop)**
- Chaque monstre a une liste `objet-taux` : chance = **1 / taux**. Humain ÷1,3 sur le taux (donc +30 % de chances). Buffs « fouille du gibier » et « potion de trouvaille ».
- Plafond : 50 % de chance maximum par objet.
- Objet de quête : **100 %** si la quête est active, 0 % sinon.
- Gemmes « non identifiées » tirées au hasard dans un niveau donné. Butin de boss spécifique.

## 3.3 Victoire contre un joueur (PvP) 🟢

**XP de base** = `niv_victime × 100`, `+ 100 / (niv_victime − 2)` si niveau > 2.

Ajustement par membre : `× (1 + (niv_victime − niv_réf) / portée)`, avec portée = `max(ceil(niv_victime / 2), 3)`.

**Facteur de diplomatie** entre la race du tueur et celle de la victime :

| Relation | Valeur | Facteur XP | Facteur honneur |
|---|---|---|---|
| Son propre royaume | 127 → 0 | 0 | 0 |
| Alliance fraternelle | 0 | 0 | 0 |
| Alliance | 1 | ×0,2 | 0 |
| Paix durable | 2 | ×0,4 | 0 |
| Paix | 3 | ×0,6 | 0 |
| En bons termes | 4 | ×0,8 | 0 |
| Neutre | 5 | ×1 | ×0,2 |
| Mauvais termes | 6 | ×1,2 | ×0,4 |
| Guerre | 7 | ×1,4 | ×0,6 |
| Guerre durable | 8 | ×1,6 | ×0,8 |
| Ennemis | 9 | ×1,8 | ×1 |
| Ennemis éternels | 10 | ×2 | ×1,2 |

- **Honneur** = `4 × XP de base × facteur honneur` (partagé). **Aucun honneur pour tuer sa propre race.**
- **Réputation** = honneur / 10.
- Buffs « moral » et « pour la gloire » : + honneur. Débuff « cacophonie » : − honneur.
- Tuer un membre de son groupe : 0 XP.
- Compteurs : frags pour le tueur, morts pour la victime.

## 3.4 Crime 🟢 (détail au chapitre royaumes)

Attaquer un joueur d'une race en bons termes ou mieux (diplomatie ≤ 4, ou son propre royaume) donne des **points de crime** à chaque attaque : `G_crime / 10`, soit de 0,1 (bons termes) à 1,1 (son propre royaume). Une amende en cours change ce statut (bandit, criminel), et des primes peuvent être posées sur la tête des criminels.

## 3.5 Mort et résurrection 🟢

Sources : `mort.php`, `map_monstre::fin_defense()`

**Mort contre un monstre** : perte d'honneur, honneur × `(1 − 0,02 × |écart de niveau|)`.

**Choix de résurrection** :

| Lieu | HP/MP au retour |
|---|---|
| Capitale (ou repère des criminels si l'on est criminel) | 20 % (5 % si la capitale est rasée) |
| Fort de son royaume le plus proche | % propre au fort |
| Résurrection par un autre joueur (sort) | % du sort, avec sa propre durée de malus |

Une amende peut interdire la résurrection en ville. Mort-vivant : +10 % HP/MP à la résurrection.

**Malus** :
- **Mal de résurrection** : **coût de déplacement ×2 pendant 12 h**, cumulable avec un mal déjà en cours.
- **Convalescence** : 24 h, efficacité réduite en RvR.
- Tous les buffs supprimables sont retirés.

---

## 3.6 Bugs repérés 🟢 (corrigés : le système de crime complet est activé)

| # | Bug | Effet réel en jeu | Source |
|---|---|---|---|
| C1 | Variables `$crime`, `$pascrime`, `$amende` jamais définies dans `fin_combat_pvp()` | Tuer un joueur **ne donnait jamais de points de crime pour le meurtre**. **Les primes sur les criminels n'étaient jamais versées.** Tuer un bandit ou criminel ne divisait pas l'XP par 5 | `perso.class.php:4133-4167` |
| C2 | `crime::crime_fin_combat()` n'est **jamais appelée** (et teste `HP < 0` au lieu de `≤ 0`) | Le barème complet de crime pour meurtre (4 à 20 points) et pour attaque de bâtiment allié n'a jamais été actif | `crime.class.php:106` |
| C3 | Deux barèmes `G_crime_kill` différents (config : 2 à 20, classe : 4 à 20) | Incohérence à trancher | `variable.inc.php.sample`, `crime.class.php` |

---

## Décisions et idées (2026-12-17)

- **Crime : système complet activé** (crime pour meurtre, crime sur bâtiment allié, primes versées, XP divisée pour le meurtre d'un bandit ou criminel). Barème à harmoniser au chapitre royaumes (C3).
- **Mal de résurrection : 12 h, inchangé.**
- **Principe P4 adopté : lisser les formules** (voir `00-principes.md`). Conséquences pour ce chapitre :

### Proposition 1 : XP selon l'écart de niveau 🟢 (validée, à confirmer en jeu)

`facteur(Δ) = 3 / (1 + 2 × 4^(−Δ / 5))`, avec Δ = niveau de la cible − niveau du joueur.

| Δ | −15 | −10 | −5 | −3 | 0 | +3 | +5 | +10 | +15 |
|---|---|---|---|---|---|---|---|---|---|
| Ancien | 0 | 0 | 0 | 0,4 | 1 | 1,6 | 2 | 3 | 4 |
| Nouveau | 0,02 | 0,09 | 0,33 | 0,54 | 1 | 1,6 | 2 | 2,67 | 2,91 |

Même courbe en PvE et en PvP. Implémentation : Δ est un entier, donc les facteurs sont **précalculés dans une table** (aucun calcul d'exponentielle en jeu). XP finale arrondie à l'entier inférieur.

### Proposition 2 : partage en groupe selon la distance 🟡 (version 2)

Demande : décroissance plus marquée, **plus rien au-delà de 30 cases**.

Proposition : 100 % jusqu'à 10 cases, puis **décroissance quadratique convexe** jusqu'à 0 % à 30 cases : `part = 100 × (1 − (d − 10) / 20)²`. La chute est forte dès qu'on s'éloigne du groupe, puis s'aplatit en arrivant à zéro.

| Distance | 10 | 11 | 12 | 15 | 20 | 25 | 30 |
|---|---|---|---|---|---|---|---|
| Ancien | 100 | 78 | 76 | 70 | 60 | 50 | 40 |
| **Proposé** | 100 | 90 | 81 | 56 | 25 | 6 | 0 |

Alternatives écartées : « smoothstep » (99 / 97 / 84 / 50 / 16 / 0, chute moins marquée au début) et parabole concave (100 / 99 / 94 / 75 / 44 / 0, tolérante jusqu'à 20 cases).

### Proposition 3 : perte d'honneur à la mort contre un monstre 🟢

Seule la mort contre un monstre **plus faible** fait perdre de l'honneur : **−2 % par niveau d'écart**, 0 contre un monstre de son niveau ou plus fort. La perte est continue (pas de saut).
