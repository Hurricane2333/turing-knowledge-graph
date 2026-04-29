#!/usr/bin/env python3
"""
图灵知识图谱 - 本地服务器
解决浏览器安全限制，支持 JSON 文件加载
"""

import http.server
import socketserver
import webbrowser
import threading
import time
import os
from pathlib import Path

class CORSHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    """支持 CORS 的 HTTP 请求处理器"""
    
    def end_headers(self):
        # 添加 CORS 头信息
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()
    
    def do_OPTIONS(self):
        # 处理预检请求
        self.send_response(200)
        self.end_headers()

def start_server(port=8000):
    """启动本地服务器"""
    
    # 设置工作目录为项目根目录
    web_dir = Path(__file__).parent.parent
    os.chdir(web_dir)
    
    with socketserver.TCPServer(("", port), CORSHTTPRequestHandler) as httpd:
        print(f"🚀 本地服务器已启动")
        print(f"📁 服务目录: {web_dir}")
        print(f"🌐 访问地址: http://localhost:{port}/visualization/")
        print("⏹️  按 Ctrl+C 停止服务器")
        print("-" * 50)
        
        # 在浏览器中打开页面
        def open_browser():
            time.sleep(1)
            webbrowser.open(f"http://localhost:{port}/visualization/")
        
        threading.Thread(target=open_browser).start()
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n🛑 服务器已停止")

def main():
    """主函数"""
    import sys
    
    print("🧠 图灵知识图谱 - 本地服务器")
    print("=" * 50)
    
    # 检查可视化文件是否存在
    vis_file = Path(__file__).parent.parent / "visualization" / "index.html"
    if not vis_file.exists():
        print("❌ 可视化文件不存在")
        print("请先运行: python src/main.py")
        return
    
    # 检查数据文件是否存在
    data_file = Path(__file__).parent.parent / "visualization" / "data" / "kg_data.json"
    if not data_file.exists():
        print("❌ 数据文件不存在")
        print("请先运行: python src/main.py")
        return
    
    print("✅ 文件检查通过，启动服务器...")
    
    # 启动服务器
    try:
        start_server()
    except OSError as e:
        if "Address already in use" in str(e):
            print(f"❌ 端口 8000 已被占用")
            print("请尝试: python src/server.py --port 8080")
        else:
            print(f"❌ 服务器启动失败: {e}")

if __name__ == "__main__":
    main()
