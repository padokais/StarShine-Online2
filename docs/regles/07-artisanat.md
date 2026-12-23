# Livre des règles — Chapitre 7 : progression des compétences et artisanat

Sources : `fonction/base.inc.php` (augmentation_competence), `livre.php` (alchimie, forge), `class/craft_recette.class.php`, `class/comp_sort.class.php` (test_potentiel), `class/objet_invent.class.php` (identification), `class/objet_equip.class.php` (slots, gemmes), `architecture.php` (ch. 5).
Statut : 🟡 à discuter · 🟢 validé · 🔴 à changer

**Chapitre validé le 2026-12-18.**

---

## 7.1 Montée des compétences (toutes) 🟢

Toutes les compétences (mêlée, esquive, incantation, écoles de magie, forge, alchimie, architecture, identification…) montent **par l'usage**, d'un point à la fois.

À chaque utilisation :
- Chance de gagner 1 point = `apprentissage / (√valeur × difficulté)` (rapportée à un taux global du serveur).
- **Apprentissage** : 1, ×1,1 pour les humains, buff « apprenti du vent », et boost « Élan du retardataire » pour les joueurs arrivés tard ([annexe des sources](annexe-sources.md), S2). Le coefficient d'auto-équilibrage de 2016 n'est pas repris.
- **Difficulté** : propre à l'action (0,5 pour réparer ou identifier, `2 / √PA` pour l'alchimie, etc.).
- **Plafond** : maximum fixé par la classe pour cette compétence.
- La montée ralentit avec `√valeur` : passer de 100 à 101 est 2 fois plus dur que de 25 à 26. La courbe est continue (P4).

## 7.2 Test de réussite 🟢

Commun à l'artisanat : `réussite si D(compétence) > D(difficulté)` (deux tirages uniformes, comme le lancement de sort du ch. 2).

| Compétence / difficulté | 0,25 | 0,5 | 1 | 2 | 4 |
|---|---|---|---|---|---|
| Chance de réussite | 12 % | 25 % | 50 % | 75 % | 87 % |

Courbe déjà continue.

## 7.3 Alchimie 🟢

- Une recette demande des **ingrédients**, un **récipient** (fiole…) qui détermine le résultat, et des **instruments** (mortier, four, cornue).
- **Instruments** : ceux de la ville (coût en stars × taxe du royaume, en PA et en MP), ou ceux de son **laboratoire** personnel (sur son terrain, ch. 4.5), gratuits et souvent moins coûteux en PA.
- Test : `D(alchimie) > D(difficulté de la recette)`.
- **Réussite** : les objets du récipient sont créés. **Échec** : le récipient est perdu et **chaque ingrédient a 1 chance sur 2** d'être perdu.
- Montée de l'alchimie : difficulté `2 / √(PA dépensés)`, donc les recettes longues font plus progresser.

## 7.4 Forge 🟢

- **Recette de forge** : modifie un objet existant (amélioration, effet ajouté). 10 PA. Test `D(forge) > D(difficulté)`. Ingrédients perdus comme en alchimie.
- **Ajout d'un emplacement (slot)** sur un équipement : 10 PA. Niveau 1, 2 ou 3, difficulté **10 / 30 / 100**. Échec : l'objet **ne pourra plus jamais** recevoir d'emplacement.
- **Enchâsser une gemme** dans l'emplacement de même niveau : 20 PA, même difficulté. Échec : 1 chance sur 2 que l'emplacement soit détruit.
- Les gemmes donnent des effets (ex. gemme de fabrique : +X % aux réparations et accélérations de chantier, ch. 5).

## 7.5 Identification 🟢

- Les objets trouvés peuvent être **non identifiés**. Identifier coûte **1 PA** et **1 matériel d'identification** (consommé même en cas d'échec).
- Test : `D(identification) > D(0,2 × prix^0,666)`. Les objets chers sont plus durs à identifier, selon une courbe continue.

---

## 7.6 Bugs repérés 🟢 (tous corrigés)

| # | Bug | Effet réel en jeu | Source |
|---|---|---|---|
| K1 | Alchimie : aucune vérification que le joueur possède les ingrédients et le récipient, ni que le récipient correspond à la recette | **Fabrication possible sans ingrédients** (en appelant la page directement) | `livre.php` (action « alchimie ») |
| K2 | Forge : la montée de la compétence de forge est **enregistrée dans l'alchimie** ; ingrédients non vérifiés | **Les recettes de forge ne faisaient jamais monter la forge**, et écrasaient l'alchimie du joueur par sa valeur de forge | `livre.php` (action « forge ») |
| K3 | Hors de la ville, les instruments ne sont pas définis | Alchimie **gratuite** (0 PA, 0 MP, 0 star) hors ville, avec une division par zéro dans la montée de compétence | `craft_recette.class.php:146-191` |
| K4 | Enchâssement : la difficulté dépend d'une variable inexistante, donc vaut 0 | **Enchâsser une gemme réussissait presque toujours**, quel que soit le niveau | `objet_equip.class.php:220+` |
| K5 | Une compétence à 0 a une chance nulle de monter | Une compétence à 0 ne peut jamais progresser. Voulu (compétence à débloquer) ou bug ? | `base.inc.php:1643` |

