import requests
from urllib.parse import quote
import re
import time
from bs4 import BeautifulSoup
import json

def search_books(keyword, max_results=10):
    """
    搜索京东商品
    """
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        'Accept-Encoding': 'gzip, deflate, br',
        'Referer': 'https://www.jd.com/',
        'Connection': 'keep-alive',
        'Cache-Control': 'max-age=0',
        'Upgrade-Insecure-Requests': '1',
        'sec-ch-ua': '"Not_A Brand";v="8", "Chromium";v="120", "Google Chrome";v="120"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-platform': '"Windows"',
        'Sec-Fetch-Dest': 'document',
        'Sec-Fetch-Mode': 'navigate',
        'Sec-Fetch-Site': 'same-origin',
        'Sec-Fetch-User': '?1',
    }
    
    if isinstance(keyword, list):
        keyword = ' '.join(keyword)
    
    search_url = f'https://search.jd.com/Search?keyword={quote(keyword)}&enc=utf-8&wq={quote(keyword)}&pvid=123456789'
    
    try:
        print(f"正在搜索京东: {search_url}")
        
        # 添加随机延迟，避免被反爬
        time.sleep(0.5)
        
        response = requests.get(search_url, headers=headers, timeout=20)
        response.encoding = 'utf-8'
        
        print(f"京东响应状态码: {response.status_code}")
        print(f"响应内容长度: {len(response.text)}")
        
        # 尝试多种解析方式
        books = []
        
        # 方式1: 尝试从 JavaScript 变量中提取商品数据（京东常用方式）
        print("尝试从JavaScript变量中提取商品数据...")
        books_from_js = extract_products_from_js(response.text, keyword)
        if books_from_js:
            books.extend(books_from_js)
            print(f"从JavaScript提取到 {len(books_from_js)} 个商品")
        
        # 方式2: 使用 BeautifulSoup 解析
        if not books:
            print("尝试使用BeautifulSoup解析...")
            books_from_bs4 = parse_jd_search_result_with_bs4(response.text, keyword)
            if books_from_bs4:
                books.extend(books_from_bs4)
                print(f"从BeautifulSoup提取到 {len(books_from_bs4)} 个商品")
        
        # 方式3: 使用正则表达式解析
        if not books:
            print("尝试使用正则表达式解析...")
            books_from_regex = parse_jd_search_result_with_regex(response.text, keyword)
            if books_from_regex:
                books.extend(books_from_regex)
                print(f"从正则表达式提取到 {len(books_from_regex)} 个商品")
        
        # 去重
        unique_books = []
        seen_skus = set()
        for book in books:
            sku = book.get('id', '')
            if sku and sku not in seen_skus:
                seen_skus.add(sku)
                unique_books.append(book)
        
        if unique_books:
            print(f"成功解析到 {len(unique_books)} 个唯一商品")
            return unique_books[:max_results]
        else:
            print("所有解析方式都失败，使用备用方案")
            return get_fallback_books(keyword)
        
    except Exception as e:
        print(f"京东搜索错误: {e}")
        import traceback
        traceback.print_exc()
        return get_fallback_books(keyword)

