"""AI视觉分析助手 - 核心逻辑模板

这是一个高质量的核心逻辑模板，包含稳定的业务逻辑和错误处理。
UI样式和布局将通过AI生成并注入到指定位置。
"""

import streamlit as st
import sys
import os
import base64
from io import BytesIO
from PIL import Image
import tempfile
import time

# 添加父目录到路径，以便导入utils模块
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from tools.config_manager import ConfigManager
from tools.llm_client import LLMClientFactory
from tools.image_processor import ImageProcessor
from tools.history_api import save_prediction_history
from tools.prompt_manager import PromptManager


class VisionAppCore:
    """视觉分析应用核心类 - 包含稳定的业务逻辑"""

    def __init__(self):
        """初始化应用核心组件"""
        self.config_manager = ConfigManager()
        self.image_processor = ImageProcessor()
        self.prompt_manager = PromptManager(self.config_manager)
        self._setup_page_config()

    def _setup_page_config(self):
        """设置页面基础配置"""
        st.set_page_config(
            page_title="🖼️ AI视觉分析助手",
            page_icon="🖼️",
            layout="wide",
            initial_sidebar_state="expanded",
        )

    def get_sidebar_config(self):
        """获取侧边栏配置信息"""
        with st.sidebar:
            st.header("🔧 配置设置")

            # 获取当前提供商和视觉模型
            current_provider = self.config_manager.get_current_provider()
            enabled_models = self.config_manager.get_enabled_model_types()

            # 检查是否启用了视觉模型
            if "vision_model" not in enabled_models:
                st.error("⚠️ 当前提供商未启用视觉模型")
                st.info(f"当前提供商: {current_provider}")
                st.info(f"启用的模型类型: {', '.join(enabled_models)}")
                return None

            st.success(f"✅ 当前提供商: {current_provider}")

            # 获取视觉模型
            selected_model = self.config_manager.get_current_vision_model()
            if selected_model:
                st.info(f"🤖 当前视觉模型: {selected_model}")
            else:
                st.error("❌ 未找到可用的视觉模型")
                return None

            # 视觉配置参数
            st.subheader("🎯 视觉参数")
            vision_config = self.config_manager.get_vision_config()
            vision_params = vision_config.get("vision_model_params", {})

            # 温度设置
            temp_config = vision_params.get("temperature", {})
            temperature = st.slider(
                "生成温度",
                min_value=0.0,
                max_value=1.0,
                value=temp_config.get("value", 0.1),
                step=0.1,
                help=temp_config.get("description", "控制输出的随机性"),
            )

            # 最大tokens设置
            tokens_config = vision_params.get("max_tokens", {})
            max_tokens = st.slider(
                "最大输出长度",
                min_value=100,
                max_value=3000,
                value=tokens_config.get("value", 1000),
                step=100,
                help=tokens_config.get("description", "最大输出token数"),
            )

            # 多模态功能配置
            st.subheader("🔍 分析功能")
            multimodal_config = vision_config.get("multimodal_features", {})

            ocr_enabled = st.checkbox(
                "OCR文字识别",
                value=multimodal_config.get("ocr_enabled", {}).get("value", True),
                help="提取图像中的文字内容",
            )

            object_detection = st.checkbox(
                "物体检测",
                value=multimodal_config.get("object_detection", {}).get("value", True),
                help="识别图像中的物体和对象",
            )

            scene_analysis = st.checkbox(
                "场景分析",
                value=multimodal_config.get("scene_analysis", {}).get("value", True),
                help="分析图像的整体场景和环境",
            )

            return {
                "temperature": temperature,
                "max_tokens": max_tokens,
                "ocr_enabled": ocr_enabled,
                "object_detection": object_detection,
                "scene_analysis": scene_analysis,
                "selected_model": selected_model,
            }

    def process_uploaded_image(self, uploaded_file):
        """处理上传的图像文件"""
        if uploaded_file is not None:
            try:
                # 读取图像
                image = Image.open(uploaded_file)

                # 获取图像处理配置
                image_config = self.config_manager.get_vision_config().get(
                    "image_processing", {}
                )
                max_size = image_config.get("max_image_size", {}).get("value", 1024)
                auto_resize = image_config.get("auto_resize", {}).get("value", True)

                # 处理图像
                processed_image = self.image_processor.process_image(
                    image, max_size=max_size, auto_resize=auto_resize
                )

                return processed_image
            except Exception as e:
                st.error(f"图像处理失败: {str(e)}")
                return None
        return None

    def extract_result_text(self, response):
        """从响应中提取结果文本"""
        try:
            # 兼容 dict 响应与对象响应两种形式
            if isinstance(response, dict):
                choices = response.get("choices", [])
                if choices:
                    message = choices[0].get("message", {})
                    return message.get("content", "")
            elif response and hasattr(response, "choices"):
                if getattr(response, "choices"):
                    return response.choices[0].message.content
        except Exception as e:
            st.warning(f"提取分析结果失败: {str(e)}")
        return ""

    def perform_analysis_with_history(self, image, prompt, config):
        """执行图像分析，包含历史记录集成"""
        with st.spinner("🤖 AI正在分析图像... (可能需要30-60秒)"):
            try:
                # 获取LLM客户端
                llm_client = LLMClientFactory.create_client(self.config_manager)

                # 直接使用用户提示词
                enhanced_prompt = prompt

                # 将图像转换为base64，并优化大小
                buffered = BytesIO()
                # 如果图像太大，先压缩
                if image.size[0] > 1024 or image.size[1] > 1024:
                    image.thumbnail((1024, 1024), Image.Resampling.LANCZOS)
                # 使用JPEG格式减少文件大小
                image.save(buffered, format="JPEG", quality=85, optimize=True)
                img_base64 = base64.b64encode(buffered.getvalue()).decode()

                # 构建视觉消息（OpenAI/SiliconFlow风格）
                messages = [
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": enhanced_prompt},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{img_base64}",
                                    "detail": "auto",
                                },
                            },
                        ],
                    }
                ]

                # 使用用户选择的模型进行对话
                model_name = config.get("selected_model")

                if not model_name:
                    st.error("❌ 未选择模型，请先选择视觉模型")
                    return None

                # 重试机制
                max_retries = 2
                for attempt in range(max_retries + 1):
                    try:
                        response = llm_client.chat(
                            messages=messages,
                            model=model_name,
                            temperature=config["temperature"],
                            max_tokens=config["max_tokens"],
                        )

                        # 提取分析结果文本
                        result_text = self.extract_result_text(response)

                        # 保存分析结果到历史数据库
                        if result_text:
                            self._save_to_history(
                                image, prompt, result_text, model_name
                            )

                        return result_text

                    except Exception as e:
                        if attempt < max_retries:
                            st.warning(
                                f"第{attempt + 1}次尝试失败，正在重试... ({str(e)})"
                            )
                            time.sleep(2)  # 等待2秒后重试
                        else:
                            raise e  # 最后一次尝试失败，抛出异常

            except Exception as e:
                self._handle_analysis_error(e)
                return None

    def _save_to_history(self, image, prompt, result_text, model_name):
        """保存分析结果到历史数据库"""
        try:
            # 将图像保存到临时文件
            with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as temp_file:
                image.save(temp_file.name, format="JPEG", quality=85)
                temp_image_path = temp_file.name

            # 保存到历史数据库
            save_success = save_prediction_history(
                input_data=prompt,
                result=result_text,
                comment=f"模型: {model_name}",
                image_path=temp_image_path,
            )

            if save_success:
                st.success("✅ 分析结果已保存到历史数据库")
            else:
                st.warning("⚠️ 分析结果保存失败，但分析已完成")

            # 清理临时文件
            try:
                os.unlink(temp_image_path)
            except Exception:
                pass

        except Exception as save_error:
            st.warning(f"⚠️ 保存历史记录时出错: {str(save_error)}")

    def _handle_analysis_error(self, error):
        """处理分析过程中的错误"""
        error_msg = str(error)
        if "Read timed out" in error_msg:
            st.error("⏰ 请求超时，请检查网络连接或稍后重试")
            st.info("💡 建议:")
            st.write("- 检查网络连接是否稳定")
            st.write("- 尝试使用更小的图像文件")
            st.write("- 稍后重试（服务器可能繁忙）")
        elif "Model does not exist" in error_msg:
            st.error("❌ 模型不存在，请检查模型配置")
            st.info("💡 建议:")
            st.write("- 检查当前选择的模型是否可用")
            st.write("- 尝试切换到其他视觉模型")
        else:
            st.error(f"分析失败: {error_msg}")
            st.info("💡 请检查:")
            st.write("- 网络连接是否正常")
            st.write("- API密钥是否正确")
            st.write("- 当前模型是否支持视觉分析")

    def get_analysis_templates(self):
        """获取分析模板"""
        return {
            "通用分析": "请详细描述这张图片的内容，包括主要对象、场景、颜色、构图等信息。",
            "OCR文字提取": "请提取并识别图片中的所有文字内容，保持原有格式。",
            "物体检测": "请识别并列出图片中的所有物体和对象，包括它们的位置和特征。",
            "场景理解": "请分析图片的场景类型、环境特征、可能的用途或背景故事。",
            "专业分析": "请从专业角度分析这张图片，包括技术细节、艺术价值或实用信息。",
            "自定义": "",
        }

    def manage_analysis_history(self):
        """管理分析历史记录"""
        if "analysis_history" not in st.session_state:
            st.session_state.analysis_history = []

        if st.session_state.analysis_history:
            for i, history_item in enumerate(
                reversed(st.session_state.analysis_history[-10:])
            ):
                with st.expander(
                    f"🔍 分析记录 {len(st.session_state.analysis_history) - i}",
                    expanded=False,
                ):
                    st.markdown(
                        f"**⏰ 时间:** {history_item.get('timestamp', 'Unknown')}"
                    )
                    st.markdown(f"**💭 提示词:** {history_item.get('prompt', 'N/A')}")
                    st.markdown(
                        f"**📝 结果预览:** {history_item.get('preview', 'N/A')}"
                    )

                    if st.button(f"查看完整结果", key=f"view_{i}"):
                        st.markdown("**完整分析结果:**")
                        st.info(history_item.get("result", "N/A"))
        else:
            st.info("📝 还没有分析历史记录，开始上传图片进行分析吧！")

        # 历史记录管理按钮
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🗑️ 清空历史", type="secondary", use_container_width=True):
                st.session_state.analysis_history = []
                st.success("历史记录已清空")
                st.rerun()

        with col2:
            if st.button("📥 导出历史", type="secondary", use_container_width=True):
                if st.session_state.analysis_history:
                    st.info("导出功能开发中...")
                else:
                    st.warning("没有历史记录可导出")

    def save_session_history(self, prompt, result):
        """保存到session历史记录"""
        if "analysis_history" not in st.session_state:
            st.session_state.analysis_history = []

        current_time = time.strftime("%Y-%m-%d %H:%M:%S")
        preview = result[:150] + "..." if len(result) > 150 else result

        st.session_state.analysis_history.append(
            {
                "timestamp": current_time,
                "prompt": prompt,
                "result": result,
                "preview": preview,
            }
        )


