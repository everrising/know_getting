# 📚 知识答疑书籍推荐系统

一个基于Python爬虫和大模型API的智能书籍推荐系统，帮助用户找到适合解决知识困惑的学习书籍。

## ✨ 功能特性

- 🤖 **AI智能分析**：使用大模型API深度分析用户的知识困惑
- 🔍 **京东书籍搜索**：自动爬取京东相关书籍数据
- 💻 **美观可视化界面**：响应式设计，支持PC和移动端
- 🔗 **直达购买链接**：一键跳转京东商品页面
- 🛡️ **容错机制**：API不可用时自动降级到本地处理

## 🚀 快速开始

### 环境要求

- Python 3.8+
- pip 包管理器

### 安装步骤

1. **安装依赖**
```bash
pip install -r requirements.txt
```

2. **配置大模型API（可选但推荐）**

复制环境变量示例文件：
```bash
copy .env.example .env
```

编辑 `.env` 文件，填入您的API信息：
```env
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
OPENAI_BASE_URL=https://api.openai.com/v1
FLASK_DEBUG=True
```

> 💡 支持任何OpenAI兼容的API接口（包括国内各大AI平台）

### 运行项目

```bash
python app.py
```

然后在浏览器中访问：**http://127.0.0.1:5000/**

## 📖 使用方法

1. **输入问题**：在文本框中详细描述您不懂的知识点
   ```
   例如：我不理解Python中的面向对象编程，特别是继承和多态的概念
   ```

2. **点击"智能分析并推荐"**：系统会自动分析并搜索相关书籍

3. **查看推荐结果**：
   - AI分析结果：显示提取的关键词和问题分析
   - 书籍列表：展示推荐的相关书籍
   - 点击"🛒 去京东购买"：跳转到京东商品页面

## 📁 项目结构

```
know_getting/
├── app.py                    # Flask主应用，包含路由和API接口
├── requirements.txt          # Python依赖包列表
├── .env.example             # 环境变量配置示例
├── README.md                # 项目说明文档
├── templates/
│   └── index.html           # 前端单页面应用（包含输入和展示）
└── services/
    ├── __init__.py
    ├── llm_service.py       # 大模型API调用服务
    └── jd_spider.py         # 京东书籍爬虫模块
```

## 🔧 核心模块说明

### 1. `app.py` - Flask主应用
- 提供首页路由 `/`
- 提供API接口 `/search` (POST)
- 处理请求参数和返回JSON结果

### 2. `services/llm_service.py` - 大模型服务
- `analyze_question(question)`: 分析用户问题，提取关键词
- `extract_keywords_simple(text)`: 简单关键词提取（后备方案）
- 支持OpenAI API及兼容接口

### 3. `services/jd_spider.py` - 京东爬虫
- `search_books(keyword)`: 搜索京东书籍
- `parse_jd_search_result(html)`: 解析搜索结果页面
- `get_mock_books(keyword)`: 模拟数据（网络错误时使用）

## 🎨 界面预览

### 输入页面
- 渐变紫色背景
- 大文本输入框
- 操作按钮组
- 响应式布局

### 结果页面
- AI分析卡片（关键词标签 + 问题解释）
- 书籍网格布局
- 每本书包含：封面、书名、店铺、价格、购买按钮
- 平滑滚动动画

## ⚙️ 配置说明

### 环境变量

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| `OPENAI_API_KEY` | 大模型API密钥 | 无 |
| `OPENAI_BASE_URL` | API基础地址 | `https://api.openai.com/v1` |
| `FLASK_DEBUG` | Flask调试模式 | `True` |

### 支持的API平台

- OpenAI 官方API
- 国内AI平台（如智谱AI、阿里通义千问、百度文心一言等，需确认是否兼容OpenAI格式）
- 任何OpenAI兼容的API接口

## 📝 API接口说明

### POST /search

**请求示例：**
```json
{
  "question": "我不理解Python中的面向对象编程"
}
```

**响应示例：**
```json
{
  "analysis": {
    "keywords": ["Python", "面向对象编程", "入门"],
    "explanation": "用户对Python面向对象编程概念存在困惑",
    "book_types": ["入门教程", "实践指南"]
  },
  "books": [
    {
      "id": "100012345678",
      "name": "Python面向对象编程入门到精通",
      "price": "59.90",
      "shop": "京东自营",
      "url": "https://item.jd.com/100012345678.html",
      "image": "https://img10.360buyimg.com/..."
    }
  ]
}
```

## 🛠️ 开发说明

### 本地调试

1. 启用Flask调试模式（已默认开启）
2. 修改代码后会自动重载
3. 错误会在浏览器中显示详细信息

### 扩展建议

- 添加更多图书平台（当当网、亚马逊等）
- 实现用户历史记录功能
- 添加书籍评分和评论展示
- 支持多语言
- 添加用户收藏功能

## ⚠️ 注意事项

1. **京东反爬**：爬虫可能会遇到反爬限制，此时会自动使用模拟数据
2. **API费用**：使用大模型API会产生费用，请合理使用
3. **仅供学习**：本项目仅供学习和个人使用，请勿用于商业目的
4. **数据来源**：书籍数据来自京东，版权归原平台所有

## 🤝 贡献指南

欢迎提交Issue和Pull Request！

## 📄 许可证

MIT License - 详见 LICENSE 文件

---

🌟 如果这个项目对你有帮助，请给个Star支持一下！
