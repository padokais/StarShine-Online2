# Annexe : sources et cohérence avec les dépôts

Tour de cohérence des chapitres 1 à 13 avec les six dépôts de l'organisation `StarshineOnline` sur GitHub (2026-12-23).
Statut : 🟡 à discuter · 🟢 validé · 🔴 à changer

---

## Les six dépôts 🟢

| Dépôt | Contenu | Utilité pour la réécriture |
|---|---|---|
| **Starshine-Online** | Code du jeu (PHP), de 2008 à mai 2019, et 250 mises à jour SQL | Source des règles des chapitres 1 à 12 |
| **Starshine-tools** | Scripts d'administration, et **dump de la base du 2013-10-02** (`starshine.sql.bz2`) | Catalogues : monstres, classes, compétences, sorts, objets, constructions, PNJ, donjons… Copié dans [donnees/](donnees/) |
| **Starshine-images** | 9 257 images : monstres, tuiles de terrain, décors, bâtiments, avatars, interface, sons | Graphismes à reprendre (ch. 9, 11, 13.1) |
| **Starshine-docs** | Documentation générée à partir du code de septembre 2014 (version 0.9) | Rien de nouveau : ce code est déjà dans l'historique git du jeu |
| **jappix** | Copie d'un client de discussion en ligne (XMPP) | Le jeu avait une **discussion intégrée** (voir S6) |
| **jabberd2** | Copie d'un serveur XMPP | Idem |

## Le dump n'est pas l'état final 🟢

- **Mises à jour postérieures au dump** : il date du 2 octobre 2013. Le dépôt du jeu contient 26 mises à jour SQL plus récentes (octobre 2013 à mai 2018). Les plus importantes :
  - achievements (octobre 2013, environ 130 modifications) ;
  - classes (février 2016, voir ch. 12) ;
  - 147 armures (mars 2016) ;
  - techniques et sorts de combat (mars 2016 : 73 ajouts, 145 modifications) ;
  - bâtiments de ville, objets du royaume et quêtes (2015, 2018).
- **Mises à jour incomplètes avant le dump** : le dump liste les mises à jour qu'il a reçues (table `db_auto_maj`), mais certaines ne sont pas passées en entier. Exemple : `update_20130304.sql` (points de victoire des forts, voir ch. 5) bute sur une erreur de syntaxe dès sa première ligne.
- **Conséquence pour l'import** :
  - on reconstruira l'état final en rejouant, sur le dump, toutes les mises à jour qu'il n'a pas reçues, plus celles qui ont échoué ;
  - on le fera dans une base MariaDB portable, installée dans le dossier de l'utilisateur sans droits d'administrateur ;
  - chaque écart sera signalé.

---

## Écarts trouvés

### S1. Le niveau ne vient plus de l'expérience depuis 2016 🟡

