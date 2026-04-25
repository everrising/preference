"""
统计分析模块
对浏览记录进行多维度的统计分析
"""

from collections import defaultdict, Counter
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, field
import math

from utils.helpers import (
    categorize_website,
    calculate_time_spent,
    format_duration,
    is_work_time,
    get_time_of_day,
    extract_keywords_from_url
)


@dataclass
class UserProfile:
    """用户画像数据类"""
    total_visits: int = 0
    total_domains: int = 0
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    
    # 访问统计
    domain_visit_counts: Dict[str, int] = field(default_factory=dict)
    domain_time_spent: Dict[str, float] = field(default_factory=dict)
    
    # 分类统计
    category_visits: Dict[str, int] = field(default_factory=dict)
    category_time_spent: Dict[str, float] = field(default_factory=dict)
    
    # 时间分布
    hourly_distribution: Dict[int, int] = field(default_factory=dict)
    daily_distribution: Dict[int, int] = field(default_factory=dict)
    time_of_day_distribution: Dict[str, int] = field(default_factory=dict)
    
    # 工作/非工作时间
    work_time_visits: int = 0
    non_work_time_visits: int = 0
    
    # 关键词统计
    top_keywords: List[Tuple[str, int]] = field(default_factory=list)
    
    # 浏览器分布
    browser_distribution: Dict[str, int] = field(default_factory=dict)


