"""LLM客户端

支持多个LLM后端的统一调用客户端：
- SiliconFlow API
- Ollama 本地模型
"""

import requests
import json
from typing import Dict, List, Optional, Any, Generator


class OllamaClient:
    """Ollama本地模型客户端"""

    def __init__(self, base_url: str = "http://localhost:11434"):
        """初始化Ollama客户端

        Args:
            base_url: Ollama服务地址，默认为 http://localhost:11434
        """
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json"})

    def chat(
        self,
        messages: List[Dict[str, str]],
        model: str = "llama2-chinese:7b",
        temperature: float = 0.7,
        max_tokens: int = 2048,
        stream: bool = False,
        **kwargs,
    ) -> Dict[str, Any]:
        """发送聊天请求到Ollama

        Args:
            messages: 消息列表
            model: 模型名称（去掉 ollama/ 前缀）
            temperature: 温度参数
            max_tokens: 最大生成令牌数
            stream: 是否使用流式响应
            **kwargs: 其他参数

        Returns:
            与OpenAI兼容格式的响应
        """
        # 去掉 ollama/ 前缀
        actual_model = model.replace("ollama/", "")

        payload = {
            "model": actual_model,
            "messages": messages,
            "stream": False,  # 暂时不支持流式
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
            },
        }

        try:
            response = self.session.post(
                f"{self.base_url}/api/chat",
                json=payload,
                timeout=120,  # Ollama本地模型可能需要更长时间
            )
            response.raise_for_status()
            result = response.json()

            # 转换为OpenAI兼容格式
            return {
                "choices": [
                    {
                        "message": {
                            "role": "assistant",
                            "content": result.get("message", {}).get("content", ""),
                        }
                    }
                ],
                "usage": {
                    "prompt_tokens": result.get("prompt_eval_count", 0),
                    "completion_tokens": result.get("eval_count", 0),
                    "total_tokens": result.get("prompt_eval_count", 0)
                    + result.get("eval_count", 0),
                },
            }
        except requests.exceptions.RequestException as e:
            raise requests.RequestException(f"Ollama API请求失败: {e}")

    def get_models(self) -> List[str]:
        """获取Ollama可用模型列表

        Returns:
            模型名称列表（带 ollama/ 前缀）
        """
        try:
            response = self.session.get(f"{self.base_url}/api/tags", timeout=10)
            response.raise_for_status()
            data = response.json()
            models = []
            for model in data.get("models", []):
                name = model.get("name", "")
                if name:
                    models.append(f"ollama/{name}")
            return models
        except Exception:
            return []

    def test_connection(self) -> bool:
        """测试Ollama连接"""
        try:
            response = self.session.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except Exception:
            return False


