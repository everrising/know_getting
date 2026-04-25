# 用户性格与生活习惯分析系统

> 基于浏览器浏览记录和大模型的智能用户行为分析工具

## 📋 项目简介

这是一个基于Python和大模型的用户行为分析系统，通过爬取和分析用户的浏览器浏览记录，从而推断用户的性格特征、生活习惯和兴趣爱好。

### 核心功能

1. **浏览器历史记录爬取** - 支持 Chrome、Edge、Firefox 三大主流浏览器
2. **多维度统计分析** - 访问频率、时间分布、网站分类、关键词提取等
3. **大模型智能分析** - 基于LLM的深度性格分析、生活习惯评估、兴趣领域识别

---

## 🏗️ 项目结构

```
preference/
├── __init__.py           # 项目初始化文件
├── config.py               # 配置文件
├── main.py                 # 主程序入口
├── requirements.txt        # 依赖文件
├── README.md              # 项目文档
├── browser_history/       # 浏览器历史记录模块
│   ├── __init__.py
│   ├── chrome.py         # Chrome浏览器支持
│   ├── edge.py           # Edge浏览器支持
│   ├── firefox.py        # Firefox浏览器支持
│   └── manager.py         # 统一管理器
├── analyzer/              # 数据分析模块
│   ├── __init__.py
│   ├── statistics.py       # 统计分析器
│   └── llm_analyzer.py      # 大模型分析器
└── utils/                 # 工具模块
    ├── __init__.py
    └── helpers.py         # 辅助函数
```

---

## 🚀 快速开始

### 环境要求

- Python 3.8+
- Windows / macOS / Linux

### 安装步骤

1. **克隆或下载项目**

```bash
cd d:\pythonproject\preference
```

2. **创建虚拟环境（推荐）**

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

3. **安装依赖**

```bash
pip install -r requirements.txt
```

### 基本使用

#### 方式一：默认模式（模拟分析，不调用API）

```bash
python main.py
```

这将：
- 自动检测可用的浏览器
- 获取最近30天的浏览记录
- 进行统计分析
- 使用模拟模式进行大模型分析（无需API密钥）

#### 方式二：指定分析天数

```bash
# 分析最近7天的数据
python main.py --days 7

# 分析最近90天的数据
python main.py -d 90
```

#### 方式三：指定浏览器

```bash
# 只分析Chrome
python main.py --browsers chrome

# 分析Chrome和Edge
python main.py --browsers chrome,edge
```

#### 方式四：使用实际大模型API

```bash
# 设置API密钥（Windows）
set OPENAI_API_KEY=your-api-key-here

# 设置API密钥（macOS/Linux）
export OPENAI_API_KEY=your-api-key-here

# 使用API模式运行
python main.py --use-api
```

#### 方式五：完整参数示例

```bash
python main.py \
    --days 30 \
    --browsers chrome,edge,firefox \
    --output ./results \
    --format all \
    --verbose
```

---

## 📊 功能详解

### 1. 浏览器历史记录爬取

#### 支持的浏览器

| 浏览器 | Windows | macOS | Linux |
|--------|---------|-------|-------|
| Chrome | ✅ | ✅ | ✅ |
| Edge | ✅ | ✅ | ✅ |
| Firefox | ✅ | ✅ | ✅ |

#### 数据提取的信息

- **URL** - 访问的完整网址
- **标题** - 网页标题
- **访问时间** - 精确到秒的时间戳
- **访问次数** - 该URL的总访问次数
- **域名** - 提取的主域名
- **浏览器** - 来源浏览器

#### 工作原理

由于浏览器运行时会锁定历史记录数据库，程序会：
1. 自动定位浏览器历史记录文件位置
2. 将数据库文件复制到临时目录
3. 从副本中读取数据
4. 分析完成后清理临时文件

### 2. 统计分析功能

#### 基础统计

- 总访问次数
- 访问域名数量
- 统计周期（天数）
- 日均访问量
- 总浏览时长估算

#### 域名分析

- **按访问次数排序的热门网站
- **按停留时间排序的网站
- **域名访问频率统计

#### 网站分类

系统内置15+网站分类：

