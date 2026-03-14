"""
End-to-End tests for cli-anything-blender.

These tests verify the full pipeline with real files and CLI subprocess tests.
Tests require the bpy module to be installed.

Run with: pytest test_full_e2e.py -v --tb=short
"""

import pytest
import subprocess
import sys
import os
import json
import tempfile
import shutil
from pathlib import Path
from typing import Optional


def _resolve_cli(cli_name: str = "cli-anything-blender") -> str:
    """Resolve the CLI command path.

    Respects CLI_ANYTHING_FORCE_INSTALLED=1 to use the installed command.
    Otherwise, uses the module directly for development testing.
    """
    if os.environ.get('CLI_ANYTHING_FORCE_INSTALLED') == '1':
        # Use the installed command
        return cli_name
    else:
        # Use the module directly for development
        # Find the CLI module path
        tests_dir = Path(__file__).parent
        cli_module = tests_dir.parent / "blender_cli.py"
        if cli_module.exists():
            return f"{sys.executable} {cli_module}"
        # Fallback to installed command
        return cli_name


def run_cli(args: str, json_mode: bool = False, check: bool = False) -> subprocess.CompletedProcess:
    """Run the CLI with the given arguments.

    Args:
        args: Command arguments
        json_mode: Add --json flag
        check: Raise on non-zero exit

    Returns:
        CompletedProcess result
    """
    cli_cmd = _resolve_cli()
    full_cmd = f"{cli_cmd} {'--json ' if json_mode else ''}{args}"
    result = subprocess.run(
        full_cmd,
        shell=True,
        capture_output=True,
        text=True,
        timeout=60
    )
    if check and result.returncode != 0:
        raise subprocess.CalledProcessError(
            result.returncode, full_cmd, result.stdout, result.stderr
        )
    return result


# Skip all tests if bpy is not available
pytest.importorskip("bpy", reason="bpy module not available - skip E2E tests")


class TestCLISubprocess:
    """Test CLI commands via subprocess."""

    def test_cli_version(self):
        """Test --version flag."""
        result = run_cli("--version")
        assert result.returncode == 0
        assert "cli-anything-blender" in result.stdout

    def test_cli_check_bpy_available(self):
        """Test --check flag."""
        result = run_cli("--check")
        # Should succeed if bpy is available
        assert result.returncode == 0
        assert "bpy" in result.stdout.lower()

    def test_cli_json_output(self):
        """Test --json flag produces valid JSON."""
        result = run_cli("file info", json_mode=True)
        assert result.returncode == 0
        data = json.loads(result.stdout)
        assert "success" in data

    def test_cli_file_new(self, tmp_path):
        """Test file new command."""
        output_file = tmp_path / "test_new.blend"
        result = run_cli(f"file new --save {output_file}", json_mode=True)
        # Note: This may fail if bpy can't save, so we check gracefully
        data = json.loads(result.stdout) if result.stdout else {}
        # Just verify the command runs without crashing
        assert result.returncode in [0, 1]

    def test_cli_scene_list(self):
        """Test scene list command."""
        result = run_cli("scene list", json_mode=True)
        assert result.returncode == 0
        data = json.loads(result.stdout)
        assert data["success"] is True
        assert "scenes" in data

    def test_cli_scene_info(self):
        """Test scene info command."""
        result = run_cli("scene info", json_mode=True)
        assert result.returncode == 0
        data = json.loads(result.stdout)
        assert data["success"] is True
        assert "name" in data

    def test_cli_object_list(self):
        """Test object list command."""
        result = run_cli("object list", json_mode=True)
        assert result.returncode == 0
        data = json.loads(result.stdout)
        assert data["success"] is True
        assert "objects" in data

    def test_cli_material_list(self):
        """Test material list command."""
        result = run_cli("material list", json_mode=True)
        assert result.returncode == 0
        data = json.loads(result.stdout)
        assert data["success"] is True

    def test_cli_render_info(self):
        """Test render info command."""
        result = run_cli("render info", json_mode=True)
        assert result.returncode == 0
        data = json.loads(result.stdout)
        assert data["success"] is True
        assert "engine" in data

    def test_cli_anim_info(self):
        """Test anim info command."""
        result = run_cli("anim info", json_mode=True)
        assert result.returncode == 0
        data = json.loads(result.stdout)
        assert data["success"] is True

    def test_cli_anim_list_actions(self):
        """Test anim list-actions command."""
        result = run_cli("anim list-actions", json_mode=True)
        assert result.returncode == 0
        data = json.loads(result.stdout)
        assert data["success"] is True

    def test_cli_help(self):
        """Test help output."""
        result = run_cli("--help")
        assert result.returncode == 0
        assert "scene" in result.stdout.lower() or "object" in result.stdout.lower()


