# Livre des règles — Principes de conception

Principes transverses validés, à appliquer à toutes les formules de la réécriture.

## P1. Garder l'esprit du jeu

Les formules du code d'origine servent de base. On ne change une règle que si on en a discuté.

## P2. Corriger les bugs

Tout comportement du code d'origine qui contredit l'intention visible (règle affichée, commentaire, nom de variable) est un bug, et il est corrigé.

## P3. Ce qui rend le jeu prenant n'est pas touché pour l'instant

Synchros, stratégie hors jeu, organisation des royaumes : on n'y touche pas lors de la première version.

## P4. Lisser les formules : pas de seuils brutaux (2026-12-17)

Les gains et les pertes doivent **évoluer de façon continue**. Un petit changement de situation (un niveau d'écart, une case de distance) ne doit jamais provoquer un saut brutal du résultat.

Concrètement :
- remplacer les « tout ou rien » et les coupures nettes par des courbes continues (exponentielles, logistiques) ;
- quand une borne est nécessaire, l'atteindre progressivement (asymptote) plutôt que par un plafond sec ;
- les états discrets du jeu (relations diplomatiques, rangs, races) restent discrets : le lissage concerne les grandeurs numériques.

Seuils déjà identifiés à lisser :

| Où | Seuil actuel | Chapitre |
|---|---|---|
| XP selon l'écart de niveau | 0 XP à −5 niveaux, linéaire sans limite au-dessus | 3.2, 3.3 |
| Partage en groupe selon la distance | 100 % jusqu'à 10 cases, puis chute à 78 % à 11 cases | 3.1 |
| Perte d'honneur à la mort | symétrique, nulle contre un monstre de son niveau | 3.5 |

La liste s'allongera au fil des chapitres.