| 分类 | 示例网站 |
|------|-----------|
| 搜索引擎 | Google, 百度, Bing |
| 社交媒体 | 微信, 微博, 知乎, Facebook |
| 新闻媒体 | 腾讯新闻, 网易新闻, 36氪 |
| 视频娱乐 | 抖音, B站, YouTube, Netflix |
| 购物电商 | 淘宝, 京东, 拼多多, Amazon |
| 教育学习 | Coursera, 网易云课堂, MOOC |
| 技术开发 | GitHub, StackOverflow, CSDN |
| 金融理财 | 东方财富, 雪球, 支付宝 |
| 旅游出行 | 携程, 飞猪, 12306 |
| 医疗健康 | 丁香园, 好大夫在线 |
| 游戏娱乐 | Steam, 网易游戏, 腾讯游戏 |
| 音乐音频 | 网易云音乐, QQ音乐 |
| 工具服务 | 翻译, 地图, 天气, 邮箱 |

#### 时间模式分析

- **小时分布** - 一天中各小时的访问量
- **星期分布** - 一周中各天的访问量
- **时间段分布** - 凌晨、早晨、上午、中午、下午、傍晚、晚上、深夜
- **工作/非工作时间** - 工作时间（周一至周五 9:00-18:00）vs 非工作时间

#### 关键词提取

- 从URL路径和查询参数中提取关键词
- 支持搜索关键词识别（如 `?q=xxx`, `?wd=xxx`）
- 自动拆分驼峰命名和下划线命名

### 3. 大模型智能分析

#### 分析维度

##### 性格特征分析（参考MBTI和大五人格）

| 维度 | 分析依据 |
|------|---------|
| 内向/外向 | 社交网站使用频率、互动类网站访问 |
| 思考/情感 | 内容偏好（理性分析 vs 情感内容） |
| 判断/知觉 | 访问时间规律性、计划类网站使用 |
| 开放性 | 内容多样性、探索类网站访问 |
| 尽责性 | 工作相关网站、学习类网站使用 |
| 情绪稳定性 | 心理健康相关网站、内容类型 |
| 宜人性 | 社交互动方式、帮助类网站使用 |

##### 生活习惯分析

| 维度 | 分析内容 |
|------|---------|
| 工作生活平衡 | 工作时间与非工作时间的访问模式 |
| 科技熟练度 | 技术网站、开发工具的使用频率 |
| 学习态度 | 教育类网站、知识平台的访问情况 |
| 娱乐偏好 | 视频、游戏、社交媒体的使用模式 |
| 购物习惯 | 电商网站访问频率、时间分布 |
| 健康意识 | 医疗健康类网站访问情况 |
| 社交活跃度 | 社交媒体使用频率、互动类型 |

##### 兴趣领域识别

- 自动识别用户最关注的3-5个兴趣领域
- 为每个领域提供：
  - 领域名称
  - 置信度评分（0-1）
  - 证据支持
  - 详细描述

##### 个性化建议

基于用户行为模式提供：
- 内容推荐方向
- 生活习惯建议
- 时间管理建议
- 学习提升建议

##### 风险提示

- 过度使用某些类型网站的风险
- 工作生活失衡的可能性
- 信息茧房风险（内容多样性不足）

#### 提示词系统

系统内置了精心设计的提示词：

**系统提示词** - 定义大模型的角色和任务：

> 你是一位专业的用户行为分析师和心理学家，擅长通过分析用户的网络浏览行为来推断其性格特征、生活习惯和兴趣爱好。

**分析原则**：
- 基于事实：所有推断必须有数据支持
- 保持客观：不进行价值判断
- 考虑上下文：结合访问时间、频率、内容类型综合分析
- 给出置信度：对不确定的推断要说明可能性程度

#### 模拟模式 vs API模式

| 特性 | 模拟模式 | API模式 |
|--------|---------|---------|
| 是否需要API密钥 | ❌ 不需要 | ✅ 需要 |
| 分析质量 | 基于规则的智能推断 | 大模型深度分析 |
| 适用场景 | 测试、演示、无API时 | 生产环境、深度分析 |
| 运行速度 | 极快 | 取决于API响应 |
| 费用 | 免费 | 需支付API费用 |

---

## ⚙️ 配置说明

