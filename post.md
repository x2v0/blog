# goshell + wta: Android Studio на телефоне — руководство и альтернатива Claude Code

> **Стиль:** строгий, детальный. **Списки** вместо таблиц. **Ссылки** на все компоненты. **Glossary** в конце.
> **Ревизия:** 2026-12-18. **Автор:** x2v0. **Платформа:** Android (Termux), 100% на телефоне.

## 1. Контекст и цель

- **Платформа:** Android (Termux), 100% на телефоне, без ПК.
- **Цель:** `goshell` — не бэкенд для `wta`, а **LEGO-платформа** (IDE-lite) — «Android Studio на телефоне».
- **Идеология:** `goshell` — ядро; `wta` — **первый tool-кубик**; далее — `go`, `node`, `git`, `python`, …
- **Правила:** `#-1`…`#47` (Hipp: любая ошибка → тест), 1:1 AOSP, 100% Termux.
- **Ссылки:** `goshell` — https://github.com/x2v0/goshell; `wta` — https://github.com/x2v0/w2a; `deepsick` — https://github.com/x2v0/deepsick; `mtapi` — https://github.com/x2v0/mtapi; `webview-dbg` — https://github.com/x2v0/webview-dbg; `termux-app` — https://github.com/x2v0/termux-app; `dsh-deepseek` — https://github.com/x2v0/dsh-deepseek; `stc-go` — https://github.com/0xdenny218/stc-go; `dsh-builder` — https://github.com/x2v0/dsh-builder; `wta-examples` — https://github.com/x2v0/wta-examples.

## 2. Что уже есть (факты)

### 2.1. `goshell` (ядро — LEGO-платформа)

- **Оси:** `ro`/`rw` × `headless`/`web`.
- **Кубики:** `rw` (safblob), `web` (embed UI), `shell` (= `rw` + `-allow-shell`), `events`, `github`, `mcp`, `webview-dbg`, `android-api`.
- **REST API:** `/api/logs`, `/api/files` (`GET`/`POST`), `/api/options`, `/api/events` (SSE + long-polling), `/api/ws` (WebSocket), `/api/devtools/json`, `/api/andr/<method>` (60+), `/api/tools/wta/*` (**новое**).
- **MCP:** `/mcp` (JSON-RPC 2.0, stateless `2026-07-28`) — `file_*`, `gh_*` (22 tools), `android`, `android_methods`, `shell_exec` (`rw` + `-allow-shell`), **`wta_*`** (**новое**).
- **`shell_exec`:** whitelist (`go`, `git`, `make`, `ls`, `cat`, `pwd`, `echo`, `python3`, `wta`), deny (`rm`/`kill`/`dd`/`mkfs`/`chmod`/`mount`, `git --force`/`--mirror`/`push --delete`), без `sh -c`, `cwd` внутри root, timeout 30s (max 120s), max-output 256KB.
- **Ссылки:** https://github.com/x2v0/goshell.

### 2.2. `wta` (Swiss knife for APK — CLI, Go)

