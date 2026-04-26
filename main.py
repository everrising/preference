"""
用户性格与生活习惯分析系统 - 主程序入口
支持多种大模型API提供商：OpenAI、DeepSeek、通义千问、文心一言、星火、智谱清言等
"""

import os
import sys
import json
import argparse
import webbrowser
from datetime import datetime
from typing import Optional, List, Dict, Any

# 添加上级目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import Config
from browser_history import BrowserHistoryManager
from analyzer import StatisticsAnalyzer, LLMAnalyzer, HTMLReportGenerator
from analyzer.llm_analyzer import result_to_dict
from analyzer.llm_client import get_available_providers


def print_banner():
    """打印程序启动横幅"""
    banner = """
╔═══════════════════════════════════════════════════════════════╗
║                                                                   ║
║      用户性格与生活习惯分析系统 v1.0                              ║
║      User Personality & Lifestyle Analyzer                      ║
║                                                                   ║
║      基于浏览器浏览记录和大模型的智能分析工具                      ║
║                                                                   ║
╚═══════════════════════════════════════════════════════════════╝
"""
    print(banner)


def get_provider_help() -> str:
    """获取提供商帮助信息"""
    providers = get_available_providers()
    help_lines = ["支持的API提供商:"]
    for name, info in providers.items():
        help_lines.append(f"  - {name}: {info['official_name']} ({info['description']})")
    help_lines.append(f"\n默认提供商: {Config.DEFAULT_LLM_PROVIDER}")
    return "\n".join(help_lines)


