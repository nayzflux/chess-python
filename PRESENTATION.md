# Présentation du Projet d'Échecs

Bonjour à tous, aujourd'hui nous allons vous présenter notre projet d'implémentation d'un jeu d'échecs en Python. L'objectif de cette présentation n'est pas de lire le code ligne par ligne, mais plutôt de vous expliquer la logique et l'architecture qui se cachent derrière notre jeu.

## 1. Les Règles du Jeu : Ce que nous avons implémenté

Pour commencer, faisons un point sur les règles des échecs. Notre but était d'avoir un jeu fonctionnel et fidèle aux règles officielles.

**Ce qui est implémenté :**
*   Le déplacement standard de toutes les pièces (Pion, Tour, Cavalier, Fou, Reine, Roi).
*   Rappel des mouvements autorisés :
	*   **Pion** : avance d'une case (deux au premier coup), capture en diagonale.
	*   **Tour** : se déplace en ligne droite (horizontale/verticale).
	*   **Cavalier** : se déplace en "L" et peut sauter les pièces.
	*   **Fou** : se déplace en diagonale.
	*   **Reine** : combine les mouvements de la Tour et du Fou.
	*   **Roi** : se déplace d'une case dans toutes les directions (et peut roquer sous conditions).
*   Les prises classiques et les prises spécifiques comme la prise "En Passant" pour les pions.
*   Le roque (petit et grand roque) avec la vérification des conditions (pièces non bougées, chemin libre, et roi non attaqué sur le passage).
*   La détection des échecs, des échecs et mats, ainsi que le Pat (égalité quand on ne peut plus jouer).
*   La détection de la nullité par triple répétition de la position.
* Promotion des pièces (quand un pions arrive à la fin du tableau)

**Ce qui n'est pas implémenté :**
*   La règle des 50 coups ne sont pas le focus principal ici.

## 2. Gestion des Déplacements et des Prises

Lorsqu'un joueur entre son coup (par exemple "d4-e5"), on converit ces coordonnées textuelles en indices pour notre plateau (une grille 8x8).

Avant de valider le coup, nous travaillons sur une **simulation du tableau** : on copie l'état actuel du plateau, on applique le mouvement sur cette copie.

*   **Vérification du déplacment :** 
Chaque type de pièce possède une liste des vecteurs de déplacement autorisés. 
Pour les pièces à longue portée (Fou, Tour, Reine), nous utilisons une fonction qui vérifie si le chemin est libre d'obstacles jusqu'à la case d'arrivée. Les Cavaliers sautent, donc ils ignorent les obstacles.
Pour les pions on verifie leur direction (selon leur couleur), et si c'est leur premier déplacement (possibilité d'avancer de deux cases), et s'ils prennent en diagonale (en passant).
Si le roi se déplace sur une case de roque on verifie qu'il ne s'est pas déplacé et qu'aucun obstacle ou danger ne gène le roque.
*   **Les Prises :** Si la case d'arrivée contient une pièce ennemie et que le mouvement est légal, la pièce est "mangée". Elle est retirée du plateau simulé et ajoutée à la liste des pièces capturées, mettant à jour le score du joueur. Le cas de la prise "en passant" est géré en mémorisant si le coup précédent de l'adversaire était une avance de pion de deux cases.

Si toutes ces conditions sont remplies sur le plateau simulé, nous validons le coup... à une condition majeure : le Roi ne doit pas être menacé.

## 3. Détection : Échecs, Clouages et Échec et Mat

C'est la partie la plus critique du jeu des échecs.

*   **L'Échec :** Pour savoir si un Roi est en échec, nous calculons "tous les coups d'attaque" de toutes les pièces adverses. Si la position actuelle de notre Roi se trouve dans cette liste de cases attaquées, alors il est en échec. C'est pour cela que la simulation est si importante : après avoir appliqué un mouvement sur le `simulation_board`, nous recalculons la liste des cases attaquées par l'adversaire sur ce nouveau plateau. Si notre Roi s'y trouve, cela signifie que le coup saisi nous exposait, le coup est donc immédiatement annulé et refusé.
*   **Le Clouage :** Le clouage est géré naturellement par cette même mécanique. Si vous essayez de bouger un Cavalier cloué par un Fou adverse, la simulation appliquera le mouvement, s'apercevra que le Roi est désormais exposé, et refusera votre coup.
*   **L'Échec et Mat :** Au début du tour d'un joueur, nous vérifions s'il est en échec. Si c'est le cas, nous générons absolument *tous* les coups légaux possibles pour ce joueur. Nous simulons chacun de ces coups un par un. Si aucun de ces coups ne permet de faire disparaître l'échec (le Roi reste attaqué dans toutes les simulations), alors c'est un Échec et Mat, et la partie est terminée.
*   **Le Pat (Égalité) :** La logique du Pat découle de la même mécanique de détection. Si c'est au tour d'un joueur, que son Roi **n'est pas** en échec, mais que la liste de tous ses coups légaux est vide (chaque coup qu'il essaie de jouer le met en échec sur le plateau simulé), alors c'est un Pat et la partie se termine par un match nul.

## 4. Gestion de l'Historique (Nul par Triple Répétition)

Aux échecs, si une position exacte se reproduit trois fois (avec le tour au même joueur, et les mêmes droits de roque ou de prise en passant), la partie est déclarée nulle. 

Pour gérer cela sans saturer la mémoire du programme avec des centaines de copies complètes du plateau, nous utilisons le **Hashing** (une empreinte numérique unique).

À chaque fin de tour, nous combinons plusieurs informations :
1.  L'état du plateau (la position exacte, la couleur et le type de chaque pièce, si elle a déjà bougé).
2.  L'état des joueurs (s'ils ont encore le droit de roquer, et quelle pièce peut être prise en passant).
3.  À qui c'est le tour de jouer.

Nous passons toutes ces données dans un algorithme (SHA-256) qui nous donne une simple chaîne de caractères unique : un Hash. 
Nous stockons ce Hash dans un dictionnaire (l'historique) en comptant combien de fois il a été vu. Si le compteur d'un Hash atteint 3, la fonction de vérification de l'historique lève le drapeau de la triple répétition !

## Conclusion

En résumé, notre jeu repose sur une mécanique robuste de validation spatiale couplée à un système de "simulation avant validation" pour garantir le respect absolu de la protection du Roi. L'utilisation d'empreintes cryptographiques permet une gestion élégante de l'historique pour les règles de nullité.

Merci de votre attention, nous sommes à votre disposition si vous avez des questions !