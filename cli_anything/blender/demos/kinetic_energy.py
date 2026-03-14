"""
Kinetic Energy Demonstration Scene Builder.

Creates a 3D physics simulation scene demonstrating the relationship
between kinetic energy, mass, and velocity for educational purposes.

Scene elements:
- Ramp/slope for balls to roll down
- Balls of different masses (steel, glass, rubber)
- Wooden block to be pushed
- Ground plane
- Camera and lighting

Usage:
    from cli_anything.blender.demos import KineticEnergyDemo

    demo = KineticEnergyDemo()
    demo.build_scene(ball_type="steel")
    demo.run_simulation()
    demo.render_all("./output")
"""

from typing import Dict, Any, Optional, Tuple
import math
import os

from cli_anything.blender import check_bpy, BPY_AVAILABLE


# Material presets for educational clarity
BALL_PRESETS = {
    'steel': {
        'mass': 2.0,
        'restitution': 0.6,
        'friction': 0.3,
        'color': '#808080',  # Gray
        'metallic': 1.0,
        'roughness': 0.2,
        'description': '钢球 (高质量)',
    },
    'glass': {
        'mass': 0.5,
        'restitution': 0.3,
        'friction': 0.1,
        'color': '#E0F7FA',  # Light blue
        'metallic': 0.0,
        'roughness': 0.1,
        'description': '玻璃球 (低质量)',
    },
    'rubber': {
        'mass': 0.3,
        'restitution': 0.8,
        'friction': 1.0,
        'color': '#2E2E2E',  # Dark gray
        'metallic': 0.0,
        'roughness': 0.8,
        'description': '橡胶球 (高弹性)',
    },
    'wood': {
        'mass': 0.2,
        'restitution': 0.4,
        'friction': 0.6,
        'color': '#8B4513',  # Brown
        'metallic': 0.0,
        'roughness': 0.7,
        'description': '木球 (轻质量)',
    },
}

# Block preset
BLOCK_PRESET = {
    'mass': 0.5,
    'restitution': 0.4,
    'friction': 0.6,
    'color': '#8B4513',  # Brown
    'metallic': 0.0,
    'roughness': 0.7,
}

# Ramp preset
RAMP_PRESET = {
    'friction': 0.5,
    'restitution': 0.4,
    'color': '#A0522D',  # Wood color
    'metallic': 0.0,
    'roughness': 0.6,
}


