# ------------------------------------------------------------------------------------------
#                                    TABLE OF CONTENTS
# ------------------------------------------------------------------------------------------

# 1. MESH SELECTION
#   1.1 - ƒ get_selected_mesh() _______________ Récupére le mesh sélectionné
#   1.2 - ƒ is_selected_fracture_group() ______ Est-ce qu'un groupe de fracture est sélectionné?
#   1.3 - ƒ get_selected_fracture_group() _____ Récupére le groupe de fracture sélectionné
# 2. MESH VALIDATION
#   2.1 - ƒ validate_mesh() ___________________ Valide le mesh
# 3. SEED POINT GENERATION
#   3.1 - ƒ generate_seed_points() ____________ Génére des points de départ
# 4. VORONOI CELL CONSTRUCTION
#   4.1 - ƒ remove_duplicate_points() _________ Supprime les points en double
#   4.2 - ƒ cut_polygon() _____________________ Découpe le polygone
#   4.3 - ƒ sort_cap_points() _________________ Trie les points de fermeture
#   4.4 - ƒ build_voronoi_cell() ______________ Prépare la géométrie d'une région
#   4.5 - ƒ create_cell_mesh() ________________ Transforme cette région en objet polygonal Maya
#   4.6 - ƒ create_voronoi_cells() ____________ Crée toutes les régions
# 5. MESH FRACTURE
#   5.0 - MATERIAL MANAGEMENT  
#       5.0.1 - ƒ get_mesh_materials() ________ Récupére les matériaux du mesh
#       5.0.2 - ƒ create_interior_material() __ Crée le matériau intérieur
#       5.0.3 - ƒ get_interior_faces() ________ Récupére les faces intérieures
#   5.1 - ƒ fracture_mesh() ___________________ Fracture le mesh
#       5.1.1   -> Triangulate N-gons
#       5.1.2   -> Delete empty groups
#       5.1.3   -> Group fragments
# 6. FRACTURE PREVIEW
#   6.1 - ƒ create_fracture_preview() _________ Crée un aperçu de la fracturation en temps réel
#   6.2 - ƒ clear_fracture_preview() __________ Nettoie l'aperçu de la fracturation
# 7. BULLET PHYSICS
#   7.1 - ƒ check_bullet_plugin() _____________ Vérifie si le plugin Bullet est chargé
#   7.2 - ƒ create_explosion_physics() ________ Crée la simulation physique de l'explosion

# ------------------------------------------------------------------------------------------

import math
import random

import maya.cmds as cmds
import maya.api.OpenMaya as om


# ------------------------------------------------------------------------------------------
#                                    1. MESH SELECTION
# ------------------------------------------------------------------------------------------

# 1.1 - Get the selected polygon mesh
def get_selected_mesh():

    selection = cmds.ls(selection=True, long=True, type="transform") or []

    if len(selection) != 1:
        raise RuntimeError("Please select only one polygon mesh.")

    mesh_shapes = cmds.listRelatives(
        selection[0],
        shapes=True,
        noIntermediate=True,
        type="mesh"
    ) or []

    if len(mesh_shapes) != 1:
        raise RuntimeError("The selected object must contain one polygon mesh.")

    if cmds.getAttr(mesh_shapes[0] + ".intermediateObject"):
        raise RuntimeError("The selected mesh is not a valid visible mesh.")

    return selection[0]

# 1.2 - Check if the selected object is a Destroyer fracture group
def is_selected_fracture_group():

    selection = cmds.ls(selection=True, long=True, type="transform") or []

    if len(selection) != 1:
        return False

    group_name = selection[0].split("|")[-1]

    if "_Destroyer" not in group_name:
        return False

    suffix = group_name.rsplit("_Destroyer", 1)[1]

    return suffix == "" or suffix.isdigit()

