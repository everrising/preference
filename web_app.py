"""
Web应用模块
提供浏览器选择界面和分析结果展示
"""

import os
import sys
import socket
import threading
import webbrowser
import traceback
from typing import List, Dict, Optional, Any
from datetime import datetime
from flask import Flask, render_template, request, jsonify, send_from_directory, redirect, url_for

# 添加上级目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import Config
from browser_history import BrowserHistoryManager
from analyzer import StatisticsAnalyzer, LLMAnalyzer, HTMLReportGenerator
from analyzer.llm_analyzer import result_to_dict
from auth import user_manager


def find_available_port(start_port: int = 5000, max_attempts: int = 10) -> Optional[int]:
    """
    查找可用的端口
    
    Args:
        start_port: 起始端口
        max_attempts: 最大尝试次数
        
    Returns:
        可用的端口号，如果找不到则返回None
    """
    for port in range(start_port, start_port + max_attempts):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            sock.bind(('127.0.0.1', port))
            sock.close()
            return port
        except (socket.error, OSError):
            continue
    return None


def check_port_in_use(port: int, host: str = '127.0.0.1') -> bool:
    """
    检查指定端口是否被占用
    
    Args:
        port: 端口号
        host: 主机地址
        
    Returns:
        True如果端口被占用，False否则
    """
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind((host, port))
        sock.close()
        return False
    except (socket.error, OSError):
        return True


def get_process_using_port(port: int) -> Optional[str]:
    """
    获取占用指定端口的进程信息
    
    Args:
        port: 端口号
        
    Returns:
        进程信息字符串，如果无法获取则返回None
    """
    try:
        if sys.platform == 'win32':
            import subprocess
            result = subprocess.run(
                ['netstat', '-ano', '-p', 'TCP'],
                capture_output=True,
                text=True,
                timeout=5
            )
            lines = result.stdout.split('\n')
            for line in lines:
                parts = line.split()
                if len(parts) >= 4:
                    local_addr = parts[1]
                    if f':{port}' in local_addr:
                        pid = parts[-1]
                        return f"进程PID: {pid}"
        return None
    except Exception:
        return None


