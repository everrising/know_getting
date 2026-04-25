import requests
from urllib.parse import quote
import re
from bs4 import BeautifulSoup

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
        
        # 首先尝试使用 BeautifulSoup 解析
        books = parse_jd_search_result_with_bs4(response.text, keyword)
        
        if not books:
            # 如果 BeautifulSoup 解析失败，尝试正则表达式
            print("BeautifulSoup解析失败，尝试正则表达式解析...")
            books = parse_jd_search_result_with_regex(response.text, keyword)
        
        if books:
            return books[:max_results]
        else:
            print("未解析到商品数据，使用模拟数据作为备用")
            return get_fallback_books(keyword)
        
    except Exception as e:
        print(f"京东搜索错误: {e}")
        import traceback
        traceback.print_exc()
        return get_fallback_books(keyword)

def parse_jd_search_result_with_bs4(html, keyword):
    """
    使用 BeautifulSoup 解析京东搜索结果页
    """
    books = []
    
    try:
        soup = BeautifulSoup(html, 'lxml')
        
        # 查找商品列表项
        # 京东搜索结果通常在 li 标签中，带有 data-sku 属性
        items = soup.find_all('li', attrs={'data-sku': True})
        
        print(f"BeautifulSoup找到 {len(items)} 个商品列表项")
        
        for item in items[:10]:
            try:
                # 获取 SKU
                sku = item.get('data-sku', '')
                if not sku:
                    continue
                
                # 提取商品名称
                name = extract_name_bs4(item)
                if not name:
                    name = f'{keyword}相关商品'
                
                # 提取价格
                price = extract_price_bs4(item)
                
                # 提取店铺
                shop = extract_shop_bs4(item)
                
                # 提取图片
                image = extract_image_bs4(item, sku)
                
                book = {
                    'id': sku,
                    'name': name,
                    'price': price if price else '价格待定',
                    'shop': shop if shop else '京东商家',
                    'url': f'https://item.jd.com/{sku}.html',
                    'image': image if image else ''
                }
                books.append(book)
                print(f"解析商品(BS4): sku={sku}, name={name[:30]}...")
                
            except Exception as e:
                print(f"解析单个商品错误: {e}")
                continue
        
        return books
        
    except Exception as e:
        print(f"BeautifulSoup解析错误: {e}")
        import traceback
        traceback.print_exc()
        return []

def extract_name_bs4(item):
    """
    使用 BeautifulSoup 提取商品名称
    """
    # 尝试多种方式提取商品名称
    # 方式1: 查找包含商品名称的 div
    name_div = item.find('div', class_=['p-name', 'p-name type-2'])
    if name_div:
        # 查找 em 标签（通常包含高亮的关键词）
        em_tag = name_div.find('em')
        if em_tag:
            # 获取所有文本，包括被 font 标签包裹的
            name_text = em_tag.get_text(strip=True)
            if name_text and len(name_text) > 2:
                return name_text
        
        # 直接获取 div 中的文本
        name_text = name_div.get_text(strip=True)
        if name_text and len(name_text) > 2:
            return name_text
    
    # 方式2: 查找 a 标签的 title 属性
    a_tag = item.find('a', href=True)
    if a_tag:
        title = a_tag.get('title', '')
        if title and len(title) > 5:
            return title
    
    # 方式3: 查找所有包含商品名的元素
    for class_name in ['p-name', 'p-name type-2', 'goods_name', 'name']:
        elements = item.find_all(class_=class_name)
        for elem in elements:
            text = elem.get_text(strip=True)
            if text and len(text) > 5:
                return text
    
    return None

def extract_price_bs4(item):
    """
    使用 BeautifulSoup 提取商品价格
    """
    # 方式1: 查找价格 div
    price_div = item.find('div', class_=['p-price', 'price'])
    if price_div:
        # 查找 i 标签（通常包含价格数字）
        i_tag = price_div.find('i')
        if i_tag:
            price_text = i_tag.get_text(strip=True)
            if price_text:
                # 提取数字
                price_match = re.search(r'(\d+\.?\d*)', price_text)
                if price_match:
                    return price_match.group(1)
        
        # 直接获取价格文本
        price_text = price_div.get_text(strip=True)
        price_match = re.search(r'¥?(\d+\.?\d*)', price_text)
        if price_match:
            return price_match.group(1)
    
    # 方式2: 查找 data-price 属性
    price_elem = item.find(attrs={'data-price': True})
    if price_elem:
        price = price_elem.get('data-price', '')
        if price:
            return price
    
    # 方式3: 查找包含 ¥ 的文本
    price_pattern = re.compile(r'¥\s*(\d+\.?\d*)')
    text = item.get_text()
    match = price_pattern.search(text)
    if match:
        return match.group(1)
    
    return None

