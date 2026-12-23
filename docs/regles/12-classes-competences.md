# Livre des règles — Chapitre 12 : classes, compétences et sorts

Sources : dump de la base du 2013-10-02 (tables `classe`, `classe_requis`, `classe_permet`, `classe_comp_permet`, `comp_combat`, `comp_jeu`, `sort_combat`, `sort_jeu`, `grimoire`), `universite.php`, `create.php`, `index.php`, `inc/classe.inc.php`, `fonction/base.inc.php` (`augmentation_competence`), `fonction/competence.inc.php` (apprentissage).
Statut : 🟡 à discuter · 🟢 validé · 🔴 à changer

**Chapitre validé le 2026-12-23.**

Catalogue complet des classes : [donnees/classes-2013.csv](donnees/classes-2013.csv). Compétences et sorts : dans le dump ([donnees/starshine-2013-10-02.sql.bz2](donnees/starshine-2013-10-02.sql.bz2)).

---

## 12.1 L'arbre des classes 🟢

**39 classes sur 4 rangs**, plus « Nouveau joueur » (rang 0). À la création, on choisit **Combattant** ou **Magicien**.

| Branche | Rang 2 | Rang 3 | Rang 4 |
|---|---|---|---|
| Combattant | Voleur | Assassin | Ombre |
| | | Danseur élémentaire | Derviche |
| | Guerrier | Champion | Titan |
| | | Paladin | Templier |
| | Archer | Archer d'élite | Sniper |
| | | Archer noir | Prédateur |
| | Rôdeur | Pisteur | Dresseur |
| Magicien | Clerc | Prêtre | Sage |
| | Nécromancien | Grand nécromancien | Pestimancien |
| | Sorcier | Grand sorcier | Élémentaliste |
| | Druide oblaire | Druide anruth | Druide ollamh |
| | Invocateur | Grand invocateur | Conjurateur |
| | Dresseur de l'ombre | Arcaniste | Démoniste |

**Valeurs de 2016** : le 28 février 2016 (`sql/update_20160228.sql`), après le dump, ont été modifiés :
- les prérequis : dressage 75 → 80, incantation 135 → 150 ;
- les plafonds des hybrides de rang 4 (Templier, Derviche, Prédateur) : écoles de magie 350, incantation 400 ;
- le blocage : Guerrier 300, Derviche 400, Ombre 400.

Le catalogue importé appliquera ces mises à jour (voir [annexe des sources](annexe-sources.md)).

**Changer de classe** se fait à l'université d'une ville alliée. Il faut :
- être de la **classe précédente** ;
- avoir assez de **réputation** : 500 pour le rang 2, 3 000 pour le rang 3, 17 000 pour le rang 4 ;
- avoir des **compétences minimales** (ex. Guerrier : mêlée 150, esquive 100 ; Grand sorcier : incantation 350, élémentaire 200).

