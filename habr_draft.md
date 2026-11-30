# Go внутри APK: Android-приложение без Android Studio, JNI и разрешений

Хабр любит истории «как я сделал X без Y». Вот моя: как собрать полноценное Android-приложение,
не открывая Android Studio, не запрашивая ни одного разрешения и не написав ни строчки Kotlin.
Только Go, WebView и один shell-скрипт.

## Проблема

Стандартный путь Android-разработчика:

1. Мощный ПК (или сервер).
2. Android Studio (10–20 ГБ).
3. Kotlin/Java.
4. Gradle, зависимости, эмуляторы.
5. Сборка APK.
6. Разрешения: `READ_EXTERNAL_STORAGE`, `MANAGE_EXTERNAL_STORAGE` — и объяснение Google, зачем.

**90% людей отсекаются на шаге 1.** А те, кто прошёл, тратят часы на шаг 4.

Я хотел: **телефон как фабрика приложений**. Идея → `make demo` → готовый APK за минуту.

## Решение: Go-сервер внутри APK + WebView

`goshell-android` — это шаблон, в котором:

- **Go-сервер** работает как foreground service внутри APK.
- **UI — это WebView**, который грузит `http://127.0.0.1:8333/` с этого сервера.
- **Файлы** — через Storage Access Framework (SAF), без разрешений.

Снаружи — обычное Android-приложение. Внутри — мини-веб-сервер на Go, который отдаёт HTML и API.

## Три технических трюка

### 1. Go внутри APK без JNI/NDK

Обычно Go-код в Android требует `gomobile` и JNI-обвязки. Это боль: `javah`, `cgo`, NDK.

Мы делаем проще:

```makefile
cd go && CGO_ENABLED=0 GOOS=android GOARCH=arm64 go build -o ../dist/app ./cmd/server
cp dist/app android/app/src/main/jniLibs/arm64-v8a/libapp-server.so
```

Go-бинарь кладётся в `jniLibs/` **как .so-библиотека**. Android упаковывает его в APK.
Java просто **исполняет его** через `Runtime.exec()`:

```java
Process p = Runtime.getRuntime().exec(new String[]{
    getApplicationInfo().nativeLibraryDir + "/libapp-server.so",
    "-addr", "127.0.0.1:8333"
});
```

**Ноль JNI, ноль NDK.** Go-сервер — это отдельный процесс, Java с ним общается по HTTP.

### 2. SAF-мост через Unix-сокет

SAF даёт доступ к папкам **без разрешений** — пользователь сам выбирает папку в системном диалоге.
Но API — только Java. Go-сервер про SAF ничего не знает.

Решение: Java поднимает `LocalServerSocket("@app-saf")` и слушает RPC-запросы.
Go-драйвер (через `gocloud.dev`) отправляет `open/read/write/list` в этот сокет:

```go
b, _ := safblob.OpenBucket("saf://@app-saf/tree/primary%3ADocuments")
data, _ := b.ReadAll(ctx, "notes.md")
```

Go видит SAF-папку как обычную файловую систему. **JNI не нужен, но доступ есть.**

### 3. Ноль external permissions

В манифесте — только `INTERNET` (для localhost) и `FOREGROUND_SERVICE`. Никаких `READ_EXTERNAL_STORAGE`,
`MANAGE_EXTERNAL_STORAGE`. Импорт файлов — через `ACTION_OPEN_DOCUMENT` (пользователь сам выбрал).
Google Play такое любит: меньше поводов для отказа.

## Как это выглядит в работе

```bash
./scripts/init.sh myapp       # -> ~/gowrk/myapp/
cd ~/gowrk/myapp
make apk                      # -> build/myapp.apk
make install                  # -> termux-open build/myapp.apk
```

20 секунд — и APK на экране. Никакого Android Studio.

![Сборка в Termux](https://x2v0.github.io/blog/habr/termux-build.jpg)
*Скриншот: сборка APK прямо в терминале Termux на телефоне — 16.7 секунды.*


![demo2 — Hello from shell](https://x2v0.github.io/blog/habr/demo2.jpg)

*Скриншот: приложение `demo2`, собранное на телефоне за 20 секунд.*

Структура приложения:

```
<app>/
├── android/app/src/main/       # манифест, java, res
├── shell/go/                   # переиспользуемое ядро (repository, server, safblob)
├── go/                         # код приложения (cmd/server/main.go)
├── content/                    # стартовый контент
├── Makefile
└── wta.yaml
```

## Кому это нужно

- **Школьникам и студентам** — нет денег на мощный ноутбук, но есть телефон.
- **Разработчикам из бедных стран** — телефон есть у всех, компьютер — нет.
- **Go-разработчикам** — не надо учить Kotlin, весь бэкенд на Go.
- **Privacy-активистам** — ноль разрешений, всё на localhost.
- **Быстрым прототипам** — идея за 5 минут на телефоне.

## Почему до этого не додумались

По частям — додумывались:

- Go в Android — `gomobile` (но с JNI).
- WebView как UI — Cordova, Capacitor (но на JS).
- SAF без permissions — стандартный путь (но с JNI).
- Локальный сокет для RPC — стандартный трюк (но не для SAF).

**Уникальность — в комбинации и в отказе от «стандартного» пути.**
Все привыкли: «Android = Kotlin + Gradle + JNI». Мы говорим: «Android = Go + WebView + один shell-скрипт».

## Примеры приложений

- **mtapi** — [исходники](https://github.com/x2v0/mtapi) · [демо](https://x2v0.github.io/mtapi/demo/)

![mtapi demo](https://x2v0.github.io/blog/habr/mtapi.jpg)

*Скриншот: mtapi — пример приложения на этом конструкторе.*

## Что дальше

- Миграция `mdnote` (заметки с Markdown) на этот шаблон.
- SAF `Refresh()` — диагностика зависания на 10s.
- `docs/` — архитектура, протокол SAF, разрешения.

## Ссылки

- Репозиторий: [github.com/x2v0/goshell-android](https://github.com/x2v0/goshell-android)
- Блог: [x2v0.github.io/blog](https://x2v0.github.io/blog/)

---

*Проект открытый (MIT). Приглашаю к обсуждению: что ещё можно упростить в мобильной разработке?*
