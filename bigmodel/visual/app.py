"""AI对话助手 - Streamlit版本

基于SiliconFlow API的简单聊天界面
"""

import streamlit as st
import sys
import os
import requests
from pathlib import Path

# 添加父目录到路径，以便导入utils模块
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools.config_manager import ConfigManager
from tools.llm_client import LLMClientFactory
from tools.document_processor import DocumentProcessor
from tools.vector_store import create_vector_store_from_config
from tools.prompt_manager import create_prompt_manager_from_config


def load_winter_theme():
    """加载冬天主题CSS样式 - 仅修改颜色和视觉效果，不影响布局"""
    css = """
    <style>
    /* 导入字体 */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    /* 整体背景颜色 - 冬天蓝白渐变 */
    .stApp {
        background: linear-gradient(135deg, #e3f2fd 0%, #bbdefb 30%, #90caf9 70%, #64b5f6 100%) !important;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    /* 主内容区域背景 */
    .main .block-container {
        background: rgba(255, 255, 255, 0.95) !important;
        border: 2px solid rgba(33, 150, 243, 0.2) !important;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1), 0 0 20px rgba(255, 255, 255, 0.3) !important;
        backdrop-filter: blur(10px);
    }
    
    /* 标题颜色 - 冬天蓝色 */
    .main h1 {
        color: #0d47a1 !important;
        text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.1), 0 0 10px rgba(255, 255, 255, 0.5);
        background: linear-gradient(45deg, #0d47a1, #1976d2, #42a5f5) !important;
        -webkit-background-clip: text !important;
        -webkit-text-fill-color: transparent !important;
        background-clip: text !important;
    }
    
    /* 副标题颜色 */
    .main .caption {
        color: #1565c0 !important;
        text-shadow: 0 0 5px rgba(255, 255, 255, 0.5);
    }
    
    /* 聊天消息样式 - 冬天主题颜色 */
    .stChatMessage {
        border: 1px solid rgba(33, 150, 243, 0.2) !important;
        background: rgba(255, 255, 255, 0.9) !important;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05), 0 0 10px rgba(255, 255, 255, 0.3) !important;
    }
    
    /* 用户消息 - 冬天蓝色 */
    .stChatMessage[data-testid="user-message"] {
        background: linear-gradient(135deg, #e3f2fd 0%, #bbdefb 100%) !important;
        border-left: 4px solid #2196f3 !important;
        box-shadow: 0 4px 12px rgba(33, 150, 243, 0.2) !important;
    }
    
    /* AI助手消息 - 冬天紫色 */
    .stChatMessage[data-testid="assistant-message"] {
        background: linear-gradient(135deg, #f3e5f5 0%, #e1bee7 100%) !important;
        border-left: 4px solid #9c27b0 !important;
        box-shadow: 0 4px 12px rgba(156, 39, 176, 0.2) !important;
    }
    
    /* 侧边栏背景 - 冬天主题 */
    .css-1d391kg {
        background: linear-gradient(180deg, #f8f9ff 0%, #e8eaf6 50%, #c5cae9 100%) !important;
        border-right: 3px solid #9fa8da !important;
    }
    
    /* 侧边栏文字颜色 */
    .css-1d391kg .css-1v0mbdj {
        color: #1a237e !important;
    }
    
    /* 侧边栏标题颜色 */
    .css-1d391kg h1, .css-1d391kg h2, .css-1d391kg h3 {
        color: #1a237e !important;
        text-shadow: 0 0 5px rgba(255, 255, 255, 0.5);
    }
    
    /* 按钮样式 - 冬天蓝色 */
    .stButton > button {
        background: linear-gradient(135deg, #42a5f5 0%, #2196f3 100%) !important;
        color: white !important;
        border: none !important;
        box-shadow: 0 4px 12px rgba(33, 150, 243, 0.3) !important;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        background: linear-gradient(135deg, #2196f3 0%, #1976d2 100%) !important;
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(33, 150, 243, 0.4) !important;
    }
    
    /* 输入框样式 - 冬天主题 */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea {
        border: 2px solid #bbdefb !important;
        background: rgba(255, 255, 255, 0.95) !important;
        transition: all 0.3s ease;
    }
    
    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {
        border-color: #2196f3 !important;
        box-shadow: 0 0 15px rgba(33, 150, 243, 0.3) !important;
        background: white !important;
    }
    
    /* 选择框样式 - 冬天主题 */
    .stSelectbox > div > div {
        border: 2px solid #bbdefb !important;
        background: rgba(255, 255, 255, 0.95) !important;
    }
    
    .stSelectbox > div > div:focus-within {
        border-color: #2196f3 !important;
        box-shadow: 0 0 15px rgba(33, 150, 243, 0.3) !important;
    }
    
    /* 滑块样式 - 冬天蓝色 */
    .stSlider > div > div > div > div {
        background: linear-gradient(90deg, #90caf9, #42a5f5) !important;
    }
    
    .stSlider > div > div > div > div > div {
        background: white !important;
        border: 3px solid #2196f3 !important;
        box-shadow: 0 2px 8px rgba(33, 150, 243, 0.3) !important;
    }
    
    /* 成功消息 - 冬天主题 */
    .stSuccess {
        background: linear-gradient(135deg, #c8e6c9, #a5d6a7) !important;
        color: #1b5e20 !important;
        border-left: 4px solid #4caf50 !important;
    }
    
    /* 错误消息 - 冬天主题 */
    .stError {
        background: linear-gradient(135deg, #ffcdd2, #ef9a9a) !important;
        color: #c62828 !important;
        border-left: 4px solid #f44336 !important;
    }
    
    /* 警告消息 - 冬天主题 */
    .stWarning {
        background: linear-gradient(135deg, #fff3e0, #ffe0b2) !important;
        color: #e65100 !important;
        border-left: 4px solid #ff9800 !important;
    }
    
    /* 信息消息 - 冬天主题 */
    .stInfo {
        background: linear-gradient(135deg, #e1f5fe, #b3e5fc) !important;
        color: #01579b !important;
        border-left: 4px solid #2196f3 !important;
    }
    
    /* 指标容器 - 冬天主题 */
    .stMetric {
        background: rgba(255, 255, 255, 0.9) !important;
        border: 2px solid rgba(33, 150, 243, 0.2) !important;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05), 0 0 10px rgba(255, 255, 255, 0.3) !important;
        transition: all 0.3s ease;
    }
    
    .stMetric:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(33, 150, 243, 0.2), 0 0 15px rgba(255, 255, 255, 0.5) !important;
    }
    
    /* 文件上传器 - 冬天主题 */
    .stFileUploader > div > div {
        border: 2px dashed #42a5f5 !important;
        background: linear-gradient(135deg, rgba(33, 150, 243, 0.05), rgba(144, 202, 249, 0.05)) !important;
        transition: all 0.3s ease;
    }
    
    .stFileUploader > div > div:hover {
        border-color: #2196f3 !important;
        background: linear-gradient(135deg, rgba(33, 150, 243, 0.1), rgba(144, 202, 249, 0.1)) !important;
        transform: scale(1.02);
    }
    
    /* 进度条 - 冬天蓝色 */
    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, #42a5f5, #2196f3) !important;
    }
    
    /* 聊天输入框 - 冬天主题 */
    .stChatInputContainer > div {
        border: 2px solid #90caf9 !important;
        background: rgba(255, 255, 255, 0.95) !important;
        box-shadow: 0 4px 12px rgba(33, 150, 243, 0.2), 0 0 10px rgba(255, 255, 255, 0.3) !important;
        transition: all 0.3s ease;
    }
    
    .stChatInputContainer > div:focus-within {
        border-color: #2196f3 !important;
        box-shadow: 0 6px 16px rgba(33, 150, 243, 0.3), 0 0 15px rgba(255, 255, 255, 0.5) !important;
        transform: translateY(-2px);
    }
    
    /* 展开器 - 冬天主题 */
    .streamlit-expanderHeader {
        background: rgba(33, 150, 243, 0.1) !important;
        border: 2px solid rgba(33, 150, 243, 0.2) !important;
        transition: all 0.3s ease;
    }
    
    .streamlit-expanderHeader:hover {
        background: rgba(33, 150, 243, 0.2) !important;
        border-color: rgba(33, 150, 243, 0.4) !important;
    }
    
    /* 冬天主题的微妙动画 */
    @keyframes winterGlow {
        0%, 100% { 
            filter: brightness(1);
        }
        50% { 
            filter: brightness(1.05);
        }
    }
    
    .stApp {
        animation: winterGlow 8s ease-in-out infinite;
    }
    """


