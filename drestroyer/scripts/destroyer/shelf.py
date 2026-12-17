import os

from maya import cmds
from maya import mel


# ------------------------------------------------------------------------------------------
#                                      CREATE SHELF
# ------------------------------------------------------------------------------------------

def create_shelf():

    shelf_name = "Destroyer"

    # Find the Destroyer module folder
    scripts_path = os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )

    module_path = os.path.dirname(scripts_path)

    # Find the icon
    icon_path = os.path.join(
        module_path,
        "icons",
        "destroyer.png"
    )

    # Get Maya shelf
    top_shelf = mel.eval("$tmp = $gShelfTopLevel")

    # Create the shelf if it does not exist
    if not cmds.shelfLayout(shelf_name, exists=True):
        cmds.shelfLayout(
            shelf_name,
            parent=top_shelf
        )

    # Clear existing buttons
    buttons = cmds.shelfLayout(
        shelf_name,
        query=True,
        childArray=True
    ) or []

    for button in buttons:
        cmds.deleteUI(button)

    # Create Destroyer button
    cmds.shelfButton(
        parent=shelf_name,
        label="Destroyer",
        annotation="Ouvrir Destroyer",
        image1=icon_path,
        imageOverlayLabel="Destroyer",
        command="from destroyer import main; main.main()",
        sourceType="python"
    )

    print("Destroyer shelf created.")