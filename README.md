# Блог x2v0

## 🌍 Все площадки и соцсети:

1. **GitHub Pages (основная):** [x2v0.github.io/blog](https://x2v0.github.io/blog/)
2. **GitLab Pages:** [xtovo.gitlab.io/blog](https://xtovo.gitlab.io/blog/)
3. **Codeberg Pages:** [x2v0.codeberg.page/blog](https://x2v0.codeberg.page/blog/)
4. **Layero:** [x2v0.layero.app](https://x2v0.layero.app/)
5. **htmlkin.ru:** [x2v0.htmlkin.ru](https://x2v0.htmlkin.ru/)
   - Доказательство, что наш блог 100% статика. Блог загружается в виде zip файла.
7. **Cloudflare (через VPN):** [blog1.valeriy-onuchin.workers.dev](https://blog1.valeriy-onuchin.workers.dev/)
8. **GitVerse Pages:** [x2v0.gitverse.site/blog](https://x2v0.gitverse.site/blog)
9. **Telegram:** [t.me/x2v0_blog](https://t.me/x2v0_blog)
10. **VK (ВКонтакте):** [vk.ru/club244007116](https://vk.ru/club244007116)

---




Полностью автоматизированный статический блог на GitHub Pages. Разработан для ведения блога 100% с мобильного телефона (Termux) без использования ПК.

## 🚀 Главные фичи

*   **Ленивая загрузка (Lazy Loading):** Легкий `index.json` для оглавления и отдельные файлы `posts/*.json` для полных текстов статей.
*   **Глубокий поиск:** Инкрементальный поиск по заголовкам и кнопка «Глубокий поиск» (🔬) по скрытому тексту всех статей через `search-index.json`.
*   **Скрытая админ-панель:** Иконка редактирования (✏️) для перехода к правке `.json` файла прямо на GitHub. Доступна по адресу `?admin=1`.
*   **Автопостинг в Telegram и ВК:** Скрипт `publish.py` сам отправляет анонсы в канал Telegram и на стену группы ВКонтакте.
*   **SEO и Синдикация:** Автоматическая генерация `rss.xml`, `sitemap.xml` и OG-тегов для красивых превью.
*   **Темная и светлая темы:** Переключатель (🌙/☀️) с сохранением выбора в `localStorage`.

## 🏗 Архитектура

*   `index.json` — легкий индекс всех постов (метаданные, превью, дата, автор).
*   `posts/<slug>.json` — полные тексты статей в формате Markdown.
*   `search-index.json` — текстовый слепок всех постов для глубокого поиска (генерируется автоматически).
*   `index.html` — фронтенд (ванильный JS, `marked.js` для рендера Markdown, `highlight.js` для кода).
*   `publish.py` — скрипт-робот, делающий всю грязную работу.
*   `rss.xml` / `sitemap.xml` — генерируются автоматически.

## 📝 Как опубликовать новый пост

1. В корне проекта создайте файл `post.md`. Первая строка — заголовок с `#`.
```markdown
# Мой новый крутой пост
Это текст поста...
```
2. Запустите скрипт:
```bash
python3 publish.py
```
Скрипт сам создаст `posts/<slug>.json`, обновит `index.json`, `search-index.json`, `rss.xml`, `sitemap.xml`, отправит анонсы в Telegram и ВК, сделает коммит, запушит на GitHub и удалит черновик `post.md`.

## ✏️ Как отредактировать существующий пост

**Способ 1 (Через терминал):** Создайте `post.md` с **точно таким же заголовком**, как у старой статьи. Напишите новый текст и запустите `python3 publish.py` (он найдет пост по заголовку и обновит его).

**Способ 2 (Через сайт):** Зайдите на сайт с параметром `?admin=1` (например, `https://x2v0.github.io/blog/?admin=1`). Нажмите иконку ✏️ и отредактируйте JSON прямо на GitHub. *(Внимание: при этом способе не обновляется превью в index.json, только полный текст)*.

## 🔑 Настройка токенов для автопостинга

Для работы Telegram и ВК сохраните токены в скрытые файлы в вашей домашней директории Termux:

```bash
# Telegram
echo -n "ВАШ_ТОКЕН_БОТА" > ~/.tg_token
echo -n "@ваш_канал" > ~/.tg_channel_id

# ВКонтакте
echo -n "ВАШ_ТОКЕН_ВК" > ~/.vk_token
echo -n "-ВАШ_ID_ГРУППЫ" > ~/.vk_group_id
```

## 🛠 Требования

*   Python 3.10+
*   Git
*   Termux (для мобильной разработки)

## 🔗 Ссылки

*   Сайт: [x2v0.github.io/blog](https://x2v0.github.io/blog/)
  *   Исходники: [github.com/x2v0/blog](https://github.com/x2v0/blog)
* Подробный пост по клонированию : https://x2v0.github.io/blog/#post-36
