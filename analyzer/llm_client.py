"""
大模型API客户端模块
支持多种API提供商：OpenAI、DeepSeek、文心一言、通义千问、星火、智谱清言等

所有支持OpenAI兼容格式的API都可以使用本客户端。
"""

import os
import json
import re
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, Any, Optional, List
from enum import Enum


class LLMProvider(Enum):
    """大模型提供商枚举"""
    OPENAI = "openai"
    DEEPSEEK = "deepseek"
    QIANWEN = "qianwen"  # 阿里通义千问
    WENXIN = "wenxin"    # 百度文心一言
    SPARK = "spark"      # 科大讯飞星火
    ZHIPU = "zhipu"      # 智谱清言
    CUSTOM = "custom"    # 自定义API


@dataclass
class LLMConfig:
    """大模型配置类"""
    provider: LLMProvider = LLMProvider.OPENAI
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    model: str = "gpt-3.5-turbo"
    temperature: float = 0.7
    max_tokens: int = 4000
    timeout: int = 60
    
    # 额外的请求参数
    extra_params: Dict[str, Any] = field(default_factory=dict)


class BaseLLMClient(ABC):
    """大模型客户端抽象基类"""
    
    def __init__(self, config: LLMConfig):
        self.config = config
        self._client = None
    
    @abstractmethod
    def _init_client(self):
        """初始化API客户端"""
        pass
    
    @abstractmethod
    def chat_completion(
        self,
        messages: List[Dict[str, str]],
        **kwargs
    ) -> str:
        """
        发送聊天完成请求
        
        Args:
            messages: 消息列表，格式如 [{"role": "user", "content": "..."}]
            **kwargs: 额外参数
            
        Returns:
            模型返回的文本内容
        """
        pass


