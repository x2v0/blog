# goshell + wta: Android Studio на телефоне — как альтернатива Claude Code

## Контекст

- **Платформа:** Android (Termux), 100% на телефоне, без ПК.
- **Цель:** `goshell` — не бэкенд для `wta`, а **LEGO-платформа** (IDE-lite) — «Android Studio на телефоне».
- **Идеология:** `goshell` — ядро; `wta` — **первый tool-кубик**; далее — `go`, `node`, `git`, `python`, …
- **Правила:** `#-1`…`#47` (Hipp: любая ошибка → тест), 1:1 AOSP, 100% Termux.

## Что уже есть (факты)

- **`goshell`** — Go-сервер (LEGO: `ro`/`rw` × `headless`/`web`). Кубики: `rw` (safblob), `web` (embed UI), `shell` (= `rw` + `-allow-shell`), `events`, `github`, `mcp`, `webview-dbg`, `android-api`.
- **`wta`** — CLI (Swiss knife for APK): build/sign/inspect/diff/optimize/convert/decompile/…; `~20` сек на APK; pure Go подпись (v1/v2/v3/v3.1/v4).
- **`mtapi`** — Android API (60+ методов: battery, wifi, sms, camera, sensors, …); `Process` + JSON-RPC (`JavaBridge`).
- **`webview-dbg`** — DOM/JS/логи WebView (abstract socket, без ПК).
- **`deepsick`** — Android APK: ядро (`stc-go`/Cordis на Go) + плагины (`dsh-deepseek`, `mtapi`, `webview-dbg`, `goshell`) + MCP + UI (vanilla WebView).
- **`dsh-deepseek`** — DeepSeek через WebView (PoW, SSE, tool calling), бесплатно.
- **`ref/goshell/template/`** — шаблон нового goshell-проекта (`Makefile.tmpl`, `AndroidManifest.xml.tmpl`, Java-шаблоны, `wta.yaml.tmpl`).

## `wta` как кубик `goshell` (первый шаг)

- **Endpoint:** `/api/tools/wta/<command>` (REST, `Bearer`).
- **Whitelist:** `build`, `sign`, `inspect`, `diff`, `optimize`, `convert`, `decompile`, `validate`, `init`, `types`, `version`, `doctor`, `verify`, `baseline`, `strings`, `dump-manifest`, `dex2jar`, `jimage2jar`, `inspect-class`, `serial`, `modify`, `rebuild`.
- **MCP:** `wta_*` (`wta_build`, `wta_inspect`, `wta_sign`, …) — для LLM (deepsick).
- **UI:** vanilla HTML/JS/CSS (как `mtapi/demo`) — группы команд, формы, таблицы, `raw JSON`, Help Mode, Debug.
- **Флаг:** `-allow-tools` (общий) или `-allow-wta` (отдельный).
- **`wta` откуда:** `pkg install wta` (PATH, Termux) — основной вариант; бандл в APK (`jniLibs/arm64-v8a/libwta.so`) — потом.

## «Android Studio on smartphone» — определение

- **Ядро:** `goshell` (REST/MCP/SSE/WS + `Repository` + `shell` + `android-api` + `webview-dbg` + `events` + `github`).
- **Tools:** кубики (`wta`, `go`, `git`, `node`, `python`, `shizuku`, …) — `/api/tools/<tool>/<command>`.
- **UI:** vanilla (accordion + формы + таблицы + Help + Debug) — как `mtapi/demo`.
- **MCP:** LLM (DeepSeek) вызывает tools.
- **Без Gradle, без Android Studio:** `wta` собирает APK на телефоне.
- **Ограничения (честно):** не полноценная Android Studio (нет Gradle/Kotlin/эмулятора/отладчика); есть `wta` (APK), `go` (компиляция — если в PATH), `node` (если в PATH), `git`.

## Сравнение с Claude Code (честно)

**Где мы сильнее:**

- **Платформа:** Android (телефон) — Claude Code: ПК/сервер.
- **Цена:** бесплатно (WebView) — Claude Code: подписка.
- **Сборка APK:** `wta` (~20 сек) — Claude Code: нет.
- **Android API:** `android-api` (60+) — Claude Code: нет.
- **DevTools:** `webview-dbg` (DOM/JS/логи, без ПК) — Claude Code: CDP (Chrome).
- **SAF:** Unix-сокет (без разрешений) — Claude Code: через ФС.
- **MCP:** stateless `2026-07-28` — Claude Code: есть.
- **Мобильность:** карман — Claude Code: ноутбук.

**Где Claude Code сильнее:**

- **Модель:** Claude (Sonnet/Opus) — сильнее DeepSeek в коде (вопрос).
- **Tool calling:** стабильность MCP — больше инструментов.
- **Экосистема:** VS Code, комьюнити.
- **Скорость:** ПК быстрее телефона (но APK на телефоне — 20 сек — приемлемо).
- **Надёжность:** API стабильнее WebView/PoW/капчи.

## Как «победить» Claude Code (реалистично)

**Не** «заменить Claude везде» — **занять нишу мобильной разработки на телефоне** (где Claude Code не может):

1. **`wta` кубик `goshell`** (`/api/tools/wta` + MCP `wta_*`) — APK на телефоне.
2. **UI** (vanilla, как `mtapi/demo`) — «Android Studio на телефоне».
3. **MCP** (`wta_*`, `go_*`, `android_*`) — LLM вызывает tools.
4. **`deepsick`** — чат + tools — «DeepSeek пишет APK — собирает на телефоне» — уникально.
5. **Правила Hipp** (`#-1`…`#47`) — качество (компенсация модели).
6. **Shell-кубик** (PTY, termux на Go) — потом (P3).

## План (по шагам)

1. **`wta` кубик** — `/api/tools/wta/*` + MCP `wta_*` + UI (vanilla).
2. **Проверка** — `goshell` + `wta` (sick.apk или новый APK).
3. **`deepsick`** — подключение (MCP `wta_*`) — потом.
4. **UI** — «Android Studio на телефоне» (accordion + формы + таблицы).
5. **Tools** — `go`, `git`, `node`, `python` — `/api/tools/<tool>/<command>`.
6. **Shell-кубик** (PTY) — P3.

## Вывод

- **Мы не «побеждаем Claude Code на ПК»** — мы **занимаем нишу мобильной разработки**.
- **`goshell` + `wta` + `mtapi` + `webview-dbg` + `android-api` + MCP** — это **Android Studio на телефоне**, бесплатно, 100% Termux, без ПК.
- **Claude Code так не может.** Это наша победа.

*100% vibe coding на телефоне. Без ПК. Без подписки. С правилами Hipp.*