# 1.3 - Get the selected Destroyer fracture group and its fragments
def get_selected_fracture_group():

    selection = cmds.ls(selection=True, long=True, type="transform") or []

    if len(selection) != 1:
        raise RuntimeError("Please select one Destroyer fracture group.")

    group = selection[0]
    group_name = group.split("|")[-1]

    if "_Destroyer" in group_name:
        suffix = group_name.rsplit("_Destroyer", 1)[1]
    else:
        suffix = None

    if suffix is None or (suffix != "" and not suffix.isdigit()):
        raise RuntimeError(
            "Please select a Destroyer fracture group ending with '_Destroyer' or '_Destroyer<number>' NOT PREVIEW group."
        )

    children = cmds.listRelatives(
        group,
        children=True,
        type="transform",
        fullPath=True
    ) or []

    fragments = []

    for child in children:

        shapes = cmds.listRelatives(
            child,
            shapes=True,
            noIntermediate=True,
            type="mesh"
        ) or []

        if shapes:
            fragments.append(child)

    if not fragments:
        raise RuntimeError("The selected group contains no valid fragments.")

    return group, fragments

# ------------------------------------------------------------------------------------------
#                                    2. MESH VALIDATION
# ------------------------------------------------------------------------------------------

# 2.1 - Check if the selected mesh has polygon faces
def validate_mesh(mesh):

    face_count = cmds.polyEvaluate(mesh, face=True)

    if face_count < 4:
        raise RuntimeError("The selected mesh does not contain enough faces.")

    return True

# ------------------------------------------------------------------------------------------
#                                    3. SEED POINT GENERATION
# ------------------------------------------------------------------------------------------

# 3.1 - Generate random points inside the mesh bounding box
def generate_seed_points(mesh, intensity, seed):

    random_generator = random.Random(seed)

    bounds = cmds.exactWorldBoundingBox(mesh)

    seed_points = []

    for index in range(intensity):

        position_x = random_generator.uniform(
            bounds[0],
            bounds[3]
        )

        position_y = random_generator.uniform(
            bounds[1],
            bounds[4]
        )

        position_z = random_generator.uniform(
            bounds[2],
            bounds[5]
        )

        seed_points.append((
            position_x,
            position_y,
            position_z
        ))

    return seed_points


# ------------------------------------------------------------------------------------------
#                                    4. VORONOI CELL CONSTRUCTION
# ------------------------------------------------------------------------------------------


# 4.1 - CHECK DUPLICATE POINTS        --------------------
        # Remove duplicate points from a list
def remove_duplicate_points(points, tolerance=0.000001):

    unique_points = []

    for point in points:

        is_duplicate = False

        for unique_point in unique_points:

            distance = (
                (point[0] - unique_point[0]) ** 2 +
                (point[1] - unique_point[1]) ** 2 +
                (point[2] - unique_point[2]) ** 2
            ) ** 0.5

            if distance < tolerance:
                is_duplicate = True
                break

        if not is_duplicate:
            unique_points.append(point)

    return unique_points


# 4.2 - CUT POLYGONS                 --------------------
        # Cut a polygon against a Voronoi plane
def cut_polygon(polygon, normal, midpoint):

    clipped_polygon = []
    intersections = []

    for index in range(len(polygon)):

        point_a = polygon[index]
        point_b = polygon[(index + 1) % len(polygon)]

        distance_a = (
            (point_a[0] - midpoint[0]) * normal[0] +
            (point_a[1] - midpoint[1]) * normal[1] +
            (point_a[2] - midpoint[2]) * normal[2]
        )

        distance_b = (
            (point_b[0] - midpoint[0]) * normal[0] +
            (point_b[1] - midpoint[1]) * normal[1] +
            (point_b[2] - midpoint[2]) * normal[2]
        )

        inside_a = distance_a <= 0.000001
        inside_b = distance_b <= 0.000001

        if inside_a:
            clipped_polygon.append(point_a)

        if inside_a != inside_b:

            factor = distance_a / (distance_a - distance_b)

            intersection = (
                point_a[0] + factor * (point_b[0] - point_a[0]),
                point_a[1] + factor * (point_b[1] - point_a[1]),
                point_a[2] + factor * (point_b[2] - point_a[2])
            )

            clipped_polygon.append(intersection)
            intersections.append(intersection)

    return clipped_polygon, intersections


# 4.3 - ORDER CAP VERTICES            --------------------
        # Sort the points of a Voronoi cell cap
