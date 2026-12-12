# wta: швейцарский нож для APK (или как мы купили 70 кнопок и не потеряли инструкцию)

> **Если вы не программист** — читайте как историю про ремонт. Все непонятные слова — в [словаре](#glossary).

## Про ремонт

Помните, как мы клеили обои? **`wta build`** — это обои. **`wta sign`** — плинтус. **`wta inspect`** — проверить, не отваливаются ли. **`wta diff`** — сравнить с соседней комнатой. **`wta optimize`** — разгладить пузыри. **`wta decompile`** — снять обои и посмотреть, что под ними.

Только **`wta`** — это не про обои, а про **APK** (приложения для Android). И у неё **70 кнопок** (команд). Как у швейцарского ножа: открываешь — а там **отвёртка**, **штопор**, **пила**, **зубочистка**... И **`wta`** — **тоже**: собрать, подписать, проверить, сравнить, разобрать.

## Почему «швейцарский нож»

Потому что **одна** программа делает **всё**. Раньше было так: **Gradle** (сборка), **apksigner** (подпись), **apktool** (разбор), **jadx** (декомпиляция), **zipalign** (выравнивание), **bundletool** (AAB). **Шесть** программ, **шесть** инструкций, **шесть** «почему не работает».

Теперь **`wta`** — **одна**. `wta build` → `wta sign` → `wta inspect` → `wta optimize` → `wta convert`. **Всё** на телефоне. **Без** ПК. **Без** Android Studio.

## Что умеет (коротко)

| Команда | Что | По-простому |
|---|---|---|
| `wta build` | Собрать APK | Поклеить обои |
| `wta sign` | Подписать | Прибить плинтус |
| `wta inspect --security` | Проверить дыры | Не отваливаются ли обои |
| `wta diff --security` | Сравнить | Соседняя комната хуже? |
| `wta optimize --zipalign` | Выровнять | Разгладить пузыри |
| `wta convert --aab` | В AAB | Упаковать в другую коробку |
| `wta decompile` | Разобрать | Снять обои, посмотреть, что под ними |
| `wta serve` | HTTP API | Конвейер: `POST /build` → APK |

## Самое главное: подпись — **pure Go**

Раньше, чтобы подписать APK, нужен был **JDK** (Java) и **apksigner**. **`wta sign`** — **pure Go**, **1:1 AOSP** (как в Google, но **на Go**). **Без** JDK. **Без** apksigner. **`TestV2Sign`** — Hipp-тест: **`apksigner verify --verbose`** → **`Verified using v2 scheme: true`**.

**v2/v3/v3.1/v4** — все схемы. **Один** бинарник. **Телефон**.

## Самое честное: `decompile` — с **одним** stub

**`wta decompile`** (javajive, pure Go) — разбирает APK обратно в Java. **21/21** production APK (Nextcloud, 58 432 класса) — **0** `VerifyError`. **Но**: наш `goshell.apk` → **`safHandle`** — **stub** (`ParseBytesCode failed: multiple normal successors`). **`--jadx`** (fallback) — **тоже** stub, но **лучше** (14/17 методов ✅ vs 4 бага у javajive).

**Мы не гадаем** (#3): нашли **корень** в `~/javajive` (`statement_wrap.go:36`, `ToStatementsFromNode` — **не** различает **normal** и **exception** edge). **Фиксим** (наш форк). **Hipp:** `safHandle` **не** stub.

## Цифры (честные)

- **22** коммита — **запушены** (было «впереди origin на 22» — теперь `main == origin/main`).
- **70+** команд (`wta` v4.5+).
- **1:1 AOSP** — v2/v3/v3.1/v4.
- **0** `VerifyError` на **21** APK (javajive).
- **1** stub (`safHandle`) — **честно**.
- **14** флагов `inspect` (`--security`, `--permissions`, `--pii`, `--trackers`, `--root-detect`, `--ssl-pinning`, `--anti-debug`, `--emulator`, `--proxy`, `--frida-detect`, `--xposed-detect`, `--resources`, `--bridge`, `--full-audit`).

## Что дальше

**`safHandle`** — фикс (Hipp). **`--decompilation-mode`** jadx — попробовать. **`toc.pb`** — полный APK Set (bundletool). **`deepsick` MCP** — `/mcp` (не `wta`).

**Ремонт** продолжается. **Пузыри** — ищем. **Плинтус** — прибит. **Обои** — держатся.

<a id="glossary"></a>
## Словарь

- **APK** — файл приложения для Android.
- **JDK** — Java-набор, без него раньше не подписать APK.
- **AOSP** — «как в Google» (эталон).
- **Hipp** — «любая ошибка → тест» (как в SQLite).
- **stub** — заглушка («тут ничего»).
- **javajive** — наш pure-Go декомпилятор.
- **jadx** — Java-декомпилятор (fallback).
- **AAB** — формат для Google Play.

---

_Пост написан 100% на телефоне. `wta` — [github.com/x2v0/w2a](https://github.com/x2v0/w2a). `javajive` — [github.com/x2v0/javajive](https://github.com/x2v0/javajive)._
