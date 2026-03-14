"""
Render module - Rendering configuration and execution.

Handles render settings and rendering operations.
"""

from typing import Dict, Any, Optional
import os

from cli_anything.blender import check_bpy


class RenderManager:
    """Manages Blender rendering."""

    ENGINES = {
        'eevee': 'BLENDER_EEVEE_NEXT',
        'cycles': 'CYCLES',
        'workbench': 'BLENDER_WORKBENCH',
    }

    @staticmethod
    def config(
        engine: Optional[str] = None,
        resolution_x: Optional[int] = None,
        resolution_y: Optional[int] = None,
        resolution_percentage: Optional[int] = None,
        samples: Optional[int] = None,
        output_path: Optional[str] = None,
        file_format: Optional[str] = None,
        animation: bool = False,
        frame_start: Optional[int] = None,
        frame_end: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Configure render settings.

        Args:
            engine: Render engine (eevee, cycles, workbench).
            resolution_x: Width in pixels.
            resolution_y: Height in pixels.
            resolution_percentage: Resolution scale (1-100).
            samples: Render samples.
            output_path: Output file path.
            file_format: Output format (PNG, JPEG, EXR, etc.).
            animation: Configure for animation render.
            frame_start: Animation start frame.
            frame_end: Animation end frame.

        Returns:
            Dict with configuration result.
        """
        check_bpy()
        import bpy

        scene = bpy.context.scene
        changes = []

        try:
            if engine:
                engine_key = engine.lower()
                if engine_key not in RenderManager.ENGINES:
                    return {
                        "success": False,
                        "error": f"Unknown engine: {engine}. Available: {list(RenderManager.ENGINES.keys())}"
                    }
                scene.render.engine = RenderManager.ENGINES[engine_key]
                changes.append(f"engine={engine}")

            if resolution_x is not None:
                scene.render.resolution_x = resolution_x
                changes.append(f"resolution_x={resolution_x}")

            if resolution_y is not None:
                scene.render.resolution_y = resolution_y
                changes.append(f"resolution_y={resolution_y}")

            if resolution_percentage is not None:
                scene.render.resolution_percentage = resolution_percentage
                changes.append(f"resolution_percentage={resolution_percentage}")

            if samples is not None:
                if scene.render.engine == 'CYCLES':
                    scene.cycles.samples = samples
                else:
                    scene.eevee.taa_render_samples = samples
                changes.append(f"samples={samples}")

            if output_path is not None:
                scene.render.filepath = output_path
                changes.append(f"output_path={output_path}")

            if file_format is not None:
                format_map = {
                    'png': 'PNG',
                    'jpeg': 'JPEG',
                    'jpg': 'JPEG',
                    'exr': 'OPEN_EXR',
                    'tiff': 'TIFF',
                    'bmp': 'BMP',
                }
                fmt = format_map.get(file_format.lower(), file_format.upper())
                scene.render.image_settings.file_format = fmt
                changes.append(f"file_format={fmt}")

            if frame_start is not None:
                scene.frame_start = frame_start
                changes.append(f"frame_start={frame_start}")

            if frame_end is not None:
                scene.frame_end = frame_end
                changes.append(f"frame_end={frame_end}")

            return {
                "success": True,
                "changes": changes,
                "message": f"Configured render: {', '.join(changes)}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    @staticmethod
    def render(
        output: Optional[str] = None,
        animation: bool = False,
        frame: Optional[int] = None,
        use_compositing: bool = True,
    ) -> Dict[str, Any]:
        """Execute a render.

        Args:
            output: Output file path. If None, uses scene setting.
            animation: Render animation (frame range).
            frame: Render specific frame.
            use_compositing: Use compositing nodes.

        Returns:
            Dict with render result.
        """
        check_bpy()
        import bpy

        scene = bpy.context.scene

        try:
            if output:
                scene.render.filepath = output
                # Ensure directory exists
                dir_path = os.path.dirname(output)
                if dir_path and not os.path.exists(dir_path):
                    os.makedirs(dir_path)

            if frame is not None:
                # Render single frame
                scene.frame_set(frame)

            if animation:
                # Render animation
                bpy.ops.render.render(animation=True, use_compositing=use_compositing)
                return {
                    "success": True,
                    "animation": True,
                    "frame_start": scene.frame_start,
                    "frame_end": scene.frame_end,
                    "output": scene.render.filepath,
                    "message": f"Rendered animation: frames {scene.frame_start}-{scene.frame_end}"
                }
            else:
                # Render still image
                result = bpy.ops.render.render(write_still=True, use_compositing=use_compositing)

                return {
                    "success": True,
                    "animation": False,
                    "frame": scene.frame_current,
                    "output": scene.render.filepath,
                    "resolution": [
                        scene.render.resolution_x * scene.render.resolution_percentage // 100,
                        scene.render.resolution_y * scene.render.resolution_percentage // 100,
                    ],
                    "message": f"Rendered frame {scene.frame_current} to {scene.render.filepath}"
                }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    @staticmethod
    def info() -> Dict[str, Any]:
        """Get render settings information.

        Returns:
            Dict with render settings.
        """
        check_bpy()
        import bpy

        scene = bpy.context.scene

        result = {
            "success": True,
            "engine": scene.render.engine,
            "resolution": {
                "x": scene.render.resolution_x,
                "y": scene.render.resolution_y,
                "percentage": scene.render.resolution_percentage,
            },
            "output": {
                "filepath": scene.render.filepath,
                "format": scene.render.image_settings.file_format,
                "color_mode": scene.render.image_settings.color_mode,
                "color_depth": scene.render.image_settings.color_depth,
            },
            "frame_range": {
                "start": scene.frame_start,
                "end": scene.frame_end,
                "current": scene.frame_current,
                "step": scene.frame_step,
            },
            "fps": scene.render.fps,
        }

        # Add engine-specific settings
        if scene.render.engine == 'CYCLES':
            result["cycles"] = {
                "samples": scene.cycles.samples,
                "device": scene.cycles.device,
                "denoiser": scene.cycles.use_denoising,
            }
        elif scene.render.engine == 'BLENDER_EEVEE_NEXT':
            result["eevee"] = {
                "samples": scene.eevee.taa_render_samples,
            }

        return result

    @staticmethod
    def cancel() -> Dict[str, Any]:
        """Cancel ongoing render.

        Returns:
            Dict with result.
        """
        check_bpy()
        import bpy

        bpy.ops.render.render_cancel()
        return {
            "success": True,
            "message": "Render cancelled"
        }
