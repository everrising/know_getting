"""
辅助工具函数模块
包含时间处理、URL解析、文件操作等通用功能
"""

import os
import shutil
import tempfile
from urllib.parse import urlparse
from datetime import datetime, timedelta
from typing import Optional, Dict, List
import re


# 网站分类映射表
WEBSITE_CATEGORIES = {
    '搜索引擎': [
        'google.com', 'baidu.com', 'bing.com', 'yahoo.com', 'duckduckgo.com',
        'sogou.com', 'so.com', 'yandex.com', 'ask.com', 'aol.com'
    ],
    '社交媒体': [
        'facebook.com', 'twitter.com', 'instagram.com', 'linkedin.com',
        'weibo.com', 'qq.com', 'weixin.qq.com', 'zhihu.com', 'douban.com',
        'reddit.com', 'pinterest.com', 'tiktok.com', 'snapchat.com',
        'xiaohongshu.com', 'bilibili.com', 'tieba.baidu.com'
    ],
    '新闻媒体': [
        'news.qq.com', 'news.163.com', 'news.sina.com.cn', 'sohu.com',
        'ifeng.com', 'thepaper.cn', 'guancha.cn', 'caixin.com',
        'nytimes.com', 'bbc.com', 'cnn.com', 'reuters.com', 'apnews.com',
        'bloomberg.com', 'wsj.com', 'ft.com', 'economist.com', 'huxiu.com',
        '36kr.com', 'ithome.com', 'csdn.net', 'oschina.net', 'infoq.com'
    ],
    '视频娱乐': [
        'youtube.com', 'netflix.com', 'hulu.com', 'disneyplus.com',
        'youku.com', 'iqiyi.com', 'tencent.com', 'mgtv.com', 'pptv.com',
        'bilibili.com', 'acfun.cn', 'douyin.com', 'kuaishou.com',
        'twitch.tv', 'vimeo.com', 'dailymotion.com'
    ],
    '购物电商': [
        'amazon.com', 'ebay.com', 'alibaba.com', 'taobao.com', 'tmall.com',
        'jd.com', 'pinduoduo.com', 'suning.com', 'gome.com.cn', 'vip.com',
        'dangdang.com', 'kaola.com', 'xiaomiyoupin.com', 'jd.hk',
        'walmart.com', 'target.com', 'bestbuy.com', 'flipkart.com'
    ],
    '教育学习': [
        'edu.cn', 'xuexi.cn', 'coursera.org', 'udemy.com', 'edx.org',
        'khanacademy.org', 'open.163.com', 'study.163.com', 'tencentke.com',
        'hujiang.com', 'putclub.com', 'icourse163.org', 'xuetangx.com',
        'zhihuishu.com', 'chaoxing.com', 'mooc.cn', 'classcentral.com'
    ],
    '技术开发': [
        'github.com', 'gitlab.com', 'stackoverflow.com', 'developer.mozilla.org',
        'w3schools.com', 'w3cschool.cn', 'runoob.com', '菜鸟教程',
        'csdn.net', 'segmentfault.com', 'oschina.net', 'v2ex.com',
        '掘金', 'juejin.cn', 'learnku.com', 'php.cn', 'python.org',
        'nodejs.org', 'reactjs.org', 'vuejs.org', 'angular.io',
        'docker.com', 'kubernetes.io', 'aws.amazon.com', 'azure.microsoft.com',
        'cloud.tencent.com', 'aliyun.com', 'huaweicloud.com'
    ],
    '金融理财': [
        'eastmoney.com', 'stockstar.com', 'hexun.com', 'jrj.com',
        '10jqka.com.cn', 'gupiao.baidu.com', 'xueqiu.com', 'tongdaxin.com',
        'investopedia.com', 'bloomberg.com', 'marketwatch.com', 'cnbc.com',
        '支付宝', 'alipay.com', 'weixin.qq.com', 'paypal.com',
        '招商银行', 'cmbchina.com', '工商银行', 'icbc.com.cn',
        '建设银行', 'ccb.com', '中国银行', 'boc.cn'
    ],
    '旅游出行': [
        'ctrip.com', 'qunar.com', 'elong.com', 'agoda.com', 'booking.com',
        'airbnb.com', 'tripadvisor.com', 'mafengwo.cn', 'qyer.com',
        'fliggy.com', '12306.cn', 'csair.com', 'airchina.com.cn',
        'hnair.com', 'springairlines.com', 'mtr.com.hk', '地铁'
    ],
    '医疗健康': [
        '120ask.com', '39.net', 'dxy.cn', 'haodf.com', 'guahao.com',
        'nhc.gov.cn', 'mayoclinic.org', 'webmd.com', 'healthline.com',
        'medlineplus.gov', 'pubmed.ncbi.nlm.nih.gov', 'nature.com',
        'science.org', 'nejm.org', 'thelancet.com'
    ],
    '游戏娱乐': [
        'steam.com', 'epicgames.com', 'store.steampowered.com', 'origin.com',
        'uplay.com', 'battlenet.com.cn', 'lol.qq.com', 'dota2.com',
        'csgo.com', 'valorant.com', 'pubg.com', 'fortnite.com',
        'minecraft.net', 'roblox.com', '4399.com', '7k7k.com',
        '17173.com', 'games.sina.com.cn', 'game.qq.com', '网易游戏'
    ],
    '音乐音频': [
        'music.163.com', 'qqmusic.qq.com', 'kugou.com', 'kuwo.cn',
        'xiami.com', 'spotify.com', 'apple.com', 'music.amazon.com',
        'pandora.com', 'iheart.com', 'soundcloud.com', 'bandcamp.com'
    ],
    '工具服务': [
        'translate.google.com', 'deepl.com', 'baidu.com', 'youdao.com',
        'dict.cn', 'iciba.com', 'maps.google.com', 'map.baidu.com',
        'amap.com', 'weather.com', 'weather.com.cn', '12306.cn',
        'mail.qq.com', 'mail.163.com', 'gmail.com', 'outlook.com',
        'office.com', 'docs.google.com', 'notion.so', 'evernote.com'
    ]
}