def extract_products_from_js(html, keyword):
    """
    从京东页面的 JavaScript 变量中提取商品数据
    京东通常会将商品数据放在 pageConfig 或其他 JS 变量中
    """
    books = []
    
    try:
        # 尝试匹配 JSON 格式的商品数据
        # 京东可能使用多种格式存储商品数据
        
        # 方式1: 匹配 pageConfig.products 或类似的变量
        patterns = [
            r'pageConfig\s*=\s*(\{[\s\S]*?\})\s*;',
            r'var\s+pageConfig\s*=\s*(\{[\s\S]*?\})\s*;',
            r'window\.__PAGE_DATA__\s*=\s*(\{[\s\S]*?\})\s*;',
            r'var\s+products\s*=\s*(\[[\s\S]*?\])\s*;',
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, html)
            for match in matches:
                try:
                    # 尝试解析 JSON
                    data = json.loads(match)
                    
                    # 尝试从不同的路径获取商品列表
                    products = None
                    
                    if isinstance(data, dict):
                        # 尝试不同的 key
                        for key in ['products', 'productList', 'items', 'list', 'wareInfo', 'wareList']:
                            if key in data:
                                products = data[key]
                                break
                        
                        # 尝试嵌套路径
                        if not products and 'result' in data:
                            if isinstance(data['result'], dict):
                                for key in ['products', 'productList', 'items', 'list']:
                                    if key in data['result']:
                                        products = data['result'][key]
                                        break
                    
                    elif isinstance(data, list):
                        products = data
                    
                    if products and isinstance(products, list):
                        for item in products:
                            if isinstance(item, dict):
                                # 尝试提取商品信息
                                sku = item.get('skuId') or item.get('sku') or item.get('id') or item.get('wareId')
                                name = item.get('wname') or item.get('name') or item.get('title')
                                price = item.get('jdPrice') or item.get('price')
                                shop = item.get('shop') or item.get('shopName')
                                image = item.get('imgUrl') or item.get('image') or item.get('pic')
                                
                                if sku:
                                    sku = str(sku)
                                    
                                    # 构建商品信息
                                    book = {
                                        'id': sku,
                                        'name': name if name else f'{keyword}相关商品',
                                        'price': str(price) if price else '价格待定',
                                        'shop': shop if shop else '京东商家',
                                        'url': f'https://item.jd.com/{sku}.html',
                                        'image': ''
                                    }
                                    
                                    # 处理图片 URL
                                    if image:
                                        if image.startswith('//'):
                                            image = 'https:' + image
                                        elif not image.startswith('http'):
                                            image = 'https:' + image
                                        book['image'] = image
                                    
                                    books.append(book)
                                    print(f"从JS解析商品: sku={sku}, name={book['name'][:30]}...")
                    
                except json.JSONDecodeError:
                    continue
                except Exception as e:
                    print(f"解析JS商品数据错误: {e}")
                    continue
        
        # 方式2: 尝试匹配单独的商品信息
        # 京东搜索结果页可能有类似这样的结构
        sku_pattern = r'data-sku=["\'](\d+)["\']'
        skus = re.findall(sku_pattern, html)
        
        if skus and len(skus) > 0:
            # 如果找到了 SKU，但没有找到完整的 JS 数据
            # 尝试从页面中提取对应 SKU 的信息
            for sku in set(skus)[:10]:
                # 查找包含该 SKU 的商品块
                item_pattern = rf'<li[^>]*data-sku=["\']{sku}["\'][^>]*>([\s\S]*?)</li>'
                item_match = re.search(item_pattern, html)
                
                if item_match:
                    item_html = item_match.group(1)
                    
                    # 提取商品名称
                    name = extract_name_from_html(item_html, keyword)
                    
                    # 提取价格
                    price = extract_price_from_html(item_html)
                    
                    # 提取店铺
                    shop = extract_shop_from_html(item_html)
                    
                    # 提取图片
                    image = extract_image_from_html(item_html, sku)
                    
                    book = {
                        'id': sku,
                        'name': name if name else f'{keyword}相关商品',
                        'price': price if price else '价格待定',
                        'shop': shop if shop else '京东商家',
                        'url': f'https://item.jd.com/{sku}.html',
                        'image': image if image else ''
                    }
                    
                    # 检查是否已存在
                    sku_exists = any(b.get('id') == sku for b in books)
                    if not sku_exists:
                        books.append(book)
                        print(f"从HTML块解析商品: sku={sku}, name={book['name'][:30]}...")
        
        return books
        
    except Exception as e:
        print(f"从JavaScript提取商品数据错误: {e}")
        import traceback
        traceback.print_exc()
        return []

def extract_name_from_html(html, keyword):
    """从HTML中提取商品名称"""
    patterns = [
        r'<div[^>]*class="[^"]*p-name[^"]*"[^>]*>[\s\S]*?<em>([\s\S]*?)</em>',
        r'<em>([^<]*?<font[^>]*>[^<]*?</font>[^<]*?)</em>',
        r'<em>([^<]*?)</em>',
        r'title="([^"]+)"',
    ]
    
    for pattern in patterns:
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

def extract_price_from_html(html):
    """从HTML中提取价格"""
    patterns = [
        r'<i>(\d+\.?\d*)</i>',
        r'data-price="([^"]+)"',
        r'¥(\d+\.?\d*)',
        r'¥\s*(\d+\.?\d*)',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, html)
        if match:
            return match.group(1)
    return None

def extract_shop_from_html(html):
    """从HTML中提取店铺"""
    patterns = [
        r'<span class="J_im_icon"><a[^>]*?>([^<]*?)</a>',
        r'data-shop="([^"]+)"',
        r'title="([^"]+店[^"]*)"',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, html)
        if match:
            return match.group(1)
    return None