def sort_cap_points(points, normal):

    center = (
        sum(point[0] for point in points) / len(points),
        sum(point[1] for point in points) / len(points),
        sum(point[2] for point in points) / len(points)
    )

    reference = (1, 0, 0)

    if abs(normal[0]) > 0.9:
        reference = (0, 1, 0)

    axis_u = (
        normal[1] * reference[2] - normal[2] * reference[1],
        normal[2] * reference[0] - normal[0] * reference[2],
        normal[0] * reference[1] - normal[1] * reference[0]
    )

    axis_length = (
        axis_u[0] ** 2 +
        axis_u[1] ** 2 +
        axis_u[2] ** 2
    ) ** 0.5

    axis_u = (
        axis_u[0] / axis_length,
        axis_u[1] / axis_length,
        axis_u[2] / axis_length
    )

    axis_v = (
        normal[1] * axis_u[2] - normal[2] * axis_u[1],
        normal[2] * axis_u[0] - normal[0] * axis_u[2],
        normal[0] * axis_u[1] - normal[1] * axis_u[0]
    )

    def get_angle(point):

        direction = (
            point[0] - center[0],
            point[1] - center[1],
            point[2] - center[2]
        )

        horizontal = (
            direction[0] * axis_u[0] +
            direction[1] * axis_u[1] +
            direction[2] * axis_u[2]
        )

        vertical = (
            direction[0] * axis_v[0] +
            direction[1] * axis_v[1] +
            direction[2] * axis_v[2]
        )

        return math.atan2(vertical, horizontal)

    return sorted(points, key=get_angle)


# 4.4 - CALCULATE CELL FACES          --------------------
        # Build one Voronoi cell inside the mesh bounding box
def build_voronoi_cell(bounds, seed_point, seed_points):

    min_x, min_y, min_z = bounds[0:3]
    max_x, max_y, max_z = bounds[3:6]

    faces = [
        [(min_x, min_y, min_z), (min_x, max_y, min_z),
         (max_x, max_y, min_z), (max_x, min_y, min_z)],

        [(min_x, min_y, max_z), (max_x, min_y, max_z),
         (max_x, max_y, max_z), (min_x, max_y, max_z)],

        [(min_x, min_y, min_z), (max_x, min_y, min_z),
         (max_x, min_y, max_z), (min_x, min_y, max_z)],

        [(min_x, max_y, min_z), (min_x, max_y, max_z),
         (max_x, max_y, max_z), (max_x, max_y, min_z)],

        [(min_x, min_y, min_z), (min_x, min_y, max_z),
         (min_x, max_y, max_z), (min_x, max_y, min_z)],

        [(max_x, min_y, min_z), (max_x, max_y, min_z),
         (max_x, max_y, max_z), (max_x, min_y, max_z)]
    ]

    for other_point in seed_points:

        if other_point == seed_point:
            continue

        normal = (
            other_point[0] - seed_point[0],
            other_point[1] - seed_point[1],
            other_point[2] - seed_point[2]
        )

        midpoint = (
            (seed_point[0] + other_point[0]) / 2,
            (seed_point[1] + other_point[1]) / 2,
            (seed_point[2] + other_point[2]) / 2
        )

        new_faces = []
        cap_points = []

        for face in faces:

            clipped_face, intersections = cut_polygon(
                face,
                normal,
                midpoint
            )

            if len(clipped_face) >= 3:
                new_faces.append(clipped_face)

            cap_points.extend(intersections)

        cap_points = remove_duplicate_points(cap_points)

        if len(cap_points) >= 3:

            cap_face = sort_cap_points(
                cap_points,
                normal
            )

            new_faces.append(cap_face)

        faces = new_faces

        if not faces:
            break

    return faces


# 4.5 - CREATE CELL MESH              --------------------
        # Create a polygon mesh from Voronoi cell faces
