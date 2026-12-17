# Livre des règles — Chapitre 2 : combat

Sources : `class/attaque.class.php`, `class/comp_combat.class.php`, `class/sort_combat.class.php`, `class/comp_sort.class.php`, `class/entite.class.php`, `fonction/action.inc.php`.
Statut : 🟡 à discuter · 🟢 validé · 🔴 à changer

Notation : `D(x)` = tirage uniforme entier entre 0 et x.

---

## 2.1 Déroulement d'un combat 🟢

- Coût : **7 PA** contre un monstre, **12** contre un joueur, **10** contre un bâtiment.
- **10 rounds**. +1 si l'un des deux est orc. ×2 en donjon. 1 seul round contre une ville ou en arme de siège. Le buff « sacrifice » retire des rounds.
- Chaque round : l'**attaquant agit**, puis le **défenseur riposte**.
- **Distance** : si l'attaquant tire de plus loin que la portée du défenseur, le défenseur passe son tour à s'approcher (−1 case par round).
- Le combat s'arrête dès qu'un des deux tombe à 0 HP.
- **Réserve de mana (RM)** par combat : `ceil(2,1 × (Én + (Én − 8) / 2))`, +bonus (inspiration, rune, sacrifice). Ex. Énergie 11 → 27 RM, Énergie 14 → 36 RM. ×2 en donjon. Chaque sort ou compétence consomme de la RM, pas des MP.

## 2.2 Scripts de combat 🟢

Source : `fonction/action.inc.php`

