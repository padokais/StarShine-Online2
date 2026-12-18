# Livre des règles — Chapitre 9 : la carte

Sources : `sql/map.sql` (carte de l'époque), `fonction/base.inc.php` (`type_terrain_find_all`, `cout_pa`, `cout_pa2`, `detection_distance`), `inc/ressource.inc.php`, `maree.php`, `journalier2-royaumes.php`.
Statut : 🟡 à discuter · 🟢 validé · 🔴 à changer

Décisions déjà prises au ch. 4 : races tirées au hasard à chaque partie, capitales **non figées**, espacées, avec le terrain favori de la race à proximité. Le territoire d'une race non ouverte est une zone neutre.

---

## 9.1 La carte de l'époque 🟡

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

## 9.2 Déplacement 🟡

Coût en PA par case :

| Plaine | Forêt | Désert | Glace | Marais | Montagne | Terre maudite | Route | Eau |
|---|---|---|---|---|---|---|---|---|
| 4 | 6 | 5 | 5 | 5 | 6 | 5 | 2 | infranchissable |

**Terrain favori** (−1 PA) : barbare glace, elfes forêt, mort-vivant marais, nain montagne, scavenger désert, vampire terre maudite. Humains, corrompus, orcs et trolls n'en ont pas.

Modificateurs, dans l'ordre :
1. −1 PA sur son propre royaume, et −1 PA avec un buff de vitesse (sans descendre sous 2) ;
2. +1 PA en diagonale ;
3. multiplicateurs : mal de résurrection, maladies, enracinement, et bâtiments ennemis qui ralentissent ;
4. arrondi, puis minimum 2 PA (3 en diagonale).

## 9.3 Problèmes de l'ancienne carte 🔴

| # | Problème | Effet | Source |
|---|---|---|---|
| C1 | Carte à bords, capitales fixes | **Effets de coin** : certaines races coincées contre un bord, avec moins de voisins et moins de terrain à conquérir | `map.sql` |
| C2 | Carte dessinée à la main | Terrains et ressources **inégaux** autour des capitales ; impossible de refaire une carte à chaque partie | `map.sql` |
| C3 | Zone du tutoriel codée en dur par coordonnées | Casse dès que la carte change | `base.inc.php` (`cout_pa2`) |
| C4 | 4 races sans terrain favori | Pas de bonus de déplacement pour elles. Voulu ou oubli ? | `cout_pa` |

---

## 9.4 Proposition : une carte en globe 🟡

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

## 9.5 Proposition : une carte générée à chaque partie 🟡

Sans graphiste, on ne peut pas dessiner une belle carte à la main à chaque partie. On propose plutôt de la **générer** :

1. **Terrains** : générés par bruit (relief, humidité, température), avec les parts de 9.1 comme cible.
2. **Capitales** : pour les races tirées, placées le plus loin possible les unes des autres (sur un tore, réparties régulièrement). On s'assure que le terrain favori est présent à proximité.
3. **Contrôle d'équilibre** : on calcule ce que rapporterait le territoire autour de chaque capitale (production par paquets de 10 cases, ch. 6.2). Si l'écart dépasse ±10 % entre les races, on **régénère** la carte.
4. **Routes** : tracées entre les capitales.
5. **Graine** : la carte est reproductible à partir d'un nombre, conservé pour chaque partie.

**Graphismes** : la carte est faite de **tuiles** (une image par terrain, avec des transitions), pas d'une grande image peinte. On reprend les tuiles de l'époque, retrouvées dans l'historique git. Un graphiste pourra les remplacer plus tard, sans rien changer aux règles.

**Taille** : par défaut celle de l'époque (environ 190 × 190), dimensionnée pour **toutes** les races, puisque les races non ouvertes restent des zones neutres (ch. 4).

---

## Questions ouvertes

1. Globe : **A (tore)** ou **B (cylindre avec pôles glacés)** ?
2. Carte générée à chaque partie, avec contrôle d'équilibre : d'accord ?
3. C4 : humains, corrompus, orcs et trolls doivent-ils avoir un terrain favori ? Par exemple plaine pour les humains et marais pour les trolls, ou un autre avantage ?