def init_session_state():
    """初始化会话状态"""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "config" not in st.session_state:
        st.session_state.config = ConfigManager()
    if "client" not in st.session_state:
        st.session_state.client = LLMClientFactory.create_client(
            st.session_state.config
        )
    if "document_processor" not in st.session_state:
        st.session_state.document_processor = DocumentProcessor()
    if "vector_store" not in st.session_state:
        # 延迟初始化向量存储器（因为比较耗时）
        st.session_state.vector_store = None
    if "prompt_manager" not in st.session_state:
        st.session_state.prompt_manager = create_prompt_manager_from_config(
            st.session_state.config
        )
    if "knowledge_base_ready" not in st.session_state:
        # 检查是否启用了知识库功能
        kb_enabled = (
            st.session_state.config.get("knowledge_base", {})
            .get("enabled", {})
            .get("value", True)
        )
        # 检查是否存在已有的向量数据库文件
        if kb_enabled and check_existing_vector_store():
            # 自动加载已有的向量数据库
            try:
                st.session_state.vector_store = create_vector_store_from_config(
                    st.session_state.config
                )
                st.session_state.knowledge_base_ready = True
            except Exception:
                st.session_state.knowledge_base_ready = False
        else:
            st.session_state.knowledge_base_ready = False


def save_history_to_backend(user_input: str, ai_result: str, comment: str = None):
    """保存对话历史到后端服务

    Args:
        user_input: 用户输入的内容
        ai_result: AI生成的回复
        comment: 可选的备注信息
    """
    try:
        url = "http://127.0.0.1:12340/api/history/history/"
        data = {
            "input": user_input,
            "result": ai_result,
        }
        if comment:
            data["comment"] = comment

        response = requests.post(url, data=data, timeout=10)
        if response.status_code == 201:
            return True
        else:
            print(f"保存历史记录失败: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"保存历史记录异常: {str(e)}")
        return False


def display_chat_history():
    """显示聊天历史"""
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])