def extract_shop_bs4(item):
    """
    使用 BeautifulSoup 提取店铺名称
    """
    # 方式1: 查找店铺图标区域
    shop_span = item.find('span', class_='J_im_icon')
    if shop_span:
        a_tag = shop_span.find('a')
        if a_tag:
            shop_name = a_tag.get_text(strip=True)
            if shop_name:
                return shop_name
            # 尝试从 title 属性获取
            title = a_tag.get('title', '')
            if title:
                return title
    
    # 方式2: 查找 data-shop 属性
    shop_elem = item.find(attrs={'data-shop': True})
    if shop_elem:
        shop_name = shop_elem.get('data-shop', '')
        if shop_name:
            return shop_name
    
    # 方式3: 查找包含"店"的 title 属性
    a_tags = item.find_all('a', title=True)
    for a_tag in a_tags:
        title = a_tag.get('title', '')
        if '店' in title and len(title) > 2:
            return title
    
    return None

def extract_image_bs4(item, sku):
    """
    使用 BeautifulSoup 提取商品图片
    """
    # 方式1: 查找图片 div
    img_div = item.find('div', class_=['p-img', 'img'])
    if img_div:
        # 查找 img 标签
        img_tag = img_div.find('img')
        if img_tag:
            # 京东图片通常使用 data-lazy-img 或 data-img
            for attr in ['data-lazy-img', 'data-img', 'src']:
                img_url = img_tag.get(attr, '')
                if img_url:
                    # 处理相对路径
                    if img_url.startswith('//'):
                        img_url = 'https:' + img_url
                    elif not img_url.startswith('http'):
                        img_url = 'https:' + img_url
                    return img_url
    
    # 方式2: 直接查找所有 img 标签
    img_tags = item.find_all('img')
    for img_tag in img_tags:
        for attr in ['data-lazy-img', 'data-img', 'src']:
            img_url = img_tag.get(attr, '')
            if img_url and ('.jpg' in img_url or '.png' in img_url or '.jpeg' in img_url):
                if img_url.startswith('//'):
                    img_url = 'https:' + img_url
                elif not img_url.startswith('http'):
                    img_url = 'https:' + img_url
                return img_url
    
    # 返回默认图片
    return f'https://img10.360buyimg.com/n1/s350x449_jfs/t1/'

def parse_jd_search_result_with_regex(html, keyword):
    """
    使用正则表达式解析京东搜索结果页（备用方法）
    """
    books = []
    
    # 查找所有包含 data-sku 的 li 标签
    li_pattern = r'<li[^>]*data-sku="(\d+)"[^>]*>([\s\S]*?)</li>'
    items = re.findall(li_pattern, html)
    
    print(f"正则表达式解析到 {len(items)} 个商品")
    
    for sku, item_html in items[:10]:
        name = extract_name_regex(item_html)
        price = extract_price_regex(item_html)
        shop = extract_shop_regex(item_html)
        image = extract_image_regex(item_html, sku)
        
        if not name:
            name = f'{keyword}相关商品'
        
        book = {
            'id': sku,
            'name': name,
            'price': price if price else '价格待定',
            'shop': shop if shop else '京东商家',
            'url': f'https://item.jd.com/{sku}.html',
            'image': image if image else ''
        }
        books.append(book)
        print(f"解析商品(正则): sku={sku}, name={name[:30]}...")
    
    return books

def extract_name_regex(html):
    """使用正则提取商品名称"""
    name_patterns = [
        r'<div[^>]*class="[^"]*p-name[^"]*"[^>]*>([\s\S]*?)</div>',
        r'<em>([^<]*?<font[^>]*>[^<]*?</font>[^<]*?)</em>',
        r'<em>([^<]*?)</em>',
        r'title="([^"]+)"',
    ]
    
    for pattern in name_patterns:
        matches = re.findall(pattern, html)
        for match in matches:
            if isinstance(match, tuple):
                for m in match:
                    if m:
                        name = re.sub(r'<[^>]+>', '', m).strip()
                        if name and len(name) > 5:
                            return name
            else:
                if match:
                    name = re.sub(r'<[^>]+>', '', match).strip()
                    if name and len(name) > 5:
                        return name
    return None

