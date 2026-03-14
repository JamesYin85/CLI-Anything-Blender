"""
Physics module - Rigid body physics simulation.

Handles physics world creation, rigid body setup, and simulation.
"""

from typing import Dict, Any, Optional
import math

from cli_anything.blender import check_bpy


class PhysicsManager:
    """Manages Blender rigid body physics simulations."""

    @staticmethod
    def create_world(
        substeps_per_frame: int = 10,
        solver_iterations: int = 10,
        use_split_impulse: bool = True,
    ) -> Dict[str, Any]:
        """Create or get the rigid body world in the current scene.

        Args:
            substeps_per_frame: Physics substeps per frame (higher = more accurate).
            solver_iterations: Constraint solver iterations.
            use_split_impulse: Enable split impulse for better collision handling.

        Returns:
            Dict with result.
        """
        check_bpy()
        import bpy

        scene = bpy.context.scene

        try:
            # Check if rigid body world already exists
            if not scene.rigidbody_world:
                bpy.ops.ptcache.add()

            rbw = scene.rigidbody_world

            # Configure world settings
            rbw.substeps_per_frame = substeps_per_frame
            rbw.solver_iterations = solver_iterations
            rbw.use_split_impulse = use_split_impulse

            return {
                "success": True,
                "message": "Rigid body world created/configured",
                "substeps_per_frame": substeps_per_frame,
                "solver_iterations": solver_iterations,
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    @staticmethod
    def add_rigid_body(
        object_name: str,
        body_type: str = "ACTIVE",
        mass: Optional[float] = None,
        friction: Optional[float] = None,
        restitution: Optional[float] = None,
        use_margin: bool = True,
        collision_margin: float = 0.04,
        linear_damping: Optional[float] = None,
        angular_damping: Optional[float] = None,
    ) -> Dict[str, Any]:
        """Add rigid body physics to an object.

        Args:
            object_name: Name of the object.
            body_type: 'ACTIVE' (affected by physics) or 'PASSIVE' (static collider).
            mass: Mass in kilograms.
            friction: Friction coefficient (0-1).
            restitution: Bounciness/elasticity (0-1).
            use_margin: Use collision margin for better performance.
            collision_margin: Collision margin size.
            linear_damping: Linear velocity damping.
            angular_damping: Angular velocity damping.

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
            # Select the object
            bpy.ops.object.select_all(action='DESELECT')
            obj.select_set(True)
            bpy.context.view_layer.objects.active = obj

            # Add rigid body modifier
            if not obj.rigid_body:
                bpy.ops.rigidbody.object_add()

            rb = obj.rigid_body

            # Set body type
            rb.type = body_type.upper()

            # Set properties
            if mass is not None:
                rb.mass = mass

            if friction is not None:
                rb.friction = friction

            if restitution is not None:
                rb.restitution = restitution

            if linear_damping is not None:
                rb.linear_damping = linear_damping

            if angular_damping is not None:
                rb.angular_damping = angular_damping

            # Collision settings
            rb.use_margin = use_margin
            if use_margin:
                rb.collision_margin = collision_margin

            return {
                "success": True,
                "object": object_name,
                "body_type": body_type,
                "mass": mass,
                "friction": friction,
                "restitution": restitution,
                "message": f"Added rigid body to {object_name} ({body_type})"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    @staticmethod
    def remove_rigid_body(object_name: str) -> Dict[str, Any]:
        """Remove rigid body physics from an object.

        Args:
            object_name: Name of the object.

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
            if obj.rigid_body:
                # Select the object
                bpy.ops.object.select_all(action='DESELECT')
                obj.select_set(True)
                bpy.context.view_layer.objects.active = obj
                bpy.ops.rigidbody.object_remove()

            return {
                "success": True,
                "message": f"Removed rigid body from {object_name}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    @staticmethod
    def set_property(
        object_name: str,
        property_name: str,
        value: float,
    ) -> Dict[str, Any]:
        """Set a rigid body property.

        Args:
            object_name: Name of the object.
            property_name: Property to set (mass, friction, restitution, etc.).
            value: Property value.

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

        if not obj.rigid_body:
            return {
                "success": False,
                "error": f"Object {object_name} does not have rigid body physics"
            }

        # Map property names to rigid_body attributes
        prop_map = {
            'mass': 'mass',
            'friction': 'friction',
            'restitution': 'restitution',
            'bounciness': 'restitution',
            'elasticity': 'restitution',
            'linear_damping': 'linear_damping',
            'angular_damping': 'angular_damping',
            'collision_margin': 'collision_margin',
            'use_margin': 'use_margin',
            'use_deactivation': 'use_deactivation',
            'start_deactivated': 'use_deactivation',
        }

        try:
            attr_name = prop_map.get(property_name.lower(), property_name)

            if not hasattr(obj.rigid_body, attr_name):
                return {
                    "success": False,
                    "error": f"Unknown property: {property_name}. Available: {list(prop_map.keys())}"
                }

            setattr(obj.rigid_body, attr_name, value)

            return {
                "success": True,
                "object": object_name,
                "property": attr_name,
                "value": value,
                "message": f"Set {attr_name} = {value} on {object_name}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    @staticmethod
    def simulate(
        frame_start: int = 1,
        frame_end: int = 250,
        bake: bool = True,
    ) -> Dict[str, Any]:
        """Run physics simulation for the current scene.

        Args:
            frame_start: Start frame.
            frame_end: End frame.
            bake: Bake simulation to keyframes (required for rendering).

        Returns:
            Dict with result.
        """
        check_bpy()
        import bpy

        scene = bpy.context.scene

        if not scene.rigidbody_world:
            return {
                "success": False,
                "error": "No rigid body world in scene. Create one first with create_world()."
            }

        try:
            # Set frame range
            scene.frame_start = frame_start
            scene.frame_end = frame_end

            if bake:
                # Bake the simulation
                # Point to the rigid body world's point cache
                rbw = scene.rigidbody_world
                point_cache = rbw.pointcache

                # Set cache settings
                point_cache.frame_start = frame_start
                point_cache.frame_end = frame_end

                # Bake
                bpy.ops.ptcache.bake({"point_cache": point_cache}, bake=True)

            return {
                "success": True,
                "frame_start": frame_start,
                "frame_end": frame_end,
                "baked": bake,
                "message": f"Physics simulation {'baked' if bake else 'calculated'} for frames {frame_start}-{frame_end}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    @staticmethod
    def info(object_name: Optional[str] = None) -> Dict[str, Any]:
        """Get physics information.

        Args:
            object_name: Object name. If None, returns scene physics info.

        Returns:
            Dict with physics info.
        """
        check_bpy()
        import bpy

        scene = bpy.context.scene

        if object_name is None:
            # Return scene-level physics info
            rbw = scene.rigidbody_world

            if not rbw:
                return {
                    "success": True,
                    "has_physics": False,
                    "message": "No rigid body world in scene"
                }

            # Count rigid body objects
            active_count = 0
            passive_count = 0
            for obj in bpy.data.objects:
                if obj.rigid_body:
                    if obj.rigid_body.type == 'ACTIVE':
                        active_count += 1
                    else:
                        passive_count += 1

            return {
                "success": True,
                "has_physics": True,
                "substeps_per_frame": rbw.substeps_per_frame,
                "solver_iterations": rbw.solver_iterations,
                "active_objects": active_count,
                "passive_objects": passive_count,
                "total_objects": active_count + passive_count,
            }

        # Return object-level physics info
        obj = bpy.data.objects.get(object_name)
        if not obj:
            return {
                "success": False,
                "error": f"Object not found: {object_name}"
            }

        if not obj.rigid_body:
            return {
                "success": True,
                "object": object_name,
                "has_physics": False,
            }

        rb = obj.rigid_body
        return {
            "success": True,
            "object": object_name,
            "has_physics": True,
            "body_type": rb.type,
            "mass": rb.mass,
            "friction": rb.friction,
            "restitution": rb.restitution,
            "linear_damping": rb.linear_damping,
            "angular_damping": rb.angular_damping,
            "use_margin": rb.use_margin,
            "collision_margin": rb.collision_margin,
        }

    @staticmethod
    def clear_cache() -> Dict[str, Any]:
        """Clear physics simulation cache.

        Returns:
            Dict with result.
        """
        check_bpy()
        import bpy

        scene = bpy.context.scene

        if not scene.rigidbody_world:
            return {
                "success": True,
                "message": "No rigid body world to clear"
            }

        try:
            point_cache = scene.rigidbody_world.pointcache
            bpy.ops.ptcache.free_bake({"point_cache": point_cache})

            return {
                "success": True,
                "message": "Physics cache cleared"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