class LLMClient:
    """SiliconFlow大模型客户端 - 统一API调用接口"""

    def __init__(self, api_key: str, base_url: str = "https://api.siliconflow.cn/v1"):
        """初始化LLM客户端

        Args:
            api_key: SiliconFlow API密钥
            base_url: API基础URL，默认为SiliconFlow官方地址
        """
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update(
            {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
        )

    def chat(
        self,
        messages: List[Dict[str, str]],
        model: str = "Qwen/Qwen2.5-7B-Instruct",
        temperature: float = 0.7,
        max_tokens: int = 2048,
        stream: bool = False,
        **kwargs,
    ) -> Dict[str, Any]:
        """发送聊天请求

        Args:
            messages: 消息列表，格式为 [{"role": "user", "content": "你好"}]
            model: 模型名称，如 "Qwen/Qwen2.5-7B-Instruct" 或 "ollama/llama2-chinese:7b"
            temperature: 温度参数，控制随机性 (0-1)
            max_tokens: 最大生成令牌数
            stream: 是否使用流式响应
            **kwargs: 其他API参数

        Returns:
            API响应结果

        Raises:
            requests.RequestException: 网络请求异常
            ValueError: 参数错误
        """
        if not messages:
            raise ValueError("消息列表不能为空")

        # 如果是Ollama模型，使用OllamaClient
        if model.startswith("ollama/"):
            ollama_client = OllamaClient()
            return ollama_client.chat(
                messages=messages,
                model=model,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=stream,
                **kwargs,
            )

        if not self.api_key:
            raise ValueError("API密钥不能为空")

        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": stream,
            **kwargs,
        }

        try:
            # 对于视觉模型，增加超时时间到60秒
            timeout = (
                60
                if any(
                    "vl" in str(payload.get("model", "")).lower()
                    or "vision" in str(payload.get("model", "")).lower()
                    for _ in [1]
                )
                else 30
            )
            response = self.session.post(
                f"{self.base_url}/chat/completions", json=payload, timeout=timeout
            )
            try:
                response.raise_for_status()
            except requests.exceptions.HTTPError as http_err:
                # 将服务器返回的具体错误信息一起抛出，便于定位
                detail = None
                try:
                    detail = response.json()
                except Exception:
                    detail = response.text
                raise requests.RequestException(
                    f"API请求失败({response.status_code}): {detail}"
                ) from http_err

            if stream:
                return self._handle_stream_response(response)
            else:
                return response.json()

        except requests.exceptions.RequestException as e:
            raise requests.RequestException(f"API请求失败: {e}")

    def simple_chat(self, content: str, model: str = "Qwen/Qwen2.5-7B-Instruct") -> str:
        """简化的聊天接口

        Args:
            content: 用户输入内容
            model: 模型名称

        Returns:
            AI回复内容
        """
        messages = [{"role": "user", "content": content}]
        response = self.chat(messages, model)

        if "choices" in response and len(response["choices"]) > 0:
            return response["choices"][0]["message"]["content"]
        else:
            raise ValueError("API响应格式错误")

    def chat_with_system(
        self,
        user_content: str,
        system_content: str,
        model: str = "Qwen/Qwen2.5-7B-Instruct",
    ) -> str:
        """带系统提示词的聊天

        Args:
            user_content: 用户输入
            system_content: 系统提示词
            model: 模型名称

        Returns:
            AI回复内容
        """
        messages = [
            {"role": "system", "content": system_content},
            {"role": "user", "content": user_content},
        ]
        response = self.chat(messages, model)
        return response["choices"][0]["message"]["content"]

    def multi_turn_chat(
        self,
        conversation: List[Dict[str, str]],
        new_message: str,
        model: str = "Qwen/Qwen2.5-7B-Instruct",
    ) -> str:
        """多轮对话

        Args:
            conversation: 历史对话记录
            new_message: 新消息
            model: 模型名称

        Returns:
            AI回复内容
        """
        messages = conversation + [{"role": "user", "content": new_message}]
        response = self.chat(messages, model)
        return response["choices"][0]["message"]["content"]

    def _handle_stream_response(
        self, response: requests.Response
    ) -> Generator[str, None, None]:
        """处理流式响应

        Args:
            response: HTTP响应对象

        Yields:
            实时生成的文本片段
        """
        for line in response.iter_lines():
            if line:
                line = line.decode("utf-8")
                if line.startswith("data: "):
                    data = line[6:]  # 移除 "data: " 前缀
                    if data == "[DONE]":
                        break
                    try:
                        chunk = json.loads(data)
                        if "choices" in chunk and len(chunk["choices"]) > 0:
                            delta = chunk["choices"][0].get("delta", {})
                            if "content" in delta:
                                yield delta["content"]
                    except json.JSONDecodeError:
                        continue

    def get_models(self) -> List[str]:
        """获取服务端可用模型列表（只显示DeepSeek和Ollama模型）

        Returns:
            模型名称列表
        """
        models: List[str] = []

        # 获取SiliconFlow模型（只保留deepseek相关）
        try:
            resp = self.session.get(f"{self.base_url}/models", timeout=30)
            resp.raise_for_status()
            data = resp.json()
            if isinstance(data, dict):
                if isinstance(data.get("data"), list):
                    for item in data["data"]:
                        mid = item.get("id") or item.get("name")
                        if isinstance(mid, str) and "deepseek" in mid.lower():
                            models.append(mid)
                elif isinstance(data.get("models"), list):
                    for item in data["models"]:
                        mid = item.get("id") or item.get("name")
                        if isinstance(mid, str) and "deepseek" in mid.lower():
                            models.append(mid)
        except Exception:
            # 退回到内置的DeepSeek模型
            models = [
                "deepseek-ai/DeepSeek-V3",
                "deepseek-ai/DeepSeek-R1",
                "deepseek-ai/DeepSeek-R1-Distill-Qwen-7B",
                "deepseek-ai/deepseek-vl-7b-chat",
            ]

        # 获取Ollama本地模型
        try:
            ollama_client = OllamaClient()
            ollama_models = ollama_client.get_models()
            models.extend(ollama_models)
        except Exception:
            pass

        return models

    def test_connection(self, model: str = None) -> bool:
        """测试API连接

        Args:
            model: 要测试的模型名称，如果以 ollama/ 开头则测试 Ollama 连接

        Returns:
            连接是否成功
        """
        try:
            if model and model.startswith("ollama/"):
                return OllamaClient(self.base_url).test_connection()

            if "localhost:11434" in self.base_url or "127.0.0.1:11434" in self.base_url:
                return OllamaClient(self.base_url).test_connection()

            response = self.simple_chat("Hello", "Qwen/Qwen2.5-7B-Instruct")
            return True
        except Exception:
            return False

    def get_usage_info(self, response: Dict[str, Any]) -> Optional[Dict[str, int]]:
        """从响应中提取使用信息

        Args:
            response: API响应

        Returns:
            使用信息字典，包含 prompt_tokens, completion_tokens, total_tokens
        """
        return response.get("usage", None)


class LLMClientFactory:
    """LLM客户端工厂类 - 用于创建和管理客户端实例"""

    @staticmethod
    def create_client(config_manager) -> LLMClient:
        """基于配置管理器创建LLM客户端

        Args:
            config_manager: 配置管理器实例

        Returns:
            LLM客户端实例
        """
        api_key = config_manager.get_api_key()
        base_url = config_manager.get_base_url() or "https://api.siliconflow.cn/v1"

        return LLMClient(api_key=api_key, base_url=base_url)

    @staticmethod
    def create_with_config(api_key: str, base_url: str = None) -> LLMClient:
        """使用指定配置创建客户端

        Args:
            api_key: API密钥
            base_url: API基础URL

        Returns:
            LLM客户端实例
        """
        base_url = base_url or "https://api.siliconflow.cn/v1"
        return LLMClient(api_key=api_key, base_url=base_url)