class WebApp:
    """Web应用类"""
    
    def __init__(self):
        """初始化Web应用"""
        self.app = Flask(__name__, 
                        template_folder=os.path.join(os.path.dirname(__file__), 'templates'),
                        static_folder=os.path.join(os.path.dirname(__file__), 'static'))
        self.app.secret_key = Config.SECRET_KEY
        self.analysis_result = None
        self.statistics_report = None
        self.html_report_path = None
        self._setup_routes()
        self._verify_routes()
    
    def _verify_routes(self):
        """验证路由是否正确注册"""
        print("\n[初始化] 验证路由注册状态...")
        for rule in self.app.url_map.iter_rules():
            methods = ','.join(sorted(rule.methods - {'OPTIONS', 'HEAD'}))
            print(f"  - 路由: {rule} -> 方法: {methods}")
        print("[初始化] 路由验证完成\n")
    
    def _get_current_user(self) -> Optional[str]:
        """
        获取当前登录的用户
        
        Returns:
            用户名，如果未登录则返回None
        """
        session_token = request.cookies.get('session_token')
        if session_token:
            return user_manager.validate_session(session_token)
        return None
    
    def _require_login(self, func):
        """
        登录保护装饰器
        
        Args:
            func: 要装饰的函数
            
        Returns:
            装饰后的函数
        """
        from functools import wraps
        @wraps(func)
        def decorated_function(*args, **kwargs):
            username = self._get_current_user()
            if not username:
                if request.is_json or request.method == 'POST':
                    return jsonify({
                        'success': False,
                        'error': '请先登录'
                    }), 401
                return redirect(url_for('login'))
            return func(*args, **kwargs)
        return decorated_function
    
    def _setup_routes(self):
        """设置路由"""
        # 登录相关路由（不需要登录）
        self.app.add_url_rule('/login', 'login', self._login, methods=['GET', 'POST'])
        self.app.add_url_rule('/register', 'register', self._register, methods=['GET', 'POST'])
        self.app.add_url_rule('/logout', 'logout', self._logout, methods=['GET', 'POST'])
        
        # 健康检查
        self.app.add_url_rule('/health', 'health', self._health, methods=['GET'])
        self.app.add_url_rule('/api/health', 'api_health', self._api_health, methods=['GET'])
        
        # 需要登录的路由
        # 首页
        self.app.add_url_rule('/', 'index', self._index, methods=['GET'])
        
        # 诊断接口
        self.app.add_url_rule('/diagnose', 'diagnose', self._diagnose, methods=['GET'])
        
        # 分析接口
        self.app.add_url_rule('/analyze', 'analyze', self._analyze, methods=['POST'])
        
        # 报告接口
        self.app.add_url_rule('/report', 'report', self._report, methods=['GET'])
        
        # API提供商接口
        self.app.add_url_rule('/api/providers', 'providers', self._get_providers, methods=['GET'])
        
        # 错误处理
        self.app.errorhandler(404)(self._handle_404)
        self.app.errorhandler(500)(self._handle_500)
        self.app.errorhandler(Exception)(self._handle_exception)
    
    def _diagnose_browser_issues(self) -> Dict[str, Any]:
        """
        诊断浏览器问题
        
        Returns:
            包含诊断信息的字典
        """
        diagnosis = {
            'available_browsers': [],
            'unavailable_browsers': [],
            'warnings': [],
            'suggestions': []
        }
        
        # 尝试获取浏览器历史记录
        for browser_name in ['chrome', 'edge', 'firefox']:
            try:
                manager = BrowserHistoryManager()
                if manager.check_browser_available(browser_name):
                    diagnosis['available_browsers'].append(browser_name)
                    
                    # 尝试读取少量历史记录测试
                    try:
                        test_records = manager.get_all_history(days=1, browsers=[browser_name])
                        if not test_records:
                            diagnosis['warnings'].append(
                                f"{browser_name} 浏览器可用但没有最近1天的浏览记录"
                            )
                    except Exception as e:
                        error_msg = str(e).lower()
                        if 'lock' in error_msg or 'database' in error_msg or 'permission' in error_msg:
                            diagnosis['warnings'].append(
                                f"{browser_name} 浏览器历史记录文件被锁定。这通常是因为浏览器仍在运行（包括后台进程）。"
                            )
                            diagnosis['suggestions'].append(
                                f"请完全关闭 {browser_name} 浏览器（包括所有后台进程），然后重试。"
                            )
                        else:
                            diagnosis['warnings'].append(
                                f"读取 {browser_name} 历史记录时出错: {str(e)}"
                            )
                else:
                    diagnosis['unavailable_browsers'].append(browser_name)
                    
            except Exception as e:
                diagnosis['unavailable_browsers'].append(browser_name)
                diagnosis['warnings'].append(
                    f"检查 {browser_name} 浏览器可用性时出错: {str(e)}"
                )
        
        # 生成通用建议
        if not diagnosis['available_browsers']:
            diagnosis['suggestions'].extend([
                "请确保已安装 Chrome、Edge 或 Firefox 浏览器",
                "请确保浏览器已完全关闭（包括后台进程）",
                "在 Windows 任务管理器中检查是否有浏览器进程仍在运行"
            ])
        
        return diagnosis
    
    def _get_detailed_error_message(self, error: Exception) -> str:
        """
        根据异常类型生成详细的错误信息
        
        Args:
            error: 异常对象
            
        Returns:
            详细的错误信息
        """
        error_str = str(error).lower()
        error_type = type(error).__name__
        
        # 检查常见的浏览器相关错误
        if 'lock' in error_str or 'database' in error_str or 'sqlite' in error_str:
            return (
                "浏览器历史记录文件被锁定。\n\n"
                "这通常是因为浏览器仍在运行（包括后台进程）。\n\n"
                "解决方案：\n"
                "1. 完全关闭所有浏览器窗口\n"
                "2. 打开任务管理器，结束所有浏览器进程\n"
                "   - Chrome: chrome.exe\n"
                "   - Edge: msedge.exe\n"
                "   - Firefox: firefox.exe\n"
                "3. 等待几秒钟后重试"
            )
        
        if 'permission' in error_str or 'access' in error_str:
            return (
                "权限不足，无法读取浏览器历史记录。\n\n"
                "解决方案：\n"
                "1. 确保浏览器已完全关闭\n"
                "2. 尝试以管理员身份运行程序\n"
                "3. 检查浏览器历史记录文件的权限设置"
            )
        
        if 'not found' in error_str or 'no such' in error_str:
            return (
                "未找到浏览器历史记录文件。\n\n"
                "可能的原因：\n"
                "1. 浏览器未正确安装\n"
                "2. 浏览器配置文件已损坏\n"
                "3. 从未使用过该浏览器\n\n"
                "解决方案：\n"
                "1. 确保已安装 Chrome、Edge 或 Firefox 浏览器\n"
                "2. 打开浏览器并访问一些网站生成历史记录\n"
                "3. 完全关闭浏览器后重试"
            )
        
        if 'api' in error_str or 'key' in error_str or 'authentication' in error_str:
            return (
                f"大模型API调用出错: {str(error)}\n\n"
                "解决方案：\n"
                "1. 检查API密钥是否正确配置\n"
                "2. 检查网络连接是否正常\n"
                "3. 尝试不勾选'使用实际大模型API'选项，使用模拟模式\n"
                "4. 检查API提供商的服务状态"
            )
        
        if 'network' in error_str or 'connection' in error_str or 'timeout' in error_str:
            return (
                f"网络连接出错: {str(error)}\n\n"
                "解决方案：\n"
                "1. 检查网络连接是否正常\n"
                "2. 检查防火墙设置\n"
                "3. 检查代理设置\n"
                "4. 尝试不勾选'使用实际大模型API'选项，使用模拟模式"
            )
        
        # 通用错误信息
        return (
            f"分析过程中发生错误: {str(error)}\n\n"
            f"错误类型: {error_type}\n\n"
            "建议：\n"
            "1. 确保浏览器已完全关闭\n"
            "2. 检查是否有足够的磁盘空间\n"
            "3. 尝试减少分析的天数\n"
            "4. 如果问题持续，请查看控制台输出获取详细错误信息"
        )
    
    # ==================== 路由处理函数 ====================
    
    def _login(self):
        """登录页面"""
        username = self._get_current_user()
        if username:
            return redirect(url_for('index'))
        
        if request.method == 'POST':
            username = request.form.get('username', '').strip()
            password = request.form.get('password', '')
            
            if not username or not password:
                return render_template('login.html',
                                      error='请输入用户名和密码',
                                      username=username)
            
            user_info = user_manager.authenticate(username, password)
            
            if user_info:
                session_token = user_manager.create_session(username)
                from flask import make_response
                response = make_response(redirect(url_for('index')))
                response.set_cookie('session_token', session_token, max_age=24*60*60, httponly=True)
                return response
            else:
                return render_template('login.html',
                                      error='用户名或密码错误',
                                      username=username)
        
        return render_template('login.html')
    
    def _register(self):
        """注册页面"""
        username = self._get_current_user()
        if username:
            return redirect(url_for('index'))
        
        if request.method == 'POST':
            username = request.form.get('username', '').strip()
            password = request.form.get('password', '')
            confirm_password = request.form.get('confirm_password', '')
            
            if not username or not password:
                return render_template('register.html',
                                      error='请输入用户名和密码',
                                      username=username)
            
            if password != confirm_password:
                return render_template('register.html',
                                      error='两次输入的密码不一致',
                                      username=username)
            
            success, message = user_manager.register(username, password)
            
            if success:
                session_token = user_manager.create_session(username)
                from flask import make_response
                response = make_response(redirect(url_for('index')))
                response.set_cookie('session_token', session_token, max_age=24*60*60, httponly=True)
                return response
            else:
                return render_template('register.html',
                                      error=message,
                                      username=username)
        
        return render_template('register.html')
    
    def _logout(self):
        """登出"""
        session_token = request.cookies.get('session_token')
        if session_token:
            user_manager.logout(session_token)
        
        from flask import make_response
        response = make_response(redirect(url_for('login')))
        response.delete_cookie('session_token')
        return response
    
    def _index(self):
        """首页 - 浏览器选择页面"""
        username = self._get_current_user()
        if not username:
            return redirect(url_for('login'))
        
        try:
            print(f"[请求] 访问首页 - 用户: {username}")
            manager = BrowserHistoryManager()
            available_browsers = manager.get_available_browsers()
            
            diagnosis = self._diagnose_browser_issues()
            
            print(f"[响应] 首页加载完成，可用浏览器: {available_browsers}")
            return render_template('browser_select.html',
                                  available_browsers=available_browsers,
                                  default_days=Config.HISTORY_DAYS,
                                  diagnosis=diagnosis,
                                  username=username)
        except Exception as e:
            print("首页加载出错:")
            traceback.print_exc()
            return render_template('browser_select.html',
                                  available_browsers=[],
                                  default_days=Config.HISTORY_DAYS,
                                  diagnosis={'error': str(e)},
                                  username=username)
    
    def _health(self):
        """健康检查端点"""
        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.now().isoformat(),
            'message': '服务运行正常'
        })
    
    def _api_health(self):
        """API健康检查端点"""
        return jsonify({
            'success': True,
            'status': 'healthy',
            'timestamp': datetime.now().isoformat()
        })
    
    def _diagnose(self):
        """诊断浏览器问题"""
        try:
            diagnosis = self._diagnose_browser_issues()
            return jsonify({
                'success': True,
                'diagnosis': diagnosis
            })
        except Exception as e:
            return jsonify({
                'success': False,
                'error': str(e)
            })
    
    def _analyze(self):
        """执行分析"""
        username = self._get_current_user()
        if not username:
            return jsonify({
                'success': False,
                'error': '请先登录'
            }), 401
        
        try:
            print("\n" + "=" * 60)
            print(f"开始分析请求处理 - 用户: {username}")
            print("=" * 60)
            
            # 获取表单数据
            browsers = request.form.getlist('browsers')
            days = int(request.form.get('days', Config.HISTORY_DAYS))
            use_api = request.form.get('use_api') == 'on'
            provider = request.form.get('provider', Config.DEFAULT_LLM_PROVIDER)
            api_key = request.form.get('api_key', '')
            model = request.form.get('model', '')
            
            print(f"请求参数:")
            print(f"  - 浏览器: {browsers}")
            print(f"  - 天数: {days}")
            print(f"  - 使用API: {use_api}")
            print(f"  - 提供商: {provider}")
            
            # 更新配置
            Config.HISTORY_DAYS = days
            Config.USE_MOCK_MODE = not use_api
            
            if provider:
                Config.DEFAULT_LLM_PROVIDER = provider.lower()
            
            # 获取浏览器历史记录
            print("\n[1/5] 初始化浏览器历史记录管理器...")
            manager = BrowserHistoryManager()
            available_browsers = manager.get_available_browsers()
            print(f"    可用浏览器: {available_browsers}")
            
            if not available_browsers:
                diagnosis = self._diagnose_browser_issues()
                error_msg = "未找到可用的浏览器历史记录。\n\n"
                error_msg += "请确保已安装并使用Chrome、Edge或Firefox浏览器。\n\n"
                
                if diagnosis['warnings']:
                    error_msg += "检测到的问题：\n"
                    for warning in diagnosis['warnings']:
                        error_msg += f"- {warning}\n"
                    error_msg += "\n"
                
                if diagnosis['suggestions']:
                    error_msg += "建议解决方案：\n"
                    for suggestion in diagnosis['suggestions']:
                        error_msg += f"- {suggestion}\n"
                
                return jsonify({
                    'success': False,
                    'error': error_msg
                })
            
            # 验证选择的浏览器
            print("\n[2/5] 验证选择的浏览器...")
            if browsers:
                valid_browsers = []
                for b in browsers:
                    if manager.check_browser_available(b):
                        valid_browsers.append(b)
                    else:
                        print(f"    浏览器 {b} 不可用，已跳过")
                
                if not valid_browsers:
                    return jsonify({
                        'success': False,
                        'error': '选择的浏览器都不可用。请确保浏览器已完全关闭。'
                    })
                target_browsers = valid_browsers
            else:
                target_browsers = available_browsers
            
            print(f"    将分析以下浏览器: {target_browsers}")
            
            # 获取历史记录
            print(f"\n[3/5] 读取浏览器历史记录（最近 {days} 天）...")
            try:
                history_records = manager.get_all_history(
                    days=days,
                    browsers=target_browsers
                )
                
                if not history_records:
                    return jsonify({
                        'success': False,
                        'error': f'未找到最近 {days} 天的任何浏览记录。\n\n可能的原因：\n1. 浏览器历史记录为空\n2. 浏览器仍在运行，无法读取历史记录\n3. 分析的天数太少'
                    })
                
                print(f"    成功获取 {len(history_records)} 条浏览记录")
                
            except Exception as e:
                print(f"    读取历史记录时出错: {e}")
                detailed_error = self._get_detailed_error_message(e)
                return jsonify({
                    'success': False,
                    'error': detailed_error
                })
            
            # 统计分析
            print("\n[4/5] 进行统计分析...")
            try:
                stats_analyzer = StatisticsAnalyzer()
                profile = stats_analyzer.analyze(history_records)
                statistics_report = stats_analyzer.generate_report(profile)
                
                summary = statistics_report.get('summary', {})
                print(f"    统计摘要:")
                print(f"      - 总访问次数: {summary.get('total_visits', 0)}")
                print(f"      - 访问域名数: {summary.get('total_domains', 0)}")
                print(f"      - 统计天数: {summary.get('total_days', 0)}")
                
            except Exception as e:
                print(f"    统计分析时出错: {e}")
                return jsonify({
                    'success': False,
                    'error': f'统计分析时出错: {str(e)}'
                })
            
            # 大模型分析
            print("\n[5/5] 进行大模型分析...")
            sample_records = history_records[:Config.SAMPLE_RECORDS_LIMIT] if history_records else None
            
            llm_kwargs = {}
            if api_key:
                llm_kwargs['api_key'] = api_key
            if model:
                llm_kwargs['model'] = model
            
            try:
                llm_analyzer = LLMAnalyzer(**llm_kwargs)
                
                print(f"    分析模式: {'API模式' if use_api else '模拟模式'}")
                
                try:
                    llm_result = llm_analyzer.analyze(
                        statistics_report=statistics_report,
                        sample_records=sample_records,
                        use_mock=Config.USE_MOCK_MODE
                    )
                    print("    大模型分析完成")
                    
                except Exception as e:
                    print(f"    大模型分析出错: {e}")
                    # 如果API模式失败，尝试使用模拟模式
                    if use_api:
                        print("    尝试使用模拟模式作为降级方案...")
                        try:
                            llm_result = llm_analyzer.analyze(
                                statistics_report=statistics_report,
                                sample_records=sample_records,
                                use_mock=True
                            )
                            print("    模拟模式分析完成")
                        except Exception as e2:
                            print(f"    模拟模式也失败了: {e2}")
                            llm_result = None
                    else:
                        raise e
                        
            except Exception as e:
                print(f"    大模型分析过程出错: {e}")
                # 即使大模型分析失败，也继续生成基础报告
                llm_result = None
            
            # 保存结果
            print("\n保存分析结果...")
            try:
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
                
                print(f"    HTML报告已保存: {html_path}")
                
            except Exception as e:
                print(f"    保存结果时出错: {e}")
                return jsonify({
                    'success': False,
                    'error': f'保存结果时出错: {str(e)}'
                })
            
            print("\n分析完成！")
            print("=" * 60)
            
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
            print("\n分析过程中发生未捕获的异常:")
            traceback.print_exc()
            
            detailed_error = self._get_detailed_error_message(e)
            return jsonify({
                'success': False,
                'error': detailed_error
            })
    
    def _report(self):
        """展示分析报告"""
        username = self._get_current_user()
        if not username:
            return redirect(url_for('login'))
        
        try:
            if self.html_report_path and os.path.exists(self.html_report_path):
                return send_from_directory(
                    os.path.dirname(self.html_report_path),
                    os.path.basename(self.html_report_path)
                )
            else:
                return redirect(url_for('index'))
        except Exception as e:
            print(f"获取报告时出错: {e}")
            return redirect(url_for('index'))
    
    def _get_providers(self):
        """获取可用的API提供商列表"""
        try:
            from analyzer.llm_client import get_available_providers
            providers = get_available_providers()
            return jsonify(providers)
        except Exception as e:
            return jsonify([])
    
    # ==================== 错误处理函数 ====================
    
    def _handle_404(self, error):
        """处理404错误"""
        print(f"[404错误] 请求的URL不存在: {request.url}")
        return jsonify({
            'success': False,
            'error': f'接口不存在: {request.url}\n\n'
                     '可用的接口：\n'
                     '- GET  /           首页\n'
                     '- GET  /health     健康检查\n'
                     '- POST /analyze    执行分析\n'
                     '- GET  /report     查看报告\n'
                     '- GET  /diagnose   诊断浏览器'
        }), 404
    
    def _handle_500(self, error):
        """处理500错误"""
        print(f"[500错误] 服务器内部错误: {error}")
        return jsonify({
            'success': False,
            'error': f'服务器内部错误。\n\n'
                     '请查看控制台输出获取详细错误信息。'
        }), 500
    
    def _handle_exception(self, error):
        """处理未捕获的异常"""
        print(f"[未捕获异常] {type(error).__name__}: {error}")
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': self._get_detailed_error_message(error)
        }), 500
    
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
    try:
        webbrowser.open(url)
        print(f"[浏览器] 已在浏览器中打开: {url}")
    except Exception as e:
        print(f"无法自动打开浏览器: {e}")
        print(f"请手动访问: {url}")