def extract_domain(url: str) -> str:
    """
    从URL中提取主域名
    
    Args:
        url: 完整的URL地址
        
    Returns:
        提取的主域名，如果提取失败则返回空字符串
    """
    try:
        # 添加协议头（如果没有的话）
        if not url.startswith(('http://', 'https://', 'ftp://')):
            url = 'http://' + url
        
        parsed = urlparse(url)
        netloc = parsed.netloc
        
        # 移除端口号
        if ':' in netloc:
            netloc = netloc.split(':')[0]
        
        # 提取主域名
        parts = netloc.split('.')
        if len(parts) >= 2:
            # 处理常见的二级域名情况，如 .com.cn, .co.uk 等
            if len(parts) >= 3 and (
                parts[-2] in ['com', 'net', 'org', 'gov', 'edu', 'co', 'ac', 'ne'] or
                parts[-1] in ['cn', 'jp', 'kr', 'uk', 'au', 'ca', 'de', 'fr', 'it', 'es', 'br', 'in', 'ru']
            ):
                return '.'.join(parts[-3:])
            else:
                return '.'.join(parts[-2:])
        else:
            return netloc
    except Exception:
        return ''


def categorize_website(domain: str) -> str:
    """
    根据域名对网站进行分类
    
    Args:
        domain: 网站域名
        
    Returns:
        网站分类名称，如果无法分类则返回"其他"
    """
    if not domain:
        return '其他'
    
    # 遍历所有分类
    for category, domains in WEBSITE_CATEGORIES.items():
        for cat_domain in domains:
            # 检查域名是否匹配（支持子域名匹配）
            if domain.endswith(cat_domain) or cat_domain.endswith(domain):
                return category
    
    return '其他'


def format_timestamp(timestamp) -> str:
    """
    格式化时间戳为可读字符串
    
    Args:
        timestamp: 可以是datetime对象、时间戳数字等
        
    Returns:
        格式化的时间字符串
    """
    if isinstance(timestamp, datetime):
        return timestamp.strftime('%Y-%m-%d %H:%M:%S')
    elif isinstance(timestamp, (int, float)):
        try:
            return datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d %H:%M:%S')
        except:
            return str(timestamp)
    else:
        return str(timestamp)


def safe_copy_file(source_path: str, dest_dir: str = None) -> Optional[str]:
    """
    安全复制文件（处理文件被锁定的情况）
    
    Args:
        source_path: 源文件路径
        dest_dir: 目标目录，如果为None则创建临时目录
        
    Returns:
        复制后的文件路径，如果失败则返回None
    """
    try:
        if not os.path.exists(source_path):
            return None
        
        # 创建目标目录
        if dest_dir is None:
            dest_dir = tempfile.mkdtemp()
        elif not os.path.exists(dest_dir):
            os.makedirs(dest_dir)
        
        # 生成目标文件名
        filename = os.path.basename(source_path)
        dest_path = os.path.join(dest_dir, filename)
        
        # 复制文件
        shutil.copy2(source_path, dest_path)
        
        return dest_path
    except Exception as e:
        print(f"复制文件失败: {e}")
        return None