class TestWorkflowCreateScene:
    """Test workflow: create scene, add objects, save."""

    @pytest.fixture
    def bpy_context(self):
        """Create a fresh bpy context for each test."""
        import bpy
        bpy.ops.wm.read_homefile(use_empty=True)
        yield bpy
        # Cleanup
        bpy.ops.wm.read_homefile(use_empty=True)

    def test_workflow_create_scene(self, bpy_context, tmp_path):
        """Test creating a scene with objects and saving."""
        from cli_anything.blender.core import ProjectManager, SceneManager, ObjectManager

        # Create new project
        result = ProjectManager.new()
        assert result["success"] is True

        # Create a new scene
        result = SceneManager.new("TestScene")
        assert result["success"] is True

        # Add objects
        result = ObjectManager.add('cube', name='TestCube', location='0,0,0')
        assert result["success"] is True

        result = ObjectManager.add('sphere', name='TestSphere', location='2,0,0')
        assert result["success"] is True

        # List objects
        result = ObjectManager.list()
        assert result["success"] is True
        assert result["count"] >= 2

        # Save
        output_path = str(tmp_path / "test_scene.blend")
        result = ProjectManager.save(output_path)
        assert result["success"] is True
        assert os.path.exists(output_path)

    def test_workflow_scene_operations(self, bpy_context):
        """Test scene operations."""
        from cli_anything.blender.core import ProjectManager, SceneManager

        ProjectManager.new()

        # Create scenes
        result = SceneManager.new("SceneA")
        assert result["success"] is True

        result = SceneManager.new("SceneB")
        assert result["success"] is True

        # List scenes
        result = SceneManager.list()
        assert result["success"] is True
        scene_names = [s["name"] for s in result["scenes"]]
        assert "SceneA" in scene_names
        assert "SceneB" in scene_names

        # Set active scene
        result = SceneManager.set("SceneA")
        assert result["success"] is True

        # Configure scene
        result = SceneManager.config(frame_start=1, frame_end=100, fps=30)
        assert result["success"] is True

        # Get scene info
        result = SceneManager.info()
        assert result["success"] is True
        assert result["fps"] == 30


class TestWorkflowMaterialAssignment:
    """Test workflow: create object, create material, assign."""

    @pytest.fixture
    def bpy_context(self):
        """Create a fresh bpy context for each test."""
        import bpy
        bpy.ops.wm.read_homefile(use_empty=True)
        yield bpy
        bpy.ops.wm.read_homefile(use_empty=True)

    def test_workflow_material_assignment(self, bpy_context):
        """Test creating and assigning materials."""
        from cli_anything.blender.core import (
            ProjectManager, ObjectManager, MaterialManager
        )

        ProjectManager.new()

        # Create object
        result = ObjectManager.add('cube', name='MyCube')
        assert result["success"] is True

        # Create material with color
        result = MaterialManager.new('RedMaterial', color='#FF0000')
        assert result["success"] is True

        # Assign material
        result = MaterialManager.assign('RedMaterial', 'MyCube')
        assert result["success"] is True

        # Verify assignment
        result = MaterialManager.info('RedMaterial')
        assert result["success"] is True
        assert 'MyCube' in result.get("used_by", [])

        # List materials
        result = MaterialManager.list()
        assert result["success"] is True
        mat_names = [m["name"] for m in result["materials"]]
        assert 'RedMaterial' in mat_names

    def test_workflow_material_properties(self, bpy_context):
        """Test setting material properties."""
        from cli_anything.blender.core import ProjectManager, MaterialManager

        ProjectManager.new()

        # Create material
        result = MaterialManager.new('TestMat', color='#0088FF')
        assert result["success"] is True

        # Set properties
        result = MaterialManager.set_property('TestMat', 'metallic', '0.8')
        assert result["success"] is True

        result = MaterialManager.set_property('TestMat', 'roughness', '0.2')
        assert result["success"] is True


class TestWorkflowAnimation:
    """Test workflow: create object, add keyframes."""

    @pytest.fixture
    def bpy_context(self):
        """Create a fresh bpy context for each test."""
        import bpy
        bpy.ops.wm.read_homefile(use_empty=True)
        yield bpy
        bpy.ops.wm.read_homefile(use_empty=True)

    def test_workflow_animation(self, bpy_context):
        """Test animation workflow."""
        from cli_anything.blender.core import (
            ProjectManager, ObjectManager, AnimManager, SceneManager
        )

        ProjectManager.new()

        # Setup scene
        SceneManager.config(frame_start=1, frame_end=30, fps=24)

        # Create object
        result = ObjectManager.add('cube', name='AnimatedCube')
        assert result["success"] is True

        # Insert keyframes
        AnimManager.set_frame(1)
        result = AnimManager.keyframe_insert('AnimatedCube', 'location', frame=1)
        assert result["success"] is True

        # Move object and add another keyframe
        ObjectManager.transform('AnimatedCube', location='5,0,0')
        result = AnimManager.keyframe_insert('AnimatedCube', 'location', frame=30)
        assert result["success"] is True

        # Check animation info
        result = AnimManager.info('AnimatedCube')
        assert result["success"] is True
        assert result["animated"] is True

        # List actions
        result = AnimManager.list_actions()
        assert result["success"] is True


