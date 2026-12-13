from maya import cmds
from maya import mel


def create_shelf():
    shelf_name = "Destroyer"
    top_shelf = mel.eval("$tmp = $gShelfTopLevel")

    if cmds.shelfLayout(shelf_name, exists=True):
        buttons = cmds.shelfLayout(shelf_name, query=True, childArray=True) or []
        for button in buttons:
            cmds.deleteUI(button)
    else:
        cmds.shelfLayout(shelf_name, parent=top_shelf)

    cmds.shelfButton(
        parent=shelf_name,
        label="Destroyer",
        annotation="Ouvrir Destroyer",
        image1="destroyer.png",
        imageOverlayLabel="Destroyer",
        command="from destroyer import main; main.main()",
        sourceType="python",
    )