def parse_arguments():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(
        description='用户性格与生活习惯分析系统 - 基于浏览器浏览记录的智能分析工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=f"""
{get_provider_help()}

使用示例:
  python main.py                                          # 启动Web界面（推荐）
  python main.py --cli                                    # 使用命令行模式
  python main.py --days 7                                 # 分析最近7天的数据
  python main.py --browsers chrome,edge                   # 只分析Chrome和Edge
  python main.py --use-api --provider deepseek            # 使用DeepSeek API
  python main.py --use-api --provider qianwen             # 使用阿里通义千问
  python main.py --use-api --provider custom              # 使用自定义API
    --api-key your-key --base-url https://api.example.com/v1 --model your-model
  python main.py --output ./results --format all          # 指定输出目录和格式
  python main.py --no-open-browser                        # 不自动打开浏览器

环境变量配置（无需每次输入参数）:
  # OpenAI
  set OPENAI_API_KEY=sk-xxx
  
  # DeepSeek
  set DEEPSEEK_API_KEY=sk-xxx
  
  # 阿里通义千问
  set DASHSCOPE_API_KEY=sk-xxx
  
  # 百度文心一言
  set WENXIN_API_KEY=sk-xxx
  
  # 科大讯飞星火
  set SPARK_API_KEY=sk-xxx
  
  # 智谱清言
  set ZHIPU_API_KEY=sk-xxx
        """
    )
    
    # 运行模式参数
    parser.add_argument(
        '--cli',
        action='store_true',
        help='使用命令行模式（默认使用Web界面）'
    )
    
    parser.add_argument(
        '--web',
        action='store_true',
        default=True,
        help='使用Web界面（默认）'
    )
    
    parser.add_argument(
        '--port',
        type=int,
        default=5000,
        help='Web服务器端口 (默认: 5000)'
    )
    
    parser.add_argument(
        '--host',
        type=str,
        default='127.0.0.1',
        help='Web服务器绑定地址 (默认: 127.0.0.1)'
    )
    
    parser.add_argument(
        '--no-open-browser',
        action='store_true',
        help='不自动打开浏览器（Web模式下）'
    )
    
    # 基础参数
    parser.add_argument(
        '--days', '-d',
        type=int,
        default=Config.HISTORY_DAYS,
        help=f'分析最近多少天的历史记录 (默认: {Config.HISTORY_DAYS})'
    )
    
    parser.add_argument(
        '--browsers', '-b',
        type=str,
        default=None,
        help='指定要分析的浏览器，多个用逗号分隔 (如: chrome,edge,firefox)'
    )
    
    # 大模型API参数
    parser.add_argument(
        '--use-api',
        action='store_true',
        help='使用实际的大模型API (默认: False，使用模拟模式)'
    )
    
    parser.add_argument(
        '--mock',
        action='store_true',
        default=True,
        help='使用模拟模式 (默认: True，不调用实际API)'
    )
    
    parser.add_argument(
        '--provider', '-p',
        type=str,
        default=None,
        help='API提供商名称 (默认: openai)。支持: openai, deepseek, qianwen, wenxin, spark, zhipu, custom'
    )
    
    parser.add_argument(
        '--api-key',
        type=str,
        default=None,
        help='API密钥 (如不指定，将从环境变量读取)'
    )
    
    parser.add_argument(
        '--base-url',
        type=str,
        default=None,
        help='API基础URL (自定义API时必须指定)'
    )
    
    parser.add_argument(
        '--model', '-m',
        type=str,
        default=None,
        help='使用的模型名称 (如: gpt-3.5-turbo, deepseek-chat, qwen-plus等)'
    )
    
    parser.add_argument(
        '--temperature', '-t',
        type=float,
        default=0.7,
        help='温度参数 (0-2)，越低越确定，越高越随机 (默认: 0.7)'
    )
    
    parser.add_argument(
        '--max-tokens',
        type=int,
        default=4000,
        help='最大输出token数 (默认: 4000)'
    )
    
    # 输出参数
    parser.add_argument(
        '--output', '-o',
        type=str,
        default=Config.OUTPUT_DIR,
        help=f'输出目录 (默认: {Config.OUTPUT_DIR})'
    )
    
    parser.add_argument(
        '--format', '-f',
        type=str,
        choices=['json', 'txt', 'html', 'all'],
        default=Config.OUTPUT_FORMAT,
        help=f'输出格式 (默认: {Config.OUTPUT_FORMAT})'
    )
    
    parser.add_argument(
        '--no-save',
        action='store_true',
        help='不保存结果到文件'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='显示详细输出'
    )
    
    # 显示可用提供商
    parser.add_argument(
        '--list-providers',
        action='store_true',
        help='列出所有支持的API提供商并退出'
    )
    
    return parser.parse_args()


def run_cli_mode(args):
    """
    运行命令行模式
    
    Args:
        args: 命令行参数
    """
    # 更新配置
    Config.HISTORY_DAYS = args.days
    Config.USE_MOCK_MODE = not args.use_api
    Config.OUTPUT_DIR = args.output
    Config.OUTPUT_FORMAT = args.format
    
    # 如果指定了提供商，更新默认提供商
    if args.provider:
        Config.DEFAULT_LLM_PROVIDER = args.provider.lower()
    
    # 创建输出目录
    if not args.no_save:
        Config.setup_output_dir()
    
    # 显示配置信息
    print(f"[配置] 分析最近 {args.days} 天的数据")
    print(f"[配置] 输出目录: {args.output}")
    
    if args.use_api:
        print(f"[配置] 分析模式: API模式")
        print(f"[配置] API提供商: {Config.DEFAULT_LLM_PROVIDER}")
        if args.model:
            print(f"[配置] 模型: {args.model}")
    else:
        print(f"[配置] 分析模式: 模拟模式 (不调用实际API)")
    
    print()
    
    # 1. 获取浏览器历史记录
    print("=" * 60)
    print("[步骤 1/4] 正在获取浏览器历史记录...")
    print("=" * 60)
    
    manager = BrowserHistoryManager()
    available_browsers = manager.get_available_browsers()
    
    if not available_browsers:
        print("❌ 错误: 未找到可用的浏览器历史记录")
        print("请确保已安装并使用Chrome、Edge或Firefox浏览器")
        print("注意：浏览器必须完全关闭（包括后台进程）才能读取历史记录")
        sys.exit(1)
    
    print(f"✓ 检测到可用浏览器: {', '.join(available_browsers)}")
    
    # 解析指定的浏览器
    target_browsers = None
    if args.browsers:
        target_browsers = [b.strip().lower() for b in args.browsers.split(',')]
        # 验证浏览器是否可用
        valid_browsers = []
        for b in target_browsers:
            if manager.check_browser_available(b):
                valid_browsers.append(b)
            else:
                print(f"⚠ 警告: 浏览器 '{b}' 不可用，将跳过")
        
        if not valid_browsers:
            print("❌ 错误: 指定的浏览器都不可用")
            sys.exit(1)
        
        target_browsers = valid_browsers
        print(f"✓ 将分析以下浏览器: {', '.join(target_browsers)}")
    
    # 获取历史记录
    try:
        print("\n正在读取浏览记录...")
        history_records = manager.get_all_history(
            days=args.days,
            browsers=target_browsers
        )
        
        if not history_records:
            print("⚠ 警告: 未找到任何浏览记录")
            sys.exit(0)
        
        print(f"✓ 成功获取 {len(history_records)} 条浏览记录")
        
    except Exception as e:
        print(f"❌ 读取浏览记录时出错: {e}")
        print("提示：请确保浏览器已完全关闭（包括后台进程）")
        sys.exit(1)
    
    # 2. 统计分析
    print()
    print("=" * 60)
    print("[步骤 2/4] 正在进行统计分析...")
    print("=" * 60)
    
    stats_analyzer = StatisticsAnalyzer()
    profile = stats_analyzer.analyze(history_records)
    statistics_report = stats_analyzer.generate_report(profile)
    
    # 打印统计摘要
    summary = statistics_report['summary']
    print(f"\n[统计摘要]")
    print(f"  总访问次数: {summary['total_visits']}")
    print(f"  访问域名数: {summary['total_domains']}")
    print(f"  统计天数: {summary['total_days']}")
    print(f"  日均访问: {summary['avg_visits_per_day']} 次")
    print(f"  总浏览时长: {summary['total_time_spent_formatted']}")
    
    # 打印热门网站
    top_domains = statistics_report['domain_analysis']['top_by_visits'][:5]
    if top_domains:
        print(f"\n[访问最多的网站 (Top 5)]")
        for i, domain in enumerate(top_domains, 1):
            print(f"  {i}. {domain['domain']} - {domain['visit_count']} 次")
    
    # 打印主要分类
    categories = statistics_report['category_analysis']['primary_interests']
    if categories:
        print(f"\n[主要关注领域]")
        for cat in categories:
            print(f"  - {cat['category']}: {cat['visit_percentage']}%")
    
    # 3. 大模型分析
    print()
    print("=" * 60)
    print("[步骤 3/4] 正在进行大模型智能分析...")
    print("=" * 60)
    
    # 准备样本记录（最近的一些记录）
    sample_records = history_records[:Config.SAMPLE_RECORDS_LIMIT] if history_records else None
    
    # 创建大模型分析器
    llm_kwargs = {}
    if args.provider:
        llm_kwargs['provider'] = args.provider
    if args.api_key:
        llm_kwargs['api_key'] = args.api_key
    if args.base_url:
        llm_kwargs['base_url'] = args.base_url
    if args.model:
        llm_kwargs['model'] = args.model
    if args.temperature:
        llm_kwargs['temperature'] = args.temperature
    if args.max_tokens:
        llm_kwargs['max_tokens'] = args.max_tokens
    
    if args.verbose:
        print(f"\n[调试] LLM配置:")
        print(f"  Provider: {llm_kwargs.get('provider', Config.DEFAULT_LLM_PROVIDER)}")
        if args.model:
            print(f"  Model: {args.model}")
        print(f"  Temperature: {args.temperature}")
        print(f"  Max Tokens: {args.max_tokens}")
    
    llm_analyzer = LLMAnalyzer(**llm_kwargs)
    
    try:
        llm_result = llm_analyzer.analyze(
            statistics_report=statistics_report,
            sample_records=sample_records,
            use_mock=Config.USE_MOCK_MODE
        )
        
        print(f"\n[大模型分析摘要]")
        print(f"\n{llm_result.summary}")
        
        # 打印性格分析
        print(f"\n[性格特征分析]")
        if llm_result.personality.introversion_extroversion:
            print(f"  内向/外向倾向: {llm_result.personality.introversion_extroversion}")
        if llm_result.personality.thinking_feeling:
            print(f"  思考/情感倾向: {llm_result.personality.thinking_feeling}")
        if llm_result.personality.judging_perceiving:
            print(f"  判断/知觉倾向: {llm_result.personality.judging_perceiving}")
        if llm_result.personality.openness:
            print(f"  开放性: {llm_result.personality.openness}")
        if llm_result.personality.conscientiousness:
            print(f"  尽责性: {llm_result.personality.conscientiousness}")
        if llm_result.personality.emotional_stability:
            print(f"  情绪稳定性: {llm_result.personality.emotional_stability}")
        if llm_result.personality.agreeableness:
            print(f"  宜人性: {llm_result.personality.agreeableness}")
        
        # 打印生活习惯分析
        print(f"\n[生活习惯分析]")
        if llm_result.lifestyle.work_life_balance:
            print(f"  工作生活平衡: {llm_result.lifestyle.work_life_balance}")
        if llm_result.lifestyle.tech_savviness:
            print(f"  科技熟练度: {llm_result.lifestyle.tech_savviness}")
        if llm_result.lifestyle.learning_attitude:
            print(f"  学习态度: {llm_result.lifestyle.learning_attitude}")
        if llm_result.lifestyle.entertainment_preference:
            print(f"  娱乐偏好: {llm_result.lifestyle.entertainment_preference}")
        if llm_result.lifestyle.shopping_habits:
            print(f"  购物习惯: {llm_result.lifestyle.shopping_habits}")
        if llm_result.lifestyle.health_awareness:
            print(f"  健康意识: {llm_result.lifestyle.health_awareness}")
        if llm_result.lifestyle.social_engagement:
            print(f"  社交活跃度: {llm_result.lifestyle.social_engagement}")
        
        # 打印兴趣领域
        if llm_result.interests:
            print(f"\n[兴趣领域分析]")
            for i, interest in enumerate(llm_result.interests, 1):
                confidence_pct = int(interest.confidence * 100)
                print(f"\n  {i}. {interest.name} (置信度: {confidence_pct}%)")
                print(f"     描述: {interest.description}")
                if interest.evidence:
                    print(f"     证据: {', '.join(interest.evidence)}")
        
        # 打印建议
        if llm_result.recommendations:
            print(f"\n[个性化建议]")
            for i, rec in enumerate(llm_result.recommendations, 1):
                print(f"  {i}. {rec}")
        
        # 打印风险提示
        if llm_result.risk_warnings:
            print(f"\n[风险提示]")
            for i, warning in enumerate(llm_result.risk_warnings, 1):
                print(f"  {i}. {warning}")
        
    except Exception as e:
        print(f"❌ 大模型分析时出错: {e}")
        print(f"\n[诊断信息]")
        print(f"  - 分析模式: {'API模式' if args.use_api else '模拟模式'}")
        print(f"  - API提供商: {Config.DEFAULT_LLM_PROVIDER}")
        if args.use_api:
            print(f"  - 可能的原因:")
            print(f"    1. API密钥配置错误或缺失")
            print(f"    2. 网络连接问题")
            print(f"    3. 模型名称错误")
            print(f"    4. API余额不足")
            print(f"  - 建议:")
            print(f"    1. 检查环境变量是否正确配置")
            print(f"    2. 检查网络连接")
            print(f"    3. 不使用 --use-api 参数，使用模拟模式")
            print(f"\n⚠  将使用模拟模式作为降级方案继续分析...")
            
            try:
                print("\n正在使用模拟模式重新分析...")
                llm_result = llm_analyzer.analyze(
                    statistics_report=statistics_report,
                    sample_records=sample_records,
                    use_mock=True
                )
                print(f"✓ 模拟模式分析完成")
            except Exception as e2:
                print(f"❌ 模拟模式也失败了: {e2}")
                llm_result = None
        
        if args.verbose:
            import traceback
            traceback.print_exc()
    
    # 4. 保存结果
    print()
    print("=" * 60)
    print("[步骤 4/4] 正在保存分析结果...")
    print("=" * 60)
    
    html_path = None
    
    if not args.no_save:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # 准备完整的结果数据
        full_result = {
            'analysis_time': datetime.now().isoformat(),
            'config': {
                'days': args.days,
                'browsers': target_browsers or available_browsers,
                'mode': 'mock' if Config.USE_MOCK_MODE else 'api',
                'provider': Config.DEFAULT_LLM_PROVIDER,
                'model': args.model
            },
            'statistics': statistics_report,
            'llm_analysis': result_to_dict(llm_result) if llm_result else None
        }
        
        # 保存JSON格式
        if args.format in ['json', 'all']:
            json_path = os.path.join(Config.OUTPUT_DIR, f'analysis_{timestamp}.json')
            try:
                with open(json_path, 'w', encoding='utf-8') as f:
                    json.dump(full_result, f, ensure_ascii=False, indent=2, default=str)
                print(f"✓ JSON报告已保存: {json_path}")
            except Exception as e:
                print(f"❌ 保存JSON报告失败: {e}")
        
        # 保存文本格式
        if args.format in ['txt', 'all']:
            txt_path = os.path.join(Config.OUTPUT_DIR, f'analysis_{timestamp}.txt')
            try:
                with open(txt_path, 'w', encoding='utf-8') as f:
                    f.write("=" * 60 + "\n")
                    f.write("用户性格与生活习惯分析报告\n")
                    f.write("=" * 60 + "\n\n")
                    f.write(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                    f.write(f"分析天数: {args.days} 天\n")
                    f.write(f"分析浏览器: {', '.join(target_browsers or available_browsers)}\n")
                    f.write(f"分析模式: {'模拟模式' if Config.USE_MOCK_MODE else 'API模式'}\n")
                    if not Config.USE_MOCK_MODE:
                        f.write(f"API提供商: {Config.DEFAULT_LLM_PROVIDER}\n")
                        if args.model:
                            f.write(f"模型: {args.model}\n")
                    f.write("\n")
                    
                    # 统计摘要
                    f.write("【统计摘要】\n")
                    f.write("-" * 40 + "\n")
                    f.write(f"总访问次数: {summary['total_visits']}\n")
                    f.write(f"访问域名数: {summary['total_domains']}\n")
                    f.write(f"统计天数: {summary['total_days']}\n")
                    f.write(f"日均访问: {summary['avg_visits_per_day']} 次\n")
                    f.write(f"总浏览时长: {summary['total_time_spent_formatted']}\n\n")
                    
                    # 大模型分析
                    if llm_result:
                        f.write("【大模型分析摘要】\n")
                        f.write("-" * 40 + "\n")
                        f.write(f"{llm_result.summary}\n\n")
                        
                        f.write("【性格特征分析】\n")
                        f.write("-" * 40 + "\n")
                        if llm_result.personality.introversion_extroversion:
                            f.write(f"内向/外向倾向: {llm_result.personality.introversion_extroversion}\n")
                        if llm_result.personality.thinking_feeling:
                            f.write(f"思考/情感倾向: {llm_result.personality.thinking_feeling}\n")
                        if llm_result.personality.judging_perceiving:
                            f.write(f"判断/知觉倾向: {llm_result.personality.judging_perceiving}\n")
                        if llm_result.personality.openness:
                            f.write(f"开放性: {llm_result.personality.openness}\n")
                        if llm_result.personality.conscientiousness:
                            f.write(f"尽责性: {llm_result.personality.conscientiousness}\n")
                        if llm_result.personality.emotional_stability:
                            f.write(f"情绪稳定性: {llm_result.personality.emotional_stability}\n")
                        if llm_result.personality.agreeableness:
                            f.write(f"宜人性: {llm_result.personality.agreeableness}\n")
                        f.write("\n")
                        
                        f.write("【生活习惯分析】\n")
                        f.write("-" * 40 + "\n")
                        if llm_result.lifestyle.work_life_balance:
                            f.write(f"工作生活平衡: {llm_result.lifestyle.work_life_balance}\n")
                        if llm_result.lifestyle.tech_savviness:
                            f.write(f"科技熟练度: {llm_result.lifestyle.tech_savviness}\n")
                        if llm_result.lifestyle.learning_attitude:
                            f.write(f"学习态度: {llm_result.lifestyle.learning_attitude}\n")
                        if llm_result.lifestyle.entertainment_preference:
                            f.write(f"娱乐偏好: {llm_result.lifestyle.entertainment_preference}\n")
                        if llm_result.lifestyle.shopping_habits:
                            f.write(f"购物习惯: {llm_result.lifestyle.shopping_habits}\n")
                        if llm_result.lifestyle.health_awareness:
                            f.write(f"健康意识: {llm_result.lifestyle.health_awareness}\n")
                        if llm_result.lifestyle.social_engagement:
                            f.write(f"社交活跃度: {llm_result.lifestyle.social_engagement}\n")
                        f.write("\n")
                        
                        if llm_result.interests:
                            f.write("【兴趣领域分析】\n")
                            f.write("-" * 40 + "\n")
                            for i, interest in enumerate(llm_result.interests, 1):
                                confidence_pct = int(interest.confidence * 100)
                                f.write(f"\n{i}. {interest.name} (置信度: {confidence_pct}%)\n")
                                f.write(f"   描述: {interest.description}\n")
                                if interest.evidence:
                                    f.write(f"   证据: {', '.join(interest.evidence)}\n")
                            f.write("\n")
                        
                        if llm_result.recommendations:
                            f.write("【个性化建议】\n")
                            f.write("-" * 40 + "\n")
                            for i, rec in enumerate(llm_result.recommendations, 1):
                                f.write(f"{i}. {rec}\n")
                            f.write("\n")
                        
                        if llm_result.risk_warnings:
                            f.write("【风险提示】\n")
                            f.write("-" * 40 + "\n")
                            for i, warning in enumerate(llm_result.risk_warnings, 1):
                                f.write(f"{i}. {warning}\n")
                
                print(f"✓ 文本报告已保存: {txt_path}")
            except Exception as e:
                print(f"❌ 保存文本报告失败: {e}")
        
        if args.format in ['html', 'all']:
            html_path = os.path.join(Config.OUTPUT_DIR, f'analysis_{timestamp}.html')
            try:
                if llm_result:
                    analysis_dict = result_to_dict(llm_result)
                else:
                    print("⚠  大模型分析结果为空，将基于统计数据生成基础报告...")
                    analysis_dict = {
                        'summary': f'基于您最近{summary.get("total_days", 0)}天的浏览记录分析报告',
                        'key_insights': [],
                        'personality': {},
                        'lifestyle': {},
                        'interests': [],
                        'recommendations': [],
                        'risk_warnings': []
                    }
                
                HTMLReportGenerator.save(
                    file_path=html_path,
                    analysis_result=analysis_dict,
                    statistics_report=statistics_report
                )
                print(f"✓ HTML报告已保存: {html_path}")
                print(f"  提示: 可以直接用浏览器打开此文件查看可视化报告")
            except Exception as e:
                print(f"❌ 保存HTML报告失败: {e}")
                if args.verbose:
                    import traceback
                    traceback.print_exc()
                html_path = None
    
    print()
    print("=" * 60)
    print("分析完成！")
    print("=" * 60)
    
    if not args.no_save:
        print(f"\n报告已保存到: {Config.OUTPUT_DIR}")
    
    # 自动打开HTML报告
    if html_path and os.path.exists(html_path):
        print(f"\n正在自动打开HTML报告...")
        try:
            webbrowser.open(f'file://{os.path.abspath(html_path)}')
            print(f"报告已在浏览器中打开")
        except Exception as e:
            print(f"无法自动打开浏览器: {e}")
            print(f"请手动打开: {html_path}")
    
    print("\n感谢使用用户性格与生活习惯分析系统！")
    print()
    print("提示：")
    print("  - 使用 --list-providers 查看所有支持的API提供商")
    print("  - 使用 --use-api 配合 --provider 调用实际大模型API")
    print("  - 可以通过环境变量配置API密钥，无需每次输入")
    print("  - 使用 --web 参数启动Web界面（更友好的交互体验）")


def run_web_mode(args):
    """
    运行Web界面模式
    
    Args:
        args: 命令行参数
    """
    print(f"\n{'=' * 60}")
    print(f"用户性格与生活习惯分析系统 - Web界面")
    print(f"{'=' * 60}")
    print(f"\n服务器地址: http://{args.host}:{args.port}")
    print(f"输出目录: {Config.OUTPUT_DIR}")
    
    if not args.no_open_browser:
        print(f"\n浏览器将自动打开，请稍候...")
    
    print(f"\n提示: 按 Ctrl+C 可以停止服务器\n")
    
    # 导入并启动Web应用
    try:
        from web_app import start_web_app
        start_web_app(
            host=args.host,
            port=args.port,
            auto_open=not args.no_open_browser
        )
    except ImportError:
        print("错误: 无法导入Web应用模块")
        print("请确保已安装Flask: pip install flask")
        sys.exit(1)
    except Exception as e:
        print(f"启动Web服务器时出错: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


def main():
    """主函数"""
    print_banner()
    
    # 解析命令行参数
    args = parse_arguments()
    
    # 显示可用提供商并退出
    if args.list_providers:
        print(get_provider_help())
        sys.exit(0)
    
    # 决定运行模式
    if args.cli:
        # 命令行模式
        run_cli_mode(args)
    else:
        # Web界面模式（默认）
        run_web_mode(args)


if __name__ == '__main__':
    main()
