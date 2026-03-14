"""
Scene module - Scene configuration and management.

Handles scene creation, deletion, and configuration.
"""

from typing import Dict, Any, List, Optional

from cli_anything.blender import check_bpy


class SceneManager:
    """Manages Blender scenes."""

    @staticmethod
    def list() -> Dict[str, Any]:
        """List all scenes in the project.

        Returns:
            Dict with list of scenes.
        """
        check_bpy()
        import bpy

        scenes = []
        for scene in bpy.data.scenes:
            scenes.append({
                "name": scene.name,
                "active": scene == bpy.context.scene,
                "frame_start": scene.frame_start,
                "frame_end": scene.frame_end,
                "frame_current": scene.frame_current,
                "objects_count": len(scene.objects),
                "camera": scene.camera.name if scene.camera else None,
            })

        return {
            "success": True,
            "scenes": scenes
        }

    @staticmethod
    def new(name: str) -> Dict[str, Any]:
        """Create a new scene.

        Args:
            name: Name for the new scene.

        Returns:
            Dict with new scene info.
        """
        check_bpy()
        import bpy

        try:
            scene = bpy.data.scenes.new(name=name)
            bpy.context.window.scene = scene
            return {
                "success": True,
                "name": scene.name,
                "message": f"Created scene: {scene.name}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    @staticmethod
    def set(name: str) -> Dict[str, Any]:
        """Set the active scene.

        Args:
            name: Name of the scene to activate.

        Returns:
            Dict with result.
        """
        check_bpy()
        import bpy

        scene = bpy.data.scenes.get(name)
        if not scene:
            return {
                "success": False,
                "error": f"Scene not found: {name}"
            }

        bpy.context.window.scene = scene
        return {
            "success": True,
            "active_scene": name,
            "message": f"Set active scene: {name}"
        }

    @staticmethod
    def delete(name: str) -> Dict[str, Any]:
        """Delete a scene.

        Args:
            name: Name of the scene to delete.

        Returns:
            Dict with result.
        """
        check_bpy()
        import bpy

        scene = bpy.data.scenes.get(name)
        if not scene:
            return {
                "success": False,
                "error": f"Scene not found: {name}"
            }

        if len(bpy.data.scenes) <= 1:
            return {
                "success": False,
                "error": "Cannot delete the last scene"
            }

        bpy.data.scenes.remove(scene)
        return {
            "success": True,
            "message": f"Deleted scene: {name}"
        }

    @staticmethod
    def info(name: Optional[str] = None) -> Dict[str, Any]:
        """Get detailed scene information.

        Args:
            name: Scene name. If None, uses active scene.

        Returns:
            Dict with scene details.
        """
        check_bpy()
        import bpy

        scene = bpy.data.scenes.get(name) if name else bpy.context.scene
        if not scene:
            return {
                "success": False,
                "error": f"Scene not found: {name}"
            }

        return {
            "success": True,
            "name": scene.name,
            "frame_start": scene.frame_start,
            "frame_end": scene.frame_end,
            "frame_current": scene.frame_current,
            "frame_step": scene.frame_step,
            "fps": scene.render.fps,
            "objects": [obj.name for obj in scene.objects],
            "collections": [col.name for col in scene.collection.children],
            "camera": scene.camera.name if scene.camera else None,
            "world": scene.world.name if scene.world else None,
            "render": {
                "engine": scene.render.engine,
                "resolution_x": scene.render.resolution_x,
                "resolution_y": scene.render.resolution_y,
                "resolution_percentage": scene.render.resolution_percentage,
                "filepath": scene.render.filepath,
            }
        }

    @staticmethod
    def config(
        frame_start: Optional[int] = None,
        frame_end: Optional[int] = None,
        frame_current: Optional[int] = None,
        fps: Optional[int] = None,
        camera: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Configure scene settings.

        Args:
            frame_start: Start frame.
            frame_end: End frame.
            frame_current: Current frame.
            fps: Frames per second.
            camera: Active camera name.

        Returns:
            Dict with result.
        """
        check_bpy()
        import bpy

        scene = bpy.context.scene
        changes = []

        try:
            if frame_start is not None:
                scene.frame_start = frame_start
                changes.append(f"frame_start={frame_start}")

            if frame_end is not None:
                scene.frame_end = frame_end
                changes.append(f"frame_end={frame_end}")

            if frame_current is not None:
                scene.frame_current = frame_current
                changes.append(f"frame_current={frame_current}")

            if fps is not None:
                scene.render.fps = fps
                changes.append(f"fps={fps}")

            if camera is not None:
                cam = bpy.data.objects.get(camera)
                if cam and cam.type == 'CAMERA':
                    scene.camera = cam
                    changes.append(f"camera={camera}")
                else:
                    return {
                        "success": False,
                        "error": f"Camera not found or invalid: {camera}"
                    }

            return {
                "success": True,
                "scene": scene.name,
                "changes": changes,
                "message": f"Updated scene: {', '.join(changes)}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