class OpenAICompatibleClient(BaseLLMClient):
    """
    OpenAI兼容API客户端
    
    支持所有兼容OpenAI API格式的服务商：
    - OpenAI
    - DeepSeek
    - 阿里通义千问
    - 百度文心一言（兼容模式）
    - 科大讯飞星火
    - 智谱清言
    - 其他任何OpenAI兼容的API
    """
    
    # 预定义的API提供商配置
    PROVIDER_CONFIGS = {
        LLMProvider.OPENAI: {
            "base_url": "https://api.openai.com/v1",
            "default_model": "gpt-3.5-turbo",
            "env_key": "OPENAI_API_KEY"
        },
        LLMProvider.DEEPSEEK: {
            "base_url": "https://api.deepseek.com/v1",
            "default_model": "deepseek-chat",
            "env_key": "DEEPSEEK_API_KEY"
        },
        LLMProvider.QIANWEN: {
            "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
            "default_model": "qwen-plus",
            "env_key": "DASHSCOPE_API_KEY"
        },
        LLMProvider.WENXIN: {
            "base_url": "https://aip.baidubce.com/rpc/2.0/ai_custom/v1/wenxinworkshop",
            "default_model": "ernie-3.5-turbo",
            "env_key": "WENXIN_API_KEY"
        },
        LLMProvider.SPARK: {
            "base_url": "https://spark-api-open.xf-yun.com/v1",
            "default_model": "generalv3.5",
            "env_key": "SPARK_API_KEY"
        },
        LLMProvider.ZHIPU: {
            "base_url": "https://open.bigmodel.cn/api/paas/v4",
            "default_model": "glm-4",
            "env_key": "ZHIPU_API_KEY"
        },
    }
    
    def __init__(self, config: LLMConfig):
        super().__init__(config)
        self._apply_provider_defaults()
        self._init_client()
    
    def _apply_provider_defaults(self):
        """应用提供商的默认配置"""
        provider = self.config.provider
        
        if provider in self.PROVIDER_CONFIGS:
            provider_config = self.PROVIDER_CONFIGS[provider]
            
            # 如果没有指定base_url，使用提供商默认值
            if self.config.base_url is None:
                self.config.base_url = provider_config["base_url"]
            
            # 如果没有指定模型，使用提供商默认模型
            if self.config.model == "gpt-3.5-turbo" and provider != LLMProvider.OPENAI:
                self.config.model = provider_config["default_model"]
            
            # 如果没有指定api_key，尝试从环境变量读取
            if self.config.api_key is None:
                env_key = provider_config["env_key"]
                self.config.api_key = os.environ.get(env_key)
                
                # 如果还是没有，尝试通用的 OPENAI_API_KEY
                if self.config.api_key is None:
                    self.config.api_key = os.environ.get("OPENAI_API_KEY")
    
    def _init_client(self):
        """初始化OpenAI客户端"""
        try:
            from openai import OpenAI
            
            if not self.config.api_key:
                raise ValueError(f"未配置API密钥。请设置环境变量或在配置中提供api_key。\n"
                               f"当前提供商: {self.config.provider.value}\n"
                               f"建议的环境变量: {self.PROVIDER_CONFIGS.get(self.config.provider, {}).get('env_key', 'OPENAI_API_KEY')}")
            
            # 创建OpenAI客户端（兼容所有OpenAI格式的API）
            client_kwargs = {
                "api_key": self.config.api_key,
                "timeout": self.config.timeout,
            }
            
            if self.config.base_url:
                client_kwargs["base_url"] = self.config.base_url
            
            self._client = OpenAI(**client_kwargs)
            
        except ImportError:
            raise ImportError(
                "请安装openai库以使用大模型API功能: "
                "pip install openai"
            )
    
    def chat_completion(
        self,
        messages: List[Dict[str, str]],
        **kwargs
    ) -> str:
        """
        发送聊天完成请求
        
        Args:
            messages: 消息列表
            **kwargs: 额外参数（会覆盖配置中的参数）
            
        Returns:
            模型返回的文本内容
        """
        # 合并参数
        params = {
            "model": self.config.model,
            "messages": messages,
            "temperature": self.config.temperature,
            "max_tokens": self.config.max_tokens,
        }
        
        # 添加额外参数
        params.update(self.config.extra_params)
        params.update(kwargs)
        
        # 调用API
        response = self._client.chat.completions.create(**params)
        
        # 提取返回内容
        response_text = response.choices[0].message.content
        
        return response_text


class LLMClientFactory:
    """大模型客户端工厂类"""
    
    @staticmethod
    def create_client(
        provider: str = "openai",
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 4000,
        **kwargs
    ) -> BaseLLMClient:
        """
        创建大模型客户端
        
        Args:
            provider: API提供商名称
                - "openai": OpenAI
                - "deepseek": DeepSeek
                - "qianwen": 阿里通义千问
                - "wenxin": 百度文心一言
                - "spark": 科大讯飞星火
                - "zhipu": 智谱清言
                - "custom": 自定义OpenAI兼容API
            api_key: API密钥
            base_url: API基础URL（用于自定义API）
            model: 模型名称
            temperature: 温度参数（0-2）
            max_tokens: 最大token数
            **kwargs: 额外参数
            
        Returns:
            大模型客户端实例
        """
        # 解析提供商
        try:
            provider_enum = LLMProvider(provider.lower())
        except ValueError:
            # 如果不是预定义的提供商，尝试作为自定义API
            provider_enum = LLMProvider.CUSTOM
        
        # 创建配置
        config = LLMConfig(
            provider=provider_enum,
            api_key=api_key,
            base_url=base_url,
            temperature=temperature,
            max_tokens=max_tokens,
            extra_params=kwargs
        )
        
        if model:
            config.model = model
        
        # 对于CUSTOM类型，需要确保base_url已提供
        if provider_enum == LLMProvider.CUSTOM:
            if not base_url:
                raise ValueError(
                    "使用自定义API时必须提供base_url参数。\n"
                    "示例: base_url='https://api.example.com/v1'"
                )
        
        # 创建客户端（所有提供商都使用OpenAI兼容格式）
        return OpenAICompatibleClient(config)
    
    @staticmethod
    def create_client_from_config(config: LLMConfig) -> BaseLLMClient:
        """
        从配置对象创建客户端
        
        Args:
            config: LLMConfig配置对象
            
        Returns:
            大模型客户端实例
        """
        return OpenAICompatibleClient(config)


