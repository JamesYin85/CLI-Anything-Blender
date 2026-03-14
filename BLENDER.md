# Blender CLI Harness SOP

## Overview

This CLI harness provides programmatic control over Blender via the `bpy` Python module. It enables agents and scripts to manipulate 3D scenes, objects, materials, and rendering without the GUI.

## Architecture

### Core Components

| Module | Purpose |
|--------|---------|
| `core.project` | .blend file management (open, save, new) |
| `core.scene` | Scene configuration and management |
| `core.object` | Object operations (create, transform, delete) |
| `core.mesh` | Mesh data manipulation |
| `core.material` | Material and shader operations |
| `core.render` | Rendering configuration and execution |
| `core.anim` | Animation and keyframe operations |
| `core.export` | Export to various formats (FBX, OBJ, GLTF) |
| `core.import` | Import from various formats |

### Data Model

```
Project (.blend file)
├── Scenes[]
│   ├── Objects[]
│   │   ├── Mesh Data
│   │   ├── Materials[]
│   │   └── Animation Data
│   ├── Collections[]
│   ├── Cameras[]
│   └── Lights[]
├── Materials[]
├── Textures[]
└── Actions (Animation)[]
```

## Command Groups

### `scene` - Scene Management
- `new` - Create new scene
- `list` - List all scenes
- `set` - Set active scene
- `info` - Show scene properties
- `delete` - Delete scene

### `object` - Object Operations
- `add` - Add primitive object (cube, sphere, plane, etc.)
- `list` - List objects in scene
- `select` - Select objects
- `transform` - Apply transform (location, rotation, scale)
- `delete` - Delete objects
- `info` - Show object properties

### `mesh` - Mesh Operations
- `info` - Show mesh statistics
- `vertices` - List/modify vertices
- `faces` - List/modify faces
- `edges` - List/modify edges

### `material` - Material Operations
- `new` - Create new material
- `list` - List materials
- `assign` - Assign material to object
- `info` - Show material properties

### `render` - Rendering
- `config` - Configure render settings
- `render` - Execute render
- `info` - Show render settings

### `anim` - Animation
- `keyframe` - Insert/delete keyframes
- `play` - Set frame range
- `info` - Show animation info

### `file` - File Operations
- `new` - Create new project
- `open` - Open .blend file
- `save` - Save project
- `info` - Show project info

### `export` - Export Operations
- `fbx` - Export to FBX
- `obj` - Export to OBJ
- `gltf` - Export to GLTF
- `stl` - Export to STL

## Usage Patterns

### One-shot Commands
```bash
cli-anything-blender file new --save output.blend
cli-anything-blender object add cube --location 0,0,1
cli-anything-blender render render --output render.png
```

### JSON Output (for agents)
```bash
cli-anything-blender --json object list
cli-anything-blender --json scene info
```

### REPL Mode
```bash
cli-anything-blender
> scene new MyScene
> object add cube --name MyCube
> render render --output test.png
> exit
```

## Error Handling

- All errors return non-zero exit codes
- JSON mode includes `success` and `error` fields
- Errors are written to stderr in text mode

## Dependencies

- `bpy` - Blender Python module (must be built or installed)
- `click` - CLI framework
- Blender 4.0+ recommended

## Installation

```bash
pip install cli-anything-blender
```

Note: Requires `bpy` module. Install via:
```bash
pip install bpy
# Or build from Blender source: make bpy
```
