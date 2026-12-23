# Livre des règles — Chapitre 11 : monstres, donjons et dressage

Sources : `journalier.php` (apparition des monstres et des boss), `journalier2-map.php` (mort naturelle), `class/map_monstre.class.php` (gains, butin, boss), `class/monstre.class.php`, `attaque.php`, `class/attaque.class.php`, `deplacement.php` (embuscades), `fonction/donjons.inc.php`, `maree.php`, `dressage.php`, `class/pet.class.php`, `class/perso.class.php` (dressage, créatures), `calendrier/`.
Statut : 🟡 à discuter · 🟢 validé · 🔴 à changer

L'utilisateur n'a pas joué les donjons et ne connaît pas cette partie. Ce chapitre décrit ce que fait le code ; l'utilisateur valide les propositions.

**Chapitre validé le 2026-12-23** (voir les décisions en fin de chapitre).

---

## 11.1 Le catalogue des monstres 🟢

- Chaque monstre a les mêmes caractéristiques qu'un personnage : PV, PP, PM, force, dextérité, puissance, volonté, énergie, mêlée, esquive, incantation, écoles de magie, arme. Il a aussi :
  - un **type** (bête, humanoïde, magique), utilisé par le dressage ;
  - un **script de combat**, écrit dans le même langage que celui des joueurs (ch. 2) ;
  - un **niveau**, de l'**XP**, des **stars**, une liste de **butins** ;
  - des **terrains** et des **zones** où il apparaît ;
  - une **difficulté de dressage** (999 999 = indressable).
- **Catalogue retrouvé** : il n'était pas dans le dépôt du jeu, mais dans le dump de la base du 2 octobre 2013, dans le dépôt `StarshineOnline/Starshine-tools` (sous licence AGPL, comme le jeu). Copies :
  - [donnees/starshine-2013-10-02.sql.bz2](donnees/starshine-2013-10-02.sql.bz2) : le dump complet ;
  - [donnees/monstres-2013.csv](donnees/monstres-2013.csv) : les **194 monstres**, avec leurs caractéristiques, scripts, butins, zones et descriptions.
- Le catalogue en bref :
  - niveaux 0 à 27, de 2 à 13 monstres par niveau ;
  - quelques boss : César (35), Ombre maudite Azgald (32), Démon chronophage (46) ;
  - des entités spéciales : l'abomination gobeline en 14 morceaux (niveau 100), les plans de Karn et de Nisyn ;
  - types : 88 magiques, 71 bêtes, 33 humanoïdes, 2 PNJ ; 25 monstres indressables.
- **Sprites** : les 286 images de monstres sont dans le dépôt `StarshineOnline/Starshine-images` (dossier `monstre/`), avec les textures et les décors de la carte.
- Le dump contient aussi les donjons (14 entrées), les PNJ, les classes, les compétences, les sorts, les objets et les gemmes : il servira pour l'import et pour le chapitre des classes.
- Manquent : la table des butins de boss (`boss_loot`) et les dernières paroles des monstres (`monster_quote`).

## 11.2 Apparition des monstres 🟢

Chaque nuit, pour chaque type de monstre et pour chaque case où il peut vivre (bon terrain, bonne zone, hors arène) :

- `offre = 1000 × joueurs actifs de ce niveau / √niveau`
- `présence = monstres vivants de ce niveau / nombre de types de ce niveau`
- `chance d'apparaître sur la case = min(offre / présence, 50) / 500`, soit au plus **10 % par case et par nuit**.

Plus il y a de joueurs d'un niveau et moins il y a de monstres de ce niveau, plus les monstres apparaissent.

- **Monstres uniques** (`spawn = 0`) : un par case prévue, recréé s'il manque.
- **Mort naturelle** : un monstre disparaît après `niveau × 30 jours`.
- **Plan de Karn** : une zone spéciale où un monstre précis occupe toutes les cases d'un terrain donné.

## 11.3 Tuer un monstre 🟢

**Expérience** :
- base = XP du monstre × taux du serveur ;
- si le monstre survit, l'attaquant gagne quand même `0,5 × dégâts / PV max du monstre` de la base ;
- part de chaque membre du groupe : `base × (1 + (niveau du monstre − niveau du membre) / écart de référence)`, puis partage selon les règles de groupe. Un monstre trop faible ne rapporte rien.

**Stars** : tirage entre la moitié et le total des stars du monstre ; ×1,1 pour les nains ; buff « recherche du précieux ». Le royaume où se trouve la case prélève sa **taxe**.

**Butin** :
- chaque objet de la liste a une chance `1 / taux` ;
- le taux est divisé par 1,3 pour les humains et par les buffs de fouille, sans jamais dépasser 1 chance sur 2 ;
- un **objet de quête** ne tombe que si le joueur a l'étape de quête correspondante.

