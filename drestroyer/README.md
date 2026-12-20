# Destroyer

**Destroyer** est un module développé pour Autodesk Maya 2025/2026 dans le cadre du TP4 du cours NAND403.

Il ajoute une interface graphique PySide6 permettant de fracturer un objet polygonal (Low Poly) en plusieurs fragments à l'aide d'une méthode de découpage Voronoï, puis de préparer une simulation d'explosion physique à l'aide du moteur Bullet intégré à Maya.

>L'outil permet notamment de :
1. Générer des fragments à partir d'un mesh polygonal.
2. Prévisualiser la fragmentation en temps réel.
3. Contrôler la quantité de fragments et la génération aléatoire.
4. Gérer les matériaux des surfaces extérieures et intérieures.
5. Configurer la force et la direction d'une explosion (World).
6. Créer des corps rigides Bullet pour les fragments.
7. Annuler les opérations avec CTRL + Z dans Maya.

## Installation / Structure des fichiers
>Pour installer correctement Destroyer, le fichier **`Destroyer.mod`** et le **`dossier Destroyer`** doivent être placés au même niveau, directement dans le dossier **`modules`** de Maya. (contient les sous-dossiers icons et scripts.)

>Note : Si le dossier `modules` n'existe pas, créez-le.
1. Copiez **`Destroyer.mod`** et le dossier **`Destroyer`** dans le dossier `modules` de Maya, côte à côte : `C:\Users\<user>\Documents\maya\modules`
2. Redémarrez Maya complètement (un module n'est lu qu'au démarrage du logiciel).
3. Un onglet **Destroyer** apparaît dans la shelf avec le bouton de l'outil.

## Interface & Utilisation

1. Cliquez sur l'onglet **Destroyer** de la shelf, puis sur le bouton **Destroyer**.
2. Sélectionnez un objet polygonal dans la scène Maya. \ (L'objet sélectionné doit être le mesh original et non être le parent d'un groupe de plusieurs meshes.)
3. *Réglez la quantité de fragments et la seed aléatoire. \ (Valeurs des quantités de fragments "1 à 1000" et de la seed "0 à 999999".)
4. Cochez ou non le paramètre du matériau selon vos besoins.
    * 4.1 Coché   -> Conserve le même matériau qu'à l'extérieur.
    * 4.2 Décoché -> Crée un nouveau matériau unique pour toutes les nouvelles faces intérieures.
5. Cliquez sur **Fracture Object** pour générer les fragments.
6. Dans l'Outliner, sélectionnez le **groupe parent** se terminant par **_Destroyer** ou **_Destroyer suivi d'un numéro**, pas seulement un fragment isolé.
7. Réglez l'**Explosion Strength** \ (Valeur de la force de l'explosion "1 à 100")
8. Choisissez la direction de la propulsion. Les trois axes (XYZ) sont disponibles avec possibilité de combinaison multiple.
    * Invert Axis : Inverse la direction des axes sélectionnés afin de modifier le sens de l'explosion.
9. Cliquez sur **Create Explosions** pour préparer la simulation physique puis cliquez sur **Play** dans la **timeline** de Maya pour voir les fragments réagir à la simulation.

>Important : Chaque nouvelle fracture doit être créée à partir du mesh original, un mesh à la fois.

## Bullet Solver

**Destroyer** crée automatiquement un **Bullet Solver** lors de la configuration de la première simulation physique.

Ce même **Bullet Solver** est réutilisé pour toutes les explosions créées dans la scène avec l'outil.
>Important : Ne pas supprimer le Bullet Solver, puisqu'il est nécessaire au fonctionnement de toutes les simulations physiques.

## Annulation (CTRL + Z)

Les opérations effectuées avec **Destroyer** peuvent être annulées avec **CTRL + Z** dans Maya.
1. Le **Preview** peut être annulé.
2. Après **Fracture Object**, annule la création du dernier groupe de fragments.
3. Après **Create Explosions**, annule la configuration physique du dernier groupe de fragments sélectionné tout en laissant le groupe de fragments intact.

## Limitations

1. **Destroyer** est principalement conçu pour les objets Low Poly. Le traitement des objets comportant un nombre élevé de polygones (High Poly) peut entraîner des problèmes de performance et des échecs lors des opérations de découpage.
2. Mesh unique et étanche : 1 seul mesh polygonal dans l'Outliner (pas de groupe), volume fermé (watertight) sans coque ouverte, manifold, normales vers l'extérieur, Delete History + Freeze Transformations.
    * Conseil : lancer Mesh > Cleanup (cocher Non-manifold geometry et Lamina faces) en cas d'échec booléen.
* Si le modèle est composé de plusieurs pièces, fusionnez-les par union booléenne (polyBoolOp), pas uniquement avec **Combine**.
* Un seul mesh original peut être sélectionné à la fois.
3. Un seul **Preview** peut être fait à la fois.
4. Il n'est pas possible de relancer **Fracture Object** directement sur un groupe `*_Destroyer` déjà fracturé, repartez toujours du mesh original.
5. Les matériaux pris en charge sont les **standardSurface**
    * Les meshes peuvent utiliser plusieurs matériaux, à condition que toutes leurs faces soient couvertes.
        * Un mesh contenant une ou plusieurs faces sans matériau peut entraîner une perte de l'assignation des matériaux extérieurs lors de la fracture.
    * Les faces intérieures peuvent recevoir un seul matériau.
    * Si le mesh possède plusieurs matériaux, l'option **Keep the original material** doit être décochée.
6. Certaines cellules Voronoï peuvent ne pas produire de fragments valides lors de la création. Ces cellules sont ignorées, ce qui peut entraîner un nombre final de fragments inférieur à la demande et l'apparition de trous.
7. La génération de fractures complexes ou comportant une très grande quantité de fragments peut augmenter le temps de calcul.
8. Le moteur **Bullet** doit être disponible dans l'installation de Maya pour utiliser les simulations physiques.

## Avertissement de sécurité Maya

Lors du premier démarrage de Maya après l'installation de Destroyer, Maya peut afficher une fenêtre intitulée **Secure UserSetup Checksum Verification**.

Cette vérification est liée au fichier **userSetup.py**, utilisé pour charger automatiquement la shelf Destroyer.

1. Vérifiez que le chemin du fichier correspond bien à `Destroyer/scripts/userSetup.py`.
2. Si le fichier provient bien de l'installation de Destroyer, cliquez sur **Yes** pour accepter et enregistrer le nouveau checksum.
3. Cet avertissement ne devrait plus apparaître tant que le fichier n'est pas modifié.

>Important : Ce fichier est nécessaire pour créer automatiquement la shelf Destroyer au démarrage de Maya.

## Développement

Projet réalisé dans le cadre du TP4 du cours NAND403.

`Environnement de développement` :
1. Autodesk Maya 2025/2026
2. Python
3. PySide6
4. Maya Python API 2.0
5. Bullet Physics
6. Visual Studio Code

`Organisation du module` :
1. **main.py** : Point d'entrée de l'application.
2. **ui.py** : Interface graphique et interactions utilisateur.
3. **maya_cmds.py** : Contient les fonctions qui exécutent les opérations dans Maya, notamment la sélection et la manipulation des meshes, la création des fragments Voronoi, la gestion des matériaux et la configuration de la simulation physique avec Bullet.
4. **shelf.py** : Création de la shelf et de son bouton.
5. **userSetup.py** : Chargement automatique de la shelf au démarrage de Maya.