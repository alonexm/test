#!/usr/bin/env python3
"""提示词模板管理器

提供提示词模板的加载、渲染和管理功能
"""

from typing import Dict, List, Any, Optional
from tools.history_api import HistoryAPI


class PromptTemplate:
    """提示词模板类"""

    def __init__(
        self, name: str, system_prompt: str, user_prompt: str, variables: List[str]
    ):
        self.name = name
        self.system_prompt = system_prompt
        self.user_prompt = user_prompt
        self.variables = variables

    def render(self, **kwargs) -> Dict[str, str]:
        """渲染模板，替换变量

        Args:
            **kwargs: 变量值

        Returns:
            渲染后的system和user提示词
        """
        try:
            # 替换系统提示词中的变量
            system_rendered = self.system_prompt
            for var in self.variables:
                if var in kwargs:
                    placeholder = "{" + var + "}"
                    system_rendered = system_rendered.replace(
                        placeholder, str(kwargs[var])
                    )

            # 替换用户提示词中的变量
            user_rendered = self.user_prompt
            for var in self.variables:
                if var in kwargs:
                    placeholder = "{" + var + "}"
                    user_rendered = user_rendered.replace(placeholder, str(kwargs[var]))

            return {"system": system_rendered, "user": user_rendered}

        except Exception as e:
            raise ValueError(f"模板渲染失败: {e}")

    def get_missing_variables(self, **kwargs) -> List[str]:
        """获取缺失的变量列表"""
        provided_vars = set(kwargs.keys())
        required_vars = set(self.variables)
        return list(required_vars - provided_vars)

    def validate_variables(self, **kwargs) -> bool:
        """验证是否提供了所有必需的变量"""
        return len(self.get_missing_variables(**kwargs)) == 0


