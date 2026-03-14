"""
Object module - Object operations.

Handles creating, transforming, and managing objects in scenes.
"""

from typing import Dict, Any, List, Optional, Tuple
import math

from cli_anything.blender import check_bpy


# Map of primitive types to their operator paths
PRIMITIVES = {
    "cube": ("mesh", "primitive_cube_add"),
    "sphere": ("mesh", "primitive_uv_sphere_add"),
    "icosphere": ("mesh", "primitive_ico_sphere_add"),
    "cylinder": ("mesh", "primitive_cylinder_add"),
    "cone": ("mesh", "primitive_cone_add"),
    "torus": ("mesh", "primitive_torus_add"),
    "plane": ("mesh", "primitive_plane_add"),
    "circle": ("mesh", "primitive_circle_add"),
    "monkey": ("mesh", "primitive_monkey_add"),
    "camera": ("object", "camera_add"),
    "light": ("object", "light_add"),
    "point_light": ("object", "light_add"),
    "spot_light": ("object", "light_add"),
    "sun": ("object", "light_add"),
    "area_light": ("object", "light_add"),
    "empty": ("object", "empty_add"),
}


def parse_vector(value: str) -> Tuple[float, float, float]:
    """Parse a vector string like '1,2,3' or '1 2 3' into tuple."""
    if ',' in value:
        parts = value.split(',')
    else:
        parts = value.split()

    if len(parts) == 1:
        val = float(parts[0])
        return (val, val, val)
    elif len(parts) == 3:
        return tuple(float(p) for p in parts)
    else:
        raise ValueError(f"Invalid vector format: {value}")


def parse_rotation(value: str) -> Tuple[float, float, float]:
    """Parse rotation string (degrees) into radians tuple."""
    vec = parse_vector(value)
    return tuple(math.radians(v) for v in vec)


