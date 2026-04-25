"""
用户性格与生活习惯分析系统 - 主程序入口
"""

import os
import sys
import json
import argparse
from datetime import datetime
from typing import Optional, List, Dict, Any

# 添加上级目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import Config
from browser_history import BrowserHistoryManager
from analyzer import StatisticsAnalyzer, LLMAnalyzer
from analyzer.llm_analyzer import result_to_dict


def print_banner():
    """打印程序启动横幅"""
    banner = """
╔═══════════════════════════════════════════════════════════════╗
║                                                                   ║
║      用户性格与生活习惯分析系统 v1.0                              ║
║      User Personality & Lifestyle Analyzer                      ║
║                                                                   ║
║      基于浏览器浏览记录和大模型的智能分析工具                      ║
║                                                                   ║
╚═══════════════════════════════════════════════════════════════╝
"""
    print(banner)


def parse_arguments():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(
        description='用户性格与生活习惯分析系统 - 基于浏览器浏览记录的智能分析工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  python main.py                              # 使用默认配置运行
  python main.py --days 7                     # 分析最近7天的数据
  python main.py --browsers chrome,edge       # 只分析Chrome和Edge
  python main.py --use-api                     # 使用实际的大模型API
  python main.py --output ./results            # 指定输出目录
        """
    )
    
    parser.add_argument(
        '--days', '-d',
        type=int,
        default=Config.HISTORY_DAYS,
        help=f'分析最近多少天的历史记录 (默认: {Config.HISTORY_DAYS})'
    )
    
    parser.add_argument(
        '--browsers', '-b',
        type=str,
        default=None,
        help='指定要分析的浏览器，多个用逗号分隔 (如: chrome,edge,firefox)'
    )
    
    parser.add_argument(
        '--use-api',
        action='store_true',
        help='使用实际的大模型API (需要配置OPENAI_API_KEY环境变量)'
    )
    
    parser.add_argument(
        '--mock',
        action='store_true',
        default=True,
        help='使用模拟模式 (默认: True，不调用实际API)'
    )
    
    parser.add_argument(
        '--output', '-o',
        type=str,
        default=Config.OUTPUT_DIR,
        help=f'输出目录 (默认: {Config.OUTPUT_DIR})'
    )
    
    parser.add_argument(
        '--format', '-f',
        type=str,
        choices=['json', 'txt', 'all'],
        default=Config.OUTPUT_FORMAT,
        help=f'输出格式 (默认: {Config.OUTPUT_FORMAT})'
    )
    
    parser.add_argument(
        '--no-save',
        action='store_true',
        help='不保存结果到文件'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='显示详细输出'
    )
    
    return parser.parse_args()


def main():
    """主函数"""
    print_banner()
    
    # 解析命令行参数
    args = parse_arguments()
    
    # 更新配置
    Config.HISTORY_DAYS = args.days
    Config.USE_MOCK_MODE = not args.use_api
    Config.OUTPUT_DIR = args.output
    Config.OUTPUT_FORMAT = args.format
    
    # 创建输出目录
    if not args.no_save:
        Config.setup_output_dir()
    
    print(f"[配置] 分析最近 {args.days} 天的数据")
    print(f"[配置] 输出目录: {args.output}")
    print(f"[配置] 分析模式: {'模拟模式' if Config.USE_MOCK_MODE else 'API模式'}")
    print()
    
    # 1. 获取浏览器历史记录
    print("=" * 60)
    print("[步骤 1/4] 正在获取浏览器历史记录...")
    print("=" * 60)
    
    manager = BrowserHistoryManager()
    available_browsers = manager.get_available_browsers()
    
    if not available_browsers:
        print("❌ 错误: 未找到可用的浏览器历史记录")
        print("请确保已安装并使用Chrome、Edge或Firefox浏览器")
        sys.exit(1)
    
    print(f"✓ 检测到可用浏览器: {', '.join(available_browsers)}")
    
    # 解析指定的浏览器
    target_browsers = None
    if args.browsers:
        target_browsers = [b.strip().lower() for b in args.browsers.split(',')]
        # 验证浏览器是否可用
        valid_browsers = []
        for b in target_browsers:
            if manager.check_browser_available(b):
                valid_browsers.append(b)
            else:
                print(f"⚠ 警告: 浏览器 '{b}' 不可用，将跳过")
        
        if not valid_browsers:
            print("❌ 错误: 指定的浏览器都不可用")
            sys.exit(1)
        
        target_browsers = valid_browsers
        print(f"✓ 将分析以下浏览器: {', '.join(target_browsers)}")
    
    # 获取历史记录
    try:
        print("\n正在读取浏览记录...")
        history_records = manager.get_all_history(
            days=args.days,
            browsers=target_browsers
        )
        
        if not history_records:
            print("⚠ 警告: 未找到任何浏览记录")
            sys.exit(0)
        
        print(f"✓ 成功获取 {len(history_records)} 条浏览记录")
        
    except Exception as e:
        print(f"❌ 读取浏览记录时出错: {e}")
        sys.exit(1)
    
    # 2. 统计分析
    print()
    print("=" * 60)
    print("[步骤 2/4] 正在进行统计分析...")
    print("=" * 60)
    
    stats_analyzer = StatisticsAnalyzer()
    profile = stats_analyzer.analyze(history_records)
    statistics_report = stats_analyzer.generate_report(profile)
    
    # 打印统计摘要
    summary = statistics_report['summary']
    print(f"\n[统计摘要]")
    print(f"  总访问次数: {summary['total_visits']}")
    print(f"  访问域名数: {summary['total_domains']}")
    print(f"  统计天数: {summary['total_days']}")
    print(f"  日均访问: {summary['avg_visits_per_day']} 次")
    print(f"  总浏览时长: {summary['total_time_spent_formatted']}")
    
    # 打印热门网站
    top_domains = statistics_report['domain_analysis']['top_by_visits'][:5]
    if top_domains:
        print(f"\n[访问最多的网站 (Top 5)]")
        for i, domain in enumerate(top_domains, 1):
            print(f"  {i}. {domain['domain']} - {domain['visit_count']} 次")
    
    # 打印主要分类
    categories = statistics_report['category_analysis']['primary_interests']
    if categories:
        print(f"\n[主要关注领域]")
        for cat in categories:
            print(f"  - {cat['category']}: {cat['visit_percentage']}%")
    
    # 3. 大模型分析
    print()
    print("=" * 60)
    print("[步骤 3/4] 正在进行大模型智能分析...")
    print("=" * 60)
    
    # 准备样本记录（最近的一些记录）
    sample_records = history_records[:Config.SAMPLE_RECORDS_LIMIT] if history_records else None
    
    llm_analyzer = LLMAnalyzer(
        api_key=Config.OPENAI_API_KEY,
        model=Config.LLM_MODEL
    )
    
    try:
        llm_result = llm_analyzer.analyze(
            statistics_report=statistics_report,
            sample_records=sample_records,
            use_mock=Config.USE_MOCK_MODE
        )
        
        print(f"\n[大模型分析摘要]")
        print(f"\n{llm_result.summary}")
        
        # 打印性格分析
        print(f"\n[性格特征分析]")
        if llm_result.personality.introversion_extroversion:
            print(f"  内向/外向倾向: {llm_result.personality.introversion_extroversion}")
        if llm_result.personality.thinking_feeling:
            print(f"  思考/情感倾向: {llm_result.personality.thinking_feeling}")
        if llm_result.personality.judging_perceiving:
            print(f"  判断/知觉倾向: {llm_result.personality.judging_perceiving}")
        if llm_result.personality.openness:
            print(f"  开放性: {llm_result.personality.openness}")
        if llm_result.personality.conscientiousness:
            print(f"  尽责性: {llm_result.personality.conscientiousness}")
        
        # 打印兴趣领域
        if llm_result.interests:
            print(f"\n[兴趣领域分析]")
            for i, interest in enumerate(llm_result.interests, 1):
                confidence_pct = int(interest.confidence * 100)
                print(f"\n  {i}. {interest.name} (置信度: {confidence_pct}%)")
                print(f"     描述: {interest.description}")
                if interest.evidence:
                    print(f"     证据: {', '.join(interest.evidence)}")
        
        # 打印建议
        if llm_result.recommendations:
            print(f"\n[个性化建议]")
            for i, rec in enumerate(llm_result.recommendations, 1):
                print(f"  {i}. {rec}")
        
        # 打印风险提示
        if llm_result.risk_warnings:
            print(f"\n[风险提示]")
            for i, warning in enumerate(llm_result.risk_warnings, 1):
                print(f"  {i}. {warning}")
        
    except Exception as e:
        print(f"❌ 大模型分析时出错: {e}")
        import traceback
        traceback.print_exc()
        llm_result = None
    
    # 4. 保存结果
    print()
    print("=" * 60)
    print("[步骤 4/4] 正在保存分析结果...")
    print("=" * 60)
    
    if not args.no_save:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # 准备完整的结果数据
        full_result = {
            'analysis_time': datetime.now().isoformat(),
            'config': {
                'days': args.days,
                'browsers': target_browsers or available_browsers,
                'mode': 'mock' if Config.USE_MOCK_MODE else 'api'
            },
            'statistics': statistics_report,
            'llm_analysis': result_to_dict(llm_result) if llm_result else None
        }
        
        # 保存JSON格式
        if args.format in ['json', 'all']:
            json_path = os.path.join(Config.OUTPUT_DIR, f'analysis_{timestamp}.json')
            try:
                with open(json_path, 'w', encoding='utf-8') as f:
                    json.dump(full_result, f, ensure_ascii=False, indent=2, default=str)
                print(f"✓ JSON报告已保存: {json_path}")
            except Exception as e:
                print(f"❌ 保存JSON报告失败: {e}")
        
        # 保存文本格式
        if args.format in ['txt', 'all']:
            txt_path = os.path.join(Config.OUTPUT_DIR, f'analysis_{timestamp}.txt')
            try:
                with open(txt_path, 'w', encoding='utf-8') as f:
                    f.write("=" * 60 + "\n")
                    f.write("用户性格与生活习惯分析报告\n")
                    f.write("=" * 60 + "\n\n")
                    f.write(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                    f.write(f"分析天数: {args.days} 天\n")
                    f.write(f"分析浏览器: {', '.join(target_browsers or available_browsers)}\n\n")
                    
                    # 统计摘要
                    f.write("【统计摘要】\n")
                    f.write("-" * 40 + "\n")
                    f.write(f"总访问次数: {summary['total_visits']}\n")
                    f.write(f"访问域名数: {summary['total_domains']}\n")
                    f.write(f"统计天数: {summary['total_days']}\n")
                    f.write(f"日均访问: {summary['avg_visits_per_day']} 次\n")
                    f.write(f"总浏览时长: {summary['total_time_spent_formatted']}\n\n")
                    
                    # 大模型分析
                    if llm_result:
                        f.write("【大模型分析摘要】\n")
                        f.write("-" * 40 + "\n")
                        f.write(f"{llm_result.summary}\n\n")
                        
                        f.write("【性格特征分析】\n")
                        f.write("-" * 40 + "\n")
                        if llm_result.personality.introversion_extroversion:
                            f.write(f"内向/外向倾向: {llm_result.personality.introversion_extroversion}\n")
                        if llm_result.personality.thinking_feeling:
                            f.write(f"思考/情感倾向: {llm_result.personality.thinking_feeling}\n")
                        if llm_result.personality.judging_perceiving:
                            f.write(f"判断/知觉倾向: {llm_result.personality.judging_perceiving}\n")
                        if llm_result.personality.openness:
                            f.write(f"开放性: {llm_result.personality.openness}\n")
                        if llm_result.personality.conscientiousness:
                            f.write(f"尽责性: {llm_result.personality.conscientiousness}\n")
                        if llm_result.personality.emotional_stability:
                            f.write(f"情绪稳定性: {llm_result.personality.emotional_stability}\n")
                        if llm_result.personality.agreeableness:
                            f.write(f"宜人性: {llm_result.personality.agreeableness}\n")
                        f.write("\n")
                        
                        f.write("【生活习惯分析】\n")
                        f.write("-" * 40 + "\n")
                        if llm_result.lifestyle.work_life_balance:
                            f.write(f"工作生活平衡: {llm_result.lifestyle.work_life_balance}\n")
                        if llm_result.lifestyle.tech_savviness:
                            f.write(f"科技熟练度: {llm_result.lifestyle.tech_savviness}\n")
                        if llm_result.lifestyle.learning_attitude:
                            f.write(f"学习态度: {llm_result.lifestyle.learning_attitude}\n")
                        if llm_result.lifestyle.entertainment_preference:
                            f.write(f"娱乐偏好: {llm_result.lifestyle.entertainment_preference}\n")
                        if llm_result.lifestyle.shopping_habits:
                            f.write(f"购物习惯: {llm_result.lifestyle.shopping_habits}\n")
                        if llm_result.lifestyle.health_awareness:
                            f.write(f"健康意识: {llm_result.lifestyle.health_awareness}\n")
                        if llm_result.lifestyle.social_engagement:
                            f.write(f"社交活跃度: {llm_result.lifestyle.social_engagement}\n")
                        f.write("\n")
                        
                        if llm_result.interests:
                            f.write("【兴趣领域分析】\n")
                            f.write("-" * 40 + "\n")
                            for i, interest in enumerate(llm_result.interests, 1):
                                confidence_pct = int(interest.confidence * 100)
                                f.write(f"\n{i}. {interest.name} (置信度: {confidence_pct}%)\n")
                                f.write(f"   描述: {interest.description}\n")
                                if interest.evidence:
                                    f.write(f"   证据: {', '.join(interest.evidence)}\n")
                            f.write("\n")
                        
                        if llm_result.recommendations:
                            f.write("【个性化建议】\n")
                            f.write("-" * 40 + "\n")
                            for i, rec in enumerate(llm_result.recommendations, 1):
                                f.write(f"{i}. {rec}\n")
                            f.write("\n")
                        
                        if llm_result.risk_warnings:
                            f.write("【风险提示】\n")
                            f.write("-" * 40 + "\n")
                            for i, warning in enumerate(llm_result.risk_warnings, 1):
                                f.write(f"{i}. {warning}\n")
                
                print(f"✓ 文本报告已保存: {txt_path}")
            except Exception as e:
                print(f"❌ 保存文本报告失败: {e}")
    
    print()
    print("=" * 60)
    print("分析完成！")
    print("=" * 60)
    
    if not args.no_save:
        print(f"\n报告已保存到: {Config.OUTPUT_DIR}")
    
    print("\n感谢使用用户性格与生活习惯分析系统！")


if __name__ == '__main__':
    main()
