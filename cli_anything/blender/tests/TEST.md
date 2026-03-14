# Test Plan for cli-anything-blender

## Overview

This document describes the test plan for the Blender CLI harness. Tests are organized into:
1. **Unit Tests** - Synthetic data, no external dependencies
2. **E2E Tests** - Full pipeline with real files (requires bpy)

## Test Environment

Tests require the `bpy` module for E2E tests. Unit tests run without bpy.
Set `CLI_ANYTHING_FORCE_INSTALLED=1` to test the installed CLI via subprocess.

## Unit Tests (test_core.py)

### Output Utilities Tests
- [x] `test_output_result_success_text` - Test success output in text mode
- [x] `test_output_result_error_text` - Test error output in text mode
- [x] `test_output_result_json_mode` - Test JSON output mode
- [x] `test_parse_list_comma_separated` - Parse comma-separated list
- [x] `test_parse_list_empty` - Parse empty list
- [x] `test_parse_list_custom_separator` - Parse with custom separator

### Parse Vector Tests
- [x] `test_parse_vector_comma` - Parse comma-separated vector
- [x] `test_parse_vector_space` - Parse space-separated vector
- [x] `test_parse_vector_single` - Parse single value (uniform scale)
- [x] `test_parse_rotation` - Parse rotation (degrees to radians)

### Color Parsing Tests
- [x] `test_parse_color_hex_6char` - Parse 6-char hex color
- [x] `test_parse_color_hex_8char` - Parse 8-char hex with alpha
- [x] `test_parse_color_rgb` - Parse RGB values
- [x] `test_parse_color_rgba` - Parse RGBA values
- [x] `test_parse_color_normalized` - Normalize values > 1

### Render Engine Mapping Tests
- [x] `test_engine_mapping_exists` - Verify engine mapping exists
- [x] `test_engine_mapping_values` - Verify correct engine values

### Primitive Mapping Tests
- [x] `test_primitives_exist` - Verify primitive types exist
- [x] `test_primitive_format` - Verify primitive format is correct

### Module Import Tests
- [x] `test_import_core_package` - Import all core managers
- [x] `test_import_utils_package` - Import utils functions
- [x] `test_import_main_package` - Import main package

### check_bpy Tests
- [x] `test_check_bpy_when_available` - Test check_bpy function

### Edge Case Tests
- [x] `test_output_result_missing_success_defaults_true` - Default success to True
- [x] `test_output_result_quiet_mode` - Test quiet mode
- [x] `test_output_result_error_no_message` - Test error without message
- [x] `test_parse_list_whitespace_only` - Parse whitespace only
- [x] `test_parse_list_with_extra_spaces` - Parse with extra spaces
- [x] `test_parse_list_trailing_comma` - Parse with trailing comma
- [x] `test_parse_vector_negative` - Parse negative values
- [x] `test_parse_vector_floats` - Parse float values
- [x] `test_parse_vector_invalid_raises` - Invalid vector raises error

### Mocked bpy Tests
- [x] `test_project_new_with_mock` - ProjectManager.new with mocked bpy
- [x] `test_scene_list_with_mock` - SceneManager.list with mocked bpy

### CLI Command Structure Tests
- [x] `test_cli_group_exists` - CLI group exists
- [x] `test_cli_has_file_commands` - File commands exist
- [x] `test_cli_has_scene_commands` - Scene commands exist
- [x] `test_cli_has_object_commands` - Object commands exist
- [x] `test_cli_has_material_commands` - Material commands exist
- [x] `test_cli_has_render_commands` - Render commands exist
- [x] `test_cli_has_anim_commands` - Animation commands exist
- [x] `test_cli_has_export_commands` - Export commands exist
- [x] `test_cli_has_import_commands` - Import commands exist

## E2E Tests (test_full_e2e.py)

*Requires bpy module to be installed*

### CLI Subprocess Tests
- [ ] `test_cli_version` - `--version` flag
- [ ] `test_cli_check_bpy_available` - `--check` flag
- [ ] `test_cli_json_output` - `--json` flag
- [ ] `test_cli_file_new` - File new command
- [ ] `test_cli_scene_list` - Scene list command
- [ ] `test_cli_scene_info` - Scene info command
- [ ] `test_cli_object_list` - Object list command
- [ ] `test_cli_material_list` - Material list command
- [ ] `test_cli_render_info` - Render info command
- [ ] `test_cli_anim_info` - Anim info command
- [ ] `test_cli_anim_list_actions` - Anim list-actions command
- [ ] `test_cli_help` - Help output