def get_available_providers() -> Dict[str, Dict[str, Any]]:
    """
    获取所有可用的API提供商信息
    
    Returns:
        提供商信息字典
    """
    return {
        "openai": {
            "name": "OpenAI",
            "official_name": "OpenAI",
            "base_url": "https://api.openai.com/v1",
            "default_model": "gpt-3.5-turbo",
            "env_key": "OPENAI_API_KEY",
            "models": ["gpt-3.5-turbo", "gpt-4", "gpt-4-turbo", "gpt-4o"],
            "description": "OpenAI官方API，支持GPT系列模型"
        },
        "deepseek": {
            "name": "DeepSeek",
            "official_name": "深度求索",
            "base_url": "https://api.deepseek.com/v1",
            "default_model": "deepseek-chat",
            "env_key": "DEEPSEEK_API_KEY",
            "models": ["deepseek-chat", "deepseek-coder"],
            "description": "国产大模型，DeepSeek系列，性价比高"
        },
        "qianwen": {
            "name": "Qianwen",
            "official_name": "阿里通义千问",
            "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
            "default_model": "qwen-plus",
            "env_key": "DASHSCOPE_API_KEY",
            "models": ["qwen-turbo", "qwen-plus", "qwen-max", "qwen-long"],
            "description": "阿里巴巴出品，通义千问系列模型"
        },
        "wenxin": {
            "name": "Wenxin",
            "official_name": "百度文心一言",
            "base_url": "https://aip.baidubce.com/rpc/2.0/ai_custom/v1/wenxinworkshop",
            "default_model": "ernie-3.5-turbo",
            "env_key": "WENXIN_API_KEY",
            "models": ["ernie-3.5-turbo", "ernie-4.0", "ernie-speed"],
            "description": "百度出品，文心一言（ERNIE）系列模型"
        },
        "spark": {
            "name": "Spark",
            "official_name": "科大讯飞星火",
            "base_url": "https://spark-api-open.xf-yun.com/v1",
            "default_model": "generalv3.5",
            "env_key": "SPARK_API_KEY",
            "models": ["general", "generalv2", "generalv3", "generalv3.5"],
            "description": "科大讯飞出品，星火大模型"
        },
        "zhipu": {
            "name": "Zhipu",
            "official_name": "智谱清言",
            "base_url": "https://open.bigmodel.cn/api/paas/v4",
            "default_model": "glm-4",
            "env_key": "ZHIPU_API_KEY",
            "models": ["glm-4", "glm-3-turbo", "glm-4v"],
            "description": "智谱AI出品，GLM系列模型"
        },
        "custom": {
            "name": "Custom",
            "official_name": "自定义API",
            "base_url": "需要用户提供",
            "default_model": "需要用户提供",
            "env_key": "OPENAI_API_KEY",
            "models": [],
            "description": "自定义OpenAI兼容API，适用于任何兼容OpenAI格式的服务"
        }
    }


def parse_provider_from_model(model: str) -> str:
    """
    根据模型名称尝试推断提供商
    
    Args:
        model: 模型名称
        
    Returns:
        提供商名称
    """
    model_lower = model.lower()
    
    # DeepSeek模型
    if model_lower.startswith("deepseek"):
        return "deepseek"
    
    # 通义千问模型
    if model_lower.startswith("qwen") or model_lower.startswith("qwen-"):
        return "qianwen"
    
    # 文心一言模型
    if model_lower.startswith("ernie"):
        return "wenxin"
    
    # 星火模型
    if model_lower.startswith("general") or model_lower.startswith("spark"):
        return "spark"
    
    # 智谱模型
    if model_lower.startswith("glm"):
        return "zhipu"
    
    # 默认OpenAI
    return "openai"