- **Build:** `wta build -c wta.yaml` (types: `web`, `html`, `frontend`, `go`, `gallery`, `image`, `video`, `multiweb`, `custom`, `nodejs`); `wta validate`; `wta init` (`-type`, `--from-apk`, `--list`); `wta types`; `wta test`.
- **Sign:** `wta sign` (`--v1`, `--v2`, `--v3`, `--v3.1`, `--v4`, `-ks`); `wta verify`; `wta cert` (`--cn`, `-o`, `-k`).
- **Inspect:** `wta inspect` (`--json`, `--security`, `--permissions`, `--pii`, `--trackers`, `--root-detect`, `--ssl-pinning`, `--anti-debug`, `--emulator`, `--proxy`, `--frida-detect`, `--xposed-detect`, `--resources`, `--cert-chain`, `--native`, `--dex-classes`, `--bridge`, `--bridge-risk`, `--file-provider`, `--sanitizer`, `--full-audit`, `--diff`); `wta dump-manifest`; `wta strings`; `wta baseline` (`save`/`compare`/`list`).
- **Diff:** `wta diff` (`--json`, `--security`, `--ignore`).
- **Optimize:** `wta optimize` (`--zipalign`, `--16k`, `--check`, `--split`, `--strip`).
- **Convert:** `wta convert` (`--aab`, `--apks`, `--unsafe`).
- **Decompile / disassemble:** `wta decompile` (`--jadx`, `--strict`, `--mode`, `--analysis-budget`, `--structured`, `--smali`, `--to-go`); `wta dex2jar`; `wta inspect-javajive`; `wta jimage2jar`; `wta inspect-class`; `wta serial`; `wta rebuild` (`--apktool`, `--java`); `wta patch` (`--smali`).
- **Modify:** `wta modify` (`--debuggable`, `--no-debuggable`, `--cleartext`); `wta rebuild`.
- **Logs / dynamic:** `wta logs` (`--pkg`, `--errors`); `wta frida` (`--class`, `--method`); `wta sbom`.
- **Other:** `wta serve` (`-addr`, `-token`, `-work`, `-no-sign`, `-sign`); `wta doctor`; `wta version` (`--json`, `--short`); `wta submissions`; `wta modules`; `wta musl`.
- **Ссылки:** https://github.com/x2v0/w2a; примеры — https://github.com/x2v0/wta-examples.

### 2.3. `mtapi` (Android API — 60+ методов)

- **REST:** `/api/andr/<method>` — `battery`, `wifi`, `sms_list`, `camera_photo`, `sensors`, …
- **`Process` + JSON-RPC (`JavaBridge`):** `dev.mtapi` (Java) — `AndroidAPI`, `AndroidApiImpl`, `JavaBridge`.
- **Ссылки:** https://github.com/x2v0/mtapi.

### 2.4. `webview-dbg` (DOM/JS/логи WebView — без ПК)

- **`Pages(ctx, pid)`** — `GET http://127.0.0.1/json` через abstract socket `@webview_devtools_remote_<pid>`.
- **`Handler(pidFn)`** — `/devtools/json`.
- **`JS()`** — `window.__WEBVIEW_DBG__` (`domTree`, `inspect`, `logs`, `net`, `eval`).
- **Ссылки:** https://github.com/x2v0/webview-dbg.

### 2.5. `deepsick` (интегратор)

- **Ядро:** `stc-go` (Cordis на Go) — плагины (fibers).
- **Плагины:** `dsh-deepseek`, `mtapi`, `webview-dbg`, `goshell`, **`wta`** (**новое**).
- **UI:** vanilla WebView (чат + вкладки: Чат, Логи, Настройки, Плагины, **WTA** — новое).
- **MCP:** `/mcp` — инструменты для LLM.
- **Ссылки:** https://github.com/x2v0/deepsick.

### 2.6. `termux-app` (терминал — Java)

- **Мечта:** переписать на Go (кубик `shell` — PTY) — **P3**.
- **Ссылки:** https://github.com/x2v0/termux-app.

## 3. `wta` как кубик `goshell` (первый шаг)

### 3.1. Endpoint

- **REST:** `/api/tools/wta/<command>` (`Bearer`).
- **MCP:** `wta_*` (`wta_build`, `wta_inspect`, `wta_sign`, …).
- **UI:** vanilla HTML/JS/CSS (как `mtapi/demo`) — группы команд, формы, таблицы, `raw JSON`, Help Mode, Debug.

### 3.2. Whitelist

- **Команды:** `build`, `sign`, `inspect`, `diff`, `optimize`, `convert`, `decompile`, `validate`, `init`, `types`, `version`, `doctor`, `verify`, `baseline`, `strings`, `dump-manifest`, `dex2jar`, `jimage2jar`, `inspect-class`, `serial`, `modify`, `rebuild`.

