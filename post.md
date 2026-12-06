# Создание блога на GitHub Pages: от клонирования до полного нуля

Часто слышу вопрос: «Зачем писать свой блог, если есть Habr, VC или Telegram?». Ответ прост: **контроль и скорость**. Здесь нет алгоритмов, нет рекламы, только ваш текст. 

Сегодня я дам две пошаговые инструкции. Первая — для тех, кто хочет запустить блог **прямо сейчас** (склонировав мой готовый движок). Вторая — для тех, кто хочет собрать всё **с нуля** своими руками, чтобы понять, как это работает.

Обе инструкции рассчитаны на то, что вы можете делать всё это прямо с телефона (в Termux).

---

## 🚀 Вариант 1. Быстрый старт: Разворачиваем копию

Мой блог — это не просто сайт, а система с поиском и автопостингом. Вы можете забрать её себе.
*(Важно: GitHub не позволяет делать Fork своих собственных репозиториев, поэтому мы сделаем копию вручную)*.

**Шаг 1. Создаем пустой репозиторий**
На GitHub создайте **новый пустой** репозиторий (например, `my-blog`). Не добавляйте туда README или лицензию.

**Шаг 2. Копируем код на телефон**
Откройте Termux и выполните (замените `ваш_ник` и `my-blog` на свои):
```bash
cd ~
git clone https://github.com/x2v0/blog.git my-blog
cd my-blog
git remote remove origin
git remote add origin https://github.com/ваш_ник/my-blog.git
git push -u origin main
```

**Шаг 3. Включаем GitHub Pages**
В настройках вашего нового репозитория (`Settings` -> `Pages`) выберите ветку `main` и папку `/ (root)`. Нажмите `Save`. Через минуту сайт будет доступен по адресу `https://ваш_ник.github.io/my-blog/`.

**Шаг 4. Настраиваем под себя**
В файлах `index.html` и `publish.py` замените все упоминания `x2v0` на ваш ник. Для работы Telegram и ВК вам нужно будет получить свои токены (подробности в `README.md`).

---

## 🛠 Вариант 2. С нуля: Строим свой собственный

Если вы хотите понять, как устроен движок, или написать свой, начнем с самого начала.

**Шаг 1. Создаем репозиторий**
На GitHub нажмите «New repository», назовите его (например, `test-blog`), сделайте публичным (Public).

**Шаг 2. Клонируем пустую репу**
```bash
cd ~
git clone https://github.com/ваш_ник/test-blog.git
cd test-blog
```

**Шаг 3. Создаем каркас (3 файла)**
Скопируйте этот код и выполните его в Termux. Он создаст `index.json`, `index.html` и `publish.py`:
```bash
python3 - << 'PYEOF'
# 1. Создаем index.json
with open('index.json', 'w', encoding='utf-8') as f:
    f.write("[]\n")

# 2. Создаем минимальный index.html
html_code = '''<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <title>Тестовый блог</title>
</head>
<body>
    <h1>Мой тестовый блог</h1>
    <div id="feed">Загрузка...</div>
    <script>
        fetch('./index.json').then(r => r.json()).then(data => {
            const feed = document.getElementById('feed');
            if (data.length === 0) { feed.innerHTML = '<p>Постов пока нет.</p>'; return; }
            feed.innerHTML = '';
            data.forEach(post => {
                const div = document.createElement('div');
                div.innerHTML = `<h2>${post.title}</h2><p>${post.excerpt}</p><hr>`;
                feed.appendChild(div);
            });
        });
    </script>
</body>
</html>'''
with open('index.html', 'w', encoding='utf-8') as f:
    f.write(html_code)

# 3. Создаем publish.py
py_code = '''import json, os, re, datetime, subprocess
with open('post.md', 'r', encoding='utf-8') as f:
    text = f.read()
title = text.split('\\n')[0].strip('# ')
body = text[len(title):].strip()
post_id = f"post-{int(datetime.datetime.now().timestamp())}"
slug = re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')
if not slug: # Защита от пустого имени файла (если заголовок на русском)
    slug = post_id
os.makedirs('posts', exist_ok=True)
with open(f'posts/{slug}.json', 'w', encoding='utf-8') as f:
    json.dump({"id": post_id, "body": body}, f, ensure_ascii=False, indent=2)
index = json.load(open('index.json', 'r', encoding='utf-8')) if os.path.exists('index.json') else []
index.insert(0, {"id": post_id, "slug": slug, "title": title, "date": datetime.datetime.now().strftime('%Y-%m-%d %H:%M'), "excerpt": body[:100] + '...'})
json.dump(index, open('index.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
subprocess.run(['git', 'add', '.'], check=True)
subprocess.run(['git', 'commit', '-m', f'new post: {title}'], check=True)
subprocess.run(['git', 'push', 'origin', 'main'], check=True)
print('✅ Пост опубликован!')
os.remove('post.md')
'''
with open('publish.py', 'w', encoding='utf-8') as f:
    f.write(py_code)
print("✅ Файлы каркаса созданы!")
PYEOF
```

**Шаг 4. Пишем первый пост**
```bash
echo "# Мой первый пост" > post.md
echo "Привет! Это тест инструкции." >> post.md
python3 publish.py
```

**Шаг 5. Включаем GitHub Pages**
*(Важно: GitHub не позволяет включить Pages в пустом репозитории. Так как мы только что запушили файлы, теперь это можно сделать).*
Зайдите в настройки репозитория на GitHub -> **Pages**. Выберите ветку **`main`** и папку **`/ (root)`**. Нажмите **Save**.

---

## 💎 Итог

Вы получаете статический сайт, который грузится за миллисекунды. Хостинг бесплатный, не нужно платить за серверы и следить за базами данных. А благодаря скрипту `publish.py`, публикация занимает ровно 5 секунд.

Пишите текст, нажимайте Enter, и ваш голос звучит в интернете. Без посредников.

А после нас, теперь это задание для школьников 7-8 класса.
