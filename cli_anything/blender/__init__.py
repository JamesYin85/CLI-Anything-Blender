"""
cli-anything-blender - CLI harness for Blender.

Provides programmatic control over Blender via the bpy Python module.
"""

__version__ = "0.1.0"
__author__ = "CLI-Anything"

# Check for bpy availability
try:
    import bpy
    BPY_AVAILABLE = True
except ImportError:
    BPY_AVAILABLE = False


def check_bpy():
    """Check if bpy module is available."""
    if not BPY_AVAILABLE:
        raise RuntimeError(
            "bpy module not available. Install it via:\n"
            "  pip install bpy\n"
            "Or build from Blender source: make bpy"
        )
    return True
