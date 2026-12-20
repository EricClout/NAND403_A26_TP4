# ------------------------------------------------------------------------------------------
#   Note à moi-même : Reprendre les codes déjà fait dans les Ateliers et TP2/TP3 pour avoir une base.
#       MAIS tout mettre les variables et autres en ANGLAIS.
# ------------------------------------------------------------------------------------------

# ------------------------------------------------------------------------------------------
#                                      1. Maya
# ------------------------------------------------------------------------------------------
import maya.OpenMayaUI as omui
from shiboken6 import wrapInstance


# ------------------------------------------------------------------------------------------
#                                      2. PySide6
# ------------------------------------------------------------------------------------------
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QVBoxLayout,
    QHBoxLayout,
    QSpinBox,
    QCheckBox,
    QGroupBox,
    QSlider,
    QPushButton,
    QMessageBox
)

from . import maya_cmds                                 # Relative import in the current package


# ------------------------------------------------------------------------------------------
#                                        3. ALWAYS ON TOP
# ------------------------------------------------------------------------------------------
# The tool's popup remains visible in Maya
#       even if you click next to it
def maya_main_window():
    pointer = omui.MQtUtil.mainWindow()
    return wrapInstance(int(pointer), QWidget)


# ------------------------------------------------------------------------------------------
#                                       4. DESTROYER CLASS
# ------------------------------------------------------------------------------------------
class Destroyer(QWidget):

    def __init__(self):
        super().__init__(maya_main_window())            # Go with the def maya_main_window() function above.
        self.setWindowFlags(Qt.Window)

        # Window title and dimensions
        self.setWindowTitle("DESTROYER")
        self.resize(400, 300)

        self.fragments = []                             # Variable that preserves the fragments
        self.source_mesh = None

        # Preview update timer
        self.preview_timer = QTimer(self)
        self.preview_timer.setSingleShot(True)
        self.preview_timer.setInterval(1000)
        self.preview_timer.timeout.connect(self.update_preview)

        self.create_ui()                                # Create the interface

#                       --------------------

    # Create the PySide6 user interface
    def create_ui(self):
        # Layout principal vertical
        layout = QVBoxLayout(self)


# ------------------------------------------------------------------------------------------
#                                      5. GENERAL PARAMETERS
# ------------------------------------------------------------------------------------------
        group_general = QGroupBox("General Parameters")
        general_layout = QVBoxLayout(group_general)

        # General parameters description
        general_description = QLabel("(FRACTURE : Original mesh only | EXPLOSION : Can be regenerated after Undo)")
        general_description.setStyleSheet("color: white; font-size: 12px;")

        general_layout.addWidget(general_description)

# SEED                  --------------------
        seed_layout = QHBoxLayout()
        seed_label = QLabel("Random Seed :")

        self.seed_spin = QSpinBox()
        self.seed_spin.setRange(0, 999999)
        self.seed_spin.setValue(42)

        seed_layout.addWidget(seed_label)
        seed_layout.addWidget(self.seed_spin)

        general_layout.addLayout(seed_layout)

        layout.addWidget(group_general)


# ------------------------------------------------------------------------------------------
#                                      6. FRACTURE PARAMETERS
# ------------------------------------------------------------------------------------------
        group_fracture = QGroupBox("Fracture Parameters")
        fracture_layout = QVBoxLayout(group_fracture)

# FRACTURE              --------------------
        fracture_quantity_layout = QHBoxLayout()
        fracture_label = QLabel("Fracture Quantity :")

        self.intensity_slider, self.intensity_spin = self.create_slider_control(1, 1000, 42)

        fracture_quantity_layout.addWidget(fracture_label)
        fracture_quantity_layout.addWidget(self.intensity_slider)
        fracture_quantity_layout.addWidget(self.intensity_spin)

        fracture_layout.addLayout(fracture_quantity_layout)       

# MATERIAL              --------------------
        # Preservation of the material of the interior faces
        self.original_material_checkbox = QCheckBox("Keep the original material")
        self.original_material_checkbox.setChecked(True)

        fracture_layout.addWidget(self.original_material_checkbox)