def init_vector_store():
    """初始化向量存储器"""
    if st.session_state.vector_store is None:
        with st.spinner("初始化知识库..."):
            try:
                st.session_state.vector_store = create_vector_store_from_config(
                    st.session_state.config
                )
                st.session_state.knowledge_base_ready = True
                return True
            except Exception as e:
                st.error(f" 知识库初始化失败: {e}")
                return False
    return True


def check_existing_vector_store():
    """检查是否存在已有的向量数据库"""
    try:
        vector_config = st.session_state.config.get_vector_config()
        index_path = vector_config.get("index_path", "./vector_index")

        # 检查关键文件是否存在
        index_file = Path(index_path) / "index.faiss"
        metadata_file = Path(index_path) / "metadata.json"

        return index_file.exists() and metadata_file.exists()
    except Exception:
        return False


def knowledge_base_sidebar():
    """知识库管理侧边栏"""
    st.sidebar.header("知识库管理")

    # 检查知识库是否启用
    kb_enabled = (
        st.session_state.config.get("knowledge_base", {})
        .get("enabled", {})
        .get("value", True)
    )

    if not kb_enabled:
        st.sidebar.info("知识库功能已禁用")
        return

    # 显示知识库状态
    if st.session_state.knowledge_base_ready:
        st.sidebar.success("知识库已就绪")
    else:
        st.sidebar.warning("知识库未初始化")
        if st.sidebar.button("初始化知识库"):
            init_vector_store()

    if st.session_state.knowledge_base_ready and st.session_state.vector_store:
        # 显示知识库统计
        stats = st.session_state.vector_store.get_stats()
        st.sidebar.metric("📄 文档数量", stats.get("total_documents", 0))
        st.sidebar.metric("🔢 向量数量", stats.get("total_vectors", 0))

        # 文件上传
        st.sidebar.subheader("上传文档")
        uploaded_files = st.sidebar.file_uploader(
            "选择文档文件",
            type=["txt", "md", "pdf", "docx"],
            accept_multiple_files=True,
            help="支持 TXT、Markdown、PDF、Word 文档",
        )

        if uploaded_files:
            if st.sidebar.button("处理并添加到知识库"):
                process_uploaded_files(uploaded_files)

        # 知识库管理
        if stats.get("source_files"):
            st.sidebar.subheader("📋 已有文档")
            for filename, count in stats["source_files"].items():
                col1, col2 = st.sidebar.columns([3, 1])
                col1.text(f"{filename} ({count}块)")
                if col2.button("删除", key=f"delete_{filename}"):
                    delete_document(filename)

        # 清空知识库
        if st.sidebar.button("清空知识库", type="secondary"):
            clear_knowledge_base()


