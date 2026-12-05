import json
import os
import re
import datetime

def slugify(text):
    ru = 'абвгдеёжзийклмнопрстуфхцчшщъыьэюя'
    en = 'a b v g d e e zh z i y k l m n o p r s t u f kh ts ch sh shch _ y _ e yu ya'.split(' ')
    mapping = dict(zip(ru, en))
    res = ''.join(mapping.get(c, c) for c in text.lower())
    res = re.sub(r'[^a-z0-9]+', '-', res).strip('-')
    return res[:50]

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

# Ищем пост по slug, либо по совпадению первых 15 символов (защита от разной транслитерации)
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
        'id': post_id, 'slug': slug, 'title': title,
        'date': date_now, 'excerpt': body[:150].replace('\n', ' ') + '...',
        'discussion_number': None
    })

with open(f'posts/{slug}.json', 'w', encoding='utf-8') as f:
    json.dump({'id': post_id, 'body': body, 'discussion_number': discussion}, f, ensure_ascii=False, indent=2)

with open('index.json', 'w', encoding='utf-8') as f:
    json.dump(index, f, ensure_ascii=False, indent=2)

print(f'✅ Успешно! Пост сохранен как posts/{slug}.json')
if os.path.exists('post.md'):
import subprocess
    print('📦 Отправляем на GitHub...')
    try:
        subprocess.run(['git', 'add', '.'], check=True)
        subprocess.run(['git', 'commit', '-m', f'feat(blog): публикация {title}'], check=True)
        subprocess.run(['git', 'push', 'origin', 'main'], check=True)
        print('✅ Успешно запушено в main!')
    except subprocess.CalledProcessError as e:
        print(f'⚠️ Ошибка Git: {e}')

    os.remove('post.md')
    print('🗑️ Черновик post.md удален.')
