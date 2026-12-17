# Livre des règles — Chapitre 5 : bâtiments et sièges

Sources : `class/construction.class.php`, `class/placement.class.php`, `class/entitenj_constr.class.php`, `class/construction_ville.class.php`, `class/entite_cap.class.php`, `class/arme_siege.class.php`, `fonction/base.inc.php` (recupbatiment), `class/entite.class.php`, `attaque.php`, `architecture.php`, `roi/boutique_militaire.php`, `roi/point_victoire.php`, `journalier2-royaumes.php`, `sql/update_*`.
Statut : 🟡 à discuter · 🟢 validé · 🔴 à changer

**Chapitre validé le 2026-12-17** (sauf le catalogue de l'annexe, à compléter).

Ce chapitre couvre les bâtiments de ville, les constructions sur la carte (bourgs, forts, tours, mines), les armes de siège, l'attaque des capitales et les points de victoire. L'économie des ressources (production, mines, marché) aura son propre chapitre.

---

## 5.1 Bâtiments de ville 🟢

Chaque capitale possède des bâtiments à niveaux (mur, dresseur, enchanteur, forgeron, armurerie, écoles de combat et de magie…). Le roi les améliore avec les stars du royaume.

| Mur | Coût | Entretien / jour | HP |
|---|---|---|---|
| Pas de défense | 0 | 0 | 0 |
| Palissade | 1 000 | 10 | 1 000 |
| Mur | 2 000 | 20 | 2 000 |
| Mur fortifié | 4 000 | 40 | 4 000 |
| Muraille | 8 000 | 80 | 8 000 |

Les autres bâtiments suivent le même schéma (ex. dresseur : 500 / 1 000 / 2 000 / 4 000 stars, 2 000 à 8 000 HP). Le niveau du bâtiment fixe ce qu'on trouve en ville (niveau des objets, sorts, compétences).

- **Entretien** quotidien × facteur d'entretien (ch. 4). Trésor insuffisant : bâtiment **inactif** avec une dette.
- **Mur** : donne la protection physique de la capitale, `PP = 250 × niveau² + 1 000 × niveau` (100 si le mur est inactif), et ses caractéristiques, `30 + 5 × niveau`.

## 5.2 Constructions sur la carte 🟢

Achetées par le roi à la **boutique militaire** (stars + ressources, × facteur d'entretien), stockées au dépôt du royaume, puis **posées par un joueur** qui les transporte (encombrement).

| Type | Rôle |
|---|---|
| **Drapeau** | Prend la case (ch. 4.6) |
| **Bourg** (bourgade…) | Gestion du royaume, téléportation, poste, taverne, écurie, quêtes selon le niveau. Limite : `⌈cases du royaume / 250⌉` bourgs. Distance minimale de 5 cases à une capitale |
| **Fort** (poste avancé, fortin, fort) | Point de **résurrection**, gestion du royaume, bonus de défense (esquive, PP, PM) aux défenseurs présents. Distance minimale de 7 cases |
| **Tour** (tour de guet…) | **Vision** sur la carte, bonus de portée et d'incantation aux défenseurs |
| **Mine** (extracteur I à III) | Production de ressources (×5, ×10, ×20 les ressources de base de la case) |
| **Arme de siège** (bélier, catapulte, baliste, trébuchet) | Attaque les bâtiments et les capitales |

**Pose** : la construction apparaît comme un **chantier**. Durée = `temps de construction × distance à la capitale`, avec un minimum (ch. 4.6). Pendant le chantier, ses caractéristiques montent **proportionnellement à l'avancement** (un chantier à 30 % a 30 % de ses caractéristiques) : c'est le bon moment pour l'attaquer.

**Architecture** (compétence des joueurs, 30 PA par action, sur la case même) :
- **Accélérer un chantier** : retire un temps aléatoire, d'au plus `15 000 × √archi` secondes et de `√archi` % de la durée totale, sans descendre sous le temps minimal.
- **Réparer** : rend entre `archi` et `1 000 × (1 − 50 / (archi + 50))` HP. Courbe déjà douce : 500 HP à 50 d'architecture, 667 à 100, 857 à 300.
- La convalescence divise l'effet par 2. Un bâtiment **saboté** ne peut être ni réparé ni accéléré.

**Améliorations temporaires** (buffs de bâtiment) : objets achetés par le roi, posés sur une construction amie (protection physique ou magique, évitement, production, vision, précision et dégâts des armes de siège, coût de téléportation) ou ennemie (versions négatives). 4 niveaux chacun (+10/20/30/40 % ou +20/40/60/80 %), durée 3 ou 7 jours.

## 5.3 Attaquer une construction 🟢

- Un joueur attaque une construction comme un monstre : **10 PA** (20 en convalescence), combat normal de 10 rounds (ch. 2). Un tir d'arme de siège, lui, se joue en **1 round**.
- Caractéristiques de la construction : toutes égales à sa valeur `carac` (× avancement pour un chantier). **Esquive = 100 × carac** (bâtiment) ou **40 × carac** (arme de siège).
- Détruite : elle disparaît, et le royaume de l'attaquant gagne ses **points de victoire** × multiplicateur (5.6).
- Un **tir d'arme de siège** met la construction visée en état **« Assiégé »** pendant 3 jours : son propriétaire ne peut plus la démonter.

## 5.4 Armes de siège 🟢

- Utilisables par un joueur de leur royaume, **à 3 cases au plus** pour les gérer, depuis la case pour tirer.
- **Un tir ne coûte pas de PA** (seulement en convalescence : 10 PA). Il est limité par le **temps de rechargement** propre à chaque arme.
- **Rattrapage** : si l'arme n'a pas tiré dès qu'elle le pouvait, le retard s'accumule et réduit le rechargement suivant (de la moitié au plus). Remis à zéro après 24 h sans tir. On ne rattrape pas le temps passé avant la pose de la cible.
- **Précision** = `précision de l'arme × (1 + architecture du tireur / 100)`. Dégâts selon l'arme, avec un facteur distinct contre les bâtiments et contre les autres armes de siège.
- **Portée** propre à chaque arme.

## 5.5 Attaquer une capitale 🟢

Seules les armes de siège attaquent une capitale. La capitale a **30 000 HP**, des caractéristiques `30 + 5 × niveau du mur` et la PP de son mur.

À chaque tir qui touche :
1. **1 chance sur 2** : on détruit des **ressources** du royaume, `5 × dégâts` unités d'un type tiré au hasard (s'il en reste).
2. Sinon, si la ville a des **bâtiments** encore debout, un bâtiment tiré au hasard perd des HP. À 0 HP, il **perd un niveau** (ou devient inactif au niveau 1). L'attaquant gagne `niveau²` points de victoire (1 pour un bâtiment rendu inactif).
3. Sinon, c'est le **cœur de la ville** qui perd des HP. À 0 : **capitale rasée pendant 31 jours** (résurrection à 5 %, ch. 3, fonctions du royaume bloquées), l'attaquant gagne **100 points de victoire** × multiplicateur. Au bout des 31 jours, la capitale revient à 30 000 HP.

## 5.6 Points de victoire 🟢

- **Gains** :
  - chaque jour, +1 par case d'un type particulier (type 3 sur la carte) contrôlée ;
  - destruction d'une construction ennemie : ses points de victoire ;
  - dégradation d'un bâtiment de ville : niveau² ;
  - capitale rasée : 100.
- **Multiplicateur de rattrapage** : `(100 + total du royaume visé) / (100 + total de l'attaquant)`. Frapper un royaume qui domine rapporte plus, frapper un royaume à la traîne rapporte moins. C'est déjà une formule continue.
- **Dépense** : le roi dépense ses points pour des **effets sur tout le royaume** (lever une famine, retirer un malus, donner un buff à tous ses habitants). Le **total cumulé** ne baisse jamais et sert au classement.
- **Fin de partie** (souvenir de l'utilisateur) : désigner un royaume vainqueur. À définir dans le chapitre « fin de partie ».

---

## 5.7 Bugs repérés 🟢 (tous corrigés)

| # | Bug | Effet réel en jeu | Source |
|---|---|---|---|
| S1 | La quantité achetée à la boutique militaire n'est **pas vérifiée** | Une quantité **négative** **crée** des stars et des ressources pour le royaume : faille d'économie | `roi/boutique_militaire.php:37` |
| S2 | Le test « bâtiment en assaut » charge la construction avec l'**identifiant du type de bâtiment** au lieu de celui de la construction | Le roi peut acheter et dépenser ses points de victoire depuis un fort **en plein assaut**. Le test vérifie un autre bâtiment | `roi/boutique_militaire.php:21`, `roi/point_victoire.php:21` |
| S3 | Capitale rasée seulement si HP **< 0**, mais remise à neuf si HP **≤ 0** | Une capitale tombée **pile à 0 HP** revient à 30 000 HP sans être rasée. HP max affichés : 50 000 contre 30 000 réels | `entite_cap.class.php:112`, `royaume.class.php:1394` |
| S4 | Les buffs achetés avec les points de victoire sont enregistrés comme **malus** ; faute de frappe `interff_alerte` | Les buffs de royaume sont traités comme des débuffs (affichage, sorts de soin). Erreur fatale si les points manquent | `roi/point_victoire.php:42, 62` |
| S5 | Variable `$joueur` inexistante dans l'accélération des chantiers | La **gemme de fabrique** n'a jamais accéléré les chantiers (elle marchait pour la réparation) | `architecture.php:73` |
| S6 | Données corrompues : niveau de grade **259 200** (une durée collée à la place) pour les améliorations « supérieures » ; durée de 7 secondes au lieu de 7 jours pour « Production améliorée » | Ces améliorations étaient **impossibles à acheter**, et le buff de production disparaissait aussitôt | `sql/update_v09_batiments.sql` |
| S7 | Compteur de bourgs jamais incrémenté à l'achat (`$row` inexistant) | Sans effet sur la limite (recomptée ailleurs), mais le compteur affiché était faux | `roi/boutique_militaire.php:63` |

**Données manquantes** : la liste complète des constructions (forts, tours, armes de siège : HP, PP, PM, carac, portée, rechargement, coût) n'existe pas dans les fichiers SQL conservés. Seuls les extracteurs, les ruines de quête et le bélier d'entraînement y figurent. Il faudra **reconstituer ce catalogue** (souvenirs, forum, captures).

## 5.8 Seuils à lisser (principe P4) 🟢

| Où | Seuil actuel | Piste |
|---|---|---|
| Capitale rasée | 31 jours à 0, puis **retour d'un coup à 30 000 HP** | la capitale se reconstruit progressivement pendant la période (ex. HP qui remontent en courbe en S), et ses fonctions reviennent par paliers de reconstruction |
| Dégâts sur la ville | 1 chance sur 2 ressources, sinon bâtiments, sinon cœur | répartition pondérée par ce qui reste (plus il reste de bâtiments, plus ils encaissent) plutôt qu'un ordre strict |
| Assiégé | 3 jours fixes | rafraîchi à chaque attaque (déjà le cas) : OK |

---

## Décisions et idées (2026-12-17)

- **Bugs S1 à S7 corrigés.**
- **Tir d'arme de siège à 0 PA**, limité par le rechargement : conservé.
- **Capitale rasée : reconstruction progressive** sur les 31 jours, au lieu d'un retour d'un coup à 30 000 HP :
  - `HP = 30 000 × (3t² − 2t³)`, avec `t` = temps écoulé / 31 jours (smoothstep, comme le partage en groupe) ;
  - le **taux de résurrection** en capitale suit les HP : `5 % + 15 % × HP / 30 000` (5 % juste après la destruction, 20 % une fois reconstruite) ;
  - la capitale reste attaquable pendant la reconstruction. Retombée à 0, la période de 31 jours repart de zéro.
- **Dégâts sur la ville** : tirage pondéré par ce qui reste, au lieu de l'ordre strict ressources → bâtiments → cœur. Formule à proposer avec le simulateur.
- **Progression des armes de siège** (souvenir de l'utilisateur) : rechargement, coût, temps de construction et force **croissants** d'une arme à l'autre. Même logique pour les forts et les tours (annexe).

---

## Annexe : catalogue des constructions (reconstitution partielle) 🟡

Fragments retrouvés dans les mises à jour SQL. L'identifiant ↔ nom est **déduit** de l'ordre des noms (`update_20131018.sql`) et des images (`update_bastien.sql`) ; ce qui est marqué « ? » est une hypothèse.

| Id | Nom | Carac | HP | PP | PM | Temps min. | PV | Autres |
|---|---|---|---|---|---|---|---|---|
| 1 | Poste avancé ? | | 5 000 | | 300 | | | |
| 2 | Fortin | 35 | 20 000 | 2 000 | | 1 j | 5 | |
| 3 | Fort | 40 | 30 000 | 6 000 | | 2 j | 10 | |
| 4 | Forteresse | 45 | 40 000 | 7 500 | | 4 j | 20 | |
| 6 | Tour de guet | | 1 500 | 500 | 150 | | | vision |
| 7 | Tour de garde | 15 | 3 000 | 1 000 | 300 | 1 j | | |
| 8 | Tour de mages | 15 | 3 000 | 200 | 1 500 | 1 j | | +15 % toucher à distance, +25 % lancement de sort, +1 portée bâton |
| 9 | Tour d'archers | | | | | 1 j | | +30 % toucher à distance, +15 % lancement de sort, +1 portée arc |
| 10 | Bourgade ? | 25 | 4 000 | 500 | 200 | | 4 | 1 mine |
| 11 | Bourg ? | 27 | 10 000 | 1 000 | 300 | | 8 | 2 mines |
| 12 | Grand bourg ? | 30 | 20 000 | 1 500 | 400 | | 12 | 4 mines |
| 14–16 | Murs sur la carte ? (palissade → grande muraille) | | | | | 1 j / 2 j / 4 j | | |
| 17 | Bélier | 10 | 2 500 | 1 000 | 150 | 4 h | | **portée 1** |
| 18 | Catapulte | 15 | | 1 000 | 500 | 6 h | | **portée 2** |
| 19 | Trébuchet | 20 | | | 700 | | | **portée 4**, dégâts contre bâtiments : 1 000 |
| 20 | Baliste | 10 | 2 000 | 1 000 | 140 | 4 h | | **anti-armes de siège** (dégâts forts contre les armes, faibles contre les bâtiments) |
| 21 | Drapeau ? | | | 1 000 | 300 | | | |
| 22 | Étendard ? | | | 1 500 | 1 200 | | | |
| 23 | Grand étendard ? | | | 2 000 | 1 600 | | | |
| 24–26 | Extracteur I à III | 15–17 | 5 000 / 7 500 / 9 000 | 2 000 / 3 000 / 4 000 | 1 000 / 1 500 / 2 000 | | | ×5 / ×10 / ×20 ressources |

Manquent surtout : **coût, entretien, temps de construction, rechargement, portée, précision et dégâts** des armes de siège. Proposition : les compléter par une **progression géométrique** (×1,5 à ×2 d'un échelon à l'autre) calée sur les valeurs connues, puis ajuster avec le simulateur.

Rôles confirmés par l'utilisateur (de mémoire) : bélier portée 1, catapulte portée 2, trébuchet portée 4, baliste pour détruire les armes de siège. Portée de la baliste à fixer (proposition : 3, pour couvrir catapultes et béliers sans dépasser le trébuchet).

## Questions ouvertes

Aucune. Les valeurs manquantes seront proposées avec le simulateur.
