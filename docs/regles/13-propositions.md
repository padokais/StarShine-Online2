# Livre des règles — Chapitre 13 : propositions générales

Propositions de l'utilisateur, faites une fois la revue de l'existant terminée (2026-12-23).
Statut : 🟡 à discuter · 🟢 validé · 🔴 à changer

**Chapitre validé le 2026-12-23.**

Les quêtes à plusieurs niveaux sont déjà traitées au ch. 8.7.

Vocabulaire : dans ce chapitre, le **donjon** désigne la tour fortifiée au cœur d'une capitale. Les donjons à explorer du ch. 11 sont appelés ici **donjons d'exploration**.

---

## 13.1 Une ville où l'on se promène 🟢

**Idée** : rendre l'interface de ville plus conviviale, comme dans Royaume d'Andoras.
- Andoras avait une **mini-carte** de la ville, avec ses bâtiments et des **PNJ qui se déplaçaient** de temps en temps.
- Pour acheter du matériel, se faire soigner ou apprendre une compétence, **il fallait s'y rendre**. C'était parfois fastidieux, mais bien plus convivial que la simple liste de SSO.

**À l'époque dans SSO** : la ville est un **menu**. On clique sur l'université, l'école de combat, la taverne… Il y a les bâtiments à niveaux (mur, forgeron, armurerie, écoles de combat et de magie, du cuivre au platine) et les services (université, taverne, hôtel des ventes, bureau des quêtes, écurie, alchimiste, poste, QG). Le dump contient 69 PNJ.

**Règle** :
- La ville est une **mini-carte** à part (ex. 7 × 7 cases) : rues, places, bâtiments. On garde les hexagones, comme le monde, même si la forme importe peu ici.
- Chaque bâtiment occupe une case et a un **aspect selon son niveau**. Pour utiliser un bâtiment, il faut **se rendre sur sa case**.
- Les PNJ se déplacent de temps en temps entre quelques endroits prévus. On les trouve en se promenant.
- **Secteurs** :
  - **habitants** (joueurs du royaume) : accès partout, déplacements gratuits ;
  - **alliés** : accès à certains secteurs, par exemple le marché, la taverne et le temple ; déplacements gratuits ;
  - **autres** : pas d'accès, sauf en incursion (13.4).
- La ville reste petite, pour qu'aucun trajet ne demande plus de quelques clics.
- Le plan est le même pour toutes les capitales, avec un style selon la race (tuiles). Les bourgs ont une version réduite.
- **Zone sûre** : le temple, lieu de résurrection, ne peut jamais être attaqué.

## 13.2 Lutter contre les bots 🟢

**Constat** : sur la fin, on soupçonnait des bots pour les actions PvP et RvR. Ils agissaient dès que les PA revenaient, ou dès qu'un ennemi apparaissait.

**Règle** : des mesures en couches, presque invisibles pour un vrai joueur.
1. **Jeton par action** : chaque bouton d'action porte un jeton à usage unique, valable quelques minutes. Un script qui rejoue des requêtes sans charger les pages ne fonctionne plus.
2. **Limites de rythme** : un nombre maximal d'actions par minute, au-dessus de ce qu'un humain fait.
3. **Score de suspicion**, calculé sur le serveur à partir de :
   - la **régularité** des délais entre actions (un humain est irrégulier) ;
   - le jeu **sans pause**, 24 h sur 24 ;
   - des **temps de réaction** trop courts.
4. **Défi seulement en cas de doute** : au-delà d'un seuil, la prochaine action PvP ou RvR demande un petit défi.
   - Soit une preuve de travail calculée par le navigateur, quelques secondes sans clic : bibliothèque libre comme ALTCHA. **Pas de reCAPTCHA** : pas de pistage, et le jeu reste 100 % gratuit (P6).
   - Soit une question dans l'univers du jeu.
5. **Journal pour les admins** : les scores élevés sont signalés, et la sanction reste une décision humaine.

## 13.3 Capitale rasée : débuffs et protection contre l'acharnement 🟢

