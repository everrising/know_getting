"""
浏览器历史记录爬取模块
支持 Chrome、Edge、Firefox 等主流浏览器
"""

from .chrome import ChromeHistory
from .edge import EdgeHistory
from .firefox import FirefoxHistory
from .manager import BrowserHistoryManager

__all__ = ['ChromeHistory', 'EdgeHistory', 'FirefoxHistory', 'BrowserHistoryManager']
