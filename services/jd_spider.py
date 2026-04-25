import requests
from urllib.parse import quote
import re

def search_books(keyword, max_results=10):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        'Referer': 'https://www.jd.com/',
        'Connection': 'keep-alive',
    }
    
    if isinstance(keyword, list):
        keyword = ' '.join(keyword)
    
    search_url = f'https://search.jd.com/Search?keyword={quote(keyword)}&enc=utf-8&wq={quote(keyword)}&pvid=123456789'
    
    try:
        print(f"正在搜索京东: {search_url}")
        response = requests.get(search_url, headers=headers, timeout=15)
        response.encoding = 'utf-8'
        
        print(f"京东响应状态码: {response.status_code}")
        print(f"响应内容长度: {len(response.text)}")
        
        books = parse_jd_search_result(response.text, keyword)
        
        if books:
            return books[:max_results]
        else:
            print("未解析到商品数据，使用备用方案")
            return get_search_link_books(keyword, search_url)
        
    except Exception as e:
        print(f"京东搜索错误: {e}")
        import traceback
        traceback.print_exc()
        return get_search_link_books(keyword, search_url)

def parse_jd_search_result(html, keyword):
    books = []
    
    li_pattern = r'<li[^>]*data-sku="(\d+)"[^>]*>[\s\S]*?</li>'
    li_matches = re.findall(li_pattern, html)
    
    if li_matches:
        print(f"找到 {len(li_matches)} 个商品列表项")
    
    item_pattern = r'<li[^>]*data-sku="(\d+)"[^>]*>([\s\S]*?)</li>'
    items = re.findall(item_pattern, html)
    
    print(f"解析到 {len(items)} 个商品")
    
    for sku, item_html in items[:10]:
        name = extract_name(item_html)
        price = extract_price(item_html)
        shop = extract_shop(item_html)
        image = extract_image(item_html, sku)
        
        if not name:
            name = f'{keyword}相关书籍'
        
        book = {
            'id': sku,
            'name': name,
            'price': price if price else '价格待定',
            'shop': shop if shop else '京东商家',
            'url': f'https://item.jd.com/{sku}.html',
            'image': image if image else ''
        }
        books.append(book)
        print(f"解析商品: sku={sku}, name={name[:30]}...")
    
    return books

def extract_name(html):
    name_patterns = [
        r'<em>([^<]*?<font class="skcolor_ljg">[^<]*?</font>[^<]*?)</em>',
        r'<em>([^<]*?)</em>',
        r'title="([^"]+)"',
    ]
    
    for pattern in name_patterns:
        matches = re.findall(pattern, html)
        for match in matches:
            if isinstance(match, tuple):
                for m in match:
                    if m and len(m.strip()) > 5:
                        name = re.sub(r'<[^>]+>', '', m).strip()
                        if name and len(name) > 2:
                            return name
            else:
                if match and len(match.strip()) > 5:
                    name = re.sub(r'<[^>]+>', '', match).strip()
                    if name and len(name) > 2:
                        return name
    return None

def extract_price(html):
    price_patterns = [
        r'<i>(\d+\.?\d*)</i>',
        r'data-price="([^"]+)"',
        r'¥(\d+\.?\d*)',
    ]
    
    for pattern in price_patterns:
        match = re.search(pattern, html)
        if match:
            return match.group(1)
    return None

def extract_shop(html):
    shop_patterns = [
        r'<span class="J_im_icon"><a[^>]*?>([^<]*?)</a>',
        r'data-shop="([^"]+)"',
        r'title="([^"]+店[^"]*)"',
    ]
    
    for pattern in shop_patterns:
        match = re.search(pattern, html)
        if match:
            return match.group(1)
    return None

def extract_image(html, sku):
    img_patterns = [
        r'data-lazy-img="([^"]+)"',
        r'data-img="([^"]+)"',
        r'src="(//img[^"]+\.jpg[^"]*)"',
        r'src="(//img[^"]+\.png[^"]*)"',
    ]
    
    for pattern in img_patterns:
        match = re.search(pattern, html)
        if match:
            img_url = match.group(1)
            if img_url.startswith('//'):
                img_url = 'https:' + img_url
            return img_url
    
    return f'https://img10.360buyimg.com/n1/s350x449_jfs/t1/'

def get_search_link_books(keyword, search_url):
    print(f"使用搜索链接作为备用: {search_url}")
    
    fallback_books = [
        {
            'id': 'search',
            'name': f'京东搜索：{keyword}相关书籍',
            'price': '点击查看',
            'shop': '京东图书',
            'url': search_url,
            'image': '',
            'note': '由于反爬限制，请点击链接到京东查看详细商品'
        }
    ]
    
    return fallback_books

