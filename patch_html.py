with open('index.html', 'r', encoding='utf-8') as f:
    html = f.read()

# Ищем паттерн, который рендерит кнопку 'Читать полностью' и блок с текстом
# В вашем текущем коде это выглядит примерно так:
# <button onclick="...">Читать полностью</button>

old_button_pattern = 'onclick="togglePost(\'' + '${post.id}' + '\')"'
new_button_pattern = 'onclick="loadFullPost(\'' + '${post.slug}' + '\', \'body-' + '${post.id}' + '\')"'

if old_button_pattern in html:
    html = html.replace(old_button_pattern, new_button_pattern)
    print('✅ Нашли старую кнопку и заменили на loadFullPost')
else:
    # Если паттерн другой, пробуем найти по тексту
    import re
    # Ищем кнопку с текстом 'Читать полностью'
    pattern = r'(<button[^>]*onclick=")([^"]*)("[^>]*>\s*Читать полностью\s*</button>)'
    
    def replacer(match):
        prefix = match.group(1)
        suffix = match.group(3)
        # Подставляем вызов нашей функции
        return prefix + 'loadFullPost(\'' + '${post.slug}' + '\', \'body-' + '${post.id}' + '\')' + suffix
    
    new_html, count = re.subn(pattern, replacer, html)
    if count > 0:
        html = new_html
        print(f'✅ Заменено кнопок через regex: {count}')
    else:
        print('⚠️ Кнопка не найдена. Возможно, шаблон другой.')
        print('Поищите в index.html текст "Читать полностью" и замените onclick на:')
        print('onclick="loadFullPost(\'${post.slug}\', \'body-${post.id}\')"')

# Также нужно убедиться, что у контейнера с текстом есть id="body-${post.id}"
if 'id="body-${post.id}"' not in html:
    # Пытаемся найти блок с body и добавить id
    html = html.replace('<div class="post-body">', '<div class="post-body" id="body-${post.id}">')
    print('✅ Добавлен id="body-${post.id}" к контейнеру поста.')

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(html)

print('✅ index.html обновлен.')