# FRACTURE BUTTON       --------------------
        self.fracture_button = QPushButton("Fracture Object")
        fracture_layout.addWidget(self.fracture_button)
        self.fracture_button.clicked.connect(self.fracture_object)

        layout.addWidget(group_fracture)


# ------------------------------------------------------------------------------------------
#                                    7.EXPLOSION PARAMETERS
# ------------------------------------------------------------------------------------------
        group_explosion = QGroupBox("Explosion Parameters")
        explosion_layout = QVBoxLayout(group_explosion)

# EXPLOSION STRENGTH    --------------------
        explosion_strength_layout = QHBoxLayout()
        explosion_strength_label = QLabel("Explosion Strength :")

        self.explosion_strength_slider, self.explosion_strength_spin = self.create_slider_control(1, 100, 42)

        explosion_strength_layout.addWidget(explosion_strength_label)
        explosion_strength_layout.addWidget(self.explosion_strength_slider)
        explosion_strength_layout.addWidget(self.explosion_strength_spin)

        explosion_layout.addLayout(explosion_strength_layout)

# EXPLOSION DIRECTION   --------------------
        direction_label = QLabel("Explosion Direction (World)")
        explosion_layout.addWidget(direction_label)

# INVERT AXIS           --------------------
        self.invert_axis_checkbox = QCheckBox("Invert Axis")
        self.invert_axis_checkbox.setChecked(False)

        explosion_layout.addWidget(self.invert_axis_checkbox)

# AXIS SELECTION        --------------------
        axis_layout = QHBoxLayout()

        self.axis_x_checkbox = QCheckBox("X")
        self.axis_y_checkbox = QCheckBox("Y")
        self.axis_z_checkbox = QCheckBox("Z")

        self.axis_x_checkbox.setChecked(True)
        self.axis_y_checkbox.setChecked(True)
        self.axis_z_checkbox.setChecked(True)

        axis_layout.addWidget(self.axis_x_checkbox)
        axis_layout.addWidget(self.axis_y_checkbox)
        axis_layout.addWidget(self.axis_z_checkbox)

        explosion_layout.addLayout(axis_layout)

        # Prevent the user from disabling all three axes
        self.axis_x_checkbox.clicked.connect(self.validate_axis_selection)
        self.axis_y_checkbox.clicked.connect(self.validate_axis_selection)
        self.axis_z_checkbox.clicked.connect(self.validate_axis_selection)

# EXPLOSION BUTTON      --------------------
        self.physics_button = QPushButton("Create Explosions")
        explosion_layout.addWidget(self.physics_button)
        self.physics_button.clicked.connect(self.create_explosion_physics)

        layout.addWidget(group_explosion)


# ------------------------------------------------------------------------------------------
#                                 8.LIVE PREVIEW CONNECTIONS
# ------------------------------------------------------------------------------------------
        self.intensity_slider.valueChanged.connect(
            self.schedule_preview_update
        )
        self.seed_spin.valueChanged.connect(
            self.schedule_preview_update
        )


# ------------------------------------------------------------------------------------------
#                                    9. AXIS VALIDATION
# ------------------------------------------------------------------------------------------
    # Make sure at least one axis remains selected
    def validate_axis_selection(self):

        if not self.axis_x_checkbox.isChecked():
            if not self.axis_y_checkbox.isChecked():
                if not self.axis_z_checkbox.isChecked():

                    axis_checkbox = self.sender()
                    axis_checkbox.setChecked(True)


# ------------------------------------------------------------------------------------------
#                                    10. LIVE PREVIEW
# ------------------------------------------------------------------------------------------
    # Schedule a live preview update
    def schedule_preview_update(self):

        self.preview_timer.start()


    # Update the fracture preview
    def update_preview(self):

        # Start CTRL+Z
        maya_cmds.cmds.undoInfo(
            openChunk=True,
            chunkName="Destroyer Preview"
        )

        try:
            if self.source_mesh is None:
                self.source_mesh = maya_cmds.get_selected_mesh()

            maya_cmds.create_fracture_preview(
                self.source_mesh,
                self.intensity_slider.value(),
                self.seed_spin.value()
            )

        except RuntimeError as error:
            print("Fracture Preview:", error)

        finally:
            maya_cmds.cmds.undoInfo(closeChunk=True)


