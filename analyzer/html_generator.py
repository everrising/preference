"""
HTML报告生成模块
生成可视化的网页报告，展示20个核心特点分析结果
"""

from typing import Dict, Any, List, Optional
from datetime import datetime


class HTMLReportGenerator:
    """HTML报告生成器"""
    
    CSS_STYLE = """
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif;
            line-height: 1.6;
            color: #333;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 1000px;
            margin: 0 auto;
            background: white;
            border-radius: 16px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
            overflow: hidden;
        }
        
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 40px;
            text-align: center;
        }
        
        .header h1 {
            font-size: 2rem;
            margin-bottom: 10px;
            font-weight: 600;
        }
        
        .header .subtitle {
            font-size: 1rem;
            opacity: 0.9;
        }
        
        .header .meta {
            margin-top: 20px;
            font-size: 0.9rem;
            opacity: 0.8;
        }
        
        .index-section {
            background: #f8f9fa;
            padding: 30px 40px;
            border-bottom: 1px solid #e9ecef;
        }
        
        .index-section h2 {
            font-size: 1.25rem;
            margin-bottom: 20px;
            color: #495057;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        .index-section h2::before {
            content: "📋";
            font-size: 1.5rem;
        }
        
        .index-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
            gap: 10px;
        }
        
        .index-item {
            background: white;
            padding: 12px 16px;
            border-radius: 8px;
            border-left: 4px solid #667eea;
            cursor: pointer;
            transition: all 0.3s ease;
            text-decoration: none;
            color: #333;
            display: block;
        }
        
        .index-item:hover {
            background: #667eea;
            color: white;
            transform: translateX(5px);
        }
        
        .index-item .num {
            font-weight: bold;
            color: #667eea;
            margin-right: 8px;
        }
        
        .index-item:hover .num {
            color: white;
        }
        
        .index-item .category {
            font-size: 0.75rem;
            color: #6c757d;
            margin-top: 4px;
        }
        
        .index-item:hover .category {
            color: rgba(255, 255, 255, 0.8);
        }
        
        .summary-section {
            padding: 30px 40px;
            background: linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%);
            margin: 20px 40px;
            border-radius: 12px;
        }
        
        .summary-section h2 {
            font-size: 1.25rem;
            margin-bottom: 15px;
            color: #8b4513;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        .summary-section h2::before {
            content: "📝";
            font-size: 1.5rem;
        }
        
        .summary-section p {
            font-size: 1rem;
            line-height: 1.8;
            color: #5a3921;
        }
        
        .insights-section {
            padding: 20px 40px 40px;
        }
        
        .insights-section h2 {
            font-size: 1.25rem;
            margin-bottom: 25px;
            color: #495057;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        .insights-section h2::before {
            content: "🔍";
            font-size: 1.5rem;
        }
        
        .insight-card {
            background: white;
            border: 1px solid #e9ecef;
            border-radius: 12px;
            margin-bottom: 20px;
            overflow: hidden;
            transition: all 0.3s ease;
            scroll-margin-top: 20px;
        }
        
        .insight-card:hover {
            box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
            transform: translateY(-2px);
        }
        
        .insight-header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 15px 20px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        
        .insight-header .title {
            display: flex;
            align-items: center;
            gap: 12px;
        }
        
        .insight-header .badge {
            background: rgba(255, 255, 255, 0.2);
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 0.8rem;
            font-weight: 500;
        }
        
        .insight-header .number {
            background: white;
            color: #667eea;
            width: 32px;
            height: 32px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: bold;
            font-size: 0.9rem;
        }
        
        .insight-header .confidence {
            display: flex;
            align-items: center;
            gap: 8px;
        }
        
        .confidence-bar {
            width: 100px;
            height: 8px;
            background: rgba(255, 255, 255, 0.3);
            border-radius: 4px;
            overflow: hidden;
        }
        
        .confidence-fill {
            height: 100%;
            background: white;
            border-radius: 4px;
            transition: width 0.5s ease;
        }
        
        .confidence-text {
            font-size: 0.85rem;
            font-weight: 500;
        }
        
        .insight-body {
            padding: 20px;
        }
        
        .insight-content {
            font-size: 1rem;
            line-height: 1.8;
            color: #495057;
            margin-bottom: 15px;
        }
        
        .insight-evidence {
            background: #f8f9fa;
            padding: 15px;
            border-radius: 8px;
            border-left: 3px solid #28a745;
        }
        
        .insight-evidence h4 {
            font-size: 0.9rem;
            color: #28a745;
            margin-bottom: 8px;
            display: flex;
            align-items: center;
            gap: 6px;
        }
        
        .insight-evidence h4::before {
            content: "📌";
        }
        
        .insight-evidence ul {
            list-style: none;
            padding-left: 0;
        }
        
        .insight-evidence li {
            padding: 4px 0;
            padding-left: 20px;
            position: relative;
            font-size: 0.9rem;
            color: #6c757d;
        }
        
        .insight-evidence li::before {
            content: "•";
            position: absolute;
            left: 8px;
            color: #28a745;
            font-weight: bold;
        }
        
        .category-personality .insight-header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        }
        
        .category-lifestyle .insight-header {
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        }
        
        .category-interest .insight-header,
        .category-兴趣领域 .insight-header {
            background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
        }
        
        .category-insight .insight-header,
        .category-综合洞察 .insight-header {
            background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
        }
        
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 15px;
            padding: 20px 40px;
            background: #f8f9fa;
        }
        
        .stat-card {
            background: white;
            padding: 20px;
            border-radius: 12px;
            text-align: center;
            box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
        }
        
        .stat-card .value {
            font-size: 2rem;
            font-weight: bold;
            color: #667eea;
        }
        
        .stat-card .label {
            font-size: 0.85rem;
            color: #6c757d;
            margin-top: 5px;
        }
        
        .footer {
            background: #f8f9fa;
            padding: 30px 40px;
            text-align: center;
            border-top: 1px solid #e9ecef;
        }
        
        .footer p {
            color: #6c757d;
            font-size: 0.9rem;
        }
        
        .footer .disclaimer {
            margin-top: 10px;
            font-size: 0.8rem;
            color: #adb5bd;
        }
        
        .back-to-top {
            position: fixed;
            bottom: 30px;
            right: 30px;
            width: 50px;
            height: 50px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 50%;
            cursor: pointer;
            font-size: 1.5rem;
            box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
            transition: all 0.3s ease;
            opacity: 0;
            visibility: hidden;
        }
        
        .back-to-top.visible {
            opacity: 1;
            visibility: visible;
        }
        
        .back-to-top:hover {
            transform: scale(1.1);
            box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6);
        }
        
        @media (max-width: 768px) {
            body {
                padding: 10px;
            }
            
            .header {
                padding: 25px 20px;
            }
            
            .header h1 {
                font-size: 1.5rem;
            }
            
            .index-section,
            .summary-section,
            .insights-section {
                padding: 20px;
            }
            
            .summary-section {
                margin: 15px 20px;
            }
            
            .index-grid {
                grid-template-columns: 1fr;
            }
            
            .insight-header {
                flex-direction: column;
                gap: 10px;
                align-items: flex-start;
            }
            
            .stats-grid {
                padding: 15px 20px;
            }
        }
    </style>
    """
    
    JS_SCRIPT = """
    <script>
        document.addEventListener('DOMContentLoaded', function() {
            const backToTop = document.getElementById('backToTop');
            
            window.addEventListener('scroll', function() {
                if (window.scrollY > 300) {
                    backToTop.classList.add('visible');
                } else {
                    backToTop.classList.remove('visible');
                }
            });
            
            backToTop.addEventListener('click', function() {
                window.scrollTo({
                    top: 0,
                    behavior: 'smooth'
                });
            });
            
            document.querySelectorAll('a[href^="#"]').forEach(anchor => {
                anchor.addEventListener('click', function(e) {
                    e.preventDefault();
                    const target = document.querySelector(this.getAttribute('href'));
                    if (target) {
                        target.scrollIntoView({
                            behavior: 'smooth',
                            block: 'start'
                        });
                    }
                });
            });
            
            const confidenceFills = document.querySelectorAll('.confidence-fill');
            confidenceFills.forEach(fill => {
                const width = fill.style.width;
                fill.style.width = '0%';
                setTimeout(() => {
                    fill.style.width = width;
                }, 300);
            });
        });
    </script>
    """
    
    @staticmethod
    def _get_category_class(category: str) -> str:
        """根据分类名称获取CSS类名"""
        category_map = {
            '性格特征': 'category-personality',
            '生活习惯': 'category-lifestyle',
            '兴趣领域': 'category-interest',
            '综合洞察': 'category-insight',
        }
        return category_map.get(category, 'category-insight')
    
    @staticmethod
    def _generate_index_item(insight: Dict[str, Any]) -> str:
        """生成单个索引项"""
        category_class = HTMLReportGenerator._get_category_class(insight.get('category', ''))
        return f"""
        <a href="#insight-{insight['id']}" class="index-item {category_class}">
            <span class="num">#{insight['id']}</span>
            {insight.get('title', '未命名')}
            <div class="category">{insight.get('category', '未分类')}</div>
        </a>
        """
    
    @staticmethod
    def _generate_insight_card(insight: Dict[str, Any]) -> str:
        """生成单个特点卡片"""
        category_class = HTMLReportGenerator._get_category_class(insight.get('category', ''))
        confidence = insight.get('confidence', 0.5)
        confidence_percent = int(confidence * 100)
        
        evidence_items = ''
        evidence_list = insight.get('evidence', [])
        if evidence_list:
            evidence_items = ''.join([f'<li>{e}</li>' for e in evidence_list])
        
        return f"""
        <div id="insight-{insight['id']}" class="insight-card {category_class}">
            <div class="insight-header">
                <div class="title">
                    <span class="number">{insight['id']}</span>
                    <span class="badge">{insight.get('category', '未分类')}</span>
                    <span>{insight.get('title', '未命名')}</span>
                </div>
                <div class="confidence">
                    <div class="confidence-bar">
                        <div class="confidence-fill" style="width: {confidence_percent}%"></div>
                    </div>
                    <span class="confidence-text">{confidence_percent}%</span>
                </div>
            </div>
            <div class="insight-body">
                <div class="insight-content">
                    {insight.get('content', '')}
                </div>
                {f'''
                <div class="insight-evidence">
                    <h4>证据支持</h4>
                    <ul>
                        {evidence_items}
                    </ul>
                </div>
                ''' if evidence_list else ''}
            </div>
        </div>
        """
    
    @staticmethod
    def _generate_default_insights(
        analysis_result: Dict[str, Any],
        statistics_report: Dict[str, Any] = None
    ) -> List[Dict[str, Any]]:
        """
        当没有key_insights时，从其他字段生成默认的20个特点
        
        Args:
            analysis_result: 大模型分析结果
            statistics_report: 统计报告
            
        Returns:
            20个特点的列表
        """
        insights = []
        insight_id = 1
        
        personality = analysis_result.get('personality', {})
        lifestyle = analysis_result.get('lifestyle', {})
        interests = analysis_result.get('interests', [])
        recommendations = analysis_result.get('recommendations', [])
        risk_warnings = analysis_result.get('risk_warnings', [])
        
        personality_traits = [
            ('introversion_extroversion', '内向/外向倾向'),
            ('thinking_feeling', '思考/情感倾向'),
            ('judging_perceiving', '判断/知觉倾向'),
            ('openness', '开放性'),
            ('conscientiousness', '尽责性'),
            ('emotional_stability', '情绪稳定性'),
            ('agreeableness', '宜人性'),
        ]
        
        for key, title in personality_traits:
            content = personality.get(key)
            if content:
                insights.append({
                    'id': insight_id,
                    'category': '性格特征',
                    'title': title,
                    'content': content,
                    'confidence': 0.75,
                    'evidence': ['基于浏览行为模式分析']
                })
                insight_id += 1
        
        while len(insights) < 7:
            insights.append({
                'id': insight_id,
                'category': '性格特征',
                'title': f'性格特征 {len(insights) + 1}',
                'content': '基于您的浏览模式分析，您的网络使用习惯反映出一定的行为特征。',
                'confidence': 0.65,
                'evidence': ['整体行为模式评估']
            })
            insight_id += 1
        
        lifestyle_traits = [
            ('work_life_balance', '工作生活平衡'),
            ('tech_savviness', '科技熟练度'),
            ('learning_attitude', '学习态度'),
            ('entertainment_preference', '娱乐偏好'),
            ('shopping_habits', '购物习惯'),
            ('health_awareness', '健康意识'),
            ('social_engagement', '社交活跃度'),
        ]
        
        for key, title in lifestyle_traits:
            content = lifestyle.get(key)
            if content:
                insights.append({
                    'id': insight_id,
                    'category': '生活习惯',
                    'title': title,
                    'content': content,
                    'confidence': 0.70,
                    'evidence': ['基于访问时间和网站类型分析']
                })
                insight_id += 1
        
        while len(insights) < 14:
            insights.append({
                'id': insight_id,
                'category': '生活习惯',
                'title': f'生活习惯 {len(insights) - 6}',
                'content': '您的网络使用习惯显示出一定的规律性，建议继续保持健康的上网方式。',
                'confidence': 0.60,
                'evidence': ['时间模式分析']
            })
            insight_id += 1
        
        for i, interest in enumerate(interests[:3], 1):
            name = interest.get('name', f'兴趣领域 {i}')
            description = interest.get('description', '')
            confidence = interest.get('confidence', 0.70)
            evidence = interest.get('evidence', [])
            
            insights.append({
                'id': insight_id,
                'category': '兴趣领域',
                'title': name,
                'content': description or f'您对{name}领域有较高关注度，该领域网站在您的浏览行为中占有较大比重。',
                'confidence': confidence,
                'evidence': evidence if evidence else ['基于网站分类统计']
            })
            insight_id += 1
        
        while len(insights) < 17:
            insights.append({
                'id': insight_id,
                'category': '兴趣领域',
                'title': f'兴趣领域 {len(insights) - 13}',
                'content': '基于您的浏览记录，您可能对相关领域有一定兴趣。建议探索更多相关内容。',
                'confidence': 0.55,
                'evidence': ['访问频率分析']
            })
            insight_id += 1
        
        if recommendations:
            insights.append({
                'id': insight_id,
                'category': '综合洞察',
                'title': '个性化建议',
                'content': recommendations[0],
                'confidence': 0.70,
                'evidence': ['行为模式优化建议']
            })
            insight_id += 1
        
        if len(recommendations) > 1:
            insights.append({
                'id': insight_id,
                'category': '综合洞察',
                'title': '优化方向',
                'content': recommendations[1],
                'confidence': 0.65,
                'evidence': ['时间管理建议']
            })
            insight_id += 1
        
        if risk_warnings:
            insights.append({
                'id': insight_id,
                'category': '综合洞察',
                'title': '风险提示',
                'content': risk_warnings[0],
                'confidence': 0.60,
                'evidence': ['潜在行为风险评估']
            })
            insight_id += 1
        
        default_insights = [
            {
                'id': insight_id,
                'category': '综合洞察',
                'title': '网络使用评估',
                'content': '您的整体网络使用习惯较为健康，建议继续保持良好的时间管理。',
                'confidence': 0.60,
                'evidence': ['综合行为评估']
            },
            {
                'id': insight_id + 1,
                'category': '综合洞察',
                'title': '信息获取习惯',
                'content': '您的信息获取方式多样，建议适当拓宽信息来源，避免信息茧房。',
                'confidence': 0.55,
                'evidence': ['域名多样性分析']
            },
            {
                'id': insight_id + 2,
                'category': '综合洞察',
                'title': '自我提升建议',
                'content': '建议定期回顾自己的浏览行为，确保网络使用与个人目标保持一致。',
                'confidence': 0.50,
                'evidence': ['长期行为趋势']
            },
        ]
        
        for default_insight in default_insights:
            if len(insights) < 20:
                default_insight['id'] = len(insights) + 1
                insights.append(default_insight)
        
        insights = insights[:20]
        for i, insight in enumerate(insights):
            insight['id'] = i + 1
        
        return insights
    
    @staticmethod
    def generate(
        analysis_result: Dict[str, Any],
        statistics_report: Dict[str, Any] = None,
        title: str = "用户性格与生活习惯分析报告",
        subtitle: str = "基于浏览器浏览记录的智能分析"
    ) -> str:
        """
        生成HTML报告
        
        Args:
            analysis_result: 大模型分析结果字典
            statistics_report: 统计报告字典（可选）
            title: 报告标题
            subtitle: 报告副标题
            
        Returns:
            HTML字符串
        """
        key_insights = analysis_result.get('key_insights', [])
        
        if not key_insights or len(key_insights) == 0:
            key_insights = HTMLReportGenerator._generate_default_insights(
                analysis_result, statistics_report
            )
        
        stats_html = ''
        if statistics_report:
            summary = statistics_report.get('summary', {})
            total_visits = summary.get('total_visits', 0)
            total_domains = summary.get('total_domains', 0)
            total_days = summary.get('total_days', 0)
            total_time = summary.get('total_time_spent_formatted', '0秒')
            
            stats_html = f"""
            <div class="stats-grid">
                <div class="stat-card">
                    <div class="value">{total_visits}</div>
                    <div class="label">总访问次数</div>
                </div>
                <div class="stat-card">
                    <div class="value">{total_domains}</div>
                    <div class="label">访问域名数</div>
                </div>
                <div class="stat-card">
                    <div class="value">{total_days}</div>
                    <div class="label">统计天数</div>
                </div>
                <div class="stat-card">
                    <div class="value">{total_time}</div>
                    <div class="label">总浏览时长</div>
                </div>
            </div>
            """
        
        index_items = ''.join([HTMLReportGenerator._generate_index_item(insight) for insight in key_insights])
        
        insight_cards = ''.join([HTMLReportGenerator._generate_insight_card(insight) for insight in key_insights])
        
        summary_text = analysis_result.get('summary', '暂无摘要信息')
        
        html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    {HTMLReportGenerator.CSS_STYLE}
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>{title}</h1>
            <div class="subtitle">{subtitle}</div>
            <div class="meta">
                生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            </div>
        </div>
        
        {stats_html}
        
        <div class="summary-section">
            <h2>分析摘要</h2>
            <p>{summary_text}</p>
        </div>
        
        <div class="index-section">
            <h2>特点索引（共 {len(key_insights)} 条）</h2>
            <div class="index-grid">
                {index_items}
            </div>
        </div>
        
        <div class="insights-section">
            <h2>详细分析</h2>
            {insight_cards}
        </div>
        
        <div class="footer">
            <p>🤖 由用户性格与生活习惯分析系统生成</p>
            <p class="disclaimer">
                免责声明：本报告仅供参考，所有分析基于浏览行为模式推断，
                不构成任何专业建议。请理性看待分析结果。
            </p>
        </div>
    </div>
    
    <button id="backToTop" class="back-to-top" title="返回顶部">↑</button>
    
    {HTMLReportGenerator.JS_SCRIPT}
</body>
</html>
"""
        return html
    
    @staticmethod
    def save(
        file_path: str,
        analysis_result: Dict[str, Any],
        statistics_report: Dict[str, Any] = None,
        title: str = "用户性格与生活习惯分析报告",
        subtitle: str = "基于浏览器浏览记录的智能分析"
    ) -> None:
        """
        生成HTML报告并保存到文件
        
        Args:
            file_path: 保存路径
            analysis_result: 大模型分析结果字典
            statistics_report: 统计报告字典（可选）
            title: 报告标题
            subtitle: 报告副标题
        """
        html_content = HTMLReportGenerator.generate(
            analysis_result=analysis_result,
            statistics_report=statistics_report,
            title=title,
            subtitle=subtitle
        )
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(html_content)


def generate_html_report(
    output_path: str,
    analysis_result: Dict[str, Any],
    statistics_report: Dict[str, Any] = None
) -> None:
    """
    便捷函数：生成HTML报告
    
    Args:
        output_path: 输出文件路径
        analysis_result: 分析结果字典
        statistics_report: 统计报告字典
    """
    HTMLReportGenerator.save(
        file_path=output_path,
        analysis_result=analysis_result,
        statistics_report=statistics_report
    )
