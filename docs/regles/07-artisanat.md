# Livre des règles — Chapitre 7 : progression des compétences et artisanat

Sources : `fonction/base.inc.php` (augmentation_competence), `livre.php` (alchimie, forge), `class/craft_recette.class.php`, `class/comp_sort.class.php` (test_potentiel), `class/objet_invent.class.php` (identification), `class/objet_equip.class.php` (slots, gemmes), `architecture.php` (ch. 5).
Statut : 🟡 à discuter · 🟢 validé · 🔴 à changer

---

## 7.1 Montée des compétences (toutes) 🟡

Toutes les compétences (mêlée, esquive, incantation, écoles de magie, forge, alchimie, architecture, identification…) montent **par l'usage**, d'un point à la fois.

À chaque utilisation :
- Chance de gagner 1 point = `apprentissage / (√valeur × difficulté)` (rapportée à un taux global du serveur).
- **Apprentissage** : coefficient de la classe pour cette compétence, ×1,1 pour les humains, + buff « apprenti du vent ».
- **Difficulté** : propre à l'action (0,5 pour réparer ou identifier, `2 / √PA` pour l'alchimie, etc.).
- **Plafond** : maximum fixé par la classe pour cette compétence.
- La montée ralentit avec `√valeur` : passer de 100 à 101 est 2 fois plus dur que de 25 à 26. La courbe est continue (P4).

## 7.2 Test de réussite 🟡

Commun à l'artisanat : `réussite si D(compétence) > D(difficulté)` (deux tirages uniformes, comme le lancement de sort du ch. 2).

| Compétence / difficulté | 0,25 | 0,5 | 1 | 2 | 4 |
|---|---|---|---|---|---|
| Chance de réussite | 12 % | 25 % | 50 % | 75 % | 87 % |

Courbe déjà continue.

## 7.3 Alchimie 🟡

- Une recette demande des **ingrédients**, un **récipient** (fiole…) qui détermine le résultat, et des **instruments** (mortier, four, cornue).
- **Instruments** : ceux de la ville (coût en stars × taxe du royaume, en PA et en MP), ou ceux de son **laboratoire** personnel (sur son terrain, ch. 4.5), gratuits et souvent moins coûteux en PA.
- Test : `D(alchimie) > D(difficulté de la recette)`.
- **Réussite** : les objets du récipient sont créés. **Échec** : le récipient est perdu et **chaque ingrédient a 1 chance sur 2** d'être perdu.
- Montée de l'alchimie : difficulté `2 / √(PA dépensés)`, donc les recettes longues font plus progresser.

## 7.4 Forge 🟡

- **Recette de forge** : modifie un objet existant (amélioration, effet ajouté). 10 PA. Test `D(forge) > D(difficulté)`. Ingrédients perdus comme en alchimie.
- **Ajout d'un emplacement (slot)** sur un équipement : 10 PA. Niveau 1, 2 ou 3, difficulté **10 / 30 / 100**. Échec : l'objet **ne pourra plus jamais** recevoir d'emplacement.
- **Enchâsser une gemme** dans l'emplacement de même niveau : 20 PA, même difficulté. Échec : 1 chance sur 2 que l'emplacement soit détruit.
- Les gemmes donnent des effets (ex. gemme de fabrique : +X % aux réparations et accélérations de chantier, ch. 5).

## 7.5 Identification 🟡

- Les objets trouvés peuvent être **non identifiés**. Identifier coûte **1 PA** et **1 matériel d'identification** (consommé même en cas d'échec).
- Test : `D(identification) > D(0,2 × prix^0,666)`. Les objets chers sont plus durs à identifier, selon une courbe continue.

---

## 7.6 Bugs repérés 🔴

| # | Bug | Effet réel en jeu | Source |
|---|---|---|---|
| K1 | Alchimie : aucune vérification que le joueur possède les ingrédients et le récipient, ni que le récipient correspond à la recette | **Fabrication possible sans ingrédients** (en appelant la page directement) | `livre.php` (action « alchimie ») |
| K2 | Forge : la montée de la compétence de forge est **enregistrée dans l'alchimie** ; ingrédients non vérifiés | **Les recettes de forge ne faisaient jamais monter la forge**, et écrasaient l'alchimie du joueur par sa valeur de forge | `livre.php` (action « forge ») |
| K3 | Hors de la ville, les instruments ne sont pas définis | Alchimie **gratuite** (0 PA, 0 MP, 0 star) hors ville, avec une division par zéro dans la montée de compétence | `craft_recette.class.php:146-191` |
| K4 | Enchâssement : la difficulté dépend d'une variable inexistante, donc vaut 0 | **Enchâsser une gemme réussissait presque toujours**, quel que soit le niveau | `objet_equip.class.php:220+` |
| K5 | Une compétence à 0 a une chance nulle de monter | Une compétence à 0 ne peut jamais progresser. Voulu (compétence à débloquer) ou bug ? | `base.inc.php:1637` |

## 7.7 Seuils à lisser (principe P4) 🟡

| Où | Seuil actuel | Piste |
|---|---|---|
| Difficulté des emplacements | 10 / 30 / 100 | c'est un choix discret (3 niveaux) : on garde |
| Échec d'ajout d'emplacement | objet définitivement fermé | à discuter : chance de fermeture qui dépend de l'écart compétence / difficulté ? |
| Perte d'ingrédients à l'échec | 1 chance sur 2 chacun | chance de perte qui diminue avec la compétence (ex. `50 % × difficulté / (difficulté + compétence)`) ? |

---

## Questions ouvertes

1. Bugs K1 à K4 : on corrige ? (K4 rend l'enchâssement réellement difficile, comme prévu.)
2. K5 : une compétence à 0 doit-elle pouvoir monter ?
3. Lissages de 7.7 (fermeture des emplacements, perte d'ingrédients) : d'accord, ou on garde la dureté actuelle ?
4. Te souviens-tu si l'artisanat était **rentable** à l'époque (objets fabriqués plus intéressants que ceux des boutiques) ?
