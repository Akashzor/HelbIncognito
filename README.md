HELBIncognito – Projet Programmation Web II 2026-2027

1. Résumé du projet final fonctionnel

HELBIncognito est une application web multijoueur où les utilisateurs jouent à un jeu de vote anonyme.

Une partie = plusieurs manches de durée limitée, avec un chat commun.

Une manche :

Chaque joueur reçoit au début de la manche un pseudonyme aléatoire de n caractères (A-Z, a-z, 0-9), différent à chaque manche → impossible de reconnaître un joueur d'une manche à l'autre.
Un joueur qui a envoyé au moins un message doit voter pour un autre joueur (jamais lui-même) via une liste de boutons radio. Il peut changer son vote jusqu'à la fin de la manche.
Un joueur sans message est abstentionniste : son vote n'est pas comptabilisé.
Fin du timer : le joueur avec le plus de votes gagne 1 point. En cas d'égalité au sommet (ou aucun vote) : aucun point.
Le chat a un cooldown (un message max. toutes les X secondes) et une longueur max. de message, définis à la création de la partie.
On peut rejoindre une manche en cours.

Fin de partie : le joueur avec le plus de points gagne (égalité au sommet → pas de gagnant). Un récapitulatif est affiché : vainqueur de chaque manche (ou « égalité »), points de chaque joueur par manche, et classement final.

Fonctionnalités à livrer :

Inscription / connexion / déconnexion.
Profil utilisateur (modifiable) + page profil publique avec graphique d'activité (parties jouées par jour + parties gagnées par jour).
Création et gestion de parties (titre, description courte, nombre de manches, cooldown, longueur max. de message, nombre de joueurs minimum ≥ 1).
Interface de jeu temps réel (sans recharger la page) : chat, vote, timer, classement avec vrais pseudos.
Page d'accueil : parties publiques rejoignables, triées par activité (plus de joueurs d'abord).
Section « Parties finies » : ordre chronologique décroissant ; on peut revoir tous les messages de chaque manche et le résultat final.