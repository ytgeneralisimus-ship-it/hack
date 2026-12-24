# NULLPOINT

Фейковый хакерский тулкит для приколов. Fake hacking toolkit for pranks.

[Русский](#русский) | [English](#english)

## Русский

NULLPOINT - это сборник фейковых хакерских утилит, которые выглядят как настоящие, но ничего не взламывают.

Проект сделан для приколов, розыгрышей, съёмок видео, стримов и демонстраций. Все "сканирования", "взломы", "пароли" и "слитые базы" - это заранее заготовленный текст, случайные числа и анимация. Программа не делает сетевых запросов, не подключается к чужим системам, не проверяет DNS, не читает и не шифрует файлы. Все IP, домены, логины, пароли, уязвимости и хеши в выводе выдуманы. Даже если ввести в команду `web` настоящий домен, терминал не обращается к нему: адрес, "уязвимости" и "слитая база" генерируются локально.

### Что внутри

Один набор из семи фейковых утилит с реалистичными названиями и команда смены цели. Он работает в двух видах: как веб-терминал в стиле Kali Linux и как обычная консольная программа для Termux и ПК.

- ghostrecon - "сканер сети": показывает правдоподобный список открытых портов и сервисов цели
- sqlhammer - "эксплуатация веб-приложения": имитирует SQL-инъекцию и получение списка баз данных
- keyhydra - "подбор пароля": имитирует перебор SSH-пароля по словарю
- shellforge - "фреймворк эксплуатации": имитирует получение root-сессии и скачивание файла
- blackout - "зачистка следов": имитирует уничтожение логов и очистку истории
- opstat - "сводка операции": показывает состояние цели, доступа и следов
- web (алиасы site, hack) - "взлом сайта" по домену: "находит" сайт, показывает выдуманные DNS, whois, сервер и технологии, случайно "находит" уязвимости или не находит, а если нашёл - сразу "эксплуатирует" и "скачивает" дамп в `/root/loot`
- target - смена цели прямо в терминале, без правки файлов

Ни одна из утилит ничего не делает с реальной системой. Это симуляция для зрителя.

### Быстрый старт: Termux и ПК

Вариант 1: установка одной командой. Подходит для Termux на Android, Linux, macOS и WSL. Скрипт `install.sh` сам определяет платформу, скачивает репозиторий в `~/.nullpoint`, ставит команду `nullpoint` и запускает веб-терминал:

```
curl -fsSL https://raw.githubusercontent.com/ytgeneralisimus-ship-it/hack/main/install.sh | bash
```

Сразу запустить консольную версию в этом же окне:

```
curl -fsSL https://raw.githubusercontent.com/ytgeneralisimus-ship-it/hack/main/install.sh | bash -s -- --cli
```

Другие параметры установщика:

- `--port 8080` - другой порт для веб-терминала
- `--web` - запустить веб-терминал (режим по умолчанию)
- `NULLPOINT_REF=имя_ветки` - скачать другую ветку или тег вместо `main`
- `NULLPOINT_DIR=путь` - другой каталог установки

Что делает установщик:

- определяет платформу: Termux, Linux, macOS или WSL
- в Termux при нехватке curl, wget или python ставит их через `pkg install`
- скачивает архив репозитория и распаковывает его в `~/.nullpoint`
- создаёт команду `nullpoint` в `$PREFIX/bin` (Termux) или `~/.local/bin` (ПК)
- запускает веб-терминал на `http://127.0.0.1:8000/` и открывает браузер через `termux-open-url`, `open` или `xdg-open`, либо печатает ссылку

После установки команда `nullpoint` в любой момент запускает консольную версию, `nullpoint --help` показывает справку.

Вариант 2: вручную, без установщика.

- Termux: `pkg install -y python`, затем `python nullpoint.py` в папке проекта. Либо открой `index.html` в браузере телефона.
- Windows: `python nullpoint.py` или просто открой `index.html` в браузере.
- Linux и macOS: `python3 nullpoint.py` или открой `index.html` в браузере.

Веб-версия не требует сборки и сервера: `index.html` работает и как локальный файл. Можно также опубликовать репозиторий на GitHub Pages: Settings -> Pages -> Deploy from a branch -> main -> / (root).

Консольная версия написана на чистом Python 3 без зависимостей. На узком экране телефона большой баннер автоматически заменяется на компактный.

### Как пользоваться

Команды в веб-терминале и в `nullpoint.py` одинаковые:

| Команда | Что делает |
| --- | --- |
| `recon` | запускает ghostrecon, скан текущей цели |
| `breach` | запускает цепочку sqlhammer -> keyhydra -> shellforge |
| `web <домен>` | фейковый взлом сайта, алиасы `site` и `hack` |
| `wipe` | запускает blackout, зачистка следов |
| `demo` | полный сценарий: recon + breach + wipe без ручного ввода |
| `target [ip] [host]` | показать или сменить цель |
| `status` | сводка операции |
| `help` | список команд |
| `clear` | очистить экран |
| `exit` | выйти (в веб-версии перезагружает терминал) |

В веб-терминале также работают `ls`, `ls -la`, `pwd`, `whoami`, `id`, `hostname`, `uname -a`, `date`, `ip a`, `history`, `cat notes.txt`. В консольной версии есть `whoami`, `id`, `pwd`, `hostname`.

#### Смена цели: target

```
target                          показать текущую цель
target 10.10.14.77              сменить адрес, имя цели создастся автоматически
target 10.10.14.77 core-db01    сменить адрес и имя цели вручную
```

Пример вывода:

```
┌──(root㉿kali)-[~]
└─# target 10.10.14.77
[+] target updated: 10.10.14.77  (nexus-db26)
```

Новый адрес и имя сразу подставляются во все утилиты: в скан ghostrecon, в адрес сайта для sqlhammer, в SSH-цель для keyhydra, в RHOSTS и имя компьютера для shellforge, в приглашение оболочки цели, в `status` и в `notes.txt`. Смена цели сбрасывает статус "доступ получен" и "следы зачищены". Если имя не указано, оно генерируется из адреса и всегда получается в одном и том же виде, например `nexus-web42`. Неверный адрес или имя выводят подсказку.

#### Фейковый взлом сайта: web

```
web example.com
web https://www.example.com/
site my-site.ru
hack shop.example.org
```

Что происходит по шагам:

1. Терминал "ищет" сайт: показывает выдуманные A и AAAA записи, NS, MX, данные whois.
2. "Подключается" к сайту: показывает ответ HTTP 200, сервер, технологии, заголовок страницы, найденные пути.
3. Запускает "скан уязвимостей" с прогресс-баром.
4. Дальше случайно:
   - примерно в 7 случаях из 10 "находит" от 1 до 3 уязвимостей, сразу "эксплуатирует" главную из них, получает "root", "выгружает" базу и автоматически "скачивает" архив в `/root/loot/<домен>_<дата>.tar.gz` с прогресс-баром и баннером ACCESS GRANTED;
   - в остальных случаях пишет, что эксплуатируемых уязвимостей нет и цель выглядит защищённой.

Профиль сайта (IP, регистратор, сервер, технологии) для одного домена всегда одинаковый, а результат скана случайный при каждом запуске: можно повторить `web example.com` и получить другой исход. Домен должен быть похож на домен: `example.com`, `my-site.ru`, `shop.example.org`. Схема `http://` или `https://`, `www.` и путь после слэша отбрасываются автоматически. Если ввести ерунду, терминал покажет подсказку.

Важно: команда `web` не делает никаких реальных запросов и не проверяет, существует ли сайт. Даже для настоящего домена все данные и "уязвимости" придуманы.

#### Горячие клавиши веб-терминала

- `Ctrl+C` - прервать выполняющуюся команду
- `Ctrl+L` - очистить экран
- `Ctrl+U` - стереть введённую строку
- стрелки вверх и вниз - история команд
- двойной клик по заголовку окна - полноэкранный режим
- кнопка `sound` в заголовке - включить или выключить звук клавиш
- на телефоне: тап по терминалу открывает экранную клавиатуру

#### Консольная версия

- запуск: `nullpoint` после установщика или `python3 nullpoint.py` вручную
- `Ctrl+C` - прервать вывод команды, `Ctrl+D` - выход
- команды те же, что в таблице выше

### Как устроено

- `index.html` - разметка веб-терминала
- `style.css` - оформление веб-терминала
- `app.js` - логика веб-терминала: загрузка, оболочка, утилиты, target, web, звук, ввод с телефона
- `nullpoint.py` - консольная версия для Termux и ПК
- `install.sh` - установщик с определением платформы и автоскачиванием
- `README.md` - этот файл

Никаких сборок, зависимостей и бэкенда.

### Что можно поменять

В начале `app.js`:

- `DEFAULT_TARGET_IP` - адрес цели по умолчанию, `10.10.14.23`
- `DEFAULT_TARGET_HOST` - имя цели по умолчанию, `nexus-web01`
- `LOCAL_IP` - адрес атакующего, `10.10.14.5`
- `LOOT_MIB` - размер "выгруженного файла" в мебибайтах, `1228.8`

В начале `nullpoint.py`:

- `DEFAULT_TARGET_IP`, `DEFAULT_TARGET_HOST`, `LOCAL_IP`, `LOOT_MIB` - то же самое для консольной версии

Цель также меняется во время работы командой `target`. Тексты вывода лежат в `cmdRecon`, `cmdBreach`, `cmdWipe` и `cmdWeb`; списки уязвимостей для `web` находятся в `highPool` и `extraPool` в `app.js` и в `high_pool` и `extra_pool` в `nullpoint.py`. В `install.sh` можно поменять `REPO` на свой репозиторий.

### Важно

- Проект ничего не взламывает и не может навредить.
- Команда `web` не отправляет запросов в интернет, даже если указан реальный сайт.
- Не выдавайте проект за настоящее средство атаки и не используйте, чтобы пугать людей.
- Если показываете терминал другим, помните: цель, сайты и все данные придуманы.

## English

NULLPOINT is a collection of fake hacking utilities that look real but do not hack anything.

The project is made for pranks, jokes, videos, streams and demos. Every scan, breach, password, vulnerability and leaked database is pre-written text, random numbers and animation. The program makes no network requests, does not connect to other systems, does not resolve DNS and does not read or encrypt files. All IPs, domains, logins, passwords, vulnerabilities and hashes in the output are fictional. Even if you type a real domain into `web`, the terminal never contacts it: the address, "vulnerabilities" and "leaked database" are generated locally.

### What is inside

One set of seven fake utilities with realistic names and a target command. It works in two forms: as a web terminal that looks like Kali Linux and as a plain console program for Termux and PC.

- ghostrecon - fake network scanner: shows a plausible list of open ports and services on the target
- sqlhammer - fake web exploitation tool: imitates SQL injection and database discovery
- keyhydra - fake password auditor: imitates SSH brute force with a wordlist
- shellforge - fake exploitation framework: imitates a root session and a file download
- blackout - fake trace cleaner: imitates log shredding and history wipe
- opstat - fake operation summary: shows the state of the target, access and traces
- web (aliases site, hack) - fake website hack by domain: "finds" the site, shows fictional DNS, whois, server and tech, randomly "finds" vulnerabilities or finds nothing, and if it finds something it immediately "exploits" it and "downloads" a dump to `/root/loot`
- target - change the target right in the terminal, no file edits needed

None of the tools touch a real system. It is a simulation for the viewer.

### Quick start: Termux and PC

Option 1: one-command install. Works on Termux for Android, Linux, macOS and WSL. The `install.sh` script detects the platform, downloads the repository to `~/.nullpoint`, installs the `nullpoint` command and launches the web terminal:

```
curl -fsSL https://raw.githubusercontent.com/ytgeneralisimus-ship-it/hack/main/install.sh | bash
```

Start the console version in the same window right away:

```
curl -fsSL https://raw.githubusercontent.com/ytgeneralisimus-ship-it/hack/main/install.sh | bash -s -- --cli
```

Other installer options:

- `--port 8080` - another port for the web terminal
- `--web` - start the web terminal (default mode)
- `NULLPOINT_REF=branch_name` - download another branch or tag instead of `main`
- `NULLPOINT_DIR=path` - another install directory

What the installer does:

- detects the platform: Termux, Linux, macOS or WSL
- on Termux, installs missing curl, wget or python with `pkg install`
- downloads the repository archive and unpacks it to `~/.nullpoint`
- creates the `nullpoint` command in `$PREFIX/bin` (Termux) or `~/.local/bin` (PC)
- starts the web terminal on `http://127.0.0.1:8000/` and opens the browser with `termux-open-url`, `open` or `xdg-open`, or prints the link

After install, `nullpoint` starts the console version at any time, and `nullpoint --help` shows help.

Option 2: manual, no installer.

- Termux: `pkg install -y python`, then `python nullpoint.py` in the project folder. Or open `index.html` in the phone browser.
- Windows: `python nullpoint.py` or just open `index.html` in a browser.
- Linux and macOS: `python3 nullpoint.py` or open `index.html` in a browser.

The web version needs no build and no server: `index.html` works as a local file too. You can also publish the repository with GitHub Pages: Settings -> Pages -> Deploy from a branch -> main -> / (root).

The console version is written in pure Python 3 with no dependencies. On a narrow phone screen the big banner is replaced with a compact one automatically.

### Usage

The commands are the same in the web terminal and in `nullpoint.py`:

| Command | Action |
| --- | --- |
| `recon` | run ghostrecon, scan the current target |
| `breach` | run the chain sqlhammer -> keyhydra -> shellforge |
| `web <domain>` | fake website hack, aliases `site` and `hack` |
| `wipe` | run blackout, erase traces |
| `demo` | full scenario: recon + breach + wipe, hands off |
| `target [ip] [host]` | show or change the target |
| `status` | operation summary |
| `help` | list of commands |
| `clear` | clear the screen |
| `exit` | log out (reloads the terminal in the web version) |

The web terminal also supports `ls`, `ls -la`, `pwd`, `whoami`, `id`, `hostname`, `uname -a`, `date`, `ip a`, `history`, `cat notes.txt`. The console version supports `whoami`, `id`, `pwd`, `hostname`.

#### Changing the target: target

```
target                          show the current target
target 10.10.14.77              change the address, the target name is generated
target 10.10.14.77 core-db01    change the address and the name manually
```

Example output:

```
┌──(root㉿kali)-[~]
└─# target 10.10.14.77
[+] target updated: 10.10.14.77  (nexus-db26)
```

The new address and name are used by every tool at once: the ghostrecon scan, the website address for sqlhammer, the SSH target for keyhydra, RHOSTS and the computer name in shellforge, the target shell prompt, `status` and `notes.txt`. Changing the target resets the "access granted" and "traces clean" state. If no name is given, it is generated from the address and is always the same for the same address, for example `nexus-web42`. A bad address or name prints a usage hint.

#### Fake website hack: web

```
web example.com
web https://www.example.com/
site my-site.ru
hack shop.example.org
```

What happens step by step:

1. The terminal "looks up" the site: shows fictional A and AAAA records, NS, MX and whois data.
2. It "connects" to the site: shows an HTTP 200 response, server, technologies, page title and discovered paths.
3. It runs a "vulnerability scan" with a progress bar.
4. Then the result is random:
   - in about 7 runs out of 10 it "finds" 1 to 3 vulnerabilities, immediately "exploits" the main one, gets "root", "dumps" the database and automatically "downloads" an archive to `/root/loot/<domain>_<date>.tar.gz` with a progress bar and an ACCESS GRANTED banner;
   - otherwise it reports no exploitable vulnerabilities and says the target looks hardened.

The site profile (IP, registrar, server, tech) is always the same for one domain, but the scan result is random on every run: run `web example.com` again and you may get another outcome. The domain must look like a domain: `example.com`, `my-site.ru`, `shop.example.org`. The `http://` or `https://` scheme, `www.` and the path after a slash are stripped automatically. Bad input prints a usage hint.

Important: the `web` command makes no real requests and does not check whether the site exists. Even for a real domain, all data and "vulnerabilities" are fictional.

#### Web terminal hotkeys

- `Ctrl+C` - abort the running command
- `Ctrl+L` - clear the screen
- `Ctrl+U` - erase the current input line
- up and down arrows - command history
- double click on the title bar - fullscreen
- `sound` button in the title bar - toggle key sounds
- on a phone: tap the terminal to open the on-screen keyboard

#### Console version

- start: `nullpoint` after the installer or `python3 nullpoint.py` manually
- `Ctrl+C` - abort command output, `Ctrl+D` - exit
- commands are the same as in the table above

### How it works

- `index.html` - web terminal markup
- `style.css` - web terminal styling
- `app.js` - web terminal logic: boot, shell, tools, target, web, sound, phone input
- `nullpoint.py` - console version for Termux and PC
- `install.sh` - installer with platform detection and auto download
- `README.md` - this file

No build step, no dependencies, no backend.

### Customization

At the top of `app.js`:

- `DEFAULT_TARGET_IP` - default target address, `10.10.14.23`
- `DEFAULT_TARGET_HOST` - default target name, `nexus-web01`
- `LOCAL_IP` - attacker address, `10.10.14.5`
- `LOOT_MIB` - fake downloaded file size in mebibytes, `1228.8`

At the top of `nullpoint.py`:

- `DEFAULT_TARGET_IP`, `DEFAULT_TARGET_HOST`, `LOCAL_IP`, `LOOT_MIB` - the same for the console version

The target also changes at runtime with the `target` command. Output text lives in `cmdRecon`, `cmdBreach`, `cmdWipe` and `cmdWeb`; the vulnerability lists for `web` are `highPool` and `extraPool` in `app.js` and `high_pool` and `extra_pool` in `nullpoint.py`. In `install.sh` you can change `REPO` to your own repository.

### Important

- The project does not hack anything and cannot cause harm.
- The `web` command sends no requests to the internet, even if you type a real website.
- Do not present the project as a real attack tool and do not use it to scare people.
- When you show the terminal to someone, remember: the target, the websites and all data are fictional.
