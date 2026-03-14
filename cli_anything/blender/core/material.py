"""
Material module - Material and shader operations.

Handles creating, assigning, and managing materials.
"""

from typing import Dict, Any, List, Optional

from cli_anything.blender import check_bpy


class MaterialManager:
    """Manages Blender materials."""

    @staticmethod
    def list() -> Dict[str, Any]:
        """List all materials in the project.

        Returns:
            Dict with list of materials.
        """
        check_bpy()
        import bpy

        materials = []
        for mat in bpy.data.materials:
            users = sum(1 for obj in bpy.data.objects
                       if hasattr(obj.data, 'materials') and mat.name in obj.data.materials)

            materials.append({
                "name": mat.name,
                "use_nodes": mat.use_nodes,
                "users": users,
                "blend_method": mat.blend_method if hasattr(mat, 'blend_method') else None,
            })

        return {
            "success": True,
            "materials": materials,
            "count": len(materials)
        }

    @staticmethod
    def new(
        name: str,
        color: Optional[str] = None,
        use_nodes: bool = True,
    ) -> Dict[str, Any]:
        """Create a new material.

        Args:
            name: Material name.
            color: Base color as 'r,g,b,a' (0-1 range) or hex '#RRGGBB'.
            use_nodes: Use node-based material.

        Returns:
            Dict with new material info.
        """
        check_bpy()
        import bpy

        try:
            mat = bpy.data.materials.new(name=name)
            mat.use_nodes = use_nodes

            if color:
                rgba = MaterialManager._parse_color(color)

                if use_nodes:
                    # Set Principled BSDF base color
                    principled = MaterialManager._get_principled_bsdf(mat)
                    if principled:
                        principled.inputs['Base Color'].default_value = rgba
                else:
                    mat.diffuse_color = rgba[:3]
                    if len(rgba) > 3:
                        mat.alpha = rgba[3]

            return {
                "success": True,
                "name": mat.name,
                "use_nodes": use_nodes,
                "message": f"Created material: {mat.name}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    @staticmethod
    def _parse_color(color: str) -> List[float]:
        """Parse color string into RGBA list (0-1 range)."""
        if color.startswith('#'):
            # Hex color
            hex_val = color.lstrip('#')
            if len(hex_val) == 6:
                r = int(hex_val[0:2], 16) / 255
                g = int(hex_val[2:4], 16) / 255
                b = int(hex_val[4:6], 16) / 255
                return [r, g, b, 1.0]
            elif len(hex_val) == 8:
                r = int(hex_val[0:2], 16) / 255
                g = int(hex_val[2:4], 16) / 255
                b = int(hex_val[4:6], 16) / 255
                a = int(hex_val[6:8], 16) / 255
                return [r, g, b, a]
        else:
            # Comma-separated values
            parts = [float(p.strip()) for p in color.split(',')]
            # Normalize to 0-1 if values > 1
            parts = [p / 255 if p > 1 else p for p in parts]
            while len(parts) < 4:
                parts.append(1.0)
            return parts[:4]

    @staticmethod
    def _get_principled_bsdf(mat):
        """Get the Principled BSDF node from a material."""
        if not mat.use_nodes:
            return None
        for node in mat.node_tree.nodes:
            if node.type == 'BSDF_PRINCIPLED':
                return node
        return None

    @staticmethod
    def assign(
        material_name: str,
        object_name: str,
        slot: int = 0,
    ) -> Dict[str, Any]:
        """Assign a material to an object.

        Args:
            material_name: Material to assign.
            object_name: Object to assign to.
            slot: Material slot index.

        Returns:
            Dict with result.
        """
        check_bpy()
        import bpy

        mat = bpy.data.materials.get(material_name)
        if not mat:
            return {
                "success": False,
                "error": f"Material not found: {material_name}"
            }

        obj = bpy.data.objects.get(object_name)
        if not obj:
            return {
                "success": False,
                "error": f"Object not found: {object_name}"
            }

        if not hasattr(obj.data, 'materials'):
            return {
                "success": False,
                "error": f"Object type '{obj.type}' does not support materials"
            }

        try:
            # Ensure enough material slots
            while len(obj.data.materials) <= slot:
                obj.data.materials.append(None)

            obj.data.materials[slot] = mat

            return {
                "success": True,
                "material": material_name,
                "object": object_name,
                "slot": slot,
                "message": f"Assigned {material_name} to {object_name} (slot {slot})"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    @staticmethod
    def delete(name: str) -> Dict[str, Any]:
        """Delete a material.

        Args:
            name: Material name.

        Returns:
            Dict with result.
        """
        check_bpy()
        import bpy

        mat = bpy.data.materials.get(name)
        if not mat:
            return {
                "success": False,
                "error": f"Material not found: {name}"
            }

        if mat.users > 0:
            return {
                "success": False,
                "error": f"Material has {mat.users} users. Remove assignments first or use --force."
            }

        bpy.data.materials.remove(mat)
        return {
            "success": True,
            "message": f"Deleted material: {name}"
        }

    @staticmethod
    def info(name: str) -> Dict[str, Any]:
        """Get detailed material information.

        Args:
            name: Material name.

        Returns:
            Dict with material details.
        """
        check_bpy()
        import bpy

        mat = bpy.data.materials.get(name)
        if not mat:
            return {
                "success": False,
                "error": f"Material not found: {name}"
            }

        result = {
            "success": True,
            "name": mat.name,
            "use_nodes": mat.use_nodes,
            "users": mat.users,
        }

        if mat.use_nodes and mat.node_tree:
            nodes = []
            for node in mat.node_tree.nodes:
                nodes.append({
                    "name": node.name,
                    "type": node.type,
                    "location": list(node.location),
                })
            result["nodes"] = nodes

        # Get objects using this material
        using_objects = []
        for obj in bpy.data.objects:
            if hasattr(obj.data, 'materials'):
                if name in obj.data.materials:
                    using_objects.append(obj.name)
        result["used_by"] = using_objects

        return result

    @staticmethod
    def set_property(
        name: str,
        property_name: str,
        value: str,
    ) -> Dict[str, Any]:
        """Set a material property.

        Args:
            name: Material name.
            property_name: Property to set (e.g., 'base_color', 'metallic', 'roughness').
            value: Property value.

        Returns:
            Dict with result.
        """
        check_bpy()
        import bpy

        mat = bpy.data.materials.get(name)
        if not mat:
            return {
                "success": False,
                "error": f"Material not found: {name}"
            }

        try:
            if not mat.use_nodes:
                return {
                    "success": False,
                    "error": "Material does not use nodes. Enable nodes first."
                }

            principled = MaterialManager._get_principled_bsdf(mat)
            if not principled:
                return {
                    "success": False,
                    "error": "No Principled BSDF node found in material"
                }

            # Map property names to node inputs
            prop_map = {
                'base_color': 'Base Color',
                'basecolor': 'Base Color',
                'color': 'Base Color',
                'metallic': 'Metallic',
                'roughness': 'Roughness',
                'ior': 'IOR',
                'alpha': 'Alpha',
                'emission': 'Emission Color',
                'emission_color': 'Emission Color',
                'emission_strength': 'Emission Strength',
            }

            input_name = prop_map.get(property_name.lower(), property_name)

            if input_name not in principled.inputs:
                return {
                    "success": False,
                    "error": f"Unknown property: {property_name}. Available: {list(prop_map.keys())}"
                }

            inp = principled.inputs[input_name]

            # Parse value based on type
            if inp.type == 'RGBA':
                inp.default_value = MaterialManager._parse_color(value)
            elif inp.type == 'VALUE' or inp.type == 'FLOAT':
                inp.default_value = float(value)
            else:
                inp.default_value = float(value)

            return {
                "success": True,
                "material": name,
                "property": input_name,
                "value": value,
                "message": f"Set {input_name} = {value} on {name}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
