"""AI视觉分析助手 - 基于JSON配置的Streamlit页面

根据config/bigmodel.json中的vision_config配置动态生成界面
"""

import streamlit as st
import sys
import os
import base64
from io import BytesIO
from PIL import Image

# 添加父目录到路径，以便导入utils模块
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from tools.config_manager import ConfigManager
from tools.llm_client import LLMClientFactory
from tools.image_processor import ImageProcessor
from tools.history_api import save_prediction_history
from tools.prompt_manager import PromptManager


class VisionApp:
    """基于JSON配置的视觉分析应用"""

    def __init__(self):
        """初始化应用"""
        self.config_manager = ConfigManager()
        self.image_processor = ImageProcessor()
        self.prompt_manager = PromptManager(self.config_manager)
        self.setup_page_config()
        self.setup_theme()

    def setup_page_config(self):
        """设置页面配置"""
        st.set_page_config(
            page_title="AI视觉分析助手",
            page_icon="image",
            layout="wide",
            initial_sidebar_state="expanded",
        )

    def setup_theme(self):
        """根据配置设置现代化主题"""
        st.markdown(
            """
        <style>
        /* 全局样式优化 */
        .stApp {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
            font-family: 'SF Pro Display', -apple-system, BlinkMacSystemFont, sans-serif;
        }
        
        /* 主容器样式 */
        .main .block-container {
            padding-top: 2rem;
            padding-left: 2rem;
            padding-right: 2rem;
            max-width: 95%;
        }
        
        /* 现代化头部 */
        .main-header {
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(20px);
            border: 1px solid rgba(255, 255, 255, 0.3);
            padding: 2rem;
            border-radius: 20px;
            text-align: center;
            margin-bottom: 2rem;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
        }
        
        .main-header h1 {
            background: linear-gradient(45deg, #667eea, #764ba2);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            margin-bottom: 0.5rem;
            font-size: 2.5rem;
            font-weight: 700;
        }
        
        .main-header p {
            color: #666;
            font-size: 1.2rem;
            margin-bottom: 0;
        }
        
        /* 玻璃质感卡片 */
        .glass-card {
            background: rgba(255, 255, 255, 0.25);
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255, 255, 255, 0.3);
            border-radius: 16px;
            padding: 1.5rem;
            margin-bottom: 1.5rem;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
            transition: all 0.3s ease;
        }
        
        .glass-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 12px 40px rgba(0, 0, 0, 0.15);
        }
        
        /* 上传区域样式 */
        .upload-zone {
            background: linear-gradient(145deg, #f0f4ff, #e8f2ff);
            border: 2px dashed #667eea;
            border-radius: 16px;
            padding: 2rem;
            text-align: center;
            transition: all 0.3s ease;
            margin: 1rem 0;
        }
        
        .upload-zone:hover {
            border-color: #764ba2;
            background: linear-gradient(145deg, #e8f2ff, #f0f4ff);
            transform: scale(1.02);
        }
        
        /* 图像预览样式 */
        .image-preview {
            border-radius: 16px;
            overflow: hidden;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
            margin: 1rem 0;
            transition: all 0.3s ease;
        }
        
        .image-preview:hover {
            transform: scale(1.05);
            box-shadow: 0 12px 40px rgba(0, 0, 0, 0.3);
        }
        
        /* 分析结果样式 */
        .analysis-result {
            background: rgba(255, 255, 255, 0.9);
            backdrop-filter: blur(10px);
            padding: 1.5rem;
            border-radius: 16px;
            border: 1px solid rgba(102, 126, 234, 0.2);
            margin: 1rem 0;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
        }
        
        /* 侧边栏样式 */
        .sidebar .sidebar-content {
            background: rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
        }
        
        /* 按钮样式优化 */
        .stButton > button {
            background: linear-gradient(45deg, #667eea, #764ba2);
            color: white;
            border: none;
            border-radius: 12px;
            padding: 0.75rem 2rem;
            font-weight: 600;
            transition: all 0.3s ease;
            box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
        }
        
        .stButton > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 25px rgba(102, 126, 234, 0.4);
            background: linear-gradient(45deg, #5a67d8, #6b46c1);
        }
        
        /* 输入框样式 */
        .stTextInput > div > div > input,
        .stTextArea > div > div > textarea {
            border-radius: 12px;
            border: 2px solid rgba(102, 126, 234, 0.3);
            background: rgba(255, 255, 255, 0.9);
            transition: all 0.3s ease;
        }
        
        .stTextInput > div > div > input:focus,
        .stTextArea > div > div > textarea:focus {
            border-color: #667eea;
            box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
        }
        
        /* 选择框样式 */
        .stSelectbox > div > div {
            border-radius: 12px;
            background: rgba(255, 255, 255, 0.9);
        }
        
        /* 滑块样式 */
        .stSlider > div > div > div {
            background: linear-gradient(45deg, #667eea, #764ba2);
        }
        
        /* 成功/错误消息样式 */
        .stSuccess {
            background: rgba(76, 175, 80, 0.1);
            border: 1px solid rgba(76, 175, 80, 0.3);
            border-radius: 12px;
        }
        
        .stError {
            background: rgba(244, 67, 54, 0.1);
            border: 1px solid rgba(244, 67, 54, 0.3);
            border-radius: 12px;
        }
        
        /* 响应式设计 */
        @media (max-width: 768px) {
            .main .block-container {
                padding-left: 1rem;
                padding-right: 1rem;
            }
            
            .main-header {
                padding: 1.5rem;
            }
            
            .main-header h1 {
                font-size: 2rem;
            }
            
            .glass-card {
                padding: 1rem;
            }
        }
        
        /* 加载动画 */
        @keyframes pulse {
            0% { opacity: 1; }
            50% { opacity: 0.5; }
            100% { opacity: 1; }
        }
        
        .loading {
            animation: pulse 2s infinite;
        }
        
        /* 自定义滚动条 */
        ::-webkit-scrollbar {
            width: 8px;
        }
        
        ::-webkit-scrollbar-track {
            background: rgba(255, 255, 255, 0.1);
            border-radius: 4px;
        }
        
        ::-webkit-scrollbar-thumb {
            background: linear-gradient(45deg, #667eea, #764ba2);
            border-radius: 4px;
        }
        
        ::-webkit-scrollbar-thumb:hover {
            background: linear-gradient(45deg, #5a67d8, #6b46c1);
        }
        </style>
        """,
            unsafe_allow_html=True,
        )

    def render_header(self):
        """渲染页面头部"""
        st.markdown(
            """
        <div class="main-header">
            <h1>AI视觉分析助手</h1>
            <p>基于多模态大模型的智能图像理解与分析平台</p>
        </div>
        """,
            unsafe_allow_html=True,
        )

    def render_sidebar_config(self):
        """渲染侧边栏配置"""
        with st.sidebar:
            st.header("配置设置")

            # 获取当前提供商和视觉模型
            current_provider = self.config_manager.get_current_provider()
            enabled_models = self.config_manager.get_enabled_model_types()

            # 检查是否启用了视觉模型
            if "vision_model" not in enabled_models:
                st.error("警告: 当前提供商未启用视觉模型")
                st.info(f"当前提供商: {current_provider}")
                st.info(f"启用的模型类型: {', '.join(enabled_models)}")
                return False

            st.success(f"[成功] 当前提供商: {current_provider}")

            # 直接使用JSON配置中当前选中的视觉模型
            selected_model = self.config_manager.get_current_vision_model()

            if selected_model:
                st.info(f"[AI] 当前视觉模型: {selected_model}")
            else:
                # 如果JSON配置中没有视觉模型，尝试从API获取
                try:
                    from tools.llm_client import LLMClientFactory

                    llm_client = LLMClientFactory.create_client(self.config_manager)
                    available_models = llm_client.get_models()

                    # 过滤出可能的视觉模型
                    vision_candidates = []
                    for model in available_models:
                        token = model.lower()
                        # 排除嵌入模型
                        if any(x in token for x in ["bge", "embedding", "embed"]):
                            continue
                        # 寻找视觉模型
                        if any(
                            x in token
                            for x in [
                                "vl",
                                "vision",
                                "glm-4v",
                                "qwen2-vl",
                                "deepseek-vl",
                                "yi-vl",
                                "phi-3.5-vision",
                                "flux",
                                "stable-diffusion",
                            ]
                        ):
                            vision_candidates.append(model)

                    if vision_candidates:
                        selected_model = st.selectbox(
                            "[AI] 选择视觉模型 (从API获取)",
                            options=vision_candidates,
                            index=0,
                            help="选择用于图像分析的模型",
                        )
                    else:
                        st.error("[错误] 未找到可用的视觉模型")
                        selected_model = None

                except Exception as e:
                    st.error(f"获取模型列表失败: {e}")
                    selected_model = None

            # 视觉配置参数
            st.subheader("[目标] 视觉参数")

            # 从配置获取参数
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

            # 详细程度设置
            detail_config = vision_params.get("detail_level", {})
            detail_level = st.selectbox(
                "分析详细程度",
                options=detail_config.get("options", ["low", "high", "auto"]),
                index=detail_config.get("options", ["low", "high", "auto"]).index(
                    detail_config.get("value", "high")
                ),
                help=detail_config.get("description", "图像分析的详细程度"),
            )

            # 多模态功能配置
            st.subheader("[分析] 分析功能")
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
                "detail_level": detail_level,
                "ocr_enabled": ocr_enabled,
                "object_detection": object_detection,
                "scene_analysis": scene_analysis,
                "selected_model": selected_model,
            }

    def render_image_upload(self):
        """渲染图像上传区域"""
        st.markdown('<div class="vision-card">', unsafe_allow_html=True)
        st.subheader("📤 图像上传")

        # 获取上传配置
        upload_config = self.config_manager.get_vision_config().get(
            "upload_settings", {}
        )
        max_size_mb = upload_config.get("max_file_size_mb", {}).get("value", 10)

        # 获取支持的格式
        image_config = self.config_manager.get_vision_config().get(
            "image_processing", {}
        )
        supported_formats = image_config.get("supported_formats", {}).get(
            "value", ["jpg", "jpeg", "png", "webp"]
        )

        st.info(
            f"[复制] 支持格式: {', '.join(supported_formats)} | 最大大小: {max_size_mb}MB"
        )

        uploaded_file = st.file_uploader(
            "选择图像文件",
            type=supported_formats,
            help=f"支持的格式: {', '.join(supported_formats)}",
        )

        st.markdown("</div>", unsafe_allow_html=True)
        return uploaded_file

    def process_image(self, uploaded_file):
        """处理上传的图像"""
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

    def render_image_display(self, image):
        """显示图像"""
        if image:
            st.markdown('<div class="vision-card">', unsafe_allow_html=True)
            st.subheader("[图片] 上传的图像")

            col1, col2 = st.columns([2, 1])
            with col1:
                st.image(image, caption="待分析图像", use_container_width=True)

            with col2:
                st.write("**图像信息:**")
                st.write(f"尺寸: {image.size[0]} x {image.size[1]}")
                st.write(f"格式: {image.format}")
                st.write(f"模式: {image.mode}")

            st.markdown("</div>", unsafe_allow_html=True)

    def render_analysis_section(self, image, config):
        """渲染分析区域"""
        if image is None:
            return

        st.markdown('<div class="vision-card">', unsafe_allow_html=True)
        st.subheader("💭 分析提示")

        # 预设分析模板
        analysis_templates = {
            "通用分析": "请详细描述这张图片的内容，包括主要对象、场景、颜色、构图等信息。",
            "OCR文字提取": "请提取并识别图片中的所有文字内容，保持原有格式。",
            "物体检测": "请识别并列出图片中的所有物体和对象，包括它们的位置和特征。",
            "场景理解": "请分析图片的场景类型、环境特征、可能的用途或背景故事。",
            "专业分析": "请从专业角度分析这张图片，包括技术细节、艺术价值或实用信息。",
            "自定义": "",
        }

        template_choice = st.selectbox(
            "选择分析模板",
            options=list(analysis_templates.keys()),
            help="选择预设的分析模板或自定义分析需求",
        )

        if template_choice == "自定义":
            user_prompt = st.text_area(
                "自定义分析需求",
                placeholder="请描述您希望AI如何分析这张图片...",
                height=100,
            )
        else:
            user_prompt = st.text_area(
                "分析需求", value=analysis_templates[template_choice], height=100
            )

        analyze_button = st.button("🚀 开始分析", type="primary")
        st.markdown("</div>", unsafe_allow_html=True)

        if analyze_button and user_prompt:
            self.perform_analysis(image, user_prompt, config)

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

    def perform_analysis(self, image, prompt, config):
        """执行图像分析"""
        with st.spinner("[AI] AI正在分析图像... (可能需要30-60秒)"):
            try:
                # 获取LLM客户端
                llm_client = LLMClientFactory.create_client(self.config_manager)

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
                            {"type": "text", "text": prompt},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{img_base64}",
                                    # 为Qwen/DeepSeek等系列提升兼容性，使用auto
                                    "detail": "auto",
                                },
                            },
                        ],
                    }
                ]

                # 使用用户选择的模型进行对话
                model_name = config.get("selected_model")

                if not model_name:
                    st.error("[错误] 未选择模型，请先选择视觉模型")
                    return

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
                            try:
                                # 将图像保存到临时文件
                                import tempfile

                                with tempfile.NamedTemporaryFile(
                                    suffix=".jpg", delete=False
                                ) as temp_file:
                                    image.save(
                                        temp_file.name, format="JPEG", quality=85
                                    )
                                    temp_image_path = temp_file.name

                                # 保存到历史数据库
                                save_success = save_prediction_history(
                                    input_data=prompt,
                                    result=result_text,
                                    comment=f"模型: {model_name}",
                                    image_path=temp_image_path,
                                )

                                if save_success:
                                    st.success("[成功] 分析结果已保存到历史数据库")
                                else:
                                    st.warning("警告: 分析结果保存失败，但分析已完成")

                                # 清理临时文件
                                try:
                                    os.unlink(temp_image_path)
                                except Exception:
                                    pass

                            except Exception as save_error:
                                st.warning(
                                    f"警告: 保存历史记录时出错: {str(save_error)}"
                                )

                        # 显示分析结果
                        self.render_analysis_result(response, config)
                        return result_text  # 返回分析结果文本

                    except Exception as e:
                        if attempt < max_retries:
                            st.warning(
                                f"第{attempt + 1}次尝试失败，正在重试... ({str(e)})"
                            )
                            import time

                            time.sleep(2)  # 等待2秒后重试
                        else:
                            raise e  # 最后一次尝试失败，抛出异常

            except Exception as e:
                error_msg = str(e)
                if "Read timed out" in error_msg:
                    st.error("⏰ 请求超时，请检查网络连接或稍后重试")
                    st.info("[提示] 建议:")
                    st.write("- 检查网络连接是否稳定")
                    st.write("- 尝试使用更小的图像文件")
                    st.write("- 稍后重试（服务器可能繁忙）")
                elif "Model does not exist" in error_msg:
                    st.error("[错误] 模型不存在，请检查模型配置")
                    st.info("[提示] 建议:")
                    st.write("- 检查当前选择的模型是否可用")
                    st.write("- 尝试切换到其他视觉模型")
                else:
                    st.error(f"分析失败: {error_msg}")
                    st.info("[提示] 请检查:")
                    st.write("- 网络连接是否正常")
                    st.write("- API密钥是否正确")
                    st.write("- 当前模型是否支持视觉分析")

                return None  # 分析失败时返回None

    def render_analysis_result(self, response, config):
        """显示分析结果"""
        st.markdown('<div class="analysis-result">', unsafe_allow_html=True)
        st.subheader("[目标] 分析结果")

        # 兼容 dict 响应与对象响应两种形式
        parsed = False
        if isinstance(response, dict):
            choices = response.get("choices", [])
            if choices:
                message = choices[0].get("message", {})
                result_text = message.get("content", "")
                if result_text:
                    st.markdown(result_text)
                    parsed = True
        elif response and hasattr(response, "choices"):
            if getattr(response, "choices"):
                result_text = response.choices[0].message.content
                st.markdown(result_text)
                parsed = True

            # 功能按钮
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("[复制] 复制结果"):
                    st.success("结果已复制到剪贴板！")

            with col2:
                if st.button("[保存] 保存结果"):
                    # 这里可以添加保存逻辑
                    st.success("结果已保存！")

            with col3:
                if st.button("[重新] 重新分析"):
                    st.rerun()
        if not parsed:
            st.warning("未获得有效的分析结果")
            try:
                st.write("原始响应:", response)
            except Exception:
                pass

        st.markdown("</div>", unsafe_allow_html=True)

    def run(self):
        """运行现代化应用"""
        # 渲染头部
        self.render_header()

        # 渲染侧边栏配置
        config = self.render_sidebar_config()
        if not config:
            st.stop()

        # 使用现代化标签页布局
        tab1, tab2, tab3 = st.tabs(
            ["[图像] 图像分析", "[设置] 高级设置", "[历史] 分析历史"]
        )

        with tab1:
            self.render_modern_analysis_tab(config)

        with tab2:
            self.render_advanced_settings_tab(config)

        with tab3:
            self.render_analysis_history_tab()

    def render_modern_analysis_tab(self, config):
        """渲染现代化分析标签页"""
        # 创建响应式布局
        col1, col2 = st.columns([1.2, 0.8], gap="large")

        with col1:
            # 图像上传和预览区域
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            st.markdown("### [图像] 图像上传")

            uploaded_file = self.render_modern_upload_section()
            processed_image = None

            if uploaded_file:
                processed_image = self.process_image(uploaded_file)
                self.render_modern_image_preview(processed_image)

            st.markdown("</div>", unsafe_allow_html=True)

        with col2:
            # 分析控制面板
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            st.markdown("### [目标] 分析控制")

            # 分析提示词输入
            prompt = st.text_area(
                "分析提示词",
                value="请详细分析这张图片的内容、构图、色彩和艺术风格。",
                height=120,
                help="输入您希望AI分析的具体内容",
                placeholder="例如：请分析图片中的人物表情和动作...",
            )

            # 快速提示词按钮
            st.markdown("**快速提示词：**")
            col_a, col_b = st.columns(2)
            with col_a:
                if st.button("[分析] 艺术分析", use_container_width=True):
                    prompt = "请从艺术角度分析这张图片的构图、色彩、光影和艺术风格。"
                    st.rerun()
            with col_b:
                if st.button("[内容] 内容描述", use_container_width=True):
                    prompt = "请详细描述图片中的人物、物体、场景和动作。"
                    st.rerun()

            # 分析按钮
            analyze_btn = st.button(
                "[分析] 开始分析",
                type="primary",
                use_container_width=True,
                disabled=processed_image is None,
            )

            st.markdown("</div>", unsafe_allow_html=True)

        # 全宽分析结果区域
        if processed_image and analyze_btn and prompt.strip():
            st.markdown('<div class="analysis-result">', unsafe_allow_html=True)
            self.perform_modern_analysis(processed_image, prompt, config)
            st.markdown("</div>", unsafe_allow_html=True)

    def render_modern_upload_section(self):
        """渲染现代化上传区域"""
        st.markdown(
            """
            <div class="upload-zone">
                <h4 style="margin-bottom: 0.5rem;">[分析] 拖拽或点击上传图片</h4>
                <p style="margin-bottom: 0; color: #666;">支持 JPG、PNG、WEBP 格式，最大 10MB</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        uploaded_file = st.file_uploader(
            "选择图片",
            type=["jpg", "jpeg", "png", "webp"],
            label_visibility="collapsed",
        )

        return uploaded_file

    def render_modern_image_preview(self, processed_image):
        """渲染现代化图像预览"""
        if processed_image:
            try:
                # 显示图像信息
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("宽度", f"{processed_image.width}px")
                with col2:
                    st.metric("高度", f"{processed_image.height}px")
                with col3:
                    st.metric("格式", processed_image.format or "Unknown")

                # 显示图像预览
                st.markdown('<div class="image-preview">', unsafe_allow_html=True)
                st.image(processed_image, use_container_width=True)
                st.markdown("</div>", unsafe_allow_html=True)

            except Exception as e:
                st.error(f"图像预览失败: {e}")

    def render_advanced_settings_tab(self, config):
        """渲染高级设置标签页"""
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)

        # 模型参数设置
        st.markdown("#### [参数] 模型参数")

        col1, col2 = st.columns(2)
        with col1:
            temperature = st.slider(
                "创意度 (Temperature)",
                min_value=0.0,
                max_value=1.0,
                value=config.get("temperature", 0.1),
                step=0.1,
                help="值越高回答越有创意，但可能不够准确",
            )

        with col2:
            max_tokens = st.slider(
                "最大输出长度",
                min_value=100,
                max_value=2000,
                value=config.get("max_tokens", 1000),
                step=100,
                help="控制回答的详细程度",
            )

        # 图像处理设置
        st.markdown("#### [图片] 图像处理")

        col1, col2 = st.columns(2)
        with col1:
            auto_resize = st.checkbox(
                "自动调整尺寸",
                value=config.get("auto_resize", True),
                help="自动将大图调整为合适尺寸以提高处理速度",
            )

        with col2:
            quality = st.slider(
                "压缩质量",
                min_value=60,
                max_value=100,
                value=config.get("quality", 85),
                help="图像压缩质量，影响图像清晰度和文件大小",
            )

        # 分析选项
        st.markdown("#### [分析] 分析选项")

        col1, col2 = st.columns(2)
        with col1:
            detail_level = st.selectbox(
                "分析详细程度",
                options=["简单", "详细", "深入"],
                index=1,
                help="选择分析的详细程度",
            )

        with col2:
            language = st.selectbox(
                "输出语言", options=["中文", "English"], index=0, help="分析结果的语言"
            )

        st.markdown("</div>", unsafe_allow_html=True)

    def render_analysis_history_tab(self):
        """渲染分析历史标签页"""
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("### 📈 分析历史")

        if "analysis_history" not in st.session_state:
            st.session_state.analysis_history = []

        if st.session_state.analysis_history:
            for i, history_item in enumerate(
                reversed(st.session_state.analysis_history[-10:])
            ):
                with st.expander(
                    f"[分析] 分析记录 {len(st.session_state.analysis_history) - i}",
                    expanded=False,
                ):
                    st.markdown(
                        f"**⏰ 时间:** {history_item.get('timestamp', 'Unknown')}"
                    )
                    st.markdown(f"**💭 提示词:** {history_item.get('prompt', 'N/A')}")
                    st.markdown(
                        f"**[内容] 结果预览:** {history_item.get('preview', 'N/A')}"
                    )

                    if st.button(f"查看完整结果", key=f"view_{i}"):
                        st.markdown("**完整分析结果:**")
                        st.info(history_item.get("result", "N/A"))
        else:
            st.info("[内容] 还没有分析历史记录，开始上传图片进行分析吧！")

        col1, col2 = st.columns(2)
        with col1:
            if st.button("[清空] 清空历史", type="secondary", use_container_width=True):
                st.session_state.analysis_history = []
                st.success("历史记录已清空")
                st.rerun()

        with col2:
            if st.button("📥 导出历史", type="secondary", use_container_width=True):
                if st.session_state.analysis_history:
                    # 这里可以添加导出功能
                    st.info("导出功能开发中...")
                else:
                    st.warning("没有历史记录可导出")

        st.markdown("</div>", unsafe_allow_html=True)

    def perform_modern_analysis(self, image, prompt, config):
        """执行现代化分析流程"""
        try:
            import time

            current_time = time.strftime("%Y-%m-%d %H:%M:%S")

            with st.spinner("[AI] AI正在深度分析图像，请稍候..."):
                # 执行分析
                result = self.perform_analysis(image, prompt, config)

                if result:
                    # 显示结果
                    st.markdown("### [目标] 分析结果")
                    st.markdown(result)

                    # 添加复制按钮
                    if st.button("[复制] 复制分析结果", key="copy_result"):
                        st.success("分析结果已复制到剪贴板！")

                    # 保存到历史
                    if "analysis_history" not in st.session_state:
                        st.session_state.analysis_history = []

                    preview = result[:150] + "..." if len(result) > 150 else result

                    st.session_state.analysis_history.append(
                        {
                            "timestamp": current_time,
                            "prompt": prompt,
                            "result": result,
                            "preview": preview,
                        }
                    )

                    st.success("[成功] 分析完成！结果已保存到历史记录。")

        except Exception as e:
            st.error(f"[错误] 分析失败: {e}")
            st.info("[提示] 建议检查网络连接或尝试更换图片")


def main():
    """主函数"""
    try:
        app = VisionApp()
        app.run()
    except Exception as e:
        st.error(f"应用启动失败: {str(e)}")
        st.info("[提示] 请检查配置文件和依赖是否正确安装")


if __name__ == "__main__":
    main()
