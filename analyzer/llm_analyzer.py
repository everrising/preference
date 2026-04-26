"""
大模型分析模块
使用大模型对用户浏览记录进行深度分析
"""

import json
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, asdict
import os


@dataclass
class PersonalityAnalysis:
    """性格分析结果"""
    introversion_extroversion: Optional[str] = None
    thinking_feeling: Optional[str] = None
    judging_perceiving: Optional[str] = None
    openness: Optional[str] = None
    conscientiousness: Optional[str] = None
    emotional_stability: Optional[str] = None
    agreeableness: Optional[str] = None


@dataclass
class LifestyleAnalysis:
    """生活习惯分析结果"""
    work_life_balance: Optional[str] = None
    tech_savviness: Optional[str] = None
    learning_attitude: Optional[str] = None
    entertainment_preference: Optional[str] = None
    shopping_habits: Optional[str] = None
    health_awareness: Optional[str] = None
    social_engagement: Optional[str] = None


@dataclass
class InterestDomain:
    """兴趣领域"""
    name: str
    confidence: float
    evidence: List[str]
    description: Optional[str] = None


@dataclass
class KeyInsight:
    """核心特点洞察"""
    id: int
    category: str
    title: str
    content: str
    confidence: float
    evidence: List[str]


@dataclass
class LLMAnalysisResult:
    """大模型分析结果"""
    summary: str
    key_insights: List[KeyInsight]
    personality: PersonalityAnalysis
    lifestyle: LifestyleAnalysis
    interests: List[InterestDomain]
    recommendations: List[str]
    risk_warnings: List[str]
    raw_response: Optional[str] = None


