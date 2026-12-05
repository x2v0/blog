import json
import os
import re
import datetime
import urllib.request
import urllib.parse
import subprocess

def slugify(text):
    ru = 'абвгдеёжзийклмнопрстуфхцчшщъыьэюя'
    en = 'a b v g d e e zh z i y k l m n o p r s t u f kh ts ch sh shch _ y _ e yu ya'.split(' ')
    mapping = dict(zip(ru, en))
    res = ''.join(mapping.get(c, c) for c in text.lower())
    res = re.sub(r'[^a-z0-9]+', '-', res).strip('-')
    return res[:50]

def send_to_telegram(title, body, slug):
    import os, urllib.request, urllib.parse, time
    try:
        token_path = os.path.expanduser('~/.tg_token')
        channel_path = os.path.expanduser('~/.tg_channel_id')
        if not os.path.exists(token_path) or not os.path.exists(channel_path):
            print('⚠️ Telegram токен или ID канала не найдены.')
            return
        token = open(token_path, 'r').read().strip()
        channel_id = open(channel_path, 'r').read().strip()
        
        # Конвертация Markdown в HTML
        import re
        html_body = re.sub(r'^# (.*?)$', r'<b>\1</b>', body, flags=re.MULTILINE)
        html_body = re.sub(r'^## (.*?)$', r'<b>\1</b>', html_body, flags=re.MULTILINE)
        html_body = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', html_body)
        html_body = re.sub(r'\*(.*?)\*', r'<i>\1</i>', html_body)
        html_body = re.sub(r'`(.*?)`', r'<code>\1</code>', html_body)
        html_body = html_body.replace('<', '&lt;').replace('>', '&gt;')
        html_body = html_body.replace('&lt;b&gt;', '<b>').replace('&lt;/b&gt;', '</b>')
        html_body = html_body.replace('&lt;i&gt;', '<i>').replace('&lt;/i&gt;', '</i>')
        html_body = html_body.replace('&lt;code&gt;', '<code>').replace('&lt;/code&gt;', '</code>')
        
        footer = f"\n\n<a href='https://x2v0.github.io/blog/#{slug}'>🔗 Читать на сайте</a>"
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
            if current_part:
                parts.append(current_part.strip())
        else:
            parts = [html_body]
            
        url = f'https://api.telegram.org/bot{token}/sendMessage'
        for i, part in enumerate(parts):
            text = part
            if i == 0:
                text = f'<b>{title}</b>\n\n' + text
            if i == len(parts) - 1:
                text += footer
                
            data = urllib.parse.urlencode({
                'chat_id': channel_id, 'text': text,
                'parse_mode': 'HTML', 'disable_web_page_preview': 'true'
            }).encode('utf-8')
            req = urllib.request.Request(url, data=data)
            urllib.request.urlopen(req)
            if i < len(parts) - 1:
                time.sleep(1)
        print('✅ Пост опубликован в Telegram-канале!')
    except Exception as e:
        print(f'⚠️ Ошибка публикации в Telegram: {e}')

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

if os.path.exists('index.json'):
    with open('index.json', 'r', encoding='utf-8') as f:
        index = json.load(f)
else:
    index = []

# Ищем пост по slug или точному заголовку
existing = next((p for p in index if p['slug'] == slug or p['title'].lower() == title.lower()), None)
os.makedirs('posts', exist_ok=True)

if existing:
    print(f'🔄 Обновляем существующий пост: {existing["id"]}')
    post_id = existing['id']
    discussion = existing.get('discussion_number')
    existing['title'] = title
    existing['date'] = date_now
    existing['excerpt'] = body[:150].replace('\n', ' ') + '...'
else:
    max_id = 0
    for p in index:
        if p['id'].startswith('post-') and p['id'][5:].isdigit():
            max_id = max(max_id, int(p['id'][5:]))
    post_id = f'post-{max_id + 1}'
    discussion = None
    print(f'🆕 Создаем новый пост: {post_id}')
    index.insert(0, {
        'id': post_id, 'slug': slug, 'title': title, 'author': 'x2v0',
        'date': date_now, 'excerpt': body[:150].replace('\n', ' ') + '...',
        'discussion_number': None
    })

with open(f'posts/{slug}.json', 'w', encoding='utf-8') as f:
    json.dump({'id': post_id, 'body': body, 'discussion_number': discussion}, f, ensure_ascii=False, indent=2)

with open('index.json', 'w', encoding='utf-8') as f:
    json.dump(index, f, ensure_ascii=False, indent=2)

print(f'✅ Пост сохранен как posts/{slug}.json')

# Отправляем в Telegram
send_to_telegram(title, body, slug)

# Git Push
print('📦 Отправляем на GitHub...')
try:
    subprocess.run(['git', 'add', '.'], check=True)
    subprocess.run(['git', 'commit', '-m', f'feat(blog): {title}'], check=True)
    subprocess.run(['git', 'push', 'origin', 'main'], check=True)
    print('✅ Успешно запушено в main!')
except subprocess.CalledProcessError as e:
    print(f'⚠️ Ошибка Git: {e}')

# Удаляем черновик
if os.path.exists('post.md'):
    os.remove('post.md')
    print('🗑️ Черновик post.md удален.')