### 环境变量配置

可以通过环境变量来配置系统：

```bash
# Windows
set OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxx
set OPENAI_BASE_URL=https://api.openai.com/v1
set HISTORY_DAYS=30
set USE_MOCK_MODE=True

# macOS/Linux
export OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxx
export OPENAI_BASE_URL=https://api.openai.com/v1
export HISTORY_DAYS=30
export USE_MOCK_MODE=True
```

### 配置文件说明

`config.py` 中包含所有可配置参数：

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `HISTORY_DAYS` | 30 | 分析最近多少天的历史记录 |
| `SAMPLE_RECORDS_LIMIT` | 50 | 提供给大模型的样本记录数 |
| `TOP_DOMAINS_LIMIT` | 20 | 统计时的域名数量限制 |
| `TIME_SPENT_THRESHOLD` | 1800 | 停留时间计算阈值（秒） |
| `LLM_MODEL` | "gpt-3.5-turbo" | 使用的大模型 |
| `USE_MOCK_MODE` | True | 是否使用模拟模式 |
| `OUTPUT_DIR` | "./output" | 输出目录 |
| `OUTPUT_FORMAT` | "json" | 输出格式（json/txt/all） |

---

## 📁 输出格式

### JSON格式

分析结果会保存为结构化的JSON文件，包含：

```json
{
  "analysis_time": "2026-04-25T15:30:00",
  "config": {
    "days": 30,
    "browsers": ["chrome", "edge"],
    "mode": "mock"
  },
  "statistics": {
    "summary": {...},
    "domain_analysis": {...},
    "category_analysis": {...},
    "time_analysis": {...},
    "keyword_analysis": {...},
    "browser_analysis": {...}
  },
  "llm_analysis": {
    "summary": "...",
    "personality": {...},
    "lifestyle": {...},
    "interests": [...],
    "recommendations": [...],
    "risk_warnings": [...]
  }
}
```

### 文本格式

同时生成易读的文本报告，包含：

- 统计摘要
- 大模型分析摘要
- 性格特征分析
- 生活习惯分析
- 兴趣领域分析
- 个性化建议
- 风险提示

---

## 🔧 高级用法

### 作为模块使用

可以将系统作为Python模块导入使用：

```python
from browser_history import BrowserHistoryManager
from analyzer import StatisticsAnalyzer, LLMAnalyzer
from config import Config

# 1. 获取历史记录
manager = BrowserHistoryManager()
print(f"可用浏览器: {manager.get_available_browsers()}")

history = manager.get_all_history(days=30)
print(f"获取到 {len(history)} 条记录")

# 2. 统计分析
stats_analyzer = StatisticsAnalyzer()
profile = stats_analyzer.analyze(history)
report = stats_analyzer.generate_report(profile)

# 3. 大模型分析
llm_analyzer = LLMAnalyzer(use_mock=True)
result = llm_analyzer.analyze(report, history[:50])

# 4. 查看结果
print(f"摘要: {result.summary}")
print(f"主要兴趣: {[i.name for i in result.interests]}")
```

### 自定义网站分类

可以在 `config.py` 中添加自定义分类：

```python
Config.CUSTOM_CATEGORIES = {
    '我的分类': [
        'example.com',
        'mysite.org'
    ]
}
```

### 扩展浏览器支持

可以通过继承基类来添加新的浏览器支持：

```python
from browser_history.chrome import ChromeHistory

class MyBrowserHistory(ChromeHistory):
    DEFAULT_PATHS = {
        'windows': r'path\to\history',
        'mac': 'path/to/history',
        'linux': 'path/to/history'
    }
```

---

## ⚠️ 注意事项

### 隐私保护

1. **数据仅在本地处理** - 所有浏览记录数据仅在您的本地计算机上处理
2. **模拟模式不发送数据** - 默认的模拟模式完全在本地运行，不会向任何服务器发送数据
3. **API模式需注意** - 使用实际API时，统计摘要会发送给大模型服务商（不包含完整URL等敏感信息）
4. **自行负责数据安全** - 请妥善保管分析结果文件，避免泄露个人隐私

### 已知限制