### Workflow Tests
- [ ] `test_workflow_create_scene` - Create scene, add objects, save
- [ ] `test_workflow_scene_operations` - Scene CRUD operations
- [ ] `test_workflow_material_assignment` - Create object, create material, assign
- [ ] `test_workflow_material_properties` - Set material properties
- [ ] `test_workflow_animation` - Create object, add keyframes
- [ ] `test_workflow_export` - Create scene, export to multiple formats
- [ ] `test_workflow_export_selected` - Export selected objects
- [ ] `test_workflow_render_config` - Render configuration
- [ ] `test_workflow_render_simple` - Simple render test

### Object Operations Tests
- [ ] `test_object_primitives` - Add various primitives
- [ ] `test_object_transform_operations` - Transform operations
- [ ] `test_object_duplicate_operation` - Duplicate object
- [ ] `test_object_delete_operation` - Delete object

### File Operations Tests
- [ ] `test_file_info` - Get file info
- [ ] `test_file_save_open_cycle` - Save and open cycle

### Error Handling Tests
- [ ] `test_object_not_found` - Operating on non-existent object
- [ ] `test_material_not_found` - Operating on non-existent material
- [ ] `test_scene_not_found` - Operating on non-existent scene
- [ ] `test_import_file_not_found` - Import non-existent file

## Test Results

### Unit Tests (test_core.py)

*Run with: `pytest -v --tb=short cli_anything/blender/tests/test_core.py`*