**Rappel** (ch. 5.5 et 5.8) : la capitale rasée se reconstruit pendant 31 jours. La résurrection y est à 5 % au départ, puis remonte. Les fonctions du royaume reviennent par paliers.

**Débuffs** :
- **Royaume vaincu, « ville en ruines »** : production des ressources −30 %.
- **Royaume vainqueur, « épuisement de guerre »** :
  - constructions militaires et armes de siège +30 % de coût ;
  - régénération des PA de ses joueurs −10 % en RvR.
- **Décroissance lissée (P4)** : `effet = effet initial × e^(−jours / 10)`. Le débuff est à 37 % de sa force après 10 jours et à 5 % après 30 jours. Il disparaît à la fin de la reconstruction.

**Contre l'acharnement** : l'utilisateur demande d'anticiper l'acharnement, qui démotive les joueurs du royaume vaincu.
- **Trêve de reconstruction** : après la chute de la capitale, ni elle ni son donjon (13.5) ne peuvent être attaqués par des armes de siège pendant **7 jours**. Les joueurs du royaume vaincu se battent normalement : seule la ville est protégée.
- **Gains décroissants** : raser de nouveau la même capitale rapporte moins de points de victoire, `100 × (1 − e^(−jours depuis la dernière destruction / 30))`. Le gain est d'environ 63 au bout de 30 jours et de 86 au bout de 60 jours.
- **L'épuisement s'accumule** : raser une capitale alors que l'épuisement de guerre est encore actif l'ajoute au débuff restant, sans plafond. Un royaume qui enchaîne les destructions s'épuise lui-même.
- **Rattrapage** : le multiplicateur de points de victoire (ch. 5.6) favorise déjà le royaume en retard.

## 13.4 Sièges et incursions 🟢

**Assiégé** : une place forte (capitale, forteresse, fort, fortin) est **assiégée** quand son **mur tombe sous 75 % de ses PV**. Le siège prend fin quand le mur repasse au-dessus de 75 %.

**Famine de siège** (capitale) :
- Pendant un siège, le stock de nourriture du royaume ne reçoit plus que la production des cases **proches de la capitale** (ex. 10 cases), au lieu de tout le territoire.
- La famine se calcule ensuite comme au ch. 6.3, avec ses courbes lissées. Un long siège affame la ville, un siège court ne change presque rien.
- Les provisions des alchimistes (ch. 7.8 C) prennent tout leur sens.

**Incursion** : quand le **mur d'enceinte est à 0**, les envahisseurs peuvent entrer dans la ville (carte 13.1).

**Déplacement** :
- Pour un habitant ou un allié, se déplacer en ville est gratuit.
- Pour un envahisseur, chaque pas coûte **5 × le coût d'une route**, soit **10 PA**.

