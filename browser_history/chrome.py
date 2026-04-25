"""
Chrome浏览器历史记录爬取模块
"""

import os
import sqlite3
import shutil
import tempfile
from datetime import datetime, timedelta
from typing import List, Dict, Optional

from utils.helpers import format_timestamp, extract_domain, safe_copy_file


class ChromeHistory:
    """Chrome浏览器历史记录管理器"""
    
    DEFAULT_PATHS = {
        'windows': os.path.expandvars(r'%LOCALAPPDATA%\Google\Chrome\User Data\Default\History'),
        'mac': os.path.expanduser('~/Library/Application Support/Google/Chrome/Default/History'),
        'linux': os.path.expanduser('~/.config/google-chrome/Default/History')
    }
    
    def __init__(self, history_path: Optional[str] = None):
        """
        初始化Chrome历史记录管理器
        
        Args:
            history_path: 历史记录数据库文件路径，如果不指定则使用默认路径
        """
        self.history_path = history_path or self._get_default_path()
        self.temp_db_path = None
        
    def _get_default_path(self) -> str:
        """获取默认的历史记录文件路径"""
        import platform
        system = platform.system().lower()
        
        if system == 'windows':
            return self.DEFAULT_PATHS['windows']
        elif system == 'darwin':
            return self.DEFAULT_PATHS['mac']
        elif system == 'linux':
            return self.DEFAULT_PATHS['linux']
        else:
            raise ValueError(f"不支持的操作系统: {system}")
    
    def _copy_history_db(self) -> str:
        """
        复制历史记录数据库到临时文件
        因为Chrome运行时会锁定数据库文件
        """
        if not os.path.exists(self.history_path):
            raise FileNotFoundError(f"Chrome历史记录文件不存在: {self.history_path}")
        
        # 创建临时目录
        temp_dir = tempfile.mkdtemp()
        self.temp_db_path = os.path.join(temp_dir, 'Chrome_History')
        
        # 复制数据库文件
        shutil.copy2(self.history_path, self.temp_db_path)
        
        return self.temp_db_path
    
    def get_history(self, days: int = 30) -> List[Dict]:
        """
        获取浏览历史记录
        
        Args:
            days: 获取最近多少天的历史记录
            
        Returns:
            包含浏览记录的列表，每个记录是一个字典
        """
        db_path = self._copy_history_db()
        
        try:
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # 计算时间范围
            end_time = datetime.now()
            start_time = end_time - timedelta(days=days)
            
            # Chrome使用微秒级时间戳（从1601-01-01开始）
            chrome_start_time = int((start_time - datetime(1601, 1, 1)).total_seconds() * 1000000)
            chrome_end_time = int((end_time - datetime(1601, 1, 1)).total_seconds() * 1000000)
            
            # 查询历史记录
            query = """
            SELECT 
                urls.id,
                urls.url,
                urls.title,
                urls.visit_count,
                urls.typed_count,
                urls.last_visit_time,
                visits.visit_time,
                visits.from_visit,
                visits.transition
            FROM urls
            JOIN visits ON urls.id = visits.url
            WHERE visits.visit_time >= ? AND visits.visit_time <= ?
            ORDER BY visits.visit_time DESC
            """
            
            cursor.execute(query, (chrome_start_time, chrome_end_time))
            rows = cursor.fetchall()
            
            history_records = []
            for row in rows:
                # 转换Chrome时间戳为Python datetime
                # Chrome时间是从1601-01-01开始的微秒数
                visit_time = datetime(1601, 1, 1) + timedelta(microseconds=row[6])
                last_visit_time = datetime(1601, 1, 1) + timedelta(microseconds=row[5])
                
                record = {
                    'id': row[0],
                    'url': row[1],
                    'title': row[2] or '',
                    'visit_count': row[3],
                    'typed_count': row[4],
                    'last_visit_time': last_visit_time,
                    'visit_time': visit_time,
                    'from_visit': row[7],
                    'transition': row[8],
                    'domain': extract_domain(row[1]),
                    'browser': 'Chrome'
                }
                history_records.append(record)
            
            conn.close()
            return history_records
            
        finally:
            # 清理临时文件
            self._cleanup_temp_files()
    
    def get_most_visited(self, limit: int = 20) -> List[Dict]:
        """
        获取访问次数最多的网站
        
        Args:
            limit: 返回数量限制
            
        Returns:
            按访问次数排序的网站列表
        """
        db_path = self._copy_history_db()
        
        try:
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            query = """
            SELECT 
                url,
                title,
                visit_count,
                last_visit_time
            FROM urls
            WHERE visit_count > 0
            ORDER BY visit_count DESC
            LIMIT ?
            """
            
            cursor.execute(query, (limit,))
            rows = cursor.fetchall()
            
            results = []
            for row in rows:
                last_visit_time = datetime(1601, 1, 1) + timedelta(microseconds=row[3])
                results.append({
                    'url': row[0],
                    'title': row[1] or '',
                    'visit_count': row[2],
                    'last_visit_time': last_visit_time,
                    'domain': extract_domain(row[0]),
                    'browser': 'Chrome'
                })
            
            conn.close()
            return results
            
        finally:
            self._cleanup_temp_files()
    
    def _cleanup_temp_files(self):
        """清理临时文件"""
        if self.temp_db_path and os.path.exists(self.temp_db_path):
            temp_dir = os.path.dirname(self.temp_db_path)
            try:
                shutil.rmtree(temp_dir)
            except:
                pass
            self.temp_db_path = None
    
    def is_available(self) -> bool:
        """检查Chrome历史记录是否可用"""
        return os.path.exists(self.history_path)
