# SCRIPTS.md — скрипты блога

## Публикация
- `publish.py` — главный: `post.md` -> `posts/<slug>.md` + `index.json` + `search-index.json` + `rss.xml` + `sitemap.xml` + Telegram/VK + git push + Codeberg + ZIP.
- `title.py` — `python3 title.py` (список), `python3 title.py 43 "Название"` (сменить title + push), `--no-push`.
- `tg.py` — `python3 tg.py <slug|post-id>` — один пост в Telegram (`.md`, fallback `.json`).
- `test_tg.py` — тест Telegram (`~/.tg_token`, `~/.tg_chat_id`).

## Обсуждения / Giscus
- `create_discussions.py` — из `tree.json` создать discussions (GraphQL, `~/git.txt`).
- `sync_discussions.py` — синк `tree.json` <-> discussions.
- `fetch_comments.py` — комментарии поста (GraphQL; токен в коде — заменить).

## Сбор из почты
- `collect.py` — IMAP (`~/.yandex_app_password`) -> `thread.md`.

## Легаси (`tree.json`)
- `auto-publish.py` — `.md` + `tree.json` -> discussion.
- `blog_utils.py` — утилиты для `tree.json`.

## Данные
- `index.json` — метаданные постов.
- `posts/<slug>.md` — markdown-тело (источник правды).
- `search-index.json` — слепок для глубокого поиска.
- `tree.json` — старый формат (для auto-publish/sync).

## Токены (`~/`)
- `.tg_token`, `.tg_channel_id`, `.tg_chat_id` — Telegram
- `.vk_token`, `.vk_group_id` — VK
- `.yandex_app_password` — IMAP
- `git.txt` — GitHub GraphQL

## Удалено
- `add_post.py` — дубль `publish.py`.
- `update_guide_cf.py` — одноразовый (читал `posts/*.json`).