def create_cell_mesh(faces, name):

    vertices = []
    polygon_counts = []
    polygon_connects = []

    tolerance = 0.000001
    tolerance_squared = tolerance * tolerance

    for face in faces:

        face_indices = []

        for point in face:

            vertex_index = -1

            for index in range(len(vertices)):

                distance_squared = (
                    (point[0] - vertices[index][0]) ** 2 +
                    (point[1] - vertices[index][1]) ** 2 +
                    (point[2] - vertices[index][2]) ** 2
                )

                if distance_squared <= tolerance_squared:
                    vertex_index = index
                    break

            if vertex_index == -1:
                vertices.append(point)
                vertex_index = len(vertices) - 1

            face_indices.append(vertex_index)

        polygon_counts.append(len(face_indices))
        polygon_connects.extend(face_indices)

    maya_vertices = []

    for point in vertices:
        maya_vertices.append(
            om.MPoint(point[0], point[1], point[2])
        )

    transform = cmds.createNode(
        "transform",
        name=name
    )

    selection = om.MSelectionList()
    selection.add(transform)

    transform_object = selection.getDependNode(0)

    mesh_function = om.MFnMesh()

    mesh_function.create(
        maya_vertices,
        polygon_counts,
        polygon_connects,
        parent=transform_object
    )

    return transform


# 4.6 - GENERATE VORONOI CELLS        --------------------
        # Generate all Voronoi cells
def create_voronoi_cells(mesh, seed_points):

    bounds = cmds.exactWorldBoundingBox(mesh)

    created_cells = []

    for index in range(len(seed_points)):

        cell_faces = build_voronoi_cell(
            bounds,
            seed_points[index],
            seed_points
        )

        if cell_faces:

            cell = create_cell_mesh(
                cell_faces,
                "Destroyer_Cell_{:02d}".format(index + 1)
            )

            created_cells.append(cell)

    return created_cells

# ------------------------------------------------------------------------------------------
#                                    5. MESH FRACTURE
# ------------------------------------------------------------------------------------------

# 5.0 - MATERIAL MANAGEMENT           --------------------
# 5.0.1 - Get the materials of a mesh
def get_mesh_materials(mesh):

    mesh_shapes = cmds.listRelatives(
        mesh,
        shapes=True,
        noIntermediate=True,
        type="mesh"
    ) or []

    if not mesh_shapes:
        return ["initialShadingGroup"]

    materials = cmds.listConnections(
        mesh_shapes[0],
        type="shadingEngine"
    ) or []

    unique_materials = []

    for material in materials:

        if material not in unique_materials:
            unique_materials.append(material)

    if not unique_materials:
        unique_materials = ["initialShadingGroup"]

    return unique_materials


# 5.0.2 - Create a material for the interior faces of fragments
def create_interior_material():

    material = cmds.shadingNode(
        "standardSurface",
        asShader=True,
        name="Destroyer_Interior_Material"
    )

    shading_group = cmds.sets(
        renderable=True,
        noSurfaceShader=True,
        empty=True,
        name=material + "SG"
    )

    cmds.connectAttr(
        material + ".outColor",
        shading_group + ".surfaceShader",
        force=True
    )

    return shading_group


# 5.0.3 - Find the interior faces of a fragment
def get_interior_faces(original_mesh, fragment):

    selection = om.MSelectionList()
    selection.add(original_mesh)
    original_path = selection.getDagPath(0)
    original_function = om.MFnMesh(original_path)

    selection = om.MSelectionList()
    selection.add(fragment)
    fragment_path = selection.getDagPath(0)
    fragment_function = om.MFnMesh(fragment_path)

    bounds = cmds.exactWorldBoundingBox(original_mesh)

    size_x = bounds[3] - bounds[0]
    size_y = bounds[4] - bounds[1]
    size_z = bounds[5] - bounds[2]

    diagonal = (size_x ** 2 + size_y ** 2 + size_z ** 2) ** 0.5
    tolerance = max(diagonal * 0.00001, 0.000001)
    tolerance_squared = tolerance * tolerance

    interior_faces = []

    for face_index in range(fragment_function.numPolygons):

        vertex_indices = fragment_function.getPolygonVertices(face_index)

        center_x = 0
        center_y = 0
        center_z = 0

        for vertex_index in vertex_indices:

            point = fragment_function.getPoint(
                vertex_index,
                om.MSpace.kWorld
            )

            center_x += point.x
            center_y += point.y
            center_z += point.z

        center = om.MPoint(
            center_x / len(vertex_indices),
            center_y / len(vertex_indices),
            center_z / len(vertex_indices)
        )

        closest_point, closest_face = original_function.getClosestPoint(
            center,
            om.MSpace.kWorld
        )

        distance_squared = (
            (center.x - closest_point.x) ** 2 +
            (center.y - closest_point.y) ** 2 +
            (center.z - closest_point.z) ** 2
        )

        if distance_squared > tolerance_squared:

            interior_faces.append(
                "{}.f[{}]".format(fragment, face_index)
            )

    return interior_faces


