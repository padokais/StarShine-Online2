# Livre des règles — Chapitre 4 : royaumes et diplomatie

Sources : `class/royaume.class.php`, `roi/diplomatie.php`, `roi/taxe.php`, `vie_royaume.php`, `journalier2-royaumes.php`, `journalier2-elections.php`, `journalier2-grades.php`, `grade.php`, `class/objet_royaume.class.php`.
Statut : 🟡 à discuter · 🟢 validé · 🔴 à changer

**Chapitre validé le 2026-12-17.**

Ce chapitre couvre l'organisation politique. Les bâtiments, le combat de siège et l'économie des ressources feront l'objet de chapitres séparés.

---

## 4.1 Un royaume par race 🟡

- Chaque race a **son royaume**, sa capitale, ses rois et sa diplomatie. Le royaume n° 0 est « Neutre ».
- Le royaume possède un **trésor en stars**, des **ressources** (pierre, bois, eau, sable, charbon, essence magique, nourriture) et des **cases** de territoire.
- **Habitants actifs** : personnages de la race connectés dans la semaine, au-dessus d'un niveau de référence.

### Facteur d'entretien : la régulation de la population

Un royaume très peuplé paie plus cher l'entretien de ses bâtiments, un royaume dépeuplé moins cher.

- Référence = moyenne de (moyenne géométrique des habitants actifs des races) et (moyenne des 3 royaumes les moins peuplés).
- **Facteur théorique = habitants actifs / référence**, borné entre **0,3 et 3**.
- Le facteur réel s'en rapproche chaque jour d'au plus **+0,05** ou **−0,1**.
- Tous les entretiens de bâtiments sont multipliés par ce facteur.

## 4.2 Diplomatie 🟡

Onze relations, de 0 à 10 (voir chapitre 3) : alliance fraternelle, alliance, paix durable, paix, en bons termes, **neutre**, mauvais termes, guerre, guerre durable, ennemis, ennemis éternels.

- **Dégrader** une relation (vers la guerre) : **décision unilatérale** du roi ou du ministre militaire.
- **Améliorer** une relation : **demande** à l'autre royaume, éventuellement accompagnée de **stars offertes**, à accepter ou refuser.
- Une relation ne bouge que d'**un cran à la fois**.
- **Verrou après changement** : `2^|5 − nouvelle relation|` jours.

| Nouvelle relation | Neutre | ±1 | ±2 | ±3 | ±4 | Extrêmes (0 ou 10) |
|---|---|---|---|---|---|---|
| Verrou | 1 j | 2 j | 4 j | 8 j | 16 j | 32 j |

- **Limites prévues** : au plus 1 alliance fraternelle et 3 alliances (fraternelles comprises). Au plus 1 « ennemis éternels » et 3 « ennemis » (éternels compris). *Voir bug R2.*
- Il faut être en ville (ou dans un bourg ou fort avec bonus « royaume ») et vivant pour agir.

Effets de la diplomatie : XP et honneur PvP (ch. 3), crime (ch. 3), taxes (4.3), accès aux villes (fermées à partir de « guerre »), pose de drapeaux (4.6).

## 4.3 Taxes 🟡

- Le roi fixe un **taux de taxe** (en %), modifiable de **±3 points** à la fois.
- La taxe s'applique aux gains des joueurs **sur le territoire du royaume** (stars de chasse, entre autres), et va dans son trésor.
- Taux réellement appliqué selon la relation entre le joueur et le royaume :

| Relation | Son royaume | Alliance frat. | Alliance | Paix durable | Paix | Bons termes | Neutre | Mauvais termes | Guerre et pire |
|---|---|---|---|---|---|---|---|---|---|
| Taxe appliquée | taux / 4 | taux / 4 | taux / 3 | taux / 3 | taux / 2 | taux / 2 | taux / 1,5 | taux plein | **0** |

## 4.4 Pouvoir : roi, ministres, élections, révolution 🟡

**Rangs** : roi (6), ministres (1), puis grades militaires selon l'honneur (voir 4.5).

**Le roi et ses deux ministres** (économie, militaire) :
- Le roi décide de la diplomatie, des taxes, des constructions et de la gestion du royaume. Le ministre militaire peut gérer la diplomatie.
- Le roi peut se téléporter une fois par semaine (remis à zéro le lundi).

