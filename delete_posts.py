import json
import os
import re
import subprocess
import datetime
import xml.etree.ElementTree as ET

titles_to_delete = [
    'Как создать блог на GitHub Pages: пошаговая инструкция',
    'Тест полного пайплайна',
    'Ура, канал работает!',
    'Тест дублирования в Telegram',
    'Полный автопилот: Telegram и Git в publish.py'
]

print('🧹 Начинаем удаление постов (кроме "Тест картинок и кода")...')
with open('index.json', 'r', encoding='utf-8') as f:
    index = json.load(f)

new_index = []
deleted_count = 0

for post in index:
    if post['title'] in titles_to_delete:
        post_file = f"posts/{post['slug']}.json"
        if os.path.exists(post_file):
            os.remove(post_file)
        deleted_count += 1
        print(f'  🗑️ Удален: {post["title"]}')
    else:
        new_index.append(post)

with open('index.json', 'w', encoding='utf-8') as f:
    json.dump(new_index, f, ensure_ascii=False, indent=2)

# 1. Пересборка search-index.json
search_data = []
for p in new_index:
    post_file = f"posts/{p['slug']}.json"
    if os.path.exists(post_file):
        with open(post_file, 'r', encoding='utf-8') as pf:
            body_text = json.load(pf).get('body', '')
            clean_text = re.sub(r'[#*`>]', '', body_text).lower()
            search_data.append({'id': p['id'], 'text': clean_text})
with open('search-index.json', 'w', encoding='utf-8') as sf:
    json.dump(search_data, sf, ensure_ascii=False)

# 2. Пересборка RSS
rss = ET.Element('rss', version='2.0')
channel = ET.SubElement(rss, 'channel')
ET.SubElement(channel, 'title').text = 'Блог x2v0'
ET.SubElement(channel, 'link').text = 'https://x2v0.github.io/blog/'
ET.SubElement(channel, 'description').text = 'Дневник разработки. 100% vibe-coding на телефоне.'
ET.SubElement(channel, 'language').text = 'ru'
for post in new_index[:20]:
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

# 3. Пересборка Sitemap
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

print(f'✅ Удалено постов: {deleted_count}')
print(f'✅ Осталось постов: {len(new_index)}')

# 4. Git Push
print('📦 Отправляем на GitHub...')
subprocess.run(['git', 'add', '.'], check=True)
subprocess.run(['git', 'commit', '-m', 'chore: удаление тестовых постов (кроме теста картинок)'], check=True)
subprocess.run(['git', 'push', 'origin', 'main'], check=True)
print('🎉 Все изменения успешно запушены!')