def process_uploaded_files(uploaded_files):
    """处理上传的文件"""
    progress_bar = st.sidebar.progress(0)
    status_text = st.sidebar.empty()

    total_files = len(uploaded_files)

    for i, uploaded_file in enumerate(uploaded_files):
        try:
            # 更新进度
            progress = (i + 1) / total_files
            progress_bar.progress(progress)
            status_text.text(f"处理 {uploaded_file.name}...")

            # 读取文件内容
            file_content = uploaded_file.read()

            # 处理文档
            chunks = st.session_state.document_processor.process_uploaded_file(
                file_content, uploaded_file.name
            )

            # 添加到向量数据库
            if chunks:
                st.session_state.vector_store.add_documents(chunks)
                st.sidebar.success(f"{uploaded_file.name} 已添加 ({len(chunks)} 块)")
            else:
                st.sidebar.warning(f"{uploaded_file.name} 未提取到内容")

        except Exception as e:
            st.sidebar.error(f"处理 {uploaded_file.name} 失败: {e}")

    # 清理进度显示
    progress_bar.empty()
    status_text.empty()

    # 刷新页面以更新统计信息
    st.rerun()


def delete_document(filename):
    """删除指定文档"""
    try:
        success = st.session_state.vector_store.remove_documents_by_source(filename)
        if success:
            st.sidebar.success(f"已删除 {filename}")
            st.rerun()
        else:
            st.sidebar.error(f"删除 {filename} 失败")
    except Exception as e:
        st.sidebar.error(f"删除失败: {e}")


def clear_knowledge_base():
    """清空知识库"""
    try:
        st.session_state.vector_store.clear_index()
        st.sidebar.success("知识库已清空")
        st.rerun()
    except Exception as e:
        st.sidebar.error(f"清空失败: {e}")


