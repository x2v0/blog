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


---
## 🚀 Codeberg Pages: Как клонировать блог на Codeberg

Codeberg — это европейский хостинг (на базе Forgejo), который дает бесплатные Pages без логотипов и лишних ограничений. Процесс клонирования похож на GitHub, но есть нюанс с новой системой Pages.

**Шаг 1. Создаем пустой репозиторий на Codeberg**
Зайди на `codeberg.org`, нажми `+` (New Repository). Назови его `blog`, сделай **Public** (обязательно!). Не ставь галочки на README или лицензию.

**Шаг 2. Клонируем и пушим**
В Termux выполни (замени `ваш_ник` на свой):
```bash
cd ~
git clone https://codeberg.org/ваш_ник/blog.git
cd blog
# Копируем файлы из нашего локального репозитория (если он уже есть)
cp -r ~/blog-repo/* .
# Удаляем лишнее (скрипты, git-папки)
git rm -r --cached . 
git add index.html posts/ images/ marked.min.js index.json search-index.json rss.xml sitemap.xml comments.html
git commit -m "init: static blog"
git push origin master
```

**Шаг 3. Переключаемся на ветку `pages`**
Codeberg Pages работает только с веткой `pages`. Создай её и запушь:
```bash
git checkout -b pages
git push origin pages
```

**Шаг 4. Настраиваем Pages в Codeberg (самое важное)**
1. Зайди в настройки репозитория (`Settings` -> `Branches`). Переключи **Default branch** на `pages`.
2. Зайди в `Settings` -> `Webhooks`. Нажми `Add webhook` и выбери тип **`git-pages`**.
3. В поле `Site URL` укажи `https://ваш_ник.codeberg.page/blog/`. Нажми `Add webhook`.

**Шаг 5. Проверка**
Через минуту сайт должен быть доступен по адресу `https://ваш_ник.codeberg.page/blog/`. Если видишь ошибку 400 — значит, забыл переключить основную ветку на `pages` или создать вебхук `git-pages`.
