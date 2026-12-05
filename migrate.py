import json
import os
import re
import shutil

def slugify(text):
    # Простой транслит для URL (без внешних библиотек)
    ru = 'абвгдеёжзийклмнопрстуфхцчшщъыьэюя'
    en = 'a b v g d e e zh z i y k l m n o p r s t u f kh ts ch sh shch _ y _ e yu ya'.split(' ')
    mapping = dict(zip(ru, en))
    res = ''.join(mapping.get(c, c) for c in text.lower())
    res = re.sub(r'[^a-z0-9]+', '-', res).strip('-')
    return res[:50]

print('🚀 Начинаем миграцию...')

if not os.path.exists('tree.json'):
    print('❌ tree.json не найден!')
    exit(1)

with open('tree.json', 'r', encoding='utf-8') as f:
    old_data = json.load(f)

os.makedirs('posts', exist_ok=True)
new_index = []

for post in old_data:
    subject = post.get('subject', 'Без названия')
    # Пропускаем мусорные посты (как раз наш дубль)
    if subject == 'Без названия' or 'title: Почему я бью все рекорды' in post.get('body', ''):
        print(f'🗑️ Пропущен мусорный пост: {post.get("id")}')
        continue

    slug = slugify(subject)
    if not slug:
        slug = post.get('id', 'post')
        
    # 1. Сохраняем полный текст поста
    body_data = {
        'id': post.get('id'),
        'body': post.get('body', ''),
        'discussion_number': post.get('discussion_number')
    }
    with open(f'posts/{slug}.json', 'w', encoding='utf-8') as f:
        json.dump(body_data, f, ensure_ascii=False, indent=2)
        
    # 2. Добавляем в легкий индекс
    excerpt = post.get('body', '')[:150].replace('\n', ' ') + '...'
    new_index.append({
        'id': post.get('id'),
        'slug': slug,
        'title': subject,
        'date': post.get('date'),
        'excerpt': excerpt,
        'discussion_number': post.get('discussion_number')
    })

# 3. Сохраняем легкий индекс
with open('index.json', 'w', encoding='utf-8') as f:
    json.dump(new_index, f, ensure_ascii=False, indent=2)

print(f'✅ Миграция завершена. Обработано постов: {len(new_index)}')
