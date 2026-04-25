"""
统一的浏览器历史记录管理器
支持同时从多个浏览器获取历史记录
"""

from typing import List, Dict, Optional
from datetime import datetime

from .chrome import ChromeHistory
from .edge import EdgeHistory
from .firefox import FirefoxHistory


class BrowserHistoryManager:
    """统一的浏览器历史记录管理类"""
    
    BROWSER_CLASSES = {
        'chrome': ChromeHistory,
        'edge': EdgeHistory,
        'firefox': FirefoxHistory
    }
    
    def __init__(self):
        """初始化浏览器历史记录管理器"""
        self.browsers = {}
        self._init_available_browsers()
    
    def _init_available_browsers(self):
        """初始化所有可用的浏览器"""
        for browser_name, browser_class in self.BROWSER_CLASSES.items():
            try:
                browser_instance = browser_class()
                if browser_instance.is_available():
                    self.browsers[browser_name] = browser_instance
            except Exception as e:
                # 忽略不可用的浏览器
                pass
    
    def get_available_browsers(self) -> List[str]:
        """
        获取所有可用的浏览器名称
        
        Returns:
            可用浏览器名称列表
        """
        return list(self.browsers.keys())
    
    def get_all_history(self, days: int = 30, browsers: Optional[List[str]] = None) -> List[Dict]:
        """
        从指定浏览器获取所有历史记录
        
        Args:
            days: 获取最近多少天的历史记录
            browsers: 指定要获取的浏览器列表，如果为None则获取所有可用浏览器
            
        Returns:
            合并后的历史记录列表，按时间排序
        """
        all_records = []
        
        # 确定要查询的浏览器
        target_browsers = browsers if browsers else self.get_available_browsers()
        
        for browser_name in target_browsers:
            if browser_name in self.browsers:
                try:
                    browser = self.browsers[browser_name]
                    records = browser.get_history(days=days)
                    all_records.extend(records)
                except Exception as e:
                    print(f"获取 {browser_name} 历史记录时出错: {e}")
        
        # 按访问时间排序（最新的在前）
        all_records.sort(key=lambda x: x['visit_time'] if x.get('visit_time') else datetime.min, reverse=True)
        
        return all_records
    
    def get_all_most_visited(self, limit: int = 20, browsers: Optional[List[str]] = None) -> List[Dict]:
        """
        从指定浏览器获取访问次数最多的网站
        
        Args:
            limit: 每个浏览器返回的数量限制
            browsers: 指定要获取的浏览器列表，如果为None则获取所有可用浏览器
            
        Returns:
            合并后的访问次数最多的网站列表
        """
        all_records = []
        
        target_browsers = browsers if browsers else self.get_available_browsers()
        
        for browser_name in target_browsers:
            if browser_name in self.browsers:
                try:
                    browser = self.browsers[browser_name]
                    records = browser.get_most_visited(limit=limit)
                    all_records.extend(records)
                except Exception as e:
                    print(f"获取 {browser_name} 常用网站时出错: {e}")
        
        # 合并相同域名的访问次数
        domain_stats = {}
        for record in all_records:
            domain = record['domain']
            if domain in domain_stats:
                domain_stats[domain]['visit_count'] += record['visit_count']
                if record['last_visit_time'] > domain_stats[domain]['last_visit_time']:
                    domain_stats[domain]['last_visit_time'] = record['last_visit_time']
            else:
                domain_stats[domain] = {
                    'domain': domain,
                    'url': record['url'],
                    'title': record['title'],
                    'visit_count': record['visit_count'],
                    'last_visit_time': record['last_visit_time'],
                    'browser': record['browser']
                }
        
        # 按总访问次数排序
        sorted_domains = sorted(
            domain_stats.values(),
            key=lambda x: x['visit_count'],
            reverse=True
        )
        
        return sorted_domains[:limit]
    
    def get_browser(self, browser_name: str):
        """
        获取指定的浏览器实例
        
        Args:
            browser_name: 浏览器名称（chrome, edge, firefox）
            
        Returns:
            浏览器实例，如果不可用则返回None
        """
        return self.browsers.get(browser_name.lower())
    
    def check_browser_available(self, browser_name: str) -> bool:
        """
        检查指定浏览器是否可用
        
        Args:
            browser_name: 浏览器名称
            
        Returns:
            是否可用
        """
        return browser_name.lower() in self.browsers