def start_web_app(host: str = '127.0.0.1', port: int = 5000, auto_open: bool = True):
    """
    启动Web应用
    
    Args:
        host: 主机地址
        port: 端口号
        auto_open: 是否自动打开浏览器
    """
    print(f"\n{'=' * 60}")
    print(f"用户性格与生活习惯分析系统 - Web界面")
    print(f"{'=' * 60}")
    
    # 检查端口是否被占用
    print(f"\n[端口检查] 正在检查端口 {port}...")
    if check_port_in_use(port, host):
        print(f"[端口检查] 端口 {port} 已被占用！")
        
        # 尝试获取占用端口的进程信息
        process_info = get_process_using_port(port)
        if process_info:
            print(f"[端口检查] {process_info}")
        
        # 尝试查找可用端口
        print(f"[端口检查] 正在查找可用端口...")
        available_port = find_available_port(port + 1, max_attempts=10)
        
        if available_port:
            print(f"[端口检查] 找到可用端口: {available_port}")
            port = available_port
        else:
            print(f"[端口检查] 错误: 无法找到可用端口")
            print(f"\n请手动关闭占用端口的程序，或使用 --port 参数指定其他端口。")
            print(f"例如: python main.py --port 8080")
            sys.exit(1)
    else:
        print(f"[端口检查] 端口 {port} 可用")
    
    # 创建Web应用
    print(f"\n[初始化] 正在创建Web应用...")
    web_app = WebApp()
    url = f'http://{host}:{port}'
    
    print(f"\n服务器地址: {url}")
    print(f"输出目录: {Config.OUTPUT_DIR}")
    
    # 诊断浏览器状态
    print(f"\n[诊断] 正在检测浏览器状态...")
    diagnosis = web_app._diagnose_browser_issues()
    
    if diagnosis['available_browsers']:
        print(f"[诊断] 可用浏览器: {', '.join(diagnosis['available_browsers'])}")
    else:
        print("[诊断] 警告: 未检测到可用的浏览器")
    
    if diagnosis['warnings']:
        print(f"\n[诊断] 检测到的问题:")
        for warning in diagnosis['warnings']:
            print(f"  - {warning}")
    
    if diagnosis['suggestions']:
        print(f"\n[诊断] 建议:")
        for suggestion in diagnosis['suggestions']:
            print(f"  - {suggestion}")
    
    print(f"\n提示: 浏览器将自动打开，如果没有自动打开，请手动访问上面的地址")
    print(f"按 Ctrl+C 可以停止服务器\n")
    print(f"可用的API端点:")
    print(f"  - GET  {url}/          首页")
    print(f"  - GET  {url}/health    健康检查")
    print(f"  - POST {url}/analyze   执行分析")
    print(f"  - GET  {url}/report    查看报告")
    print()
    
    # 自动打开浏览器
    if auto_open:
        print("[浏览器] 准备打开浏览器...")
        browser_thread = threading.Thread(target=open_browser, args=(url,))
        browser_thread.daemon = True
        browser_thread.start()
    
    # 运行服务器
    try:
        print("[服务器] 正在启动服务器...")
        web_app.run(host=host, port=port, debug=False)
    except KeyboardInterrupt:
        print("\n[服务器] 已收到停止信号，正在关闭...")
        print("[服务器] 服务器已停止。")
    except Exception as e:
        print(f"[服务器] 运行出错: {e}")
        traceback.print_exc()


if __name__ == '__main__':
    start_web_app()