**Ce que donne la classe** :
- des **plafonds** de compétence (ex. Titan : mêlée 800) ;
- de **nouvelles compétences** (maîtrise de la dague, de l'arc, art du critique, survie face à un type de monstre…) ;
- des **techniques et sorts** offerts (ex. Voleur : coup sournois, dissimulation ; Élémentaliste : retour en ville de groupe) ;
- le **nombre de créatures** pour les dresseurs (2, 3 puis 4) ;
- le **facteur de magie** pour les hybrides (1,3).

## 12.2 Plafonds de compétence 🟢

- Une compétence listée par la classe plafonne à la valeur indiquée.
- Une compétence **non listée** plafonne à une valeur par défaut :
  - **100** pour le combat, la magie et le dressage ;
  - **500** pour l'artisanat, l'architecture, l'identification et la survie.
- Ainsi, un Guerrier peut monter la magie de la vie jusqu'à 100, ce qui suffit pour devenir Paladin (50 demandé).

## 12.3 Valeurs de départ et facteur de magie 🟢

- À la création, toutes les compétences valent **1**. Exception : un **Combattant** a **0** dans les trois écoles de magie.
- **Facteur de magie** : il multiplie les prérequis des sorts et leur coût en PA et en MP.
  - Combattant : 2 ;
  - Magicien : 1 ;
  - Paladin, Danseur élémentaire, Archer noir : 1,3.

## 12.4 Apprendre techniques et sorts 🟢

- Les **techniques** (combat et hors combat) et les **sorts** (combat et hors combat) s'achètent à l'école de combat ou de magie. Il faut une ville dont l'école a un **niveau suffisant**. Le prix est augmenté de la **taxe**.
- Prérequis d'un sort :
  - `incantation ≥ incantation demandée × facteur de magie` ;
  - `école ≥ arrondi(école demandée × facteur de magie × (1 − (affinité de la race − 5) / 10))`.
- Les sorts et techniques ont des **rangs** (soin 1, 2, 3…) : il faut connaître le rang précédent.
- Certains ne s'obtiennent **que par grimoire** (prérequis « 999 »). Les 63 **grimoires** s'achètent ou se trouvent. Ils apprennent un sort ou une technique, ou donnent quelques points de maîtrise.
- Catalogue :
  - 150 techniques de combat et 95 hors combat (distance, mêlée, esquive, blocage, dressage) ;
  - 196 sorts de combat et 164 hors combat (vie, mort, élémentaire).

---

## 12.5 Bugs repérés 🟢 (tous corrigés)

| # | Bug | Effet réel en jeu | Source |
|---|---|---|---|
| CL1 | Un Combattant a 0 dans les écoles de magie, et une compétence à 0 ne monte jamais (K5, ch. 7). Dans le code de 2013, aucun grimoire, quête, objet ni gemme ne les débloque | D'après le code seul, les 6 hybrides combattants (Paladin, Templier, Danseur élémentaire, Derviche, Archer noir, Prédateur) seraient inaccessibles. **Or ils existaient en jeu** (souvenir de l'utilisateur) : voir 12.7 | `create.php:418-430`, `base.inc.php:1640-1643`, table `grimoire` |
| CL2 | Achievement de rang : `unlock_achiev("rang_$rang")` avec `$rang` jamais défini | Les achievements de **rang 2, 3 et 4** (ids 98–100) n'étaient **jamais débloqués** | `universite.php:138` |
| CL3 | Prérequis : lecture d'une colonne `new` qui n'existe pas dans `classe_requis` | Sans effet, mais des avertissements | `universite.php:50` |
| CL4 | Nouvelles compétences de groupe : `switch` sans `break` | La valeur donnée est toujours 1 (sans effet aujourd'hui, toutes valent 1) | `universite.php:96-101` |
| CL5 | Données : Sage a deux plafonds en magie de la vie (500 et 550) | Le plafond dépend de l'ordre de lecture en base | table `classe_permet` |
| CL6 | Données : « Dresseur de lombre », « Archer d élite » | Noms abîmés (apostrophes perdues) | table `classe` |

## 12.6 Propositions 🟢 (A : choix 2 ; B à E retenues)

**A. Débloquer la magie des combattants (corrige CL1).** Trois choix possibles :

| | Règle | Effet |
|---|---|---|
| 1 | Le Combattant commence à **1** dans les écoles, comme le Magicien. Le facteur de magie 2 reste | Les hybrides deviennent accessibles par l'effort. La magie reste chère pour un combattant |
| 2 | Un **grimoire d'initiation** par école (vie, mort, élémentaire), vendu à l'université, met l'école à 1 | Même effet, mais c'est un choix conscient et payant |
| 3 | Rien ne change | Les 6 hybrides restent fermés |

Je recommande **2** : la voie hybride devient un vrai choix de parcours.

**B. Achievements de rang (CL2)** : débloqués au changement de classe. Les joueurs déjà de rang 2 à 4 ne sont pas concernés, puisque la partie repart de zéro.

**C. Données nettoyées (CL5, CL6)** : un seul plafond par compétence (550 pour le Sage), noms corrigés (« Dresseur de l'ombre », « Archer d'élite »).

**D. Seuils de réputation (P4)** : on garde les paliers 500 / 3 000 / 17 000. Un changement de classe est un choix ponctuel, pas une courbe : un seuil y a du sens.

**E. Équilibrage** : techniques et sorts sont importés tels quels. Le simulateur (ch. 2) compare ensuite les classes de même rang entre elles. Les écarts trop grands seront corrigés.

## 12.7 Comment les hybrides étaient-ils accessibles ? 🟢

L'utilisateur se souvient de ces classes en jeu, et les admins ne débloquaient rien à la main. L'historique git donne une partie de la réponse :

- **Avant janvier 2012**, devenir Paladin donnait **+10 en magie de la vie** (ligne `sort_vie+` de `classe_permet`, traduite « Apprend magie de la vie à »). L'école passait à 10, puis montait normalement.
- **Le 29 janvier 2012** (`sql/update_20120129.sql`) :
  - ce bonus est supprimé ;
  - le Paladin demande désormais 50 en magie de la vie ;
  - le Danseur élémentaire et l'Archer noir passent de 100 à 50 dans leur école.
  
  Les Paladins déjà en jeu gardaient leur école, mais un nouveau Guerrier ne pouvait plus en devenir un.
- **Danseur élémentaire et Archer noir** (créés en février 2010) demandaient dès le départ 100 dans une école de magie, sans bonus de ce genre. Le dépôt ne montre pas comment un combattant y arrivait.
  - Le plus probable : la base de production contenait des données absentes du dépôt et du dump de 2013 (une quête qui donne des points d'école, par exemple : le code des récompenses le permet, voir Q5 au ch. 8).
  - Le code a peut-être aussi changé entre-temps.

Dans tous les cas, la décision ci-dessous rend ces classes accessibles.

---

## Décisions et idées (2026-12-23)

- **Bugs CL1 à CL6 corrigés.**
- **Magie des combattants : choix 2.** Un **grimoire d'initiation** par école (vie, mort, élémentaire), vendu à l'université, met l'école à 1. Elle monte ensuite normalement, avec le facteur de magie 2.
- **Équivalent pour les magiciens : rien pour l'instant.** Les magiciens ne sont bloqués nulle part, puisqu'ils commencent à 1 partout. Le grimoire d'initiation ne sert donc qu'aux combattants.
- **Idée pour plus tard** : une lignée d'hybrides magiciens tournés vers le combat (ex. « mage de bataille », rangs 2 à 4), avec un grimoire d'initiation aux armes. Elle rendrait l'arbre symétrique. Reportée : il faut d'abord l'équilibre des 39 classes existantes, établi au simulateur.
- **B à E retenues** :
  - achievements de rang débloqués au changement de classe ;
  - données nettoyées ;
  - paliers de réputation 500 / 3 000 / 17 000 conservés ;
  - techniques et sorts importés tels quels puis équilibrés au simulateur.

## Questions ouvertes

Aucune.