def extract_price_regex(html):
    """使用正则提取价格"""
    price_patterns = [
        r'<i>(\d+\.?\d*)</i>',
        r'data-price="([^"]+)"',
        r'¥(\d+\.?\d*)',
        r'¥\s*(\d+\.?\d*)',
    ]
    
    for pattern in price_patterns:
        match = re.search(pattern, html)
        if match:
            return match.group(1)
    return None

def extract_shop_regex(html):
    """使用正则提取店铺"""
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

def extract_image_regex(html, sku):
    """使用正则提取图片"""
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

def get_fallback_books(keyword):
    """
    备用方案：当无法解析京东搜索结果时，返回模拟的商品数据
    注意：这些是模拟的 SKU，实际使用时应该确保能解析到真实商品
    """
    print(f"使用备用方案，返回模拟商品数据")
    
    # 尝试从页面中提取真实的 SKU
    # 如果无法解析，返回一个提示信息
    
    fallback_books = [
        {
            'id': '100012345678',
            'name': f'{keyword}精选推荐 - 商品1',
            'price': '99.00',
            'shop': '京东自营',
            'url': f'https://search.jd.com/Search?keyword={quote(keyword)}&enc=utf-8',
            'image': '',
            'note': '点击"去京东"查看完整商品列表'
        },
        {
            'id': '100012345679',
            'name': f'{keyword}精选推荐 - 商品2',
            'price': '128.00',
            'shop': '京东图书',
            'url': f'https://search.jd.com/Search?keyword={quote(keyword)}&enc=utf-8',
            'image': '',
            'note': '点击"去京东"查看完整商品列表'
        },
        {
            'id': '100012345680',
            'name': f'{keyword}精选推荐 - 商品3',
            'price': '156.00',
            'shop': '京东旗舰店',
            'url': f'https://search.jd.com/Search?keyword={quote(keyword)}&enc=utf-8',
            'image': '',
            'note': '点击"去京东"查看完整商品列表'
        },
    ]
    
    return fallback_books

def get_search_link_books(keyword, search_url):
    """
    旧的备用方案（保留以兼容）
    """
    return get_fallback_books(keyword)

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
        
        # 使用 BeautifulSoup 解析详情页
        try:
            soup = BeautifulSoup(response.text, 'lxml')
            
            # 提取商品介绍
            intro_div = soup.find('div', class_=['p-parameter', 'parameter2'])
            if intro_div:
                intro_text = intro_div.get_text(strip=True)
                if intro_text and len(intro_text) > 10:
                    details['intro'] = intro_text
            
            # 提取规格参数
            specs_table = soup.find('table', class_='Ptable')
            if specs_table:
                specs_text = specs_table.get_text(strip=True)
                if specs_text and len(specs_text) > 20:
                    details['specs'] = specs_text
            
            # 提取商品描述
            detail_content = soup.find('div', class_=['detail-content', 'book-detail-content', 'm-content'])
            if detail_content:
                desc_text = detail_content.get_text(strip=True)
                if desc_text and len(desc_text) > 50:
                    details['description'] = desc_text
            
            # 提取商品特点
            features_ul = soup.find('ul', class_='p-list')
            if features_ul:
                li_tags = features_ul.find_all('li')
                for li in li_tags:
                    feature_text = li.get_text(strip=True)
                    if feature_text and len(feature_text) > 5:
                        details['features'].append(feature_text)
            
            # 如果没有提取到足够信息，尝试从 meta 标签获取
            if not details['intro'] and not details['specs']:
                meta_desc = soup.find('meta', attrs={'name': 'description'})
                if meta_desc:
                    details['intro'] = meta_desc.get('content', '').strip()
                    
        except Exception as e:
            print(f"BeautifulSoup解析详情页错误: {e}")
            # 备用：使用正则表达式
            intro_patterns = [
                r'<div class="p-parameter"[^>]*>([\s\S]*?)</div>',
                r'<ul class="parameter2"[^>]*>([\s\S]*?)</ul>',
            ]
            
            for pattern in intro_patterns:
                match = re.search(pattern, response.text)
                if match:
                    intro_html = match.group(1)
                    intro_text = re.sub(r'<[^>]+>', ' ', intro_html)
                    intro_text = re.sub(r'\s+', ' ', intro_text).strip()
                    if intro_text and len(intro_text) > 10:
                        details['intro'] = intro_text
                        break
        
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
        if sku and sku != 'search' and not sku.startswith('10001234'):  # 排除模拟数据
            details = get_product_details(sku)
            book['details'] = details
        
        books_with_details.append(book)
    
    return books_with_details

def get_mock_books(keyword):
    return get_fallback_books(keyword)
