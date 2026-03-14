# cli-anything-blender

通过命令行界面 (CLI) 以编程方式控制 Blender 的工具包。无需打开 Blender GUI 即可创建、修改和渲染 3D 场景。

## 安装

```bash
pip install cli-anything-blender
```

### 前置要求

此工具需要 `bpy` (Blender Python) 模块。安装方式：

```bash
pip install bpy
```

或从 Blender 源码构建：
```bash
cd blender
make bpy
```

## 快速开始

### 一键命令

```bash
# 创建新项目
cli-anything-blender file new --save output.blend

# 添加对象
cli-anything-blender object add cube --name MyCube --location 0,0,1
cli-anything-blender object add sphere --radius 2.5

# 列出对象
cli-anything-blender object list

# 变换对象
cli-anything-blender object transform MyCube --location 1,2,3 --rotation 0,45,0

# 创建和分配材质
cli-anything-blender material new RedMaterial --color "#FF0000"
cli-anything-blender material assign RedMaterial MyCube

# 配置并渲染
cli-anything-blender render config --engine cycles --resolution-x 1920 --resolution-y 1080 --samples 128
cli-anything-blender render render --output render.png
```

### JSON 输出（用于 AI Agent）

所有命令支持 `--json` 标志输出机器可读格式：

```bash
cli-anything-blender --json object list
cli-anything-blender --json scene info
cli-anything-blender --json file info
```

示例输出：
```json
{
  "success": true,
  "objects": [
    {
      "name": "Cube",
      "type": "MESH",
      "location": [0, 0, 0],
      "rotation": [0, 0, 0],
      "scale": [1, 1, 1]
    }
  ],
  "count": 1
}
```

### REPL 交互模式

不带参数运行进入交互模式：

```bash
cli-anything-blender
```

```
cli-anything-blender REPL
Type 'help' for commands, 'exit' to quit.

blender> scene new MyScene
blender> object add cube --name MyCube
blender> material new BlueMat --color 0,0,1
blender> material assign BlueMat MyCube
blender> render render --output test.png
blender> exit
Goodbye!
```

## 命令参考

### 文件操作 (`file`)

| 命令 | 描述 |
|------|------|
| `file new [--save PATH]` | 创建新项目 |
| `file open <path>` | 打开 .blend 文件 |
| `file save [--filepath PATH] [--compress]` | 保存项目 |
| `file info` | 显示项目信息 |
| `file close` | 关闭项目 |

### 场景操作 (`scene`)

| 命令 | 描述 |
|------|------|
| `scene list` | 列出所有场景 |
| `scene new <name>` | 创建新场景 |
| `scene set <name>` | 设置活动场景 |
| `scene delete <name>` | 删除场景 |
| `scene info [--name NAME]` | 显示场景信息 |
| `scene config [OPTIONS]` | 配置场景设置 |

### 对象操作 (`object`)

| 命令 | 描述 |
|------|------|
| `object add <primitive> [OPTIONS]` | 添加图元对象 |
| `object list [--type TYPE] [--collection NAME]` | 列出对象 |
| `object select <names...> [--add] [--deselect-all]` | 选择对象 |
| `object transform <name> [OPTIONS]` | 变换对象 |
| `object delete <names...>` | 删除对象 |
| `object info <name>` | 显示对象信息 |
| `object duplicate <name> [--new-name NAME] [--linked]` | 复制对象 |

支持的图元类型：
- `cube`, `sphere`, `icosphere`, `cylinder`, `cone`, `torus`
- `plane`, `circle`, `monkey`
- `camera`, `light`, `point_light`, `spot_light`, `sun`, `area_light`
- `empty`

### 材质操作 (`material`)

| 命令 | 描述 |
|------|------|
| `material list` | 列出所有材质 |
| `material new <name> [--color COLOR]` | 创建材质 |
| `material assign <material> <object> [--slot N]` | 分配材质到对象 |
| `material delete <name>` | 删除材质 |
| `material info <name>` | 显示材质信息 |
| `material set <name> <property> <value>` | 设置材质属性 |

### 渲染操作 (`render`)

| 命令 | 描述 |
|------|------|
| `render config [OPTIONS]` | 配置渲染设置 |
| `render render [--output PATH] [--animation] [--frame N]` | 执行渲染 |
| `render info` | 显示渲染设置 |

### 动画操作 (`anim`)

| 命令 | 描述 |
|------|------|
| `anim keyframe <object> <data_path> [--frame N]` | 插入关键帧 |
| `anim set-frame <frame>` | 设置当前帧 |
| `anim play [--frame-start N] [--frame-end N]` | 设置播放范围 |
| `anim info [--object NAME]` | 显示动画信息 |
| `anim list-actions` | 列出所有动作 |

### 导出操作 (`export`)

| 命令 | 描述 |
|------|------|
| `export fbx <path> [OPTIONS]` | 导出为 FBX |
| `export obj <path> [OPTIONS]` | 导出为 OBJ |
| `export gltf <path> [--format FORMAT]` | 导出为 glTF |
| `export stl <path> [--ascii]` | 导出为 STL |

### 导入操作 (`import`)

| 命令 | 描述 |
|------|------|
| `import fbx <path>` | 导入 FBX |
| `import obj <path>` | 导入 OBJ |
| `import gltf <path>` | 导入 glTF |
| `import stl <path>` | 导入 STL |

## Python API

可以直接在 Python 中使用模块：

```python
from cli_anything.blender.core import (
    ProjectManager, SceneManager, ObjectManager,
    MaterialManager, RenderManager, AnimManager,
    ExportManager, ImportManager
)

# 添加立方体
result = ObjectManager.add('cube', name='MyCube', location='0,0,1')
print(result)

# 创建材质
result = MaterialManager.new('RedMaterial', color='#FF0000')
print(result)

# 渲染
result = RenderManager.render(output='render.png')
print(result)
```

## 许可证

MIT License
