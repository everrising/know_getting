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
    
    from services.llm_service import analyze_question
    from services.jd_spider import search_books
    
    # 使用大模型分析问题
    analysis_result = analyze_question(user_question)
    
    # 根据分析结果搜索相关书籍
    keywords = analysis_result.get('keywords', [])
    search_query = ' '.join(keywords) if keywords else user_question
    
    books = search_books(search_query)
    
    return jsonify({
        'analysis': analysis_result,
        'books': books
    })

if __name__ == '__main__':
    app.run(debug=os.getenv('FLASK_DEBUG', 'True').lower() == 'true', port=5000)