class ObjectManager:
    """Manages Blender objects."""

    @staticmethod
    def add(
        primitive: str,
        name: Optional[str] = None,
        location: Optional[str] = None,
        rotation: Optional[str] = None,
        scale: Optional[str] = None,
        radius: Optional[float] = None,
        size: Optional[float] = None,
    ) -> Dict[str, Any]:
        """Add a primitive object to the scene.

        Args:
            primitive: Type of primitive (cube, sphere, cylinder, etc.)
            name: Optional name for the object.
            location: Location as 'x,y,z' string.
            rotation: Rotation in degrees as 'x,y,z' string.
            scale: Scale as 'x,y,z' string.
            radius: Radius for sphere/cylinder/etc.
            size: Size for cube/etc.

        Returns:
            Dict with new object info.
        """
        check_bpy()
        import bpy

        primitive = primitive.lower()
        if primitive not in PRIMITIVES:
            return {
                "success": False,
                "error": f"Unknown primitive: {primitive}. Available: {list(PRIMITIVES.keys())}"
            }

        module, op_name = PRIMITIVES[primitive]
        operator = getattr(getattr(bpy.ops, module), op_name)

        # Build kwargs for operator
        kwargs = {}
        if radius is not None:
            if primitive in ("sphere", "icosphere", "cylinder", "cone", "circle"):
                kwargs["radius"] = radius
        if size is not None:
            if primitive == "cube":
                kwargs["size"] = size

        try:
            # Call the operator
            result = operator(**kwargs)

            # Get the created object
            obj = bpy.context.active_object

            if not obj:
                return {
                    "success": False,
                    "error": "Failed to create object"
                }

            # Apply transforms
            if location:
                obj.location = parse_vector(location)
            if rotation:
                obj.rotation_euler = parse_rotation(rotation)
            if scale:
                obj.scale = parse_vector(scale)

            # Set name
            if name:
                obj.name = name

            return {
                "success": True,
                "name": obj.name,
                "type": obj.type,
                "location": list(obj.location),
                "rotation": [math.degrees(r) for r in obj.rotation_euler],
                "scale": list(obj.scale),
                "message": f"Added {primitive}: {obj.name}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    @staticmethod
    def list(
        type_filter: Optional[str] = None,
        collection: Optional[str] = None,
    ) -> Dict[str, Any]:
        """List objects in the scene.

        Args:
            type_filter: Filter by object type (MESH, CAMERA, LIGHT, etc.)
            collection: Filter by collection name.

        Returns:
            Dict with list of objects.
        """
        check_bpy()
        import bpy

        objects = []
        scene = bpy.context.scene

        for obj in scene.objects:
            # Apply filters
            if type_filter and obj.type != type_filter.upper():
                continue
            if collection:
                if collection not in [c.name for c in obj.users_collection]:
                    continue

            objects.append({
                "name": obj.name,
                "type": obj.type,
                "location": list(obj.location),
                "rotation": [math.degrees(r) for r in obj.rotation_euler],
                "scale": list(obj.scale),
                "visible": obj.visible_get(),
                "selected": obj.select_get(),
                "parent": obj.parent.name if obj.parent else None,
                "materials": [m.name for m in obj.data.materials] if hasattr(obj.data, 'materials') else [],
            })

        return {
            "success": True,
            "objects": objects,
            "count": len(objects)
        }

    @staticmethod
    def select(
        names: List[str],
        add: bool = False,
        deselect_all: bool = False,
    ) -> Dict[str, Any]:
        """Select objects.

        Args:
            names: List of object names to select.
            add: Add to current selection instead of replacing.
            deselect_all: Deselect all objects first.

        Returns:
            Dict with result.
        """
        check_bpy()
        import bpy

        try:
            if deselect_all or not add:
                bpy.ops.object.select_all(action='DESELECT')

            selected = []
            not_found = []

            for name in names:
                obj = bpy.data.objects.get(name)
                if obj:
                    obj.select_set(True)
                    selected.append(name)
                else:
                    not_found.append(name)

            # Set active object to first selected
            if selected:
                bpy.context.view_layer.objects.active = bpy.data.objects[selected[0]]

            return {
                "success": True,
                "selected": selected,
                "not_found": not_found,
                "message": f"Selected {len(selected)} objects"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    @staticmethod
    def transform(
        name: str,
        location: Optional[str] = None,
        rotation: Optional[str] = None,
        scale: Optional[str] = None,
        relative: bool = False,
    ) -> Dict[str, Any]:
        """Transform an object.

        Args:
            name: Object name.
            location: Location as 'x,y,z' string.
            rotation: Rotation in degrees as 'x,y,z' string.
            scale: Scale as 'x,y,z' string.
            relative: Apply transforms relative to current values.

        Returns:
            Dict with result.
        """
        check_bpy()
        import bpy

        obj = bpy.data.objects.get(name)
        if not obj:
            return {
                "success": False,
                "error": f"Object not found: {name}"
            }

        try:
            changes = []

            if location:
                loc = parse_vector(location)
                if relative:
                    obj.location = tuple(obj.location[i] + loc[i] for i in range(3))
                else:
                    obj.location = loc
                changes.append(f"location={list(obj.location)}")

            if rotation:
                rot = parse_rotation(rotation)
                if relative:
                    obj.rotation_euler = tuple(obj.rotation_euler[i] + rot[i] for i in range(3))
                else:
                    obj.rotation_euler = rot
                changes.append(f"rotation={[math.degrees(r) for r in obj.rotation_euler]}")

            if scale:
                scl = parse_vector(scale)
                if relative:
                    obj.scale = tuple(obj.scale[i] * scl[i] for i in range(3))
                else:
                    obj.scale = scl
                changes.append(f"scale={list(obj.scale)}")

            return {
                "success": True,
                "name": name,
                "changes": changes,
                "message": f"Transformed {name}: {', '.join(changes)}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    @staticmethod
    def delete(names: List[str]) -> Dict[str, Any]:
        """Delete objects.

        Args:
            names: List of object names to delete.

        Returns:
            Dict with result.
        """
        check_bpy()
        import bpy

        deleted = []
        not_found = []

        for name in names:
            obj = bpy.data.objects.get(name)
            if obj:
                bpy.data.objects.remove(obj)
                deleted.append(name)
            else:
                not_found.append(name)

        return {
            "success": True,
            "deleted": deleted,
            "not_found": not_found,
            "message": f"Deleted {len(deleted)} objects"
        }

    @staticmethod
    def info(name: str) -> Dict[str, Any]:
        """Get detailed object information.

        Args:
            name: Object name.

        Returns:
            Dict with object details.
        """
        check_bpy()
        import bpy

        obj = bpy.data.objects.get(name)
        if not obj:
            return {
                "success": False,
                "error": f"Object not found: {name}"
            }

        result = {
            "success": True,
            "name": obj.name,
            "type": obj.type,
            "location": list(obj.location),
            "rotation": [math.degrees(r) for r in obj.rotation_euler],
            "rotation_mode": obj.rotation_mode,
            "scale": list(obj.scale),
            "dimensions": list(obj.dimensions),
            "visible": obj.visible_get(),
            "parent": obj.parent.name if obj.parent else None,
            "children": [c.name for c in obj.children],
            "collections": [c.name for c in obj.users_collection],
        }

        # Add type-specific info
        if obj.type == 'MESH' and obj.data:
            mesh = obj.data
            result["mesh"] = {
                "vertices": len(mesh.vertices),
                "edges": len(mesh.edges),
                "faces": len(mesh.polygons),
                "materials": [m.name for m in mesh.materials],
            }

        if obj.type == 'CAMERA':
            result["camera"] = {
                "type": obj.data.type,
                "lens": obj.data.lens,
                "sensor_width": obj.data.sensor_width,
            }

        if obj.type == 'LIGHT':
            result["light"] = {
                "type": obj.data.type,
                "energy": obj.data.energy,
                "color": list(obj.data.color),
            }

        return result

    @staticmethod
    def duplicate(
        name: str,
        new_name: Optional[str] = None,
        linked: bool = False,
    ) -> Dict[str, Any]:
        """Duplicate an object.

        Args:
            name: Object to duplicate.
            new_name: Name for the duplicate.
            linked: Create linked duplicate (shares data).

        Returns:
            Dict with result.
        """
        check_bpy()
        import bpy

        obj = bpy.data.objects.get(name)
        if not obj:
            return {
                "success": False,
                "error": f"Object not found: {name}"
            }

        try:
            # Select and duplicate
            bpy.ops.object.select_all(action='DESELECT')
            obj.select_set(True)
            bpy.context.view_layer.objects.active = obj

            if linked:
                bpy.ops.object.duplicate_move_linked(OBJECT_OT_duplicate={"linked": True})
            else:
                bpy.ops.object.duplicate_move()

            new_obj = bpy.context.active_object

            if new_name:
                new_obj.name = new_name

            return {
                "success": True,
                "original": name,
                "duplicate": new_obj.name,
                "linked": linked,
                "message": f"Duplicated {name} -> {new_obj.name}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
