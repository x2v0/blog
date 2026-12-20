## Тезис

Мы не пишем «мобильные приложения» в классическом смысле. Мы пишем **Go-сервер, упакованный в APK**, и **vanilla-фронтенд** (HTML/JS/CSS), который этот сервер обслуживает. Это не «Go и ваниль лучше React и Node», а «они дешевле в проверке». А в vibe coding побеждает не тот, кто быстрее пишет, а тот, у кого быстрее обратная связь.

## Backend: Go-сервер внутри APK

Компилируемый бэкенд, который не надо собирать Gradle'ом. Один бинарник, статическая типизация, `go build` / `go test` как быстрые детерминированные проверки.

**Почему это важно для vibe coding:**
- **Компилятор проверяет бесплатно.** ИИ пишет код — `go build` ловит ошибки типов/синтаксиса до запуска. Это и есть «дешёвая проверка».
- **Нет Gradle.** `wta build` собирает APK через `javac → d8 → aapt2 → sign` (~20 сек), без Gradle-демона и без Android Studio.
- **Один процесс.** Сервер живёт внутри APK, общается с Java-мостом через `Process` + JSON-RPC (`JavaBridge`), а с фронтендом — по HTTP на `127.0.0.1`.

Пример запуска Go из Java (без JNI):

    cd go && CGO_ENABLED=0 GOOS=android GOARCH=arm64 go build -o ../dist/app ./cmd/server
    cp dist/app android/app/src/main/jniLibs/arm64-v8a/libapp-server.so

    Process p = Runtime.getRuntime().exec(new String[]{
        getApplicationInfo().nativeLibraryDir + "/libapp-server.so",
        "-addr", "127.0.0.1:8333"
    });

**Фокус с переименованием `exe` → `.so`.** Go-бинарник, собранный под `GOOS=android GOARCH=arm64`, переименовывается в `libapp-server.so` и кладётся в `jniLibs/arm64-v8a/`. Android при установке распаковывает его в `nativeLibraryDir`, и Java запускает его через `Runtime.exec()` — как обычный процесс. Никакого JNI, CGO, NDK. Это и есть тот самый трюк, который позволяет держать Go-сервер внутри APK.

- **Тесты — часть сборки.** `go test ./...` — это не «отдельный этап», а та же команда, что и сборка.

## Frontend: vanilla HTML/JS/CSS

Никаких фреймворков, сборщиков, `node_modules`. ИИ генерирует `index.html` — мы открываем и видим результат.

**Почему это важно для vibe coding:**
- **Нет бандла — нет сборки.** Ошибку видно сразу в браузере/WebView, а не после `npm run build`.
- **Читается как текст.** Ванильный JS/CSS легко показать, объяснить и проверить — не нужно разбираться в магии фреймворка.
- **Меньше слоёв — меньше багов.** Нет «не так сгенерированного» React-хука или Vue-директивы; есть HTML, который либо работает, либо нет.

## Пример: mtapi

[mtapi](https://github.com/x2v0/mtapi) — ровно это.

- **Backend:** `libmtapi-server.so` (Go, 8 978 726 байт, GOOS=android, GOARCH=arm64, CGO_ENABLED=0) — локальный HTTP на `127.0.0.1:7788`.
- **Мост:** `JavaBridge` + `AndroidApiImpl` (2 060 строк) — 60+ методов Android (battery, wifi, sms_list, camera_photo, sensors…).
- **Frontend:** vanilla WebView — панель отладки (2 881 строка JS), без фреймворков.
- **Проверка:** 65/65 имён вызовов Go с обработчиком в Java, 62/62 JS-теста, `dispatch` на 63 операции.

Доступ к файлам через SAF (Unix-сокет, без разрешений):

    b, _ := safblob.OpenBucket("saf://@app-saf/tree/primary%3ADocuments")
    data, _ := b.ReadAll(ctx, "notes.md")

Скриншоты (собрано и запущено на телефоне):

![mtapi — экран 1](images/mtapi-1.png)
![mtapi — экран 2](images/mtapi-2.png)
![mtapi — экран 3](images/mtapi-3.png)
![mtapi — экран 4](images/mtapi-4.png)

Это не «демо» — это инструмент, который можно проверить на живом устройстве. И он собран на телефоне, без ПК, без Android Studio.

## Что это даёт в vibe coding

1. **Минимальная дистанция от кода до результата.** `go build` + `wta build` — секунды/20 сек, а не минуты в Gradle.
2. **Компилятор как проверяющий.** Типы, `go vet`, `go test` — бесплатно и мгновенно.
3. **Фронтенд без сборки.** Открыл WebView — увидел результат; нет «этапа сборки», который надо ждать.
4. **Проверка — часть цикла, а не отдельная работа.** `make check` — одна команда; `go test` — та же, что и сборка.

## Вывод

Мы выбираем Go и ванильный фронт не потому, что они «модные» или «лучшие». Мы выбираем их потому, что они **дешевле в проверке**. В vibe coding сила генератора вторична — узкое место это проверка. А Go-сервер + vanilla HTML/JS/CSS — это минимальная цена этой проверки.

---

**Ссылки:**
- [mtapi](https://github.com/x2v0/mtapi)
- [goshell](https://github.com/x2v0/goshell)
- [wta](https://github.com/x2v0/w2a)
- [deepsick](https://github.com/x2v0/deepsick)
- [AGENTS.md — правила deepsick](https://github.com/x2v0/deepsick/blob/main/AGENTS.md)
- [Разработка на телефоне — это не про бедность, а про скорость проверки](https://www.linux.org.ru/articles/ai/18444209)