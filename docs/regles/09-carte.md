# Livre des règles — Chapitre 9 : la carte

Sources : `sql/map.sql` (carte de l'époque), `fonction/base.inc.php` (`type_terrain_find_all`, `cout_pa`, `cout_pa2`, `detection_distance`), `inc/ressource.inc.php`, `maree.php`, `journalier2-royaumes.php`.
Statut : 🟡 à discuter · 🟢 validé · 🔴 à changer

**Chapitre validé le 2026-12-18.** Carte : globe en hexagones, générée à chaque partie, coordonnées cachées (9.6). Les sections 9.1 à 9.3 décrivent l'ancienne carte.

Décisions déjà prises au ch. 4 : races tirées au hasard à chaque partie, capitales **non figées**, espacées, avec le terrain favori de la race à proximité. Le territoire d'une race non ouverte est une zone neutre.

---

## 9.1 La carte de l'époque 🟢 (référence)

- **Monde principal** : environ **190 × 195 cases** (36 000 cases), avec des **bords** : on ne peut pas aller au-delà.
- **Donjons** : sur une zone à part de la même table (au-delà de y = 200, environ 12 000 cases), dont un **donjon aquatique avec marées** (`maree.php`).
- **Capitales** : fixes, 3 × 2 cases chacune.
- **Distance** : `max(|dx|, |dy|)` (une diagonale compte pour 1).

**Répartition des terrains** dans le monde principal :

| Terrain | Part |
|---|---|
| Plaine | 35 % |
| Montagne | 16 % |
| Forêt | 12,5 % |
| Terre maudite | 7,6 % |
| Eau | 6,5 % |
| Glace | 6 % |
| Désert | 5,5 % |
| Marais | 5 % |
| Route | 4,6 % |

## 9.2 Déplacement 🟢 (sans diagonale, voir 9.6)

Coût en PA par case :

| Plaine | Forêt | Désert | Glace | Marais | Montagne | Terre maudite | Route | Eau |
|---|---|---|---|---|---|---|---|---|
| 4 | 6 | 5 | 5 | 5 | 6 | 5 | 2 | infranchissable |

**Terrain favori** (−1 PA) : barbare glace, elfes forêt, mort-vivant marais, nain montagne, scavenger désert, vampire terre maudite. Humains, corrompus, orcs et trolls n'en ont pas.

Modificateurs, dans l'ordre :
1. −1 PA sur son propre royaume, et −1 PA avec un buff de vitesse (sans descendre sous 2) ;
2. ~~+1 PA en diagonale~~ : supprimé, les 6 voisins d'un hexagone sont à égale distance ;
3. multiplicateurs : mal de résurrection, maladies, enracinement, et bâtiments ennemis qui ralentissent ;
4. arrondi, puis minimum 2 PA.

## 9.3 Problèmes de l'ancienne carte 🟢 (tous réglés par la nouvelle carte)

| # | Problème | Effet | Source |
|---|---|---|---|
| C1 | Carte à bords, capitales fixes | **Effets de coin** : certaines races coincées contre un bord, avec moins de voisins et moins de terrain à conquérir | `map.sql` |
| C2 | Carte dessinée à la main | Terrains et ressources **inégaux** autour des capitales ; impossible de refaire une carte à chaque partie | `map.sql` |
| C3 | Zone du tutoriel codée en dur par coordonnées | Casse dès que la carte change | `base.inc.php` (`cout_pa2`) |
| C4 | 4 races sans terrain favori | Pas de bonus de déplacement pour elles. Voulu ou oubli ? | `cout_pa` |

---

## 9.4 Carte en globe : premières pistes 🟢 (remplacées par 9.6)

Idée de l'utilisateur : **une carte en forme de globe**. Personne ne se retrouve dans un coin, et les **îles sont réservées aux donjons**.

Sur une grille carrée, un vrai globe est difficile à faire. Deux façons de s'en approcher :

| | A. Tore | B. Cylindre et pôles |
|---|---|---|
| Principe | on sort à l'est, on revient à l'ouest ; on sort au nord, on revient au sud | tour du monde est-ouest seulement ; au nord et au sud, des **calottes de glace** infranchissables |
| Coins et bords | **aucun** | aucun coin, mais deux bords (les pôles) |
| Aspect | moins « planète » | ressemble à un globe |
| Équité | parfaite : toutes les positions se valent | les races proches des pôles ont un bord ; on les place aux latitudes moyennes |

Dans les deux cas, la distance devient `max(min(|dx|, L − |dx|), …)` : on prend le chemin le plus court, en faisant le tour si besoin.

**Îles** : des **océans** séparent les continents des îles. Les îles portent les donjons, et aucun drapeau ni aucune construction n'y est possible. On y accède par un **port** (bâtiment côtier) ou un portail. Le moyen d'accès sera fixé au chapitre des donjons.

## 9.5 Carte générée à chaque partie 🟢

Sans graphiste, on ne peut pas dessiner une belle carte à la main à chaque partie. On propose plutôt de la **générer** :

1. **Terrains** : générés par bruit (relief, humidité, température), avec les parts de 9.1 comme cible.
2. **Capitales** : pour les races tirées, placées le plus loin possible les unes des autres (sur un tore, réparties régulièrement). On s'assure que le terrain favori est présent à proximité.
3. **Contrôle d'équilibre** : on calcule ce que rapporterait le territoire autour de chaque capitale (production par paquets de 10 cases, ch. 6.2). Si l'écart dépasse ±10 % entre les races, on **régénère** la carte.
4. **Routes** : tracées entre les capitales.
5. **Graine** : la carte est reproductible à partir d'un nombre, conservé pour chaque partie.

**Graphismes** : la carte est faite de **tuiles** (une image par terrain, avec des transitions), pas d'une grande image peinte. On reprend les tuiles de l'époque, présentes dans le dépôt `StarshineOnline/Starshine-images` (dossiers `texture/`, `decor/`, `carte/`). Un graphiste pourra les remplacer plus tard, sans rien changer aux règles.

**Taille** : par défaut celle de l'époque (environ 190 × 190), dimensionnée pour **toutes** les races, puisque les races non ouvertes restent des zones neutres (ch. 4).

---

## 9.6 Un vrai globe, en hexagones 🟢

Question de l'utilisateur : faut-il garder des cases ? Il imagine un déplacement continu, sans coordonnées, où l'on se repère avec des pancartes et des décors, ce qui permettrait une carte sphérique.

**Les cases portent presque toutes les règles** :
- territoire et drapeaux (ch. 4) ;
- production par paquets de 10 cases (ch. 6) ;
- coût en PA d'un déplacement (9.2) ;
- portées des sorts et des armes de siège (bélier 1, catapulte 2, trébuchet 3, baliste 1) ;
- combats et synchros sur une même case ;
- limite de bourgs, achievements « cases parcourues ».

Un déplacement continu obligerait à tout réécrire, et toucherait aux synchros (P3).

**Les deux idées se séparent pourtant** :

1. **Sphère** : on peut paver une vraie sphère avec des **hexagones**. C'est une grille géodésique, comme un ballon de foot : des hexagones, plus exactement 12 pentagones.
   - Pas de coin, pas de bord, pas de pôle : toutes les positions se valent.
   - 6 voisins à égale distance : **plus de diagonale**, donc la règle « +1 PA en diagonale » disparaît. C'est plus lisse (P4).
   - Taille : `10 × n² + 2` cases. Avec n = 60, on obtient **36 002 cases**, comme la carte de l'époque.
   - Les 12 pentagones sont au fond de **lacs**, où ils ne gênent personne (décision du 2026-12-23, voir 9.7).
2. **Pas de coordonnées affichées** : on peut les cacher sur n'importe quelle grille. Le joueur se repère avec :
   - des **pancartes** et des **décors** remarquables ;
   - des **lieux nommés** (bourgs, forts, ruines, cols…) ;
   - des **repères** qu'il pose sur sa carte et peut partager avec son groupe ou son royaume. Cela garde les synchros possibles (« rendez-vous au fort du Col Noir »).

Le serveur garde ses cases en interne : toutes les règles des chapitres précédents restent valables.

---

## Décisions et idées (2026-12-18)

- **Carte générée à chaque partie**, avec contrôle d'équilibre (9.5).
- **C4** : on garde tel quel ; humains, corrompus, orcs et trolls n'ont pas de terrain favori.
- **Globe en hexagones** (grille géodésique, n = 60, 36 002 cases ; 12 pentagones au fond de lacs, voir 9.7).
  - Distance = nombre de pas entre hexagones. Les portées (sorts, armes de siège) et les rayons se comptent ainsi.
  - Plus de diagonale ni de « +1 PA en diagonale ».
- **Coordonnées cachées au joueur** (le serveur les garde). Repérage par pancartes, décors remarquables, lieux nommés et **repères** posés sur sa carte, partageables avec son groupe ou son royaume.
- La zone du tutoriel (C3) est un lieu nommé de la carte générée, plus des coordonnées codées en dur.

## 9.7 Carte réalisée (2026-12-23) 🟢

Décisions prises en voyant la première version :

- **Pas d'océan.** Un océan faisait perdre beaucoup de cases. L'eau couvre **6,5 %** de la carte, comme l'ancienne :
  - un **lac** de 8 à 60 cases autour de chacun des 12 pentagones ;
  - d'autres lacs dans les terres, de préférence dans les creux du relief.
  
  Les terres forment un seul grand continent.
- **Les donjons sont sur une carte à part**, comme à l'époque : on y entre par une case d'entrée du monde (ch. 11). Les sections 9.4 (îles) et 11.7 B sont modifiées en conséquence.
- **Champ de vision** : un **cercle** d'environ 13 cases de diamètre autour du personnage.
- **Le monde** : un globe centré sur le personnage, avec son champ de vision. On le fait tourner en le faisant glisser et on zoome (molette, pincement, boutons) pour passer de la région au monde entier. Il remplace la mini-carte, jugée inutile.
- **Se déplacer : une rosace** de 6 directions (N, NE, SE, S, SO, NO), qui indique le terrain et le coût de chaque direction. La carte est dessinée **sans damier** : un paysage continu.
- **Capitale sur 14 cases**, en rangées de 2, 3, 4, 3 et 2 (proposition de l'utilisateur). On y circule comme sur une route (2 PA).
- **Au moins deux routes d'accès** par capitale ; toutes les capitales sont reliées entre elles.
- **Routes** : le générateur enregistre leur tracé ; le terrain d'origine reste sous la route et en donne le fond.
- Chaque race a sa couleur sur le globe.
- **Orientation** : les hexagones du globe ne sont jamais tout à fait alignés sur le nord. La vue (et le globe centré sur le personnage) tourne d'au plus 30° pour que les 6 cases voisines tombent exactement sur les directions de la rosace.
- **Graphismes** : les tuiles d'origine (dépôt `Starshine-images`) remplissent les hexagones. Les routes sont dessinées comme des chemins qui relient les cases voisines, dans les 6 directions. Les capitales reprennent l'image 3 × 2 de l'époque, recomposée et découpée à la forme de la case. Les transitions entre terrains (jointures) viendront plus tard.

## Questions ouvertes

Aucune.
