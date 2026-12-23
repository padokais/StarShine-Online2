# Livre des règles — Chapitre 13 : propositions générales

Propositions de l'utilisateur, faites une fois la revue de l'existant terminée (2026-12-23).
Statut : 🟡 à discuter · 🟢 validé · 🔴 à changer

Les quêtes à plusieurs niveaux sont déjà traitées au ch. 8.7.

---

## 13.1 Une ville où l'on se promène 🟡

**Idée** : rendre l'interface de ville plus conviviale. Dans Royaume d'Andoras, on se promenait dans la ville pour aller voir les bâtiments et les PNJ. La page d'archive (web.archive.org) n'a pas pu être lue par l'outil : l'organisation exacte d'Andoras reste à décrire par l'utilisateur.

**À l'époque dans SSO** : la ville est un **menu**. On clique sur l'université, l'école de combat, la taverne… Il y a les bâtiments à niveaux (mur, forgeron, armurerie, écoles de combat et de magie, du cuivre au platine) et les services (université, taverne, hôtel des ventes, bureau des quêtes, écurie, alchimiste, poste, QG). Le dump contient 69 PNJ.

**Proposition** :
- La ville est une **petite carte** à part, faite de cases comme le monde (ex. 7 × 7 hexagones) : rues, places, bâtiments.
- Chaque bâtiment occupe une case et a un **aspect selon son niveau** (forgeron de cuivre, d'or…). Entrer dans un bâtiment ouvre son interface actuelle. Les PNJ (quêtes, marchands, archiviste) se trouvent à des endroits fixes.
- **Se déplacer en ville est gratuit** (0 PA) en temps de paix. La ville reste rapide à utiliser : un menu de raccourcis donne aussi accès à chaque bâtiment, pour qui ne veut pas marcher.
- Le plan de la ville est le même pour toutes les capitales, avec un style selon la race (tuiles). Les bourgs ont une version réduite.
- **Zone sûre** : le temple (lieu de résurrection) est une case où l'on ne peut jamais être attaqué.

## 13.2 Lutter contre les bots 🟡

**Constat** : sur la fin, on soupçonnait des bots pour les actions PvP et RvR. Ils agissaient dès que les PA revenaient, ou dès qu'un ennemi apparaissait. **Idée** : un captcha rapide.

**Proposition**, en couches, presque invisibles pour un vrai joueur :

1. **Jeton par action** : chaque bouton d'action porte un jeton à usage unique, valable quelques minutes. Un script qui rejoue des requêtes sans charger les pages ne fonctionne plus.
2. **Limites de rythme** : un nombre maximal d'actions par minute, au-dessus de ce qu'un humain fait.
3. **Score de suspicion**, calculé sur le serveur à partir de :
   - la **régularité** des délais entre actions (un humain est irrégulier) ;
   - le jeu **sans pause**, 24 h sur 24 ;
   - des **temps de réaction** trop courts (attaquer un ennemi moins d'une seconde après son arrivée).
4. **Défi seulement en cas de doute** : au-delà d'un seuil, la prochaine action PvP ou RvR demande un petit défi.
   - Soit une preuve de travail calculée par le navigateur, quelques secondes sans clic : bibliothèque libre comme ALTCHA. **Pas de reCAPTCHA de Google** : pas de pistage, et le jeu reste 100 % gratuit (P6).
   - Soit une question dans l'univers du jeu (« clique sur le loup »).
5. **Journal pour les admins** : les scores élevés sont signalés, et la sanction reste une décision humaine.

Un joueur normal ne voit jamais de défi, ou très rarement.

## 13.3 Destruction d'une capitale : débuff pour les deux royaumes 🟡

**Idée** : quand une capitale est rasée, les deux royaumes subissent un débuff.

**Rappel** (ch. 5.5 et 5.8) : la capitale rasée se reconstruit pendant 31 jours. La résurrection y est à 5 % au départ, puis remonte. Les fonctions du royaume reviennent par paliers.

**Proposition** :
- **Royaume vaincu, « ville en ruines »** : production des ressources réduite (ex. −30 %).
- **Royaume vainqueur, « épuisement de guerre »** : les armes de siège et les constructions militaires coûtent plus cher (ex. +30 %), et la régénération des PA de ses joueurs en RvR est réduite (ex. −10 %). Cela évite d'enchaîner deux capitales et freine l'effet boule de neige.
- **Évolution lissée (P4)** : `effet = effet initial × e^(−jours / 10)`. Le débuff est à 37 % de sa force après 10 jours et à 5 % après 30 jours, puis il disparaît à la fin de la reconstruction.

## 13.4 Sièges : famine et incursions 🟡

**Idée** : avec une ville explorable (13.1), un siège devient plus vivant. La nourriture vient à manquer, ce qui aggrave la famine, et les envahisseurs peuvent faire des incursions dans la ville, mais ils le paient cher.

**Ville assiégée** : une capitale est assiégée tant qu'une arme de siège ennemie l'a touchée dans les dernières 24 h, ou qu'une construction militaire ennemie se trouve à moins de 3 cases.

**Famine de siège** :
- Pendant un siège, le stock de nourriture du royaume ne reçoit plus que la production des cases **proches de la capitale** (ex. 10 cases), au lieu de tout le territoire.
- La famine se calcule ensuite comme au ch. 6.3, avec ses courbes lissées. Un long siège affame la ville, un siège court ne change presque rien.
- Les provisions des alchimistes (ch. 7.8 C) prennent tout leur sens.

**Incursion** :
- Une fois le **mur à 0**, les envahisseurs peuvent **entrer dans la ville** (carte 13.1).
- Les règles y sont coûteuses pour l'attaquant :
  - chaque pas coûte **3 fois plus** de PA ;
  - attaquer coûte **2 fois plus** ;
  - les défenseurs récupèrent leurs PA comme d'habitude.
- **Gardes** : des PNJ défendent la ville, et leur force dépend du niveau des bâtiments.
- Les envahisseurs peuvent attaquer les **bâtiments** de l'intérieur (ch. 5 : dégradation, points de victoire), mais **jamais le temple** (zone sûre).
- Un envahisseur tué en ville ressuscite chez lui, avec le mal de résurrection.

## 13.5 Le Conseil des royaumes et l'armistice 🟡

**Constat** : on était souvent en guerre permanente, sans issue. **Idée** : un conseil, sur le modèle de l'ONU, qui réunit rois et ministres pour voter un armistice. Une fois les termes acceptés (ressources, territoires…), l'armistice est signé. Les actions RvR entre les deux royaumes sont alors impossibles pendant une durée fixée.

**Proposition** :
1. **Proposition** : le roi (ou le ministre militaire) d'un royaume en guerre propose un armistice à l'autre. Les termes sont choisis dans une liste fermée, pour que le code puisse les appliquer :
   - versement de stars ou de ressources ;
   - cession de cases ou de bourgs ;
   - libération de prisonniers ;
   - durée de l'armistice (ex. 7 à 30 jours).
2. **Vote** : dans chacun des deux royaumes, le roi et les ministres votent. L'armistice est accepté par la **majorité** de chaque conseil, roi compris. Le vote dure au plus 48 h.
3. **Signature** : les termes sont appliqués automatiquement. La diplomatie passe à « paix » et reste **verrouillée** pour la durée de l'armistice.
4. **Effet** : aucune action RvR entre les deux royaumes (attaque de joueur, de construction, pose de drapeau sur le territoire de l'autre, armes de siège).
5. **Conseil des royaumes** (le côté « ONU ») : quand une guerre dure plus de 30 jours, les **autres royaumes** peuvent proposer un armistice. Leurs rois votent, et la proposition est soumise ensuite aux deux belligérants. Le conseil peut **proposer** mais pas **imposer**.

---

## Décisions et idées

À venir.

## Questions ouvertes

1. **Ville (13.1)** : peux-tu décrire en quelques mots l'organisation d'Andoras (plan avec quartiers ? on cliquait sur des bâtiments dans une image ?), ou coller le texte de la page ? La carte en hexagones proposée te convient-elle ?
2. **Bots (13.2)** : d'accord pour des défis seulement en cas de doute, plutôt qu'un captcha systématique ?
3. **Capitale rasée (13.3)** : les deux débuffs et les valeurs de départ (−30 % de production, +30 % de coût militaire, −10 % de PA en RvR, décroissance sur 10 jours) te conviennent-ils ?
4. **Sièges (13.4)** : la définition du siège, la famine de siège et les coûts d'incursion (×3 pour se déplacer, ×2 pour attaquer) te conviennent-ils ?
5. **Armistice (13.5)** :
   - Le Conseil des royaumes doit-il pouvoir **imposer** un armistice, ou seulement le proposer ?
   - Quelle durée d'armistice : fixe, ou choisie dans les termes ?
