import json
import os
import re
import datetime
import urllib.request
import urllib.parse
import subprocess
import time
import mimetypes
import uuid
import xml.etree.ElementTree as ET

def slugify(text):
    ru = 'абвгдеёжзийклмнопрстуфхцчшщъыьэюя'
    en = 'a b v g d e e zh z i y k l m n o p r s t u f kh ts ch sh shch _ y _ e yu ya'.split(' ')
    mapping = dict(zip(ru, en))
    res = ''.join(mapping.get(c, c) for c in text.lower())
    res = re.sub(r'[^a-z0-9]+', '-', res).strip('-')
    return res[:50]

def generate_sitemap():
    urlset = '<?xml version="1.0" encoding="UTF-8"?>\n'
    urlset += '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    urlset += '  <url>\n'
    urlset += '    <loc>https://x2v0.github.io/blog/</loc>\n'
    urlset += '    <changefreq>daily</changefreq>\n'
    urlset += '    <priority>1.0</priority>\n'
    urlset += '  </url>\n'
    urlset += '</urlset>\n'
    with open('sitemap.xml', 'w', encoding='utf-8') as f:
        f.write(urlset)
    print('✅ sitemap.xml обновлен.')

def generate_rss():
    if not os.path.exists('index.json'):
        return
    with open('index.json', 'r', encoding='utf-8') as f:
        posts = json.load(f)
    
    rss = ET.Element('rss', version='2.0')
    channel = ET.SubElement(rss, 'channel')
    ET.SubElement(channel, 'title').text = 'Блог x2v0'
    ET.SubElement(channel, 'link').text = 'https://x2v0.github.io/blog/'
    ET.SubElement(channel, 'description').text = 'Дневник разработки. 100% vibe-coding на телефоне.'
    ET.SubElement(channel, 'language').text = 'ru'
    
    for post in posts[:20]:
        item = ET.SubElement(channel, 'item')
        ET.SubElement(item, 'title').text = post['title']
        link = f"https://x2v0.github.io/blog/#{post['id']}"
        ET.SubElement(item, 'link').text = link
        ET.SubElement(item, 'guid').text = link
        
        try:
            dt = datetime.datetime.strptime(post['date'], '%Y-%m-%d %H:%M')
            ET.SubElement(item, 'pubDate').text = dt.strftime('%a, %d %b %Y %H:%M:%S +0300')
        except:
            pass
            
        ET.SubElement(item, 'description').text = post['excerpt']
        
    tree = ET.ElementTree(rss)
    tree.write('rss.xml', encoding='utf-8', xml_declaration=True)
    print('✅ rss.xml обновлен.')

def md_to_tg_html(text):
    import re
    # 1. Вырезаем все блоки кода ```...``` и сохраняем их в список
    code_blocks = []
    def save_code_block(match):
        lang = match.group(1)
        code = match.group(2)
        # Экранируем HTML внутри самого кода, чтобы Telegram его не сломал
        code = code.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        code_blocks.append(code)
        return f"{{CODE_BLOCK_{len(code_blocks)-1}}}" # Вставляем временный маркер

    # Ищем блоки кода с указанием языка или без
    text = re.sub(r'```(\w*)\n(.*?)```', save_code_block, text, flags=re.DOTALL)

    # 2. Экранируем оставшийся текст (вне блоков кода)
    text = text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

    # 3. Применяем форматирование Markdown
    text = re.sub(r'^# (.*?)$', r'<b>\1</b>', text, flags=re.MULTILINE)
    text = re.sub(r'^## (.*?)$', r'<b>\1</b>', text, flags=re.MULTILINE)
    text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', text)
    text = re.sub(r'\*(.*?)\*', r'<i>\1</i>', text)
    text = re.sub(r'`(.*?)`', r'<code>\1</code>', text)

    # 4. Возвращаем блоки кода на место, оборачивая их в <pre><code>
    for i, code in enumerate(code_blocks):
        block_html = f'<pre><code>{code}</code></pre>'
        text = text.replace(f"{{CODE_BLOCK_{i}}}", block_html)

    return text

def send_telegram_photo(token, chat_id, image_path, caption):
    url = f'https://api.telegram.org/bot{token}/sendPhoto'
    boundary = uuid.uuid4().hex
    with open(image_path, 'rb') as f:
        img_data = f.read()
    filename = os.path.basename(image_path)
    mime = mimetypes.guess_type(image_path)[0] or 'image/jpeg'
    parts = []
    parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="chat_id"\r\n\r\n{chat_id}\r\n'.encode('utf-8'))
    parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="caption"\r\n\r\n{caption}\r\n'.encode('utf-8'))
    parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="parse_mode"\r\n\r\nHTML\r\n'.encode('utf-8'))
    parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="photo"; filename="{filename}"\r\nContent-Type: {mime}\r\n\r\n'.encode('utf-8'))
    parts.append(img_data)
    parts.append(f'\r\n--{boundary}--\r\n'.encode('utf-8'))
    req = urllib.request.Request(url, data=b''.join(parts))
    req.add_header('Content-Type', f'multipart/form-data; boundary={boundary}')
    urllib.request.urlopen(req)