# 5.1 - FRACTURE MESH          --------------------
        # Intersect Voronoi cells with copies of the original mesh
def fracture_mesh(mesh, cells, keep_original_material, apply_materials=True, group_name=None):

    fragments = []

    # Prepare the material for interior faces
    interior_shading_group = None

    if apply_materials:

        materials = get_mesh_materials(mesh)

        if keep_original_material:

            if len(materials) > 1:
                raise RuntimeError(
                    "The selected mesh has multiple materials."
                )

            interior_shading_group = materials[0]

        else:
            interior_shading_group = create_interior_material()

    for index in range(len(cells)):

        mesh_copy = None
        cell_copy = None
        fragment = None
        objects_before = []

        try:

            mesh_copy = cmds.duplicate(
                mesh,
                name="Destroyer_Temp_Mesh_{:02d}".format(index + 1)
            )[0]

            cell_copy = cmds.duplicate(
                cells[index],
                name="Destroyer_Temp_Cell_{:02d}".format(index + 1)
            )[0]

            # Store existing objects before Boolean operation
            objects_before = cmds.ls(
                type="transform",
                long=True
            ) or []

            boolean_result = cmds.polyBoolOp(
                mesh_copy,
                cell_copy,
                operation=3
            )

            fragment = boolean_result[0]

            if not cmds.objExists(fragment):
                raise RuntimeError("Boolean result was not created.")

            face_count = cmds.polyEvaluate(
                fragment,
                face=True
            )

            if face_count == 0:
                raise RuntimeError("Boolean result is empty.")

            fragment = cmds.rename(
                fragment,
                "Destroyer_Fragment_{:02d}".format(index + 1)
            )


# 5.1.1 - TRIANGULATE N-GONS            --------------------
            # Triangulate faces with more than four vertices
            selection = om.MSelectionList()
            selection.add(fragment)

            mesh_path = selection.getDagPath(0)
            mesh_function = om.MFnMesh(mesh_path)

            ngon_faces = []

            for face_index in range(mesh_function.numPolygons):

                face_vertices = mesh_function.getPolygonVertices(
                    face_index
                )

                if len(face_vertices) > 4:
                    ngon_faces.append(
                        "{}.f[{}]".format(fragment, face_index)
                    )

            if ngon_faces:
                cmds.select(ngon_faces, replace=True)
                cmds.polyTriangulate()

            # Restore the original material on all fragment faces
            original_materials = get_mesh_materials(mesh)

            cmds.sets(
                fragment,
                edit=True,
                forceElement=original_materials[0]
            )

            if apply_materials:

                # Assign the material to interior faces
                interior_faces = get_interior_faces(
                    mesh,
                    fragment
                )

                if interior_faces:

                    cmds.sets(
                        interior_faces,
                        edit=True,
                        forceElement=interior_shading_group
                    )

                    assigned = cmds.sets(
                        interior_faces[0],
                        isMember=interior_shading_group
                    )

                else:
                    print("WARNING: No interior faces detected.")
                    
            fragments.append(fragment)

        except Exception as error:
            
            print(
                "Intersection failed for cell {:02d}: {}".format(
                    index + 1,
                    error
                )
            )

            # Delete objects created by the failed Boolean operation
            objects_after = cmds.ls(
                type="transform",
                long=True
            ) or []

            for obj in objects_after:

                if obj not in objects_before:
                    if cmds.objExists(obj):
                        cmds.delete(obj)

            if fragment and cmds.objExists(fragment):
                cmds.delete(fragment)

        finally:

            # Delete temporary copies
            if mesh_copy and cmds.objExists(mesh_copy):
                cmds.delete(mesh_copy)

            if cell_copy and cmds.objExists(cell_copy):
                cmds.delete(cell_copy)

            # Delete original temporary Voronoi cell
            if cmds.objExists(cells[index]):
                cmds.delete(cells[index])


