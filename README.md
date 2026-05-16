# Zapret GUI

Графическая оболочка для [Flowseal/zapret-discord-youtube](https://github.com/Flowseal/zapret-discord-youtube) — обхода блокировок Discord и YouTube на Windows.

Все стратегии (`general.bat`, `general (ALT2).bat` … `(ALT11).bat`, `(FAKE TLS AUTO)`, `(SIMPLE FAKE)` и т. д.) и бинарники (`winws.exe`, `WinDivert`) уже лежат в подпапке `zapret/`. Скачивать и распаковывать ничего отдельно не нужно.

## Возможности

- Все 20 стратегий обхода в выпадающем списке
- Запуск и остановка `winws.exe` одной кнопкой
- Установка / удаление службы Windows через `service.bat`
- Перезапуск с UAC, если нужны права администратора
- Индикатор состояния (опрос процесса каждые 2 секунды)
- Запоминание выбранной стратегии и папки между запусками
- Тёмная тема на customtkinter

## Запуск готовой сборки

После сборки (см. ниже) появляется папка `dist/Zapret/` с одним `.exe` и распакованным `zapret/`. Эту папку можно скопировать куда угодно и запустить `Zapret-GUI.exe` — Python и зависимости не требуются.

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

Результат: `dist/Zapret/Zapret-GUI.exe` рядом с папкой `zapret/`. Сборка делается через PyInstaller в режиме `--windowed` по spec-файлу `Zapret-GUI.spec`.

### Почему `zapret/` лежит рядом с exe, а не внутри `--onefile`

`winws.exe` тянет за собой драйвер режима ядра `WinDivert64.sys`. Загрузка драйвера из временной папки PyInstaller (`%TEMP%\_MEIxxxxx`) часто блокируется Windows и антивирусами, а служба, установленная через `service.bat`, перестаёт находить файл после перезагрузки. Отдельная папка решает обе проблемы.

## Структура проекта

```
zapret-gui/
├── main.py                 — точка входа
├── app.py                  — окно и логика интерфейса
├── zapret_runner.py        — запуск/остановка winws.exe и .bat
├── requirements.txt
├── run.bat                 — запуск из исходников
├── build.bat               — сборка .exe
├── Zapret-GUI.spec         — конфиг PyInstaller
├── README.md
└── zapret/                 — оригинальный репозиторий Flowseal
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

В выпадающем списке приложения доступны все варианты, которые лежат в `zapret/`:

- **general** — базовая
- **ALT, ALT2 … ALT11** — альтернативные пресеты
- **FAKE TLS AUTO**, **FAKE TLS AUTO ALT**, **ALT2**, **ALT3**
- **SIMPLE FAKE**, **SIMPLE FAKE ALT**, **SIMPLE FAKE ALT2**

Если одна не работает у провайдера, попробуйте следующую. Подробности по подбору — в [README оригинального проекта](https://github.com/Flowseal/zapret-discord-youtube#readme).

## Лицензия

GUI — MIT. `zapret/` распространяется под лицензией оригинального проекта (см. `zapret/LICENSE.txt`).

## Источник

Стратегии, бинарники и логика обхода: [github.com/Flowseal/zapret-discord-youtube](https://github.com/Flowseal/zapret-discord-youtube). Вся заслуга — автору и контрибьюторам этого репозитория.