class PromptManager:
    """提示词管理器"""

    def __init__(self, config_manager):
        self.config_manager = config_manager
        self.templates = {}
        self.current_template_name = "qa_assistant"
        self.history_api = HistoryAPI()
        self.load_templates()

    def load_templates(self):
        """从配置文件加载所有模板"""
        try:
            prompts_config = self.config_manager.config.get("prompts", {})
            template_type_config = prompts_config.get("template_type", {})

            # 设置当前模板类型
            current_type = template_type_config.get("value", "qa_assistant")
            self.current_template_name = current_type

            # 从template_type.options中加载所有模板
            template_options = template_type_config.get("options", [])
            for option in template_options:
                template_name = option.get("value")
                template_config = option.get("config", {})

                if template_name and template_config:
                    system_prompt = template_config.get("system", "")
                    user_prompt = template_config.get("user", "")
                    variables = template_config.get("variables", [])

                    template = PromptTemplate(
                        name=template_name,
                        system_prompt=system_prompt,
                        user_prompt=user_prompt,
                        variables=variables,
                    )

                    self.templates[template_name] = template

        except Exception as e:
            print(f"加载模板失败: {e}")
            # 创建默认模板
            self.create_default_template()

    def create_default_template(self):
        """创建默认模板"""
        default_template = PromptTemplate(
            name="qa_assistant",
            system_prompt="你是一个专业的问答助手。请基于提供的知识库内容准确回答用户问题。如果知识库中没有相关信息，请明确说明。",
            user_prompt="基于以下知识：\n\n{context}\n\n请回答问题：{question}",
            variables=["context", "question"],
        )
        self.templates["qa_assistant"] = default_template
        self.current_template_name = "qa_assistant"

    def get_template(self, template_name: Optional[str] = None) -> PromptTemplate:
        """获取指定模板"""
        name = template_name or self.current_template_name
        if name not in self.templates:
            return self.templates.get("qa_assistant") or self.create_default_template()
        return self.templates[name]

    def get_template_names(self) -> List[str]:
        """获取所有模板名称"""
        return list(self.templates.keys())

    def get_template_info(self, template_name: str) -> Dict:
        """获取模板的详细信息，包括用户变量配置"""
        try:
            prompts_config = self.config_manager.config.get("prompts", {})
            templates_config = prompts_config.get("templates", {})
            template_config = templates_config.get(template_name, {})

            return {
                "name": template_config.get("name", template_name),
                "description": template_config.get("description", ""),
                "icon": template_config.get("icon", "🤖"),
                "user_variables": template_config.get("user_variables", {}),
            }
        except Exception as e:
            print(f"获取模板信息失败: {e}")
            return {
                "name": template_name,
                "description": "",
                "icon": "🤖",
                "user_variables": {},
            }

    def get_current_template_info(self) -> Dict:
        """获取当前模板的详细信息"""
        return self.get_template_info(self.current_template_name)

    def set_current_template(self, template_name: str):
        """设置当前使用的模板"""
        if template_name in self.templates:
            self.current_template_name = template_name
        else:
            raise ValueError(f"模板 '{template_name}' 不存在")

    def render_current_template(self, **kwargs) -> Dict[str, str]:
        """渲染当前模板"""
        template = self.get_template()
        return template.render(**kwargs)

    def render_rag_prompt(
        self, context: str, question: str, template_name: Optional[str] = None
    ) -> Dict[str, str]:
        """渲染RAG专用提示词

        Args:
            context: 知识库检索到的上下文
            question: 用户问题
            template_name: 模板名称，默认使用当前模板

        Returns:
            渲染后的提示词字典
        """
        template = self.get_template(template_name)

        # 根据模板变量提供相应的参数
        render_kwargs = {}

        # 基础参数
        if "context" in template.variables:
            render_kwargs["context"] = context
        if "question" in template.variables:
            render_kwargs["question"] = question

        # 获取用户设置参数
        user_settings = self.config_manager.config.get("prompts", {}).get(
            "user_settings", {}
        )

        # 回答风格
        if "response_style" in template.variables:
            render_kwargs["response_style"] = user_settings.get(
                "response_style", {}
            ).get("value", "专业准确")

        # 语言风格
        if "language_style" in template.variables:
            render_kwargs["language_style"] = user_settings.get(
                "language_style", {}
            ).get("value", "正式")

        # 详细程度
        if "detail_level" in template.variables:
            render_kwargs["detail_level"] = user_settings.get("detail_level", {}).get(
                "value", "适中"
            )

        # 处理用户自定义变量（如果存在session state中的用户输入）
        try:
            import streamlit as st

            if hasattr(st, "session_state") and hasattr(
                st.session_state, "user_template_vars"
            ):
                user_vars = st.session_state.user_template_vars
                for var_name, var_value in user_vars.items():
                    if var_name in template.variables:
                        render_kwargs[var_name] = var_value

                # 处理特殊的组合变量
                if "specialty_desc" in template.variables:
                    specialty = user_vars.get("specialty", "")
                    if specialty:
                        render_kwargs["specialty_desc"] = (
                            f"你在{specialty}领域有深入的专业知识。"
                        )
                    else:
                        render_kwargs["specialty_desc"] = ""

                if "task_context" in template.variables:
                    render_kwargs["task_context"] = user_vars.get("main_task", "问题")

                if "action_instruction" in template.variables:
                    main_task = user_vars.get("main_task", "提供帮助")
                    render_kwargs["action_instruction"] = (
                        f"请提供{main_task}方面的专业建议"
                    )

        except ImportError:
            # 如果不在Streamlit环境中，跳过用户变量处理
            pass

        # 兼容性参数（向后兼容旧模板）
        if "requirement" in template.variables:
            render_kwargs["requirement"] = question  # 对于分析类模板
        if "text" in template.variables:
            render_kwargs["text"] = question  # 对于翻译类模板
        if "target_language" in template.variables:
            render_kwargs["target_language"] = "中文"  # 默认目标语言

        # 渲染基础模板
        rendered = template.render(**render_kwargs)

        # 根据用户设置动态添加examples和citation指令到系统提示词
        system_prompt = rendered["system"]

        # 添加示例指令
        include_examples = user_settings.get("include_examples", {}).get("value", True)
        if include_examples:
            system_prompt += "请在回答中包含具体示例。"

        # 添加引用来源指令
        cite_sources = user_settings.get("cite_sources", {}).get("value", True)
        if cite_sources:
            system_prompt += "请在回答中标明信息来源。"

        return {"system": system_prompt, "user": rendered["user"]}

    def render_rag_prompt_with_history(
        self,
        context: str,
        question: str,
        template_name: Optional[str] = None,
        include_history: bool = True,
        history_limit: int = 3,
    ) -> Dict[str, str]:
        """渲染RAG提示词，包含历史记录上下文

        Args:
            context: 知识库上下文
            question: 用户问题
            template_name: 模板名称
            include_history: 是否包含历史记录
            history_limit: 历史记录数量限制

        Returns:
            包含系统和用户提示词的字典
        """
        # 获取基础的RAG prompt
        base_prompt = self.render_rag_prompt(context, question, template_name)

        if include_history:
            # 获取历史记录上下文
            history_context = self.get_history_context(history_limit, question)

            # 将历史记录添加到系统提示词中
            enhanced_system = base_prompt["system"] + "\n\n" + history_context
            enhanced_system += "\n请参考历史记录中的相关信息，提供连贯和一致的回答。"

            return {"system": enhanced_system, "user": base_prompt["user"]}
        else:
            return base_prompt

    def get_template_preview(
        self, template_name: str, sample_data: Optional[Dict] = None
    ) -> Dict[str, str]:
        """获取模板预览

        Args:
            template_name: 模板名称
            sample_data: 示例数据，用于预览

        Returns:
            预览的提示词
        """
        if template_name not in self.templates:
            return {"error": f"模板 '{template_name}' 不存在"}

        template = self.templates[template_name]

        # 使用示例数据或默认数据
        if sample_data is None:
            sample_data = {
                "context": "[这里是知识库检索到的相关内容...]",
                "question": "[这里是用户的问题...]",
                "requirement": "[这里是分析要求...]",
                "text": "[这里是待翻译文本...]",
                "target_language": "中文",
                "custom_system": "[自定义系统提示词...]",
                "custom_user": "[自定义用户提示词...]",
            }

        try:
            return template.render(**sample_data)
        except Exception as e:
            return {"error": f"模板预览失败: {e}"}

    def update_template(
        self,
        template_name: str,
        system_prompt: str,
        user_prompt: str,
        variables: List[str],
    ):
        """更新模板（运行时修改）"""
        template = PromptTemplate(
            name=template_name,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            variables=variables,
        )
        self.templates[template_name] = template


def create_prompt_manager_from_config(config_manager) -> PromptManager:
    """基于配置创建提示词管理器

    Args:
        config_manager: 配置管理器实例

    Returns:
        提示词管理器实例
    """
    return PromptManager(config_manager)


if __name__ == "__main__":
    # 测试代码
    from config_manager import ConfigManager

    config = ConfigManager()
    pm = create_prompt_manager_from_config(config)

    print("可用模板:")
    for name in pm.get_template_names():
        print(f"- {name}")

    print(f"\n当前模板: {pm.current_template_name}")

    # 测试渲染
    result = pm.render_rag_prompt(
        context="Python是一种高级编程语言", question="什么是Python？"
    )

    print(f"\n渲染结果:")
    print(f"System: {result['system']}")
    print(f"User: {result['user']}")
