# Destroyer

Petit module Maya développé pour le TP4 du cours NAND403. Il ajoute une shelf **Destroyer** avec un bouton qui ouvre une fenêtre PySide6 permettant de créer des fragments à partir d'un objet polygonal dans la scène Maya, puis de leur appliquer une simulation physique avec Bullet pour créer une explosion.

## Installation / À VALIDER À LA FIN

1. Copiez **`Destroyer.mod`** et le dossier **`Destroyer`** dans le dossier `modules` de Maya, côte à côte : `C:\Users\<nom>\Documents\maya\modules`
>Note : Si le dossier `modules` n'existe pas, créez-le.
2. Redémarrez Maya complètement (un module n'est lu qu'au démarrage).
3. Un onglet **Destroyer** apparaît dans la shelf.

## Utilisation / À VALIDER À LA FIN

1. Cliquez sur l'onglet **Destroyer** de la shelf, puis sur le bouton **Destroyer**.
2. Sélectionnez un objet polygonal dans la scène Maya.
3. Réglez la quantité de fragments et la seed aléatoire.
4. Cochez ou non le paramètre du matériau selon vos besoins.
>    4.1 Coché   -> Conserve le même matériau qu'à l'extérieur.
>    4.2 Décoché -> Crée un nouveau matériau unique pour toutes les nouvelles faces intérieures.
5. Cliquez sur **Fracture Object** pour générer les fragments.
6. Sélectionnez un groupe de fragments créé dont le nom se termine par **_Destroyer** ou **_Destroyer suivi d'un numéro**.
7. Réglez l'**Explosion Strength**, puis cliquez sur **Setup Explosion Physics** pour préparer la simulation physique.
8. Cliquez sur **Play** dans la **timeline** de Maya pour voir les fragments réagir à la simulation.
>Important : Chaque nouvelle fracture doit être créée à partir du mesh original.

## Bullet Solver

`**Destroyer** crée automatiquement un **Bullet Solver** lors de la configuration de la première simulation physique.`
Ce même **Bullet Solver** est réutilisé pour `toutes les explosions créées dans la scène` avec l'outil. Il ne faut donc pas le supprimer, puisqu'il est nécessaire au fonctionnement des simulations physiques des différents groupes de fragments.

## Annulation (CTRL + Z)

Les opérations effectuées avec **Destroyer** peuvent être annulées avec **CTRL + Z** dans Maya.
1. Après **Fracture Object**, **CTRL + Z** annule la création du dernier groupe de fragments.
2. Après **Setup Explosion Physics**, **CTRL + Z** annule la configuration physique du dernier groupe de fragments sélectionné.

## Limitations

1. Le mesh doit être placé au centre de la scène. Les fragments ont leur propre point de pivot centré.
2. Destroyer conserve les matériaux existants sur les faces extérieures.
3. Les faces intérieures peuvent recevoir un seul matériau.
4. Si le mesh possède plusieurs matériaux, l'outil doit créer un nouveau matériau unique pour les nouvelles faces internes.
5. Certaines cellules Voronoï peuvent ne pas produire de fragments valides lors des opérations d'intersection. Ces cellules sont ignorées, ce qui peut entraîner un nombre final de fragments inférieur à la quantité demandée et peuvent entraîner la présence de trous dans le résultat final.
6. à suivre...