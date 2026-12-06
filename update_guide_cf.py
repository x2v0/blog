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

## 🌩️ Эксперимент: Переезд на Cloudflare Pages

После того как мы собрали блог, возник логичный вопрос: «А что, если GitHub Pages упадет или трафик превысит лимиты?». Мы решили протестировать **Cloudflare Pages** (и Workers) — платформу, которая обещает безлимитный трафик и глобальный CDN.

**Что мы сделали:**
1. Создали бесплатный аккаунт Cloudflare.
2. Подключили наш GitHub-репозиторий.
3. Настроили сборку. Так как блог статический, мы сказали Cloudflare: *«Не собирай ничего (exit 0), просто возьми папку / и раздай файлы»*.
4. Добавили `wrangler.toml` и `.assetsignore`, чтобы Cloudflare не выкладывал в открытый доступ папку `.git` с историей коммитов.

**Результат (Workers.dev):**
Сайт успешно собрался и доступен по адресу `https://blog1.valeriy-onuchin.workers.dev`.

**Но тут вылезли подводные камни:**
*   **Проблемы с доменом `.workers.dev`:** В некоторых регионах (например, в РФ) этот домен может блокироваться провайдерами. Без VPN сайт может загружаться частично или выдавать ошибку `Failed to fetch` при попытке подгрузить `index.json`.
*   **Блокировки User-Agent:** Cloudflare включает «Browser Integrity Check» для бесплатных доменов `*.workers.dev`. Иногда он блокирует `fetch`-запросы от скриптов, если заголовки кажутся ему подозрительными.
*   **Кэш браузера:** Если вы обновляете файлы на GitHub, браузер (особенно Chrome) может держать старую версию `index.json` в кэше, из-за чего `fetch` будет возвращать 404.

**Вывод:** Cloudflare Pages — это мощный и быстрый инструмент. Но для реального использования лучше привязать к нему **свой кастомный домен** (например, `blog.x2v0.ru`). На кастомных доменах можно отключить «Browser Integrity Check», и блокировки исчезнут. Пока мы оставили GitHub Pages как основную площадку, а Cloudflare — как запасную и тестовую.

Блог жив, код работает, а мы идем дальше. 🚀
'''

if 'Cloudflare Pages' not in body:
    body_data['body'] = body + addendum
    with open(post_file, 'w', encoding='utf-8') as f:
        json.dump(body_data, f, ensure_ascii=False, indent=2)
    print('✅ Текст поста дополнен разделом про Cloudflare.')
    
    # Обновляем excerpt в index.json
    clean_body = re.sub(r'[#*`>]', '', body_data['body'])
    clean_body = re.sub(r'\s+', ' ', clean_body).strip()
    post_data['excerpt'] = clean_body[:150] + '...'
    with open('index.json', 'w', encoding='utf-8') as f:
        json.dump(index, f, ensure_ascii=False, indent=2)
else:
    print('⚠️ Раздел про Cloudflare уже добавлен в этот пост.')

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
subprocess.run(['git', 'commit', '-m', 'docs: добавлен раздел про эксперимент с Cloudflare Pages'], check=True)
subprocess.run(['git', 'push', 'origin', 'main'], check=True)
print('🎉 Все изменения успешно запушены!')
