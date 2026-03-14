#!/usr/bin/env python3
"""
cli-anything-blender - CLI harness for Blender.

Provides programmatic control over Blender via the bpy Python module.
"""

import sys
import click
from typing import Optional, List

from cli_anything.blender import __version__, check_bpy, BPY_AVAILABLE
from cli_anything.blender.core import (
    ProjectManager, SceneManager, ObjectManager,
    MaterialManager, RenderManager, AnimManager,
    ExportManager, ImportManager,
)
from cli_anything.blender.utils import output_result, parse_list


# Global flag for JSON output
@click.group(invoke_without_command=True)
@click.option('--json', 'json_mode', is_flag=True, help='Output in JSON format')
@click.option('--version', is_flag=True, help='Show version')
@click.option('--check', is_flag=True, help='Check bpy availability')
@click.pass_context
def cli(ctx: click.Context, json_mode: bool, version: bool, check: bool) -> None:
    """CLI harness for Blender - programmatic 3D scene manipulation."""
    ctx.ensure_object(dict)
    ctx.obj['json_mode'] = json_mode

    if version:
        click.echo(f"cli-anything-blender version {__version__}")
        sys.exit(0)

    if check:
        if BPY_AVAILABLE:
            click.echo("bpy module is available")
            sys.exit(0)
        else:
            click.echo("bpy module is NOT available", err=True)
            sys.exit(1)

    if ctx.invoked_subcommand is None:
        # No subcommand - enter REPL mode
        if not BPY_AVAILABLE:
            click.echo("Error: bpy module required for REPL mode", err=True)
            sys.exit(1)
        ctx.invoke(repl)


# ============================================================================
# REPL Mode
# ============================================================================

@cli.command()
@click.pass_context
def repl(ctx: click.Context) -> None:
    """Start interactive REPL mode."""
    import shlex

    click.echo("cli-anything-blender REPL")
    click.echo("Type 'help' for commands, 'exit' to quit.\n")

    while True:
        try:
            line = input("blender> ").strip()
        except EOFError:
            break
        except KeyboardInterrupt:
            click.echo()
            continue

        if not line:
            continue

        if line.lower() in ('exit', 'quit', 'q'):
            break

        if line.lower() == 'help':
            click.echo("Commands: scene, object, material, render, anim, file, export, import, help, exit")
            continue

        # Parse and execute command
        try:
            args = shlex.split(line)
            # Insert json_mode from context
            if ctx.obj.get('json_mode'):
                args.insert(0, '--json')
            cli.main(args=args, standalone_mode=False)
        except SystemExit:
            pass
        except Exception as e:
            click.echo(f"Error: {e}", err=True)

    click.echo("Goodbye!")


# ============================================================================
# File Commands
# ============================================================================

@cli.group()
def file() -> None:
    """File operations (open, save, new)."""
    pass


@file.command('new')
@click.option('--save', 'filepath', help='Save new project to file')
@click.pass_context
def file_new(ctx: click.Context, filepath: Optional[str]) -> None:
    """Create a new empty project."""
    result = ProjectManager.new()
    if filepath and result.get('success'):
        save_result = ProjectManager.save(filepath)
        result.update(save_result)
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


@file.command('open')
@click.argument('filepath', type=click.Path(exists=True))
@click.pass_context
def file_open(ctx: click.Context, filepath: str) -> None:
    """Open a .blend file."""
    result = ProjectManager.open(filepath)
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


@file.command('save')
@click.option('--filepath', help='Save to new file path')
@click.option('--compress', is_flag=True, help='Compress the file')
@click.pass_context
def file_save(ctx: click.Context, filepath: Optional[str], compress: bool) -> None:
    """Save the current project."""
    result = ProjectManager.save(filepath, compress)
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


@file.command('info')
@click.pass_context
def file_info(ctx: click.Context) -> None:
    """Show project information."""
    result = ProjectManager.info()
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