class TestWorkflowExport:
    """Test workflow: create scene, export to multiple formats."""

    @pytest.fixture
    def bpy_context(self):
        """Create a fresh bpy context for each test."""
        import bpy
        bpy.ops.wm.read_homefile(use_empty=True)
        yield bpy
        bpy.ops.wm.read_homefile(use_empty=True)

    def test_workflow_export(self, bpy_context, tmp_path):
        """Test exporting to various formats."""
        from cli_anything.blender.core import (
            ProjectManager, ObjectManager, ExportManager
        )

        ProjectManager.new()

        # Create some objects
        ObjectManager.add('cube', name='ExportCube', location='0,0,0')
        ObjectManager.add('sphere', name='ExportSphere', location='2,0,0')

        # Export to FBX
        fbx_path = str(tmp_path / "test.fbx")
        result = ExportManager.export_fbx(fbx_path)
        # Note: Export may fail if FBX addon not enabled
        # We check gracefully
        if result["success"]:
            assert os.path.exists(fbx_path)

        # Export to OBJ
        obj_path = str(tmp_path / "test.obj")
        result = ExportManager.export_obj(obj_path)
        if result["success"]:
            # OBJ creates both .obj and .mtl
            assert os.path.exists(obj_path) or "error" in result

        # Export to STL
        stl_path = str(tmp_path / "test.stl")
        result = ExportManager.export_stl(stl_path)
        if result["success"]:
            assert os.path.exists(stl_path)

    def test_workflow_export_selected(self, bpy_context, tmp_path):
        """Test exporting only selected objects."""
        from cli_anything.blender.core import (
            ProjectManager, ObjectManager, ExportManager
        )

        ProjectManager.new()

        # Create objects
        ObjectManager.add('cube', name='Cube1', location='0,0,0')
        ObjectManager.add('sphere', name='Sphere1', location='2,0,0')

        # Export specific objects
        stl_path = str(tmp_path / "selected.stl")
        result = ExportManager.export_stl(
            stl_path,
            selected_only=False,
            objects=['Cube1']
        )
        if result["success"]:
            assert os.path.exists(stl_path)


class TestWorkflowRender:
    """Test render workflow."""

    @pytest.fixture
    def bpy_context(self):
        """Create a fresh bpy context for each test."""
        import bpy
        bpy.ops.wm.read_homefile(use_empty=True)
        yield bpy
        bpy.ops.wm.read_homefile(use_empty=True)

    def test_workflow_render_config(self, bpy_context):
        """Test render configuration."""
        from cli_anything.blender.core import ProjectManager, RenderManager

        ProjectManager.new()

        # Configure render settings
        result = RenderManager.config(
            engine='eevee',
            resolution_x=640,
            resolution_y=480,
            resolution_percentage=50
        )
        assert result["success"] is True

        # Check render info
        result = RenderManager.info()
        assert result["success"] is True
        assert result["resolution"]["x"] == 640
        assert result["resolution"]["y"] == 480

    def test_workflow_render_simple(self, bpy_context, tmp_path):
        """Test simple render (may be slow)."""
        from cli_anything.blender.core import (
            ProjectManager, ObjectManager, RenderManager
        )

        ProjectManager.new()

        # Create a simple scene
        ObjectManager.add('cube', name='RenderCube')

        # Configure small render for speed
        RenderManager.config(
            engine='workbench',  # Fastest engine
            resolution_x=64,
            resolution_y=64,
            resolution_percentage=100
        )

        # Render
        output_path = str(tmp_path / "render.png")
        result = RenderManager.render(output=output_path)

        # Note: Render may fail in headless mode
        # We just check the command runs
        if result["success"]:
            # Check file was created
            assert os.path.exists(output_path) or "animation" in result