**Élections** :
- Chaque candidat présente un **programme**, ses **deux ministres**, la **durée de son mandat** (en mois) et le **mode de succession** :
  - **Universel** : tous les habitants votent. Le plus de voix gagne ; à égalité, le plus d'honneur.
  - **Nomination** : le roi sortant désigne son successeur.
- L'élection a lieu le 1ᵉʳ du mois. Mandat d'un mois décidé après le 12 : décalé au mois suivant.

**Révolution** :
- N'importe quel habitant peut déclencher une révolution, votée le 1ᵉʳ du mois suivant.
- **Vote pondéré par le niveau** du votant.
- Si « pour » > « contre » : roi et ministres destitués, nouvelle élection universelle le mois suivant.

**Nouveau : élection obligatoire** (proposition de l'utilisateur, détail 🟡)
- **Congé déclaré** : le roi peut déclarer une absence (vacances) de **30 jours au plus**. Le ministre de l'économie (à défaut, le ministre militaire) assure l'intérim avec les pleins pouvoirs. Pas d'élection.
- **Intérim automatique** : sans connexion ni congé déclaré depuis **14 jours**, l'intérim démarre de lui-même.
- **Roi absent** : après **30 jours** sans connexion (ou à la fin d'un congé non suivi d'un retour), **élection universelle** le 1ᵉʳ du mois suivant.
- **Contestation répétée** : si une révolution est lancée **2 mois de suite**, même si elle échoue, une **élection universelle** a lieu le mois suivant.
- Dans les deux cas, le mode « nomination » choisi par le roi sortant est ignoré.

## 4.5 Grades militaires et crime 🟡

Chaque **lundi** :
- **Grades** : les habitants actifs dans la semaine sont classés par **honneur**. Chaque grade a un **nombre de places limité** (`2^facteur`) et un **honneur minimum**. On remplit les grades du plus élevé au plus bas. Les grades donnent des bonus (et l'accès à des fonctions, ex. pose de bâtiments).
- **Crime** : −1 point de crime pour chaque personnage.
- **Terrains à vendre** : 1 terrain (5 000 stars) mis aux enchères par tranche de 500 cases contrôlées par le royaume.

## 4.6 Territoire 🟡

- **Drapeau** : posé par un joueur sur une case **neutre**, ou appartenant à un royaume en **guerre ou pire** avec le sien. Le « petit drapeau » ne se pose que sur une case neutre.
- **Durée de pose** = `temps de construction × distance à la capitale`, avec un minimum. Plus on s'éloigne de chez soi, plus c'est long, et plus l'ennemi a le temps de le détruire.
- Une fois posé, le drapeau fait passer la case au royaume.
- **Bourgs et forts** : distance minimale à une capitale (5 cases pour un bourg, 7 pour les autres). Les forts servent de point de résurrection.
- **Capitale** : 30 000 HP. Rasée, elle se reconstruit après un délai (les bâtiments de ville sont remis à 1 000 HP).
- **Points de victoire** : chaque jour, +1 par case d'un type particulier contrôlée, plus des points liés aux bâtiments et actions.

## 4.7 Entretien et nourriture 🟡

Chaque jour :
- **Entretien des bâtiments de ville**, puis des **constructions hors ville**, payé en stars par le trésor (× facteur d'entretien).
- **Si le trésor ne suffit pas** : les bâtiments de ville deviennent **inactifs** avec une dette, et les constructions hors ville **perdent des HP** jusqu'à destruction.
- **Nourriture** : la consommation du royaume dépend de son nombre de cases et de la production mondiale de la veille. La consommation réelle s'ajuste chaque jour d'au plus +25 / −50.

---

## 4.8 Bugs repérés 🟢 (tous corrigés)

| # | Bug | Effet réel en jeu | Source |
|---|---|---|---|
| R1 | La seconde passe du calcul d'entretien repart du trésor **d'avant** l'entretien de la ville, puis l'écrase | **L'entretien des bâtiments de ville n'était jamais débité** du trésor (seul celui des constructions hors ville l'était). Pourtant les bâtiments pouvaient quand même passer inactifs en cas de déficit | `journalier2-royaumes.php` |
| R2 | Variable `$new_diplo` jamais définie | **Les limites d'alliances et d'ennemis n'ont jamais été appliquées** : on pouvait avoir autant d'alliances fraternelles ou d'ennemis éternels qu'on voulait | `roi/diplomatie.php:60, 105` |
| R3 | Mélange de `$_GET['race']` et `$race` pour le verrou de dégradation | Le **verrou de durée** après une dégradation n'est pas fiable (mal vérifié, mal enregistré chez l'autre royaume) | `roi/diplomatie.php:93-136` |
| R4 | Moyenne géométrique calculée avec un exposant fixe de 1/11, alors que seules les races ayant des actifs sont comptées | Quand des races sont vides, la référence s'effondre et **les facteurs d'entretien explosent**, précisément dans la situation de fin de vie du jeu | `royaume.class.php:192-202` |

## 4.9 Seuils lissés (principe P4) 🟡 (lissage accepté, courbes à valider)

### Facteur d'entretien : bornes atteintes progressivement

Avec `r = habitants actifs / référence` et `x = ln r` : `facteur = exp(B × tanh(x / B))`, avec `B = ln 3` si r > 1 et `B = ln(1/0,3)` si r < 1. Pente 1 autour de r = 1 (un royaume normal paie le prix normal), puis approche douce de 0,3 et de 3. Le rapprochement quotidien (+0,05 / −0,1) est conservé.

| r | 0,1 | 0,2 | 0,5 | 0,8 | 1 | 1,25 | 1,5 | 2 | 3 | 5 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Ancien | 0,3 | 0,3 | 0,5 | 0,8 | 1 | 1,25 | 1,5 | 2 | 3 | 3 | 3 |
| Nouveau | 0,32 | 0,35 | 0,53 | 0,8 | 1 | 1,25 | 1,47 | 1,85 | 2,31 | 2,68 | 2,9 |

Calculé une fois par jour et par royaume : aucun coût.

### Taxe selon la relation : progression régulière, 0 en guerre

`fraction = 0,25 + 0,75 × (d / 6)²` pour une relation d de 0 (alliance fraternelle) à 6 (mauvais termes). Son propre royaume : comme l'alliance fraternelle.

| Relation | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 et plus |
|---|---|---|---|---|---|---|---|---|
| Ancien | 1/4 | 1/3 | 1/3 | 1/2 | 1/2 | 2/3 | 1 | 0 |
| Nouveau | 0,25 | 0,27 | 0,33 | 0,44 | 0,58 | 0,77 | 1 | 0 |

**À partir de « guerre », la taxe reste à 0** : ce n'est pas un seuil numérique mais une règle du jeu. On ne commerce pas avec un royaume en guerre, et le code le confirme (hôtel des ventes fermé à partir de la relation 7, `hotel.php:46`). Table de 11 valeurs précalculée.

### Crime : −1 point par semaine, inchangé 🟢

Proposition de décroissance proportionnelle **refusée** : un gros criminel ne doit pas être blanchi plus vite. On garde −1 point par semaine.

---|---|---|---|---|---|---|---|
| Ancien (part de 20) | 20 | 19 | 18 | 16 | 14 | 12 | 10 |
| Nouveau (part de 20) | 20 | 17,5 | 15,2 | 11,4 | 8,3 | 5,8 | 3,7 |

---

## 4.10 Ton idée : nombre de races selon la population 🟡

Constat de fin de vie : avec peu de joueurs, certaines races étaient dépeuplées.

Le jeu avait déjà un **mécanisme de compensation** (facteur d'entretien), mais il ne règle pas le problème de fond : un royaume à 2 joueurs ne peut ni élire un vrai gouvernement, ni tenir son territoire.

Pistes retenues : **1 et 2 combinées**. La fusion (3) est écartée.

1. **Ouverture progressive** : le jeu démarre avec un petit nombre de races (ex. 4 à 6, bien réparties sur la carte et en diplomatie), et une nouvelle race ouvre quand la moyenne d'actifs par race dépasse un seuil. Pour éviter le va-et-vient, une race ouverte ne ferme pas (ou seulement après une longue période vide).
2. **Fermeture à la création** : toutes les races existent, mais une race pleine (au-delà de X % des actifs) n'est plus proposée aux nouveaux joueurs.
3. ~~**Fusion**~~ (écartée) : des races proches (ex. humains et humains noirs, elfes des bois et hauts elfes) partagent un royaume tant que la population est faible.

---

## Décisions et idées (2026-12-17)

- **Bugs R1 à R4 corrigés** : l'entretien des villes est réellement payé, les limites d'alliances et d'ennemis s'appliquent, le verrou de dégradation est fiable, la référence de population ne compte que les races ouvertes.
- **Lissage validé** pour l'entretien et la taxe (4.9). **Crime : −1 par semaine conservé.**
- **Élection obligatoire** si le roi est absent ou si une révolution est lancée 2 mois de suite (4.4).
- **Races** : ouverture progressive + fermeture à la création. Pas de fusion.
- **Points de victoire** : servaient, selon les souvenirs de l'utilisateur, à **désigner un royaume vainqueur et terminer la partie** (logique de saisons). Règle de fin de partie à définir dans un chapitre dédié.
- **Taxe à 0 en guerre** : conservée, cohérente avec l'interdiction de commercer avec un royaume en guerre.

### Régulation des races 🟢

**4 races au démarrage** (validé).

**Ne compter que les vrais joueurs** (contre les inscriptions-désinscriptions) :
- Un joueur compte comme **actif** s'il a un compte de plus de **14 jours**, un niveau minimal (ex. 3) et au moins une connexion sur **4 jours différents** dans les 14 derniers jours.
- L'ouverture d'une race se décide sur la **moyenne des 4 dernières semaines**, pas sur un pic.
- **Changement de race** : impossible pendant 30 jours après la création, puis coûteux **en stars du jeu** (jamais en argent réel, voir P6). Recréer un personnage efface tout (pas de retour gratuit).
- **Un seul personnage par compte, un seul compte par personne** (règle de SSO, rappelée par l'utilisateur le 2026-12-23) :
  - l'**adresse IP** de chaque connexion est enregistrée ;
  - deux comptes qui jouent depuis la **même adresse IP** (famille, colocation, internat…) doivent en **demander l'accord** aux admins. Tant que l'accord n'est pas donné, le second compte ne peut pas jouer depuis cette adresse ;
  - les admins voient des **alertes** quand un multicompte est suspecté : même IP sans accord, même navigateur, connexions qui alternent entre deux comptes, comptes qui ne se croisent jamais mais se donnent des objets ou des stars ;
  - la sanction reste une décision humaine. C'est un frein, pas une barrière (VPN) : la modération reste nécessaire.
  - Les IP sont des données personnelles : conservées pour la seule lutte contre le multicompte, effacées au bout d'un délai fixé (ex. 6 mois), et mentionnées dans les conditions d'utilisation.

**Ouverture et fermeture** :
- Une nouvelle race ouvre quand la moyenne (sur 4 semaines) dépasse **15 actifs par race ouverte**. Une race ouverte ne ferme jamais.
- Une race n'est plus proposée aux nouveaux joueurs au-delà de **1,3 ×** la moyenne, et redevient disponible sous **1,1 ×**.

**Carte** :
- Le territoire d'une race fermée est une **zone neutre** : chacun peut y chasser et y poser des drapeaux, ce qui évite qu'une race soit isolée derrière des territoires vides.
- Les **4 races de départ sont tirées au hasard** à chaque partie.
- **Les positions des capitales ne sont pas figées** : elles changent à chaque partie, et sont choisies pour être bien réparties sur la carte (pas de race isolée dans un coin). Les terrains favoris de chaque race (−1 PA, ch. 1) doivent rester présents autour de sa capitale : contrainte pour le chapitre « carte ».
- Quand une race ouvre, sa capitale apparaît, et les drapeaux posés par d'autres royaumes autour de sa capitale (rayon à définir) redeviennent neutres.
- Évolution plus large de la carte (routes, passages, refonte des zones isolées) : à traiter dans un chapitre « carte ».

## Questions ouvertes

Aucune. Chapitre validé, à l'exception des détails renvoyés aux chapitres « carte », « bâtiments et sièges » et « fin de partie ».