```
============================= test session starts ==============================
platform darwin -- Python 3.13.5, pytest-9.0.2, pluggy-1.6.0
rootdir: /Users/james/workspace/CLI-Anything-Blander/blender/agent-harness
plugins: anyio-4.12.1, cov-7.0.0
collected 43 items

cli_anything/blender/tests/test_core.py::TestOutputUtilities::test_output_result_success_text PASSED
cli_anything/blender/tests/test_core.py::TestOutputUtilities::test_output_result_error_text PASSED
cli_anything/blender/tests/test_core.py::TestOutputUtilities::test_output_result_json_mode PASSED
cli_anything/blender/tests/test_core.py::TestOutputUtilities::test_parse_list_comma_separated PASSED
cli_anything/blender/tests/test_core.py::TestOutputUtilities::test_parse_list_empty PASSED
cli_anything/blender/tests/test_core.py::TestOutputUtilities::test_parse_list_custom_separator PASSED
cli_anything/blender/tests/test_core.py::TestParseVector::test_parse_vector_comma PASSED
cli_anything/blender/tests/test_core.py::TestParseVector::test_parse_vector_space PASSED
cli_anything/blender/tests/test_core.py::TestParseVector::test_parse_vector_single PASSED
cli_anything/blender/tests/test_core.py::TestParseVector::test_parse_rotation PASSED
cli_anything/blender/tests/test_core.py::TestColorParsing::test_parse_color_hex_6char PASSED
cli_anything/blender/tests/test_core.py::TestColorParsing::test_parse_color_hex_8char PASSED
cli_anything/blender/tests/test_core.py::TestColorParsing::test_parse_color_rgb PASSED
cli_anything/blender/tests/test_core.py::TestColorParsing::test_parse_color_rgba PASSED
cli_anything/blender/tests/test_core.py::TestColorParsing::test_parse_color_normalized PASSED
cli_anything/blender/tests/test_core.py::TestRenderEngineMapping::test_engine_mapping_exists PASSED
cli_anything/blender/tests/test_core.py::TestRenderEngineMapping::test_engine_mapping_values PASSED
cli_anything/blender/tests/test_core.py::TestPrimitiveMapping::test_primitives_exist PASSED
cli_anything/blender/tests/test_core.py::TestPrimitiveMapping::test_primitive_format PASSED
cli_anything/blender/tests/test_core.py::TestModuleImports::test_import_core_package PASSED
cli_anything/blender/tests/test_core.py::TestModuleImports::test_import_utils_package PASSED
cli_anything/blender/tests/test_core.py::TestModuleImports::test_import_main_package PASSED
cli_anything/blender/tests/test_core.py::TestCheckBpy::test_check_bpy_when_available PASSED
cli_anything/blender/tests/test_core.py::TestOutputResultEdgeCases::test_output_result_missing_success_defaults_true PASSED
cli_anything/blender/tests/test_core.py::TestOutputResultEdgeCases::test_output_result_quiet_mode PASSED
cli_anything/blender/tests/test_core.py::TestOutputResultEdgeCases::test_output_result_error_no_message PASSED
cli_anything/blender/tests/test_core.py::TestParseListEdgeCases::test_parse_list_whitespace_only PASSED
cli_anything/blender/tests/test_core.py::TestParseListEdgeCases::test_parse_list_with_extra_spaces PASSED
cli_anything/blender/tests/test_core.py::TestParseListEdgeCases::test_parse_list_trailing_comma PASSED
cli_anything/blender/tests/test_core.py::TestParseVectorEdgeCases::test_parse_vector_negative PASSED
cli_anything/blender/tests/test_core.py::TestParseVectorEdgeCases::test_parse_vector_floats PASSED
cli_anything/blender/tests/test_core.py::TestParseVectorEdgeCases::test_parse_vector_invalid_raises PASSED
cli_anything/blender/tests/test_core.py::TestWithMockedBpy::test_project_new_with_mock PASSED
cli_anything/blender/tests/test_core.py::TestWithMockedBpy::test_scene_list_with_mock PASSED
cli_anything/blender/tests/test_core.py::TestCLICommandStructure::test_cli_group_exists PASSED
cli_anything/blender/tests/test_core.py::TestCLICommandStructure::test_cli_has_file_commands PASSED
cli_anything/blender/tests/test_core.py::TestCLICommandStructure::test_cli_has_scene_commands PASSED
cli_anything/blender/tests/test_core.py::TestCLICommandStructure::test_cli_has_object_commands PASSED
cli_anything/blender/tests/test_core.py::TestCLICommandStructure::test_cli_has_material_commands PASSED
cli_anything/blender/tests/test_core.py::TestCLICommandStructure::test_cli_has_render_commands PASSED
cli_anything/blender/tests/test_core.py::TestCLICommandStructure::test_cli_has_anim_commands PASSED
cli_anything/blender/tests/test_core.py::TestCLICommandStructure::test_cli_has_export_commands PASSED
cli_anything/blender/tests/test_core.py::TestCLICommandStructure::test_cli_has_import_commands PASSED

============================== 43 passed in 0.08s ==============================
```

**Unit Test Summary:**
- Total tests: 43
- Passed: 43
- Failed: 0
- Pass rate: 100%

### E2E Tests (test_full_e2e.py)

*Requires bpy module - skipped when bpy not available*

E2E tests verify the full pipeline with real Blender operations. These tests require:
1. The `bpy` Python module installed (`pip install bpy`)
2. Or Blender's Python environment

To run E2E tests:
```bash
pytest -v --tb=short cli_anything/blender/tests/test_full_e2e.py
```

## Test Coverage

| Module | Coverage |
|--------|----------|
| core.project | Unit tests with mocks |
| core.scene | Unit tests with mocks |
| core.object | Parse utilities tested |
| core.material | Color parsing tested |
| core.render | Engine mapping tested |
| core.anim | - |
| core.export | - |
| core.import_mod | - |
| utils.output | Fully tested |
| blender_cli | Command structure tested |

## Known Limitations

1. E2E tests require bpy module which may not be available in all environments
2. Some export formats require Blender addons to be enabled (FBX, OBJ, glTF)
3. Render tests may fail in headless environments without proper display support

## Running Tests

### All tests
```bash
pytest -v --tb=short cli_anything/blender/tests/
```

### Unit tests only (no bpy required)
```bash
pytest -v --tb=short cli_anything/blender/tests/test_core.py
```

### E2E tests (requires bpy)
```bash
pytest -v --tb=short cli_anything/blender/tests/test_full_e2e.py
```

### With coverage
```bash
pytest -v --cov=cli_anything.blender cli_anything/blender/tests/test_core.py
```
