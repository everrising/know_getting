"""
配置文件
包含项目的所有可配置参数
"""

import os
from typing import List, Optional


class Config:
    """配置类"""
    
    # 浏览器历史记录配置
    HISTORY_DAYS: int = 30  # 默认获取最近30天的历史记录
    SAMPLE_RECORDS_LIMIT: int = 50  # 提供给大模型的样本记录数量
    
    # 分析配置
    TOP_DOMAINS_LIMIT: int = 20  # 统计时的域名数量限制
    TOP_KEYWORDS_LIMIT: int = 50  # 统计时的关键词数量限制
    TIME_SPENT_THRESHOLD: int = 1800  # 停留时间计算阈值（秒），超过则不计入
    
    # 大模型配置
    LLM_MODEL: str = "gpt-3.5-turbo"  # 默认使用的模型
    LLM_TEMPERATURE: float = 0.7  # 温度参数
    LLM_MAX_TOKENS: int = 4000  # 最大token数
    USE_MOCK_MODE: bool = True  # 是否使用模拟模式（不实际调用API）
    
    # API配置
    OPENAI_API_KEY: Optional[str] = os.environ.get('OPENAI_API_KEY')
    OPENAI_BASE_URL: Optional[str] = os.environ.get('OPENAI_BASE_URL')
    
    # 网站分类配置（可以在这里添加自定义分类）
    CUSTOM_CATEGORIES: dict = {}
    
    # 输出配置
    OUTPUT_DIR: str = os.path.join(os.path.dirname(__file__), 'output')
    OUTPUT_FORMAT: str = 'json'  # 支持 json, txt
    SAVE_HISTORY: bool = True  # 是否保存原始历史记录
    SAVE_REPORT: bool = True  # 是否保存分析报告
    
    # 工作时间配置
    WORK_START_HOUR: int = 9
    WORK_END_HOUR: int = 18
    WORK_DAYS: List[int] = [0, 1, 2, 3, 4]  # 周一到周五
    
    @classmethod
    def setup_output_dir(cls):
        """创建输出目录"""
        if not os.path.exists(cls.OUTPUT_DIR):
            os.makedirs(cls.OUTPUT_DIR)
    
    @classmethod
    def update_from_env(cls):
        """从环境变量更新配置"""
        # 读取环境变量中的配置
        env_mapping = {
            'HISTORY_DAYS': int,
            'SAMPLE_RECORDS_LIMIT': int,
            'TOP_DOMAINS_LIMIT': int,
            'TOP_KEYWORDS_LIMIT': int,
            'TIME_SPENT_THRESHOLD': int,
            'LLM_MODEL': str,
            'LLM_TEMPERATURE': float,
            'LLM_MAX_TOKENS': int,
            'USE_MOCK_MODE': lambda x: x.lower() in ('true', '1', 'yes'),
            'OPENAI_API_KEY': str,
            'OPENAI_BASE_URL': str,
            'OUTPUT_DIR': str,
            'OUTPUT_FORMAT': str,
            'SAVE_HISTORY': lambda x: x.lower() in ('true', '1', 'yes'),
            'SAVE_REPORT': lambda x: x.lower() in ('true', '1', 'yes'),
            'WORK_START_HOUR': int,
            'WORK_END_HOUR': int,
        }
        
        for env_name, converter in env_mapping.items():
            env_value = os.environ.get(env_name)
            if env_value is not None:
                try:
                    setattr(cls, env_name, converter(env_value))
                except (ValueError, TypeError):
                    pass


# 初始化时更新配置
Config.update_from_env()