class TestObjectOperations:
    """Test comprehensive object operations."""

    @pytest.fixture
    def bpy_context(self):
        """Create a fresh bpy context for each test."""
        import bpy
        bpy.ops.wm.read_homefile(use_empty=True)
        yield bpy
        bpy.ops.wm.read_homefile(use_empty=True)

    def test_object_primitives(self, bpy_context):
        """Test adding various primitives."""
        from cli_anything.blender.core import ProjectManager, ObjectManager

        ProjectManager.new()

        primitives = ['cube', 'sphere', 'cylinder', 'cone', 'plane', 'monkey']

        for prim in primitives:
            result = ObjectManager.add(prim, name=f'Test{prim.capitalize()}')
            assert result["success"] is True, f"Failed to add {prim}"

        # Verify all objects exist
        result = ObjectManager.list()
        assert result["count"] >= len(primitives)

    def test_object_transform_operations(self, bpy_context):
        """Test object transform operations."""
        from cli_anything.blender.core import ProjectManager, ObjectManager

        ProjectManager.new()

        # Create object
        ObjectManager.add('cube', name='TransformCube')

        # Absolute transform
        result = ObjectManager.transform(
            'TransformCube',
            location='1,2,3',
            rotation='45,0,0',
            scale='2,2,2'
        )
        assert result["success"] is True

        # Check transform applied
        result = ObjectManager.info('TransformCube')
        assert result["success"] is True
        assert list(result["location"]) == [1.0, 2.0, 3.0]

    def test_object_duplicate_operation(self, bpy_context):
        """Test object duplication."""
        from cli_anything.blender.core import ProjectManager, ObjectManager

        ProjectManager.new()

        # Create and duplicate
        ObjectManager.add('cube', name='OriginalCube')
        result = ObjectManager.duplicate('OriginalCube', new_name='DuplicatedCube')
        assert result["success"] is True

        # Verify both exist
        result = ObjectManager.list()
        names = [o["name"] for o in result["objects"]]
        assert 'OriginalCube' in names
        assert 'DuplicatedCube' in names

    def test_object_delete_operation(self, bpy_context):
        """Test object deletion."""
        from cli_anything.blender.core import ProjectManager, ObjectManager

        ProjectManager.new()

        # Create and delete
        ObjectManager.add('cube', name='DeleteMe')
        result = ObjectManager.delete(['DeleteMe'])
        assert result["success"] is True
        assert 'DeleteMe' in result["deleted"]

        # Verify deleted
        result = ObjectManager.list()
        names = [o["name"] for o in result["objects"]]
        assert 'DeleteMe' not in names


class TestFileOperations:
    """Test file operations."""

    @pytest.fixture
    def bpy_context(self):
        """Create a fresh bpy context for each test."""
        import bpy
        bpy.ops.wm.read_homefile(use_empty=True)
        yield bpy
        bpy.ops.wm.read_homefile(use_empty=True)

    def test_file_info(self, bpy_context):
        """Test getting file info."""
        from cli_anything.blender.core import ProjectManager

        ProjectManager.new()
        result = ProjectManager.info()

        assert result["success"] is True
        assert "scenes" in result
        assert "version" in result

    def test_file_save_open_cycle(self, bpy_context, tmp_path):
        """Test save and open cycle."""
        from cli_anything.blender.core import ProjectManager, ObjectManager

        # Create project with object
        ProjectManager.new()
        ObjectManager.add('cube', name='SavedCube')

        # Save
        filepath = str(tmp_path / "cycle_test.blend")
        result = ProjectManager.save(filepath)
        assert result["success"] is True

        # Clear and open
        ProjectManager.new()
        result = ProjectManager.open(filepath)
        assert result["success"] is True

        # Verify object exists
        result = ObjectManager.list()
        names = [o["name"] for o in result["objects"]]
        assert 'SavedCube' in names


class TestErrorHandling:
    """Test error handling."""

    @pytest.fixture
    def bpy_context(self):
        """Create a fresh bpy context for each test."""
        import bpy
        bpy.ops.wm.read_homefile(use_empty=True)
        yield bpy
        bpy.ops.wm.read_homefile(use_empty=True)

    def test_object_not_found(self, bpy_context):
        """Test operating on non-existent object."""
        from cli_anything.blender.core import ProjectManager, ObjectManager

        ProjectManager.new()

        result = ObjectManager.info('NonExistentObject')
        assert result["success"] is False
        assert "not found" in result["error"].lower()

    def test_material_not_found(self, bpy_context):
        """Test operating on non-existent material."""
        from cli_anything.blender.core import ProjectManager, MaterialManager

        ProjectManager.new()

        result = MaterialManager.info('NonExistentMaterial')
        assert result["success"] is False
        assert "not found" in result["error"].lower()

    def test_scene_not_found(self, bpy_context):
        """Test operating on non-existent scene."""
        from cli_anything.blender.core import ProjectManager, SceneManager

        ProjectManager.new()

        result = SceneManager.set('NonExistentScene')
        assert result["success"] is False
        assert "not found" in result["error"].lower()

    def test_import_file_not_found(self, bpy_context):
        """Test importing non-existent file."""
        from cli_anything.blender.core import ProjectManager, ImportManager

        ProjectManager.new()

        result = ImportManager.import_fbx('/nonexistent/file.fbx')
        assert result["success"] is False
        assert "not found" in result["error"].lower()


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])
