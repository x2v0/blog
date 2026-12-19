# Кто и как собирает APK в 2026 году: обзор-сравнение

## Тезис

Рынок «сборка APK без Android Studio» раскололся на три лагеря: облачные обёртки, локальные CLI без Gradle и агентные харнессы. `goshell + wta` — четвёртая ниша: **свой сервер + свой сборщик + MCP**, всё на телефоне.

## 1. Облачные обёртки: «одна команда → APK»

**shipit-os** — `pip install shipit-os`, `shipit` → APK + PyPI + GitHub Pages. Локально ничего тяжёлого: APK собирается в **GitHub Actions** (Buildozer), на телефоне только CLI. Ограничение: сборка 10–20 минут (первый раз), нужен GitHub-аккаунт и репо.

**Плюс:** ноль локальных зависимостей. **Минус:** зависимость от облака и GitHub.

## 2. Локальные CLI без Gradle: «APK за секунды»

**nitron** — `npx nitron init`, `npm run build` → `dist/app.apk`. 8-шаговый пайплайн: распаковать WebView-шаблон → внедрить HTML/CSS/JS → пропатчить манифест → пересобрать → подписать. **Чистый JavaScript AXML-энкодер**, без `aapt2`/`apktool`. Требует Node.js 18+ и Java Runtime 8+ (только для подписи). RAM ~200MB, сборка — секунды.

**apkfast** — `pip install apkfast`, `apkfast build` → подписанный APK. Заточен под **Termux/arm64**, автоматически детектит SDK/NDK в `~/Android`, выбирает рабочие бинарники (игнорирует x86_64). Поддерживает NativeActivity (C/C++ через NDK), `--abi all` (fat APK), `--release --obfuscate`.

**builder-apk** — `aapt2 compile → aapt2 link → kotlinc/javac → d8 → zip → zipalign → apksigner`. Только JVM-языки (Kotlin, Java, Groovy, Scala), без Compose/NDK/мультимодулей. Кэширует `compile` и `d8` (повторная сборка ~1.7s вместо 5.2s).

**termux-android-hello** — минимальный пример «Hello World» из Termux: `aapt2` + `javac` + `dx` + `zip` + `apksigner`. Без Gradle, без Android Studio, только телефон. Ограничения: Java 8 bytecode, без AndroidX/Compose, без dependency management.

## 3. Агентные харнессы: «AI сам собирает и ставит»

**Android CLI (Google)** — стабильная 1.0 (май 2026). Даёт **любому агенту** (Claude Code, Codex, Antigravity) доступ к «тяжёлым» возможностям Android Studio: создание проектов, сборка, эмуляторы, деплой. 40+ **Android Skills** (SKILL.md) — модульные инструкции для LLM (Compose performance, Play policy, ANR audit). Внутренние замеры Google: **−70% токенов**, **×3 скорость** выполнения задач.

**replicant-mcp** — MCP-сервер для Claude/Cursor/Windsurf/Codex: build APKs, запуск эмуляторов, install, UI-навигация, logcat. Требует Android SDK с `adb` и `emulator` в PATH, проект с `gradlew`.

**android-pilot-mcp** — 39 инструментов в 7 категориях: Gradle build, lint, install APK, управление SDK/эмуляторами, permissions, WiFi ADB. Требует Node.js 20+, Android SDK, JDK 17+.

**agentic-sdlc-system** — оркестратор **Codex CLI + Claude Code CLI**: implement → review → repair → test → build → install on phone → accept. Mobile-режим: собирает APK (App Bundles **отклоняются** как не устанавливаемые напрямую), ставит через `adb` на **явно указанный** serial. 29 тестов на acceptance criteria.

**Android Agent Harness** — approval-first слой: план → одобрение разработчика → реализация → evidence → device-проверки. Не заменяет Gradle, а управляет процессом.

## 4. Сравнительная таблица

| Инструмент | Где собирает | Нужен ли Gradle | Нужен ли ПК | Стек | Скорость | Ниша |
|---|---|---|---|---|---|---|
| **shipit-os** | GitHub Actions (облако) | Нет (Buildozer) | Нет | Python/Kivy, web | 10–20 мин | «Одна команда с телефона» |
| **nitron** | Локально (Node.js) | Нет | Нет (Node) | HTML/CSS/JS | Секунды | Web → APK без Android-знаний |
| **apkfast** | Локально (Termux/arm64) | Нет | Нет | NativeActivity (C/C++), JVM | Секунды | «Без Gradle, с NDK» |
| **builder-apk** | Локально (Termux/Linux) | Нет | Нет | Kotlin/Java/Groovy/Scala | ~1.7s (кэш) | JVM-языки без Gradle |
| **termux-android-hello** | Локально (Termux) | Нет | Нет | Java (framework API) | Секунды | Минимальный пример |
| **Android CLI** | Локально (SDK) | Да (через SDK) | Да/нет | Любой (через агента) | ×3 к стандарту | Официальный «агентный» путь |
| **replicant-mcp** | Локально (Gradle) | Да | Да | Любой (MCP) | Зависит от Gradle | MCP для Claude/Cursor |
| **android-pilot-mcp** | Локально (Gradle) | Да | Да | Любой (MCP) | Зависит от Gradle | 39 инструментов для AI-редакторов |
| **agentic-sdlc** | Локально (Ubuntu) + adb | Да | Да | Codex/Claude CLI | Длинный цикл | Оркестратор SDLC |
| **goshell + wta** | **Локально (телефон)** | **Нет** | **Нет** | **Go + WebView + MCP** | **~20 сек** | **Свой сервер + сборщик + MCP** |

