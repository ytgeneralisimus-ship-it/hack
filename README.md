# NULLPOINT

Фейковый хакерский тулкит для приколов. Fake hacking toolkit for pranks.

[Русский](#русский) | [English](#english)

## Русский

NULLPOINT - это сборник фейковых хакерских утилит, которые выглядят как настоящие, но ничего не взламывают.

Проект сделан для приколов, розыгрышей, съёмок видео, стримов и демонстраций. Все "сканирования", "взломы", "пароли" и "слитые базы" - это заранее заготовленный текст и анимация. Программа не делает сетевых запросов, не подключается к чужим системам, не читает и не шифрует файлы. Все IP, домены, логины, пароли и хеши в выводе выдуманы.

### Что внутри

Один веб-терминал, который выглядит как консоль Kali Linux с установленным набором инструментов NULLPOINT:

- ghostrecon - "сканер сети": показывает правдоподобный список открытых портов и сервисов цели
- sqlhammer - "эксплуатация веб-приложения": имитирует SQL-инъекцию и получение списка баз данных
- keyhydra - "подбор пароля": имитирует перебор SSH-пароля по словарю
- shellforge - "фреймворк эксплуатации": имитирует получение root-сессии и скачивание файла
- blackout - "зачистка следов": имитирует уничтожение логов и очистку истории
- opstat - "сводка операции": показывает состояние "цели", "доступа" и "следов"

Ни одна из утилит ничего не делает с реальной системой. Это симуляция для зрителя.

### Как запустить

Скачать репозиторий и открыть `index.html` в браузере. Либо поднять локальный сервер:

```
python3 -m http.server 8000
```

и открыть `http://localhost:8000`.

Можно опубликовать на GitHub Pages: Settings -> Pages -> Deploy from a branch -> main -> / (root).

### Как пользоваться

После короткой имитации загрузки появляется приглашение командной строки. Команды:

| Команда | Что делает |
| --- | --- |
| `recon` | запускает ghostrecon, скан цели |
| `breach` | запускает цепочку sqlhammer -> keyhydra -> shellforge |
| `wipe` | запускает blackout, зачистка следов |
| `demo` | полный сценарий: recon + breach + wipe без ручного ввода |
| `status` | сводка операции |
| `help` | список команд |
| `clear` | очистить экран |
| `exit` | выйти и перезагрузить терминал |

Дополнительно работают обычные команды оболочки: `ls`, `ls -la`, `pwd`, `whoami`, `id`, `hostname`, `uname -a`, `date`, `ip a`, `history`, `cat notes.txt`.

Горячие клавиши:

- `Ctrl+C` - прервать выполняющуюся команду
- `Ctrl+L` - очистить экран
- `Ctrl+U` - стереть введённую строку
- двойной клик по заголовку окна - полноэкранный режим
- кнопка `sound` в заголовке - включить или выключить звук клавиш
- стрелки вверх и вниз - история команд

### Как устроено

- `index.html` - разметка терминала
- `style.css` - оформление
- `app.js` - весь сценарий: загрузка, оболочка, вывод утилит, звук

Никаких сборок, зависимостей и бэкенда. Чистые HTML, CSS и JavaScript.

### Что можно поменять

В начале `app.js` лежат константы:

- `TARGET_IP` - "адрес цели", по умолчанию `10.10.14.23`
- `TARGET_HOST` - "имя цели", по умолчанию `nexus-web01`
- `LOCAL_IP` - "адрес атакующего", по умолчанию `10.10.14.5`
- `LOOT_MIB` - "размер выгруженного файла" в мебибайтах, по умолчанию `1228.8`

Тексты вывода находятся в функциях `cmdRecon`, `cmdBreach` и `cmdWipe`. Их можно переписать под свой сценарий.

### Важно

- Проект ничего не взламывает и не может навредить.
- Не выдавайте его за настоящее средство атаки и не используйте, чтобы пугать людей.
- Если показываете терминал другим, помните: цель и все данные придуманы.

## English

NULLPOINT is a collection of fake hacking utilities that look real but do not hack anything.

The project is made for pranks, jokes, videos, streams and demos. Every scan, breach, password and leaked database is pre-written text and animation. The program makes no network requests, does not connect to other systems and does not read or encrypt files. All IPs, domains, logins, passwords and hashes in the output are fictional.

### What is inside

One web terminal that looks like a Kali Linux console with the NULLPOINT toolkit installed:

- ghostrecon - fake network scanner: shows a plausible list of open ports and services on the target
- sqlhammer - fake web exploitation tool: imitates SQL injection and database discovery
- keyhydra - fake password auditor: imitates SSH brute force with a wordlist
- shellforge - fake exploitation framework: imitates a root session and a file download
- blackout - fake trace cleaner: imitates log shredding and history wipe
- opstat - fake operation summary: shows the state of the target, access and traces

None of the tools touch a real system. It is a simulation for the viewer.

### Run

Download the repository and open `index.html` in a browser. Or start a local server:

```
python3 -m http.server 8000
```

and open `http://localhost:8000`.

You can publish it on GitHub Pages: Settings -> Pages -> Deploy from a branch -> main -> / (root).

### Usage

After a short fake boot screen you get a shell prompt. Commands:

| Command | Action |
| --- | --- |
| `recon` | run ghostrecon, scan the target |
| `breach` | run the chain sqlhammer -> keyhydra -> shellforge |
| `wipe` | run blackout, erase traces |
| `demo` | full scenario: recon + breach + wipe, hands off |
| `status` | operation summary |
| `help` | list of commands |
| `clear` | clear the screen |
| `exit` | log out and reload the terminal |

Regular shell commands also work: `ls`, `ls -la`, `pwd`, `whoami`, `id`, `hostname`, `uname -a`, `date`, `ip a`, `history`, `cat notes.txt`.

Hotkeys:

- `Ctrl+C` - abort the running command
- `Ctrl+L` - clear the screen
- `Ctrl+U` - erase the current input line
- double click on the title bar - fullscreen
- `sound` button in the title bar - toggle key sounds
- up and down arrows - command history

### How it works

- `index.html` - terminal markup
- `style.css` - styling
- `app.js` - all logic: boot, shell, tool output, sound

No build step, no dependencies, no backend. Pure HTML, CSS and JavaScript.

### Customization

Constants at the top of `app.js`:

- `TARGET_IP` - fake target address, default `10.10.14.23`
- `TARGET_HOST` - fake target name, default `nexus-web01`
- `LOCAL_IP` - fake attacker address, default `10.10.14.5`
- `LOOT_MIB` - fake downloaded file size in mebibytes, default `1228.8`

Output text lives in `cmdRecon`, `cmdBreach` and `cmdWipe`. Edit it to fit your own scenario.

### Important

- The project does not hack anything and cannot cause harm.
- Do not present it as a real attack tool and do not use it to scare people.
- When you show the terminal to someone, remember: the target and all data are fictional.