## 7.7 Seuils à lisser (principe P4) 🟢 (décision : on garde la dureté)

| Où | Seuil actuel | Piste |
|---|---|---|
| Difficulté des emplacements | 10 / 30 / 100 | c'est un choix discret (3 niveaux) : on garde |
| Échec d'ajout d'emplacement | objet définitivement fermé | à discuter : chance de fermeture qui dépend de l'écart compétence / difficulté ? |
| Perte d'ingrédients à l'échec | 1 chance sur 2 chacun | chance de perte qui diminue avec la compétence (ex. `50 % × difficulté / (difficulté + compétence)`) ? |

---

## 7.8 Rendre l'artisanat plus intéressant 🟢 (toutes les pistes retenues)

Constat de l'époque : l'artisanat ne faisait pas une grosse différence. Les joueurs se spécialisaient surtout en **architecture**, pour actionner les armes de siège. Les cinq pistes ci-dessous sont retenues. Les valeurs chiffrées seront calibrées avec le simulateur.

### A. Exclusivités
- Les boutiques ne vendent que les objets de base.
- **Uniquement par l'artisanat** : les potions au-delà des plus simples, toutes les gemmes, les améliorations de forge.
- Les artisans vendent leurs produits à l'hôtel des ventes (ch. 6.5).

### B. Qualité selon la marge
En cas de réussite, l'objet reçoit un bonus de qualité sur ses effets :

`bonus = 20 % × (1 − difficulté / compétence)` si compétence > difficulté, sinon 0.

| Compétence / difficulté | 1 | 1,5 | 2 | 4 | 10 |
|---|---|---|---|---|---|
| Bonus | 0 % | 6,7 % | 10 % | 15 % | 18 % |

La courbe est continue et tend vers +20 % (P4). Le bonus est stocké sur l'objet et arrondi seulement à l'affichage.

### C. Au service du royaume
- **Munitions renforcées** (forge) : +X % de dégâts pour les N prochains tirs d'une arme de siège.
- **Kits de réparation** (forge) : réparent une construction ; la quantité réparée suit la formule de l'architecture (ch. 5).
- **Provisions** (alchimie) : divisent par deux le malus de famine du joueur pendant 24 h. Elles ne nourrissent pas le royaume.

### D. Commandes du roi
- Le roi publie une commande : objet, quantité, prix unitaire.
- Le prix total est **réservé tout de suite** sur le trésor (pas de commande sans fonds).
- Les artisans du royaume livrent et sont payés à la livraison, sans taxe.
- Une commande expire après 30 jours ; le reste revient au trésor.

### E. Signature et reconnaissance
- Chaque objet fabriqué porte le **nom de son fabricant**, que personne ne peut modifier.
- **Achievements d'artisan** : nombre d'objets fabriqués, premier emplacement de niveau 3, premier bonus de qualité au-delà de 15 %, commandes du roi remplies… La liste complète sera dans le chapitre sur les quêtes et achievements.

Les règles d'échec restent dures (7.7) : ces pistes augmentent le gain, pas la sécurité.

---

## Décisions et idées (2026-12-18)

- **Bugs K1 à K5 corrigés.**
  - K4 corrigé : l'enchâssement redevient réellement difficile (10 / 30 / 100).
  - K5 : le `chance = 0` évitait une division par zéro. Correction : `√max(valeur, 1)`. Une compétence à 0 monte comme une compétence à 1. Une compétence non apprise reste inutilisable. Le plafond est celui de la classe, ou 100 par défaut (500 pour l'artisanat), voir ch. 12.2. Le cas des écoles de magie à 0 des combattants est traité au ch. 12 (CL1).
- **Dureté conservée** (« pas un jeu de bisounours ») : un échec d'ajout d'emplacement ferme l'objet définitivement ; chaque ingrédient a 1 chance sur 2 d'être perdu à l'échec.
- **Artisanat rendu plus intéressant** : les cinq pistes de 7.8 sont retenues (exclusivités, qualité selon la marge, objets pour le royaume, commandes du roi, signature).

## Questions ouvertes

Aucune.
