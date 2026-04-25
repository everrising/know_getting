import os
import json
import re

def extract_keywords_simple(text):
    words = re.findall(r'[\u4e00-\u9fa5a-zA-Z0-9]+', text)
    stop_words = set([
        '的', '了', '是', '我', '你', '他', '她', '它', '们', '这', '那',
        '有', '在', '不', '很', '太', '真', '啊', '吗', '呢', '吧',
        '怎么', '如何', '什么', '为什么', '请问', '想', '要', '会',
        '能', '可以', '需要', '想要', '希望', '请', '帮', '助', '给',
        '对', '于', '和', '与', '或', '者', '也', '还', '又', '再',
        '就', '才', '只', '都', '被', '把', '让', '给', '向', '从',
        '到', '在', '于', '为', '以', '及', '等', '哪', '些', '个',
        '种', '类', '型', '方', '法', '技', '巧', '知', '识', '问',
        '题', '疑', '问', '困', '难', '不', '懂', '不', '会', '学',
        '习', '理', '解', '掌', '握', '运', '用', '应', '用', '实',
        '践', '练', '习', '巩', '固', '提', '高', '进', '步', '发',
        '展', '进', '阶', '入', '门', '基', '础', '初', '级', '中',
        '级', '高', '级', '专', '业', '深', '入', '全', '面', '系',
        '统', '完', '整', '详', '细', '具', '体', '大', '概', '大',
        '致', '基', '本', '核', '心', '重', '点', '难', '点', '重',
        '要', '关', '键', '主', '要', '部', '分', '内', '容', '章',
        '节', '单', '元', '模', '块', '功', '能', '特', '点', '特',
        '性', '属', '性', '特', '征', '属', '性', '概', '念', '定',
        '义', '原', '理', '机', '制', '流', '程', '步', '骤', '过',
        '程', '方', '式', '模', '式', '结', '构', '组', '成', '部',
        '件', '元', '素', '组', '件', '模', '型', '算', '法', '逻',
        '辑', '语', '法', '语', '义', '语', '句', '代', '码', '程',
        '序', '软', '件', '硬', '件', '系', '统', '平', '台', '框',
        '架', '库', '工', '具', '软', '件', '应', '用', '程', '序',
        '项', '目', '案', '例', '实', '例', '示', '例', '范', '例',
        '教', '程', '指', '南', '手', '册', '教', '材', '书', '籍',
        '资', '料', '文', '档', '文', '献', '参', '考', '资', '源'
    ])
    
    keywords = []
    for word in words:
        if len(word) > 1 and word not in stop_words:
            keywords.append(word)
    
    if not keywords:
        keywords = [w for w in words if len(w) >= 1]
    
    return keywords[:10]

def analyze_question(user_question):
    api_key = os.getenv('OPENAI_API_KEY')
    base_url = os.getenv('OPENAI_BASE_URL', 'https://api.openai.com/v1')
    model = os.getenv('OPENAI_MODEL', 'gpt-3.5-turbo')
    
    if not api_key:
        return {
            'keywords': extract_keywords_simple(user_question),
            'explanation': '由于未配置大模型API，使用简单关键词提取。请配置.env文件中的OPENAI_API_KEY以获得更智能的分析。',
            'book_types': ['相关教程', '入门指南']
        }
    
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key, base_url=base_url)
        
        prompt = f"""请分析以下用户的问题，帮助推荐相关的学习书籍或资料。

用户问题：{user_question}

请以JSON格式返回以下信息：
1. keywords: 从问题中提取的核心关键词（用于搜索书籍）
2. explanation: 对用户问题的简要分析，说明用户可能需要什么类型的书籍
3. book_types: 推荐的书籍类型列表

请直接返回JSON格式，不要有其他文字：
{{
    "keywords": ["Python", "编程", "入门"],
    "explanation": "用户对Python编程入门感兴趣",
    "book_types": ["入门教程", "实践指南"]
}}
"""

        print(f"调用大模型API: base_url={base_url}, model={model}")
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "你是一个专业的教育顾问。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7
        )
        
        result = response.choices[0].message.content
        print(f"大模型API返回结果: {result}")
        
        try:
            parsed = json.loads(result)
            return parsed
        except json.JSONDecodeError as e:
            print(f"JSON解析错误: {e}, 原始内容: {result}")
            return {
                'keywords': extract_keywords_simple(user_question),
                'explanation': '大模型分析完成，正在为您推荐相关书籍。',
                'book_types': ['相关教程', '入门指南']
            }
            
    except Exception as e:
        print(f"LLM服务错误: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return {
            'keywords': extract_keywords_simple(user_question),
            'explanation': f'大模型服务暂时不可用，使用简单关键词提取。错误: {str(e)}',
            'book_types': ['相关教程', '入门指南']
        }