def send_to_telegram(title, body, slug):
    try:
        token = open(os.path.expanduser('~/.tg_token'), 'r').read().strip()
        channel_id = open(os.path.expanduser('~/.tg_channel_id'), 'r').read().strip()
        img_match = re.search(r'!\[.*?\]\((.*?)\)', body)
        image_path = img_match.group(1) if img_match else None
        if image_path and not os.path.exists(image_path):
            image_path = None
        if image_path:
            body = re.sub(r'!\[.*?\]\(.*?\)', '', body)
        html_body = md_to_tg_html(body).strip()
        footer = f"\n\n<a href='https://x2v0.github.io/blog/#{slug}'>🔗 Читать на сайте</a>"
        if image_path and len(html_body) + len(footer) + len(title) < 1000:
            caption = f'<b>{title}</b>\n\n{html_body}{footer}'
            send_telegram_photo(token, channel_id, image_path, caption)
            print('✅ Пост с картинкой отправлен в Telegram!')
            return
        if image_path:
            send_telegram_photo(token, channel_id, image_path, f'<b>{title}</b>')
            time.sleep(2)
        max_len = 4000 - len(footer) - len(title) - 20
        parts = []
        if len(html_body) > max_len:
            paragraphs = html_body.split('\n\n')
            current_part = ''
            for p in paragraphs:
                if len(current_part) + len(p) < max_len:
                    current_part += p + '\n\n'
                else:
                    parts.append(current_part.strip())
                    current_part = p + '\n\n'
            if current_part: parts.append(current_part.strip())
        else:
            parts = [html_body]
        url = f'https://api.telegram.org/bot{token}/sendMessage'
        for i, part in enumerate(parts):
            text = part
            if i == 0: text = f'<b>{title}</b>\n\n' + text
            if i == len(parts) - 1: text += footer
            data = urllib.parse.urlencode({
                'chat_id': channel_id, 'text': text,
                'parse_mode': 'HTML', 'disable_web_page_preview': 'true'
            }).encode('utf-8')
            urllib.request.urlopen(urllib.request.Request(url, data=data))
            if i < len(parts) - 1: time.sleep(1)
        print('✅ Текстовый пост отправлен в Telegram!')
    except Exception as e:
        print(f'⚠️ Ошибка Telegram: {e}')

if not os.path.exists('post.md'):
    print('❌ post.md не найден!')
    exit(1)

with open('post.md', 'r', encoding='utf-8') as f:
    lines = f.readlines()

title = 'Без названия'
body_start = 0
for i, line in enumerate(lines):
    if line.strip().startswith('#'):
        title = line.strip('# \n')
        body_start = i + 1
        break

body = ''.join(lines[body_start:]).strip()
slug = slugify(title)
date_now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')

if os.path.exists('index.json'):
    with open('index.json', 'r', encoding='utf-8') as f:
        index = json.load(f)
else:
    index = []

existing = next((p for p in index if p['slug'] == slug or p['title'].lower() == title.lower()), None)
os.makedirs('posts', exist_ok=True)

if existing:
    print(f'🔄 Обновляем: {existing["id"]}')
    post_id = existing['id']
    existing['title'] = title
    existing['date'] = date_now
    existing['excerpt'] = body[:150].replace('\n', ' ') + '...'
else:
    max_id = 0
    for p in index:
        if p['id'].startswith('post-') and p['id'][5:].isdigit():
            max_id = max(max_id, int(p['id'][5:]))
    post_id = f'post-{max_id + 1}'
    print(f'🆕 Создаем: {post_id}')
    index.insert(0, {
        'id': post_id, 'slug': slug, 'title': title, 'author': 'x2v0',
        'date': date_now, 'excerpt': body[:150].replace('\n', ' ') + '...',
        'discussion_number': None
    })

with open(f'posts/{slug}.json', 'w', encoding='utf-8') as f:
    json.dump({'id': post_id, 'body': body}, f, ensure_ascii=False, indent=2)
with open('index.json', 'w', encoding='utf-8') as f:
    json.dump(index, f, ensure_ascii=False, indent=2)

# Генерируем RSS перед отправкой
generate_rss()
    generate_sitemap()

send_to_telegram(title, body, slug)

print('📦 Отправляем на GitHub...')
try:
    subprocess.run(['git', 'add', '.'], check=True)
    subprocess.run(['git', 'commit', '-m', f'feat(blog): {title}'], check=True)
    subprocess.run(['git', 'push', 'origin', 'main'], check=True)
    print('✅ Запушено в main!')
except subprocess.CalledProcessError:
    print('⚠️ Ошибка Git.')

if os.path.exists('post.md'):
    os.remove('post.md')
    print('🗑️ Черновик удален.')