### 3.3. Флаг и `wta`

- **Флаг:** `-allow-tools` (общий) или `-allow-wta` (отдельный).
- **`wta` откуда:** `pkg install wta` (PATH, Termux) — основной вариант; бандл в APK (`jniLibs/arm64-v8a/libwta.so`) — потом.

## 4. «Android Studio on smartphone» — определение

- **Ядро:** `goshell` (REST/MCP/SSE/WS + `Repository` + `shell` + `android-api` + `webview-dbg` + `events` + `github`).
- **Tools:** кубики (`wta`, `go`, `git`, `node`, `python`, `shizuku`, …) — `/api/tools/<tool>/<command>`.
- **UI:** vanilla (accordion + формы + таблицы + Help + Debug) — как `mtapi/demo`.
- **MCP:** LLM (DeepSeek) вызывает tools.
- **Без Gradle, без Android Studio:** `wta` собирает APK на телефоне.
- **Ограничения (честно):** не полноценная Android Studio (нет Gradle/Kotlin/эмулятора/отладчика); есть `wta` (APK), `go` (компиляция — если в PATH), `node` (если в PATH), `git`.

## 5. Сравнение с Claude Code (честно)

### 5.1. Где мы сильнее

- **Платформа:** Android (телефон) — Claude Code: ПК/сервер.
- **Цена:** бесплатно (WebView) — Claude Code: подписка.
- **Сборка APK:** `wta` (~20 сек) — Claude Code: нет.
- **Android API:** `android-api` (60+) — Claude Code: нет.
- **DevTools:** `webview-dbg` (DOM/JS/логи, без ПК) — Claude Code: CDP (Chrome).
- **SAF:** Unix-сокет (без разрешений) — Claude Code: через ФС.
- **MCP:** stateless `2026-07-28` — Claude Code: есть.
- **Мобильность:** карман — Claude Code: ноутбук.

### 5.2. Где Claude Code сильнее

- **Модель:** Claude (Sonnet/Opus) — сильнее DeepSeek в коде (вопрос).
- **Tool calling:** стабильность MCP — больше инструментов.
- **Экосистема:** VS Code, комьюнити.
- **Скорость:** ПК быстрее телефона (но APK на телефоне — 20 сек — приемлемо).
- **Надёжность:** API стабильнее WebView/PoW/капчи.

## 6. Как «победить» Claude Code (реалистично)

**Не** «заменить Claude везде» — **занять нишу мобильной разработки на телефоне** (где Claude Code не может):

1. **`wta` кубик `goshell`** (`/api/tools/wta` + MCP `wta_*`) — APK на телефоне.
2. **UI** (vanilla, как `mtapi/demo`) — «Android Studio на телефоне».
3. **MCP** (`wta_*`, `go_*`, `android_*`) — LLM вызывает tools.
4. **`deepsick`** — чат + tools — «DeepSeek пишет APK — собирает на телефоне» — уникально.
5. **Правила Hipp** (`#-1`…`#47`) — качество (компенсация модели).
6. **Shell-кубик** (PTY, termux на Go) — потом (P3).

## 7. План (по шагам)

1. **`wta` кубик** — `/api/tools/wta/*` + MCP `wta_*` + UI (vanilla).
2. **Проверка** — `goshell` + `wta` (sick.apk или новый APK).
3. **`deepsick`** — подключение (MCP `wta_*`) — потом.
4. **UI** — «Android Studio на телефоне» (accordion + формы + таблицы).
5. **Tools** — `go`, `git`, `node`, `python` — `/api/tools/<tool>/<command>`.
6. **Shell-кубик** (PTY) — P3.

## 8. Список tools (полный)

### 8.1. `wta` (Swiss knife for APK)

