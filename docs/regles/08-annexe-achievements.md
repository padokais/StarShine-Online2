# Annexe du chapitre 8 : catalogue des achievements

Source de référence : le **tableau de travail de 2013** fourni par l'utilisateur, copié tel quel dans [donnees/achievements-2013.csv](donnees/achievements-2013.csv). Il prime sur les fichiers SQL de l'ancien code : ses seuils sont plus récents (ex. La taille n'est rien : 50 kills au lieu de 1000 ; Sparadrap : 100 000 PV soignés au lieu de 9 999 999) et ses titres ont été corrigés.

Les achievements donnent **uniquement un titre cosmétique** (décision du 2026-12-18).

---

## A. Achievements existants (ids 1 à 195, « vert » dans le tableau) 🟢

Repris avec les seuils et titres du tableau. Format du titre : `ap|av-mot-article-féminin` (`ap` = après le nom, `av` = avant ; article 1 = « le/la », 0 = « l' »).

Regroupements pour ne pas tout recopier :

| Famille | ids | Règle |
|---|---|---|
| Être d'une race | 76–86 | débloqué à la création, secret |
| Tuer N joueurs d'une race | 119–140 (25 et 50), 87–97 (100) | trois paliers par race : 25, 50, 100 |
| Être d'une classe | 145–188 | débloqué en changeant de classe (classes à vérifier au chapitre des classes) |
| Rangs | 98–100 | rang 2, 3, 4 à l'université |
| Drapeaux par terrain | 142, 189–195 | 50 drapeaux sur chaque terrain |
| Tuer N joueurs | 39, 40, 41 | 50, 100, 200 |
| Morts | 42, 43 | 100, 150 |
| Coups critiques | 106–108 | 500, 1000, 2000 |
| PV exacts (secrets) | 56–59, 104 | 1337, 666, 42, 1, 69 PV |

Les 12 achievements jamais débloquables (bug A1) sont **codés** dans la réécriture, avec les seuils du tableau.

Points de détail repérés dans le tableau :
- id 35 (« Mon royaume pour une bière ») n'a pas de variable : débloqué en devenant roi.
- ids 50, 51, 56, 68 n'ont pas de titre (`null`) : on garde sans titre.
- ids 185 à 187 sont vides ; id 188 (classe Champion) n'avait pas de statut.
- ids 60–64 (gobelin artiste, abomination) dépendent de quêtes et d'un événement : à reprendre avec le chapitre des donjons et événements.

## B. Propositions non codées (rouge et bleu dans le tableau, puis lignes sans statut) 🟢 (classement validé)

Environ 125 idées. Classement proposé :

### B1. Faisables dès le départ
Priorité (bleu dans le tableau) : **They told me I could be anything**, **Thank you for assuming the party escort position** (fin du tutoriel), **Quand je pense au nombre de fois où je t'ai sauvé la vie** (200 rez), **I used to be an adventurer like you** (100 en tir à distance), **Godspeed** (111 PV).

Puis : Gear 2 / Gear 3, Insanity wolf, Bang, Je vais dormir tranquille, T'es le plus grand dégueulasse, Quand on tire on raconte pas sa vie, A witch ! BURN, Tu sais que tu as la tête de quelqu'un qui vaut 2000$, Marche ou crève / Péripatéticien / Everyday I'm shuffling, Shiny ! / BFG 9000, Toujours prêt ! / My sword is hatred / My armor is contempt / My shield is disgust, Punching-ball, Like a Snake in a box, Clever girl, Coriolanus, les trois morts par école de magie, Keyser Söze, It's a trap !, You shall not pass !, Bonk, No time to explain, There is too much confusion, Said the Joker to the Thief, I can't get no relief, No reason to get excited, Akatsuki, les quatre Cavaliers et Seigneur de l'Apocalypse, QWOP, At least I have chicken, Sniper Wolf, Kikoolol, It's a long way to the top, Catch the flag !, A bas Louis Croix-V-Baton, 1-2-3 Soleil !, Iznogoud, Colosse de Rhodes, For the emperor ! / Resto du cœur / Reine des Lames, Rosebud, We do not forget, Explorateur, Xenophobe, Coréen, Tu ne voleras pas, Tu ne convoiteras ni… (les deux), Homonculus, Castrateur / Macho, Je retourne toujours ma veste, Le termite (100 armes de siège).

Groupes 100 % (Branlette intellectuelle, Celui qui vit par l'épée) : faisables.

### B2. Liés à des chapitres à venir
- **Royaumes et sièges** (ch. 4 et 5) : We do not sow, Pépin3pommes, T'aurais dû faire edb, Fire and blood, The princess is in another castle / Bastille / Let Troy burn !, King of the hill, Burn baby burn, War.
- **Artisanat et terrain** (ch. 7) : I think we can put our differences behind us, Collectionneur, Bat cave, Promoteur immobilier. S'ajoutent les achievements d'artisan prévus au ch. 7.8.
- **Monstres, dressage, donjons** (chapitres à venir) : Winter is coming, Où est passé la chèvre ?, Fus Ro Dah, And the Heavens shall tremble, Bestiaire, Toi qui entre ici, There must be some way outta here, Bloody pirates !, Buy it use it…, Gotta catch'em all !, les requins et poissons.
- **Fin de partie** : All this has happened before (survivre à un nouveau cycle), All along the watchtower.
- **Classements** : fapfapfap.

### B3. Non transposables tels quels
- **Personnages réels** (admins et joueurs de l'époque : Dalai, BB, 50, Bastounet, Elettar, Scapin, Actéon, Pu, Admiral Awesome, ainsi que Destructeur de monde id 101) : ces personnages n'existeront pas dans la nouvelle partie. À garder en réserve si les anciens admins reviennent (la « surprise »).
- **I am the swarm** (membre de l'Apokalyxte Now) : achievement honorifique, attribué à la main aux anciens membres qui reviennent.
- **Hors jeu** (forum, Daily SSO, bugs signalés) : Tu ne feras pas de faux témoignage, Wikileaks, Reporter, « ne pas cliquer sur le lien forum ». Possibles seulement si le jeu a son propre forum.

## C. Noms à revoir 🟢 (décision : on ne renomme pas pour l'instant)

Quelques noms ou titres visent une personne réelle ou sont insultants : titre « DSK » (id 74), « Homophobe » (id 137), « Your mother is a whore », et le titre « raciste » (id 88). À renommer, en gardant l'humour.