1. **浏览器兼容性**
   - 浏览器必须完全关闭才能读取历史记录（某些浏览器可能在后台运行）
   - 某些企业版浏览器可能有自定义的历史记录存储位置
   - Firefox的配置文件路径可能因版本而异

2. **数据准确性**
   - 停留时间是估算值，基于相邻访问的时间差
   - 无法获取精确的页面停留时间（浏览器不跟踪鼠标活动等）
   - 网站分类基于域名匹配，可能存在误分类

3. **分析局限性**
   - 仅基于浏览行为，无法获取：
     - 实际页面内容（需要爬取网页内容）
     - 用户在页面上的具体操作
     - 隐私浏览模式的记录

### 浏览器锁定问题

如果浏览器正在运行，历史记录数据库会被锁定。解决方法：

1. **完全关闭浏览器** - 包括后台进程
2. **Windows任务管理器** - 结束所有浏览器进程
3. **等待几秒钟** - 让系统释放文件锁

---

## 🐛 常见问题

### Q1: 提示"未找到可用的浏览器历史记录"

**可能原因：**
- 浏览器正在运行，数据库被锁定
- 浏览器未安装或从未使用过
- 浏览器配置文件位置非标准位置

**解决方法：**
1. 完全关闭浏览器（包括后台进程）
2. 检查浏览器是否正常使用过（访问过一些网站）
3. 手动指定历史记录文件路径

### Q2: 使用API模式下分析结果不够准确

**可能原因：**
- 历史记录数量太少（建议至少100条以上）
- 统计周期太短（建议至少7天）
- 浏览行为本身不够典型

**解决方法：**
1. 增加分析天数 `--days 90`
2. 确保浏览器使用多个浏览器的数据
3. 检查是否有足够的多样化浏览行为

### Q3: 如何查看更深度分析？

**建议：**
1. 使用更长的统计周期（30-90天）
2. 合并多个浏览器的数据
3. 使用实际的大模型API（而非模拟模式）
4. 尝试不同的模型（如 `gpt-4` 获得更深入分析）

### Q4: 支持哪些大模型？

目前内置支持OpenAI兼容的API：

- OpenAI: `gpt-3.5-turbo`（推荐，性价比高）
- OpenAI: `gpt-4`（更深度分析，但更贵）
- 任何OpenAI兼容的API（需要设置 `OPENAI_BASE_URL`）

### Q5: 分析结果可以信任吗？

**重要提示：

- **仅供参考** - 所有分析都是基于行为模式的推断
- **不是诊断** - 不能替代专业的心理评估
- **存在误差** - 浏览行为只是用户的一个方面

建议将分析结果作为自我了解自己的参考，而非绝对结论。

---

## 📝 更新日志

### v1.0.0 (2026-04-25)

- ✨ 初始版本发布
- ✅ 支持 Chrome、Edge、Firefox 三大浏览器
- ✅ 多维度统计分析
- ✅ 大模型智能分析（支持模拟模式和API模式）
- ✅ JSON和文本格式输出
- ✅ 命令行参数支持
- ✅ 完整的配置系统

---

## 🤝 贡献指南

欢迎提交Issue和Pull Request来改进这个项目。

### 开发环境设置

```bash
# 克隆项目
git clone <repository-url>
cd preference

# 创建开发依赖
pip install -r requirements.txt
pip install pytest pylint

# 运行测试
pytest tests/

# 代码检查
pylint browser_history/ analyzer/ utils/
```

### 代码规范

- 遵循PEP 8代码风格
- 使用类型注解
- 编写文档字符串
- 保持代码简洁可读

---

## 📄 许可证

本项目采用 MIT 许可证。详见 [LICENSE](LICENSE) 文件。

---

## 📧 联系方式

如有问题或建议，欢迎通过以下方式联系：

- 提交 Issue
- 发送 Pull Request

---

## 🙏 致谢

感谢所有贡献者和用户的支持！

---

**免责声明**：本工具仅供学习和研究使用。使用本工具即表示您同意：
1. 仅在您自己的数据上使用
2. 不会将分析结果用于任何非法目的
3. 理解分析结果仅供参考，不构成任何专业建议
4. 对使用本工具产生的任何后果自行负责

---

*最后更新：2026年4月25日*