def analyze_books_with_reasons(user_question, books):
    api_key = os.getenv('OPENAI_API_KEY')
    base_url = os.getenv('OPENAI_BASE_URL', 'https://api.openai.com/v1')
    model = os.getenv('OPENAI_MODEL', 'gpt-3.5-turbo')
    
    if not api_key or not books:
        for book in books:
            book['recommendation_reason'] = '推荐里有哦：这本书包含相关知识点，可能对您有帮助。'
            book['importance_score'] = 5
        return books
    
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key, base_url=base_url)
        
        books_info = "\n".join([f"书名: {book['name']}, 店铺: {book['shop']}" for book in books])
        
        prompt = f"""请分析以下用户的问题和京东书籍列表，为每本书生成推荐理由和重要性评分。

用户问题：{user_question}

书籍列表：
{books_info}

请以JSON格式返回结果，格式如下：
{{
    "books": [
        {{
            "book_index": 0,
            "recommendation_reason": "推荐里有哦：这本书...（详细说明为什么这本书能解决用户的问题，至少20字）",
            "importance_score": 8
        }},
        ...
    ]
}}

要求：
1. recommendation_reason必须以"推荐里有哦："开头
2. recommendation_reason要详细分析这本书为什么能够解决用户的问题
3. importance_score是1-10的整数，表示这本书对解决用户问题的重要程度
4. 请根据书籍内容与用户问题的相关性，给出合理的评分和理由
5. 只返回JSON格式，不要有其他文字"""

        print(f"调用书籍分析API: base_url={base_url}, model={model}")
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "你是一个专业的教育顾问和书籍推荐专家。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7
        )
        
        result = response.choices[0].message.content
        print(f"书籍分析API返回结果: {result}")
        
        try:
            parsed = json.loads(result)
            if 'books' in parsed:
                for analysis in parsed['books']:
                    idx = analysis.get('book_index', -1)
                    if 0 <= idx < len(books):
                        books[idx]['recommendation_reason'] = analysis.get('recommendation_reason', '推荐里有哦：这本书可能对您有帮助。')
                        books[idx]['importance_score'] = analysis.get('importance_score', 5)
            
            for book in books:
                if 'recommendation_reason' not in book:
                    book['recommendation_reason'] = '推荐里有哦：这本书包含相关知识点，可能对您有帮助。'
                if 'importance_score' not in book:
                    book['importance_score'] = 5
            
            return books
            
        except json.JSONDecodeError as e:
            print(f"书籍分析JSON解析错误: {e}, 原始内容: {result}")
            for book in books:
                book['recommendation_reason'] = '推荐里有哦：这本书包含相关知识点，可能对您有帮助。'
                book['importance_score'] = 5
            return books
            
    except Exception as e:
        print(f"LLM书籍分析错误: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        for book in books:
            book['recommendation_reason'] = '推荐里有哦：这本书包含相关知识点，可能对您有帮助。'
            book['importance_score'] = 5
        return books


def analyze_books_with_details(user_question, books):
    """
    基于商品详细信息（介绍、规格参数等）生成个性化推荐理由
    """
    api_key = os.getenv('OPENAI_API_KEY')
    base_url = os.getenv('OPENAI_BASE_URL', 'https://api.openai.com/v1')
    model = os.getenv('OPENAI_MODEL', 'gpt-3.5-turbo')
    
    if not api_key or not books:
        for book in books:
            book['recommendation_reason'] = '推荐里有哦：这本书包含相关知识点，可能对您有帮助。'
            book['importance_score'] = 5
        return books
    
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key, base_url=base_url)
        
        # 构建包含详细信息的书籍列表
        books_info_list = []
        for idx, book in enumerate(books):
            details = book.get('details', {})
            intro = details.get('intro', '')
            specs = details.get('specs', '')
            description = details.get('description', '')
            features = details.get('features', [])
            
            # 构建详细信息字符串
            detail_info = ""
            if intro:
                # 限制长度，避免prompt过长
                detail_info += f"【商品介绍】{intro[:200]}"
            if specs:
                detail_info += f"【规格参数】{specs[:200]}"
            if description:
                detail_info += f"【商品描述】{description[:200]}"
            if features:
                detail_info += f"【商品特点】{'; '.join(features[:3])}"
            
            if not detail_info:
                detail_info = "暂无详细商品信息"
            
            books_info_list.append(
                f"书籍索引: {idx}\n"
                f"书名: {book['name']}\n"
                f"店铺: {book['shop']}\n"
                f"价格: {book.get('price', '价格待定')}\n"
                f"详细信息: {detail_info}\n"
            )
        
        books_info = "\n".join(books_info_list)
        
        prompt = f"""请分析以下用户的问题和京东书籍列表（包含商品详细信息），为每本书生成**个性化、不同的**推荐理由和重要性评分。

用户问题：{user_question}

书籍列表（含详细信息）：
{books_info}

请以JSON格式返回结果，格式如下：
{{
    "books": [
        {{
            "book_index": 0,
            "recommendation_reason": "推荐里有哦：这本书...（详细说明为什么这本书能解决用户的问题，至少30字，要个性化，每本书的推荐理由不能相同）",
            "importance_score": 8
        }},
        ...
    ]
}}

## 重要要求：
1. **推荐理由必须以"推荐里有哦："开头**
2. **每本书的推荐理由必须不同、个性化**：
   - 要结合该书的具体商品介绍、规格参数、商品描述等信息
   - 要针对性地分析这本书如何解决用户的具体问题
   - 不能使用通用的、模板化的推荐语言
3. **推荐理由要详细**：至少30字，要具体说明该书的优势和特点
4. **importance_score是1-10的整数**：根据书籍内容与用户问题的相关性和匹配度给出合理评分
5. **只返回JSON格式**：不要有其他文字说明

## 推荐理由写作技巧示例：
- 不好的（通用模板）："推荐里有哦：这本书包含相关知识点，可能对您有帮助。"
- 好的（个性化）："推荐里有哦：这本书详细讲解了Python面向对象编程的核心概念，包括继承、多态、封装等，特别适合初学者系统学习OOP思想。书中配有大量实战案例和练习题，能帮助您快速掌握面向对象编程的精髓。"
- 好的（另一个不同的）："推荐里有哦：这本书采用项目驱动的方式讲解Python面向对象编程，通过3个完整的实战项目让您深入理解继承和多态的实际应用。书中还包含了设计模式的内容，是进阶学习的绝佳选择。"
"""

        print(f"调用基于详情的书籍分析API: base_url={base_url}, model={model}")
        print(f"Prompt长度: {len(prompt)} 字符")
        
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "你是一个专业的教育顾问和书籍推荐专家，擅长根据商品详细信息为用户提供个性化、有针对性的推荐。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.8,  # 稍微提高温度，让推荐理由更多样化
            max_tokens=2000
        )
        
        result = response.choices[0].message.content
        print(f"基于详情的书籍分析API返回结果: {result[:500]}...")
        
        try:
            parsed = json.loads(result)
            if 'books' in parsed:
                for analysis in parsed['books']:
                    idx = analysis.get('book_index', -1)
                    if 0 <= idx < len(books):
                        reason = analysis.get('recommendation_reason', '')
                        # 确保以"推荐里有哦："开头
                        if not reason.startswith('推荐里有哦：'):
                            reason = '推荐里有哦：' + reason
                        books[idx]['recommendation_reason'] = reason
                        books[idx]['importance_score'] = analysis.get('importance_score', 5)
            
            # 为没有获取到推荐理由的书籍设置默认值
            for book in books:
                if 'recommendation_reason' not in book:
                    book['recommendation_reason'] = '推荐里有哦：这本书包含相关知识点，可能对您有帮助。'
                if 'importance_score' not in book:
                    book['importance_score'] = 5
            
            return books
            
        except json.JSONDecodeError as e:
            print(f"基于详情的书籍分析JSON解析错误: {e}, 原始内容: {result}")
            # 尝试修复JSON格式
            try:
                # 尝试提取JSON部分
                json_match = re.search(r'\{[\s\S]*\}', result)
                if json_match:
                    parsed = json.loads(json_match.group())
                    if 'books' in parsed:
                        for analysis in parsed['books']:
                            idx = analysis.get('book_index', -1)
                            if 0 <= idx < len(books):
                                reason = analysis.get('recommendation_reason', '')
                                if not reason.startswith('推荐里有哦：'):
                                    reason = '推荐里有哦：' + reason
                                books[idx]['recommendation_reason'] = reason
                                books[idx]['importance_score'] = analysis.get('importance_score', 5)
                        return books
            except:
                pass
            
            # 使用备用方案
            for book in books:
                book['recommendation_reason'] = '推荐里有哦：这本书包含相关知识点，可能对您有帮助。'
                book['importance_score'] = 5
            return books
            
    except Exception as e:
        print(f"基于详情的LLM书籍分析错误: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        for book in books:
            book['recommendation_reason'] = '推荐里有哦：这本书包含相关知识点，可能对您有帮助。'
            book['importance_score'] = 5
        return books