class StatisticsAnalyzer:
    """统计分析器类"""
    
    def __init__(self):
        """初始化统计分析器"""
        self.profile = UserProfile()
    
    def analyze(self, records: List[Dict]) -> UserProfile:
        """
        分析浏览记录
        
        Args:
            records: 浏览记录列表
            
        Returns:
            用户画像对象
        """
        if not records:
            return self.profile
        
        # 初始化
        self._reset_profile()
        
        # 基础统计
        self._calculate_basic_stats(records)
        
        # 域名统计
        self._calculate_domain_stats(records)
        
        # 分类统计
        self._calculate_category_stats(records)
        
        # 时间分布统计
        self._calculate_time_distribution(records)
        
        # 关键词分析
        self._extract_keywords(records)
        
        # 浏览器分布
        self._calculate_browser_distribution(records)
        
        return self.profile
    
    def _reset_profile(self):
        """重置用户画像"""
        self.profile = UserProfile()
    
    def _calculate_basic_stats(self, records: List[Dict]):
        """计算基础统计信息"""
        self.profile.total_visits = len(records)
        
        # 提取所有唯一域名
        domains = set()
        dates = []
        
        for record in records:
            domain = record.get('domain', '')
            if domain:
                domains.add(domain)
            
            visit_time = record.get('visit_time')
            if visit_time:
                dates.append(visit_time)
        
        self.profile.total_domains = len(domains)
        
        if dates:
            self.profile.start_date = min(dates)
            self.profile.end_date = max(dates)
    
    def _calculate_domain_stats(self, records: List[Dict]):
        """计算域名相关统计"""
        # 域名访问次数统计
        domain_counter = Counter()
        
        for record in records:
            domain = record.get('domain', '')
            if domain:
                domain_counter[domain] += 1
        
        # 按访问次数排序
        self.profile.domain_visit_counts = dict(
            domain_counter.most_common()
        )
        
        # 计算停留时间
        self.profile.domain_time_spent = calculate_time_spent(records)
    
    def _calculate_category_stats(self, records: List[Dict]):
        """计算网站分类统计"""
        category_visit_counter = Counter()
        category_time_counter = defaultdict(float)
        
        # 先计算各域名的停留时间
        domain_time = calculate_time_spent(records)
        
        for record in records:
            domain = record.get('domain', '')
            category = categorize_website(domain)
            
            # 统计访问次数
            category_visit_counter[category] += 1
            
            # 统计停留时间
            if domain in domain_time:
                category_time_counter[category] += domain_time[domain]
        
        # 按访问次数排序
        self.profile.category_visits = dict(
            category_visit_counter.most_common()
        )
        
        # 按时长排序
        self.profile.category_time_spent = dict(
            sorted(category_time_counter.items(), key=lambda x: x[1], reverse=True)
        )
    
    def _calculate_time_distribution(self, records: List[Dict]):
        """计算时间分布统计"""
        hourly_counter = Counter()
        daily_counter = Counter()
        time_of_day_counter = Counter()
        
        work_time_count = 0
        non_work_time_count = 0
        
        for record in records:
            visit_time = record.get('visit_time')
            if visit_time:
                # 小时分布 (0-23)
                hourly_counter[visit_time.hour] += 1
                
                # 星期分布 (0=周一, 6=周日)
                daily_counter[visit_time.weekday()] += 1
                
                # 时间段分布
                time_of_day = get_time_of_day(visit_time)
                time_of_day_counter[time_of_day] += 1
                
                # 工作/非工作时间
                if is_work_time(visit_time):
                    work_time_count += 1
                else:
                    non_work_time_count += 1
        
        # 排序
        self.profile.hourly_distribution = dict(
            sorted(hourly_counter.items())
        )
        
        self.profile.daily_distribution = dict(
            sorted(daily_counter.items())
        )
        
        self.profile.time_of_day_distribution = dict(
            time_of_day_counter.most_common()
        )
        
        self.profile.work_time_visits = work_time_count
        self.profile.non_work_time_visits = non_work_time_count
    
    def _extract_keywords(self, records: List[Dict]):
        """从URL中提取关键词"""
        keyword_counter = Counter()
        
        for record in records:
            url = record.get('url', '')
            if url:
                keywords = extract_keywords_from_url(url)
                for keyword in keywords:
                    keyword_counter[keyword] += 1
        
        # 取前50个关键词
        self.profile.top_keywords = keyword_counter.most_common(50)
    
    def _calculate_browser_distribution(self, records: List[Dict]):
        """计算浏览器使用分布"""
        browser_counter = Counter()
        
        for record in records:
            browser = record.get('browser', 'Unknown')
            browser_counter[browser] += 1
        
        self.profile.browser_distribution = dict(
            browser_counter.most_common()
        )
    
    def generate_report(self, profile: UserProfile = None) -> Dict[str, Any]:
        """
        生成分析报告
        
        Args:
            profile: 用户画像对象，如果为None则使用当前分析结果
            
        Returns:
            分析报告字典
        """
        if profile is None:
            profile = self.profile
        
        report = {
            'summary': self._generate_summary(profile),
            'domain_analysis': self._analyze_domains(profile),
            'category_analysis': self._analyze_categories(profile),
            'time_analysis': self._analyze_time_patterns(profile),
            'keyword_analysis': self._analyze_keywords(profile),
            'browser_analysis': self._analyze_browsers(profile)
        }
        
        return report
    
    def _generate_summary(self, profile: UserProfile) -> Dict[str, Any]:
        """生成摘要信息"""
        total_days = 0
        if profile.start_date and profile.end_date:
            total_days = (profile.end_date - profile.start_date).days + 1
        
        avg_visits_per_day = 0
        if total_days > 0:
            avg_visits_per_day = profile.total_visits / total_days
        
        # 总停留时间
        total_time_spent = sum(profile.domain_time_spent.values())
        
        return {
            'total_visits': profile.total_visits,
            'total_domains': profile.total_domains,
            'total_days': total_days,
            'avg_visits_per_day': round(avg_visits_per_day, 1),
            'time_range': {
                'start': profile.start_date,
                'end': profile.end_date
            },
            'total_time_spent_seconds': total_time_spent,
            'total_time_spent_formatted': format_duration(total_time_spent)
        }
    
    def _analyze_domains(self, profile: UserProfile) -> Dict[str, Any]:
        """分析域名数据"""
        top_domains_by_visits = []
        for domain, count in list(profile.domain_visit_counts.items())[:10]:
            time_spent = profile.domain_time_spent.get(domain, 0)
            top_domains_by_visits.append({
                'domain': domain,
                'visit_count': count,
                'time_spent_seconds': time_spent,
                'time_spent_formatted': format_duration(time_spent)
            })
        
        # 按时长排序的域名
        top_domains_by_time = []
        sorted_by_time = sorted(
            profile.domain_time_spent.items(),
            key=lambda x: x[1],
            reverse=True
        )[:10]
        
        for domain, time_spent in sorted_by_time:
            visit_count = profile.domain_visit_counts.get(domain, 0)
            top_domains_by_time.append({
                'domain': domain,
                'visit_count': visit_count,
                'time_spent_seconds': time_spent,
                'time_spent_formatted': format_duration(time_spent)
            })
        
        return {
            'top_by_visits': top_domains_by_visits,
            'top_by_time': top_domains_by_time
        }
    
    def _analyze_categories(self, profile: UserProfile) -> Dict[str, Any]:
        """分析网站分类"""
        # 按访问次数
        categories_by_visits = []
        for category, count in profile.category_visits.items():
            time_spent = profile.category_time_spent.get(category, 0)
            categories_by_visits.append({
                'category': category,
                'visit_count': count,
                'visit_percentage': round(count / profile.total_visits * 100, 1) if profile.total_visits > 0 else 0,
                'time_spent_seconds': time_spent,
                'time_spent_formatted': format_duration(time_spent)
            })
        
        # 按时长排序
        categories_by_time = sorted(
            categories_by_visits,
            key=lambda x: x['time_spent_seconds'],
            reverse=True
        )
        
        # 找出主要关注领域（占比超过10%的分类）
        primary_categories = [
            cat for cat in categories_by_visits
            if cat['visit_percentage'] >= 10
        ]
        
        return {
            'by_visits': categories_by_visits,
            'by_time': categories_by_time,
            'primary_interests': primary_categories
        }
    
    def _analyze_time_patterns(self, profile: UserProfile) -> Dict[str, Any]:
        """分析时间模式"""
        # 找出最活跃的时段
        peak_hour = None
        max_visits = 0
        for hour, count in profile.hourly_distribution.items():
            if count > max_visits:
                max_visits = count
                peak_hour = hour
        
        # 最活跃的星期
        peak_day = None
        max_day_visits = 0
        weekday_names = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
        for day, count in profile.daily_distribution.items():
            if count > max_day_visits:
                max_day_visits = count
                peak_day = day
        
        # 工作时间 vs 非工作时间
        total = profile.work_time_visits + profile.non_work_time_visits
        work_percentage = 0
        non_work_percentage = 0
        if total > 0:
            work_percentage = round(profile.work_time_visits / total * 100, 1)
            non_work_percentage = round(profile.non_work_time_visits / total * 100, 1)
        
        return {
            'hourly_distribution': profile.hourly_distribution,
            'daily_distribution': profile.daily_distribution,
            'time_of_day_distribution': profile.time_of_day_distribution,
            'peak_hour': peak_hour,
            'peak_hour_visits': max_visits,
            'peak_day': weekday_names[peak_day] if peak_day is not None else None,
            'peak_day_visits': max_day_visits,
            'work_time': {
                'visits': profile.work_time_visits,
                'percentage': work_percentage
            },
            'non_work_time': {
                'visits': profile.non_work_time_visits,
                'percentage': non_work_percentage
            }
        }
    
    def _analyze_keywords(self, profile: UserProfile) -> Dict[str, Any]:
        """分析关键词"""
        return {
            'top_keywords': [
                {'keyword': kw, 'count': count}
                for kw, count in profile.top_keywords[:20]
            ],
            'total_keywords': len(profile.top_keywords)
        }
    
    def _analyze_browsers(self, profile: UserProfile) -> Dict[str, Any]:
        """分析浏览器使用情况"""
        total = sum(profile.browser_distribution.values())
        
        browser_stats = []
        for browser, count in profile.browser_distribution.items():
            percentage = round(count / total * 100, 1) if total > 0 else 0
            browser_stats.append({
                'browser': browser,
                'visit_count': count,
                'percentage': percentage
            })
        
        return {
            'distribution': browser_stats,
            'primary_browser': browser_stats[0]['browser'] if browser_stats else None
        }
