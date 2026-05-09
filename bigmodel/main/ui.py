"""通用UI应用启动器 - 根据配置启动对应的UI框架应用"""

import subprocess
import sys
import os
import json
from pathlib import Path
import time


class UILauncher:
    """通用UI启动器"""

    def __init__(self):
        self.script_dir = Path(__file__).parent
        self.project_root = self.script_dir.parent
        # CORS配置
        self.cors_config = self._load_cors_config()
        # 加载项目配置
        self.config = self._load_project_config()
        # UI应用路径配置
        self.ui_apps = self._load_ui_apps_config()

    def _load_cors_config(self):
        """加载CORS配置"""
        return {
            "streamlit": {
                "args": [
                    "--server.enableCORS=false",
                    "--server.enableXsrfProtection=false",
                    "--server.enableWebsocketCompression=false",
                    "--server.port=8510",
                ],
                "port": 8510,
                "description": "Streamlit跨域配置",
            },
            "gradio": {
                "env": {
                    "GRADIO_SERVER_NAME": "0.0.0.0",
                    "GRADIO_SERVER_PORT": "8510",
                    "GRADIO_SHARE": "false",
                },
                "port": 8510,
                "description": "Gradio跨域配置",
            },
            "panel": {
                "args": [
                    "--allow-websocket-origin=*",
                    "--oauth-provider=none",
                    "--port=8510",
                ],
                "port": 8510,
                "description": "Panel跨域配置",
            },
            "nicegui": {
                "env": {
                    "NICEGUI_CORS": "true",
                    "NICEGUI_HOST": "0.0.0.0",
                    "NICEGUI_PORT": "8510",
                },
                "port": 8510,
                "description": "NiceGUI跨域配置",
            },
        }

    def _detect_ui_file_framework(self, file_path):
        """检测UI文件使用的框架"""
        full_path = self.project_root / file_path
        if not full_path.exists():
            return "unknown"

        try:
            with open(full_path, "r", encoding="utf-8") as f:
                content = f.read()

            # 检测框架特征
            if "import streamlit" in content or "st." in content:
                return "streamlit"
            elif "import gradio" in content or "gr." in content:
                return "gradio"
            elif "import panel" in content or "pn." in content:
                return "panel"
            elif "import nicegui" in content or "ui." in content:
                return "nicegui"
            else:
                return "unknown"
        except Exception:
            return "unknown"

    def _load_project_config(self):
        """自动检测UI文件框架，不依赖JSON配置"""
        # 自动检测visual目录下的UI文件框架
        ui_framework = self._detect_ui_file_framework("visual/ui.py")
        app_framework = self._detect_ui_file_framework("visual/app.py")

        # 如果检测失败，尝试从JSON配置读取作为备用
        config_path = self.project_root / "config" / "bigmodel.json"
        fallback_config = {}

        if ui_framework == "unknown" or app_framework == "unknown":
            try:
                with open(config_path, "r", encoding="utf-8") as f:
                    json_config = json.load(f)

                ui_config = json_config.get("ui", {})
                framework_config = ui_config.get("framework", {})

                if isinstance(framework_config, dict) and "value" in framework_config:
                    fallback_framework = framework_config.get("value", "streamlit")
                else:
                    fallback_framework = "streamlit"

                if ui_framework == "unknown":
                    ui_framework = fallback_framework
                if app_framework == "unknown":
                    app_framework = fallback_framework

                fallback_config = json_config
            except Exception as e:
                print(f"JSON配置读取失败，使用默认配置: {e}")
                # JSON读取失败，使用默认值
                if ui_framework == "unknown":
                    ui_framework = "streamlit"
                if app_framework == "unknown":
                    app_framework = "streamlit"

        # 构建配置，优先使用自动检测的框架
        config = {
            "ui": {
                "framework": {
                    "value": ui_framework  # 使用检测到的主要框架
                }
            },
            "detected_frameworks": {"ui.py": ui_framework, "app.py": app_framework},
        }

        # 如果有JSON配置，合并其他配置项
        if fallback_config:
            for key, value in fallback_config.items():
                if key not in config:
                    config[key] = value

        print(f"UI框架自动检测完成:")
        print(f"   visual/ui.py: {ui_framework}")
        print(f"   visual/app.py: {app_framework}")
        print(f"   主要框架: {ui_framework}")

        return config

    def _load_ui_apps_config(self):
        """加载UI应用配置"""
        return {
            "streamlit": [
                {
                    "name": "AI智能助手 (Spring Theme)",
                    "path": "visual/ui.py",
                    "description": "智能聊天工具，支持知识库检索增强对话",
                },
                {
                    "name": "AI对话助手 (Winter Theme)",
                    "path": "visual/app.py",
                    "description": "基于SiliconFlow API的冬天主题聊天界面",
                },
            ],
            "gradio": [
                # 添加Gradio应用配置
            ],
            "panel": [
                # 添加Panel应用配置
            ],
            "nicegui": [
                # 添加NiceGUI应用配置
            ],
        }

    def get_current_framework(self):
        """获取当前配置的UI框架"""
        ui_config = self.config.get("ui", {})
        framework_config = ui_config.get("framework", {})
        return framework_config.get("value", "streamlit")

    def get_available_apps(self):
        """获取可用的UI应用"""
        available_apps = []

        # 遍历所有配置的UI应用
        for framework, apps in self.ui_apps.items():
            for app_config in apps:
                app_path = self.project_root / app_config["path"]
                # 检查文件是否存在
                if app_path.exists():
                    available_apps.append(
                        {
                            "type": framework,
                            "path": app_path,
                            "name": app_config["name"],
                            "description": app_config["description"],
                        }
                    )

        return available_apps

    def quick_start(self):
        """快速启动当前配置的框架应用"""
        current_framework = self.get_current_framework()
        apps = self.ui_apps.get(current_framework, [])

        if not apps:
            print(f"[错误] 没有找到 {current_framework} 框架的应用配置")
            return False

        # 找到第一个存在的应用文件
        for app_config in apps:
            app_path = self.project_root / app_config["path"]
            if app_path.exists():
                app_info = {
                    "type": current_framework,
                    "path": app_path,
                    "name": app_config["name"],
                    "description": app_config["description"],
                }
                print(f"🚀 快速启动: {app_config['name']}")
                self.launch_app(app_info)
                return True

        print(f"[错误] 没有找到可用的 {current_framework} 应用文件")
        return False

    def launch_streamlit_app(self, app_path):
        """启动Streamlit应用"""
        config = self.cors_config["streamlit"]
        print(f"🚀 启动Streamlit应用: {app_path}")
        print(f"📱 访问地址: http://localhost:{config['port']}")
        print("[网络] 已配置跨域支持 (CORS)")
        print("[停止] 按 Ctrl+C 停止应用\n")

        try:
            cors_args = config["args"]

            # 检查是否有uv
            result = subprocess.run(
                ["uv", "--version"], capture_output=True, text=True, shell=True
            )
            if result.returncode == 0:
                cmd = ["uv", "run", "streamlit", "run", str(app_path)] + cors_args
                subprocess.run(cmd, shell=True)
            else:
                cmd = ["streamlit", "run", str(app_path)] + cors_args
                subprocess.run(cmd, shell=True)
        except FileNotFoundError:
            try:
                cmd = [
                    sys.executable,
                    "-m",
                    "streamlit",
                    "run",
                    str(app_path),
                ] + cors_args
                subprocess.run(cmd)
            except Exception as e:
                print(f"[错误] 启动失败: {e}")
                print("[提示] 请确保已安装 streamlit: pip install streamlit")

    def launch_panel_app(self, app_path):
        """启动Panel应用"""
        config = self.cors_config["panel"]
        print(f"🚀 启动Panel应用: {app_path}")
        print(f"📱 访问地址: http://localhost:{config['port']}")
        print("[网络] 已配置跨域支持 (CORS)")
        print("[停止] 按 Ctrl+C 停止应用\n")

        try:
            cors_args = config["args"]

            result = subprocess.run(
                ["uv", "--version"], capture_output=True, text=True, shell=True
            )
            if result.returncode == 0:
                cmd = ["uv", "run", "panel", "serve", str(app_path)] + cors_args
                subprocess.run(cmd, shell=True)
            else:
                cmd = ["panel", "serve", str(app_path)] + cors_args
                subprocess.run(cmd, shell=True)
        except Exception as e:
            print(f"[错误] 启动失败: {e}")
            print("[提示] 请确保已安装 panel: pip install panel")

    def launch_nicegui_app(self, app_path):
        """启动NiceGUI应用"""
        config = self.cors_config["nicegui"]
        print(f"🚀 启动NiceGUI应用: {app_path}")
        print(f"📱 访问地址: http://localhost:{config['port']}")
        print("[网络] 已配置跨域支持 (CORS)")
        print("[停止] 按 Ctrl+C 停止应用\n")

        try:
            env = os.environ.copy()
            env.update(config["env"])

            result = subprocess.run(
                ["uv", "--version"], capture_output=True, text=True, shell=True
            )
            if result.returncode == 0:
                subprocess.run(
                    ["uv", "run", "python", str(app_path)], shell=True, env=env
                )
            else:
                subprocess.run([sys.executable, str(app_path)], env=env)
        except Exception as e:
            print(f"[错误] 启动失败: {e}")
            print("[提示] 请确保已安装 nicegui: pip install nicegui")

    def launch_gradio_app(self, app_path):
        """启动Gradio应用"""
        config = self.cors_config["gradio"]
        print(f"🚀 启动Gradio应用: {app_path}")
        print(f"📱 访问地址: http://localhost:{config['port']}")
        print("[网络] 已配置跨域支持 (CORS)")
        print("[停止] 按 Ctrl+C 停止应用\n")

        try:
            env = os.environ.copy()
            env.update(config["env"])

            result = subprocess.run(
                ["uv", "--version"], capture_output=True, text=True, shell=True
            )
            if result.returncode == 0:
                subprocess.run(
                    ["uv", "run", "python", str(app_path)], shell=True, env=env
                )
            else:
                subprocess.run([sys.executable, str(app_path)], env=env)
        except Exception as e:
            print(f"[错误] 启动失败: {e}")
            print("[提示] 请确保已安装 gradio: pip install gradio")

    def launch_app(self, app_info):
        """根据应用类型启动应用"""
        app_type = app_info["type"]
        app_path = app_info["path"]

        # 确保路径是相对于项目根目录的
        if not app_path.is_absolute():
            app_path = self.project_root / app_path

        launch_methods = {
            "streamlit": self.launch_streamlit_app,
            "gradio": self.launch_gradio_app,
            "panel": self.launch_panel_app,
            "nicegui": self.launch_nicegui_app,
        }

        if app_type in launch_methods:
            try:
                launch_methods[app_type](app_path)
            except KeyboardInterrupt:
                print(f"\n[成功] {app_type.title()} 应用已停止")
            except Exception as e:
                print(f"[错误] 启动 {app_type} 应用失败: {e}")
        else:
            print(f"[错误] 不支持的应用类型: {app_type}")

    def run(self):
        """运行启动器 - 直接启动最合适的UI应用"""
        try:
            print("=" * 60)
            print("🌟 RAG智能问答系统 - 通用UI启动器")
            print("=" * 60)

            # 显示当前配置
            current_framework = self.get_current_framework()
            print(f"[配置] 当前配置框架: {current_framework.title()}")

            # 直接启动最合适的应用
            if self.auto_start():
                return

            # 如果自动启动失败，提供备选方案
            print("\n[错误] 自动启动失败，尝试查找其他可用应用...")
            self.fallback_start()

        except KeyboardInterrupt:
            print("\n👋 再见！")
        except Exception as e:
            print(f"[错误] 运行时错误: {e}")

    def auto_start(self):
        """自动启动最合适的应用"""
        # 优先启动当前配置的框架
        current_framework = self.get_current_framework()
        apps = self.ui_apps.get(current_framework, [])

        for app_config in apps:
            app_path = self.project_root / app_config["path"]
            if app_path.exists():
                app_info = {
                    "type": current_framework,
                    "path": app_path,
                    "name": app_config["name"],
                    "description": app_config["description"],
                }
                print(f"🚀 启动: {app_config['name']}")
                self.launch_app(app_info)
                return True

        return False

    def fallback_start(self):
        """备选启动方案 - 启动第一个可用的应用"""
        all_apps = self.get_available_apps()

        if not all_apps:
            print("[错误] 没有找到任何可用的UI应用")
            print("[提示] 请检查以下文件是否存在：")
            for framework, apps in self.ui_apps.items():
                for app in apps:
                    print(f"   - {app['path']}")
            return

        # 启动第一个可用的应用
        app = all_apps[0]
        print(f"🚀 备选启动: {app['name']} ({app['type'].title()})")
        self.launch_app(app)


def main():
    """主函数"""
    launcher = UILauncher()
    launcher.run()


if __name__ == "__main__":
    main()
