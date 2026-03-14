"""
动能实验演示 - 独立脚本（在 Blender 中运行）

使用方法：
    blender --background --python kinetic_energy_standalone.py

或者在 Blender GUI 中：
    打开脚本编辑器，加载此脚本，点击运行
"""

import bpy
import math
import os
import sys


# ============================================================================
# 材质预设
# ============================================================================

BALL_PRESETS = {
    'steel': {
        'mass': 2.0, 'friction': 0.3, 'restitution': 0.6,
        'color': '#808080', 'metallic': 1.0, 'roughness': 0.2,
        'desc': '钢球'
    },
    'glass': {
        'mass': 0.5, 'friction': 0.1, 'restitution': 0.3,
        'color': '#E0F7FA', 'metallic': 0.0, 'roughness': 0.1,
        'desc': '玻璃球'
    },
    'wood': {
        'mass': 0.2, 'friction': 0.6, 'restitution': 0.4,
        'color': '#8B4513', 'metallic': 0.0, 'roughness': 0.7,
        'desc': '木球'
    },
    'rubber': {
        'mass': 0.3, 'friction': 1.0, 'restitution': 0.8,
        'color': '#2E2E2E', 'metallic': 0.0, 'roughness': 0.8,
        'desc': '橡胶球'
    },
}


def clear_scene():
    """清空场景"""
    # 删除所有对象
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()

    # 删除所有材质
    for mat in bpy.data.materials:
        bpy.data.materials.remove(mat)


def create_material(name, color, metallic=0.0, roughness=0.5):
    """创建材质"""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True

    # 获取 Principled BSDF 节点
    for node in mat.node_tree.nodes:
        if node.type == 'BSDF_PRINCIPLED':
            if color.startswith('#'):
                hex_val = color.lstrip('#')
                r = int(hex_val[0:2], 16) / 255
                g = int(hex_val[2:4], 16) / 255
                b = int(hex_val[4:6], 16) / 255
                node.inputs['Base Color'].default_value = [r, g, b, 1.0]
            node.inputs['Metallic'].default_value = metallic
            node.inputs['Roughness'].default_value = roughness
            break

    return mat


def create_ground():
    """创建地面"""
    bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 0, 0))
    ground = bpy.context.active_object
    ground.name = "Ground"

    mat = create_material("GroundMat", "#404040", 0.0, 0.8)
    ground.data.materials.append(mat)

    # 添加被动刚体
    bpy.ops.rigidbody.object_add(type='PASSIVE')

    return ground


def create_ramp(height=4.0, length=8.0, angle=30.0):
    """创建坡道"""
    angle_rad = math.radians(angle)
    center_x = length / 2 * math.cos(angle_rad)
    center_z = length / 2 * math.sin(angle_rad)

    bpy.ops.mesh.primitive_cube_add(size=1, location=(center_x, 0, center_z))
    ramp = bpy.context.active_object
    ramp.name = "Ramp"
    ramp.scale = (length, 2.0, 0.2)
    ramp.rotation_euler = (0, -angle_rad, 0)

    mat = create_material("RampMat", "#A0522D", 0.0, 0.6)
    ramp.data.materials.append(mat)

    # 添加被动刚体
    bpy.ops.rigidbody.object_add(type='PASSIVE')
    ramp.rigid_body.friction = 0.5
    ramp.rigid_body.restitution = 0.4

    return ramp


def create_ball(ball_type="steel", radius=0.25, start_height=3.5, ramp_angle=30.0):
    """创建小球"""
    preset = BALL_PRESETS.get(ball_type, BALL_PRESETS['steel'])

    # 计算起始位置
    angle_rad = math.radians(ramp_angle)
    start_x = (4.0 - start_height) / math.tan(angle_rad) + radius

    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=(start_x, 0, start_height))
    ball = bpy.context.active_object
    ball.name = f"Ball_{ball_type.capitalize()}"

    mat = create_material(f"BallMat_{ball_type}", preset['color'],
                          preset['metallic'], preset['roughness'])
    ball.data.materials.append(mat)

    # 添加主动刚体
    bpy.ops.rigidbody.object_add(type='ACTIVE')
    ball.rigid_body.mass = preset['mass']
    ball.rigid_body.friction = preset['friction']
    ball.rigid_body.restitution = preset['restitution']

    print(f"创建 {preset['desc']}: 质量={preset['mass']}kg")

    return ball


