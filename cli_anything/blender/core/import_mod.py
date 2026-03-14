"""
Import module - Import from various formats.

Handles importing external files into Blender.
"""

from typing import Dict, Any, List, Optional
import os

from cli_anything.blender import check_bpy


class ImportManager:
    """Manages Blender imports."""

    @staticmethod
    def import_fbx(filepath: str) -> Dict[str, Any]:
        """Import from FBX format.

        Args:
            filepath: Path to FBX file.

        Returns:
            Dict with import result.
        """
        check_bpy()
        import bpy

        if not os.path.exists(filepath):
            return {
                "success": False,
                "error": f"File not found: {filepath}"
            }

        try:
            before_objects = set(bpy.data.objects)
            bpy.ops.import_scene.fbx(filepath=filepath)
            after_objects = set(bpy.data.objects)

            new_objects = [obj.name for obj in after_objects - before_objects]

            return {
                "success": True,
                "filepath": filepath,
                "format": "FBX",
                "imported_objects": new_objects,
                "count": len(new_objects),
                "message": f"Imported {len(new_objects)} objects from FBX"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    @staticmethod
    def import_obj(filepath: str) -> Dict[str, Any]:
        """Import from Wavefront OBJ format.

        Args:
            filepath: Path to OBJ file.

        Returns:
            Dict with import result.
        """
        check_bpy()
        import bpy

        if not os.path.exists(filepath):
            return {
                "success": False,
                "error": f"File not found: {filepath}"
            }

        try:
            before_objects = set(bpy.data.objects)
            bpy.ops.import_scene.obj(filepath=filepath)
            after_objects = set(bpy.data.objects)

            new_objects = [obj.name for obj in after_objects - before_objects]

            return {
                "success": True,
                "filepath": filepath,
                "format": "OBJ",
                "imported_objects": new_objects,
                "count": len(new_objects),
                "message": f"Imported {len(new_objects)} objects from OBJ"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    @staticmethod
    def import_gltf(filepath: str) -> Dict[str, Any]:
        """Import from glTF 2.0 format.

        Args:
            filepath: Path to glTF file (.gltf, .glb).

        Returns:
            Dict with import result.
        """
        check_bpy()
        import bpy

        if not os.path.exists(filepath):
            return {
                "success": False,
                "error": f"File not found: {filepath}"
            }

        try:
            before_objects = set(bpy.data.objects)
            bpy.ops.import_scene.gltf(filepath=filepath)
            after_objects = set(bpy.data.objects)

            new_objects = [obj.name for obj in after_objects - before_objects]

            return {
                "success": True,
                "filepath": filepath,
                "format": "glTF",
                "imported_objects": new_objects,
                "count": len(new_objects),
                "message": f"Imported {len(new_objects)} objects from glTF"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    @staticmethod
    def import_stl(filepath: str) -> Dict[str, Any]:
        """Import from STL format.

        Args:
            filepath: Path to STL file.

        Returns:
            Dict with import result.
        """
        check_bpy()
        import bpy

        if not os.path.exists(filepath):
            return {
                "success": False,
                "error": f"File not found: {filepath}"
            }

        try:
            before_objects = set(bpy.data.objects)
            bpy.ops.import_mesh.stl(filepath=filepath)
            after_objects = set(bpy.data.objects)

            new_objects = [obj.name for obj in after_objects - before_objects]

            return {
                "success": True,
                "filepath": filepath,
                "format": "STL",
                "imported_objects": new_objects,
                "count": len(new_objects),
                "message": f"Imported {len(new_objects)} objects from STL"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    @staticmethod
    def import_alembic(filepath: str) -> Dict[str, Any]:
        """Import from Alembic format.

        Args:
            filepath: Path to Alembic file (.abc).

        Returns:
            Dict with import result.
        """
        check_bpy()
        import bpy

        if not os.path.exists(filepath):
            return {
                "success": False,
                "error": f"File not found: {filepath}"
            }

        try:
            before_objects = set(bpy.data.objects)
            bpy.ops.wm.alembic_import(filepath=filepath)
            after_objects = set(bpy.data.objects)

            new_objects = [obj.name for obj in after_objects - before_objects]

            return {
                "success": True,
                "filepath": filepath,
                "format": "Alembic",
                "imported_objects": new_objects,
                "count": len(new_objects),
                "message": f"Imported {len(new_objects)} objects from Alembic"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
