#!/usr/bin/env python3
"""
自动完成数据提取、处理和可视化生成
"""

import os
import sys
import webbrowser
from pathlib import Path

def check_dependencies():
    """检查必要的依赖"""
    try:
        import requests
        print("✓ requests 库已安装")
        return True
    except ImportError:
        print("❌ 缺少依赖: requests 库")
        print("请运行: pip install requests")
        return False

def clean_and_rebuild():
    """清理缓存并重新生成数据"""
    try:
        print(f"🧹 清理缓存数据...")

        # 清理数据目录
        data_dir = Path(__file__).parent / "data"
        visualization_data_dir = Path(__file__).parent / "visualization" / "data"

        # 删除旧数据文件
        files_to_remove = [
            data_dir / "turing_raw_data",
            data_dir / "turing_kg",
            visualization_data_dir / "kg_data.json"
        ]

        for file_path in files_to_remove:
            if file_path.exists():
                file_path.unlink()
                print(f"   📄 删除: {file_path.name}")

        print(f"✅ 缓存清理完成")
        return True

    except Exception as e:
        print(f"❌ 清理缓存失败: {e}")
        return False

def run_main_process():
    """运行主处理流程"""
    try:
        # 导入主程序
        sys.path.insert(0, str(Path(__file__).parent / "src"))
        from main import main as main_process

        # 运行主流程
        main_process()
        return True
    except Exception as e:
        print(f"❌ 处理流程出错: {e}")
        return False

def start_local_server():
    """启动本地服务器"""
    try:
        # 导入服务器模块
        sys.path.insert(0, str(Path(__file__).parent / "src"))
        from server import start_server

        print(f"\n🌐 启动本地服务器...")
        start_server()
        return True
    except ImportError:
        print("❌ 无法导入服务器模块")
        return False
    except Exception as e:
        print(f"❌ 服务器启动失败: {e}")
        return False

def open_visualization():
    """打开可视化页面"""
    vis_file = Path(__file__).parent / "visualization" / "index.html"

    if vis_file.exists():
        print(f"\n🌐 正在打开可视化页面...")

        # 启动本地服务器
        if start_local_server():
            print("✓ 本地服务器已启动，请在浏览器中查看")
        else:
            # 备用方案：直接打开文件
            try:
                webbrowser.open(f"file://{vis_file.absolute()}")
                print("✓ 可视化页面已打开（可能无法加载数据）")
            except Exception as e:
                print(f"❌ 无法打开页面: {e}")
                print(f"请手动打开文件: {vis_file.absolute()}")
    else:
        print("❌ 可视化文件不存在，请先运行 main.py")

def main():
    """主函数"""
    print("🧠 图灵知识图谱 - 一键构建工具")
    print("=" * 50)

    # 检查依赖
    if not check_dependencies():
        return

    # 清理缓存
    if not clean_and_rebuild():
        print(f"❌ 缓存清理失败，继续使用现有数据")
    else:
        print(f"✅ 缓存清理完成，重新生成数据开始")

    print("\n🚀 开始构建知识图谱...")
    print("-" * 50)

    # 运行主流程
    success = run_main_process()

    if success:
        print("\n✅ 知识图谱构建完成!")

        # 询问是否打开可视化
        response = input("\n是否启动本地服务器并打开可视化页面? (y/n): ").lower().strip()
        if response in ['y', 'yes', '是']:
            open_visualization()
        else:
            print(f"\n💡 您可以稍后运行以下命令启动服务器:")
            print(f"   python src/server.py")
            print(f"或直接访问: http://localhost:8000/visualization/")
    else:
        print("\n❌ 知识图谱构建失败，请检查错误信息")

if __name__ == "__main__":
    main()