Chaque personnage a un **script** (une liste de conditions et d'actions) qui choisit à chaque round : attaque simple, compétence ou sort. C'est le cœur stratégique du combat : le joueur ne clique pas en direct, il prépare son script, et le défenseur se bat avec le sien.

États qui empêchent d'agir :
- **Paralysie** : à chaque round, jet `D(Vol_adverse × Sort_mort_adverse)` contre `D(résistance)`, avec résistance = `bonus × (1 + PM_para^0,62) × Vol^1,6 + (rounds paralysés − 1) × 1 000 + 500`. Tel que codé, le personnage **se libère si le jet de l'adversaire l'emporte**, et reste paralysé sinon (voir B8).
- **Étourdi** : perd son action.
- **Dissimulation** de l'adversaire : une action qui le cible échoue.

## 2.3 Attaque physique 🟢

### Toucher

| Potentiel | Formule |
|---|---|
| Toucher | `Compétence × (1 + Dex² / 1 000)` · compétence = Mêlée, Distance (arc) ou Incantation (bâton) |
| Parer (esquive) | `Esquive × (1 + Dex² / 1 000)` · × malus hache / arc · ×1,15 pour l'elfe des bois |

**Touche si `D(toucher) > D(parer)`**, puis modificateurs de buffs et débuffs (une vingtaine).

Probabilité de toucher selon le rapport des potentiels :

| Toucher / Parer | 0,5 | 0,75 | 1 | 1,5 | 2 | 3 |
|---|---|---|---|---|---|---|
| Chance | 25 % | 37 % | 50 % | 67 % | 75 % | 83 % |

### Dégâts : le système de dés

`Potentiel de dégâts = ceil(Force / 3) + dégâts de l'arme`, puis décomposé en dés :

| Points consommés | 2 | 3 | 4 | 5 | 6 | 7 | 11 |
|---|---|---|---|---|---|---|---|
| Dé lancé | d2 | d4 | d6 | d8 | d10 | d12 | d20 |

Entre 8 et 14 points, on prend d'abord le dé correspondant à la moitié (arrondie au-dessus). Sinon, on prend le plus gros dé possible. On recommence jusqu'à ce qu'il reste au plus 1 point.

Exemples :
- Force 18, arme 5 → 11 points → **d10 + d8** (moyenne 10)
- Force 12, arme 3 → 7 points → **d12** (moyenne 6,5)
- Force 18, arme 15 → 21 points → **d20 + d8 + d8** (moyenne 19,5)

Puis : +bonus fixes (buffs, potions, postures), ×1,4 pour un barbare contre un bâtiment, ×3 en coup mortel.

### Bouclier

Si le défenseur porte un bouclier : **bloque si le jet de toucher de l'attaquant ≤ `D(potentiel de blocage)`**, avec potentiel = `(Blocage + enchantement) × Dex^1,5 / 20`. Les dégâts bloqués sont la valeur du bouclier. Effets : bouclier de feu (renvoie des dégâts), bouclier d'eau (gèle).

### Armure (PP)

**Réduction = `1 − √(PP / 10) / 40`**

| PP | 100 | 500 | 1 000 | 2 000 | 4 000 |
|---|---|---|---|---|---|
| Dégâts subis | 92 % | 82 % | 75 % | 65 % | 50 % |

Posture « transperce » et flèche rapide : chance d'ignorer complètement l'armure.

### Critique physique

- **Chance = `ceil(Dex^1,2 × 10)` / 10 000**. Dex 11 → 1,8 %, Dex 17 → 3 % (3,3 % pour l'elfe des bois). Multiplié par les buffs.
- **Multiplicateur ×2**. Orc ×2,1. Contre un troll : ÷1,2. Art du critique : ×(1 + valeur / 500).

## 2.4 Attaque magique 🟢

1. **Réussir à lancer** : potentiel de lancer = `Incantation + 1,9 × Compétence de l'école` (Vie, Élément ou Mort). Lancé si `D(300 + max(0, pot − diff)) > D(300 + max(0, diff − pot))`. Un sort bien au-dessus de son niveau échoue souvent, un sort facile ne rate presque jamais.
2. **Toucher** : `D(Vol × potentiel de lancer) > D(Vol_défenseur × PM_défenseur)`.
3. **Dégâts** : dés calculés comme en physique, mais avec la caractéristique associée au sort (au lieu de la Force) et l'effet du sort (au lieu de l'arme). +gemmes de dégâts magiques.
4. **Critique magique** : chance = `Vol × 50 / 10 000`, donc **Vol 18 → 9 %**, bien plus fréquent qu'en physique. Multiplicateur ×2, puis divisé par `1 + Puissance_défenseur² / 1 000`.
5. **Armure magique** : même formule que la PP, appliquée à `PM × Puissance_défenseur / 12`.

## 2.5 Fin de combat 🟢

- **Estimation des HP adverses** : précision qui dépend de la compétence Survie (et des survies spécialisées : humanoïde, bête, magique) rapportée au niveau de l'adversaire.
- Les compétences utilisées progressent (mêlée, esquive, écoles de magie, incantation, survie, dressage).
- XP, honneur et loot : voir chapitre 3.

---

## 2.6 Bugs repérés dans le code d'origine 🟢 (tous corrigés dans la réécriture)

Les règles « officielles » et le code ne disent pas toujours la même chose. Pour chaque cas, il faut décider : corriger, ou garder le comportement réel auquel les joueurs étaient habitués.

| # | Bug | Effet réel en jeu | Source |
|---|---|---|---|
| B1 | `$G_buff` non déclaré dans `armure()` | **Bénédiction et Berserker n'ont jamais modifié la PP** (le bonus de PP de la bénédiction et le malus de PP du berserker étaient sans effet) | `comp_combat.class.php:573` |
| B2 | `$actif` au lieu de `$this->actif` | **Appel des ténèbres n'a jamais augmenté le coût en RM** de l'adversaire | `attaque.class.php:359` |
| B3 | `$degat` au lieu de `$degats` | Sur les **sorts**, flèche tranchante, potions tueuses, potion inerte et potion berserk **n'ajoutent aucun dégât** | `sort_combat.class.php:366-377` |
| B4 | `get_rm_restant()` au lieu de `set_rm_restant()` | **Potion de drain de mana sans effet** | `sort_combat.class.php:384` |
| B5 | Variable `$potentiel_magique_arme` jamais définie | Le bonus permanent « potentiel magique » **ne fait rien** | `entite.class.php:980` |
| B6 | Passif affiché « +10 % esquive » | **Le code applique +15 %** à l'elfe des bois | `entite.class.php:866` |
| B7 | `$this` dans une fonction hors classe | Paralysé + flèche débilitante → **erreur fatale**, le combat plante | `action.inc.php:118` |
| B8 (suspect) | Test de sortie de paralysie probablement inversé | Plus on reste paralysé longtemps, plus il devient **difficile** d'en sortir (+1 000 de « résistance » par round), et c'est la volonté de l'adversaire qui libère. L'intention était sans doute l'inverse | `action.inc.php:115-120` |

---

## Décisions et idées

- 2026-12-17 : règles du chapitre validées. **Tous les bugs B1 à B8 sont corrigés** dans la réécriture (aucun équilibrage n'avait été décidé sur la base de ces bugs). Pour B6, l'elfe des bois passe donc à +10 % d'esquive, comme annoncé.
- **Scripts de combat : conservés.** Ils étaient complexes mais c'était une vraie force du jeu. Piste : garder la puissance, mais améliorer l'éditeur (modèles de départ, simulateur de combat pour tester son script).
- **Ressenti joueur : les mages perdaient souvent face aux guerriers**, malgré un critique magique plus fréquent sur le papier. À analyser lors de l'équilibrage avec un simulateur (comparer guerrier et mage à niveau égal sur des milliers de combats) avant de toucher aux formules.
