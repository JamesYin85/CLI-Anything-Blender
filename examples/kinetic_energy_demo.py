#!/usr/bin/env python3
"""
动能实验演示 - 小球碰撞场景

用于物理教学：演示动能与质量、速度的关系

========================================================================
                        实验目的
========================================================================
研究动能与质量、速度的关系

========================================================================
                        实验原理
========================================================================
1. 控制变量法：
   - 控制质量相同 → 改变速度（同一小球从不同高度滚下）
   - 控制速度相同 → 改变质量（不同小球从同一高度滚下）

2. 转换法：
   - 小球动能看不见、测不出 → 用木块被推动的距离反映动能大小
   - 推得越远，动能越大

========================================================================
                        运行方式
========================================================================

方法一：使用 bpy 模块（需要安装 bpy）
    pip install bpy
    python kinetic_energy_demo.py

方法二：在 Blender 中运行
    1. 打开 Blender
    2. 切换到 Scripting 工作区
    3. 打开此脚本
    4. 点击运行

========================================================================
                        输出文件
========================================================================
对于每种小球类型，将生成：
    - output/{ball_type}/scene.blend   - 可编辑的 Blender 文件
    - output/{ball_type}/animation.mp4 - 动画视频
    - output/{ball_type}/frames/       - 关键帧图片

========================================================================
"""

import os
import sys

# 添加父目录到路径，以便导入模块
script_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(script_dir)
sys.path.insert(0, parent_dir)


def check_bpy_available():
    """检查 bpy 模块是否可用"""
    try:
        import bpy
        return True
    except ImportError:
        return False


def run_experiment(
    ball_type: str,
    ramp_height: float = 4.0,
    ball_start_height: float = 3.5,
    output_base: str = "./output",
):
    """
    运行单次动能实验

    Args:
        ball_type: 小球类型 ('steel', 'glass', 'rubber', 'wood')
        ramp_height: 坡道高度（米）
        ball_start_height: 小球起始高度（米）
        output_base: 输出目录

    Returns:
        实验结果字典
    """
    from cli_anything.blender.demos import KineticEnergyDemo

    print(f"\n{'='*60}")
    print(f"实验：{ball_type} 小球")
    print(f"坡道高度：{ramp_height} 米")
    print(f"小球起始高度：{ball_start_height} 米")
    print(f"{'='*60}")

    # 创建演示场景
    demo = KineticEnergyDemo(
        ramp_height=ramp_height,
        ramp_length=8.0,
        ramp_angle=30.0,
        block_distance=6.0,
    )

    # 构建场景
    print("1. 构建场景...")
    result = demo.build_scene(
        ball_type=ball_type,
        ball_start_height=ball_start_height,
    )

    if not result['success']:
        print(f"   错误：{result.get('error', '未知错误')}")
        return result

    ball_info = result['scene_elements']['ball']
    print(f"   - 小球质量：{ball_info['mass']} kg")
    print(f"   - 小球类型：{ball_info['description']}")

    # 运行物理模拟
    print("2. 运行物理模拟...")
    result = demo.run_simulation(frame_start=1, frame_end=250, bake=True)

    if not result['success']:
        print(f"   错误：{result.get('error', '未知错误')}")
        return result

    print(f"   - 模拟帧数：1-250")

    # 获取木块推动距离
    push_distance = demo.get_block_push_distance()
    push_distance_cm = push_distance * 100 if push_distance else None

    print(f"3. 实验结果：")
    if push_distance_cm is not None:
        print(f"   - 木块被推动距离：{push_distance_cm:.1f} 厘米")
    else:
        print(f"   - 无法测量推动距离")

    # 渲染输出
    print("4. 渲染输出...")
    output_dir = os.path.join(output_base, ball_type)
    result = demo.render_all(
        output_dir=output_dir,
        video=True,
        frames=True,
        blend_file=True,
        resolution=(1920, 1080),
        engine="eevee",
    )

    if result['success']:
        print(f"   - Blender文件：{result['outputs'].get('blend_file', 'N/A')}")
        print(f"   - 视频文件：{result['outputs'].get('video', 'N/A')}")
        print(f"   - 关键帧图片：{len(result['outputs'].get('frames', []))} 张")

    result['push_distance_m'] = push_distance
    result['push_distance_cm'] = push_distance_cm

    return result