# 5.1.2 - DELETE EMPTY GROUPS           --------------------
    # Define the fragment group name
    if group_name is None:
        group_name = "{}_Destroyer".format(
            mesh.split("|")[-1]
        )

    # Remove previous empty Destroyer groups
    existing_groups = cmds.ls(
        group_name + "*",
        type="transform"
    ) or []

    for existing_group in existing_groups:

        suffix = existing_group.replace(
            group_name,
            "",
            1
        )

        if suffix == "" or suffix.isdigit():

            children = cmds.listRelatives(
                existing_group,
                children=True,
                fullPath=True
            ) or []

            if not children:
                cmds.delete(existing_group)


# 5.1.3 - GROUP FRAGMENTS               --------------------
    # Group all generated fragments
    if fragments:
        cmds.group(
            fragments,
            name=group_name
        )

    return fragments

# ------------------------------------------------------------------------------------------
#                                    6. FRACTURE PREVIEW
# ------------------------------------------------------------------------------------------

# 6.1 - Create a temporary fracture preview
def create_fracture_preview(mesh, intensity, seed):

    preview_group = "{}_Destroyer_PREVIEW".format(
        mesh.split("|")[-1]
    )

    try:

        # Delete the previous preview
        if cmds.objExists(preview_group):
            cmds.delete(preview_group)

        # Generate seed points
        seed_points = generate_seed_points(
            mesh,
            intensity,
            seed
        )

        # Create Voronoi cells
        cells = create_voronoi_cells(
            mesh,
            seed_points
        )

        # Create fragments without applying materials
        fragments = fracture_mesh(
            mesh,
            cells,
            False,
            apply_materials=False,
            group_name=preview_group
        )

        if not fragments:
            raise RuntimeError("No preview fragments were generated.")

        return fragments

    finally:

        # Keep the original mesh selected
        if cmds.objExists(mesh):
            cmds.select(mesh, replace=True)

# 6.2 - Delete the temporary fracture preview
def clear_fracture_preview(mesh):

    preview_group = "{}_Destroyer_PREVIEW".format(
        mesh.split("|")[-1]
    )

    if cmds.objExists(preview_group):
        cmds.delete(preview_group)


# ------------------------------------------------------------------------------------------
#                                    7. BULLET PHYSICS
# ------------------------------------------------------------------------------------------

# 7.1 - Check and load Bullet Physics
def check_bullet_plugin():

    plugin_names = ["bullet", "bullet.mll"]

    for plugin_name in plugin_names:

        try:
            is_registered = cmds.pluginInfo(
                plugin_name,
                query=True,
                registered=True
            )

            if is_registered:

                is_loaded = cmds.pluginInfo(
                    plugin_name,
                    query=True,
                    loaded=True
                )

                if not is_loaded:
                    cmds.loadPlugin(plugin_name)

                return True

        except RuntimeError:
            continue

    try:
        cmds.loadPlugin("bullet")
        return True

    except RuntimeError as error:
        raise RuntimeError(
            "Bullet Physics plugin could not be found or loaded: {}".format(error)
        )

