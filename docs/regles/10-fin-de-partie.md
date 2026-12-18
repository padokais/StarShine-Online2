# Livre des règles — Chapitre 10 : fin de partie

Sources : `journalier2-royaumes.php` (points de victoire quotidiens), ch. 5.6 (gains de points de victoire), `interface/interf_classements.class.php`.
Statut : 🟡 à discuter · 🟢 validé · 🔴 à changer

**Chapitre validé le 2026-12-18** (voir les décisions en fin de chapitre).

---

## 10.1 Ce qui existait 🟡

- Aucune fin de partie n'est codée. Les points de victoire **totaux** servaient seulement au classement des royaumes.
- Gains (ch. 5.6) :
  - **+1 par jour** pour chacune des **4 cases spéciales** de la carte, au royaume qui la contrôle ;
  - destruction d'une construction ennemie : ses points (forteresse 20) ;
  - bâtiment de ville dégradé : niveau² ;
  - **capitale rasée : 100**.
- Tous ces gains sont multipliés par le coefficient de rattrapage `(100 + total du visé) / (100 + total de l'attaquant)`.

## 10.2 Règle proposée par l'utilisateur 🟡

> **100 points de victoire**, puis la partie se termine dans les jours qui suivent.

**Point d'attention** : raser **une** capitale rapporte déjà 100 points, et même plus contre un royaume en tête. Avec un seuil de 100, la première capitale rasée déclenche la fin.

Selon l'intention, deux réglages :

| | Seuil | Effet |
|---|---|---|
| A | 100, comme proposé, et raser une capitale rapporte moins (par exemple 25) | il faut plusieurs grandes victoires |
| B | seuil plus haut (par exemple 300), gains inchangés | même effet, sans toucher au ch. 5 |

## 10.3 Déroulé proposé 🟡

1. **Déclenchement** : un royaume atteint le seuil de points de victoire **totaux**.
2. **Dernière saison** : annonce à tous les joueurs. La partie se termine **N jours plus tard** (par exemple 7 jours). Les autres royaumes peuvent encore rattraper leur retard, grâce au multiplicateur.
3. **Vainqueur** : le royaume qui a le plus de points de victoire totaux à la fin de la saison. Ce n'est pas forcément celui qui a déclenché la fin.
4. **Après la partie** :
   - le classement final est archivé (royaumes, joueurs, achievements) ;
   - les achievements et les titres restent attachés au **compte**, et le joueur les garde d'une partie à l'autre ;
   - nouvelle partie : nouvelle carte générée (ch. 9), nouveau tirage des races (ch. 4), personnages remis à zéro ;
   - l'achievement « All this has happened before » (survivre à un nouveau cycle) prend son sens ici.

---

## Décisions et idées (2026-12-18)

- **Seuil : 500 points de victoire totaux.** Les gains du ch. 5.6 ne changent pas : il faut plusieurs grandes victoires, ou une longue domination.
- **Le vainqueur est le premier royaume à atteindre 500.** Il est désigné tout de suite.
- **Épilogue** : la partie se termine dans les jours qui suivent (7 jours par défaut). Le jeu continue normalement, mais le vainqueur ne change plus. Ensuite, la partie est archivée.
- Nouvelle partie : nouvelle carte, nouveau tirage des races, personnages remis à zéro. Les achievements et les titres restent attachés au compte.

## Questions ouvertes

Aucune.
