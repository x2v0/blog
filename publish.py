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
    code_blocks = []
    def save_code_block(match):
        lang = match.group(1).strip()
        code = match.group(2)
        # Экранируем HTML внутри самого кода, чтобы Telegram его не сломал
        code = code.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        # Если язык не указан, ставим просто 'code' для базовой подсветки
        if not lang:
            lang = 'code'
        block_html = f'<pre><code class="language-{lang}">{code}</code></pre>'
        code_blocks.append(block_html)
        return f'{{CODE_BLOCK_{len(code_blocks)-1}}}'
    
    # Ищем блоки кода с указанием языка или без
    text = re.sub(r'```(\w*)\n(.*?)```', save_code_block, text, flags=re.DOTALL)
    
    # Экранируем оставшийся текст
    text = text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    
    # Применяем форматирование Markdown
    text = re.sub(r'^# (.*?)$', r'<b>\1</b>', text, flags=re.MULTILINE)
    text = re.sub(r'^## (.*?)$', r'<b>\1</b>', text, flags=re.MULTILINE)
    text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', text)
    text = re.sub(r'\*(.*?)\*', r'<i>\1</i>', text)
    text = re.sub(r'`(.*?)`', r'<code>\1</code>', text)
    
    # Возвращаем блоки кода на место
    for i, block_html in enumerate(code_blocks):
        text = text.replace(f'{{CODE_BLOCK_{i}}}', block_html)
        
    return text

def send_telegram_photo(token, chat_id, image_path, caption):
    url = f'https://api.telegram.org/bot{token}/sendPhoto'
    boundary = uuid.uuid4().hex
    with open(image_path, 'rb') as f:
        img_data = f.read()
    filename = os.path.basename(image_path)
    mime = mimetypes.guess_type(image_path)[0] or 'image/jpeg'
    parts = [
        f'--{boundary}\r\nContent-Disposition: form-data; name="chat_id"\r\n\r\n{chat_id}\r\n'.encode('utf-8'),
        f'--{boundary}\r\nContent-Disposition: form-data; name="caption"\r\n\r\n{caption}\r\n'.encode('utf-8'),
        f'--{boundary}\r\nContent-Disposition: form-data; name="parse_mode"\r\n\r\nHTML\r\n'.encode('utf-8'),
        f'--{boundary}\r\nContent-Disposition: form-data; name="photo"; filename="{filename}"\r\nContent-Type: {mime}\r\n\r\n'.encode('utf-8'),
        img_data,
        f'\r\n--{boundary}--\r\n'.encode('utf-8')
    ]
    req = urllib.request.Request(url, data=b''.join(parts))
    req.add_header('Content-Type', f'multipart/form-data; boundary={boundary}')
    urllib.request.urlopen(req)

def get_tg_teaser(title, body):
    body = body.strip()
    
    # 1. Удаляем заголовок из начала body (если он там есть с решеткой)
    if body.startswith('#'):
        lines = body.split('\n')
        if lines[0].strip('# ').strip() == title:
            body = '\n'.join(lines[1:]).strip()
    
    # 2. Если заголовок просто повторяется в начале текста без решетки
    if body.startswith(title):
        body = body[len(title):].strip()
        
    limit = 300
    if len(body) <= limit:
        return re.sub(r'!\[.*?\]\(.*?\)', '', body).strip()
        
    teaser = body[:limit]
    
    # Проверяем, не разорвали ли мы блок кода ```
    if teaser.count('```') % 2 != 0:
        end_code = body.find('```', limit)
        if end_code != -1:
            teaser = body[:end_code+3]
            
    # Убираем markdown картинок из превью
    teaser = re.sub(r'!\[.*?\]\(.*?\)', '', teaser).strip()
    
    if len(teaser) < len(body):
        teaser += '\n\n...'
        
    return teaser

