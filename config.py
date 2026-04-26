"""
配置文件
包含项目的所有可配置参数
"""

import os
from typing import List, Optional, Dict, Any
from dataclasses import dataclass, field


@dataclass
class LLMProviderConfig:
    """单个API提供商的配置"""
    name: str  # 提供商名称: openai, deepseek, qianwen, wenxin, spark, zhipu, custom
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    model: Optional[str] = None
    temperature: float = 0.7
    max_tokens: int = 4000
    timeout: int = 60
    enabled: bool = False
    extra_params: Dict[str, Any] = field(default_factory=dict)


class Config:
    """配置类"""
    
    # 浏览器历史记录配置
    HISTORY_DAYS: int = 30  # 默认获取最近30天的历史记录
    SAMPLE_RECORDS_LIMIT: int = 50  # 提供给大模型的样本记录数量
    
    # 分析配置
    TOP_DOMAINS_LIMIT: int = 20  # 统计时的域名数量限制
    TOP_KEYWORDS_LIMIT: int = 50  # 统计时的关键词数量限制
    TIME_SPENT_THRESHOLD: int = 1800  # 停留时间计算阈值（秒），超过则不计入
    
    # ============================================
    # 大模型API配置（支持多种提供商）
    # ============================================
    
    # 是否使用模拟模式（不实际调用API，用于测试）
    USE_MOCK_MODE: bool = True
    
    # 默认使用的API提供商
    DEFAULT_LLM_PROVIDER: str = "openai"
    
    # ============================================
    # 各API提供商配置
    # 可以通过环境变量或直接修改这里来配置
    # ============================================
    
    # OpenAI配置
    OPENAI_CONFIG = LLMProviderConfig(
        name="openai",
        api_key=os.environ.get('OPENAI_API_KEY'),
        base_url=os.environ.get('OPENAI_BASE_URL'),
        model=os.environ.get('OPENAI_MODEL', 'gpt-3.5-turbo'),
        enabled=bool(os.environ.get('OPENAI_API_KEY')),
    )
    
    # DeepSeek配置（国产大模型）
    DEEPSEEK_CONFIG = LLMProviderConfig(
        name="deepseek",
        api_key=os.environ.get('DEEPSEEK_API_KEY'),
        base_url=os.environ.get('DEEPSEEK_BASE_URL', 'https://api.deepseek.com/v1'),
        model=os.environ.get('DEEPSEEK_MODEL', 'deepseek-chat'),
        enabled=bool(os.environ.get('DEEPSEEK_API_KEY')),
    )
    
    # 阿里通义千问配置
    QIANWEN_CONFIG = LLMProviderConfig(
        name="qianwen",
        api_key=os.environ.get('DASHSCOPE_API_KEY'),
        base_url=os.environ.get('QIANWEN_BASE_URL', 'https://dashscope.aliyuncs.com/compatible-mode/v1'),
        model=os.environ.get('QIANWEN_MODEL', 'qwen-plus'),
        enabled=bool(os.environ.get('DASHSCOPE_API_KEY')),
    )
    
    # 百度文心一言配置
    WENXIN_CONFIG = LLMProviderConfig(
        name="wenxin",
        api_key=os.environ.get('WENXIN_API_KEY'),
        base_url=os.environ.get('WENXIN_BASE_URL', 'https://aip.baidubce.com/rpc/2.0/ai_custom/v1/wenxinworkshop'),
        model=os.environ.get('WENXIN_MODEL', 'ernie-3.5-turbo'),
        enabled=bool(os.environ.get('WENXIN_API_KEY')),
    )
    
    # 科大讯飞星火配置
    SPARK_CONFIG = LLMProviderConfig(
        name="spark",
        api_key=os.environ.get('SPARK_API_KEY'),
        base_url=os.environ.get('SPARK_BASE_URL', 'https://spark-api-open.xf-yun.com/v1'),
        model=os.environ.get('SPARK_MODEL', 'generalv3.5'),
        enabled=bool(os.environ.get('SPARK_API_KEY')),
    )
    
    # 智谱清言配置
    ZHIPU_CONFIG = LLMProviderConfig(
        name="zhipu",
        api_key=os.environ.get('ZHIPU_API_KEY'),
        base_url=os.environ.get('ZHIPU_BASE_URL', 'https://open.bigmodel.cn/api/paas/v4'),
        model=os.environ.get('ZHIPU_MODEL', 'glm-4'),
        enabled=bool(os.environ.get('ZHIPU_API_KEY')),
    )
    
    # 自定义API配置（兼容OpenAI格式）
    CUSTOM_CONFIG = LLMProviderConfig(
        name="custom",
        api_key=os.environ.get('CUSTOM_API_KEY'),
        base_url=os.environ.get('CUSTOM_BASE_URL'),
        model=os.environ.get('CUSTOM_MODEL'),
        enabled=bool(os.environ.get('CUSTOM_API_KEY') and os.environ.get('CUSTOM_BASE_URL')),
    )
    
    # 所有提供商配置的字典
    PROVIDER_CONFIGS = {
        'openai': OPENAI_CONFIG,
        'deepseek': DEEPSEEK_CONFIG,
        'qianwen': QIANWEN_CONFIG,
        'wenxin': WENXIN_CONFIG,
        'spark': SPARK_CONFIG,
        'zhipu': ZHIPU_CONFIG,
        'custom': CUSTOM_CONFIG,
    }
    
    # ============================================
    # 安全配置
    # ============================================
    
    SECRET_KEY = os.environ.get(
        'SECRET_KEY', 
        'dev-secret-key-change-in-production-123456'
    )
    
    # 网站分类配置（可以在这里添加自定义分类）
    CUSTOM_CATEGORIES: dict = {}
    
    # 输出配置
    OUTPUT_DIR: str = os.path.join(os.path.dirname(__file__), 'output')
    OUTPUT_FORMAT: str = 'json'  # 支持 json, txt, all
    SAVE_HISTORY: bool = True  # 是否保存原始历史记录
    SAVE_REPORT: bool = True  # 是否保存分析报告
    
    # 工作时间配置
    WORK_START_HOUR: int = 9
    WORK_END_HOUR: int = 18
    WORK_DAYS: List[int] = [0, 1, 2, 3, 4]  # 周一到周五
    
    @classmethod
    def setup_output_dir(cls):
        """创建输出目录"""
        if not os.path.exists(cls.OUTPUT_DIR):
            os.makedirs(cls.OUTPUT_DIR)
    
    @classmethod
    def get_provider_config(cls, provider_name: str = None) -> LLMProviderConfig:
        """
        获取指定提供商的配置
        
        Args:
            provider_name: 提供商名称，如果为None则使用默认提供商
            
        Returns:
            提供商配置对象
        """
        if provider_name is None:
            provider_name = cls.DEFAULT_LLM_PROVIDER
        
        provider_name = provider_name.lower()
        
        if provider_name not in cls.PROVIDER_CONFIGS:
            raise ValueError(
                f"不支持的API提供商: {provider_name}\n"
                f"支持的提供商: {list(cls.PROVIDER_CONFIGS.keys())}"
            )
        
        return cls.PROVIDER_CONFIGS[provider_name]
    
    @classmethod
    def get_enabled_providers(cls) -> List[str]:
        """
        获取所有已配置（有API密钥）的提供商列表
        
        Returns:
            已配置的提供商名称列表
        """
        enabled = []
        for name, config in cls.PROVIDER_CONFIGS.items():
            if config.enabled or config.api_key:
                enabled.append(name)
        return enabled
    
    @classmethod
    def update_from_env(cls):
        """从环境变量更新配置"""
        # 读取环境变量中的通用配置
        env_mapping = {
            'HISTORY_DAYS': int,
            'SAMPLE_RECORDS_LIMIT': int,
            'TOP_DOMAINS_LIMIT': int,
            'TOP_KEYWORDS_LIMIT': int,
            'TIME_SPENT_THRESHOLD': int,
            'DEFAULT_LLM_PROVIDER': str,
            'USE_MOCK_MODE': lambda x: x.lower() in ('true', '1', 'yes'),
            'OUTPUT_DIR': str,
            'OUTPUT_FORMAT': str,
            'SAVE_HISTORY': lambda x: x.lower() in ('true', '1', 'yes'),
            'SAVE_REPORT': lambda x: x.lower() in ('true', '1', 'yes'),
            'WORK_START_HOUR': int,
            'WORK_END_HOUR': int,
        }
        
        for env_name, converter in env_mapping.items():
            env_value = os.environ.get(env_name)
            if env_value is not None:
                try:
                    setattr(cls, env_name, converter(env_value))
                except (ValueError, TypeError):
                    pass
        
        # 更新各提供商的enabled状态
        for name, config in cls.PROVIDER_CONFIGS.items():
            if config.api_key:
                config.enabled = True


# 初始化时更新配置
Config.update_from_env()
