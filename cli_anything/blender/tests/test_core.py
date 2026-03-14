"""
Unit tests for cli-anything-blender core modules.

These tests use synthetic data and mock bpy to avoid external dependencies.
"""

import pytest
import sys
import json
from unittest.mock import MagicMock, patch, PropertyMock
from typing import Dict, Any, List, Optional


# ============================================================================
# Tests for output utilities (no bpy required)
# ============================================================================

class TestOutputUtilities:
    """Tests for output utility functions."""

    def test_output_result_success_text(self):
        """Test output_result with success in text mode."""
        from cli_anything.blender.utils.output import output_result

        result = {"success": True, "message": "Operation completed"}
        exit_code = output_result(result, json_mode=False)

        assert exit_code == 0

    def test_output_result_error_text(self, capsys):
        """Test output_result with error in text mode."""
        from cli_anything.blender.utils.output import output_result

        result = {"success": False, "error": "Something went wrong"}
        exit_code = output_result(result, json_mode=False)

        assert exit_code == 1
        captured = capsys.readouterr()
        assert "Error:" in captured.err

    def test_output_result_json_mode(self, capsys):
        """Test output_result in JSON mode."""
        from cli_anything.blender.utils.output import output_result

        result = {"success": True, "data": {"key": "value"}}
        exit_code = output_result(result, json_mode=True)

        assert exit_code == 0
        captured = capsys.readouterr()
        output = json.loads(captured.out)
        assert output["success"] is True
        assert output["data"]["key"] == "value"

    def test_parse_list_comma_separated(self):
        """Test parse_list with comma-separated values."""
        from cli_anything.blender.utils.output import parse_list

        result = parse_list("a, b, c")
        assert result == ["a", "b", "c"]

    def test_parse_list_empty(self):
        """Test parse_list with empty value."""
        from cli_anything.blender.utils.output import parse_list

        result = parse_list("")
        assert result == []

    def test_parse_list_custom_separator(self):
        """Test parse_list with custom separator."""
        from cli_anything.blender.utils.output import parse_list

        result = parse_list("a;b;c", separator=";")
        assert result == ["a", "b", "c"]


# ============================================================================
# Tests for parse_vector utility (no bpy required)
# ============================================================================

class TestParseVector:
    """Tests for vector parsing utilities."""

    def test_parse_vector_comma(self):
        """Test parsing comma-separated vector."""
        from cli_anything.blender.core.object import parse_vector

        result = parse_vector("1,2,3")
        assert result == (1.0, 2.0, 3.0)

    def test_parse_vector_space(self):
        """Test parsing space-separated vector."""
        from cli_anything.blender.core.object import parse_vector

        result = parse_vector("1 2 3")
        assert result == (1.0, 2.0, 3.0)

    def test_parse_vector_single(self):
        """Test parsing single value."""
        from cli_anything.blender.core.object import parse_vector

        result = parse_vector("2.5")
        assert result == (2.5, 2.5, 2.5)

    def test_parse_rotation(self):
        """Test parsing rotation (degrees to radians)."""
        from cli_anything.blender.core.object import parse_rotation
        import math

        result = parse_rotation("90,0,0")
        assert math.isclose(result[0], math.pi / 2, rel_tol=1e-5)
        assert result[1] == 0.0
        assert result[2] == 0.0


# ============================================================================
# Tests for color parsing (no bpy required)
# ============================================================================