def run_all_experiments():
    """运行所有对比实验"""

    print("\n" + "="*70)
    print("           动能实验 - 质量与速度对动能的影响")
    print("="*70)

    print("""
实验说明：
---------
本实验通过小球碰撞木块来演示动能与质量、速度的关系。

实验一：探究速度对动能的影响（质量相同）
    - 使用相同的钢球
    - 从不同高度滚下

实验二：探究质量对动能的影响（速度相同）
    - 使用不同质量的小球（钢球、玻璃球、木球）
    - 从同一高度滚下
""")

    results = {}

    # ========================================
    # 实验二：不同质量的小球（同一高度）
    # ========================================
    print("\n" + "="*70)
    print("实验二：探究质量对动能的影响（速度相同）")
    print("="*70)

    same_height = 3.5  # 同一高度

    # 钢球（高质量）
    results['steel'] = run_experiment(
        ball_type="steel",
        ball_start_height=same_height,
    )

    # 玻璃球（低质量）
    results['glass'] = run_experiment(
        ball_type="glass",
        ball_start_height=same_height,
    )

    # 木球（最低质量）
    results['wood'] = run_experiment(
        ball_type="wood",
        ball_start_height=same_height,
    )

    # ========================================
    # 实验一：不同高度（同一小球）
    # ========================================
    print("\n" + "="*70)
    print("实验一：探究速度对动能的影响（质量相同）")
    print("="*70)

    # 高处释放
    results['steel_high'] = run_experiment(
        ball_type="steel",
        ball_start_height=3.5,
        output_base="./output/height_comparison/high",
    )

    # 低处释放
    results['steel_low'] = run_experiment(
        ball_type="steel",
        ball_start_height=1.5,
        output_base="./output/height_comparison/low",
    )

    # ========================================
    # 实验结论
    # ========================================
    print("\n" + "="*70)
    print("                    实 验 结 论")
    print("="*70)

    print("\n【质量对动能的影响】（从同一高度滚下）")
    print("-" * 50)
    print(f"{'小球类型':<12} {'质量(kg)':<12} {'推动距离(cm)':<15}")
    print("-" * 50)

    for ball_type in ['steel', 'glass', 'wood']:
        r = results.get(ball_type, {})
        if r.get('success') and r.get('push_distance_cm') is not None:
            mass = {'steel': 2.0, 'glass': 0.5, 'wood': 0.2}[ball_type]
            push = r['push_distance_cm']
            print(f"{ball_type:<12} {mass:<12} {push:<15.1f}")

    print("\n结论：速度相同时，质量越大，动能越大，木块被推得越远")

    print("\n【速度对动能的影响】（同一钢球）")
    print("-" * 50)
    print(f"{'高度':<15} {'推动距离(cm)':<15}")
    print("-" * 50)

    for label, key in [('高处(3.5m)', 'steel_high'), ('低处(1.5m)', 'steel_low')]:
        r = results.get(key, {})
        if r.get('success') and r.get('push_distance_cm') is not None:
            push = r['push_distance_cm']
            print(f"{label:<15} {push:<15.1f}")

    print("\n结论：质量相同时，速度越大（释放高度越高），动能越大")

    return results


def quick_demo():
    """快速演示 - 只创建钢球场景"""

    print("\n快速演示模式 - 只创建钢球碰撞场景\n")

    return run_experiment(
        ball_type="steel",
        ball_start_height=3.5,
    )


def main():
    """主函数"""

    # 检查 bpy 是否可用
    if not check_bpy_available():
        print("错误：bpy 模块不可用")
        print("\n请安装 bpy 模块：")
        print("  pip install bpy")
        print("\n或在 Blender 中运行此脚本")
        return 1

    import bpy

    # 检查命令行参数
    if len(sys.argv) > 1:
        if sys.argv[1] == '--quick':
            quick_demo()
        elif sys.argv[1] == '--help':
            print(__doc__)
            print("\n用法：")
            print("  python kinetic_energy_demo.py          # 运行所有实验")
            print("  python kinetic_energy_demo.py --quick  # 快速演示（只创建钢球）")
            print("  python kinetic_energy_demo.py --help   # 显示帮助")
        else:
            print(f"未知参数：{sys.argv[1]}")
            print("使用 --help 查看帮助")
            return 1
    else:
        # 运行所有实验
        run_all_experiments()

    print("\n" + "="*70)
    print("实验完成！")
    print("="*70)

    return 0


if __name__ == "__main__":
    sys.exit(main())