def create_block(distance=8.0):
    """创建木块"""
    block_size = (1.0, 0.5, 0.5)
    # 木块放在坡道末端之后，确保球能撞击到
    position = (distance, 0, block_size[2] / 2)

    bpy.ops.mesh.primitive_cube_add(size=1, location=position)
    block = bpy.context.active_object
    block.name = "WoodBlock"
    block.scale = block_size

    mat = create_material("BlockMat", "#8B4513", 0.0, 0.7)
    block.data.materials.append(mat)

    # 添加主动刚体
    bpy.ops.rigidbody.object_add(type='ACTIVE')
    block.rigid_body.mass = 0.5
    block.rigid_body.friction = 0.6
    block.rigid_body.restitution = 0.4

    return block


def setup_camera():
    """设置相机"""
    bpy.ops.object.camera_add(location=(5, -12, 6))
    camera = bpy.context.active_object
    camera.name = "MainCamera"
    camera.rotation_euler = (math.radians(60), 0, 0)
    bpy.context.scene.camera = camera

    return camera


def setup_lighting():
    """设置灯光"""
    # 主光源
    bpy.ops.object.light_add(type='SUN', location=(5, -5, 10))
    sun = bpy.context.active_object
    sun.name = "MainSun"
    sun.data.energy = 3.0
    sun.rotation_euler = (0.5, 0.3, 0.8)

    # 补光
    bpy.ops.object.light_add(type='SUN', location=(-5, 5, 8))
    fill = bpy.context.active_object
    fill.name = "FillLight"
    fill.data.energy = 1.5

    return [sun, fill]


def configure_render(output_dir):
    """配置渲染设置"""
    scene = bpy.context.scene

    # 设置帧范围
    scene.frame_start = 1
    scene.frame_end = 250

    # 设置渲染引擎和分辨率
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100

    # 设置刚体世界参数
    if scene.rigidbody_world:
        scene.rigidbody_world.substeps_per_frame = 20
        scene.rigidbody_world.solver_iterations = 20

    # 创建输出目录
    os.makedirs(output_dir, exist_ok=True)


def bake_simulation():
    """烘焙物理模拟到关键帧"""
    scene = bpy.context.scene
    rbw = scene.rigidbody_world

    if rbw:
        print("配置物理模拟...")
        # 设置帧范围
        if hasattr(rbw, 'point_cache'):
            rbw.point_cache.frame_start = scene.frame_start
            rbw.point_cache.frame_end = scene.frame_end

        # 选择所有刚体对象
        print("选择刚体对象...")
        bpy.ops.object.select_all(action='DESELECT')
        for obj in bpy.data.objects:
            if obj.rigid_body:
                obj.select_set(True)

        # 烘焙物理到关键帧
        print("烘焙物理模拟到关键帧...")
        try:
            bpy.ops.rigidbody.bake_to_keyframes(
                frame_start=scene.frame_start,
                frame_end=scene.frame_end,
                step=1
            )
            print("物理模拟烘焙完成")
        except Exception as e:
            print(f"烘焙失败，使用帧计算方式: {e}")
            # 备用方案：手动计算每一帧
            for frame in range(scene.frame_start, scene.frame_end + 1):
                scene.frame_set(frame)
                if frame % 50 == 0:
                    print(f"  计算到第 {frame} 帧...")
            scene.frame_set(scene.frame_start)
            print("物理模拟计算完成")


def render_video(output_path):
    """渲染视频（帧序列）"""
    scene = bpy.context.scene

    # 渲染为帧序列（更可靠）
    frame_dir = os.path.dirname(output_path)
    frames_dir = os.path.join(frame_dir, "frames")
    os.makedirs(frames_dir, exist_ok=True)

    scene.render.image_settings.file_format = 'PNG'
    scene.render.filepath = os.path.join(frames_dir, "frame_")

    print(f"渲染动画帧序列: {frames_dir}")
    bpy.ops.render.render(animation=True)
    print("渲染完成")


def render_keyframes(output_dir, frames=[1, 50, 100, 150, 200, 250]):
    """渲染关键帧（物理模拟后）"""
    os.makedirs(output_dir, exist_ok=True)
    scene = bpy.context.scene
    scene.render.image_settings.file_format = 'PNG'

    print(f"渲染关键帧到: {output_dir}")
    for frame in frames:
        if frame <= scene.frame_end:
            # 设置到目标帧，这会触发物理更新
            scene.frame_set(frame)
            frame_path = os.path.join(output_dir, f"frame_{frame:04d}.png")
            scene.render.filepath = frame_path
            print(f"渲染帧 {frame}...")
            bpy.ops.render.render(write_still=True)

    print(f"关键帧渲染完成: {output_dir}")


