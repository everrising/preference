"""
Edge浏览器历史记录爬取模块
"""

import os
import sqlite3
import shutil
import tempfile
from datetime import datetime, timedelta
from typing import List, Dict, Optional

from utils.helpers import extract_domain


class EdgeHistory:
    """Edge浏览器历史记录管理器（基于Chromium）"""
    
    DEFAULT_PATHS = {
        'windows': os.path.expandvars(r'%LOCALAPPDATA%\Microsoft\Edge\User Data\Default\History'),
        'mac': os.path.expanduser('~/Library/Application Support/Microsoft Edge/Default/History'),
        'linux': os.path.expanduser('~/.config/microsoft-edge/Default/History')
    }
    
    def __init__(self, history_path: Optional[str] = None):
        """
        初始化Edge历史记录管理器
        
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
        因为Edge运行时会锁定数据库文件
        """
        if not os.path.exists(self.history_path):
            raise FileNotFoundError(f"Edge历史记录文件不存在: {self.history_path}")
        
        temp_dir = tempfile.mkdtemp()
        self.temp_db_path = os.path.join(temp_dir, 'Edge_History')
        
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
            
            end_time = datetime.now()
            start_time = end_time - timedelta(days=days)
            
            # Edge使用与Chrome相同的时间戳格式（从1601-01-01开始的微秒数）
            edge_start_time = int((start_time - datetime(1601, 1, 1)).total_seconds() * 1000000)
            edge_end_time = int((end_time - datetime(1601, 1, 1)).total_seconds() * 1000000)
            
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
            
            cursor.execute(query, (edge_start_time, edge_end_time))
            rows = cursor.fetchall()
            
            history_records = []
            for row in rows:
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
                    'browser': 'Edge'
                }
                history_records.append(record)
            
            conn.close()
            return history_records
            
        finally:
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
                    'browser': 'Edge'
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
        """检查Edge历史记录是否可用"""
        return os.path.exists(self.history_path)
