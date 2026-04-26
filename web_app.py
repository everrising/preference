"""
Web应用模块
提供浏览器选择界面和分析结果展示
"""

import os
import sys
import threading
import webbrowser
from typing import List, Dict, Optional, Any
from datetime import datetime
from flask import Flask, render_template, request, jsonify, send_from_directory, redirect, url_for

# 添加上级目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import Config
from browser_history import BrowserHistoryManager
from analyzer import StatisticsAnalyzer, LLMAnalyzer, HTMLReportGenerator
from analyzer.llm_analyzer import result_to_dict


class WebApp:
    """Web应用类"""
    
    def __init__(self):
        """初始化Web应用"""
        self.app = Flask(__name__, 
                        template_folder=os.path.join(os.path.dirname(__file__), 'templates'),
                        static_folder=os.path.join(os.path.dirname(__file__), 'static'))
        self.analysis_result = None
        self.statistics_report = None
        self.html_report_path = None
        self._setup_routes()
    
    def _setup_routes(self):
        """设置路由"""
        
        @self.app.route('/')
        def index():
            """首页 - 浏览器选择页面"""
            manager = BrowserHistoryManager()
            available_browsers = manager.get_available_browsers()
            
            return render_template('browser_select.html',
                                  available_browsers=available_browsers,
                                  default_days=Config.HISTORY_DAYS)
        
        @self.app.route('/analyze', methods=['POST'])
        def analyze():
            """执行分析"""
            try:
                # 获取表单数据
                browsers = request.form.getlist('browsers')
                days = int(request.form.get('days', Config.HISTORY_DAYS))
                use_api = request.form.get('use_api') == 'on'
                provider = request.form.get('provider', Config.DEFAULT_LLM_PROVIDER)
                api_key = request.form.get('api_key', '')
                model = request.form.get('model', '')
                
                # 更新配置
                Config.HISTORY_DAYS = days
                Config.USE_MOCK_MODE = not use_api
                
                if provider:
                    Config.DEFAULT_LLM_PROVIDER = provider.lower()
                
                # 获取浏览器历史记录
                manager = BrowserHistoryManager()
                available_browsers = manager.get_available_browsers()
                
                if not available_browsers:
                    return jsonify({
                        'success': False,
                        'error': '未找到可用的浏览器历史记录。请确保已安装并使用Chrome、Edge或Firefox浏览器。'
                    })
                
                # 验证选择的浏览器
                if browsers:
                    valid_browsers = []
                    for b in browsers:
                        if manager.check_browser_available(b):
                            valid_browsers.append(b)
                    
                    if not valid_browsers:
                        return jsonify({
                            'success': False,
                            'error': '选择的浏览器都不可用。'
                        })
                    target_browsers = valid_browsers
                else:
                    target_browsers = available_browsers
                
                # 获取历史记录
                history_records = manager.get_all_history(
                    days=days,
                    browsers=target_browsers
                )
                
                if not history_records:
                    return jsonify({
                        'success': False,
                        'error': '未找到任何浏览记录。'
                    })
                
                # 统计分析
                stats_analyzer = StatisticsAnalyzer()
                profile = stats_analyzer.analyze(history_records)
                statistics_report = stats_analyzer.generate_report(profile)
                
                # 大模型分析
                sample_records = history_records[:Config.SAMPLE_RECORDS_LIMIT] if history_records else None
                
                llm_kwargs = {}
                if api_key:
                    llm_kwargs['api_key'] = api_key
                if model:
                    llm_kwargs['model'] = model
                
                llm_analyzer = LLMAnalyzer(**llm_kwargs)
                
                try:
                    llm_result = llm_analyzer.analyze(
                        statistics_report=statistics_report,
                        sample_records=sample_records,
                        use_mock=Config.USE_MOCK_MODE
                    )
                except Exception as e:
                    # 如果API模式失败，尝试使用模拟模式
                    if use_api:
                        llm_result = llm_analyzer.analyze(
                            statistics_report=statistics_report,
                            sample_records=sample_records,
                            use_mock=True
                        )
                    else:
                        raise e
                
                # 保存结果
                if not os.path.exists(Config.OUTPUT_DIR):
                    os.makedirs(Config.OUTPUT_DIR)
                
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                html_path = os.path.join(Config.OUTPUT_DIR, f'analysis_{timestamp}.html')
                
                if llm_result:
                    analysis_dict = result_to_dict(llm_result)
                else:
                    summary = statistics_report.get('summary', {})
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
                
                # 存储结果供后续使用
                self.analysis_result = analysis_dict
                self.statistics_report = statistics_report
                self.html_report_path = html_path
                
                return jsonify({
                    'success': True,
                    'report_path': html_path,
                    'message': '分析完成！',
                    'stats': {
                        'total_visits': statistics_report['summary'].get('total_visits', 0),
                        'total_domains': statistics_report['summary'].get('total_domains', 0),
                        'total_days': statistics_report['summary'].get('total_days', 0)
                    }
                })
                
            except Exception as e:
                import traceback
                traceback.print_exc()
                return jsonify({
                    'success': False,
                    'error': str(e)
                })
        
        @self.app.route('/report')
        def report():
            """展示分析报告"""
            if self.html_report_path and os.path.exists(self.html_report_path):
                return send_from_directory(
                    os.path.dirname(self.html_report_path),
                    os.path.basename(self.html_report_path)
                )
            else:
                return redirect(url_for('index'))
        
        @self.app.route('/api/providers')
        def get_providers():
            """获取可用的API提供商列表"""
            from analyzer.llm_client import get_available_providers
            providers = get_available_providers()
            return jsonify(providers)
    
    def run(self, host: str = '127.0.0.1', port: int = 5000, debug: bool = False):
        """
        运行Web服务器
        
        Args:
            host: 主机地址
            port: 端口号
            debug: 是否启用调试模式
        """
        self.app.run(host=host, port=port, debug=debug, threaded=True)


def open_browser(url: str, delay: float = 1.5):
    """
    延迟打开浏览器
    
    Args:
        url: 要打开的URL
        delay: 延迟时间（秒）
    """
    import time
    time.sleep(delay)
    webbrowser.open(url)


def start_web_app(host: str = '127.0.0.1', port: int = 5000, auto_open: bool = True):
    """
    启动Web应用
    
    Args:
        host: 主机地址
        port: 端口号
        auto_open: 是否自动打开浏览器
    """
    web_app = WebApp()
    url = f'http://{host}:{port}'
    
    print(f"\n{'=' * 60}")
    print(f"用户性格与生活习惯分析系统 - Web界面")
    print(f"{'=' * 60}")
    print(f"\n服务器地址: {url}")
    print(f"输出目录: {Config.OUTPUT_DIR}")
    print(f"\n提示: 浏览器将自动打开，如果没有自动打开，请手动访问上面的地址")
    print(f"按 Ctrl+C 可以停止服务器\n")
    
    # 自动打开浏览器
    if auto_open:
        browser_thread = threading.Thread(target=open_browser, args=(url,))
        browser_thread.daemon = True
        browser_thread.start()
    
    # 运行服务器
    try:
        web_app.run(host=host, port=port, debug=False)
    except KeyboardInterrupt:
        print("\n服务器已停止。")
    except Exception as e:
        print(f"服务器运行出错: {e}")


if __name__ == '__main__':
    start_web_app()