**Butin des boss** :
- une liste à part, avec des objets « grosbill » (très rares) ;
- la chance d'un objet grosbill est de **20 % par membre du groupe qui n'en a pas encore eu sur ce boss**. Se dégrouper pour tuer le boss plusieurs fois n'aide donc pas.

**Mourir contre un monstre** : on perd `2 % × écart de niveau` de son honneur.

## 11.4 Les donjons 🟢

**Accès** :
- les donjons étaient dans une zone séparée de la carte ;
- on y entrait par une **case d'entrée** du monde, qui téléportait à l'intérieur, et on en sortait par une case de sortie ;
- certaines entrées étaient **verrouillées** :
  - Myriandre : il fallait avoir fini une quête précise ;
  - le « Téléport » : il fallait que les deux constructs draconides soient morts.

**Règles propres aux donjons** :
- **Embuscade** : entrer sur une case occupée par un monstre déclenche **son attaque**, gratuite pour lui. Le buff « défense par la créature » peut faire défendre son animal à sa place.
- **Combats deux fois plus longs** : le nombre de rounds et la réserve de mana sont doublés.
- **Obscurité** : un calque sombre sur la carte.

**Les donjons connus** :

| Donjon | Déroulé |
|---|---|
| **Myriandre** | Dévorsis apparaît le 1er du mois s'il n'est pas là. Il regagne 10 % des PV max de chaque joueur qu'il tue. Sa mort fait apparaître le Fossoyeur, puis Finwirr, puis le nécromant Adénaïos. La mort d'Adénaïos **ouvre un mur vers un portail**. |
| **Donjon gobelin** | Deux constructs draconides (1er du mois). Quand les deux sont morts, le roi gobelin apparaît. Tué une première fois, il s'enfuit et réapparaît plus loin (roi gobelin II). |
| **Prison des maraudeurs** | Tuer un geôlier ouvre une porte pendant 8 h (ou 1 h). À la fermeture, **un joueur resté sur la case de la porte meurt**. |
| **Donjon aquatique** | Prévu avec des **marées** : des cases inondées à marée haute, avec noyade. |
| **César** | Boss unique qui donne l'achievement « Brutus » à tout le groupe. |

Événements :
- un gobelin PNJ se déplace la nuit jusque dans le donjon aquatique (`calendrier/somnambule.php`) ;
- d'autres événements sont prévus dans `calendrier/`.

## 11.5 Le dressage 🟢

- **Niveau maximal dressable** : `⌊dressage^0,772 / 7⌋ + 1`, plus les bonus de gemmes.
- **Nombre de créatures** : maximum fixé par la classe et les gemmes. Au-delà, une créature au hasard s'en va.
- **Déroulé** :
  1. On commence le dressage d'un monstre : un buff de 48 h. Pendant ce temps, le joueur **ne peut ni bouger ni attaquer**. Si un joueur l'attaque, le dressage s'arrête.
  2. Pendant les 24 premières heures, chaque séance coûte **10 PA** et ajoute `tirage(0, 3 × dressage × bonus de type + survie)` au score de dressage.
  3. Après 24 h, on termine. C'est une réussite si le score atteint la difficulté du monstre. Le monstre devient une **créature** du joueur, et on fouille son corps comme s'il était tué.
- **Bonus de type** : des gemmes donnent +X % au dressage des bêtes, des humanoïdes ou des créatures magiques.
- **Utilisation** :
  - une **créature principale** peut attaquer à la place de son maître ;
  - avec le buff « défense par la créature », elle a une chance de défendre à sa place ;
  - les autres créatures attendent à l'**écurie** (commune, payante, ou personnelle) ;
  - soins, résurrection et dépôt d'une créature coûtent `niveau²` stars, et `20 × niveau²` stars pour la résurrection.

---

## 11.6 Bugs repérés 🟢 (tous à corriger)

