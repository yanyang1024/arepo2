#!/usr/bin/env python3
"""
Streamlit应用启动脚本
"""

import subprocess
import sys
import os

def main():
    """启动Streamlit应用"""
    try:
        # 检查是否安装了streamlit
        import streamlit
        print("正在启动Streamlit应用...")
        print("应用将在浏览器中自动打开，如果没有自动打开，请访问: http://localhost:8501")
        print("按 Ctrl+C 停止应用")
        
        # 启动Streamlit应用
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "app.py",
            "--server.port", "8501",
            "--server.address", "localhost",
            "--browser.gatherUsageStats", "false"
        ])
        
    except ImportError:
        print("错误: 未安装streamlit")
        print("请运行: pip install streamlit")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n应用已停止")
    except Exception as e:
        print(f"启动失败: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main() 