Le **28 février 2016** (commit `9c912e48`, « nouvelle méthode pour calculer le niveau et disparition de l'expérience »), le système de progression a changé :

- **Avant (2008-2015)**, c'est ce que décrit le ch. 1.6 : on gagne de l'XP en combattant et en faisant des quêtes, et le niveau suit l'XP (`n × (n + 1) / 2 × 8 000`).
- **Après (2016-2019)** :
  - **Avancement** : un pourcentage de 0 à 100. Il mesure où en sont les compétences du personnage dans son arbre de classe : chaque rang compte pour 25 %. Pour chaque compétence, on interpole entre ses repères : le minimum demandé, le plafond de la classe précédente, le prérequis de la classe suivante, le plafond de la classe actuelle. On fait ensuite la moyenne de toutes les compétences.
  - **Niveau** = `⌈avancement / 5⌉`, de 1 à 20. Chaque niveau gagné donne un point SSO. L'avancement ne baisse jamais.
  - **XP** : encore calculée dans le code, mais **elle ne sert plus à rien**. Le message « vous gagnez X XP » a été retiré.
  - **Niveau de référence du serveur** : `⌈avancement de référence / 5⌉`, déjà utilisé au ch. 8.3.

Le livre (ch. 1.6, 3, 8, 11) est écrit sur la version **avant 2016**, sans doute celle que l'utilisateur a connue. Il faut choisir (voir les questions ouvertes).

### S2. Auto-équilibrage de la montée des compétences (2016) 🟡

Depuis 2016, la chance de monter une compétence (ch. 7.1) est multipliée par un coefficient de rattrapage :

`coefficient = avancement théorique / avancement réel de la compétence`

- **Avancement théorique** : il dépend de l'âge du personnage et de l'âge du serveur. Il suit une courbe par morceaux : 20 % à 30 jours, 45 % à 90 jours, 70 % à 180 jours, 100 % à 300 jours pour un personnage. Le serveur suit la même courbe, mais plus lente (60 / 365 / 700 / 1 000 jours).
- Un joueur **en retard** apprend plus vite, un joueur **en avance** apprend plus lentement. Les nouveaux venus rattrapent les anciens.
- L'artisanat a son propre calcul, pour qu'un artisan ne fasse pas monter son niveau de combat en forgeant.

**Bug repéré (S2-a)** :
- Au-delà de 90 jours, le calcul de l'avancement théorique lit une variable globale (`$G_tps_avanc`) non déclarée dans la fonction. Il passe donc directement à 100 %.
- Effet : au 91e jour, le coefficient d'apprentissage **double brutalement** (45 % → 100 % visés).
- Source : `perso.class.php:927-930`.

### S3. Dépenses de points de victoire 🟢

Catalogue retrouvé (table `point_victoire_action`), qui complète le ch. 5.6 :

| Action | Coût | Effet | Durée |
|---|---|---|---|
| Festin | 10 | Supprime la famine pour tous les habitants | immédiat |
| Moral | 20 | +10 % d'honneur gagné | 31 jours |
| Moral II | 40 | +20 % d'honneur gagné | 31 jours |
| Rune royale | 20 | +2 RM | 7 jours |
| Rush | 20 | Déplacements moins chers en PA | 1 jour |

### S4. Grades militaires 🟢

Catalogue retrouvé (table `grade`), qui complète le ch. 4.5. Places = `2^facteur`.

| Grade | Rang | Honneur minimum | Places |
|---|---|---|---|
| Citoyen | 0 | 0 | sans limite |
| Recrue | 1 | 150 | 256 |
| Soldat | 2 | 600 | 128 |
| Lieutenant | 3 | 2 400 | 64 |
| Capitaine | 4 | 9 600 | 32 |
| Commandant | 5 | 38 400 | 16 |
| Colonel | 6 | 90 000 | 8 |
| Général | 7 | (nommé, pas de seuil) | 1 |
| Roi | 8 | (élu) | 1 |

### S5. Constructions et armes de siège 🟢

Catalogue complet retrouvé : voir l'annexe du ch. 5, qui remplace la reconstitution partielle. Il reste une question sur les portées (voir ch. 5).

### S6. Discussion intégrée 🟡

Les dépôts `jappix` et `jabberd2` montrent que le jeu avait une **discussion en direct** (XMPP), avec un salon par royaume, dont le roi était administrateur. Ses comptes étaient liés à ceux du jeu (`Starshine-tools/jabber`). Le livre n'en parle pas encore.

Proposition : une discussion intégrée simple, sans XMPP : salons de royaume, de groupe, d'alliance (utile pour l'armistice, ch. 13.6) et salon général. Elle passe par le serveur du jeu (WebSocket) et la modération reste possible. Les synchros hors jeu (P3) ne changent pas : on garde la messagerie et le forum.

### S7. Corrections faites dans les chapitres 🟢

- **Ch. 5** : annexe des constructions remplacée par le catalogue du dump. Points de victoire 5 / 10 / 20 (forts) et 4 / 8 / 12 (bourgs), selon l'intention de 2013. Tableau des armes de siège ajouté.
- **Ch. 7.1** : le coefficient d'apprentissage n'est pas « celui de la classe ». Il vaut 1 jusqu'en 2015, puis c'est l'auto-équilibrage (S2).
- **Ch. 9** : les tuiles viennent du dépôt `Starshine-images`.
- **Ch. 12** : valeurs de 2016 signalées (prérequis, plafonds des hybrides, blocage).
- **Ch. 1.6** : marqué « à discuter » en attendant le choix de S1.

Les chapitres 2, 3, 4, 6, 8, 10, 11 et 13 sont cohérents avec les dépôts. Seule exception : les mentions d'XP, qui dépendent de S1.

---

## Questions ouvertes

1. **S1 : quel système de niveau ?**
   - a) **XP**, comme jusqu'en 2015 : celui du livre, et sans doute celui que tu as connu.
   - b) **Avancement**, comme en 2016-2019 : le niveau suit les compétences et l'XP disparaît.
   - c) **XP** pour le niveau, **plus le rattrapage de 2016** (S2, bug corrigé et courbe lissée) pour la montée des compétences.

   Je recommande **c** : on garde la boucle de jeu « chasser pour progresser » que tu connais, et les nouveaux joueurs rattrapent les anciens, ce qui compte avec des parties qui recommencent (ch. 10).
2. **S6 : discussion intégrée** : en veux-tu une ?
