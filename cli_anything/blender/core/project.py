"""
Project module - .blend file management.

Handles opening, saving, and creating Blender projects.
"""

from typing import Optional, Dict, Any
import os

from cli_anything.blender import check_bpy


class ProjectManager:
    """Manages Blender project files (.blend)."""

    @staticmethod
    def new() -> Dict[str, Any]:
        """Create a new empty project.

        Returns:
            Dict with project info.
        """
        check_bpy()
        import bpy

        # Clear existing data
        bpy.ops.wm.read_homefile(use_empty=True)

        return {
            "success": True,
            "filepath": "",
            "scenes": [],
            "message": "Created new empty project"
        }

    @staticmethod
    def open(filepath: str) -> Dict[str, Any]:
        """Open a .blend file.

        Args:
            filepath: Path to the .blend file.

        Returns:
            Dict with project info.
        """
        check_bpy()
        import bpy

        if not os.path.exists(filepath):
            return {
                "success": False,
                "error": f"File not found: {filepath}"
            }

        try:
            bpy.ops.wm.open_mainfile(filepath=filepath)
            return {
                "success": True,
                "filepath": filepath,
                "scenes": [s.name for s in bpy.data.scenes],
                "message": f"Opened: {filepath}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    @staticmethod
    def save(filepath: Optional[str] = None, compress: bool = False) -> Dict[str, Any]:
        """Save the current project.

        Args:
            filepath: Optional new filepath. If None, saves to current path.
            compress: Whether to compress the file.

        Returns:
            Dict with save result.
        """
        check_bpy()
        import bpy

        try:
            if filepath:
                # Save as new file
                bpy.ops.wm.save_as_mainfile(
                    filepath=filepath,
                    compress=compress
                )
            else:
                # Save to current path
                if not bpy.data.filepath:
                    return {
                        "success": False,
                        "error": "No filepath set. Use --filepath to specify save location."
                    }
                bpy.ops.wm.save_mainfile(compress=compress)

            saved_path = filepath or bpy.data.filepath
            return {
                "success": True,
                "filepath": saved_path,
                "message": f"Saved: {saved_path}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    @staticmethod
    def info() -> Dict[str, Any]:
        """Get information about the current project.

        Returns:
            Dict with project info.
        """
        check_bpy()
        import bpy

        return {
            "success": True,
            "filepath": bpy.data.filepath,
            "scenes": [s.name for s in bpy.data.scenes],
            "objects_count": len(bpy.data.objects),
            "materials_count": len(bpy.data.materials),
            "meshes_count": len(bpy.data.meshes),
            "cameras_count": len(bpy.data.cameras),
            "lights_count": len(bpy.data.lights),
            "actions_count": len(bpy.data.actions),
            "version": list(bpy.app.version),
            "is_saved": bpy.data.is_saved,
        }

    @staticmethod
    def close() -> Dict[str, Any]:
        """Close the current project (create new empty).

        Returns:
            Dict with result.
        """
        check_bpy()
        import bpy

        bpy.ops.wm.read_homefile(use_empty=True)
        return {
            "success": True,
            "message": "Project closed"
        }
