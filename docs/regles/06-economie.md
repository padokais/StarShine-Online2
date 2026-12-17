# Livre des règles — Chapitre 6 : économie

Sources : `journalier4.php` (production, famine), `inc/ressource.inc.php`, `journalier2-royaumes.php` (entretien), `class/royaume.class.php` (consommation), `hotel.php`, `class/objet_invent.class.php` (mise en vente), `roi/bourse.php`, `journalier2-encheres.php`.
Statut : 🟡 à discuter · 🟢 validé · 🔴 à changer

**Chapitre validé le 2026-12-17** (courbe de famine à confirmer).

---

## 6.1 Les ressources 🟢

Deux économies séparées :
- **Joueurs** : les **stars** (chasse, ventes, quêtes), dépensées en ville (objets, sorts, compétences, téléportation, taverne…).
- **Royaumes** : un **trésor en stars** et **7 ressources** (pierre, bois, eau, sable, charbon, essence magique, nourriture), utilisées pour construire (ch. 5) et nourrir la population.

**Recettes du trésor** : taxes (chasse, hôtel des ventes, boutiques de la ville, téléportation…), production des cases, routes (stars), mines, vente à la bourse.

## 6.2 Production quotidienne 🟢

Chaque jour, chaque royaume produit selon les **cases qu'il contrôle**. Par **paquet de 10 cases** d'un même terrain (arrondi à l'inférieur) :

| Terrain | Pierre | Bois | Eau | Sable | Nourriture | Charbon | Essence | Stars |
|---|---|---|---|---|---|---|---|---|
| Plaine | 4 | 5 | 6 | 2 | 6 | 1 | 0 | 0 |
| Forêt | 2 | 8 | 5 | 0 | 4 | 2 | 3 | 0 |
| Désert | 7 | 0 | 0 | 10 | 2 | 2 | 5 | 0 |
| Montagne | 9 | 4 | 3 | 6 | 2 | 1 | 1 | 0 |
| Marais | 1 | 2 | 1 | 3 | 3 | 4 | 8 | 0 |
| Terre maudite | 3 | 3 | 0 | 2 | 2 | 8 | 5 | 0 |
| Glace | 1 | 1 | 10 | 0 | 3 | 2 | 6 | 0 |
| Route | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 40 |

**Mines** (extracteurs posés près d'un bourg) : `production × ressources de base de la case` (×5, ×10, ×20 selon le niveau), éventuellement spécialisées sur une seule ressource. Modifiées par les buffs et débuffs de production. Une mine **sapée** ne produit rien. Une mine dont le bourg a disparu est détruite.

## 6.3 Nourriture et famine 🟢

**Consommation** d'un royaume = `production mondiale de nourriture × facteur de stock × (cases du royaume / cases contrôlées au total)`.
- Facteur de stock = `stocks mondiaux / (2 × cases contrôlées)`, borné entre **0,7 et 1,5**. Plus le monde a de réserves, plus on consomme.
- La consommation réelle s'approche de la théorique d'au plus **+25 / −50 par jour**.

**Famine** : si le stock ne couvre pas la consommation, le stock tombe à 0 et tous les habitants subissent le débuff **Famine** : **HP et MP max réduits de X %**.
- Cible = `min(⌊50 × manque / consommation⌋, 25)` : 25 % au maximum, atteint quand il manque la moitié de la nourriture.
- Le débuff s'approche de la cible progressivement (formule en arc tangente). Il démarre à 3 % au plus.
- Royaume de nouveau nourri : **−3 % par jour**.
- Le roi peut lever la famine avec des points de victoire (ch. 5).

## 6.4 Entretien 🟢 (voir ch. 4.7)

Rappel : entretien quotidien des bâtiments de ville puis des constructions × facteur d'entretien. Bâtiments de ville impayés : inactifs, avec une dette qui grossit de la moitié de l'entretien chaque jour. Constructions impayées : perdent des HP jusqu'à destruction.

## 6.5 Hôtel des ventes (entre joueurs) 🟢

Dans chaque capitale, **fermé aux joueurs dont la race est en guerre ou pire** avec le royaume (ch. 4).

- **Mettre en vente** : prix au plus **10 × le prix de revente en boutique**. Le vendeur paie **tout de suite** la taxe du royaume (selon la diplomatie, ch. 4.3), **non remboursée** s'il retire l'objet.
- **Offre d'achat** : un joueur dépose une offre (objet, prix unitaire, quantité) et paie d'avance prix + taxe. Un vendeur peut y répondre.
- Les annonces **n'expirent jamais**.

## 6.6 Bourse aux ressources (entre royaumes) 🟢

- Un roi met en vente un lot de ressources à un prix. Les autres royaumes peuvent **acheter immédiatement** ou faire une **contre-offre**. Plusieurs royaumes au même prix **se partagent** le lot.
- Chaque nuit :
  - un lot avec acheteur est **attribué** ;
  - un lot sans acheteur voit son **prix baisser** : `× 1 / (1,15 + √(prix unitaire) / 10)`, au moins −10 stars ;
  - le **jeu peut racheter** le lot, avec une chance qui augmente quand le prix approche du prix de rachat, `0,2 × quantité / √(1 + stock mondial / 100 000)`.
- Le jeu vend aussi des ressources (stock du royaume « neutre ») à `quantité × (5 + 50 / √(1 + stock mondial / 100 000))`. Plus le monde a de stock, moins c'est cher.

Ces formules sont déjà continues : elles respectent P4.

---

## 6.7 Bugs repérés 🟢 (tous corrigés)

| # | Bug | Effet réel en jeu | Source |
|---|---|---|---|
| E1 | Les buffs de production sont lus au mauvais endroit (sur le type de bâtiment au lieu de la construction) | **Les buffs et débuffs de production des mines n'ont jamais eu d'effet**, ni les améliorations du roi, ni les sabotages ennemis | `journalier4.php` (calcul de `$buff`) |
| E2 | À l'achat, le vendeur payé est celui indiqué **dans l'adresse de la page**, pas celui de l'annonce | Un acheteur pouvait **se payer lui-même** : **objets gratuits**, ou détournement des stars vers un autre joueur | `hotel.php:80` |
| E3 | Offre d'achat : prix et quantité non vérifiés ; taxe payée pour chaque exemplaire mais versée au royaume pour un seul | Un prix ou une quantité **négatifs créent des stars**. Une partie des taxes disparaît | `hotel.php:166-190` |
| E4 | Retrait d'une offre d'achat : la recherche ne cherche que les ventes, et lit un champ « nombre » inexistant | **Impossible de retirer une offre d'achat** : les stars restaient bloquées | `hotel.php:199-225` |
| E5 | Bourse : le nom de la ressource vient de l'adresse et part tel quel dans la base ; le stock du vendeur n'est pas vérifié | Faille de sécurité (injection), et vente possible de ressources qu'on n'a pas | `roi/bourse.php:45-65` |
| E6 | Bourse : l'annulation ne vérifie pas le propriétaire, et rend les ressources au mauvais royaume. L'achat immédiat paie le champ « acheteur » au lieu du vendeur | Un roi pouvait **annuler les ventes des autres**. Les stars d'une vente immédiate **n'allaient pas au vendeur** | `roi/bourse.php:107-113, 150` (le second point est à revérifier : le code de la bourse est confus) |
| E7 | Famine : la mise à jour retire 1 point même quand la cible est atteinte | Le débuff oscille autour de sa cible au lieu de s'y stabiliser | `journalier4.php:295` |

Plus généralement, ces pages lisaient les paramètres de l'adresse sans contrôle (injections SQL). La réécriture règle ce problème partout (formulaires validés, requêtes paramétrées).

## 6.8 Seuils à lisser (principe P4) 🟢 (décisions ci-dessous)

| Où | Seuil actuel | Piste |
|---|---|---|
| Production par paquets de 10 cases | 9 cases de forêt = 0, 10 = 1 paquet | **production à la case** (`cases × gain / 10`), fractions cumulées d'un jour sur l'autre |
| Facteur de stock (consommation) | coupé net à 0,7 et 1,5 | même approche douce des bornes que le facteur d'entretien (ch. 4.9) |
| Famine | cible `min(⌊50 × manque⌋, 25)`, coupure à 25 % | courbe qui tend vers 25 % : `25 × (1 − e^(−2 × manque / consommation))` |
| Taxe de mise en vente | perdue si on retire l'objet | à discuter : remboursement partiel ? |

---

## Décisions et idées (2026-12-17)

- **Bugs E1 à E7 corrigés.**
- **Production : par paquets de 10 cases, inchangée.** 10 cases ou rien : choix de jeu, pas un seuil à lisser.
- **Famine : dureté voulue** (il y a toujours au moins un royaume en famine), mais **évolution bien lissée** :
  - cible lissée : `25 × (1 − e^(−2 × manque / consommation))` ;
  - **le malus s'approche de sa cible de 30 % de l'écart chaque jour**, à la hausse comme à la baisse (cible 0 quand le royaume est nourri). Cette règle remplace la formule en arc tangente (bug E7) et le −3 % par jour fixe ;
  - malus arrondi au dixième, retiré sous 0,5 %.
- **Facteur de stock** (consommation) : bornes 0,7 et 1,5 approchées en douceur, comme le facteur d'entretien.
- **Hôtel des ventes** : annonces et offres d'achat **expirent après 30 jours** (l'objet ou les stars reviennent au propriétaire). Au retrait, **la moitié de la taxe est remboursée** (proposition).
- **Bourse interdite entre royaumes en guerre ou pire**, comme l'hôtel des ventes.

### Courbes de famine proposées 🟡

Cible selon la part de nourriture manquante :

| Manque | 5 % | 10 % | 25 % | 50 % | 100 % |
|---|---|---|---|---|---|
| Ancien | 2 % | 5 % | 12 % | 25 % | 25 % |
| Nouveau | 2,4 % | 4,5 % | 9,8 % | 15,8 % | 21,6 % |

Sortie de famine depuis 25 % (royaume de nouveau nourri) :

| Jour | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| Ancien (−3/jour) | 25 | 22 | 19 | 16 | 13 | 10 | 7 | 4 |
| Nouveau (−30 % de l'écart) | 25,0 | 17,5 | 12,2 | 8,6 | 6,0 | 4,2 | 2,9 | 2,1 |

La sortie est plus rapide au début et plus douce à la fin. L'entrée suit la même règle : un royaume ne passe pas de 0 à 25 % en une nuit.

## Questions ouvertes

1. Courbes de famine ci-dessus : OK ? (On peut régler la vitesse : 30 % de l'écart par jour.)
2. Remboursement de la moitié de la taxe au retrait d'une annonce : OK ?