def get_product_details(sku):
    """
    爬取京东商品详情页，获取商品介绍、规格参数等信息
    """
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        'Referer': 'https://www.jd.com/',
        'Connection': 'keep-alive',
    }
    
    product_url = f'https://item.jd.com/{sku}.html'
    
    try:
        print(f"正在爬取商品详情: {product_url}")
        response = requests.get(product_url, headers=headers, timeout=15)
        response.encoding = 'utf-8'
        
        details = {
            'sku': sku,
            'intro': '',
            'specs': '',
            'description': '',
            'features': []
        }
        
        # 提取商品介绍（通常在商品参数区域）
        # 尝试提取商品标题下方的简介
        intro_patterns = [
            r'<div class="p-parameter"[^>]*>([\s\S]*?)</div>',
            r'<ul class="parameter2"[^>]*>([\s\S]*?)</ul>',
            r'<div class="p-detail"[^>]*>([\s\S]*?)</div>',
        ]
        
        for pattern in intro_patterns:
            match = re.search(pattern, response.text)
            if match:
                intro_html = match.group(1)
                # 提取纯文本
                intro_text = re.sub(r'<[^>]+>', ' ', intro_html)
                intro_text = re.sub(r'\s+', ' ', intro_text).strip()
                if intro_text and len(intro_text) > 10:
                    details['intro'] = intro_text
                    break
        
        # 提取规格参数
        specs_patterns = [
            r'<div class="Ptable"[^>]*>([\s\S]*?)</div>',
            r'<table[^>]*class=".*?Ptable.*?"[^>]*>([\s\S]*?)</table>',
            r'<div class="table-loading"[^>]*>([\s\S]*?)</div>',
        ]
        
        for pattern in specs_patterns:
            match = re.search(pattern, response.text)
            if match:
                specs_html = match.group(1)
                specs_text = re.sub(r'<[^>]+>', ' ', specs_html)
                specs_text = re.sub(r'\s+', ' ', specs_text).strip()
                if specs_text and len(specs_text) > 20:
                    details['specs'] = specs_text
                    break
        
        # 提取商品描述（商品详情图区域的文字描述）
        desc_patterns = [
            r'<div class="detail-content"[^>]*>([\s\S]*?)</div>',
            r'<div class="book-detail-content"[^>]*>([\s\S]*?)</div>',
            r'<div class="m-content"[^>]*>([\s\S]*?)</div>',
        ]
        
        for pattern in desc_patterns:
            match = re.search(pattern, response.text)
            if match:
                desc_html = match.group(1)
                desc_text = re.sub(r'<[^>]+>', ' ', desc_html)
                desc_text = re.sub(r'\s+', ' ', desc_text).strip()
                if desc_text and len(desc_text) > 50:
                    details['description'] = desc_text
                    break
        
        # 提取商品特点/卖点
        features_patterns = [
            r'<ul class="p-list"[^>]*>([\s\S]*?)</ul>',
            r'<div class="feature"[^>]*>([\s\S]*?)</div>',
            r'<div class="book-feature"[^>]*>([\s\S]*?)</div>',
        ]
        
        for pattern in features_patterns:
            match = re.search(pattern, response.text)
            if match:
                features_html = match.group(1)
                # 提取列表项
                li_matches = re.findall(r'<li[^>]*>([^<]*?)</li>', features_html)
                if li_matches:
                    for li in li_matches:
                        li_text = li.strip()
                        if li_text and len(li_text) > 5:
                            details['features'].append(li_text)
        
        # 如果没有提取到足够信息，尝试从页面其他位置提取
        if not details['intro'] and not details['specs']:
            # 尝试提取页面中的 meta 描述
            meta_match = re.search(r'<meta[^>]*name=["\']description["\'][^>]*content=["\']([^"\']+)["\']', response.text, re.IGNORECASE)
            if meta_match:
                details['intro'] = meta_match.group(1).strip()
        
        print(f"商品详情爬取结果: sku={sku}, intro长度={len(details['intro'])}, specs长度={len(details['specs'])}, features数量={len(details['features'])}")
        
        return details
        
    except Exception as e:
        print(f"爬取商品详情错误: sku={sku}, 错误: {e}")
        import traceback
        traceback.print_exc()
        return {
            'sku': sku,
            'intro': '',
            'specs': '',
            'description': '',
            'features': []
        }

def get_books_with_details(books):
    """
    为书籍列表中的每个商品获取详细信息
    """
    books_with_details = []
    
    for book in books:
        sku = book.get('id')
        if sku and sku != 'search':
            details = get_product_details(sku)
            book['details'] = details
        
        books_with_details.append(book)
    
    return books_with_details

def get_mock_books(keyword):
    return get_search_link_books(keyword, f'https://search.jd.com/Search?keyword={quote(keyword)}&enc=utf-8')