| # | Bug | Effet réel en jeu | Source |
|---|---|---|---|
| M1 | Apparition : seuls les joueurs de **exactement** le niveau du monstre sont comptés | Un monstre dont le niveau n'a aucun joueur **n'apparaît jamais**, même si des joueurs d'un niveau voisin le chassent. Seuil brutal (P4) | `journalier.php:164-169` |
| M2 | Apparition : aucun monstre vivant à un niveau donné → tableau non défini | Erreurs ; selon la version de PHP, le cron peut s'arrêter | `journalier.php:167-176` |
| M3 | Boss draconides : la branche « déjà présents » lit une requête non enregistrée | Erreur dans le cron du 1er du mois | `journalier.php:262-266` |
| M4 | Marées : les fonctions existent mais **ne sont jamais appelées** | Le donjon aquatique n'avait **pas de marées** | `maree.php` |
| M5 | Noyade : condition de jointure manquante (`me.x and …`) ; dégâts `370 − √(vie³)` | Elle aurait touché des joueurs hors des cases inondées. Elle **soigne** les joueurs dont la vie dépasse 51 | `maree.php:63-72` |
| M6 | Actions spéciales de mort en base (`monstre_special`) : jamais appelées ; mauvaise variable ; `||` au lieu de `&&` ; code exécuté depuis la base (`eval`) | Code mort et dangereux | `map_monstre.class.php:417-461` |
| M7 | Monstres du tutoriel : `y = get_x()`, et pas de `break` | Le monstre du tutoriel ne réapparaissait pas correctement | `map_monstre.class.php:396-406` |
| M8 | Honneur perdu à la mort : `1 − 2 % × écart` sans plancher | Avec plus de 50 niveaux d'écart, l'honneur devient **négatif** | `map_monstre.class.php:611-618` |
| M9 | Boss et coordonnées codés en dur dans le code (apparitions, murs, portes) | Impossible de changer la carte (comme C3 au ch. 9) | `map_monstre.class.php`, `journalier.php` |
| M10 | « Est un donjon » = `x > 190 ou y > 190` | Le tutoriel (x > 190) était traité comme un donjon dans certaines pages et non dans d'autres | `base.inc.php:173`, `deplacement.php:23-24` |
| D1 | Dressage : le bonus de type reçoit le **numéro** du monstre au lieu de son type | Les gemmes de dressage des bêtes, humanoïdes ou créatures magiques **ne servaient à rien** | `dressage.php:194`, `perso.class.php:3443` |
| D2 | Départ d'une créature en surnombre : variable `$pet` inexistante dans le journal | Erreur, le message de départ est vide | `perso.class.php:3173-3174, 3191-3192` |

## 11.7 Propositions 🟢

**A. Apparition lissée (corrige M1, P4).** Au lieu de compter les joueurs du niveau exact, on compte tous les joueurs avec un poids qui décroît avec l'écart de niveau :

`joueurs pondérés = Σ joueurs × 2^(−|niveau du joueur − niveau du monstre| / 2)`

Exemples de poids :

| Écart de niveau | 0 | 1 | 2 | 4 | 6 |
|---|---|---|---|---|---|
| Poids | 1 | 0,71 | 0,5 | 0,25 | 0,125 |

Le reste de la formule ne change pas.

**B. Donjons sur une carte à part (ch. 9.7, modifié le 2026-12-23).**
- Les donjons ne sont pas sur le globe : chacun a sa propre carte, comme à l'époque. Aucun drapeau ni aucune construction n'y est possible.
- **Accès** : on garde le principe de l'époque. Une **case d'entrée** est un lieu nommé du globe, qui mène au donjon ; une case de sortie ramène sur le globe.
- Les verrous sont gardés : quête finie, boss tués.
- Les règles internes restent : embuscade, combats doublés, obscurité.
- Chaque donjon est **décrit par des données** (salles, boss, enchaînements, portes), pas dans le code (corrige M6, M9, M10). Un donjon est un plan fixe ; seule sa case d'entrée est placée par le générateur de carte à chaque partie.

**C. Marées (corrige M4, M5).** On active les marées du donjon aquatique : deux marées hautes par jour. La noyade fait `10 % des PV max par heure` sur une case inondée, sans jamais soigner. Courbe continue, et l'on peut s'en sortir.

**D. Honneur à la mort (corrige M8).** Perte = `honneur × min(2 % × écart, 50 %)`. On ne perd jamais plus de la moitié et l'honneur ne devient jamais négatif.

**E. Catalogue des monstres.** On reprend les 194 monstres du dump de 2013 (11.1). Le simulateur vérifie l'équilibre, en particulier que chaque niveau ait des monstres de chaque type (bête, humanoïde, magique). Les butins de boss manquants sont recréés.

**F. Niveau des monstres selon la distance aux capitales** 🟡 (proposé le 2026-12-23, à valider)
- L'ancienne carte fixait à la main les zones de chaque monstre. La carte étant générée, on en déduit le niveau d'une zone : `1 + distance à la capitale la plus proche / 4` (en pas).
- Un monstre apparaît sur ses terrains d'origine, si son niveau est à ±2 de celui de la zone. Près des capitales : lapins, belettes ; à 100 pas : monstres de niveau 25.
- Densité de départ : environ un monstre pour 17 cases (≈ 2 000 sur la carte), hors eau et hors capitales.
- Exclus : boss et monstres uniques, monstres cachés, morceaux de boss (niveau > 30).

---

## Décisions et idées (2026-12-23)

- **Bugs M1 à M10, D1 et D2 corrigés.**
- **Propositions A à E retenues** :
  - apparition pondérée par l'écart de niveau ;
  - donjons sur une carte à part, accessibles par une case d'entrée du globe et décrits par des données ;
  - marées actives, noyade à 10 % des PV max par heure ;
  - perte d'honneur plafonnée à 50 % ;
  - catalogue des monstres repris du dump de 2013.

## Questions ouvertes

Aucune.