def extract_image_from_html(html, sku):
    """从HTML中提取图片"""
    patterns = [
        r'data-lazy-img="([^"]+)"',
        r'data-img="([^"]+)"',
        r'src="(//img[^"]+\.jpg[^"]*)"',
        r'src="(//img[^"]+\.png[^"]*)"',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, html)
        if match:
            img_url = match.group(1)
            if img_url.startswith('//'):
                img_url = 'https:' + img_url
            return img_url
    
    return f'https://img10.360buyimg.com/n1/s350x449_jfs/t1/'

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
    name_div = item.find('div', class_=['p-name', 'p-name type-2', 'goods-name'])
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
    for class_name in ['p-name', 'p-name type-2', 'goods_name', 'name', 'title']:
        elements = item.find_all(class_=class_name)
        for elem in elements:
            text = elem.get_text(strip=True)
            if text and len(text) > 5:
                return text
    
    # 方式4: 查找 h3 或 h4 标签
    for tag in ['h3', 'h4', 'h2']:
        headers = item.find_all(tag)
        for header in headers:
            text = header.get_text(strip=True)
            if text and len(text) > 5:
                return text
    
    return None

def extract_price_bs4(item):
    """
    使用 BeautifulSoup 提取商品价格
    """
    # 方式1: 查找价格 div
    price_div = item.find('div', class_=['p-price', 'price', 'goods-price'])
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
        
        # 查找 strong 标签
        strong_tag = price_div.find('strong')
        if strong_tag:
            price_text = strong_tag.get_text(strip=True)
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
    
    # 方式4: 查找 span 标签中的价格
    for class_name in ['price', 'J_price', 'p-price']:
        spans = item.find_all('span', class_=class_name)
        for span in spans:
            price_text = span.get_text(strip=True)
            price_match = re.search(r'(\d+\.?\d*)', price_text)
            if price_match:
                return price_match.group(1)
    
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
    
    # 方式4: 查找店铺名称的 class
    for class_name in ['shop', 'shop-name', 'store', 'store-name']:
        elements = item.find_all(class_=class_name)
        for elem in elements:
            text = elem.get_text(strip=True)
            if text and len(text) > 2:
                return text
    
    return None

def extract_image_bs4(item, sku):
    """
    使用 BeautifulSoup 提取商品图片
    """
    # 方式1: 查找图片 div
    img_div = item.find('div', class_=['p-img', 'img', 'goods-img'])
    if img_div:
        # 查找 img 标签
        img_tag = img_div.find('img')
        if img_tag:
            # 京东图片通常使用 data-lazy-img 或 data-img
            for attr in ['data-lazy-img', 'data-img', 'src', 'data-src']:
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
        for attr in ['data-lazy-img', 'data-img', 'src', 'data-src']:
            img_url = img_tag.get(attr, '')
            if img_url and ('.jpg' in img_url or '.png' in img_url or '.jpeg' in img_url or '.gif' in img_url):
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
    备用方案：当无法解析京东搜索结果时使用
    说明：由于京东反爬机制，无法获取真实商品数据
    """
    print(f"使用备用方案 - 无法获取真实商品数据")
    
    # 创建一个清晰的提示信息
    fallback_books = [
        {
            'id': 'fallback_1',
            'name': f'📦 {keyword} - 京东搜索结果（点击查看详情）',
            'price': '点击查看',
            'shop': '京东商城',
            'url': f'https://search.jd.com/Search?keyword={quote(keyword)}&enc=utf-8',
            'image': '',
            'note': '由于反爬限制，请点击"去京东"查看完整商品列表',
            'is_fallback': True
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
    # 排除备用方案的虚拟 SKU
    if sku.startswith('fallback') or sku.startswith('10001234'):
        return {
            'sku': sku,
            'intro': '',
            'specs': '',
            'description': '',
            'features': []
        }
    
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
        
        # 添加延迟
        time.sleep(0.3)
        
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
            intro_div = soup.find('div', class_=['p-parameter', 'parameter2', 'detail'])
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
            detail_content = soup.find('div', class_=['detail-content', 'book-detail-content', 'm-content', 'detail'])
            if detail_content:
                desc_text = detail_content.get_text(strip=True)
                if desc_text and len(desc_text) > 50:
                    details['description'] = desc_text
            
            # 提取商品特点
            features_ul = soup.find('ul', class_=['p-list', 'feature-list'])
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
        # 排除备用方案的虚拟 SKU
        if sku and not sku.startswith('fallback') and not sku.startswith('10001234'):
            details = get_product_details(sku)
            book['details'] = details
        
        books_with_details.append(book)
    
    return books_with_details

def get_mock_books(keyword):
    return get_fallback_books(keyword)