class LLMPrompts:
    """大模型提示词管理类"""
    
    @staticmethod
    def get_system_prompt() -> str:
        """
        获取系统提示词
        定义大模型的角色和任务
        """
        return """你是一位专业的用户行为分析师和心理学家，擅长通过分析用户的网络浏览行为来推断其性格特征、生活习惯和兴趣爱好。

你的核心任务：
1. 分析用户的浏览记录数据，提取有价值的行为模式
2. 基于行为模式推断用户的性格特征（参考MBTI和大五人格模型）
3. 分析用户的生活习惯和作息规律
4. 识别用户的主要兴趣领域和关注重点
5. 提供个性化的建议和洞察

分析原则：
- 基于事实：所有推断必须有数据支持，避免无端猜测
- 保持客观：不进行价值判断，只描述行为特征
- 考虑上下文：结合访问时间、频率、内容类型综合分析
- 给出置信度：对不确定的推断要说明可能性程度

输出格式：
请以JSON格式输出分析结果，结构如下。重要要求：总共生成恰好20个核心特点，按重要性排序。

特点分配建议：
- 性格特征：7个特点（7个维度各1个）
- 生活习惯：7个特点（7个维度各1个）
- 兴趣领域：3个特点（最重要的3个兴趣）
- 综合洞察：3个特点（从建议和风险中提炼）

{
    "summary": "整体分析摘要（1-2句话）",
    "key_insights": [
        {
            "id": 1,
            "category": "性格特征",
            "title": "内向/外向倾向",
            "content": "具体的特点描述，基于数据的推断",
            "confidence": 0.85,
            "evidence": ["证据1", "证据2"]
        },
        {
            "id": 2,
            "category": "性格特征",
            "title": "思考/情感倾向",
            "content": "具体的特点描述",
            "confidence": 0.80,
            "evidence": ["证据1"]
        }
    ],
    "personality": {
        "introversion_extroversion": "内向/外向倾向描述",
        "thinking_feeling": "思考/情感倾向描述",
        "judging_perceiving": "判断/知觉倾向描述",
        "openness": "开放性描述",
        "conscientiousness": "尽责性描述",
        "emotional_stability": "情绪稳定性描述",
        "agreeableness": "宜人性描述"
    },
    "lifestyle": {
        "work_life_balance": "工作生活平衡分析",
        "tech_savviness": "科技熟练度分析",
        "learning_attitude": "学习态度分析",
        "entertainment_preference": "娱乐偏好分析",
        "shopping_habits": "购物习惯分析",
        "health_awareness": "健康意识分析",
        "social_engagement": "社交活跃度分析"
    },
    "interests": [
        {
            "name": "兴趣领域名称",
            "confidence": 0.95,
            "evidence": ["证据1", "证据2"],
            "description": "详细描述"
        }
    ],
    "recommendations": [
        "个性化建议1",
        "个性化建议2"
    ],
    "risk_warnings": [
        "潜在风险提示1",
        "潜在风险提示2"
    ]
}

关键要求：
1. key_insights 数组必须恰好包含20个条目
2. 每个特点要有明确的标题、内容、置信度和证据
3. 按重要性排序，最重要的特点放在前面
4. 所有推断必须基于提供的数据，避免猜测
5. 置信度范围0-1，基于证据充分程度判断"""

    @staticmethod
    def get_analysis_prompt(statistics_report: Dict[str, Any], sample_records: List[Dict] = None) -> str:
        """
        获取分析提示词
        
        Args:
            statistics_report: 统计分析报告
            sample_records: 样本浏览记录（可选）
            
        Returns:
            完整的分析提示词
        """
        # 构建统计数据摘要
        summary = statistics_report.get('summary', {})
        domain_analysis = statistics_report.get('domain_analysis', {})
        category_analysis = statistics_report.get('category_analysis', {})
        time_analysis = statistics_report.get('time_analysis', {})
        keyword_analysis = statistics_report.get('keyword_analysis', {})
        browser_analysis = statistics_report.get('browser_analysis', {})
        
        prompt_parts = []
        
        # 基础信息
        prompt_parts.append("## 用户浏览行为统计数据\n")
        
        prompt_parts.append("### 总体情况")
        prompt_parts.append(f"- 总访问次数: {summary.get('total_visits', 0)} 次")
        prompt_parts.append(f"- 访问域名数: {summary.get('total_domains', 0)} 个")
        prompt_parts.append(f"- 统计周期: {summary.get('total_days', 0)} 天")
        prompt_parts.append(f"- 日均访问量: {summary.get('avg_visits_per_day', 0)} 次")
        prompt_parts.append(f"- 总浏览时长: {summary.get('total_time_spent_formatted', '0秒')}\n")
        
        # 热门域名
        top_domains = domain_analysis.get('top_by_visits', [])[:10]
        if top_domains:
            prompt_parts.append("### 访问最多的网站（前10名）")
            for i, domain in enumerate(top_domains, 1):
                prompt_parts.append(
                    f"{i}. {domain.get('domain', '未知')} "
                    f"- 访问 {domain.get('visit_count', 0)} 次, "
                    f"停留 {domain.get('time_spent_formatted', '0秒')}"
                )
            prompt_parts.append("")
        
        # 停留时间最长的域名
        top_time_domains = domain_analysis.get('top_by_time', [])[:10]
        if top_time_domains:
            prompt_parts.append("### 停留时间最长的网站（前10名）")
            for i, domain in enumerate(top_time_domains, 1):
                prompt_parts.append(
                    f"{i}. {domain.get('domain', '未知')} "
                    f"- 停留 {domain.get('time_spent_formatted', '0秒')}, "
                    f"访问 {domain.get('visit_count', 0)} 次"
                )
            prompt_parts.append("")
        
        # 网站分类
        categories = category_analysis.get('by_visits', [])
        if categories:
            prompt_parts.append("### 网站访问分类")
            for cat in categories:
                prompt_parts.append(
                    f"- {cat.get('category', '其他')}: "
                    f"{cat.get('visit_count', 0)} 次 "
                    f"({cat.get('visit_percentage', 0)}%), "
                    f"停留 {cat.get('time_spent_formatted', '0秒')}"
                )
            prompt_parts.append("")
        
        # 主要兴趣领域
        primary_interests = category_analysis.get('primary_interests', [])
        if primary_interests:
            prompt_parts.append("### 主要关注领域（占比≥10%）")
            for interest in primary_interests:
                prompt_parts.append(
                    f"- {interest.get('category', '其他')}: "
                    f"{interest.get('visit_percentage', 0)}% 的访问"
                )
            prompt_parts.append("")
        
        # 时间模式
        time_data = time_analysis
        prompt_parts.append("### 时间模式分析")
        prompt_parts.append(f"- 最活跃时段: {time_data.get('peak_hour', '未知')} 点 "
                           f"(访问 {time_data.get('peak_hour_visits', 0)} 次)")
        prompt_parts.append(f"- 最活跃星期: {time_data.get('peak_day', '未知')} "
                           f"(访问 {time_data.get('peak_day_visits', 0)} 次)")
        
        work_time = time_data.get('work_time', {})
        non_work_time = time_data.get('non_work_time', {})
        prompt_parts.append(f"- 工作时间访问: {work_time.get('visits', 0)} 次 "
                           f"({work_time.get('percentage', 0)}%)")
        prompt_parts.append(f"- 非工作时间访问: {non_work_time.get('visits', 0)} 次 "
                           f"({non_work_time.get('percentage', 0)}%)\n")
        
        # 时间段分布
        time_of_day = time_data.get('time_of_day_distribution', {})
        if time_of_day:
            prompt_parts.append("### 各时段访问分布")
            for period, count in time_of_day.items():
                prompt_parts.append(f"- {period}: {count} 次")
            prompt_parts.append("")
        
        # 关键词
        keywords = keyword_analysis.get('top_keywords', [])[:20]
        if keywords:
            prompt_parts.append("### 高频关键词（前20个）")
            keyword_strs = [f"{kw.get('keyword', '')}({kw.get('count', 0)})" for kw in keywords]
            prompt_parts.append(", ".join(keyword_strs) + "\n")
        
        # 浏览器使用
        browsers = browser_analysis.get('distribution', [])
        if browsers:
            prompt_parts.append("### 浏览器使用情况")
            for browser in browsers:
                prompt_parts.append(
                    f"- {browser.get('browser', '未知')}: "
                    f"{browser.get('visit_count', 0)} 次 "
                    f"({browser.get('percentage', 0)}%)"
                )
            prompt_parts.append("")
        
        # 样本记录（如果提供）
        if sample_records and len(sample_records) > 0:
            prompt_parts.append("### 最近浏览记录样本（前20条）")
            for i, record in enumerate(sample_records[:20], 1):
                url = record.get('url', '')
                title = record.get('title', '')
                domain = record.get('domain', '')
                visit_time = record.get('visit_time', '')
                
                prompt_parts.append(
                    f"{i}. [{visit_time}] {title or '无标题'} - {domain}\n   URL: {url[:100]}..."
                    if len(url) > 100 else
                    f"{i}. [{visit_time}] {title or '无标题'} - {domain}\n   URL: {url}"
                )
            prompt_parts.append("")
        
        # 分析要求
        prompt_parts.append("""
## 分析要求

请基于以上数据，进行以下分析：

### 1. 性格特征分析（参考MBTI和大五人格模型）
- 内向/外向倾向：从社交网站使用频率、互动类网站访问情况判断
- 思考/情感倾向：从内容偏好（理性分析 vs 情感内容）判断
- 判断/知觉倾向：从访问时间规律性、计划类网站使用判断
- 开放性：从内容多样性、探索类网站访问判断
- 尽责性：从工作相关网站访问、学习类网站使用判断
- 情绪稳定性：从心理健康相关网站、内容类型判断
- 宜人性：从社交互动方式、帮助类网站使用判断

### 2. 生活习惯分析
- 工作生活平衡：工作时间与非工作时间的访问模式
- 科技熟练度：技术网站、开发工具的使用频率
- 学习态度：教育类网站、知识平台的访问情况
- 娱乐偏好：视频、游戏、社交媒体的使用模式
- 购物习惯：电商网站访问频率、时间分布
- 健康意识：医疗健康类网站访问情况
- 社交活跃度：社交媒体使用频率、互动类型

### 3. 兴趣领域识别
- 找出用户最关注的3-5个兴趣领域
- 为每个领域提供证据支持
- 评估置信度（0-1）

### 4. 核心特点提炼（最重要的部分）

请从所有分析维度中提炼出**恰好20个核心特点**，按重要性排序。每个特点需要：

**特点分类（共20个）：**
1. **性格特征（7个）**：内向/外向、思考/情感、判断/知觉、开放性、尽责性、情绪稳定性、宜人性
2. **生活习惯（7个）**：工作生活平衡、科技熟练度、学习态度、娱乐偏好、购物习惯、健康意识、社交活跃度
3. **兴趣领域（3个）**：最重要的3个兴趣领域
4. **综合洞察（3个）**：从建议和风险中提炼的关键洞察

**每个特点的格式：**
- id: 序号（1-20）
- category: 分类名称
- title: 特点标题（简短明了）
- content: 详细描述（1-2句话）
- confidence: 置信度（0-1）
- evidence: 支持证据列表

### 5. 个性化建议
- 基于用户兴趣提供内容推荐方向
- 基于行为模式提供生活建议
- 基于时间模式提供效率建议

### 6. 潜在风险提示
- 过度使用某些类型网站的风险
- 工作生活失衡的可能性
- 信息茧房风险（内容多样性不足）

请以JSON格式输出你的分析结果，确保所有字段都有合理的内容。**特别注意：key_insights数组必须恰好包含20个特点。**
""")
        
        return "\n".join(prompt_parts)