def calculate_time_spent(records: List[Dict], threshold_seconds: int = 1800) -> Dict[str, float]:
    """
    根据浏览记录估算用户在各网站的停留时间
    
    算法说明：
    - 假设用户在点击下一个链接前的时间为当前页面的停留时间
    - 如果两次访问间隔超过阈值（默认30分钟），则不计入停留时间
    - 返回各域名的总停留时间（秒）
    
    Args:
        records: 浏览记录列表，按时间排序
        threshold_seconds: 最大间隔阈值（秒）
        
    Returns:
        各域名的停留时间字典 {域名: 秒数}
    """
    time_spent = {}
    
    if not records or len(records) < 2:
        return time_spent
    
    # 确保记录按时间排序
    sorted_records = sorted(
        records,
        key=lambda x: x.get('visit_time') or datetime.min
    )
    
    for i in range(len(sorted_records) - 1):
        current_record = sorted_records[i]
        next_record = sorted_records[i + 1]
        
        current_time = current_record.get('visit_time')
        next_time = next_record.get('visit_time')
        current_domain = current_record.get('domain', '')
        
        if current_time and next_time and current_domain:
            time_diff = (next_time - current_time).total_seconds()
            
            # 如果时间差在合理范围内，则计入停留时间
            if 0 < time_diff <= threshold_seconds:
                if current_domain in time_spent:
                    time_spent[current_domain] += time_diff
                else:
                    time_spent[current_domain] = time_diff
    
    return time_spent


def format_duration(seconds: float) -> str:
    """
    将秒数格式化为可读的时长字符串
    
    Args:
        seconds: 秒数
        
    Returns:
        格式化的时长字符串，如 "2小时30分钟"
    """
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    remaining_seconds = int(seconds % 60)
    
    parts = []
    if hours > 0:
        parts.append(f"{hours}小时")
    if minutes > 0:
        parts.append(f"{minutes}分钟")
    if remaining_seconds > 0 and hours == 0:
        parts.append(f"{remaining_seconds}秒")
    
    if not parts:
        return "0秒"
    
    return ''.join(parts)


def is_work_time(dt: datetime = None) -> bool:
    """
    判断指定时间是否为工作时间（周一至周五 9:00-18:00）
    
    Args:
        dt: 时间点，如果为None则使用当前时间
        
    Returns:
        是否为工作时间
    """
    if dt is None:
        dt = datetime.now()
    
    # 周一至周五 (0-4)
    is_weekday = 0 <= dt.weekday() <= 4
    
    # 9:00 - 18:00
    is_work_hour = 9 <= dt.hour < 18
    
    return is_weekday and is_work_hour


def get_time_of_day(dt: datetime = None) -> str:
    """
    获取一天中的时间段
    
    Args:
        dt: 时间点，如果为None则使用当前时间
        
    Returns:
        时间段名称：凌晨、早晨、上午、中午、下午、傍晚、晚上、深夜
    """
    if dt is None:
        dt = datetime.now()
    
    hour = dt.hour
    
    if 0 <= hour < 5:
        return '凌晨'
    elif 5 <= hour < 8:
        return '早晨'
    elif 8 <= hour < 11:
        return '上午'
    elif 11 <= hour < 13:
        return '中午'
    elif 13 <= hour < 17:
        return '下午'
    elif 17 <= hour < 19:
        return '傍晚'
    elif 19 <= hour < 23:
        return '晚上'
    else:
        return '深夜'


def extract_keywords_from_url(url: str) -> List[str]:
    """
    从URL中提取可能的关键词
    
    Args:
        url: URL地址
        
    Returns:
        关键词列表
    """
    keywords = []
    
    try:
        parsed = urlparse(url)
        
        # 从路径和查询参数中提取
        path_parts = parsed.path.strip('/').split('/')
        query_params = parsed.query
        
        # 分析路径部分
        for part in path_parts:
            # 跳过纯数字和太短的片段
            if part and not part.isdigit() and len(part) > 2:
                # 尝试拆分驼峰命名和下划线命名
                words = re.split(r'[-_]', part)
                for word in words:
                    if word and len(word) > 2:
                        # 拆分驼峰
                        camel_parts = re.findall(r'[A-Z]?[a-z]+|[A-Z]+(?=[A-Z]|$)', word)
                        keywords.extend([p.lower() for p in camel_parts if len(p) > 2])
        
        # 分析搜索关键词
        search_params = ['q', 'query', 'search', 'keyword', 'wd', 'word', 'key']
        import urllib.parse as up
        if query_params:
            params = up.parse_qs(query_params)
            for param_name in search_params:
                if param_name in params:
                    for value in params[param_name]:
                        if value:
                            # 按空格和特殊字符拆分
                            search_words = re.split(r'[\s\+\-_&\.,;!?]+', value)
                            keywords.extend([w.lower() for w in search_words if w and len(w) > 1])
    
    except Exception:
        pass
    
    # 去重
    return list(set(keywords))