class KineticEnergyDemo:
    """Builder for kinetic energy demonstration scenes.

    This class creates a complete 3D physics simulation scene for
    teaching kinetic energy concepts. The scene includes:
    - A ramp/slope for balls to roll down
    - Balls of different masses (steel, glass, rubber, wood)
    - A wooden block that gets pushed by the ball
    - Ground plane
    - Camera and lighting

    The simulation demonstrates:
    - Mass vs Kinetic Energy: Heavier balls push the block further
    - Velocity vs Kinetic Energy: Higher starting point = more velocity = more push

    Example:
        >>> demo = KineticEnergyDemo(ramp_height=4.0)
        >>> demo.build_scene(ball_type="steel", ball_start_height=3.5)
        >>> demo.run_simulation(frame_end=250)
        >>> demo.render_all("./output/steel_ball")
    """

    def __init__(
        self,
        ramp_height: float = 4.0,
        ramp_length: float = 8.0,
        ramp_angle: float = 30.0,
        block_distance: float = 6.0,
        ball_radius: float = 0.25,
        block_size: Tuple[float, float, float] = (1.0, 0.5, 0.5),
        ground_size: Tuple[float, float] = (20.0, 20.0),
    ):
        """Initialize the demo builder.

        Args:
            ramp_height: Height of the ramp in meters.
            ramp_length: Length of the ramp in meters.
            ramp_angle: Angle of the ramp in degrees.
            block_distance: Distance from ramp bottom to block in meters.
            ball_radius: Radius of the ball in meters.
            block_size: Size of the block (x, y, z) in meters.
            ground_size: Size of the ground plane (x, y) in meters.
        """
        check_bpy()
        import bpy

        self.ramp_height = ramp_height
        self.ramp_length = ramp_length
        self.ramp_angle = ramp_angle
        self.block_distance = block_distance
        self.ball_radius = ball_radius
        self.block_size = block_size
        self.ground_size = ground_size

        # Object references
        self._ground = None
        self._ramp = None
        self._ball = None
        self._block = None
        self._camera = None
        self._lights = []

        # Current ball type
        self._current_ball_type = None
        self._ball_start_height = ramp_height - 0.5

    def _create_material(
        self,
        name: str,
        color: str,
        metallic: float = 0.0,
        roughness: float = 0.5,
    ) -> Any:
        """Create a material with the given properties."""
        import bpy

        mat = bpy.data.materials.new(name=name)
        mat.use_nodes = True

        # Get Principled BSDF
        principled = None
        for node in mat.node_tree.nodes:
            if node.type == 'BSDF_PRINCIPLED':
                principled = node
                break

        if principled:
            # Parse color
            if color.startswith('#'):
                hex_val = color.lstrip('#')
                r = int(hex_val[0:2], 16) / 255
                g = int(hex_val[2:4], 16) / 255
                b = int(hex_val[4:6], 16) / 255
                principled.inputs['Base Color'].default_value = [r, g, b, 1.0]

            principled.inputs['Metallic'].default_value = metallic
            principled.inputs['Roughness'].default_value = roughness

        return mat

    def create_ground(self) -> Dict[str, Any]:
        """Create the ground plane (passive rigid body)."""
        import bpy
        import mathutils

        # Create plane
        bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
        ground = bpy.context.active_object
        ground.name = "Ground"
        ground.scale = (self.ground_size[0], self.ground_size[1], 1)

        # Create ground material
        mat = self._create_material("GroundMaterial", "#404040", metallic=0.0, roughness=0.8)
        ground.data.materials.append(mat)

        # Add rigid body (passive)
        bpy.ops.rigidbody.object_add()
        ground.rigid_body.type = 'PASSIVE'
        ground.rigid_body.friction = 0.5

        self._ground = ground

        return {
            "success": True,
            "name": "Ground",
            "type": "passive",
            "size": self.ground_size,
        }

    def create_ramp(self) -> Dict[str, Any]:
        """Create the ramp/slope (passive rigid body)."""
        import bpy
        import mathutils

        # Calculate ramp position based on angle
        angle_rad = math.radians(self.ramp_angle)
        ramp_thickness = 0.2

        # Position ramp so bottom is at origin
        ramp_center_x = self.ramp_length / 2 * math.cos(angle_rad)
        ramp_center_z = self.ramp_length / 2 * math.sin(angle_rad)

        # Create cube for ramp
        bpy.ops.mesh.primitive_cube_add(size=1, location=(ramp_center_x, 0, ramp_center_z))
        ramp = bpy.context.active_object
        ramp.name = "Ramp"
        ramp.scale = (self.ramp_length, 2.0, ramp_thickness)

        # Rotate ramp
        ramp.rotation_euler = (0, -angle_rad, 0)

        # Create ramp material
        mat = self._create_material(
            "RampMaterial",
            RAMP_PRESET['color'],
            metallic=RAMP_PRESET['metallic'],
            roughness=RAMP_PRESET['roughness']
        )
        ramp.data.materials.append(mat)

        # Add rigid body (passive)
        bpy.ops.rigidbody.object_add()
        ramp.rigid_body.type = 'PASSIVE'
        ramp.rigid_body.friction = RAMP_PRESET['friction']
        ramp.rigid_body.restitution = RAMP_PRESET['restitution']

        self._ramp = ramp

        return {
            "success": True,
            "name": "Ramp",
            "type": "passive",
            "height": self.ramp_height,
            "length": self.ramp_length,
            "angle": self.ramp_angle,
        }

    def create_ball(
        self,
        ball_type: str = "steel",
        radius: Optional[float] = None,
        mass: Optional[float] = None,
        start_height: Optional[float] = None,
        start_x: Optional[float] = None,
    ) -> Dict[str, Any]:
        """Create a ball with physics properties.

        Args:
            ball_type: Type of ball ('steel', 'glass', 'rubber', 'wood').
            radius: Ball radius (overrides default).
            mass: Ball mass in kg (overrides preset).
            start_height: Starting height (overrides default).
            start_x: Starting X position (auto-calculated if None).

        Returns:
            Dict with ball info.
        """
        import bpy

        if ball_type not in BALL_PRESETS:
            return {
                "success": False,
                "error": f"Unknown ball type: {ball_type}. Available: {list(BALL_PRESETS.keys())}"
            }

        preset = BALL_PRESETS[ball_type]
        ball_radius = radius or self.ball_radius
        ball_mass = mass or preset['mass']
        ball_height = start_height or self._ball_start_height

        # Calculate starting position on ramp
        angle_rad = math.radians(self.ramp_angle)
        if start_x is None:
            # Position ball on ramp surface
            start_x = (self.ramp_height - ball_height) / math.tan(angle_rad) + ball_radius

        # Create sphere
        bpy.ops.mesh.primitive_uv_sphere_add(radius=ball_radius, location=(start_x, 0, ball_height))
        ball = bpy.context.active_object
        ball.name = f"Ball_{ball_type.capitalize()}"

        # Create ball material
        mat = self._create_material(
            f"BallMaterial_{ball_type}",
            preset['color'],
            metallic=preset['metallic'],
            roughness=preset['roughness']
        )
        ball.data.materials.append(mat)

        # Add rigid body (active)
        bpy.ops.rigidbody.object_add()
        ball.rigid_body.type = 'ACTIVE'
        ball.rigid_body.mass = ball_mass
        ball.rigid_body.friction = preset['friction']
        ball.rigid_body.restitution = preset['restitution']

        self._ball = ball
        self._current_ball_type = ball_type

        return {
            "success": True,
            "name": ball.name,
            "type": "active",
            "ball_type": ball_type,
            "description": preset['description'],
            "radius": ball_radius,
            "mass": ball_mass,
            "start_position": (start_x, 0, ball_height),
        }

    def create_block(
        self,
        position: Optional[Tuple[float, float, float]] = None,
        size: Optional[Tuple[float, float, float]] = None,
        mass: Optional[float] = None,
    ) -> Dict[str, Any]:
        """Create the wooden block to be pushed.

        Args:
            position: Block position (auto-calculated if None).
            size: Block size (x, y, z) in meters.
            mass: Block mass in kg.

        Returns:
            Dict with block info.
        """
        import bpy

        block_size = size or self.block_size
        block_mass = mass or BLOCK_PRESET['mass']

        # Calculate position (at end of ramp)
        if position is None:
            block_x = self.block_distance
            block_z = block_size[2] / 2  # Half height (sitting on ground)
            position = (block_x, 0, block_z)

        # Create cube for block
        bpy.ops.mesh.primitive_cube_add(size=1, location=position)
        block = bpy.context.active_object
        block.name = "WoodBlock"
        block.scale = block_size

        # Create block material
        mat = self._create_material(
            "BlockMaterial",
            BLOCK_PRESET['color'],
            metallic=BLOCK_PRESET['metallic'],
            roughness=BLOCK_PRESET['roughness']
        )
        block.data.materials.append(mat)

        # Add rigid body (active)
        bpy.ops.rigidbody.object_add()
        block.rigid_body.type = 'ACTIVE'
        block.rigid_body.mass = block_mass
        block.rigid_body.friction = BLOCK_PRESET['friction']
        block.rigid_body.restitution = BLOCK_PRESET['restitution']

        self._block = block

        return {
            "success": True,
            "name": "WoodBlock",
            "type": "active",
            "size": block_size,
            "mass": block_mass,
            "position": position,
        }

    def setup_camera(self) -> Dict[str, Any]:
        """Position camera for optimal viewing angle."""
        import bpy
        import mathutils

        # Position camera to see ramp and block
        cam_x = 5
        cam_y = -12
        cam_z = 6

        bpy.ops.object.camera_add(location=(cam_x, cam_y, cam_z))
        camera = bpy.context.active_object
        camera.name = "MainCamera"

        # Point camera at center of scene
        direction = mathutils.Vector((cam_x - 5, 0 - cam_y, 1 - cam_z))
        rot_quat = direction.to_track_quat('-Z', 'Y')
        camera.rotation_euler = rot_quat.to_euler()

        # Set as active camera
        bpy.context.scene.camera = camera

        self._camera = camera

        return {
            "success": True,
            "name": "MainCamera",
            "location": (cam_x, cam_y, cam_z),
        }

    def setup_lighting(self) -> Dict[str, Any]:
        """Add appropriate lighting for the scene."""
        import bpy

        lights = []

        # Main sun light
        bpy.ops.object.light_add(type='SUN', location=(5, -5, 10))
        sun = bpy.context.active_object
        sun.name = "MainSun"
        sun.data.energy = 3.0
        sun.rotation_euler = (0.5, 0.3, 0.8)
        lights.append(sun)

        # Fill light
        bpy.ops.object.light_add(type='SUN', location=(-5, 5, 8))
        fill = bpy.context.active_object
        fill.name = "FillLight"
        fill.data.energy = 1.5
        fill.rotation_euler = (0.7, -0.5, -0.3)
        lights.append(fill)

        self._lights = lights

        return {
            "success": True,
            "lights": [light.name for light in lights],
        }

    def build_scene(
        self,
        ball_type: str = "steel",
        ball_start_height: Optional[float] = None,
        ball_mass: Optional[float] = None,
    ) -> Dict[str, Any]:
        """Build the complete demonstration scene.

        This creates all scene elements:
        - Ground plane
        - Ramp
        - Ball
        - Wooden block
        - Camera
        - Lighting

        Args:
            ball_type: Type of ball ('steel', 'glass', 'rubber', 'wood').
            ball_start_height: Starting height of ball on ramp.
            ball_mass: Mass of ball (overrides preset).

        Returns:
            Dict with all created objects.
        """
        import bpy

        # Clear existing objects
        bpy.ops.wm.read_homefile(use_empty=True)

        # Create rigid body world
        bpy.ops.ptcache.add()
        rbw = bpy.context.scene.rigidbody_world
        rbw.substeps_per_frame = 20  # Higher accuracy for rolling
        rbw.solver_iterations = 20

        results = {}

        # Create scene elements
        results['ground'] = self.create_ground()
        results['ramp'] = self.create_ramp()
        results['ball'] = self.create_ball(
            ball_type=ball_type,
            start_height=ball_start_height,
            mass=ball_mass,
        )
        results['block'] = self.create_block()
        results['camera'] = self.setup_camera()
        results['lighting'] = self.setup_lighting()

        return {
            "success": True,
            "scene_elements": results,
            "ball_type": ball_type,
            "message": f"Built kinetic energy demo scene with {ball_type} ball"
        }

    def run_simulation(
        self,
        frame_start: int = 1,
        frame_end: int = 250,
        bake: bool = True,
    ) -> Dict[str, Any]:
        """Run the physics simulation.

        Args:
            frame_start: Start frame.
            frame_end: End frame.
            bake: Bake simulation to keyframes.

        Returns:
            Dict with simulation result.
        """
        import bpy

        scene = bpy.context.scene

        # Set frame range
        scene.frame_start = frame_start
        scene.frame_end = frame_end

        if bake:
            # Bake the simulation
            rbw = scene.rigidbody_world
            if rbw and rbw.pointcache:
                point_cache = rbw.pointcache
                point_cache.frame_start = frame_start
                point_cache.frame_end = frame_end
                bpy.ops.ptcache.bake({"point_cache": point_cache}, bake=True)

        return {
            "success": True,
            "frame_start": frame_start,
            "frame_end": frame_end,
            "baked": bake,
            "message": f"Physics simulation {'baked' if bake else 'calculated'} for frames {frame_start}-{frame_end}"
        }

    def render_all(
        self,
        output_dir: str,
        video: bool = True,
        frames: bool = True,
        blend_file: bool = True,
        resolution: Tuple[int, int] = (1920, 1080),
        engine: str = "eevee",
    ) -> Dict[str, Any]:
        """Render all output formats.

        Args:
            output_dir: Output directory path.
            video: Render video animation.
            frames: Render individual frames.
            blend_file: Save .blend file.
            resolution: Render resolution (width, height).
            engine: Render engine ('eevee', 'cycles', 'workbench').

        Returns:
            Dict with output file paths.
        """
        import bpy

        # Create output directory
        os.makedirs(output_dir, exist_ok=True)

        results = {}
        scene = bpy.context.scene

        # Configure render settings
        engine_map = {
            'eevee': 'BLENDER_EEVEE_NEXT',
            'cycles': 'CYCLES',
            'workbench': 'BLENDER_WORKBENCH',
        }
        scene.render.engine = engine_map.get(engine.lower(), 'BLENDER_EEVEE_NEXT')
        scene.render.resolution_x = resolution[0]
        scene.render.resolution_y = resolution[1]
        scene.render.resolution_percentage = 100

        # Save .blend file
        if blend_file:
            blend_path = os.path.join(output_dir, "scene.blend")
            bpy.ops.wm.save_as_mainfile(filepath=blend_path)
            results['blend_file'] = blend_path

        # Render video
        if video:
            video_path = os.path.join(output_dir, "animation.mp4")
            scene.render.filepath = video_path
            scene.render.image_settings.file_format = 'FFMPEG'
            scene.render.ffmpeg.format = 'MPEG4'
            scene.render.ffmpeg.codec = 'H264'

            # Render animation
            bpy.ops.render.render(animation=True)
            results['video'] = video_path

        # Render frames
        if frames:
            frames_dir = os.path.join(output_dir, "frames")
            os.makedirs(frames_dir, exist_ok=True)

            # Render key frames
            key_frames = [1, 50, 100, 150, 200, 250]
            frame_files = []

            for frame in key_frames:
                if frame <= scene.frame_end:
                    scene.frame_set(frame)
                    frame_path = os.path.join(frames_dir, f"frame_{frame:04d}.png")
                    scene.render.filepath = frame_path
                    scene.render.image_settings.file_format = 'PNG'
                    bpy.ops.render.render(write_still=True)
                    frame_files.append(frame_path)

            results['frames'] = frame_files

        return {
            "success": True,
            "output_dir": output_dir,
            "outputs": results,
            "message": f"Rendered to {output_dir}"
        }

    def get_block_final_position(self) -> Optional[float]:
        """Get the final X position of the block after simulation.

        This is useful for measuring how far the block was pushed.

        Returns:
            Final X position of the block, or None if not simulated.
        """
        import bpy

        if not self._block:
            return None

        # Go to last frame
        scene = bpy.context.scene
        scene.frame_set(scene.frame_end)

        return self._block.location.x

    def get_block_push_distance(self) -> Optional[float]:
        """Get how far the block was pushed from its initial position.

        Returns:
            Distance in meters, or None if not simulated.
        """
        import bpy

        if not self._block:
            return None

        # Initial position was self.block_distance
        initial_x = self.block_distance
        final_x = self.get_block_final_position()

        if final_x is None:
            return None

        return final_x - initial_x