class LLMAnalyzer:
    """大模型分析器类
    支持多种API提供商：OpenAI、DeepSeek、通义千问、文心一言、星火、智谱清言等
    """
    
    def __init__(
        self,
        provider: str = None,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 4000,
        **kwargs
    ):
        """
        初始化大模型分析器
        
        Args:
            provider: API提供商名称，支持：
                - "openai": OpenAI官方API
                - "deepseek": DeepSeek国产大模型
                - "qianwen": 阿里通义千问
                - "wenxin": 百度文心一言
                - "spark": 科大讯飞星火
                - "zhipu": 智谱清言
                - "custom": 自定义OpenAI兼容API
            api_key: API密钥，如果不指定则从对应环境变量读取
            base_url: API基础URL（用于自定义API）
            model: 使用的模型名称
            temperature: 温度参数（0-2），越低越确定
            max_tokens: 最大输出token数
            **kwargs: 额外参数
        """
        self.prompts = LLMPrompts()
        self._client = None
        self._provider_config = None
        
        # 导入配置
        try:
            from config import Config
            config_available = True
        except ImportError:
            config_available = False
        
        # 确定提供商
        if provider is None:
            if config_available:
                provider = Config.DEFAULT_LLM_PROVIDER
            else:
                provider = "openai"
        
        self.provider = provider.lower()
        
        # 获取配置
        if config_available:
            try:
                self._provider_config = Config.get_provider_config(self.provider)
            except ValueError:
                self._provider_config = None
        
        # 使用传入的参数覆盖配置
        self.api_key = api_key
        self.base_url = base_url
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.extra_params = kwargs
        
        # 如果没有传入api_key，尝试从配置或环境变量获取
        if self.api_key is None:
            if self._provider_config and self._provider_config.api_key:
                self.api_key = self._provider_config.api_key
            else:
                # 尝试通用的环境变量
                self.api_key = os.environ.get('OPENAI_API_KEY')
        
        # 如果没有传入model，尝试从配置获取
        if self.model is None:
            if self._provider_config and self._provider_config.model:
                self.model = self._provider_config.model
            else:
                # 根据提供商设置默认模型
                default_models = {
                    'openai': 'gpt-3.5-turbo',
                    'deepseek': 'deepseek-chat',
                    'qianwen': 'qwen-plus',
                    'wenxin': 'ernie-3.5-turbo',
                    'spark': 'generalv3.5',
                    'zhipu': 'glm-4',
                    'custom': 'gpt-3.5-turbo',
                }
                self.model = default_models.get(self.provider, 'gpt-3.5-turbo')
        
        # 如果没有传入base_url，尝试从配置获取
        if self.base_url is None:
            if self._provider_config and self._provider_config.base_url:
                self.base_url = self._provider_config.base_url
        
        # 合并额外参数
        if self._provider_config:
            self.extra_params.update(self._provider_config.extra_params)
    
    def _init_client(self):
        """初始化API客户端"""
        if self._client is not None:
            return
        
        try:
            from .llm_client import LLMClientFactory, LLMConfig, LLMProvider
            
            # 解析提供商枚举
            try:
                provider_enum = LLMProvider(self.provider)
            except ValueError:
                provider_enum = LLMProvider.CUSTOM
            
            # 创建配置
            client_config = LLMConfig(
                provider=provider_enum,
                api_key=self.api_key,
                base_url=self.base_url,
                model=self.model,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                extra_params=self.extra_params
            )
            
            # 创建客户端
            self._client = LLMClientFactory.create_client_from_config(client_config)
            
        except ImportError:
            raise ImportError(
                "请安装openai库以使用大模型API功能: "
                "pip install openai"
            )
    
    def analyze(
        self,
        statistics_report: Dict[str, Any],
        sample_records: List[Dict] = None,
        use_mock: bool = True
    ) -> LLMAnalysisResult:
        """
        执行大模型分析
        
        Args:
            statistics_report: 统计分析报告
            sample_records: 样本浏览记录
            use_mock: 是否使用模拟模式（用于测试，不实际调用API）
            
        Returns:
            大模型分析结果
        """
        if use_mock:
            return self._generate_mock_analysis(statistics_report, sample_records)
        
        # 实际调用API
        return self._call_llm_api(statistics_report, sample_records)
    
    def _generate_mock_analysis(
        self,
        statistics_report: Dict[str, Any],
        sample_records: List[Dict] = None
    ) -> LLMAnalysisResult:
        """
        生成模拟分析结果（用于测试和演示）
        
        基于统计数据生成合理的分析，而非随机生成
        """
        # 从统计报告提取关键信息
        summary = statistics_report.get('summary', {})
        category_analysis = statistics_report.get('category_analysis', {})
        time_analysis = statistics_report.get('time_analysis', {})
        domain_analysis = statistics_report.get('domain_analysis', {})
        
        categories = category_analysis.get('by_visits', [])
        primary_interests = category_analysis.get('primary_interests', [])
        
        # 构建摘要
        total_visits = summary.get('total_visits', 0)
        total_domains = summary.get('total_domains', 0)
        total_days = summary.get('total_days', 0)
        total_time = summary.get('total_time_spent_formatted', '0秒')
        
        summary_text = f"根据您最近{total_days}天的{total_visits}次浏览记录（覆盖{total_domains}个域名，总浏览时长约{total_time}），我们进行了详细分析。"
        
        # 分析主要兴趣领域
        interest_domains = []
        for interest in primary_interests[:5]:
            category = interest.get('category', '其他')
            percentage = interest.get('visit_percentage', 0)
            
            # 生成证据
            evidence = []
            top_domains = domain_analysis.get('top_by_visits', [])[:5]
            for domain in top_domains:
                if categorize_website_simple(domain.get('domain', '')) == category:
                    evidence.append(f"频繁访问 {domain.get('domain', '')}")
                    break
            
            if not evidence:
                evidence.append(f"该分类占总访问量的{percentage}%")
            
            # 生成描述
            descriptions = {
                '技术开发': "您对编程开发、技术学习有浓厚兴趣，经常访问技术文档、开发社区和编程教程网站。",
                '新闻媒体': "您关注时事新闻和行业动态，保持着良好的信息获取习惯。",
                '社交媒体': "您活跃于社交平台，注重社交互动和人际关系维护。",
                '视频娱乐': "您喜欢通过视频内容获取娱乐和信息，视频平台是您重要的休闲方式。",
                '购物电商': "您有一定的网购习惯，电商平台是您购物的重要渠道。",
                '教育学习': "您注重自我提升和学习，经常访问教育平台和学习资源网站。",
                '搜索引擎': "您善于使用搜索引擎获取信息，具有较强的信息检索能力。",
                '金融理财': "您关注投资理财，可能有一定的金融投资需求或兴趣。",
                '工具服务': "您效率意识强，善于使用各类工具提升工作和生活效率。"
            }
            
            description = descriptions.get(
                category,
                f"您对{category}领域有较高关注度，该领域网站在您的浏览行为中占有较大比重。"
            )
            
            interest_domains.append(InterestDomain(
                name=category,
                confidence=min(percentage / 100 + 0.3, 1.0),
                evidence=evidence,
                description=description
            ))
        
        # 性格分析
        work_time = time_analysis.get('work_time', {})
        work_percentage = work_time.get('percentage', 0)
        
        has_tech = any(cat.get('category') == '技术开发' for cat in categories)
        has_social = any(cat.get('category') == '社交媒体' for cat in categories)
        has_edu = any(cat.get('category') == '教育学习' for cat in categories)
        has_news = any(cat.get('category') == '新闻媒体' for cat in categories)
        
        personality = PersonalityAnalysis()
        
        # 内向/外向
        if has_social:
            personality.introversion_extroversion = "您在社交平台上较为活跃，显示出一定的外向倾向。您善于通过网络保持社交联系，可能享受与人互动的过程。"
        else:
            personality.introversion_extroversion = "您的社交网络使用相对较少，可能更倾向于内向型性格。您可能更享受独处时光，通过阅读、学习等方式充实自己。"
        
        # 思考/情感
        if has_tech or has_edu:
            personality.thinking_feeling = "您对技术和学习类内容有较高兴趣，显示出较强的思考型特征。您善于理性分析问题，注重逻辑和事实。"
        else:
            personality.thinking_feeling = "您的浏览内容相对均衡，可能兼具思考和情感特质。您在决策时可能会综合考虑理性分析和情感因素。"
        
        # 判断/知觉
        if work_percentage > 50:
            personality.judging_perceiving = "您在工作时间的网络使用较为频繁，显示出一定的计划性和组织性。您可能倾向于提前规划，按部就班地完成任务。"
        else:
            personality.judging_perceiving = "您在非工作时间的网络使用较多，可能更倾向于灵活随性的生活方式。您可能善于适应变化，享受探索的过程。"
        
        # 开放性
        if total_domains > 50 or has_news:
            personality.openness = "您访问的网站类型多样，显示出较高的开放性。您好奇心强，乐于探索新领域和新事物。"
        else:
            personality.openness = "您的浏览内容相对集中在特定领域，可能更倾向于深入钻研熟悉的主题，而非广泛涉猎。"
        
        # 尽责性
        if has_edu or has_tech:
            personality.conscientiousness = "您对学习和技术提升有较高投入，显示出较强的尽责性。您目标明确，自律性强，注重自我提升。"
        else:
            personality.conscientiousness = "您的浏览内容以休闲娱乐为主，可能更倾向于享受当下。您可能需要更多的外部激励来保持专注和计划性。"
        
        # 情绪稳定性
        personality.emotional_stability = "基于您的浏览模式，暂时没有发现明显的情绪波动相关迹象。您的网络使用相对稳定和理性。"
        
        # 宜人性
        if has_social:
            personality.agreeableness = "您活跃于社交平台，显示出一定的宜人性。您可能善于合作，注重人际关系和谐。"
        else:
            personality.agreeableness = "您的社交网络使用相对较少，可能更倾向于独立思考和决策。您可能更看重事情的客观结果而非人际关系。"
        
        # 生活习惯分析
        lifestyle = LifestyleAnalysis()
        
        # 工作生活平衡
        if work_percentage > 60:
            lifestyle.work_life_balance = "您在工作时间的网络使用占比较高（超过60%），可能需要关注工作生活平衡。建议适当增加非工作时间的休闲活动。"
        elif work_percentage > 40:
            lifestyle.work_life_balance = "您的工作时间和非工作时间网络使用相对均衡，显示出较好的工作生活平衡意识。"
        else:
            lifestyle.work_life_balance = "您的网络使用主要集中在非工作时间，可能需要关注工作效率和专注力。建议在工作期间减少非必要的网络使用。"
        
        # 科技熟练度
        if has_tech:
            lifestyle.tech_savviness = "您对技术开发类网站有较高访问量，显示出较强的科技熟练度。您可能熟悉各类开发工具和技术平台，是一位技术爱好者或专业人士。"
        else:
            lifestyle.tech_savviness = "您对技术网站的访问相对较少，但仍能有效使用网络工具。您可能更关注网络的实用价值而非技术细节。"
        
        # 学习态度
        if has_edu:
            lifestyle.learning_attitude = "您经常访问教育学习类网站，显示出积极的学习态度。您注重自我提升，善于利用网络资源进行学习。"
        elif has_tech:
            lifestyle.learning_attitude = "您通过技术网站进行自主学习，显示出较强的自学能力。您可能更倾向于实践导向的学习方式。"
        else:
            lifestyle.learning_attitude = "您的教育类网站访问相对较少。建议更多利用网络学习资源，拓宽知识面。"
        
        # 娱乐偏好
        has_video = any(cat.get('category') == '视频娱乐' for cat in categories)
        has_game = any(cat.get('category') == '游戏娱乐' for cat in categories)
        has_music = any(cat.get('category') == '音乐音频' for cat in categories)
        
        if has_video and has_game:
            lifestyle.entertainment_preference = "您的娱乐方式多样，既喜欢视频内容也享受游戏娱乐。您善于通过多种方式放松身心。"
        elif has_video:
            lifestyle.entertainment_preference = "视频平台是您主要的娱乐方式。您可能喜欢通过观看视频获取信息和放松心情。"
        elif has_game:
            lifestyle.entertainment_preference = "游戏是您重要的娱乐方式。您可能享受游戏带来的挑战和社交互动。"
        else:
            lifestyle.entertainment_preference = "您的娱乐类网站访问相对均衡，可能更倾向于多元化的休闲方式。"
        
        # 购物习惯
        has_shopping = any(cat.get('category') == '购物电商' for cat in categories)
        if has_shopping:
            lifestyle.shopping_habits = "您有一定的网购习惯，电商平台是您购物的重要渠道。建议关注购物时间和消费理性。"
        else:
            lifestyle.shopping_habits = "您的电商网站访问相对较少，可能更倾向于线下购物或有节制的网购习惯。"
        
        # 健康意识
        has_health = any(cat.get('category') == '医疗健康' for cat in categories)
        if has_health:
            lifestyle.health_awareness = "您关注医疗健康类信息，显示出较好的健康意识。您可能注重身体状况，善于通过网络获取健康知识。"
        else:
            lifestyle.health_awareness = "您对健康类网站的关注相对较少。建议增加对健康信息的关注，培养良好的健康管理习惯。"
        
        # 社交活跃度
        if has_social:
            lifestyle.social_engagement = "您在社交平台上较为活跃，显示出较强的社交参与度。您善于通过网络维持社交关系，可能拥有较广的社交圈。"
        else:
            lifestyle.social_engagement = "您的社交网络使用相对较少，可能更倾向于线下社交或小范围的人际互动。这反映出您可能更注重深度社交而非广度。"
        
        # 生成建议
        recommendations = []
        
        if has_tech:
            recommendations.append("考虑到您对技术的兴趣，建议关注更多前沿技术趋势，可参加线上技术社区的讨论和活动。")
        
        if has_edu:
            recommendations.append("您的学习态度积极，建议制定更系统的学习计划，将零散的学习时间整合起来。")
        
        if work_percentage > 60:
            recommendations.append("工作时间网络使用较多，建议设置番茄工作法，定时休息，避免长时间连续工作。")
        
        if not has_health:
            recommendations.append("建议增加对健康信息的关注，培养定期体检和运动的习惯。")
        
        if total_domains < 30:
            recommendations.append("您的浏览内容相对集中，建议适当拓宽信息获取渠道，避免信息茧房效应。")
        
        if not recommendations:
            recommendations.append("您的网络使用习惯整体健康，建议继续保持良好的时间管理和内容选择。")
            recommendations.append("定期回顾自己的浏览行为，确保网络使用与个人目标保持一致。")
        
        # 风险提示
        risk_warnings = []
        
        if total_visits > 1000 and total_days < 30:
            avg_daily = total_visits / total_days
            if avg_daily > 50:
                risk_warnings.append(f"您的日均浏览量较高（约{int(avg_daily)}次/天），建议关注网络使用时间，避免过度依赖网络。")
        
        if work_percentage < 30 and total_days > 7:
            risk_warnings.append("工作时间网络使用占比较低，如果您是在职人员，建议关注工作期间的网络使用效率。")
        
        if not risk_warnings:
            risk_warnings.append("未发现明显的风险行为，请继续保持健康的网络使用习惯。")
        
        key_insights = []
        insight_id = 1
        
        def create_insight(category, title, content, confidence, evidence):
            nonlocal insight_id
            insight = KeyInsight(
                id=insight_id,
                category=category,
                title=title,
                content=content,
                confidence=confidence,
                evidence=evidence if isinstance(evidence, list) else [evidence]
            )
            key_insights.append(insight)
            insight_id += 1
        
        top_domains_list = domain_analysis.get('top_by_visits', [])[:3]
        domain_evidence = [f"频繁访问 {d.get('domain', '未知')}" for d in top_domains_list] if top_domains_list else ["基于浏览行为分析"]
        
        create_insight(
            "性格特征", "内向/外向倾向",
            personality.introversion_extroversion,
            0.85 if has_social else 0.75,
            ["社交网站访问频率" if has_social else "社交网站访问较少"] + domain_evidence[:1]
        )
        
        create_insight(
            "性格特征", "思考/情感倾向",
            personality.thinking_feeling,
            0.80 if has_tech or has_edu else 0.65,
            ["技术/学习类网站访问" if has_tech or has_edu else "内容偏好相对均衡"]
        )
        
        create_insight(
            "性格特征", "判断/知觉倾向",
            personality.judging_perceiving,
            0.75 if work_percentage > 50 else 0.70,
            [f"工作时间访问占比 {work_percentage}%"]
        )
        
        create_insight(
            "性格特征", "开放性",
            personality.openness,
            0.80 if total_domains > 50 or has_news else 0.65,
            [f"访问域名数: {total_domains} 个"]
        )
        
        create_insight(
            "性格特征", "尽责性",
            personality.conscientiousness,
            0.85 if has_edu or has_tech else 0.60,
            ["教育/技术类网站访问情况" if has_edu or has_tech else "休闲娱乐类内容为主"]
        )
        
        create_insight(
            "性格特征", "情绪稳定性",
            personality.emotional_stability,
            0.70,
            ["浏览模式相对稳定"]
        )
        
        create_insight(
            "性格特征", "宜人性",
            personality.agreeableness,
            0.75 if has_social else 0.65,
            ["社交平台活跃度" if has_social else "社交网络使用较少"]
        )
        
        create_insight(
            "生活习惯", "工作生活平衡",
            lifestyle.work_life_balance,
            0.80,
            [f"工作时间访问占比 {work_percentage}%"]
        )
        
        create_insight(
            "生活习惯", "科技熟练度",
            lifestyle.tech_savviness,
            0.85 if has_tech else 0.60,
            ["技术开发类网站访问频率" if has_tech else "技术网站访问较少"]
        )
        
        create_insight(
            "生活习惯", "学习态度",
            lifestyle.learning_attitude,
            0.80 if has_edu or has_tech else 0.55,
            ["教育学习类网站访问情况" if has_edu or has_tech else "教育类网站访问较少"]
        )
        
        create_insight(
            "生活习惯", "娱乐偏好",
            lifestyle.entertainment_preference,
            0.75,
            ["视频/游戏类网站访问模式"]
        )
        
        create_insight(
            "生活习惯", "购物习惯",
            lifestyle.shopping_habits,
            0.70 if has_shopping else 0.55,
            ["电商网站访问频率" if has_shopping else "电商网站访问较少"]
        )
        
        create_insight(
            "生活习惯", "健康意识",
            lifestyle.health_awareness,
            0.75 if has_health else 0.50,
            ["医疗健康类网站关注情况" if has_health else "健康类网站关注较少"]
        )
        
        create_insight(
            "生活习惯", "社交活跃度",
            lifestyle.social_engagement,
            0.80 if has_social else 0.55,
            ["社交平台活跃度" if has_social else "社交网络使用较少"]
        )
        
        for i, interest in enumerate(interest_domains[:3], 1):
            create_insight(
                "兴趣领域", f"主要兴趣领域 {i}",
                interest.description,
                interest.confidence,
                interest.evidence
            )
        
        if recommendations:
            create_insight(
                "综合洞察", "个性化建议",
                recommendations[0],
                0.75,
                ["基于行为模式分析"]
            )
        
        if len(recommendations) > 1:
            create_insight(
                "综合洞察", "优化方向",
                recommendations[1],
                0.70,
                ["基于时间模式分析"]
            )
        
        if risk_warnings:
            create_insight(
                "综合洞察", "风险提示",
                risk_warnings[0],
                0.65,
                ["基于统计数据评估"]
            )
        
        while len(key_insights) < 20:
            create_insight(
                "综合洞察", f"补充洞察 {len(key_insights) - 17}",
                "您的浏览行为显示出较为规律的上网习惯，建议继续保持良好的网络使用方式。",
                0.60,
                ["整体行为模式分析"]
            )
        
        key_insights = key_insights[:20]
        for i, insight in enumerate(key_insights):
            insight.id = i + 1
        
        return LLMAnalysisResult(
            summary=summary_text,
            key_insights=key_insights,
            personality=personality,
            lifestyle=lifestyle,
            interests=interest_domains,
            recommendations=recommendations,
            risk_warnings=risk_warnings,
            raw_response="模拟模式分析结果"
        )
    
    def _call_llm_api(
        self,
        statistics_report: Dict[str, Any],
        sample_records: List[Dict] = None
    ) -> LLMAnalysisResult:
        """
        实际调用大模型API
        
        支持多种API提供商：OpenAI、DeepSeek、通义千问、文心一言、星火、智谱清言等
        
        注意：需要安装openai库并配置API密钥
        """
        if not self.api_key:
            provider_names = {
                'openai': 'OPENAI_API_KEY',
                'deepseek': 'DEEPSEEK_API_KEY',
                'qianwen': 'DASHSCOPE_API_KEY',
                'wenxin': 'WENXIN_API_KEY',
                'spark': 'SPARK_API_KEY',
                'zhipu': 'ZHIPU_API_KEY',
                'custom': 'CUSTOM_API_KEY 或 OPENAI_API_KEY',
            }
            env_key = provider_names.get(self.provider, 'OPENAI_API_KEY')
            raise ValueError(
                f"未配置API密钥。\n"
                f"当前提供商: {self.provider}\n"
                f"请设置环境变量: {env_key}\n"
                f"或在初始化时传入 api_key 参数"
            )
        
        # 初始化客户端
        self._init_client()
        
        # 构建消息
        system_prompt = self.prompts.get_system_prompt()
        user_prompt = self.prompts.get_analysis_prompt(statistics_report, sample_records)
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        # 调用API
        try:
            response_text = self._client.chat_completion(messages)
        except Exception as e:
            raise RuntimeError(f"调用{self.provider} API时出错: {e}")
        
        # 尝试解析JSON
        try:
            # 提取JSON部分
            json_match = re.search(r'\{[\s\S]*\}', response_text)
            if json_match:
                json_str = json_match.group()
                result_dict = json.loads(json_str)
            else:
                result_dict = json.loads(response_text)
            
            # 转换为数据类
            personality_data = result_dict.get('personality', {})
            lifestyle_data = result_dict.get('lifestyle', {})
            interests_data = result_dict.get('interests', [])
            key_insights_data = result_dict.get('key_insights', [])
            
            interests = []
            for interest in interests_data:
                interests.append(InterestDomain(
                    name=interest.get('name', ''),
                    confidence=interest.get('confidence', 0.5),
                    evidence=interest.get('evidence', []),
                    description=interest.get('description', '')
                ))
            
            key_insights = []
            for insight in key_insights_data:
                key_insights.append(KeyInsight(
                    id=insight.get('id', len(key_insights) + 1),
                    category=insight.get('category', '未分类'),
                    title=insight.get('title', '未命名'),
                    content=insight.get('content', ''),
                    confidence=insight.get('confidence', 0.5),
                    evidence=insight.get('evidence', [])
                ))
            
            if not key_insights:
                key_insights = [KeyInsight(
                    id=i+1,
                    category="综合洞察",
                    title=f"洞察 {i+1}",
                    content="分析结果中未包含详细特点",
                    confidence=0.5,
                    evidence=[]
                ) for i in range(20)]
            
            return LLMAnalysisResult(
                summary=result_dict.get('summary', ''),
                key_insights=key_insights,
                personality=PersonalityAnalysis(**personality_data),
                lifestyle=LifestyleAnalysis(**lifestyle_data),
                interests=interests,
                recommendations=result_dict.get('recommendations', []),
                risk_warnings=result_dict.get('risk_warnings', []),
                raw_response=response_text
            )
            
        except json.JSONDecodeError as e:
            raise ValueError(
                f"无法解析大模型返回的JSON格式。\n"
                f"错误: {e}\n"
                f"原始响应（前500字符）: {response_text[:500]}..."
            )


def categorize_website_simple(domain: str) -> str:
    """简化版网站分类函数（用于mock分析）"""
    from utils.helpers import categorize_website
    return categorize_website(domain)


def result_to_dict(result: LLMAnalysisResult) -> Dict[str, Any]:
    """
    将分析结果转换为字典格式
    
    Args:
        result: 大模型分析结果
        
    Returns:
        字典格式的分析结果
    """
    return {
        'summary': result.summary,
        'key_insights': [asdict(insight) for insight in result.key_insights],
        'personality': asdict(result.personality),
        'lifestyle': asdict(result.lifestyle),
        'interests': [asdict(interest) for interest in result.interests],
        'recommendations': result.recommendations,
        'risk_warnings': result.risk_warnings,
        'raw_response': result.raw_response
    }
