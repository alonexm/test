"""配置管理模块

提供内置硬编码配置数据访问接口，无需外部配置文件。
所有配置项已内置到代码中，包括LLM、知识库、提示词等配置。
"""

import json
from typing import Dict, List, Optional, Any


class ConfigManager:
    """配置管理器 - 使用内置硬编码配置"""

    def __init__(self, config_path: str = None):
        """初始化配置管理器

        Args:
            config_path: 配置文件路径（已废弃，保留参数兼容性）
        """
        self.config_path = None  # 不再使用配置文件
        self._config: Optional[Dict[str, Any]] = None
        self.load_config()

    def load_config(self) -> Dict[str, Any]:
        """加载内置硬编码配置

        Returns:
            配置数据字典
        """
        # 硬编码的完整配置，替代原来的bigmodel.json
        self._config = {
            'llm': {
                'value': [
                    'ollama',
                ],
                'options': {
                    'siliconflow': {
                        'name': 'SiliconFlow',
                        'description': '硅基流动AI平台',
                        'api_config': {
                            'api_key': 'sk-mpzarchaadwghfozywwtlcrrqsytsqcgqwakjgvylfyvzaxl',
                            'base_url': 'https://api.siliconflow.cn/v1',
                            'timeout': 30,
                            'max_tokens': 2048,
                            'temperature': 0.7,
                        },
                        'models': {
                            'value': 'text_model',
                            'options': {
                                'text_model': {
                                    'name': '文本模型',
                                    'description': '用于文本对话的模型',
                                    'current_model': {
                                        'value': [
                                            'Qwen/Qwen2.5-7B-Instruct',
                                        ],
                                        'options': [
                                            'Qwen/Qwen2.5-7B-Instruct',
                                            'Qwen/Qwen2.5-14B-Instruct',
                                            'Qwen/Qwen2.5-32B-Instruct',
                                            'Qwen/QwQ-32B-Preview',
                                            'deepseek-ai/DeepSeek-V3',
                                            'THUDM/glm-4-9b-chat',
                                            '01-ai/Yi-1.5-9B-Chat-16K',
                                            'google/gemma-2-9b-it',
                                            'meta-llama/Llama-3.1-8B-Instruct',
                                            'microsoft/Phi-3.5-mini-instruct',
                                        ],
                                    },
                                },
                                'vision_model': {
                                    'name': '视觉模型',
                                    'description': '用于图像理解的多模态模型',
                                    'current_model': {
                                        'value': [
                                            'Qwen/Qwen2.5-VL-72B-Instruct',
                                        ],
                                        'options': [
                                            'Qwen/Qwen2.5-VL-72B-Instruct',
                                            'Qwen/Qwen2.5-VL-32B-Instruct',
                                            'deepseek-ai/deepseek-vl2',
                                            'stabilityai/stable-diffusion-xl-base-1.0',
                                            'black-forest-labs/FLUX.1-dev',
                                        ],
                                    },
                                },
                            },
                        },
                    },
                    'deepseek': {
                        'name': 'DeepSeek',
                        'description': '深度求索AI模型',
                        'api_config': {
                            'api_key': 'sk-529a8ab909e3410db520fffbff5cf9d9',
                            'base_url': 'https://api.deepseek.com',
                            'timeout': 30,
                            'max_tokens': 2048,
                            'temperature': 0.7,
                        },
                        'models': {
                            'value': 'text_model',
                            'options': {
                                'text_model': {
                                    'name': '文本模型',
                                    'description': '用于文本对话的模型',
                                    'current_model': {
                                        'value': [
                                            'deepseek-chat',
                                        ],
                                        'options': [
                                            'deepseek-chat',
                                            'deepseek-reasoner',
                                        ],
                                    },
                                },
                                'vision_model': {
                                    'name': '视觉模型',
                                    'description': '用于图像理解的多模态模型',
                                    'current_model': {
                                        'value': [
                                            'deepseek-vl2',
                                        ],
                                        'options': [
                                            'deepseek-vl2',
                                            'janus-pro',
                                        ],
                                    },
                                },
                            },
                        },
                    },
                    'ollama': {
                        'name': 'Ollama',
                        'description': 'Ollama本地模型服务',
                        'api_config': {
                            'base_url': 'http://localhost:11434',
                            'api_key': '',
                            'timeout': 120,
                            'max_tokens': 2048,
                            'temperature': 0.7,
                        },
                        'models': {
                            'value': 'text_model',
                            'options': {
                                'text_model': {
                                    'name': '文本模型',
                                    'description': 'Ollama本地文本对话模型',
                                    'current_model': {
                                        'value': [
                                            'ollama/qwen3.5:4b',
                                        ],
                                        'options': [
                                            'ollama/qwen3.5:4b',
                                        ],
                                    },
                                },
                                'vision_model': {
                                    'name': '视觉模型',
                                    'description': 'Ollama本地视觉模型（暂无）',
                                    'current_model': {
                                        'value': [],
                                        'options': [],
                                    },
                                },
                            },
                        },
                    },
                },
            },
            'prompts': {
                'template_type': {
                    'value': 'qa_assistant',
                    'options': [
                        {
                            'value': 'qa_assistant',
                            'config': {
                                'system': '你是一个{response_style}的问答助手，使用{language_style}的语言风格。请基于提供的知识库内容回答用户问题，回答的详细程度应该{detail_level}。',
                                'user': '基于以下知识库内容：\n\n{context}\n\n用户问题：{question}\n\n请根据上述要求提供回答：',
                                'variables': [
                                    'context',
                                    'question',
                                    'response_style',
                                    'language_style',
                                    'detail_level',
                                ],
                            },
                        },
                        {
                            'value': 'document_analyzer',
                            'config': {
                                'system': '你是一个{response_style}的文档分析专家，使用{language_style}的语言风格，擅长从文档中提取关键信息并进行{detail_level}的分析。',
                                'user': '请分析以下文档内容：\n\n{context}\n\n分析要求：{question}\n\n请根据上述要求提供分析结果：',
                                'variables': [
                                    'context',
                                    'question',
                                    'response_style',
                                    'language_style',
                                    'detail_level',
                                ],
                            },
                        },
                        {
                            'value': 'code_helper',
                            'config': {
                                'system': '你是一个{response_style}的代码助手，使用{language_style}的语言风格，专门帮助用户理解、编写和优化代码。回答应该{detail_level}。',
                                'user': '基于以下代码文档：\n\n{context}\n\n编程问题：{question}\n\n请根据上述要求提供回答：',
                                'variables': [
                                    'context',
                                    'question',
                                    'response_style',
                                    'language_style',
                                    'detail_level',
                                ],
                            },
                        },
                        {
                            'value': 'translation_expert',
                            'config': {
                                'system': '你是一个{response_style}的翻译专家，使用{language_style}的语言风格，能够准确翻译并{detail_level}地解释术语含义。',
                                'user': '参考以下资料：\n\n{context}\n\n请翻译：{question}\n\n目标语言：中文\n\n请根据上述要求提供翻译：',
                                'variables': [
                                    'context',
                                    'question',
                                    'response_style',
                                    'language_style',
                                    'detail_level',
                                ],
                            },
                        },
                        {
                            'value': 'creative_writer',
                            'config': {
                                'system': '你是一个{response_style}的创意写作助手，使用{language_style}的语言风格，能够基于给定素材创作各种类型的文本。创作应该{detail_level}。',
                                'user': '基于以下素材：\n\n{context}\n\n创作要求：{question}\n\n请根据上述要求进行创作：',
                                'variables': [
                                    'context',
                                    'question',
                                    'response_style',
                                    'language_style',
                                    'detail_level',
                                ],
                            },
                        },
                        {
                            'value': 'image_analyzer',
                            'config': {
                                'system': '你是一个{response_style}的图像分析专家，使用{language_style}的语言风格。你擅长分析图像内容、识别对象、理解场景，并提供{detail_level}的分析报告。',
                                'user': '请分析以下图像：\n\n{image_content}\n\n分析要求：{question}\n\n请根据上述要求提供详细的图像分析：',
                                'variables': [
                                    'image_content',
                                    'question',
                                    'response_style',
                                    'language_style',
                                    'detail_level',
                                ],
                            },
                        },
                        {
                            'value': 'content_auditor',
                            'config': {
                                'system': '你是一个{response_style}的内容审核专家，使用{language_style}的语言风格。你的任务是识别和评估内容中的潜在风险，包括不当言论、暴力、色情、政治敏感等内容。请提供{detail_level}的审核报告。',
                                'user': '请审核以下内容：\n\n{content}\n\n审核类别：{audit_categories}\n严重等级：{severity_levels}\n\n请提供详细的审核结果和建议：',
                                'variables': [
                                    'content',
                                    'audit_categories',
                                    'severity_levels',
                                    'response_style',
                                    'language_style',
                                    'detail_level',
                                ],
                            },
                        },
                        {
                            'value': 'multimodal_qa',
                            'config': {
                                'system': '你是一个{response_style}的图文问答助手，使用{language_style}的语言风格。你能够理解图像内容和文本信息，并基于两者提供{detail_level}的综合回答。',
                                'user': '图像内容：{image_content}\n\n文本资料：{text_context}\n\n用户问题：{question}\n\n请结合图像和文本信息回答问题：',
                                'variables': [
                                    'image_content',
                                    'text_context',
                                    'question',
                                    'response_style',
                                    'language_style',
                                    'detail_level',
                                ],
                            },
                        },
                        {
                            'value': 'custom',
                            'config': {
                                'system': '{custom_system}',
                                'user': '{custom_user}',
                                'variables': [
                                    'custom_system',
                                    'custom_user',
                                    'context',
                                ],
                            },
                        },
                    ],
                },
                'user_settings': {
                    'response_style': {
                        'value': '专业准确',
                        'options': [
                            '专业准确',
                            '通俗易懂',
                            '详细全面',
                            '简洁明了',
                            '创意生动',
                        ],
                    },
                    'language_style': {
                        'value': '正式',
                        'options': [
                            '正式',
                            '友好',
                            '学术',
                            '口语化',
                        ],
                    },
                    'detail_level': {
                        'value': '适中',
                        'options': [
                            '简要',
                            '适中',
                            '详细',
                            '非常详细',
                        ],
                    },
                    'include_examples': {
                        'value': True,
                        'description': '是否在回答中包含示例',
                    },
                    'cite_sources': {
                        'value': True,
                        'description': '是否引用知识库来源',
                    },
                },
            },
            'Additional_config': {
                'config_type': {
                    'value': 'text_model',
                    'options': {
                        'text_model': {
                            'knowledge_base': {
                                'type': {
                                    'value': 'vector_db',
                                    'options': {
                                        'vector_db': {
                                            'db_type': {
                                                'value': 'faiss',
                                                'options': [
                                                    'faiss',
                                                ],
                                            },
                                            'embedding_model': {
                                                'value': 'all-MiniLM-L6-v2',
                                                'options': [
                                                    'all-MiniLM-L6-v2',
                                                ],
                                            },
                                            'model_cache_dir': './model',
                                            'index_path': './vector_index',
                                            'top_k': 5,
                                        },
                                    },
                                },
                                'config': {
                                    'local_files': {
                                        'data_path': './docs',
                                        'file_types': {
                                            'value': [
                                                '.txt',
                                                '.md',
                                                '.pdf',
                                                '.docx',
                                                '.doc',
                                                '.rtf',
                                            ],
                                            'options': [
                                                '.txt',
                                                '.md',
                                                '.pdf',
                                                '.docx',
                                                '.doc',
                                                '.rtf',
                                            ],
                                        },
                                        'chunk_size': 500,
                                        'chunk_overlap': 50,
                                        'encoding': 'utf-8',
                                    },
                                    'web_search': {
                                        'search_engine': 'duckduckgo',
                                        'max_results': 10,
                                        'language': 'zh-cn',
                                    },
                                },
                            },
                            'rag_config': {
                                'retrieval': {
                                    'method': {
                                        'value': 'similarity',
                                        'options': [
                                            'similarity',
                                            'keyword',
                                            'hybrid',
                                            'rerank',
                                        ],
                                    },
                                    'top_k': 5,
                                    'score_threshold': 0.7,
                                    'max_context_length': 4000,
                                },
                                'generation': {
                                    'max_new_tokens': 1024,
                                    'temperature': 0.7,
                                    'top_p': 0.9,
                                    'presence_penalty': 0.0,
                                    'frequency_penalty': 0.0,
                                },
                            },
                        },
                        'vision_model': {
                            'name': 'vision_model',
                            'vision_config': {
                                'image_processing': {
                                    'max_image_size': {
                                        'value': 1024,
                                        'options': [
                                            512,
                                            1024,
                                            2048,
                                            4096,
                                        ],
                                        'description': '图像最大尺寸（像素）',
                                    },
                                    'supported_formats': {
                                        'value': [
                                            'jpg',
                                            'jpeg',
                                            'png',
                                            'webp',
                                        ],
                                        'options': [
                                            'jpg',
                                            'jpeg',
                                            'png',
                                            'webp',
                                            'gif',
                                            'bmp',
                                            'tiff',
                                        ],
                                        'description': '支持的图像格式',
                                    },
                                    'quality_compression': {
                                        'value': 85,
                                        'options': [
                                            60,
                                            70,
                                            80,
                                            85,
                                            90,
                                            95,
                                            100,
                                        ],
                                        'description': '图像压缩质量（1-100）',
                                    },
                                    'auto_resize': {
                                        'value': True,
                                        'description': '是否自动调整图像大小',
                                    },
                                },
                                'upload_settings': {
                                    'max_file_size_mb': {
                                        'value': 10,
                                        'options': [
                                            5,
                                            10,
                                            20,
                                            50,
                                        ],
                                        'description': '最大文件大小（MB）',
                                    },
                                    'batch_upload': {
                                        'value': False,
                                        'description': '是否支持批量上传',
                                    },
                                    'max_batch_size': {
                                        'value': 5,
                                        'options': [
                                            3,
                                            5,
                                            10,
                                            20,
                                        ],
                                        'description': '批量上传最大数量',
                                    },
                                },
                                'vision_model_params': {
                                    'temperature': {
                                        'value': 0.1,
                                        'options': [
                                            0.0,
                                            0.1,
                                            0.3,
                                            0.5,
                                            0.7,
                                            0.9,
                                        ],
                                        'description': '视觉模型生成温度',
                                    },
                                    'max_tokens': {
                                        'value': 1000,
                                        'options': [
                                            500,
                                            1000,
                                            1500,
                                            2000,
                                            3000,
                                        ],
                                        'description': '视觉模型最大输出token数',
                                    },
                                    'detail_level': {
                                        'value': 'high',
                                        'options': [
                                            'low',
                                            'high',
                                            'auto',
                                        ],
                                        'description': '图像分析详细程度',
                                    },
                                },
                                'multimodal_features': {
                                    'ocr_enabled': {
                                        'value': True,
                                        'description': '是否启用OCR文字识别',
                                    },
                                    'object_detection': {
                                        'value': True,
                                        'description': '是否启用物体检测',
                                    },
                                    'scene_analysis': {
                                        'value': True,
                                        'description': '是否启用场景分析',
                                    },
                                },
                            },
                        },
                    },
                },
            },
            'ui': {
                'framework': {
                    'value': 'streamlit',
                    'options': [
                        'streamlit',
                        'gradio',
                        'panel',
                        'nicegui',
                    ],
                    'style': {
                        'value': 'spring',
                        'options': [
                            'spring',
                            'summer',
                            'autumn',
                            'winter',
                            'default',
                        ],
                    },
                },
            },
        }

        print("配置已从内置硬编码加载")
        return self._config

    @property
    def config(self) -> Dict[str, Any]:
        """获取完整配置"""
        if self._config is None:
            self.load_config()
        return self._config

    def get(self, key: str, default=None):
        """获取配置项 - 兼容字典接口"""
        return self.config.get(key, default)

    def get_llm_config(self) -> Dict[str, Any]:
        """获取LLM相关配置"""
        return self.config.get("llm", {})

    def get_current_provider(self) -> str:
        """获取当前选择的模型提供商"""
        provider_list = self.get_llm_config().get("value", [])
        return provider_list[0] if provider_list else ""

    def get_provider_options(self) -> List[str]:
        """获取可用的模型提供商列表"""
        options = self.get_llm_config().get("options", {})
        return list(options.keys()) if isinstance(options, dict) else []

    def get_current_model(self) -> str:
        """获取当前选择的文本模型"""
        current_provider = self.get_current_provider()
        if not current_provider:
            return ""

        provider_config = (
            self.get_llm_config().get("options", {}).get(current_provider, {})
        )
        models_config = provider_config.get("models", {})

        # 获取当前启用的模型类型
        enabled_model_type = models_config.get("value", "")
        if enabled_model_type == "text_model":
            text_model_config = models_config.get("options", {}).get("text_model", {})
            current_models = text_model_config.get("current_model", {}).get("value", [])
            return current_models[0] if current_models else ""
        elif enabled_model_type == "vision_model":
            # 如果启用的是视觉模型，也返回文本模型（用于文本对话）
            text_model_config = models_config.get("options", {}).get("text_model", {})
            current_models = text_model_config.get("current_model", {}).get("value", [])
            return current_models[0] if current_models else ""

        return ""

    def get_current_vision_model(self) -> str:
        """获取当前选择的视觉模型"""
        current_provider = self.get_current_provider()
        if not current_provider:
            return ""

        provider_config = (
            self.get_llm_config().get("options", {}).get(current_provider, {})
        )
        models_config = provider_config.get("models", {})

        # 获取当前启用的模型类型
        enabled_model_type = models_config.get("value", "")
        if enabled_model_type == "vision_model":
            vision_model_config = models_config.get("options", {}).get(
                "vision_model", {}
            )
            current_models = vision_model_config.get("current_model", {}).get(
                "value", []
            )
            return current_models[0] if current_models else ""

        return ""

    def get_available_vision_models(self) -> List[Dict[str, Any]]:
        """获取所有可用的视觉模型列表

        Returns:
            包含视觉模型信息的字典列表
        """
        available_models = []
        current_provider = self.get_current_provider()

        if not current_provider:
            return available_models

        provider_config = (
            self.get_llm_config().get("options", {}).get(current_provider, {})
        )
        models_config = provider_config.get("models", {})
        vision_model_config = models_config.get("options", {}).get("vision_model", {})

        # 获取可用的视觉模型列表
        current_model_config = vision_model_config.get("current_model", {})
        available_model_names = current_model_config.get("options", [])

        for model_name in available_model_names:
            model_info = {
                "name": model_name,
                "provider": current_provider,
                "type": "vision_model",
                "max_tokens": vision_model_config.get("max_tokens", 1000),
                "temperature": vision_model_config.get("temperature", 0.1),
            }
            available_models.append(model_info)

        return available_models

    def set_current_vision_model(self, model_name: str) -> bool:
        """设置当前视觉模型

        Args:
            model_name: 模型名称

        Returns:
            是否设置成功
        """
        try:
            current_provider = self.get_current_provider()
            if not current_provider:
                return False

            provider_config = (
                self.get_llm_config().get("options", {}).get(current_provider, {})
            )
            models_config = provider_config.get("models", {})
            vision_model_config = models_config.get("options", {}).get(
                "vision_model", {}
            )

            # 检查模型是否在可用列表中
            current_model_config = vision_model_config.get("current_model", {})
            available_models = current_model_config.get("options", [])
            if model_name not in available_models:
                return False

            # 更新当前模型设置
            if "current_model" not in vision_model_config:
                vision_model_config["current_model"] = {"value": []}
            vision_model_config["current_model"]["value"] = [model_name]

            return True
        except Exception:
            return False

    def get_models_for_provider(
        self, provider: str, model_type: str = "text_model"
    ) -> List[str]:
        """获取指定提供商的模型列表

        Args:
            provider: 提供商名称
            model_type: 模型类型，如 "text_model" 或 "vision_model"

        Returns:
            模型名称列表
        """
        provider_config = self.get_llm_config().get("options", {}).get(provider, {})
        models_config = provider_config.get("models", {})
        model_type_config = models_config.get("options", {}).get(model_type, {})
        return model_type_config.get("current_model", {}).get("options", [])

    def get_api_config(self) -> Dict[str, Any]:
        """获取当前提供商的API配置"""
        current_provider = self.get_current_provider()
        if not current_provider:
            return {}

        provider_config = (
            self.get_llm_config().get("options", {}).get(current_provider, {})
        )
        return provider_config.get("api_config", {})

    def get_api_config_for_provider(self, provider: str) -> Dict[str, Any]:
        """获取指定提供商的API配置

        Args:
            provider: 提供商名称

        Returns:
            API配置字典
        """
        provider_config = self.get_llm_config().get("options", {}).get(provider, {})
        return provider_config.get("api_config", {})

    def get_vision_models_for_provider(self, provider: str) -> List[str]:
        """获取指定提供商的视觉模型列表

        Args:
            provider: 提供商名称

        Returns:
            视觉模型名称列表
        """
        return self.get_models_for_provider(provider, "vision_model")

    def get_text_models_for_provider(self, provider: str) -> List[str]:
        """获取指定提供商的文本模型列表

        Args:
            provider: 提供商名称

        Returns:
            文本模型名称列表
        """
        return self.get_models_for_provider(provider, "text_model")

    def get_provider_info(self, provider: str) -> Dict[str, Any]:
        """获取提供商的详细信息

        Args:
            provider: 提供商名称

        Returns:
            提供商信息字典
        """
        provider_config = self.get_llm_config().get("options", {}).get(provider, {})
        return {
            "name": provider_config.get("name", provider),
            "description": provider_config.get("description", ""),
            "api_config": provider_config.get("api_config", {}),
            "models": provider_config.get("models", {}),
        }

    def get_enabled_model_types(self, provider: str = None) -> List[str]:
        """获取启用的模型类型

        Args:
            provider: 提供商名称，默认使用当前提供商

        Returns:
            启用的模型类型列表
        """
        if provider is None:
            provider = self.get_current_provider()

        if not provider:
            return []

        provider_config = self.get_llm_config().get("options", {}).get(provider, {})
        models_config = provider_config.get("models", {})
        enabled_model_type = models_config.get("value", "")
        return [enabled_model_type] if enabled_model_type else []

    def get_api_key(self) -> str:
        """获取API密钥"""
        return self.get_api_config().get("api_key", "")

    def get_base_url(self) -> str:
        """获取API基础URL"""
        return self.get_api_config().get("base_url", "")

    def get_timeout(self) -> int:
        """获取请求超时时间"""
        return self.get_api_config().get("timeout", 30)

    def get_max_tokens(self) -> int:
        """获取最大令牌数"""
        return self.get_api_config().get("max_tokens", 2048)

    def get_temperature(self) -> float:
        """获取温度参数"""
        return self.get_api_config().get("temperature", 0.7)

    def get_vector_config(self) -> Dict[str, Any]:
        """获取向量数据库配置"""
        return (
            self.config.get("knowledge_base", {}).get("config", {}).get("vector_db", {})
        )

    def get_prompt_templates(self) -> Dict[str, Any]:
        """获取提示词模板"""
        return self.config.get("prompts", {}).get("templates", {})

    def get_current_prompt_template(self) -> Dict[str, Any]:
        """获取当前选择的提示词模板"""
        template_type = (
            self.config.get("prompts", {})
            .get("template_type", {})
            .get("value", "qa_assistant")
        )
        templates = self.get_prompt_templates()
        return templates.get(template_type, {})

    def get_prompt_config(self) -> Dict[str, Any]:
        """获取完整的提示词配置"""
        return self.config.get("prompts", {})

    def get_current_template_type(self) -> str:
        """获取当前模板类型"""
        return (
            self.config.get("prompts", {})
            .get("template_type", {})
            .get("value", "qa_assistant")
        )

    def get_template_options(self) -> List[str]:
        """获取可用的模板类型列表"""
        return (
            self.config.get("prompts", {})
            .get("template_type", {})
            .get("options", ["qa_assistant"])
        )

    def set_current_template_type(self, template_type: str) -> None:
        """设置当前模板类型"""
        if "prompts" not in self.config:
            self.config["prompts"] = {}
        if "template_type" not in self.config["prompts"]:
            self.config["prompts"]["template_type"] = {}
        self.config["prompts"]["template_type"]["value"] = template_type

    def get_ui_config(self) -> Dict[str, Any]:
        """获取UI配置"""
        return self.config.get("ui", {})

    def get_vision_config(self) -> Dict[str, Any]:
        """获取视觉相关配置（vision_config）"""
        return self.config.get("vision_config", {})

    def update_config(self, section: str, key: str, value: Any) -> None:
        """更新配置项

        Args:
            section: 配置部分（如'llm', 'ui'等）
            key: 配置键
            value: 新值
        """
        if section not in self.config:
            self.config[section] = {}
        self.config[section][key] = value

    def get_content_audit_config(self) -> Dict[str, Any]:
        """获取内容审核配置"""
        return self.config.get("content_audit", {})

    def get_image_processing_config(self) -> Dict[str, Any]:
        """获取图像处理配置"""
        return self.config.get("image_processing", {})

    def is_content_audit_enabled(self) -> bool:
        """检查是否启用内容审核"""
        return self.get_content_audit_config().get("enabled", {}).get("value", True)

    def get_audit_categories(self) -> List[str]:
        """获取审核类别"""
        return (
            self.get_content_audit_config().get("audit_categories", {}).get("value", [])
        )

    def get_supported_image_formats(self) -> List[str]:
        """获取支持的图像格式"""
        return (
            self.get_image_processing_config()
            .get("supported_formats", {})
            .get("value", [])
        )

    def get_max_image_size(self) -> int:
        """获取最大图像大小"""
        return (
            self.get_image_processing_config()
            .get("max_image_size", {})
            .get("value", 10485760)
        )

    def save_config(self) -> None:
        """保存配置到文件"""
        if self.config_path:
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)

    def get_config(self) -> Dict[str, Any]:
        """获取完整配置 - 与其他模块兼容"""
        return self.config