def sidebar_config():
    """侧边栏配置"""
    with st.sidebar:
        # 知识库管理
        knowledge_base_sidebar()

        st.divider()

        # 模型配置
        st.header("模型配置")

        # 模型选择
        available_models = st.session_state.client.get_models()
        current_model = st.session_state.config.get_current_model()

        selected_model = st.selectbox(
            "选择模型",
            available_models,
            index=available_models.index(current_model)
            if current_model in available_models
            else 0,
            key="selected_model",
        )

        # 提示词模板配置
        st.subheader("提示词模板")

        # 模板选择
        available_templates = st.session_state.prompt_manager.get_template_names()
        current_template = st.session_state.prompt_manager.current_template_name

        selected_template = st.selectbox(
            "选择模板类型",
            available_templates,
            index=available_templates.index(current_template)
            if current_template in available_templates
            else 0,
            key="selected_template",
            help="选择不同的提示词模板以适应不同的使用场景",
        )

        # 更新当前模板
        if selected_template != st.session_state.prompt_manager.current_template_name:
            st.session_state.prompt_manager.set_current_template(selected_template)

        # 动态显示模板的用户变量配置
        template_info = st.session_state.prompt_manager.get_current_template_info()
        user_variables = template_info.get("user_variables", {})

        if user_variables:
            st.subheader(f"{template_info.get('name', '模板配置')}")
            st.write(template_info.get("description", ""))

            # 初始化用户模板变量存储
            if "user_template_vars" not in st.session_state:
                st.session_state.user_template_vars = {}

            # 动态生成配置界面
            for var_name, var_config in user_variables.items():
                var_type = var_config.get("type", "text")
                label = var_config.get("label", var_name)
                placeholder = var_config.get("placeholder", "")
                required = var_config.get("required", False)
                help_text = var_config.get("help", "")

                # 获取当前值
                current_value = st.session_state.user_template_vars.get(var_name, "")
                if not current_value and "default" in var_config:
                    current_value = var_config["default"]

                # 根据类型创建不同的输入控件
                if var_type == "select":
                    options = var_config.get("options", [])
                    if options:
                        index = 0
                        if current_value in options:
                            index = options.index(current_value)
                        value = st.selectbox(
                            label,
                            options,
                            index=index,
                            help=help_text,
                            key=f"user_var_{var_name}",
                        )
                        st.session_state.user_template_vars[var_name] = value
                elif var_type == "textarea":
                    value = st.text_area(
                        label,
                        value=current_value,
                        placeholder=placeholder,
                        help=help_text,
                        key=f"user_var_{var_name}",
                    )
                    st.session_state.user_template_vars[var_name] = value
                else:  # text input
                    value = st.text_input(
                        label,
                        value=current_value,
                        placeholder=placeholder,
                        help=help_text,
                        key=f"user_var_{var_name}",
                    )
                    st.session_state.user_template_vars[var_name] = value

                # 检查必填字段
                if required and not value.strip():
                    st.warning(f"WARNING: {label} 是必填字段")

            # 显示预览按钮
            if st.button("📖 预览提示词", help="查看根据当前配置生成的提示词"):
                try:
                    sample_context = "这里是知识库检索到的相关内容示例..."
                    sample_question = "这是用户提出的问题示例"

                    preview = st.session_state.prompt_manager.render_rag_prompt(
                        context=sample_context, question=sample_question
                    )

                    with st.expander("系统提示词", expanded=True):
                        st.code(preview.get("system", ""), language="text")

                    with st.expander("用户提示词", expanded=False):
                        st.code(preview.get("user", ""), language="text")

                except Exception as e:
                    st.error(f"预览生成失败: {e}")

        # 用户设置参数
        st.subheader("回答设置")

        # 获取当前用户设置
        user_settings = st.session_state.config.get_prompt_config().get(
            "user_settings", {}
        )

        # 回答风格
        response_style_options = user_settings.get("response_style", {}).get(
            "options", ["专业准确"]
        )
        current_response_style = user_settings.get("response_style", {}).get(
            "value", "专业准确"
        )

        response_style = st.selectbox(
            "回答风格",
            response_style_options,
            index=response_style_options.index(current_response_style)
            if current_response_style in response_style_options
            else 0,
            key="response_style",
            help="选择AI回答的整体风格",
        )

        # 语言风格
        language_style_options = user_settings.get("language_style", {}).get(
            "options", ["正式"]
        )
        current_language_style = user_settings.get("language_style", {}).get(
            "value", "正式"
        )

        language_style = st.selectbox(
            "语言风格",
            language_style_options,
            index=language_style_options.index(current_language_style)
            if current_language_style in language_style_options
            else 0,
            key="language_style",
            help="选择AI使用的语言表达风格",
        )

        # 详细程度
        detail_level_options = user_settings.get("detail_level", {}).get(
            "options", ["适中"]
        )
        current_detail_level = user_settings.get("detail_level", {}).get(
            "value", "适中"
        )

        detail_level = st.selectbox(
            "详细程度",
            detail_level_options,
            index=detail_level_options.index(current_detail_level)
            if current_detail_level in detail_level_options
            else 0,
            key="detail_level",
            help="控制回答的详细程度",
        )

        # 是否包含示例
        include_examples = st.checkbox(
            "包含示例",
            value=user_settings.get("include_examples", {}).get("value", True),
            key="include_examples",
            help="在回答中包含具体示例",
        )

        # 是否引用来源
        cite_sources = st.checkbox(
            "引用来源",
            value=user_settings.get("cite_sources", {}).get("value", True),
            key="cite_sources",
            help="在回答中标明信息来源",
        )

        # 更新配置（如果有变化）
        if (
            response_style != current_response_style
            or language_style != current_language_style
            or detail_level != current_detail_level
            or include_examples
            != user_settings.get("include_examples", {}).get("value", True)
            or cite_sources != user_settings.get("cite_sources", {}).get("value", True)
        ):
            # 更新配置
            st.session_state.config.config["prompts"]["user_settings"][
                "response_style"
            ]["value"] = response_style
            st.session_state.config.config["prompts"]["user_settings"][
                "language_style"
            ]["value"] = language_style
            st.session_state.config.config["prompts"]["user_settings"]["detail_level"][
                "value"
            ] = detail_level
            st.session_state.config.config["prompts"]["user_settings"][
                "include_examples"
            ]["value"] = include_examples
            st.session_state.config.config["prompts"]["user_settings"]["cite_sources"][
                "value"
            ] = cite_sources

        # 模板预览
        if st.button("预览模板"):
            preview = st.session_state.prompt_manager.get_template_preview(
                selected_template
            )
            if "error" not in preview:
                st.text_area("系统提示词", preview["system"], height=100, disabled=True)
                st.text_area("用户提示词", preview["user"], height=100, disabled=True)
            else:
                st.error(preview["error"])

        # 参数配置
        st.subheader("生成参数")
        temperature = st.slider(
            "温度 (Temperature)",
            min_value=0.0,
            max_value=1.0,
            value=st.session_state.config.get_temperature(),
            step=0.1,
            help="控制回答的随机性，越高越有创意",
        )

        max_tokens = st.slider(
            "最大令牌数",
            min_value=100,
            max_value=4000,
            value=st.session_state.config.get_max_tokens(),
            step=100,
            help="控制回答的最大长度",
        )

        # API状态检查
        st.subheader("连接状态")
        if st.button("测试连接"):
            with st.spinner("测试中..."):
                if st.session_state.client.test_connection(model=selected_model):
                    st.success("API连接正常")
                else:
                    st.error("API连接失败")

        # 清空聊天记录
        if st.button("清空对话"):
            st.session_state.messages = []
            st.rerun()

        return selected_model, temperature, max_tokens