# {{STYLE_INJECTION_POINT}}

# AI生成的样式代码


def setup_modern_theme():
    """设置现代化主题样式"""
    st.markdown(
        """
    <style>
    /* 根据spring主题生成相应的CSS样式 */
    .stApp {
        background: linear-gradient(135deg, #4ecdc4, #44a08d);
        font-family: 'Inter', sans-serif;
    }
    
    /* 玻璃质感卡片 */
    .main .block-container {
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(10px);
        border-radius: 16px;
        padding: 2rem;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
    }
    
    /* 现代化按钮和输入框样式 */
    .stButton > button {
        background: linear-gradient(135deg, #4ecdc4, #44a08d);
        color: white;
        border: none;
        border-radius: 12px;
        transition: all 0.3s ease;
    }
    
    /* 按钮悬停效果 */
    .stButton > button:hover {
        background: linear-gradient(135deg, #44a08d, #3a8d7a);
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
    }
    
    /* 输入框样式 */
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stSelectbox > div > div > select {
        background: rgba(255, 255, 255, 0.9);
        border-radius: 12px;
        border: 1px solid rgba(78, 205, 196, 0.3);
    }
    
    /* 标题样式 */
    h1, h2, h3 {
        color: #ffffff;
        text-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    }
    
    /* 文本样式 */
    p, label, div {
        color: rgba(255, 255, 255, 0.9);
    }
    </style>
    """,
        unsafe_allow_html=True,
    )