def save_blend(output_path):
    """保存 .blend 文件"""
    bpy.ops.wm.save_as_mainfile(filepath=output_path)
    print(f"场景已保存: {output_path}")


def get_block_push_distance(initial_x=8.0):
    """获取木块推动距离"""
    scene = bpy.context.scene
    scene.frame_set(scene.frame_end)

    block = bpy.data.objects.get("WoodBlock")
    if block:
        return block.location.x - initial_x
    return None


def build_scene(ball_type="steel", start_height=3.5):
    """构建完整场景"""
    print("\n" + "="*60)
    print(f"构建动能演示场景 - {ball_type} 小球")
    print("="*60)

    # 清空场景
    clear_scene()

    # 创建场景元素
    print("1. 创建地面...")
    create_ground()

    print("2. 创建坡道...")
    create_ramp()

    print("3. 创建小球...")
    create_ball(ball_type=ball_type, start_height=start_height)

    print("4. 创建木块...")
    create_block()

    print("5. 设置相机...")
    setup_camera()

    print("6. 设置灯光...")
    setup_lighting()

    print("\n场景构建完成！")

    return {'success': True, 'ball_type': ball_type}


def run_experiment(ball_type="steel", start_height=3.5, output_dir="./output"):
    """运行完整实验"""
    output_dir = os.path.join(output_dir, ball_type)
    os.makedirs(output_dir, exist_ok=True)

    # 构建场景
    result = build_scene(ball_type, start_height)

    # 配置渲染
    configure_render(output_dir)

    # 烘焙物理模拟
    print("\n7. 烘焙物理模拟...")
    bake_simulation()

    # 保存 .blend 文件
    print("\n8. 保存 .blend 文件...")
    save_blend(os.path.join(output_dir, "scene.blend"))

    # 渲染视频
    print("\n9. 渲染视频...")
    render_video(os.path.join(output_dir, "animation.mp4"))

    # 渲染关键帧
    print("\n10. 渲染关键帧...")
    render_keyframes(os.path.join(output_dir, "frames"))

    # 获取推动距离
    push_distance = get_block_push_distance()
    if push_distance is not None:
        push_cm = push_distance * 100
        print(f"\n实验结果: 木块被推动 {push_cm:.1f} 厘米")
        result['push_distance_cm'] = push_cm

    print("\n" + "="*60)
    print("实验完成！")
    print("="*60)

    return result


def run_all_experiments():
    """运行所有对比实验"""
    print("\n" + "="*70)
    print("           动能实验 - 质量对动能的影响")
    print("="*70)

    results = {}
    same_height = 3.5

    for ball_type in ['steel', 'glass', 'wood']:
        results[ball_type] = run_experiment(
            ball_type=ball_type,
            start_height=same_height,
            output_dir="./output"
        )

    # 打印结果
    print("\n" + "="*70)
    print("                    实 验 结 论")
    print("="*70)
    print(f"\n{'小球类型':<12} {'质量(kg)':<12} {'推动距离(cm)':<15}")
    print("-" * 50)

    masses = {'steel': 2.0, 'glass': 0.5, 'wood': 0.2}
    for ball_type in ['steel', 'glass', 'wood']:
        r = results.get(ball_type, {})
        if r.get('push_distance_cm'):
            print(f"{ball_type:<12} {masses[ball_type]:<12} {r['push_distance_cm']:<15.1f}")

    print("\n结论：速度相同时，质量越大，动能越大！")

    return results


# ============================================================================
# 主程序
# ============================================================================

if __name__ == "__main__":
    # 解析 Blender 传递的参数
    try:
        idx = sys.argv.index('--')
        args = sys.argv[idx + 1:]
    except ValueError:
        args = []

    if args:
        arg = args[0]
        if arg == '--all':
            run_all_experiments()
        elif arg in ['steel', 'glass', 'wood', 'rubber']:
            run_experiment(ball_type=arg)
        else:
            print(f"用法: blender --background --python {sys.argv[0]} -- [--all|steel|glass|wood]")
    else:
        # 默认运行钢球实验
        run_experiment(ball_type="steel")