def main():
    """主应用函数"""
    # 页面配置
    st.set_page_config(
        page_title="AI助手",
        page_icon="❄️",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    # 加载冬天主题CSS
    load_winter_theme()

    # 初始化
    init_session_state()

    # 标题
    st.title("AI对话助手")
    st.caption("基于SiliconFlow平台的智能聊天工具")

    # 侧边栏配置
    selected_model, temperature, max_tokens = sidebar_config()

    # 主聊天区域
    chat_container = st.container()

    with chat_container:
        # 显示聊天历史
        display_chat_history()

        # 用户输入
        user_input = st.chat_input("❄️ 在这个宁静的冬日里，请输入您的问题... ⭐")

        if user_input:
            # 添加用户消息到历史
            st.session_state.messages.append({"role": "user", "content": user_input})

            # 显示用户消息
            with st.chat_message("user"):
                st.write(user_input)

            # 生成AI回复
            with st.chat_message("assistant"):
                with st.spinner("❄️ AI正在冬日的宁静中思考... ⭐"):
                    try:
                        # RAG检索增强生成
                        kb_enabled = (
                            st.session_state.config.get("knowledge_base", {})
                            .get("enabled", {})
                            .get("value", True)
                        )
                        if (
                            kb_enabled
                            and st.session_state.knowledge_base_ready
                            and st.session_state.vector_store
                        ):
                            # 1. 从知识库检索相关内容
                            with st.spinner("搜索知识库..."):
                                search_results = st.session_state.vector_store.search(
                                    user_input, top_k=3
                                )

                            if search_results:
                                # 2. 构建带上下文的提示词
                                context_text = "\n".join(
                                    [
                                        f"文档片段{i + 1}（来源：{doc['source_file']}）：\n{doc['text']}"
                                        for i, doc in enumerate(search_results)
                                    ]
                                )

                                # 3. 使用提示词模板生成RAG提示词
                                try:
                                    rendered_prompts = st.session_state.prompt_manager.render_rag_prompt(
                                        context=context_text, question=user_input
                                    )

                                    # 构建消息列表
                                    messages = []
                                    if rendered_prompts["system"].strip():
                                        messages.append(
                                            {
                                                "role": "system",
                                                "content": rendered_prompts["system"],
                                            }
                                        )
                                    messages.append(
                                        {
                                            "role": "user",
                                            "content": rendered_prompts["user"],
                                        }
                                    )

                                except Exception as e:
                                    st.warning(f"提示词模板渲染失败，使用默认模板: {e}")
                                    # 回退到默认提示词
                                    rag_prompt = f"""请基于以下知识库内容回答用户问题。如果知识库中没有相关信息，请明确说明并提供一般性回答。

知识库内容：
{context_text}

用户问题：{user_input}

请根据知识库内容给出准确、有帮助的回答："""
                                    messages = [{"role": "user", "content": rag_prompt}]

                                # 显示检索到的相关内容（可选）
                                with st.expander("知识库检索结果", expanded=False):
                                    for i, doc in enumerate(search_results, 1):
                                        st.write(
                                            f"**片段{i}** (来源: {doc['source_file']})"
                                        )
                                        st.write(
                                            doc["text"][:200] + "..."
                                            if len(doc["text"]) > 200
                                            else doc["text"]
                                        )
                                        st.divider()
                            else:
                                # 没有找到相关内容，使用普通对话
                                st.info("知识库中未找到相关内容，将提供一般性回答")
                                messages = [
                                    {"role": msg["role"], "content": msg["content"]}
                                    for msg in st.session_state.messages
                                ]
                        else:
                            # 知识库未就绪，使用普通对话
                            messages = [
                                {"role": msg["role"], "content": msg["content"]}
                                for msg in st.session_state.messages
                            ]

                        # 调用LLM生成回答
                        response = st.session_state.client.chat(
                            messages=messages,
                            model=selected_model,
                            temperature=temperature,
                            max_tokens=max_tokens,
                        )

                        ai_response = response["choices"][0]["message"]["content"]
                        st.write(ai_response)

                        # 添加AI回复到历史
                        st.session_state.messages.append(
                            {"role": "assistant", "content": ai_response}
                        )

                        # 保存对话历史到后端
                        save_history_to_backend(user_input, ai_response)

                        # 显示使用信息
                        usage = st.session_state.client.get_usage_info(response)
                        if usage:
                            st.caption(f"令牌使用: {usage.get('total_tokens', 'N/A')}")

                    except Exception as e:
                        error_msg = str(e)
                        st.error(f"请求失败: {error_msg}")

                        # 根据错误类型提供不同的建议
                        if "超时" in error_msg or "timeout" in error_msg.lower():
                            st.info("网络超时建议：")
                            st.write("- 检查网络连接是否稳定")
                            st.write("- 尝试切换到其他模型")
                            st.write("- 稍后重试或重新提交问题")
                        elif "密钥" in error_msg or "401" in error_msg:
                            st.info("🔑 API密钥问题：")
                            st.write("- 请检查配置中的API密钥是否正确")
                            st.write("- 确认SiliconFlow账户余额充足")
                        elif "429" in error_msg:
                            st.info("请求频率限制：")
                            st.write("- 请等待几秒钟后重试")
                            st.write("- 降低请求频率")
                        else:
                            st.info("通用建议：")
                            st.write("- 检查网络连接")
                            st.write("- 尝试重新启动应用")
                            st.write("- 切换到其他模型试试")

                        # 添加重试按钮
                        if st.button(
                            "重试此请求",
                            key=f"retry_{len(st.session_state.messages)}",
                        ):
                            st.rerun()


if __name__ == "__main__":
    main()