class TestColorParsing:
    """Tests for color parsing in MaterialManager."""

    def test_parse_color_hex_6char(self):
        """Test parsing 6-character hex color."""
        from cli_anything.blender.core.material import MaterialManager

        result = MaterialManager._parse_color("#FF0000")
        assert len(result) == 4
        assert result[0] == 1.0  # Red
        assert result[1] == 0.0  # Green
        assert result[2] == 0.0  # Blue
        assert result[3] == 1.0  # Alpha

    def test_parse_color_hex_8char(self):
        """Test parsing 8-character hex color with alpha."""
        from cli_anything.blender.core.material import MaterialManager

        result = MaterialManager._parse_color("#FF000080")
        assert result[3] == 0x80 / 255  # Alpha

    def test_parse_color_rgb(self):
        """Test parsing RGB values."""
        from cli_anything.blender.core.material import MaterialManager

        result = MaterialManager._parse_color("1,0.5,0")
        assert result[0] == 1.0
        assert result[1] == 0.5
        assert result[2] == 0.0
        assert result[3] == 1.0  # Default alpha

    def test_parse_color_rgba(self):
        """Test parsing RGBA values."""
        from cli_anything.blender.core.material import MaterialManager

        result = MaterialManager._parse_color("1,0.5,0,0.75")
        assert result[3] == 0.75

    def test_parse_color_normalized(self):
        """Test parsing values > 1 get normalized."""
        from cli_anything.blender.core.material import MaterialManager

        result = MaterialManager._parse_color("255,128,0")
        assert result[0] == 1.0
        assert result[1] == 128 / 255


# ============================================================================
# Tests for RenderManager.ENGINES mapping (no bpy required)
# ============================================================================

class TestRenderEngineMapping:
    """Tests for render engine mapping."""

    def test_engine_mapping_exists(self):
        """Test that engine mapping exists."""
        from cli_anything.blender.core.render import RenderManager

        assert hasattr(RenderManager, 'ENGINES')
        assert 'eevee' in RenderManager.ENGINES
        assert 'cycles' in RenderManager.ENGINES
        assert 'workbench' in RenderManager.ENGINES

    def test_engine_mapping_values(self):
        """Test engine mapping values."""
        from cli_anything.blender.core.render import RenderManager

        assert RenderManager.ENGINES['eevee'] == 'BLENDER_EEVEE_NEXT'
        assert RenderManager.ENGINES['cycles'] == 'CYCLES'
        assert RenderManager.ENGINES['workbench'] == 'BLENDER_WORKBENCH'


# ============================================================================
# Tests for primitive mapping (no bpy required)
# ============================================================================

class TestPrimitiveMapping:
    """Tests for primitive type mapping."""

    def test_primitives_exist(self):
        """Test that primitive mapping exists."""
        from cli_anything.blender.core.object import PRIMITIVES

        assert 'cube' in PRIMITIVES
        assert 'sphere' in PRIMITIVES
        assert 'cylinder' in PRIMITIVES
        assert 'plane' in PRIMITIVES
        assert 'camera' in PRIMITIVES
        assert 'light' in PRIMITIVES

    def test_primitive_format(self):
        """Test primitive format is (module, operator)."""
        from cli_anything.blender.core.object import PRIMITIVES

        for name, value in PRIMITIVES.items():
            assert isinstance(value, tuple)
            assert len(value) == 2
            assert isinstance(value[0], str)
            assert isinstance(value[1], str)


# ============================================================================
# Tests for module imports (no bpy required)
# ============================================================================

class TestModuleImports:
    """Tests that modules can be imported."""

    def test_import_core_package(self):
        """Test importing core package."""
        from cli_anything.blender.core import (
            ProjectManager, SceneManager, ObjectManager,
            MaterialManager, RenderManager, AnimManager,
            ExportManager, ImportManager
        )

        assert ProjectManager is not None
        assert SceneManager is not None
        assert ObjectManager is not None
        assert MaterialManager is not None
        assert RenderManager is not None
        assert AnimManager is not None
        assert ExportManager is not None
        assert ImportManager is not None

    def test_import_utils_package(self):
        """Test importing utils package."""
        from cli_anything.blender.utils import output_result, parse_list

        assert output_result is not None
        assert parse_list is not None

    def test_import_main_package(self):
        """Test importing main package."""
        from cli_anything.blender import __version__, check_bpy, BPY_AVAILABLE

        assert __version__ == "0.1.0"
        assert callable(check_bpy)
        assert isinstance(BPY_AVAILABLE, bool)


# ============================================================================
# Tests for check_bpy function (no bpy import required)
# ============================================================================