def send_to_telegram(title, excerpt, body, post_id):
    try:
        token = open(os.path.expanduser('~/.tg_token'), 'r').read().strip()
        channel_id = open(os.path.expanduser('~/.tg_channel_id'), 'r').read().strip()
        
        img_match = re.search(r'!\[.*?\]\((.*?)\)', body)
        image_path = img_match.group(1) if img_match else None
        if image_path and not os.path.exists(image_path):
            image_path = None
            
        # Генерируем умный тизер
        teaser = get_tg_teaser(title, body)
        html_excerpt = md_to_tg_html(teaser).strip()
        
        title_link = f'<a href="https://x2v0.github.io/blog/#{post_id}"><b>{title}</b></a>'
        footer = f"\n\n<a href='https://x2v0.github.io/blog/#{post_id}'>👉 Читать полностью на сайте</a>"
        final_text = f'{title_link}\n\n{html_excerpt}{footer}'
        
        if image_path and len(final_text) < 1024:
            send_telegram_photo(token, channel_id, image_path, final_text)
            print('✅ Анонс с картинкой отправлен в Telegram!')
        else:
            if image_path:
                send_telegram_photo(token, channel_id, image_path, f'<b>{title}</b>')
                time.sleep(2)
            url = f'https://api.telegram.org/bot{token}/sendMessage'
            data = urllib.parse.urlencode({
                'chat_id': channel_id, 'text': final_text,
                'parse_mode': 'HTML', 'disable_web_page_preview': 'true'
            }).encode('utf-8')
            urllib.request.urlopen(urllib.request.Request(url, data=data))
            print('✅ Текстовый анонс отправлен в Telegram!')
    except Exception as e:
        print(f'⚠️ Ошибка Telegram: {e}')

def send_to_vk(title, excerpt, post_id):
    try:
        token_path = os.path.expanduser('~/.vk_token')
        group_path = os.path.expanduser('~/.vk_group_id')
        if not os.path.exists(token_path) or not os.path.exists(group_path):
            print('⚠️ VK токен или ID группы не найдены.')
            return
        
        token = open(token_path, 'r').read().strip()
        group_id = open(group_path, 'r').read().strip()
        
        # Формируем текст: Заголовок, превью и ссылка
        url_site = f'https://x2v0.github.io/blog/#{post_id}'
        text = f'{title}\n\n{excerpt}\n\n👉 Читать полностью: {url_site}'
        
        params = {
            'access_token': token,
            'v': '5.199',
            'owner_id': group_id,
            'from_group': '1',
            'message': text
        }
        
        url = 'https://api.vk.com/method/wall.post?' + urllib.parse.urlencode(params)
        response = urllib.request.urlopen(url)
        result = json.loads(response.read().decode('utf-8'))
        
        if 'response' in result:
            print('✅ Пост опубликован в VK!')
        else:
            print(f'⚠️ Ошибка VK: {result.get("error")}')
    except Exception as e:
        print(f'⚠️ Системная ошибка VK: {e}')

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
    elif line.strip():
        title = line.strip()
        body_start = i + 1
        break

body = ''.join(lines[body_start:]).strip()
slug = slugify(title)
date_now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')

# Генерация идеального превью (без #, *, `, > и без дублей заголовка)
clean_body = re.sub(r'!\[.*?\]\(.*?\)', '', body) # Убираем картинки
clean_body = re.sub(r'```.*?```', '', clean_body, flags=re.DOTALL) # Убираем блоки кода
clean_body = re.sub(r'[#*`>]', '', clean_body) # Убираем остатки Markdown
clean_body = re.sub(r'\s+', ' ', clean_body).strip()
excerpt = clean_body[:150]
if len(clean_body) > 150:
    excerpt = excerpt.rsplit(' ', 1)[0] + '...'
else:
    excerpt += '...'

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
    existing['excerpt'] = excerpt
