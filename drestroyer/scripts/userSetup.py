from maya import cmds

def _init_destroyer():                  # Initialisation de Destroyer
    from destroyer import shelf
    shelf.create_shelf()

if not cmds.about(batch=True):          # Création de la shelf au démarrage de Maya
    cmds.evalDeferred(_init_destroyer)