# ------------------------------------------------------------------------------------------
#                                    11.FRACTURE OPERATION
# ------------------------------------------------------------------------------------------
    def fracture_object(self):

        # Start CTRL+Z
        maya_cmds.cmds.undoInfo(
            openChunk=True,
            chunkName="Destroyer Fracture"
        )
        try:
            # Prevent fracturing an existing Destroyer group
            if maya_cmds.is_selected_fracture_group():
                raise RuntimeError(
                    "You cannot fracture an existing Destroyer group. "
                    "Please select the original mesh."
                )

            # Get and validate the selected mesh
            mesh = self.source_mesh

            if mesh is None:
                mesh = maya_cmds.get_selected_mesh()

            maya_cmds.clear_fracture_preview(mesh)      # Delete the preview mesh
            maya_cmds.validate_mesh(mesh)               # Validate the mesh

            # Check material assignments
            materials = maya_cmds.get_mesh_materials(mesh)
            keep_original_material = self.original_material_checkbox.isChecked()

            if keep_original_material and len(materials) > 1:

                QMessageBox.warning(
                    self,
                    "Material Warning",
                    "The selected object has multiple materials assigned.\n\n"
                    "Please uncheck \"Keep the original material\" "
                    "to use a single new material for the interior faces."
                )
                return

            # Generate Voronoi seed points
            seed_points = maya_cmds.generate_seed_points(
                mesh,
                self.intensity_slider.value(),
                self.seed_spin.value()
            )

            # Create Voronoi cells
            cells = maya_cmds.create_voronoi_cells(
                mesh,
                seed_points
            )

            # Create final fragments
            fragments = maya_cmds.fracture_mesh(
                mesh,
                cells,
                keep_original_material
            )

            if not fragments:
                raise RuntimeError("No fragments were generated.")

            self.fragments = fragments
            self.source_mesh = None

            QMessageBox.information(
                self,
                "Destroyer",
                "{} fragments successfully created.".format(len(fragments))
            )

        except RuntimeError as error:
            QMessageBox.critical(self, "Destroyer Error", str(error))

        # Close CTRL+Z
        finally:
            maya_cmds.cmds.undoInfo(closeChunk=True)


# ------------------------------------------------------------------------------------------
#                                    12.EXPLOSION PHYSICS
# ------------------------------------------------------------------------------------------
    # Create Bullet explosion physics
    def create_explosion_physics(self):

        # Start CTRL+Z
        maya_cmds.cmds.undoInfo(
            openChunk=True,
            chunkName="Destroyer Explosion Physics"
        )        

        try:
            # Get the selected fracture group and its fragments
            fracture_group, fragments = maya_cmds.get_selected_fracture_group()

            created_bodies = maya_cmds.create_explosion_physics(
                fragments,
                self.explosion_strength_spin.value(),
                self.seed_spin.value(),
                self.axis_x_checkbox.isChecked(),
                self.axis_y_checkbox.isChecked(),
                self.axis_z_checkbox.isChecked(),
                self.invert_axis_checkbox.isChecked()
            )

            QMessageBox.information(
                self,
                "Destroyer",
                "{} Bullet rigid bodies successfully created for {}.".format(
                    len(created_bodies),
                    fracture_group.split("|")[-1]
                )
            )

        except RuntimeError as error:
            QMessageBox.critical(self, "Destroyer Error", str(error))

        # Close CTRL+Z
        finally:
            maya_cmds.cmds.undoInfo(closeChunk=True)


# ------------------------------------------------------------------------------------------
#                                    13. SLIDER CONTROL
# ------------------------------------------------------------------------------------------
    # Create a slider with a sync numeric field
    def create_slider_control(self, minimum, maximum, default_value):

        slider = QSlider(Qt.Horizontal)
        slider.setRange(minimum, maximum)
        slider.setValue(default_value)

        spin_box = QSpinBox()
        spin_box.setRange(minimum, maximum)
        spin_box.setValue(default_value)

        # Sync the slider and numeric field
        slider.valueChanged.connect(spin_box.setValue)
        spin_box.valueChanged.connect(slider.setValue)

        return slider, spin_box