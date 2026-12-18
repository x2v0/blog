# SCRIPTS.md — инструкция по скриптам блога

Все команды запускаются из корня репозитория (`~/blog-repo`).

## Публикация нового поста

Создайте `post.md` (первая строка — `# Заголовок`), затем:

    python3 publish.py

Скрипт создаст `posts/<slug>.md`, обновит `index.json`, `search-index.json`, `rss.xml`, `sitemap.xml`, отправит анонс в Telegram и VK, сделает commit + push, синхронизирует Codeberg, создаст ZIP для htmlkin.ru и удалит `post.md`.

**Обновление поста:** `post.md` с тем же заголовком → `publish.py` найдёт пост по `slug`/`title` и перезапишет его.

## Управление названиями (`title.py`)

Список всех постов:

    python3 title.py

Смена названия (меняет `title` в `index.json`, commit + push):

    python3 title.py 43 "Android Studio на телефоне"
    python3 title.py post-43 "Android Studio на телефоне"

| Аргумент | Описание |
|---|---|
| `<id>` | `43` или `post-43` |
| `<new title>` | новое название (в кавычках) |
| `--no-push` | только локально, без git |
| *(без аргументов)* | список: `id — title` |

`slug` и `.md` при смене title **не** меняются — ссылки не ломаются.

## Отправка в Telegram (`tg.py`)

Один пост в Telegram (без git/VK/Codeberg/ZIP):

    python3 tg.py post-39
    python3 tg.py kak-sekretne-agent-sdelali-iz-menya-vzvod-onuchink

| Аргумент | Описание |
|---|---|
| `<slug>` | slug поста |
| `<post-id>` | id (`post-39`) |
| `<часть названия>` | нечёткий поиск по `title` |

Читает `posts/<slug>.md` (fallback: `.json`), вызывает `send_to_telegram()` из `publish.py`.

Тест Telegram-бота:

    python3 test_tg.py

## Комментарии / Giscus

Создать discussions из `tree.json` (GraphQL, `~/git.txt`):

    python3 create_discussions.py

Синхронизировать `tree.json` с discussions:

    python3 sync_discussions.py

Получить комментарии поста (GraphQL):

    python3 fetch_comments.py "Заголовок поста"

> В `fetch_comments.py` токен зашит в код (`TOKEN = "YOUR_GITHUB_TOKEN"`) — замените.

## Сбор переписки из почты (`collect.py`)

Собрать письма в `thread.md` (IMAP Яндекс.Почты, `~/.yandex_app_password`):

    python3 collect.py "Тема письма"

## Данные

| Файл | Назначение |
|---|---|
| `index.json` | метаданные постов |
| `posts/<slug>.md` | markdown-тело (источник правды) |
| `search-index.json` | слепок для глубокого поиска |
| `rss.xml`, `sitemap.xml` | генерируются `publish.py` |
| `tree.json` | старый формат (нужен `create_discussions.py`/`sync_discussions.py`) |

## Токены (`~/`)

| Файл | Назначение |
|---|---|
| `~/.tg_token` | токен Telegram-бота |
| `~/.tg_channel_id` | канал Telegram |
| `~/.tg_chat_id` | чат для `test_tg.py` |
| `~/.vk_token` | токен VK |
| `~/.vk_group_id` | ID группы VK |
| `~/.yandex_app_password` | пароль Яндекс.Почты (IMAP) |
| `~/git.txt` | GitHub-токен (GraphQL) |

## Удалённые скрипты

| Скрипт | Причина |
|---|---|
| `add_post.py` | дубль `publish.py` |
| `update_guide_cf.py` | одноразовый, читал `posts/*.json` |
