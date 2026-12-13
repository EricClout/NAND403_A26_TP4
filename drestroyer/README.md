# Destroyer

Petit module Maya pour le TP4 du cours NAND403. Il ajoute une shelf **Destroyer** avec un bouton qui ouvre une fenêtre PySide6 permettant de créer une explosion à partir d'un FBX dans la scène Maya.

## Installation

1. Copiez **`Destroyer.mod`** et le dossier **`Destroyer`** dans le dossier `modules` de Maya, côte à côte : `C:\Users\<nom>\Documents\maya\modules`
>Note : Si le dossier `modules` n'existe pas, créez-le.
2. Redémarrez Maya complètement (un module n'est lu qu'au démarrage).
3. Un onglet **Destroyer** apparaît dans la shelf.

## Utilisation

1. Cliquez sur l'onglet **Destroyer** de la shelf, puis sur le bouton **Destroyer**.
2. Sélectionnez un objet polygonal dans la scène Maya.
3. Réglez l'intensité de fracture et la seed.
4. Cliquez sur Fracture Object pour générer les fragments.
5. Réglez le bevel, les matériaux intérieurs et la quantité de petits débris.
6. Cliquez sur Setup Explosion Physics pour préparer la simulation physique.
7. Cliquez sur Play dans la timeline de Maya pour voir l'explosion.

## Limitations

