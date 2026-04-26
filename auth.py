"""
用户认证模块
支持本地用户账号管理，密码使用安全哈希存储
"""

import os
import json
import secrets
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from werkzeug.security import generate_password_hash, check_password_hash


class UserManager:
    """用户管理器 - 精简版"""
    
    DEFAULT_USER_FILE = os.path.join(os.path.dirname(__file__), 'users.json')
    
    def __init__(self, user_file: str = None):
        """
        初始化用户管理器
        
        Args:
            user_file: 用户数据文件路径
        """
        self.user_file = user_file or self.DEFAULT_USER_FILE
        self._ensure_file_exists()
    
    def _ensure_file_exists(self):
        """确保用户数据文件存在"""
        if not os.path.exists(self.user_file):
            with open(self.user_file, 'w', encoding='utf-8') as f:
                json.dump({'users': [], 'sessions': {}}, f, ensure_ascii=False, indent=2)
    
    def _load_data(self) -> Dict[str, Any]:
        """加载用户数据"""
        try:
            with open(self.user_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {'users': [], 'sessions': {}}
    
    def _save_data(self, data: Dict[str, Any]):
        """保存用户数据"""
        with open(self.user_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def register(self, username: str, password: str) -> tuple:
        """
        注册新用户
        
        Args:
            username: 用户名
            password: 密码
            
        Returns:
            (success: bool, message: str)
        """
        if not username or not password:
            return False, "用户名和密码不能为空"
        
        if len(username) < 3:
            return False, "用户名至少需要3个字符"
        
        if len(password) < 6:
            return False, "密码至少需要6个字符"
        
        data = self._load_data()
        
        for user in data['users']:
            if user['username'].lower() == username.lower():
                return False, "用户名已存在"
        
        new_user = {
            'username': username,
            'password_hash': generate_password_hash(password),
            'created_at': datetime.now().isoformat(),
            'last_login': None
        }
        
        data['users'].append(new_user)
        self._save_data(data)
        
        return True, "注册成功"
    
    def authenticate(self, username: str, password: str) -> Optional[Dict[str, Any]]:
        """
        验证用户登录
        
        Args:
            username: 用户名
            password: 密码
            
        Returns:
            用户信息字典（如果验证成功），否则返回None
        """
        data = self._load_data()
        
        for user in data['users']:
            if user['username'].lower() == username.lower():
                if check_password_hash(user['password_hash'], password):
                    user['last_login'] = datetime.now().isoformat()
                    self._save_data(data)
                    
                    return {
                        'username': user['username'],
                        'created_at': user['created_at'],
                        'last_login': user['last_login']
                    }
        
        return None
    
    def create_session(self, username: str) -> str:
        """
        创建用户会话token
        
        Args:
            username: 用户名
            
        Returns:
            session token
        """
        data = self._load_data()
        
        session_token = secrets.token_hex(32)
        expires_at = datetime.now() + timedelta(hours=24)
        
        data['sessions'][session_token] = {
            'username': username,
            'created_at': datetime.now().isoformat(),
            'expires_at': expires_at.isoformat()
        }
        
        self._save_data(data)
        return session_token
    
    def validate_session(self, session_token: str) -> Optional[str]:
        """
        验证会话token是否有效
        
        Args:
            session_token: 会话token
            
        Returns:
            用户名（如果有效），否则返回None
        """
        if not session_token:
            return None
        
        data = self._load_data()
        
        session = data['sessions'].get(session_token)
        if not session:
            return None
        
        try:
            expires_at = datetime.fromisoformat(session['expires_at'])
            if datetime.now() > expires_at:
                del data['sessions'][session_token]
                self._save_data(data)
                return None
        except (ValueError, TypeError):
            return None
        
        return session['username']
    
    def logout(self, session_token: str):
        """
        用户登出，删除会话
        
        Args:
            session_token: 会话token
        """
        data = self._load_data()
        
        if session_token in data['sessions']:
            del data['sessions'][session_token]
            self._save_data(data)
    
    def has_users(self) -> bool:
        """
        检查是否已有注册用户
        
        Returns:
            True如果有用户，否则False
        """
        data = self._load_data()
        return len(data['users']) > 0
    
    def get_user_count(self) -> int:
        """
        获取注册用户数量
        
        Returns:
            用户数量
        """
        data = self._load_data()
        return len(data['users'])


user_manager = UserManager()