class TestCheckBpy:
    """Tests for check_bpy function."""

    def test_check_bpy_when_available(self):
        """Test check_bpy when bpy is available."""
        from cli_anything.blender import BPY_AVAILABLE, check_bpy

        if BPY_AVAILABLE:
            assert check_bpy() is True
        else:
            with pytest.raises(RuntimeError) as exc_info:
                check_bpy()
            assert "bpy module not available" in str(exc_info.value)


# ============================================================================
# Tests for output_result edge cases
# ============================================================================

class TestOutputResultEdgeCases:
    """Tests for edge cases in output_result."""

    def test_output_result_missing_success_defaults_true(self, capsys):
        """Test output_result defaults success to True."""
        from cli_anything.blender.utils.output import output_result

        result = {"message": "Done"}  # No 'success' key
        exit_code = output_result(result, json_mode=False)
        assert exit_code == 0

    def test_output_result_quiet_mode(self, capsys):
        """Test output_result with quiet mode."""
        from cli_anything.blender.utils.output import output_result

        result = {"success": True, "message": "Done"}
        exit_code = output_result(result, json_mode=False, quiet=True)
        assert exit_code == 0
        captured = capsys.readouterr()
        assert captured.out == ""

    def test_output_result_error_no_message(self, capsys):
        """Test output_result with error but no message."""
        from cli_anything.blender.utils.output import output_result

        result = {"success": False}  # No 'error' key
        exit_code = output_result(result, json_mode=False)
        assert exit_code == 1
        captured = capsys.readouterr()
        assert "Unknown error" in captured.err


# ============================================================================
# Tests for parse_list edge cases
# ============================================================================

class TestParseListEdgeCases:
    """Tests for edge cases in parse_list."""

    def test_parse_list_whitespace_only(self):
        """Test parse_list with whitespace only."""
        from cli_anything.blender.utils.output import parse_list

        result = parse_list("   ")
        assert result == []

    def test_parse_list_with_extra_spaces(self):
        """Test parse_list with extra spaces."""
        from cli_anything.blender.utils.output import parse_list

        result = parse_list("  a  ,  b  ,  c  ")
        assert result == ["a", "b", "c"]

    def test_parse_list_trailing_comma(self):
        """Test parse_list with trailing comma."""
        from cli_anything.blender.utils.output import parse_list

        result = parse_list("a,b,")
        assert result == ["a", "b"]


# ============================================================================
# Tests for parse_vector edge cases
# ============================================================================

class TestParseVectorEdgeCases:
    """Tests for edge cases in parse_vector."""

    def test_parse_vector_negative(self):
        """Test parsing negative values."""
        from cli_anything.blender.core.object import parse_vector

        result = parse_vector("-1,-2,-3")
        assert result == (-1.0, -2.0, -3.0)

    def test_parse_vector_floats(self):
        """Test parsing float values."""
        from cli_anything.blender.core.object import parse_vector

        result = parse_vector("1.5,2.5,3.5")
        assert result == (1.5, 2.5, 3.5)

    def test_parse_vector_invalid_raises(self):
        """Test invalid vector raises error."""
        from cli_anything.blender.core.object import parse_vector

        with pytest.raises(ValueError):
            parse_vector("1,2")  # Only 2 values


# ============================================================================
# Integration-style tests (mock bpy module)
# ============================================================================