**Attaque en ville : la mêlée de défense** (proposition de l'utilisateur) :
- Un envahisseur qui attaque paie **2 ×** le coût normal d'une attaque.
- Tous les défenseurs à **3 cases ou moins** de l'envahisseur participent au combat. Un défenseur peut être un habitant, un allié ou un garde.
- L'envahisseur affronte chaque défenseur tour à tour. Chacun joue sa part de tours avec son script de défense. L'envahisseur agit à chaque tour et subit donc **tous** les tours.
- **Tours** : avec `n` défenseurs, le total vaut `min(30, 7,5 + 2,5 × n)`, et chaque défenseur joue `total / n` tours, arrondi vers le bas, au moins 1.

| Défenseurs | 1 | 2 | 3 | 5 | 9 | 15 |
|---|---|---|---|---|---|---|
| Tours au total | 10 | 12 | 15 | 20 | 30 | 30 |
| Tours par défenseur | 10 | 6 | 5 | 4 | 3 | 2 |

- Un envahisseur isolé paie cher et prend jusqu'à 30 tours de riposte. Un groupe d'envahisseurs se répartit les ripostes, car chacun déclenche sa propre mêlée.

**Autres idées pour la défense** :
- **Gardes** : des PNJ défendent la ville. Ils sont plus nombreux et plus forts selon le niveau des bâtiments, et ils comptent dans la mêlée de défense.
- **Barricades** : les architectes du royaume peuvent bloquer une rue pendant un siège (coût en PA et en ressources). Une barricade se détruit comme une construction.
- **Cibles** : les envahisseurs peuvent dégrader les **bâtiments** de l'intérieur (ch. 5 : dégradation, points de victoire), mais **jamais le temple**.
- **Mort** : un envahisseur tué en ville ressuscite chez lui, avec le mal de résurrection.

## 13.5 Le donjon de la capitale 🟢

**Idée de l'utilisateur** : une fois la capitale rasée, son **donjon** devient accessible aux armes de siège, mais l'attaque doit coûter très très cher et durer longtemps. Le donjon contient les ressources du royaume, éventuellement le roi, les bijoux de la couronne, les femmes et les enfants.

**Règle proposée** :
- Le donjon n'est attaquable **qu'après la chute de la capitale**, et à la fin de la trêve de reconstruction (13.3).
- Seules les **armes de siège lourdes** (trébuchet) l'atteignent. Chaque tir coûte **3 ×** le prix normal en munitions et en PA.
- Le donjon a beaucoup de PV (ex. 3 fois ceux d'une capitale) et **se répare chaque nuit** (ex. +5 %). Il faut un effort soutenu, pas un raid d'un soir.

**Chute du donjon**, quatre effets :
1. **Pillage du trésor** : l'attaquant prend une part du stock du royaume (stars et ressources), par exemple 20 %, plafonnée.
2. **Joyaux de la couronne** : un trophée gardé par le vainqueur. Il donne des points de victoire, et le vaincu subit un débuff de moral (honneur gagné réduit) tant qu'il ne l'a pas récupéré. Les joyaux reviennent au vaincu par un armistice (terme « restitution ») ou au bout de 60 jours.
3. **Le roi** : s'il est dans le donjon à sa chute, il est **captif**.
   - Il ne peut plus utiliser ses pouvoirs royaux, que ses ministres exercent à sa place.
   - Il est libéré contre une **rançon** (terme d'armistice) ou au bout de 14 jours.
4. **Otages** : les familles nobles du royaume sont prises en otage. Elles pèsent dans la négociation : leur libération est un terme d'armistice. Tant qu'elles sont retenues, le royaume vaincu a −10 % de production.

**Contre l'acharnement** : après sa chute, le donjon est relevé avec la capitale et bénéficie de la même trêve.

## 13.6 L'armistice et le Conseil des royaumes 🟢

**Constat** : on était souvent en guerre permanente, sans issue. L'utilisateur veut un moyen de régler un conflit qui dure, **sans pour autant bloquer la destruction d'une capitale ni de son donjon**.

**Règle proposée** :
1. **Proposition** : un roi (ou son ministre militaire) en guerre propose un armistice à l'autre. Les termes sont choisis dans une liste fermée, pour que le code puisse les appliquer :
   - stars ou ressources ;
   - cession de cases ou de bourgs ;
   - libération de prisonniers, du roi captif ou des otages, restitution des joyaux (13.5) ;
   - **durée**, choisie dans les termes, entre 7 et 30 jours.
2. **Vote** : dans chacun des deux royaumes, le roi et les ministres votent. L'armistice est accepté à la **majorité** de chaque conseil, roi compris. Le vote dure au plus 48 h.
3. **Pendant le vote, rien ne s'arrête.** Un royaume assiégé ne peut pas se servir d'une proposition pour gagner du temps.
4. **Signature** : les termes sont appliqués automatiquement. La diplomatie passe à « paix » et reste verrouillée pour la durée choisie. Aucune action RvR n'est possible entre les deux royaumes : attaque de joueur ou de construction, drapeau sur le territoire de l'autre, armes de siège.
5. **Conseil des royaumes** (le côté « ONU ») : quand une guerre dure plus de 30 jours, les **autres royaumes** peuvent rédiger un armistice. Leurs rois votent, puis l'armistice est soumis aux deux belligérants.
   - Le conseil **propose mais n'impose pas**. Ainsi, l'armistice ne peut jamais empêcher la destruction d'une capitale contre la volonté de l'attaquant.
   - Une proposition du conseil rapporte de la réputation aux deux royaumes s'ils l'acceptent.
6. **Reddition** : un royaume assiégé peut proposer des termes plus lourds (cession, tribut). L'attaquant choisit entre accepter et continuer le siège.

## 13.7 Le tutoriel 🟢 (première partie réalisée le 2026-12-23)

**Ce qui restait de l'ancien** : 8 étapes (les quêtes de « passage à l'âge adulte » exigent l'étape 8), une zone à part par race, des monstres de tutoriel qui réapparaissaient. Les textes sont perdus (table `texte_tutoriel` absente du dump) : ils sont réécrits.

**Décisions de l'utilisateur** :
- Une **carte à part**, le terrain d'entraînement, pour les explications et l'entraînement contre de toutes petites bêtes (souris, mulot, mouche, ver de terre, araignée…), réparties entre les races.
- **Aucun bonus de départ** : les compétences commencent à 1, et c'est l'entraînement contre ces petites bêtes qui les fait monter.
- La **seconde partie** se fera **en ville** (ville explorable, 13.1), en allant parler aux PNJ un par un.

**Première partie : le terrain d'entraînement** (une petite carte hexagonale par race : route nord-sud, forêt, étang, marais, poteau au nord, porte au sud) :
1. Parler à l'instructeur.
2. Aller chercher son paquetage auprès de l'intendant (un couteau et un pantalon en lin).
3. Les porter, depuis la page Équipement (leçon sur les coefficients des armes, le niveau et la force des armures).
4. Rejoindre le poteau d'entraînement (leçon sur les PA et le coût des terrains).
5. Vaincre 3 petites bêtes (leçon sur le combat et la progression des compétences). Les bêtes réapparaissent.
6. Se faire soigner par le soigneur (PV rendus).
7. Retourner voir l'instructeur (leçon sur la mort, la résurrection et le globe).
8. Sortir par la porte : arrivée à la capitale de sa race.

Le tutoriel compte 8 étapes, comme l'ancien.

**Étapes à ajouter**, au fur et à mesure des fonctionnalités (demande de l'utilisateur) :
- **s'équiper** : porter une arme et une armure (fait, étapes 2 et 3) ; acheter chez le forgeron et à l'armurerie (avec la ville) ;
- **les scripts de combat** : préparer son script d'attaque et son script de défense ;
- **en ville** (seconde partie) : aller parler aux PNJ un par un (forgeron, armurerie, écoles de combat et de magie, université, temple, bureau des quêtes, taverne, hôtel des ventes…) ;
- et plus tard : sorts, groupes, royaume et diplomatie, artisanat, dressage, quêtes.

Un bouton permet de **passer le tutoriel**. Chaque race a son camp, son instructeur, son soigneur (images d'origine) et deux sortes de petites bêtes, de niveau 0.

---

## Décisions et idées (2026-12-23)

- **13.1** : ville en mini-carte. Il faut se déplacer pour utiliser les bâtiments. Les PNJ bougent de temps en temps. Déplacements gratuits pour les habitants, accès à certains secteurs pour les alliés. Le menu de raccourcis initialement proposé est abandonné.
- **13.2** : défis anti-bot seulement en cas de doute (« essayons »).
- **13.3** : débuffs acceptés. Il faut éviter l'acharnement qui démotive les joueurs : trêve de reconstruction, gains décroissants, épuisement cumulé.
- **13.4** : siège dès que le mur passe sous 75 % de ses PV. Incursion quand le mur est à 0. Un pas coûte 5 × le coût d'une route à l'envahisseur. Mêlée de défense jusqu'à 30 tours (idée de l'utilisateur ; formule `min(30, 7,5 + 2,5 × n)`, gardes et barricades validés).
- **13.5** : donjon de la capitale attaquable après sa chute, très cher et long (idée de l'utilisateur ; pillage, joyaux, roi captif et otages validés).
- **13.6** : régler les guerres sans fin, sans jamais bloquer la destruction d'une capitale ou d'un donjon.

- **13.6 validé** : le conseil propose sans imposer, la durée est choisie dans les termes, la reddition est possible.

## Questions ouvertes

Aucune.