# 注意：上面的注释是样式注入点，AI生成的CSS样式将插入到这里

# {{UI_LAYOUT_INJECTION_POINT}}
# 注意：上面的注释是UI布局注入点，AI生成的UI布局代码将插入到这里


def main():
    """主函数 - 使用核心逻辑和AI生成的UI"""
    try:
        # 初始化核心应用
        app_core = VisionAppCore()

        # 获取配置
        config = app_core.get_sidebar_config()
        if not config:
            st.stop()

        # 设置现代化主题
        setup_modern_theme()

        # {{MAIN_UI_INJECTION_POINT}}

        # AI生成的主UI逻辑
        tab1, tab2, tab3 = st.tabs(["📸 图像分析", "⚙️ 高级设置", "📊 分析历史"])

        with tab1:
            # 主分析页面布局
            col1, col2 = st.columns([1.2, 0.8], gap="large")

            with col1:
                # 图像上传和预览区域
                uploaded_file = st.file_uploader(
                    "选择图像", type=["jpg", "jpeg", "png", "webp"]
                )

                processed_image = None
                if uploaded_file:
                    processed_image = app_core.process_uploaded_image(uploaded_file)
                    if processed_image:
                        st.image(
                            processed_image,
                            caption="图像预览",
                            use_container_width=True,
                        )

            with col2:
                # 分析控制面板
                analysis_templates = app_core.get_analysis_templates()
                template_choice = st.selectbox(
                    "选择分析模板", list(analysis_templates.keys())
                )

                if template_choice == "自定义":
                    user_prompt = st.text_area("自定义分析需求", height=100)
                else:
                    user_prompt = st.text_area(
                        "分析需求",
                        value=analysis_templates[template_choice],
                        height=100,
                    )

                if st.button(
                    "🚀 开始分析", type="primary", disabled=not processed_image
                ):
                    result = app_core.perform_analysis_with_history(
                        processed_image, user_prompt, config
                    )
                    if result:
                        st.markdown("### 🎯 分析结果")
                        st.markdown(result)

        with tab2:
            # 高级设置页面
            st.subheader("高级设置")
            st.info("高级设置功能")

        with tab3:
            # 分析历史页面
            app_core.manage_analysis_history()

    except Exception as e:
        st.error(f"应用启动失败: {str(e)}")
        st.info("💡 请检查配置文件和依赖是否正确安装")


if __name__ == "__main__":
    main()