class TestWithMockedBpy:
    """Tests that mock bpy module for integration-style testing."""

    @pytest.fixture
    def mock_bpy(self):
        """Create a mock bpy module."""
        mock = MagicMock()

        # Mock data structures
        mock.data.scenes = MagicMock()
        mock.data.scenes.get = MagicMock(return_value=None)
        mock.data.scenes.__iter__ = MagicMock(return_value=iter([]))
        mock.data.objects = MagicMock()
        mock.data.objects.get = MagicMock(return_value=None)
        mock.data.materials = MagicMock()
        mock.data.materials.get = MagicMock(return_value=None)
        mock.data.filepath = ''
        mock.data.is_saved = False

        # Mock context
        mock.context.scene = MagicMock()
        mock.context.scene.name = "Scene"
        mock.context.scene.frame_start = 1
        mock.context.scene.frame_end = 250
        mock.context.scene.frame_current = 1
        mock.context.scene.objects = []
        mock.context.window.scene = MagicMock()

        # Mock operators
        mock.ops.wm.read_homefile = MagicMock()
        mock.ops.wm.save_as_mainfile = MagicMock()
        mock.ops.wm.save_mainfile = MagicMock()

        # Mock app
        mock.app.version = (4, 0, 0)

        return mock

    def test_project_new_with_mock(self, mock_bpy):
        """Test ProjectManager.new with mocked bpy."""
        # Need to patch at the import location
        with patch.dict('sys.modules', {'bpy': mock_bpy}):
            # Re-import to get the mock
            import importlib
            from cli_anything.blender.core import project
            importlib.reload(project)

            # Now check_bpy needs to pass
            mock_bpy_available = True
            with patch('cli_anything.blender.BPY_AVAILABLE', mock_bpy_available):
                with patch('cli_anything.blender.core.project.check_bpy', return_value=True):
                    result = project.ProjectManager.new()

        assert result["success"] is True
        assert "message" in result

    def test_scene_list_with_mock(self, mock_bpy):
        """Test SceneManager.list with mocked bpy."""
        # Create a mock scene
        mock_scene = MagicMock()
        mock_scene.name = "TestScene"
        mock_scene.frame_start = 1
        mock_scene.frame_end = 250
        mock_scene.frame_current = 1
        mock_scene.objects = []
        mock_scene.camera = None

        mock_bpy.data.scenes.__iter__ = MagicMock(return_value=iter([mock_scene]))
        mock_bpy.context.scene = mock_scene

        with patch.dict('sys.modules', {'bpy': mock_bpy}):
            from cli_anything.blender.core import scene
            import importlib
            importlib.reload(scene)

            with patch('cli_anything.blender.core.scene.check_bpy', return_value=True):
                result = scene.SceneManager.list()

        assert result["success"] is True
        assert "scenes" in result


# ============================================================================
# Tests for CLI command structure (no bpy required)
# ============================================================================

class TestCLICommandStructure:
    """Tests for CLI command structure."""

    def test_cli_group_exists(self):
        """Test that CLI group exists."""
        from cli_anything.blender.blender_cli import cli
        assert cli is not None

    def test_cli_has_file_commands(self):
        """Test that CLI has file commands."""
        from cli_anything.blender.blender_cli import cli
        # Check that file command group exists
        assert 'file' in [cmd for cmd in cli.list_commands(None)]

    def test_cli_has_scene_commands(self):
        """Test that CLI has scene commands."""
        from cli_anything.blender.blender_cli import cli
        assert 'scene' in [cmd for cmd in cli.list_commands(None)]

    def test_cli_has_object_commands(self):
        """Test that CLI has object commands."""
        from cli_anything.blender.blender_cli import cli
        assert 'object' in [cmd for cmd in cli.list_commands(None)]

    def test_cli_has_material_commands(self):
        """Test that CLI has material commands."""
        from cli_anything.blender.blender_cli import cli
        assert 'material' in [cmd for cmd in cli.list_commands(None)]

    def test_cli_has_render_commands(self):
        """Test that CLI has render commands."""
        from cli_anything.blender.blender_cli import cli
        assert 'render' in [cmd for cmd in cli.list_commands(None)]

    def test_cli_has_anim_commands(self):
        """Test that CLI has animation commands."""
        from cli_anything.blender.blender_cli import cli
        assert 'anim' in [cmd for cmd in cli.list_commands(None)]

    def test_cli_has_export_commands(self):
        """Test that CLI has export commands."""
        from cli_anything.blender.blender_cli import cli
        assert 'export' in [cmd for cmd in cli.list_commands(None)]

    def test_cli_has_import_commands(self):
        """Test that CLI has import commands."""
        from cli_anything.blender.blender_cli import cli
        assert 'import' in [cmd for cmd in cli.list_commands(None)]


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