@file.command('close')
@click.pass_context
def file_close(ctx: click.Context) -> None:
    """Close the current project."""
    result = ProjectManager.close()
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


# ============================================================================
# Scene Commands
# ============================================================================

@cli.group()
def scene() -> None:
    """Scene management."""
    pass


@scene.command('list')
@click.pass_context
def scene_list(ctx: click.Context) -> None:
    """List all scenes."""
    result = SceneManager.list()
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


@scene.command('new')
@click.argument('name')
@click.pass_context
def scene_new(ctx: click.Context, name: str) -> None:
    """Create a new scene."""
    result = SceneManager.new(name)
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


@scene.command('set')
@click.argument('name')
@click.pass_context
def scene_set(ctx: click.Context, name: str) -> None:
    """Set the active scene."""
    result = SceneManager.set(name)
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


@scene.command('delete')
@click.argument('name')
@click.pass_context
def scene_delete(ctx: click.Context, name: str) -> None:
    """Delete a scene."""
    result = SceneManager.delete(name)
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


@scene.command('info')
@click.option('--name', help='Scene name (default: active scene)')
@click.pass_context
def scene_info(ctx: click.Context, name: Optional[str]) -> None:
    """Show scene information."""
    result = SceneManager.info(name)
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


@scene.command('config')
@click.option('--frame-start', type=int, help='Start frame')
@click.option('--frame-end', type=int, help='End frame')
@click.option('--frame-current', type=int, help='Current frame')
@click.option('--fps', type=int, help='Frames per second')
@click.option('--camera', help='Active camera name')
@click.pass_context
def scene_config(
    ctx: click.Context,
    frame_start: Optional[int],
    frame_end: Optional[int],
    frame_current: Optional[int],
    fps: Optional[int],
    camera: Optional[str],
) -> None:
    """Configure scene settings."""
    result = SceneManager.config(frame_start, frame_end, frame_current, fps, camera)
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


# ============================================================================
# Object Commands
# ============================================================================

@cli.group()
def object() -> None:
    """Object operations."""
    pass


@object.command('add')
@click.argument('primitive', type=click.Choice([
    'cube', 'sphere', 'icosphere', 'cylinder', 'cone', 'torus',
    'plane', 'circle', 'monkey', 'camera', 'light', 'point_light',
    'spot_light', 'sun', 'area_light', 'empty',
]))
@click.option('--name', help='Object name')
@click.option('--location', help='Location as x,y,z')
@click.option('--rotation', help='Rotation (degrees) as x,y,z')
@click.option('--scale', help='Scale as x,y,z')
@click.option('--radius', type=float, help='Radius for sphere/cylinder/etc')
@click.option('--size', type=float, help='Size for cube')
@click.pass_context
def object_add(
    ctx: click.Context,
    primitive: str,
    name: Optional[str],
    location: Optional[str],
    rotation: Optional[str],
    scale: Optional[str],
    radius: Optional[float],
    size: Optional[float],
) -> None:
    """Add a primitive object."""
    result = ObjectManager.add(primitive, name, location, rotation, scale, radius, size)
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


@object.command('list')
@click.option('--type', 'type_filter', help='Filter by object type')
@click.option('--collection', help='Filter by collection')
@click.pass_context
def object_list(
    ctx: click.Context,
    type_filter: Optional[str],
    collection: Optional[str],
) -> None:
    """List objects in scene."""
    result = ObjectManager.list(type_filter, collection)
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


@object.command('select')
@click.argument('names', nargs=-1)
@click.option('--add', is_flag=True, help='Add to selection')
@click.option('--deselect-all', is_flag=True, help='Deselect all first')
@click.pass_context
def object_select(
    ctx: click.Context,
    names: List[str],
    add: bool,
    deselect_all: bool,
) -> None:
    """Select objects."""
    result = ObjectManager.select(list(names), add, deselect_all)
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


