"""
Animation module - Animation and keyframe operations.

Handles keyframing, playback, and animation data.
"""

from typing import Dict, Any, List, Optional

from cli_anything.blender import check_bpy


class AnimManager:
    """Manages Blender animation."""

    @staticmethod
    def keyframe_insert(
        object_name: str,
        data_path: str,
        frame: Optional[int] = None,
        index: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Insert a keyframe.

        Args:
            object_name: Object to keyframe.
            data_path: Property path (e.g., 'location', 'rotation_euler', 'scale').
            frame: Frame number. If None, uses current frame.
            index: Array index (-1 for all, or 0,1,2 for X,Y,Z).

        Returns:
            Dict with result.
        """
        check_bpy()
        import bpy

        obj = bpy.data.objects.get(object_name)
        if not obj:
            return {
                "success": False,
                "error": f"Object not found: {object_name}"
            }

        try:
            if frame is None:
                frame = bpy.context.scene.frame_current

            if index is None or index == -1:
                obj.keyframe_insert(data_path=data_path, frame=frame)
            else:
                obj.keyframe_insert(data_path=data_path, frame=frame, index=index)

            return {
                "success": True,
                "object": object_name,
                "data_path": data_path,
                "frame": frame,
                "index": index,
                "message": f"Keyframed {object_name}.{data_path} at frame {frame}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    @staticmethod
    def keyframe_delete(
        object_name: str,
        data_path: str,
        frame: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Delete a keyframe.

        Args:
            object_name: Object name.
            data_path: Property path.
            frame: Frame number. If None, uses current frame.

        Returns:
            Dict with result.
        """
        check_bpy()
        import bpy

        obj = bpy.data.objects.get(object_name)
        if not obj:
            return {
                "success": False,
                "error": f"Object not found: {object_name}"
            }

        try:
            if frame is None:
                frame = bpy.context.scene.frame_current

            obj.keyframe_delete(data_path=data_path, frame=frame)

            return {
                "success": True,
                "object": object_name,
                "data_path": data_path,
                "frame": frame,
                "message": f"Deleted keyframe {object_name}.{data_path} at frame {frame}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    @staticmethod
    def set_frame(frame: int, scene_name: Optional[str] = None) -> Dict[str, Any]:
        """Set the current frame.

        Args:
            frame: Frame number.
            scene_name: Scene name. If None, uses active scene.

        Returns:
            Dict with result.
        """
        check_bpy()
        import bpy

        scene = bpy.data.scenes.get(scene_name) if scene_name else bpy.context.scene
        if not scene:
            return {
                "success": False,
                "error": f"Scene not found: {scene_name}"
            }

        scene.frame_set(frame)
        return {
            "success": True,
            "frame": frame,
            "scene": scene.name,
            "message": f"Set frame to {frame}"
        }

    @staticmethod
    def play(
        scene_name: Optional[str] = None,
        frame_start: Optional[int] = None,
        frame_end: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Set animation playback range.

        Args:
            scene_name: Scene name.
            frame_start: Start frame.
            frame_end: End frame.

        Returns:
            Dict with result.
        """
        check_bpy()
        import bpy

        scene = bpy.data.scenes.get(scene_name) if scene_name else bpy.context.scene
        if not scene:
            return {
                "success": False,
                "error": f"Scene not found: {scene_name}"
            }

        changes = []
        if frame_start is not None:
            scene.frame_start = frame_start
            changes.append(f"start={frame_start}")
        if frame_end is not None:
            scene.frame_end = frame_end
            changes.append(f"end={frame_end}")

        return {
            "success": True,
            "scene": scene.name,
            "frame_start": scene.frame_start,
            "frame_end": scene.frame_end,
            "message": f"Animation range: {scene.frame_start}-{scene.frame_end}"
        }

    @staticmethod
    def info(object_name: Optional[str] = None) -> Dict[str, Any]:
        """Get animation information.

        Args:
            object_name: Object to get animation info for. If None, gets scene info.

        Returns:
            Dict with animation info.
        """
        check_bpy()
        import bpy

        scene = bpy.context.scene

        if object_name is None:
            # Scene-level animation info
            return {
                "success": True,
                "scene": scene.name,
                "frame_start": scene.frame_start,
                "frame_end": scene.frame_end,
                "frame_current": scene.frame_current,
                "frame_step": scene.frame_step,
                "fps": scene.render.fps,
                "actions": [a.name for a in bpy.data.actions],
            }

        obj = bpy.data.objects.get(object_name)
        if not obj:
            return {
                "success": False,
                "error": f"Object not found: {object_name}"
            }

        result = {
            "success": True,
            "object": object_name,
            "animated": obj.animation_data is not None,
        }

        if obj.animation_data:
            ad = obj.animation_data
            result["action"] = ad.action.name if ad.action else None
            result["nla_tracks"] = [t.name for t in ad.nla_tracks]

            if ad.action:
                fcurves = []
                for fc in ad.action.fcurves:
                    fcurves.append({
                        "data_path": fc.data_path,
                        "array_index": fc.array_index,
                        "keyframe_count": len(fc.keyframe_points),
                    })
                result["fcurves"] = fcurves

        return result

    @staticmethod
    def list_actions() -> Dict[str, Any]:
        """List all animation actions.

        Returns:
            Dict with list of actions.
        """
        check_bpy()
        import bpy

        actions = []
        for action in bpy.data.actions:
            actions.append({
                "name": action.name,
                "frame_range": list(action.frame_range),
                "fcurves_count": len(action.fcurves),
                "users": action.users,
            })

        return {
            "success": True,
            "actions": actions,
            "count": len(actions)
        }

    @staticmethod
    def delete_action(name: str) -> Dict[str, Any]:
        """Delete an animation action.

        Args:
            name: Action name.

        Returns:
            Dict with result.
        """
        check_bpy()
        import bpy

        action = bpy.data.actions.get(name)
        if not action:
            return {
                "success": False,
                "error": f"Action not found: {name}"
            }

        if action.users > 0:
            return {
                "success": False,
                "error": f"Action has {action.users} users. Unlink first."
            }

        bpy.data.actions.remove(action)
        return {
            "success": True,
            "message": f"Deleted action: {name}"
        }
