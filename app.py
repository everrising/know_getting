import os
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/search', methods=['POST'])
def search():
    data = request.get_json()
    user_question = data.get('question', '')
    
    if not user_question:
        return jsonify({'error': '请输入您的问题'}), 400
    
    
    from services.llm_service import analyze_question, analyze_books_with_reasons, analyze_books_with_details
    from services.jd_spider import search_books, get_books_with_details
    
    # 使用大模型分析问题
    analysis_result = analyze_question(user_question)
    
    # 根据分析结果搜索相关书籍
    keywords = analysis_result.get('keywords', [])
    search_query = ' '.join(keywords) if keywords else user_question
    
    books = search_books(search_query)
    
    # 为每本书获取详细信息（商品介绍、规格参数等）
    print(f"正在为 {len(books)} 本商品获取详细信息...")
    books = get_books_with_details(books)
    
    # 使用大模型为每本书生成推荐理由和重要性评分（基于商品详情）
    books = analyze_books_with_details(user_question, books)
    
    # 按照重要性评分从高到低排序
    books.sort(key=lambda x: x.get('importance_score', 0), reverse=True)
    
    return jsonify({
        'analysis': analysis_result,
        'books': books
    })

if __name__ == '__main__':
    app.run(debug=os.getenv('FLASK_DEBUG', 'True').lower() == 'true', port=5000)