@object.command('transform')
@click.argument('name')
@click.option('--location', help='Location as x,y,z')
@click.option('--rotation', help='Rotation (degrees) as x,y,z')
@click.option('--scale', help='Scale as x,y,z')
@click.option('--relative', is_flag=True, help='Apply relative to current')
@click.pass_context
def object_transform(
    ctx: click.Context,
    name: str,
    location: Optional[str],
    rotation: Optional[str],
    scale: Optional[str],
    relative: bool,
) -> None:
    """Transform an object."""
    result = ObjectManager.transform(name, location, rotation, scale, relative)
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


@object.command('delete')
@click.argument('names', nargs=-1)
@click.pass_context
def object_delete(ctx: click.Context, names: List[str]) -> None:
    """Delete objects."""
    result = ObjectManager.delete(list(names))
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


@object.command('info')
@click.argument('name')
@click.pass_context
def object_info(ctx: click.Context, name: str) -> None:
    """Show object information."""
    result = ObjectManager.info(name)
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


@object.command('duplicate')
@click.argument('name')
@click.option('--new-name', help='Name for duplicate')
@click.option('--linked', is_flag=True, help='Create linked duplicate')
@click.pass_context
def object_duplicate(
    ctx: click.Context,
    name: str,
    new_name: Optional[str],
    linked: bool,
) -> None:
    """Duplicate an object."""
    result = ObjectManager.duplicate(name, new_name, linked)
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


# ============================================================================
# Material Commands
# ============================================================================

@cli.group()
def material() -> None:
    """Material operations."""
    pass


@material.command('list')
@click.pass_context
def material_list(ctx: click.Context) -> None:
    """List all materials."""
    result = MaterialManager.list()
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


@material.command('new')
@click.argument('name')
@click.option('--color', help='Base color (r,g,b or #RRGGBB)')
@click.option('--no-nodes', is_flag=True, help='Disable node-based material')
@click.pass_context
def material_new(
    ctx: click.Context,
    name: str,
    color: Optional[str],
    no_nodes: bool,
) -> None:
    """Create a new material."""
    result = MaterialManager.new(name, color, use_nodes=not no_nodes)
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


@material.command('assign')
@click.argument('material_name')
@click.argument('object_name')
@click.option('--slot', type=int, default=0, help='Material slot')
@click.pass_context
def material_assign(
    ctx: click.Context,
    material_name: str,
    object_name: str,
    slot: int,
) -> None:
    """Assign material to object."""
    result = MaterialManager.assign(material_name, object_name, slot)
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


@material.command('delete')
@click.argument('name')
@click.pass_context
def material_delete(ctx: click.Context, name: str) -> None:
    """Delete a material."""
    result = MaterialManager.delete(name)
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


@material.command('info')
@click.argument('name')
@click.pass_context
def material_info(ctx: click.Context, name: str) -> None:
    """Show material information."""
    result = MaterialManager.info(name)
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


@material.command('set')
@click.argument('name')
@click.argument('property_name')
@click.argument('value')
@click.pass_context
def material_set(
    ctx: click.Context,
    name: str,
    property_name: str,
    value: str,
) -> None:
    """Set a material property."""
    result = MaterialManager.set_property(name, property_name, value)
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


# ============================================================================
# Render Commands
# ============================================================================

@cli.group()
def render() -> None:
    """Rendering operations."""
    pass


@render.command('config')
@click.option('--engine', type=click.Choice(['eevee', 'cycles', 'workbench']))
@click.option('--resolution-x', type=int, help='Resolution width')
@click.option('--resolution-y', type=int, help='Resolution height')
@click.option('--resolution-percentage', type=int, help='Resolution scale')
@click.option('--samples', type=int, help='Render samples')
@click.option('--output', 'output_path', help='Output file path')
@click.option('--format', 'file_format', help='Output format (PNG, JPEG, EXR)')
@click.option('--frame-start', type=int, help='Animation start frame')
@click.option('--frame-end', type=int, help='Animation end frame')
@click.pass_context
def render_config(
    ctx: click.Context,
    engine: Optional[str],
    resolution_x: Optional[int],
    resolution_y: Optional[int],
    resolution_percentage: Optional[int],
    samples: Optional[int],
    output_path: Optional[str],
    file_format: Optional[str],
    frame_start: Optional[int],
    frame_end: Optional[int],
) -> None:
    """Configure render settings."""
    result = RenderManager.config(
        engine, resolution_x, resolution_y, resolution_percentage,
        samples, output_path, file_format, False, frame_start, frame_end
    )
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


