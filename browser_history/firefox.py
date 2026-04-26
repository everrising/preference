"""
Firefox浏览器历史记录爬取模块
"""

import os
import sqlite3
import shutil
import tempfile
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Optional

from utils.helpers import extract_domain


class FirefoxHistory:
    """Firefox浏览器历史记录管理器"""
    
    PROFILE_PATHS = {
        'windows': os.path.expandvars(r'%APPDATA%\Mozilla\Firefox\Profiles'),
        'mac': os.path.expanduser('~/Library/Application Support/Firefox/Profiles'),
        'linux': os.path.expanduser('~/.mozilla/firefox')
    }
    
    def __init__(self, profile_path: Optional[str] = None):
        """
        初始化Firefox历史记录管理器
        
        Args:
            profile_path: Firefox配置文件路径，如果不指定则自动查找
        """
        self.profile_path = profile_path or self._find_default_profile()
        self.history_path = os.path.join(self.profile_path, 'places.sqlite') if self.profile_path else None
        self.temp_db_path = None
        
    def _find_default_profile(self) -> Optional[str]:
        """
        查找Firefox默认配置文件目录
        
        Returns:
            配置文件路径，如果找不到则返回None
        """
        import platform
        system = platform.system().lower()
        
        if system == 'windows':
            profiles_dir = self.PROFILE_PATHS['windows']
        elif system == 'darwin':
            profiles_dir = self.PROFILE_PATHS['mac']
        elif system == 'linux':
            profiles_dir = self.PROFILE_PATHS['linux']
        else:
            return None
        
        if not os.path.exists(profiles_dir):
            return None
        
        # 查找包含 .default 或 .default-release 的配置文件目录
        profiles = []
        for item in os.listdir(profiles_dir):
            item_path = os.path.join(profiles_dir, item)
            if os.path.isdir(item_path):
                if '.default' in item.lower():
                    # 检查是否包含 places.sqlite
                    if os.path.exists(os.path.join(item_path, 'places.sqlite')):
                        profiles.append(item_path)
        
        if profiles:
            # 返回最新修改的配置文件
            profiles.sort(key=lambda x: os.path.getmtime(x), reverse=True)
            return profiles[0]
        
        return None
    
    def _copy_history_db(self) -> str:
        """
        复制历史记录数据库到临时文件
        因为Firefox运行时会锁定数据库文件
        """
        if not self.history_path or not os.path.exists(self.history_path):
            raise FileNotFoundError(f"Firefox历史记录文件不存在: {self.history_path}")
        
        temp_dir = tempfile.mkdtemp()
        self.temp_db_path = os.path.join(temp_dir, 'Firefox_Places.sqlite')
        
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
            
            # Firefox使用微秒级时间戳（从1970-01-01开始）
            firefox_start_time = int(start_time.timestamp() * 1000000)
            firefox_end_time = int(end_time.timestamp() * 1000000)
            
            # Firefox的数据库结构与Chrome不同
            query = """
            SELECT 
                moz_places.id,
                moz_places.url,
                moz_places.title,
                moz_places.visit_count,
                moz_places.typed,
                moz_places.last_visit_date,
                moz_historyvisits.visit_date,
                moz_historyvisits.from_visit,
                moz_historyvisits.visit_type
            FROM moz_places
            JOIN moz_historyvisits ON moz_places.id = moz_historyvisits.place_id
            WHERE moz_historyvisits.visit_date >= ? AND moz_historyvisits.visit_date <= ?
            ORDER BY moz_historyvisits.visit_date DESC
            """
            
            cursor.execute(query, (firefox_start_time, firefox_end_time))
            rows = cursor.fetchall()
            
            history_records = []
            for row in rows:
                # Firefox时间戳是从1970-01-01开始的微秒数
                visit_time = datetime.fromtimestamp(row[6] / 1000000) if row[6] else None
                last_visit_time = datetime.fromtimestamp(row[5] / 1000000) if row[5] else None
                
                record = {
                    'id': row[0],
                    'url': row[1],
                    'title': row[2] or '',
                    'visit_count': row[3],
                    'typed_count': row[4] or 0,
                    'last_visit_time': last_visit_time,
                    'visit_time': visit_time,
                    'from_visit': row[7],
                    'transition': row[8],
                    'domain': extract_domain(row[1]),
                    'browser': 'Firefox'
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
                last_visit_date
            FROM moz_places
            WHERE visit_count > 0
            ORDER BY visit_count DESC
            LIMIT ?
            """
            
            cursor.execute(query, (limit,))
            rows = cursor.fetchall()
            
            results = []
            for row in rows:
                last_visit_time = datetime.fromtimestamp(row[3] / 1000000) if row[3] else None
                results.append({
                    'url': row[0],
                    'title': row[1] or '',
                    'visit_count': row[2],
                    'last_visit_time': last_visit_time,
                    'domain': extract_domain(row[0]),
                    'browser': 'Firefox'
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
        """检查Firefox历史记录是否可用"""
        return self.profile_path is not None and self.history_path is not None and os.path.exists(self.history_path)