# 7.2 - Create Explosion Physics
def create_explosion_physics(
    fragments,
    strength,
    seed,
    axis_x,
    axis_y,
    axis_z,
    invert_axis
):

    from maya.app.mayabullet import RigidBody

    if not fragments:
        raise RuntimeError("No fragments available for Bullet Physics.")

    check_bullet_plugin()

    # Get the center of the complete fracture
    bounds = cmds.exactWorldBoundingBox(fragments)

    center = om.MVector(
        (bounds[0] + bounds[3]) / 2,
        (bounds[1] + bounds[4]) / 2,
        (bounds[2] + bounds[5]) / 2
    )

    # Calculate the dimensions of the complete fracture
    size_x = bounds[3] - bounds[0]
    size_y = bounds[4] - bounds[1]
    size_z = bounds[5] - bounds[2]

    # Create a random generator using the selected seed
    random_generator = random.Random(seed)

    created_bodies = []

    # Create one Bullet rigid body per fragment
    for fragment in fragments:

        shapes = cmds.listRelatives(
            fragment,
            shapes=True,
            type="mesh",
            fullPath=True
        )

        if not shapes:
            continue

        # Skip fragments that already have a Bullet body
        existing_body = cmds.listRelatives(
            fragment,
            shapes=True,
            type="bulletRigidBodyShape"
        )

        if existing_body:
            continue

        # Calculate fragment center
        fragment_bounds = cmds.exactWorldBoundingBox(fragment)

        fragment_center = om.MVector(
            (fragment_bounds[0] + fragment_bounds[3]) / 2,
            (fragment_bounds[1] + fragment_bounds[4]) / 2,
            (fragment_bounds[2] + fragment_bounds[5]) / 2
        )

        # Calculate explosion direction
        if axis_x and axis_y and axis_z:

            # Radial explosion from the center
            direction = fragment_center - center
            direction.y += 0.35

        else:

            # Create a common directional impact
            direction = om.MVector(0, 0, 0)

            if axis_x:
                direction.x = 1.0

            if axis_y:
                direction.y = 1.0

            if axis_z:
                direction.z = 1.0

        # Reverse the explosion direction if Invert Axis is enabled
        if invert_axis:
            direction *= -1

        direction.normalize()

        # Add a small variation to the impulse strength
        variation = random_generator.uniform(2.10, 3.80)

        # Randomly select fragments that receive a weaker impulse
        fragment_variation = random_generator.random()

        if fragment_variation < 0.4:
            variation *= 0.1

        direction *= variation

        # Apply directional impact
        impulse = [
            direction.x * strength,
            direction.y * strength,
            direction.z * strength
        ]

        # Calculate distance from the impact center
        distance_x = fragment_center.x - center.x
        distance_y = fragment_center.y - center.y
        distance_z = fragment_center.z - center.z

        # Calculate distance on perpendicular axes
        if axis_x and not axis_y and not axis_z:
            distance = om.MVector(0, distance_y, distance_z).length()
            max_distance = om.MVector(0, size_y / 2, size_z / 2).length()

        elif axis_y and not axis_x and not axis_z:
            distance = om.MVector(distance_x, 0, distance_z).length()
            max_distance = om.MVector(size_x / 2, 0, size_z / 2).length()

        elif axis_z and not axis_x and not axis_y:
            distance = om.MVector(distance_x, distance_y, 0).length()
            max_distance = om.MVector(size_x / 2, size_y / 2, 0).length()

        else:
            distance = (fragment_center - center).length()
            max_distance = om.MVector(
                size_x / 2,
                size_y / 2,
                size_z / 2
            ).length()

        # Calculate the force reduction
        if max_distance > 0:
            distance_factor = distance / max_distance
        else:
            distance_factor = 0.0

        force_factor = 4.0 - (distance_factor * 2.5)

        if force_factor < 2.5:
            force_factor = 0.2

        # Reduce only the selected impulse components
        if axis_x:
            impulse[0] = impulse[0] * force_factor

        if axis_y:
            impulse[1] = impulse[1] * force_factor

        if axis_z:
            impulse[2] = impulse[2] * force_factor

        # Create Bullet rigid body
        result = RigidBody.CreateRigidBody.command_shape(
            shapes=[shapes[0]],
            autoFit=True,
            bodyType=RigidBody.eBodyType.kDynamicRigidBody,
            mass=1.0,
            impulse=impulse
        )

        if result and result[1]:

            # Hide the Bullet rigid body shape in the viewport
            cmds.setAttr(result[1] + ".visibility", 0)

            created_bodies.append(result[1])

    if not created_bodies:
        raise RuntimeError("No Bullet rigid bodies were created.")

    return created_bodies