- **Build:** `wta build`, `wta validate`, `wta init`, `wta types`, `wta test`.
- **Sign:** `wta sign` (`--v1`…`--v4`), `wta verify`, `wta cert`.
- **Inspect:** `wta inspect` (все флаги), `wta dump-manifest`, `wta strings`, `wta baseline`.
- **Diff:** `wta diff` (`--json`, `--security`, `--ignore`).
- **Optimize:** `wta optimize` (`--zipalign`, `--16k`, `--check`, `--split`, `--strip`).
- **Convert:** `wta convert` (`--aab`, `--apks`, `--unsafe`).
- **Decompile / disassemble:** `wta decompile` (`--jadx`, `--smali`, `--to-go`), `wta dex2jar`, `wta inspect-javajive`, `wta jimage2jar`, `wta inspect-class`, `wta serial`, `wta rebuild` (`--apktool`, `--java`), `wta patch` (`--smali`).
- **Modify:** `wta modify` (`--debuggable`, `--cleartext`), `wta rebuild`.
- **Logs / dynamic:** `wta logs`, `wta frida`, `wta sbom`.
- **Other:** `wta serve`, `wta doctor`, `wta version`, `wta submissions`, `wta modules`, `wta musl`.

### 8.2. `goshell` (ядро — LEGO)

- **REST:** `/api/logs`, `/api/files`, `/api/options`, `/api/events`, `/api/ws`, `/api/devtools/json`, `/api/andr/<method>`, `/api/tools/wta/*`.
- **MCP:** `/mcp` — `file_*`, `gh_*` (22), `android`, `android_methods`, `shell_exec`, `wta_*`.
- **Кубики:** `rw`, `web`, `shell`, `events`, `github`, `mcp`, `webview-dbg`, `android-api`, `wta`.

### 8.3. `deepsick` (интегратор)

- **Ядро:** `stc-go`.
- **Плагины:** `dsh-deepseek`, `mtapi`, `webview-dbg`, `goshell`, `wta`.
- **UI:** vanilla WebView — Чат, Логи, Настройки, Плагины, WTA.
- **MCP:** `/mcp` — инструменты для LLM.

### 8.4. `mtapi`

- **REST:** `/api/andr/<method>` — 60+ методов (`battery`, `wifi`, `sms_list`, `camera_photo`, `sensors`, …).
- **`Process` + JSON-RPC:** `JavaBridge` (`dev.mtapi`).

### 8.5. `webview-dbg`

- **`Pages(ctx, pid)`**, **`Handler(pidFn)`**, **`JS()`** (`window.__WEBVIEW_DBG__`).

### 8.6. `termux-app` (мечта)

- **Переписать на Go** (кубик `shell` — PTY) — **P3**.

## 9. Glossary (термины)