else:
    max_id = 0
    for p in index:
        if p['id'].startswith('post-') and p['id'][5:].isdigit():
            max_id = max(max_id, int(p['id'][5:]))
    post_id = f'post-{max_id + 1}'
    print(f'🆕 Создаем: {post_id}')
    index.insert(0, {
        'id': post_id, 'slug': slug, 'title': title, 'author': 'x2v0',
        'excerpt': excerpt,
        'date': date_now,
        'discussion_number': None
    })

with open(f'posts/{slug}.json', 'w', encoding='utf-8') as f:
    json.dump({'id': post_id, 'body': body}, f, ensure_ascii=False, indent=2)
with open('index.json', 'w', encoding='utf-8') as f:
    json.dump(index, f, ensure_ascii=False, indent=2)

# Генерация поискового индекса (полный текст всех постов)
search_data = []
for p in index:
    post_file = f"posts/{p['slug']}.json"
    if os.path.exists(post_file):
        with open(post_file, 'r', encoding='utf-8') as pf:
            body_text = json.load(pf).get('body', '')
            # Очищаем от Markdown-символов для поиска
            clean_text = re.sub(r'[#*`>]', '', body_text).lower()
            search_data.append({'id': p['id'], 'text': clean_text})
with open('search-index.json', 'w', encoding='utf-8') as sf:
    json.dump(search_data, sf, ensure_ascii=False)
print('✅ search-index.json обновлен.')

generate_rss()
generate_sitemap()
send_to_telegram(title, excerpt, body, post_id)
send_to_vk(title, excerpt, post_id)

print('📦 Отправляем на GitHub...')
try:
    subprocess.run(['git', 'add', '.'], check=True)
    subprocess.run(['git', 'commit', '-m', f'feat(blog): {title}'], check=True)
    subprocess.run(['git', 'push', 'origin', 'main'], check=True)
    print('✅ Запушено в main!')
except subprocess.CalledProcessError:
    print('⚠️ Ошибка Git.')

    # --- Автоматическая синхронизация с Codeberg (Pages) ---
    print('📦 Синхронизация с Codeberg...')
    try:
        subprocess.run(['git', 'checkout', 'pages'], check=True)
        subprocess.run(['git', 'checkout', 'master', '--', 'index.html', 'index.json', 'search-index.json', 'rss.xml', 'sitemap.xml', 'posts/'], check=True)
        subprocess.run(['git', 'add', '.'], check=True)
        subprocess.run(['git', 'commit', '-m', f'chore: sync Codeberg ({title})'], check=True)
        subprocess.run(['git', 'push', 'codeberg', 'pages'], check=True)
        print('✅ Codeberg обновлен!')
    except subprocess.CalledProcessError as e:
        print(f'⚠️ Ошибка синхронизации Codeberg: {e}')
    finally:
        # Возвращаемся на master в любом случае
        subprocess.run(['git', 'checkout', 'master'], check=True)
    # --- Создание ZIP для htmlkin.ru (в папку ~/dwn) ---
    import zipfile
    print('📦 Создаем ZIP-архив для htmlkin.ru в ~/dwn...')
    try:
        static_files = ['index.html', 'index.json', 'search-index.json', 'rss.xml', 'sitemap.xml', 'comments.html', 'marked.min.js']
        static_dirs = ['posts', 'images']
        zip_path = os.path.expanduser('~/dwn/blog_static.zip')
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for f in static_files:
                if os.path.exists(f):
                    zipf.write(f)
            for d in static_dirs:
                if os.path.exists(d):
                    for root, dirs, files in os.walk(d):
                        for file in files:
                            file_path = os.path.join(root, file)
                            zipf.write(file_path)
        print(f'✅ ZIP создан: {zip_path}. Загрузи его на htmlkin.ru')
    except Exception as e:
        print(f'⚠️ Ошибка создания ZIP: {e}')
if os.path.exists('post.md'):
    os.remove('post.md')
    print('🗑️ Черновик удален.')
