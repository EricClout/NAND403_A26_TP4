import sys

from destroyer import ui        # Importations

window = None                   # Variables globales

def main():
    global window

    try:
        window.close()
        window.deleteLater()    # Éviter de conserver d'anciennes fenêtres en mémoire lorsqu'on réouvre Destroyer.
    except Exception:
        pass

    window = ui.Destroyer()     # Fonction du ui.py appelée pour créer la fenêtre
    window.show()