@render.command('render')
@click.option('--output', help='Output file path')
@click.option('--animation', is_flag=True, help='Render animation')
@click.option('--frame', type=int, help='Render specific frame')
@click.pass_context
def render_render(
    ctx: click.Context,
    output: Optional[str],
    animation: bool,
    frame: Optional[int],
) -> None:
    """Execute render."""
    result = RenderManager.render(output, animation, frame)
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


@render.command('info')
@click.pass_context
def render_info(ctx: click.Context) -> None:
    """Show render settings."""
    result = RenderManager.info()
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


# ============================================================================
# Animation Commands
# ============================================================================

@cli.group()
def anim() -> None:
    """Animation operations."""
    pass


@anim.command('keyframe')
@click.argument('object_name')
@click.argument('data_path')
@click.option('--frame', type=int, help='Frame number')
@click.option('--index', type=int, default=-1, help='Array index (-1 for all)')
@click.option('--delete', is_flag=True, help='Delete keyframe instead')
@click.pass_context
def anim_keyframe(
    ctx: click.Context,
    object_name: str,
    data_path: str,
    frame: Optional[int],
    index: int,
    delete: bool,
) -> None:
    """Insert or delete a keyframe."""
    if delete:
        result = AnimManager.keyframe_delete(object_name, data_path, frame)
    else:
        result = AnimManager.keyframe_insert(object_name, data_path, frame, index)
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


@anim.command('set-frame')
@click.argument('frame', type=int)
@click.option('--scene', 'scene_name', help='Scene name')
@click.pass_context
def anim_set_frame(ctx: click.Context, frame: int, scene_name: Optional[str]) -> None:
    """Set the current frame."""
    result = AnimManager.set_frame(frame, scene_name)
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


@anim.command('play')
@click.option('--frame-start', type=int, help='Start frame')
@click.option('--frame-end', type=int, help='End frame')
@click.pass_context
def anim_play(
    ctx: click.Context,
    frame_start: Optional[int],
    frame_end: Optional[int],
) -> None:
    """Set animation playback range."""
    result = AnimManager.play(None, frame_start, frame_end)
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


@anim.command('info')
@click.option('--object', 'object_name', help='Object name')
@click.pass_context
def anim_info(ctx: click.Context, object_name: Optional[str]) -> None:
    """Show animation info."""
    result = AnimManager.info(object_name)
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


@anim.command('list-actions')
@click.pass_context
def anim_list_actions(ctx: click.Context) -> None:
    """List all animation actions."""
    result = AnimManager.list_actions()
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


# ============================================================================
# Export Commands
# ============================================================================

@cli.group()
def export() -> None:
    """Export operations."""
    pass


@export.command('fbx')
@click.argument('filepath')
@click.option('--selected-only', is_flag=True, help='Export selected only')
@click.option('--apply-modifiers/--no-apply-modifiers', default=True)
@click.option('--smooth', type=click.Choice(['OFF', 'FACE', 'EDGE']), default='OFF')
@click.option('--embed-textures', is_flag=True)
@click.option('--objects', help='Comma-separated list of objects')
@click.pass_context
def export_fbx(
    ctx: click.Context,
    filepath: str,
    selected_only: bool,
    apply_modifiers: bool,
    smooth: str,
    embed_textures: bool,
    objects: Optional[str],
) -> None:
    """Export to FBX format."""
    obj_list = parse_list(objects) if objects else None
    result = ExportManager.export_fbx(
        filepath, selected_only, apply_modifiers, smooth, embed_textures, obj_list
    )
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


