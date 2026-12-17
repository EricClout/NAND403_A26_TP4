import importlib

from PySide6.QtWidgets import QApplication
from destroyer import ui, maya_cmds

window = None                       # Global variables


def main():
    global window

    # Close any existing Destroyer window
    for widget in QApplication.topLevelWidgets():

        if widget.windowTitle() == "DESTROYER":
            widget.close()
            widget.deleteLater()

    importlib.reload(maya_cmds)     # reload maya_cmds every time main() is run
    importlib.reload(ui)            # reload ui every time main() is run

    maya_cmds.check_bullet_plugin() # Load the Bullet plugin in Maya if not already loaded

    window = ui.Destroyer()         # Function from ui.py called to create the window
    window.show()

if __name__ == "__main__":
    main()