"""
Export module - Export to various formats.

Handles exporting Blender data to external file formats.
"""

from typing import Dict, Any, Optional, List
import os

from cli_anything.blender import check_bpy


class ExportManager:
    """Manages Blender exports."""

    @staticmethod
    def export_fbx(
        filepath: str,
        selected_only: bool = False,
        apply_modifiers: bool = True,
        mesh_smooth_type: str = 'OFF',
        embed_textures: bool = False,
        objects: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Export to FBX format.

        Args:
            filepath: Output file path.
            selected_only: Export only selected objects.
            apply_modifiers: Apply modifiers before export.
            mesh_smooth_type: Smoothing type ('OFF', 'FACE', 'EDGE').
            embed_textures: Embed textures in FBX file.
            objects: List of specific objects to export.

        Returns:
            Dict with export result.
        """
        check_bpy()
        import bpy

        try:
            # Ensure directory exists
            dir_path = os.path.dirname(filepath)
            if dir_path and not os.path.exists(dir_path):
                os.makedirs(dir_path)

            # Handle specific objects
            if objects:
                # Select only specified objects
                bpy.ops.object.select_all(action='DESELECT')
                for obj_name in objects:
                    obj = bpy.data.objects.get(obj_name)
                    if obj:
                        obj.select_set(True)
                selected_only = True

            bpy.ops.export_scene.fbx(
                filepath=filepath,
                use_selection=selected_only,
                use_mesh_modifiers=apply_modifiers,
                mesh_smooth_type=mesh_smooth_type,
                embed_textures=embed_textures,
            )

            return {
                "success": True,
                "filepath": filepath,
                "format": "FBX",
                "message": f"Exported to FBX: {filepath}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    @staticmethod
    def export_obj(
        filepath: str,
        selected_only: bool = False,
        apply_modifiers: bool = True,
        include_materials: bool = True,
        objects: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Export to Wavefront OBJ format.

        Args:
            filepath: Output file path.
            selected_only: Export only selected objects.
            apply_modifiers: Apply modifiers before export.
            include_materials: Export MTL file.
            objects: List of specific objects to export.

        Returns:
            Dict with export result.
        """
        check_bpy()
        import bpy

        try:
            # Ensure directory exists
            dir_path = os.path.dirname(filepath)
            if dir_path and not os.path.exists(dir_path):
                os.makedirs(dir_path)

            # Handle specific objects
            if objects:
                bpy.ops.object.select_all(action='DESELECT')
                for obj_name in objects:
                    obj = bpy.data.objects.get(obj_name)
                    if obj:
                        obj.select_set(True)
                selected_only = True

            bpy.ops.export_scene.obj(
                filepath=filepath,
                use_selection=selected_only,
                use_mesh_modifiers=apply_modifiers,
                use_materials=include_materials,
            )

            return {
                "success": True,
                "filepath": filepath,
                "format": "OBJ",
                "message": f"Exported to OBJ: {filepath}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    @staticmethod
    def export_gltf(
        filepath: str,
        export_format: str = 'GLB',
        selected_only: bool = False,
        apply_modifiers: bool = True,
        include_animations: bool = True,
        objects: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Export to glTF 2.0 format.

        Args:
            filepath: Output file path.
            export_format: 'GLB' (binary), 'GLTF_SEPARATE', or 'GLTF_EMBEDDED'.
            selected_only: Export only selected objects.
            apply_modifiers: Apply modifiers before export.
            include_animations: Include animations.
            objects: List of specific objects to export.

        Returns:
            Dict with export result.
        """
        check_bpy()
        import bpy

        try:
            # Ensure directory exists
            dir_path = os.path.dirname(filepath)
            if dir_path and not os.path.exists(dir_path):
                os.makedirs(dir_path)

            # Handle specific objects
            if objects:
                bpy.ops.object.select_all(action='DESELECT')
                for obj_name in objects:
                    obj = bpy.data.objects.get(obj_name)
                    if obj:
                        obj.select_set(True)
                selected_only = True

            bpy.ops.export_scene.gltf(
                filepath=filepath,
                export_format=export_format,
                use_selection=selected_only,
                export_apply=apply_modifiers,
                export_animations=include_animations,
            )

            return {
                "success": True,
                "filepath": filepath,
                "format": f"glTF ({export_format})",
                "message": f"Exported to glTF: {filepath}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    @staticmethod
    def export_stl(
        filepath: str,
        selected_only: bool = False,
        ascii: bool = False,
        apply_modifiers: bool = True,
        objects: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Export to STL format.

        Args:
            filepath: Output file path.
            selected_only: Export only selected objects.
            ascii: Export as ASCII (default binary).
            apply_modifiers: Apply modifiers before export.
            objects: List of specific objects to export.

        Returns:
            Dict with export result.
        """
        check_bpy()
        import bpy

        try:
            # Ensure directory exists
            dir_path = os.path.dirname(filepath)
            if dir_path and not os.path.exists(dir_path):
                os.makedirs(dir_path)

            # Handle specific objects
            if objects:
                bpy.ops.object.select_all(action='DESELECT')
                for obj_name in objects:
                    obj = bpy.data.objects.get(obj_name)
                    if obj:
                        obj.select_set(True)
                selected_only = True

            bpy.ops.export_mesh.stl(
                filepath=filepath,
                use_selection=selected_only,
                ascii=ascii,
                use_mesh_modifiers=apply_modifiers,
            )

            return {
                "success": True,
                "filepath": filepath,
                "format": "STL" + (" (ASCII)" if ascii else " (Binary)"),
                "message": f"Exported to STL: {filepath}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    @staticmethod
    def export_alembic(
        filepath: str,
        selected_only: bool = False,
        frame_start: Optional[int] = None,
        frame_end: Optional[int] = None,
        objects: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Export to Alembic format.

        Args:
            filepath: Output file path.
            selected_only: Export only selected objects.
            frame_start: Start frame for animated export.
            frame_end: End frame for animated export.
            objects: List of specific objects to export.

        Returns:
            Dict with export result.
        """
        check_bpy()
        import bpy

        try:
            # Ensure directory exists
            dir_path = os.path.dirname(filepath)
            if dir_path and not os.path.exists(dir_path):
                os.makedirs(dir_path)

            scene = bpy.context.scene

            # Handle specific objects
            if objects:
                bpy.ops.object.select_all(action='DESELECT')
                for obj_name in objects:
                    obj = bpy.data.objects.get(obj_name)
                    if obj:
                        obj.select_set(True)
                selected_only = True

            bpy.ops.wm.alembic_export(
                filepath=filepath,
                use_selection=selected_only,
                frame_start=frame_start or scene.frame_start,
                frame_end=frame_end or scene.frame_end,
            )

            return {
                "success": True,
                "filepath": filepath,
                "format": "Alembic",
                "message": f"Exported to Alembic: {filepath}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