@export.command('obj')
@click.argument('filepath')
@click.option('--selected-only', is_flag=True)
@click.option('--apply-modifiers/--no-apply-modifiers', default=True)
@click.option('--materials/--no-materials', default=True)
@click.option('--objects', help='Comma-separated list of objects')
@click.pass_context
def export_obj(
    ctx: click.Context,
    filepath: str,
    selected_only: bool,
    apply_modifiers: bool,
    materials: bool,
    objects: Optional[str],
) -> None:
    """Export to OBJ format."""
    obj_list = parse_list(objects) if objects else None
    result = ExportManager.export_obj(
        filepath, selected_only, apply_modifiers, materials, obj_list
    )
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


@export.command('gltf')
@click.argument('filepath')
@click.option('--format', type=click.Choice(['GLB', 'GLTF_SEPARATE', 'GLTF_EMBEDDED']), default='GLB')
@click.option('--selected-only', is_flag=True)
@click.option('--apply-modifiers/--no-apply-modifiers', default=True)
@click.option('--animations/--no-animations', default=True)
@click.option('--objects', help='Comma-separated list of objects')
@click.pass_context
def export_gltf(
    ctx: click.Context,
    filepath: str,
    format: str,
    selected_only: bool,
    apply_modifiers: bool,
    animations: bool,
    objects: Optional[str],
) -> None:
    """Export to glTF format."""
    obj_list = parse_list(objects) if objects else None
    result = ExportManager.export_gltf(
        filepath, format, selected_only, apply_modifiers, animations, obj_list
    )
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


@export.command('stl')
@click.argument('filepath')
@click.option('--selected-only', is_flag=True)
@click.option('--ascii', is_flag=True, help='Export as ASCII')
@click.option('--apply-modifiers/--no-apply-modifiers', default=True)
@click.option('--objects', help='Comma-separated list of objects')
@click.pass_context
def export_stl(
    ctx: click.Context,
    filepath: str,
    selected_only: bool,
    ascii: bool,
    apply_modifiers: bool,
    objects: Optional[str],
) -> None:
    """Export to STL format."""
    obj_list = parse_list(objects) if objects else None
    result = ExportManager.export_stl(
        filepath, selected_only, ascii, apply_modifiers, obj_list
    )
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


# ============================================================================
# Import Commands
# ============================================================================

@cli.group()
def import_cmd() -> None:
    """Import operations."""
    pass


@import_cmd.command('fbx')
@click.argument('filepath', type=click.Path(exists=True))
@click.pass_context
def import_fbx(ctx: click.Context, filepath: str) -> None:
    """Import from FBX format."""
    result = ImportManager.import_fbx(filepath)
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


@import_cmd.command('obj')
@click.argument('filepath', type=click.Path(exists=True))
@click.pass_context
def import_obj(ctx: click.Context, filepath: str) -> None:
    """Import from OBJ format."""
    result = ImportManager.import_obj(filepath)
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


@import_cmd.command('gltf')
@click.argument('filepath', type=click.Path(exists=True))
@click.pass_context
def import_gltf(ctx: click.Context, filepath: str) -> None:
    """Import from glTF format."""
    result = ImportManager.import_gltf(filepath)
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


@import_cmd.command('stl')
@click.argument('filepath', type=click.Path(exists=True))
@click.pass_context
def import_stl(ctx: click.Context, filepath: str) -> None:
    """Import from STL format."""
    result = ImportManager.import_stl(filepath)
    sys.exit(output_result(result, ctx.obj.get('json_mode')))


# Alias for CLI group
cli.add_command(import_cmd, 'import')


# ============================================================================
# Main Entry Point
# ============================================================================

def main() -> None:
    """Main entry point."""
    cli(obj={})


if __name__ == '__main__':
    main()
