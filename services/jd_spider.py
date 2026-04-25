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

def get_mock_books(keyword):
    return get_search_link_books(keyword, f'https://search.jd.com/Search?keyword={quote(keyword)}&enc=utf-8')