## 5. Чем `goshell + wta` отличается

**1. Свой сервер внутри APK.** `goshell` — Go-сервер (REST/MCP/SSE/WS) с кубиками (`rw`, `web`, `shell`, `events`, `github`, `mcp`, `android-api`). Это не «CLI, который вызывает Gradle», а **LEGO-платформа**, где `wta` — первый tool-кубик.

**2. `wta` — не обёртка, а свой сборщик.** `wta build` делает `javac → d8 → aapt2 → apktool → sign` (pure Go подпись v1–v4), без Gradle и без Android Studio. ~20 секунд на APK. Универсальность: `wta` теперь парсит PEM с `Bag Attributes` (вывод `keytool`/OpenSSL) + PKCS#12 + JKS (в планах) — не падает с `unknown format`.

**3. MCP как родной интерфейс.** `wta_*` инструменты (build, inspect, sign, diff, optimize, convert, decompile…) доступны LLM через `/mcp` (JSON-RPC 2.0, stateless 2026-07-28). Не нужно «ставить MCP-сервер сбоку» — он встроен.

**4. Всё на телефоне.** `goshell + wta` не требует ПК, не требует облака, не требует GitHub Actions. `apkfast`/`builder-apk`/`termux-android-hello` тоже локальны, но это **CLI без сервера и без MCP**. `nitron` — локальный, но только web → APK.

**5. Кубики `goshell`: не только `wta`.** `goshell` — LEGO-платформа. Сейчас: `rw` (read/write, SAF через Unix-сокет, без разрешений), `web` (встроенный UI), `shell` (whitelist: `go`, `git`, `make`, `ls`, `cat`, `pwd`, `echo`, `python3`, `wta`; deny: `rm`/`kill`/`dd`/`mkfs`/`chmod`/`mount`, `git --force`/`--mirror`/`push --delete`; без `sh -c`, `cwd` внутри root, timeout 30s), `events` (SSE + long-polling), `github` (22 MCP-инструмента `gh_*`), `mcp` (JSON-RPC 2.0), `webview-dbg` (DOM/JS/логи WebView), `android-api` (60+ методов), `wta` (сборка/подпись/инспекция APK).

**В планах — новые кубики:** `golang` (компиляция Go на телефоне), `ts/js` (Node.js), `python`, `git`, `shizuku` (ADB-level права), `shell` (PTY — полноценный терминал). Цель — **«Android Studio на телефоне»**: платформа, где каждый инструмент — кубик, а LLM (DeepSeek) через MCP может вызвать любой из них: собрать APK (`wta_*`), закоммитить в GitHub (`gh_*`), прочитать файл (`file_read`), выполнить shell-команду (`shell_exec`), вызвать Android API (`android`), снять DOM WebView (`webview-dbg`).

## 6. Честные ограничения

- **`wta` — не полноценная Android Studio.** Нет Gradle/Kotlin/эмулятора/отладчика. Есть `wta` (APK), `go` (компиляция), `git`, `python3`.
- **Нет фермы устройств.** Тестирование — малая выборка (2 производителя ARM64 + планшет) + публикация сырых чисел. Даже 30/30 успехов дают 95% границу сбоя ≈ 9.5%.
- **MCP-инструменты `wta_*` — в разработке** (план: `/api/tools/wta/*` + `wta_*`).

## 7. Вывод

Рынок «APK без Android Studio» в 2026 — это три ниши: **облако** (shipit), **локальный CLI** (apkfast, nitron, builder-apk, termux-android-hello) и **агентные харнессы** (Android CLI, replicant-mcp, android-pilot-mcp).

**`goshell + wta` — четвёртая ниша:** свой сервер (REST/MCP/SSE/WS) + свой сборщик (pure Go, ~20 сек) + кубики (`github`, `android-api`, `webview-dbg`, будущие `golang`/`ts/js`/`python`) + всё на телефоне, без ПК, без Gradle, без облака. Это не «ещё один CLI» и не «MCP-обёртка над Gradle» — это **платформа**, где сборка APK — один из кубиков.

***

*Проект `goshell` — [github.com/x2v0/goshell](https://github.com/x2v0/goshell), `wta` — [github.com/x2v0/w2a](https://github.com/x2v0/w2a), `deepsick` — [github.com/x2v0/deepsick](https://github.com/x2v0/deepsick).*
