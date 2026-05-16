# Zapret GUI

Графическая оболочка для [Flowseal/zapret-discord-youtube](https://github.com/Flowseal/zapret-discord-youtube) — обхода блокировок Discord и YouTube на Windows.

Все стратегии (`general.bat`, `general (ALT2).bat` … `(ALT11).bat`, `(FAKE TLS AUTO)`, `(SIMPLE FAKE)` и т. д.) и бинарники (`winws.exe`, `WinDivert`) **уже встроены в exe**. После сборки получается один-единственный файл — пользователь просто открывает его, и всё работает.

## Возможности

- Все 20 стратегий обхода в выпадающем списке
- Запуск и остановка `winws.exe` одной кнопкой
- Установка / удаление службы Windows через `service.bat`
- Перезапуск с UAC, если нужны права администратора
- Индикатор состояния (опрос процесса каждые 2 секунды)
- Запоминание выбранной стратегии и папки между запусками
- Тёмная тема на customtkinter

## Готовая сборка

После сборки появляется один файл — `dist/Zapret-GUI.exe` (~21 МБ).

При первом запуске exe автоматически распаковывает папку `zapret/` рядом с собой (или в `%LOCALAPPDATA%\ZapretGUI\zapret`, если рядом писать нельзя — например, когда exe лежит в `Program Files`). Дальше — просто запускайте exe.

Python и зависимости пользователю не нужны.

Для установки в качестве службы Windows нужны права администратора. GUI предложит перезапуститься с повышением прав сам.

## Запуск из исходников (dev)

```cmd
run.bat
```

Скрипт создаст venv, поставит зависимости и откроет GUI.

Вручную:

```cmd
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Требуется Python 3.10 или новее.

## Сборка .exe

```cmd
build.bat
```

Внутри:
1. PyInstaller вшивает всю папку `zapret/` в exe под именем `_zapret_bundle`
2. При первом старте `zapret_runner.ensure_zapret_extracted()` копирует её рядом с exe
3. Дальше работает как обычная папка zapret-discord-youtube

Spec-файл — `Zapret-GUI.spec`. Режим `--windowed --onefile` (без чёрного консольного окна).

### Почему распаковываем рядом, а не запускаем из временной папки PyInstaller

`winws.exe` тянет за собой драйвер режима ядра `WinDivert64.sys`. Загрузка драйвера из временной папки PyInstaller (`%TEMP%\_MEIxxxxx`) часто блокируется Windows и антивирусами, а служба, установленная через `service.bat`, перестаёт находить файл после перезагрузки. Поэтому при первом запуске мы один раз раскладываем `zapret/` в постоянное место.

## Структура проекта

```
zapret-gui/
├── main.py                 — точка входа
├── app.py                  — окно и логика интерфейса
├── zapret_runner.py        — запуск/остановка winws.exe и .bat, самораспаковка
├── requirements.txt
├── run.bat                 — запуск из исходников
├── build.bat               — сборка .exe одной командой
├── Zapret-GUI.spec         — конфиг PyInstaller
├── README.md
└── zapret/                 — оригинальный репозиторий Flowseal (исходник для сборки)
    ├── general.bat
    ├── general (ALT*).bat
    ├── general (FAKE TLS AUTO*).bat
    ├── general (SIMPLE FAKE*).bat
    ├── service.bat
    ├── bin/   (winws.exe, WinDivert*, *.bin)
    ├── lists/
    └── utils/
```

## Стратегии

В выпадающем списке доступны все варианты, которые лежат в `zapret/`:

- **general** — базовая
- **ALT, ALT2 … ALT11** — альтернативные пресеты
- **FAKE TLS AUTO**, **FAKE TLS AUTO ALT**, **ALT2**, **ALT3**
- **SIMPLE FAKE**, **SIMPLE FAKE ALT**, **SIMPLE FAKE ALT2**

Если одна не работает у провайдера, попробуйте следующую. Подробности — в [README оригинального проекта](https://github.com/Flowseal/zapret-discord-youtube#readme).

## Лицензия

GUI — MIT. Содержимое `zapret/` распространяется под лицензией оригинального проекта (см. `zapret/LICENSE.txt`).

## Источник

Стратегии, бинарники и логика обхода: [github.com/Flowseal/zapret-discord-youtube](https://github.com/Flowseal/zapret-discord-youtube). Вся заслуга — автору и контрибьюторам этого репозитория.