# Convenience function for quick demo
def create_demo(
    ball_type: str = "steel",
    output_dir: str = "./output",
    ramp_height: float = 4.0,
    ball_start_height: Optional[float] = None,
) -> Dict[str, Any]:
    """Quick demo creation function.

    Creates a complete kinetic energy demonstration with a single call.

    Args:
        ball_type: Type of ball ('steel', 'glass', 'rubber', 'wood').
        output_dir: Output directory for rendered files.
        ramp_height: Height of the ramp.
        ball_start_height: Starting height of ball (defaults to ramp_height - 0.5).

    Returns:
        Dict with demo results.
    """
    demo = KineticEnergyDemo(ramp_height=ramp_height)

    # Build scene
    result = demo.build_scene(
        ball_type=ball_type,
        ball_start_height=ball_start_height or (ramp_height - 0.5),
    )

    if not result['success']:
        return result

    # Run simulation
    result = demo.run_simulation(frame_end=250)

    if not result['success']:
        return result

    # Render outputs
    output_path = os.path.join(output_dir, ball_type)
    result = demo.render_all(
        output_dir=output_path,
        video=True,
        frames=True,
        blend_file=True,
    )

    # Add push distance to results
    push_distance = demo.get_block_push_distance()
    result['push_distance'] = push_distance
    result['push_distance_cm'] = push_distance * 100 if push_distance else None

    return result
