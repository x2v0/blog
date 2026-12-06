import json
import os
import re
import subprocess
import datetime
import xml.etree.ElementTree as ET

target_id = 'post-36'

with open('index.json', 'r', encoding='utf-8') as f:
    index = json.load(f)

post_data = next((p for p in index if p['id'] == target_id), None)
if not post_data:
    print('⚠️ Пост не найден.')
    exit(1)

slug = post_data['slug']
post_file = f'posts/{slug}.json'
with open(post_file, 'r', encoding='utf-8') as f:
    body_data = json.load(f)
    body = body_data['body']

# Текст, который мы добавляем в конец поста
addendum = '''
---

## 📢 Бонус: Автоматический постинг в Telegram и ВКонтакте

Зачем писать в стол? Наш скрипт `publish.py` (в варианте с клонированием) уже умеет автоматически отправлять анонсы в Telegram-канал и группу ВК. Вам нужно только получить токены.

### 1. Настройка Telegram
1. В Telegram найдите бота **`@BotFather`**. Отправьте ему `/newbot`, придумайте имя и получите **токен** (длинная строка).
2. Создайте свой публичный канал (например, `@my_blog`).
3. Добавьте своего бота в канал как администратора (права: только «Публикация сообщений»).
4. Сохраните токен и ID канала в Termux:
```bash
echo -n "ВАШ_ТОКЕН" > ~/.tg_token
echo -n "@ваш_канал" > ~/.tg_channel_id
```

### 2. Настройка ВКонтакте
1. Создайте публичную страницу (группу) ВК.
2. Зайдите в Управление -> Работа с API -> Создайте ключ доступа. Поставьте галочку **«Стена»**.
3. Скопируйте **Токен** и **ID группы** (число из адресной строки).
4. Сохраните их в Termux:
```bash
echo -n "ВАШ_ТОКЕН_ВК" > ~/.vk_token
echo -n "-ВАШ_ID_ГРУППЫ" > ~/.vk_group_id
```
*(Обратите внимание на минус перед ID группы, он обязателен)*.

Теперь при запуске `python3 publish.py` скрипт сам разошлет ваш пост по всем каналам. Настоящая автоматизация!

А после нас, теперь это задание для школьников 7-8 класса.
'''

if 'Настройка Telegram' not in body:
    body_data['body'] = body + addendum
    with open(post_file, 'w', encoding='utf-8') as f:
        json.dump(body_data, f, ensure_ascii=False, indent=2)
    print('✅ Текст поста обновлен (добавлены инструкции по Telegram и ВК).')
    
    # Обновляем excerpt в index.json
    clean_body = re.sub(r'[#*`>]', '', body_data['body'])
    clean_body = re.sub(r'\s+', ' ', clean_body).strip()
    post_data['excerpt'] = clean_body[:150] + '...'
    with open('index.json', 'w', encoding='utf-8') as f:
        json.dump(index, f, ensure_ascii=False, indent=2)
else:
    print('⚠️ Инструкции уже добавлены в этот пост.')

# Пересборка search-index.json
search_data = []
for p in index:
    post_file = f"posts/{p['slug']}.json"
    if os.path.exists(post_file):
        with open(post_file, 'r', encoding='utf-8') as pf:
            body_text = json.load(pf).get('body', '')
            clean_text = re.sub(r'[#*`>]', '', body_text).lower()
            search_data.append({'id': p['id'], 'text': clean_text})
with open('search-index.json', 'w', encoding='utf-8') as sf:
    json.dump(search_data, sf, ensure_ascii=False)

# Пересборка RSS
rss = ET.Element('rss', version='2.0')
channel = ET.SubElement(rss, 'channel')
ET.SubElement(channel, 'title').text = 'Блог x2v0'
ET.SubElement(channel, 'link').text = 'https://x2v0.github.io/blog/'
ET.SubElement(channel, 'description').text = 'Дневник разработки. 100% vibe-coding на телефоне.'
for p in index[:20]:
    item = ET.SubElement(channel, 'item')
    ET.SubElement(item, 'title').text = p['title']
    link = f"https://x2v0.github.io/blog/#{p['id']}"
    ET.SubElement(item, 'link').text = link
    ET.SubElement(item, 'guid').text = link
    try:
        dt = datetime.datetime.strptime(p['date'], '%Y-%m-%d %H:%M')
        ET.SubElement(item, 'pubDate').text = dt.strftime('%a, %d %b %Y %H:%M:%S +0300')
    except:
        pass
    ET.SubElement(item, 'description').text = p['excerpt']
tree = ET.ElementTree(rss)
tree.write('rss.xml', encoding='utf-8', xml_declaration=True)

print('📦 Отправляем на GitHub...')
subprocess.run(['git', 'add', '.'], check=True)
subprocess.run(['git', 'commit', '-m', 'docs: добавлены инструкции по Telegram и ВК в статью'], check=True)
subprocess.run(['git', 'push', 'origin', 'main'], check=True)
print('🎉 Все изменения успешно запушены!')