- **`goshell`** — Go-сервер (LEGO-платформа) на Android; REST/MCP/SSE/WS; кубики (`rw`, `web`, `shell`, `events`, `github`, `mcp`, `webview-dbg`, `android-api`).
- **`wta`** — CLI (Swiss knife for APK): build/sign/inspect/diff/optimize/convert/decompile/…; pure Go подпись (v1–v4).
- **`deepsick`** — Android APK: ядро (`stc-go`) + плагины (`dsh-deepseek`, `mtapi`, `webview-dbg`, `goshell`) + MCP + UI.
- **`mtapi`** — Android API (60+ методов: battery, wifi, sms, camera, …) — REST + `Process` + JSON-RPC.
- **`webview-dbg`** — DOM/JS/логи WebView (abstract socket, без ПК).
- **`android-api`** — кубик `goshell` — `Process` + JSON-RPC (`JavaBridge`) — 60+ методов.
- **`shell_exec`** — MCP-инструмент (whitelist/deny, без `sh -c`, cwd внутри root, timeout) — `rw` + `-allow-shell`.
- **`MCP`** — Model Context Protocol (JSON-RPC 2.0, stateless `2026-07-28`) — инструменты для LLM.
- **`LEGO`** — модель сборки `goshell` (кубики — build tags — `ro`/`rw` × `headless`/`web` + кубики).
- **`Hipp`** — правило `#27`: любая ошибка → тест (RED→GREEN).
- **`vibe coding`** — 100% разработка на телефоне (человек управляет, LLM пишет).
- **`SAF`** — Storage Access Framework (Android) — доступ к файлам без разрешений (Unix-сокет в `goshell`).
- **`APK`** — Android Package (установочный пакет).
- **`AOSP`** — Android Open Source Project (исходники Android; `apksig` — подпись).
- **`Claude Code`** — AI-ассистент (Anthropic) — ПК/сервер; подписка.
- **`DeepSeek`** — AI-модель (бесплатно через WebView в `deepsick`).
- **`dsh-deepseek`** — плагин `deepsick` — DeepSeek через WebView (PoW, SSE, tool calling).
- **`apktool`** — инструмент декомпиляции/сборки APK (Smali/ресурсы).
- **`smali`** — ассемблер DEX (читаемый формат байткода Android).
- **`dex`** — Dalvik Executable (байткод Android).
- **`AXML`** — Android Binary XML (манифест/ресурсы).
- **`resources.arsc`** — таблица ресурсов APK.
- **`v1–v4`** — схемы подписи APK (JAR, APK Signature Scheme v2/v3/v3.1/v4).
- **`zipalign`** — выравнивание ZIP (4/16K).
- **`apksigner`** — внешний инструмент подписи (Java).
- **`javajive`** — pure Go декомпилятор Java/DEX.
- **`jadx`** — Java декомпилятор.
- **`PTY`** — псевдо-терминал (для shell-кубика).
- **`SSE`** — Server-Sent Events.
- **`WS`** — WebSocket.
- **`JSON-RPC`** — JSON-RPC 2.0.
- **`REST`** — HTTP REST API.
- **`JNI`** — Java Native Interface.
- **`Unix-сокет`** — IPC (SAF в `goshell`).

## 10. Ссылки (все)

- **`goshell`:** https://github.com/x2v0/goshell
- **`wta` (w2a):** https://github.com/x2v0/w2a
- **`wta-examples`:** https://github.com/x2v0/wta-examples
- **`deepsick`:** https://github.com/x2v0/deepsick
- **`mtapi`:** https://github.com/x2v0/mtapi
- **`webview-dbg`:** https://github.com/x2v0/webview-dbg
- **`termux-app`:** https://github.com/x2v0/termux-app
- **`dsh-deepseek`:** https://github.com/x2v0/dsh-deepseek
- **`stc-go`:** https://github.com/0xdenny218/stc-go
- **`dsh-builder`:** https://github.com/x2v0/dsh-builder
- **AOSP apksig:** https://android.googlesource.com/platform/tools/apksig
- **MCP:** https://modelcontextprotocol.io
- **DeepSeek:** https://chat.deepseek.com
- **Claude Code:** https://www.anthropic.com/claude-code
- **Хабр (манифест):** https://habr.com/ru/articles/1113902/
- **Блог:** https://x2v0.github.io/blog/
- **Статьи блога:** `#post-38` (Случайно ли мы совершаем революцию?), `#post-40` (wta: швейцарский нож для APK), `#post-41` (Разработка на телефоне — это не про бедность), `#post-42` (MTAPI), `#post-deepsick_manifest` (deepsick: манифест).

## 11. Вывод

- **Мы не «побеждаем Claude Code на ПК»** — мы **занимаем нишу мобильной разработки**.
- **`goshell` + `wta` + `mtapi` + `webview-dbg` + `android-api` + MCP** — это **Android Studio на телефоне**, бесплатно, 100% Termux, без ПК.
- **Claude Code так не может.** Это наша победа.

*100% vibe coding на телефоне. Без ПК. Без подписки. С правилами Hipp.*
