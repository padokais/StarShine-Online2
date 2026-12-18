# Livre des règles — Chapitre 8 : quêtes et achievements

Sources : `class/quete.class.php`, `class/quete_etape.class.php`, `class/quete_perso.class.php`, `journalier2-quetes.php`, `bureau_quete.php`, `sql/update_v09_quetes.sql` (catalogue des quêtes), `class/achievement*.php`, `class/perso.class.php` (compteurs, `unlock_achiev`), `class/titre.class.php`, `option.php`, `sql/update_2010*.sql` à `update_2013*.sql` (catalogue des achievements).
Statut : 🟡 à discuter · 🟢 validé · 🔴 à changer

**Chapitre validé le 2026-12-18.** Catalogue des achievements : voir [l'annexe](08-annexe-achievements.md).

---

## 8.1 Les quêtes 🟢

**Catalogue récupérable** : 320 quêtes dans `update_v09_quetes.sql`, avec leurs étapes et leurs textes :
- 200 quêtes de royaume, 119 individuelles, 1 de groupe ;
- 272 répétables, 48 non répétables ;
- fournisseurs : bureau des quêtes (275), quêtes spéciales liées aux PNJ (33), alchimiste (6), école de combat (4), taverne (2).

**Accès** :
- Le **roi achète** des quêtes avec le trésor (prix `star_royaume`). Elles deviennent disponibles au bureau des quêtes de la capitale pour tous les joueurs du royaume.
- Certaines quêtes sont réservées à des royaumes précis, ou proposées par un PNJ (alchimiste, école de combat, taverne).
- **Prérequis** possibles : quête déjà finie (ou non), avancement du tutoriel, classe, race, niveau, honneur, réputation.

**Étapes** : une quête a une ou plusieurs étapes. Une étape peut avoir des **variantes** : le joueur choisit une branche, ou la branche dépend de ses prérequis.

**Objectifs d'une étape** :

| Code | Objectif |
|---|---|
| M | tuer N monstres d'un type |
| J | tuer N joueurs selon la diplomatie (ex. joueurs d'un royaume en guerre) |
| O | rapporter N objets |
| L | trouver un objet |
| P | parler à un PNJ |
| C | atteindre une case |
| B | détruire un bâtiment |

**Collaboration** : solo, groupe (les kills du groupe comptent) ou royaume (les actions de tous les joueurs de la race comptent).

## 8.2 Récompenses 🟢

**Pour le joueur** : objet (précis, ou tiré au hasard), stars, expérience, honneur, réputation, points de compétence, recette d'alchimie, recette de forge, achievement. Une récompense peut être un **choix au hasard** parmi plusieurs, ou dépendre de prérequis.
- Stars : ×1,05 pour les nains, puis `× (1 + 2 % × rang du grade)`.
- Honneur : × buff « moral » éventuel.

**Pour le royaume** : stars, chacune des 7 ressources, points de victoire, objets au quartier général, et deux effets sur le monde (supprimer un type de monstre, supprimer un type de bâtiment).

## 8.3 Quête de royaume hebdomadaire 🟢 (modifiée, voir décisions)

- Chaque **lundi**, s'il n'y a pas de quête de royaume en cours : **1 chance sur 3** qu'une nouvelle apparaisse.
- Son niveau est le **niveau de référence du serveur** (`⌈avancement / 5⌉`), et il doit correspondre **exactement** au niveau de la première étape. Sinon, pas de quête cette semaine.
- Une seule quête de royaume à la fois, **commune à toutes les races** : c'est une course.
- Le premier qui la finit la termine **pour tout le monde**. Seul son groupe (de sa race) reçoit les récompenses de joueur ; son royaume reçoit les récompenses de royaume.

## 8.4 Achievements 🟢

**Fonctionnement** :
- Chaque achievement a un **compteur** (variable) et un **seuil**. Le compteur est mis à jour quand le joueur agit ; l'achievement est débloqué dès que le compteur atteint le seuil, une fois pour toutes.
- Certains sont débloqués d'un coup par un événement (tuer un boss, détruire une capitale, devenir roi…).
- Certains sont **secrets** : cachés tant qu'ils ne sont pas débloqués.
- Récompense : **un titre** affiché après le nom (« Machin dit le Maçon »), avec une forme féminine si le joueur l'a choisie. Purement cosmétique.

**Catalogue** : environ 93 achievements dans les fichiers SQL, et **195 dans le tableau de travail de 2013** fourni par l'utilisateur, qui fait référence (seuils plus récents, plus ~125 propositions non codées). Voir l'annexe. Exemples (seuils des fichiers SQL) :

| Famille | Exemples (seuil) |
|---|---|
| Combat JcJ | Killing Machine (1000 kills), La taille n'est rien (1000 kills de plus haut niveau), Come on get some (500 kills en défense), Haut Ratio (ratio > 5), Tuer N joueurs de chaque race (100) |
| Mort | Croque Mort (500 morts), C'est un beau jour pour mourir (10 morts dans la journée) |
| Monstres | Ennemi de Brigitte Bardot (10 000), Catastrophe écologique (20 000), boss : Couché le chien (Seigneur Loup-Garou) |
| Soutien | Life Note (1500 résurrections), Docteur Jekyll / Mister Hyde (2000 buffs / debuffs), Sparadrap (soins) |
| Royaume et guerre | Soldat du roi (100 batailles), All your base are belong to us (1000 drapeaux), Maginot (100 murs), I love the smell of napalm (détruire une capitale), Démocra-quoi ? (roi 1 an) |
| Artisanat | Chimiste (500 potions), Forgeron (1000 emplacements), Dufhandal (1000 gemmes) |
| Commerce et social | Commerçant, Contrebandier, Philanthrope, invitations de groupe, taverne |
| Secrets et clins d'œil | Leet (1337 PV), La réponse ultime (42 PV), Copy ninja (même script que l'adversaire), un par race |

---

## 8.5 Bugs repérés 🟢 (tous corrigés)

### Quêtes

| # | Bug | Effet réel en jeu | Source |
|---|---|---|---|
| Q1 | En fin de quête, la quête est ajoutée aux « quêtes finies » avec un identifiant **vide** | Les **quêtes non répétables pouvaient être refaites à l'infini**, avec leurs récompenses | `quete_etape.class.php:410-415` |
| Q2 | Les prérequis de **classe sont inversés**, et ceux de **race** ne marchent pas (test sur un texte au lieu d'une liste) | Une quête réservée à une classe était proposée à toutes les **autres**. Les restrictions de race étaient ignorées ou bloquaient tout le monde | `quete.class.php:253-263` |
| Q3 | Le maximum d'un objectif utilise `=` au lieu de `==` | Dans une étape à plusieurs objectifs, tous prennent le seuil du **premier** | `quete_perso.class.php:238` |
| Q4 | Propagation de la quête de royaume : `$this` dans une fonction statique, colonne inexistante | Le passage à l'étape suivante pour les autres joueurs du royaume **plantait** | `quete_perso.class.php:316-325` |
| Q5 | Récompense en points de compétence : le `switch` porte sur la valeur au lieu du nom | Les gains en mêlée, esquive, etc. **ne s'appliquaient pas correctement** | `quete_etape.class.php:329` |
| Q6 | Récompense « recette d'alchimie » : variables inexistantes | La recette n'était **jamais donnée** | `quete_etape.class.php:380-392` |
| Q7 | Récompense « achievement » : variable `$joueur` inexistante | **Erreur**, l'achievement n'était pas débloqué | `quete_etape.class.php:405` |
| Q8 | Les récompenses de groupe ne sont pas codées (« à faire ») | **Aucun gain de groupe** | `quete_etape.class.php:427` |
| Q9 | `avance()` modifie une copie et ne sauve rien | Parler à un PNJ par ce chemin **ne faisait pas avancer** la quête | `quete_perso.class.php:162-184`, `pnj.inc.php:20` |
| Q10 | Quête de royaume : niveau exigé **exactement égal** au niveau de référence | Beaucoup de semaines sans quête alors que le catalogue en avait | `quete.class.php:371-377` |

### Achievements et titres

| # | Bug | Effet réel en jeu | Source |
|---|---|---|---|
| A1 | 9 compteurs **jamais alimentés** : `craft_potion`, `duree_roi`, `kill_poing`, `mort_jour`, `objets_echanges_ennemis`, `structure_degats`, `structure_hp`, `suicide_morbide`, `hp_1/42/666/1337` | **12 achievements impossibles à débloquer** : Chimiste, Démocra-quoi ?, Adrienne !, C'est un beau jour pour mourir, Contrebandier, Demolition Man, Bob le bricoleur, My art is bang, Leet, God's busy, La réponse ultime, Last stand | recherche dans tout le code |
| A2 | Choix du titre : aucune vérification que l'achievement est débloqué ; valeur de l'adresse insérée telle quelle dans la base | **N'importe quel titre** pouvait être pris, et faille d'injection SQL | `option.php:34`, `titre.class.php:45-60` |
| A3 | Le ratio kills/morts n'est recalculé qu'à chaque kill, pas à chaque mort | « Haut Ratio » obtenu sur un ratio déjà dépassé | `perso.class.php:290-296` |
| A4 | Chaque gain de stars relit les achievements en base (3 requêtes ou plus) | Lenteur | `perso.class.php:270` |

## 8.6 Seuils à lisser (principe P4) 🟢 (propositions retenues)

| Où | Seuil actuel | Piste |
|---|---|---|
| Récompenses de la quête de royaume | tout pour le groupe du finisseur, rien pour les autres | part des récompenses selon la **contribution** de chaque joueur (kills, objets rapportés), le finisseur gardant un bonus |
| Apparition de la quête de royaume | 1 chance sur 3 le lundi, niveau exact | niveau le plus proche ; probabilité qui augmente avec les semaines sans quête (ex. `1 − (2/3)^(semaines + 1)`) |
| Seuils démesurés | Sparadrap : 9 999 999 PV soignés ; Allo maman bobo : 500 000 sorts de soin | recalibrer sur une partie réelle (simulateur) |

---

## 8.7 Quêtes à paliers 🟢

Constat de l'époque : on refaisait « tuer 10 lézards » en boucle, alors que cela ne rapportait plus rien.

Nouvelle règle pour les quêtes répétables de chasse ou de collecte :
- Une quête se fait **au plus 10 fois** à son palier. Ensuite, elle passe au palier suivant : **10 → 25 → 50 → 100** (lézards, objets…).
- Les récompenses sont **proportionnelles à la quantité** : le palier 25 rapporte 2,5 fois le palier 10. Le gain par lézard reste le même, la quête rapporte toujours un peu mais devient longue.
- Au palier 100, la quête reste répétable sans limite.
- L'avancement des paliers est propre à chaque joueur et à chaque quête.

---

## Décisions et idées (2026-12-18)

- **Bugs Q1 à Q10 et A1 à A4 corrigés.** Les 12 achievements jamais débloquables sont codés.
- **Quête de royaume** :
  - récompenses **partagées selon la contribution** de chaque joueur (kills, objets rapportés), avec un bonus pour celui qui la termine ;
  - niveau le plus proche du niveau de référence (et non plus exact) ;
  - chance d'apparition qui augmente avec les semaines sans quête : `1 − (2/3)^(semaines sans quête + 1)`, soit 33 %, 56 %, 70 %, 80 %…
- **Seuils démesurés** recalibrés ; le tableau de 2013 sert de base.
- **Achievements : titres purement cosmétiques.**
- **Catalogue** : le tableau de 2013 de l'utilisateur fait référence ([annexe](08-annexe-achievements.md), [CSV](donnees/achievements-2013.csv)).
- **Quêtes à paliers** (8.7).

## Questions ouvertes

1. Annexe : d'accord avec le classement des propositions (faisables / chapitres à venir / non transposables) ?
2. Annexe : on renomme les quelques noms et titres listés en C ?
