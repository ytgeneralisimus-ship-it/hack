# NULLPOINT

Фейковый хакерский тулкит для приколов. Fake hacking toolkit for pranks.

[Русский](#русский) | [English](#english)

## Русский

NULLPOINT - это сборник фейковых хакерских утилит, которые выглядят как настоящие, но ничего не взламывают.

Проект сделан для приколов, розыгрышей, съёмок видео, стримов и демонстраций. Все "сканирования", "взломы", "пароли" и "слитые базы" - это заранее заготовленный текст, случайные числа и анимация. Программа не делает сетевых запросов, не подключается к чужим системам, не проверяет DNS, не читает и не шифрует файлы. Все IP, домены, логины, пароли, уязвимости и хеши в выводе выдуманы. Команда `web` тоже не обращается к сети: она берёт данные только из встроенного каталога известных сайтов, а для остальных доменов пишет, что хост не найден.

### Что внутри

Один набор из семи фейковых утилит с реалистичными названиями, команда смены цели и фейковая установка зависимостей. Он работает в двух видах: как веб-терминал в стиле Kali Linux и как обычная консольная программа для Termux и ПК.

- ghostrecon - "сканер сети": выводит результат в формате nmap (таблица портов с версиями сервисов, MAC-адрес, traceroute через 4 страны, proxychains и интерфейсы tun0/wg0)
- sqlhammer - "эксплуатация веб-приложения": выводит в формате sqlmap таблицы users, sessions и orders с хешами вида `$2y$10$...` и `$argon2id$...`
- keyhydra - "подбор пароля": имитирует перебор SSH-пароля в формате hydra (`[22][ssh] host: ... login: ... password: ...`, `[STATUS] 124.00 tries/min`)
- shellforge - "фреймворк эксплуатации": имитирует msfconsole и Meterpreter: `Started reverse TCP handler on 10.8.0.14:4444`, `Meterpreter session 1 opened (...)`, getsystem, hashdump, download
- blackout - "зачистка следов": имитирует уничтожение логов и очистку истории
- opstat - "сводка операции": показывает состояние цели, доступа, туннеля и следов
- web (алиасы site, hack) - "взлом сайта" по домену: работает с большим каталогом известных сайтов (игровые и киностудии, госсайты разных стран, крупные сервисы, банки, магазины, соцсети), показывает выдуманные DNS, whois, сервер и технологии, "находит" уязвимости или не находит, а если нашёл - сразу "эксплуатирует" и выкладывает "добычу" в `/root/loot`. Набор уязвимостей и исход фиксируются на день: повторный взлом в тот же день даёт то же самое, после 00:00 всё меняется
- install (алиасы apt, apt-get, deps, pkg) - фейковая установка реальных инструментов (nmap, hydra, sqlmap, metasploit-framework, proxychains4, gobuster, ffuf, nuclei и другие) с правдоподобным выводом apt-get. Ничего не скачивается и не ставится
- target - смена цели прямо в терминале, без правки файлов
- настоящие команды инструментов (`nmap`, `sqlmap`, `hydra`, `msfconsole`, `ssh`) с флагами и интерактивными режимами: `msf6 >`, `meterpreter >`, шелл цели и SSH-сессия, а также разведка `whois`, `dig`, `nslookup`, `curl -I`, `ping`, `traceroute`, `nc`, `whatweb`
- `bot.py` - необязательный Telegram-бот для разработчика: `/start` с выбором языка, inline-кнопки, поток «Создать» с инструкцией по библиотеке NULLPOINT и промптом для ИИ, и конструктор выдуманного удалённого суперкомпьютера из реальных GPU и ИИ-чипов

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
| `recon` | запускает ghostrecon, скан текущей цели в формате nmap |
| `breach` | запускает цепочку sqlhammer -> keyhydra -> shellforge (sqlmap, hydra, msfconsole) |
| `nmap [флаги] <цель>` | настоящий синтаксис nmap: `-sV -p 22,80 -Pn -T4 -oN file`; работает любой приватный IP, профиль хоста строится из адреса |
| `sqlmap -u <url>` | `--dbs`, `--dump`, `--batch`, `--level=N`, `--risk=N` |
| `hydra -l admin -P rockyou.txt ssh://<ip>` | перебор SSH в формате hydra |
| `msfconsole [-q] [-x "..."]` | интерактивный `msf6 >` (`search`, `use`, `set`, `show options`, `check`, `exploit`, `sessions`) и `meterpreter >`; `-x` выполняет команды через `;` |
| `ssh [user@]<цель>` | вход на цель после получения доступа, `sudo -i` даёт root |
| `whois`, `dig`, `nslookup`, `curl -I`, `ping -c 4`, `traceroute`, `nc -zv`, `whatweb` | разведка в реальных форматах, данные из каталога и профиля цели |
| `arp -a`, `ip route`, `ss -tunap`, `cat /etc/hosts`, `tail -f /var/log/auth.log` | содержимое оболочки: ARP, маршруты, соединения (включая сессию meterpreter), хосты, живой лог |
| `bot token <TOKEN>` | сохранить токен Telegram-бота, `bot status`, `bot clear`, `bot help` |
| `web <домен>` | фейковый взлом известного сайта, алиасы `site` и `hack` |
| `loot` | показать файлы, "добытые" при последнем взломе сайта |
| `get <файл>` | скачать файл из добычи (пустой exe, фильм, документ .gov) |
| `install [пакеты]` | фейковая установка инструментов через apt-get, алиасы `apt`, `apt-get`, `deps`, `pkg`. Без аргументов ставит набор по умолчанию |
| `wipe` | запускает blackout, зачистка следов |
| `demo` | полный сценарий: recon + breach + wipe без ручного ввода |
| `target [ip] [host]` | показать или сменить цель |
| `status` | сводка операции |
| `help` | список команд |
| `clear` | очистить экран |
| `exit` | выйти (в веб-версии перезагружает терминал) |

В веб-терминале также работают `ls`, `ls -la`, `pwd`, `whoami`, `id`, `hostname`, `uname -a`, `date`, `ip a`, `ip route`, `route -n`, `arp -a`, `ss -tunap`, `cat /etc/hosts`, `cat notes.txt`, `history`, `tail -f /var/log/auth.log`, `!!`, `!prefix` и автодополнение по Tab. В консольной версии есть `whoami`, `id`, `pwd`, `hostname`, `ls`, `date`, `uname`, `cat /etc/hosts`, `arp -a`, `ip route`, `ss -tunap`, `history`, `!!`, `!prefix`, `tail -f /var/log/auth.log` и Tab-дополнение через readline.

#### Правдоподобные детали

- Вывод инструментов стилизован под настоящие: таблица портов nmap (`22/tcp open ssh OpenSSH 8.9p1`, `443/tcp open ssl/http nginx 1.18.0`, `Host is up (0.042s latency)`), ASCII-таблица sqlmap с хешами bcrypt и argon2id, строки hydra (`[STATUS] 124.00 tries/min`), msfconsole (`Started reverse TCP handler`, `Meterpreter session 1 opened`). Текст внутри этих выводов только на английском.
- Шум и ошибки: `[!] connection to ... timed out, retrying in 2s`, `Warning: rate limit detected`, проверки `CVE-2021-44228` и `CVE-2023-44487`. Все они выдуманы.
- Сетевая легенда: `tun0 10.8.0.14`, `wg0 10.66.0.14`, proxychains с цепочкой из 4 хопов (Нидерланды, Германия, Франция, Швеция), MAC-адреса с префиксами VMware, Cisco, Intel, Dell и HP. Цель живёт в приватном диапазоне `10.10.14.x`, атакующий - `10.10.14.5`.
- Тайминги: задержки от 0.02 до 3 секунд, рваный вывод, прогресс-бар скана и загрузки залипает на 98% и потом резко идёт до 100%, таймстампы с миллисекундами `[15:08:12.441]`.
- Ввод: команды печатаются с случайной скоростью, иногда с опечаткой и исправлением через backspace (`nmpa` -> `nmap`).
- Интерфейс веб-версии: верхняя панель в стиле tmux (`CPU`, `RAM`, `NET`, `VPN`, `TARGET`, `PROXY`, мигающий `REC` и часы), цветовые уровни (серый лог, зелёный `[+]`, жёлтый `[!]`, красный `[-]`, синий `[*]`), боковая панель со списком найденных узлов и живым графиком трафика. На узком экране боковая панель скрывается.
- Повторный взлом: уязвимости и исход `web` для домена считаются по домену и дате. В течение дня `web rockstargames.com` повторяет тот же набор уязвимостей, после 00:00 он меняется. В веб-версии и консоли наборы могут отличаться.
- Цель влияет на скан: профиль хоста строится из IP (дистрибутив Linux, SSH-баннер, набор открытых портов), поэтому `target 10.10.14.77` даёт другой скан. Для IP вне приватных диапазонов nmap пишет `Host seems down`, а с `-Pn` - все порты `filtered`. Адрес по умолчанию `10.10.14.23` сохраняет прежний набор 22, 25, 80, 443, 3306, 8080.
- Интерактивные сессии: `msf6 >` (`search`, `use`, `set`, `show options`, `check`, `exploit`, `sessions`, `sessions -i 1`), `meterpreter >` (`sysinfo`, `getuid`, `getsystem`, `ls`, `ps`, `hashdump`, `screenshot`, `download`, `shell`, `background`, `exit`), шелл жертвы и `ssh admin@<цель>` с `sudo -i`.
- Связность: `status` берёт сервисы из последнего скана, показывает сессию, доступ, добычу и число скачанных файлов. Адреса и данные в `curl`, `dig`, `ping`, `nc` берутся из того же профиля, что и в `web`.
- Оболочка: `cat /etc/hosts`, `arp -a`, `ip route`, `ss -tunap` с активным соединением, `tail -f /var/log/auth.log` с потоком строк sshd и sudo, `!!` и `!prefix`, автодополнение по Tab (команды, домены, пакеты).
- `web` дополнительно показывает TXT-записи SPF и DMARC, заголовки ответа (`set-cookie`, HSTS, `x-frame-options`) и TLS-сертификат (`issuer`, `notBefore`, `TLSv1.3`).
- Состояние веб-терминала хранится в браузере (`localStorage`): цель, история, узлы, добыча, доступ и последний скан переживают перезагрузку страницы. `exit` очищает сессию.
- Звук: короткие сигналы на успех, ошибку и предупреждение, помимо звука клавиш. В `demo` между этапами пауза 2-4 секунды.

#### Фейковая установка: install

```
install
install nmap hydra sqlmap
apt install metasploit-framework
apt-get install nmap badpkg
```

Команда печатает правдоподобный вывод `apt-get`: `Reading package lists`, `Get:1 http://kali.download/...`, `Unpacking`, `Setting up`, триггеры. Неизвестный пакет даёт настоящую ошибку `E: Unable to locate package badpkg`. В конце всегда строка `note: this is a simulation, no packages were installed`.

Поддерживаемые имена: `nmap`, `hydra`, `sqlmap`, `metasploit-framework`, `proxychains4`, `tor`, `gobuster`, `nikto`, `ffuf`, `whatweb`, `john`, `hashcat`, `masscan`, `tcpdump`, `traceroute`, `netcat-traditional`, `dnsutils`, `nuclei`, `exploitdb`, `seclists`, `wireshark-common`, `curl`, `git`, `python3-pip`. Без аргументов ставится набор из 12 основных инструментов. Никакие пакеты на самом деле не скачиваются и не устанавливаются.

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
web rockstargames.com
web warnerbros.com
web whitehouse.gov
web https://www.irs.gov/
web example.com
```

Команда работает только с сайтами из встроенного каталога. В нём больше 1400 адресов:

- игровые студии и издатели: Rockstar Games, Valve, EA, Ubisoft, Square Enix, Capcom, SEGA, Konami, Bandai Namco, 2K, Take-Two, Larian, Nintendo, PlayStation, Xbox, Steam, Epic Games, Riot Games, Blizzard, Bethesda, CD PROJEKT RED, HoYoverse, Roblox, Wargaming, GSC Game World, Naughty Dog, Remedy, IO Interactive, Paradox, FromSoftware, ATLUS, Kojima Productions, PlatinumGames, Cygames, NEXON, NCSOFT, Smilegate, Garena, Techland, 11 bit studios, People Can Fly, Team17, THQ Nordic, Deep Silver, Focus Entertainment, 505 Games, Gearbox, Bungie, Respawn, Facepunch, Digital Extremes, Supergiant, Klei, Game Freak, Lilith Games, Bohemia Interactive, Lesta Games, My.Games и другие;
- киностудии и стриминги: Warner Bros., Universal, Sony Pictures, Disney, 20th Century Studios, Paramount, Lionsgate, MGM, A24, Miramax, StudioCanal, Pathe, Gaumont, Mosfilm, Lenfilm, Soyuzmultfilm, Studio Ghibli, TOHO, Toei, Yash Raj Films, T-Series, HBO, Hulu, Netflix, Prime Video, Pixar, DreamWorks, Crunchyroll, Legendary, Amblin, Searchlight, Focus Features, NEON, MUBI, GKIDS, Criterion, Peacock, Paramount+, DAZN, Sky, Canal+, TF1, ARTE, ZEE5, SonyLIV, JioCinema, iQIYI, Bilibili, WeTV, Viki, Viu, Globo, Telemundo, RTVE, ITV, Channel 4, BBC, ZDF, ARD, RTL, NRK, CBC, CTV, ABC Australia, KADOKAWA, Shochiku, CJ ENM, Showbox, Alibaba Pictures, Constantin Film, Studio Babelsberg, TRT, ATV и другие;
- госсайты: ФБР, ЦРУ, АНБ, NASA, Белый дом, war.gov, Пентагон, IRS, DHS и другие ведомства США; MI5, MI6, GCHQ, Минобороны Великобритании; BND, BKA, Бундесвер; DGSE и правительство Франции; ФСБ, СВР, МВД, Кремль, Правительство России, ЦБ, Роскомнадзор, Госуслуги; Минобороны и МГБ Китая; полиция и Минобороны Японии; NIS и полиция Кореи; RAW, CBI, Минобороны и ISRO Индии; ABIN и Федеральная полиция Бразилии; СБУ, ГУР, Минобороны и НБУ Украины; Моссад, Шин-Бет и ЦАХАЛ; НАТО, Европол, Евроюст, Интерпол, ООН, МАГАТЭ, ОБСЕ, МВФ, Всемирный банк; ведомства Канады, Австралии, Новой Зеландии, Ирландии, Польши, Чехии, Словакии, Венгрии, Румынии, Болгарии, Сербии, Хорватии, Словении, Эстонии, Латвии, Литвы, Молдовы, Греции, Португалии, Испании, Италии, Нидерландов, Бельгии, Швейцарии, Австрии, Швеции, Норвегии, Дании, Финляндии, Турции, Казахстана, Узбекистана, Киргизии, Таджикистана, Туркменистана, Грузии, Армении, Азербайджана, Монголии, Пакистана, Бангладеш, Шри-Ланки, Непала, Индонезии, Малайзии, Таиланда, Филиппин, Вьетнама, ОАЭ, Саудовской Аравии, Катара, Кувейта, Бахрейна, Омана, Иордании, Ливана, Ирака, Ирана, Египта, Марокко, Алжира, Туниса, Нигерии, Кении, Ганы, Эфиопии, Танзании, Уганды, Руанды, Сенегала, Кот-д'Ивуара, Анголы, Мозамбика, Зимбабве, Замбии, Ботсваны, Намибии, ЮАР, Мексики, Гватемалы, Гондураса, Сальвадора, Никарагуа, Коста-Рики, Панамы, Доминиканы, Кубы, Колумбии, Венесуэлы, Эквадора, Перу, Боливии, Парагвая, Уругвая, Чили, Аргентины и других стран;
- крупные сервисы и компании: Google, YouTube, Apple, Microsoft, GitHub, GitLab, OpenAI, Cloudflare, Wikipedia, Yandex, VK, Telegram, WhatsApp, Discord, Reddit, X, Instagram, Facebook, TikTok, LinkedIn, Twitch, Spotify, Snapchat, Pinterest, Baidu, QQ, WeChat, Weibo, Alipay, Taobao, JD.com, Pinduoduo, Alibaba, Xiaomi, Huawei, Lenovo, Samsung, LG, Sony, Panasonic, Mail.ru, OK.ru, Rutube, Dzen, Avito, Kinopoisk, Viber, LINE, Kakao, Naver, Yahoo! Japan, Slack, Zoom, Dropbox, Notion, Figma, Canva, Shopify, Atlassian, Salesforce, Oracle, IBM, SAP, DigitalOcean, Hetzner, OVHcloud, Akamai, Fastly, Datadog, Snowflake, Threads, Bluesky, Mastodon, Truth Social, Tumblr, Quora, Medium, Substack, Patreon, Vimeo, Dailymotion, SoundCloud, Deezer, TIDAL, Pandora, Audible, Goodreads, Duolingo, Coursera, Udemy, Khan Academy, edX, Indeed, Glassdoor, Upwork, Fiverr, HeadHunter, SuperJob, ESPN;
- магазины: Amazon, eBay, AliExpress, Ozon, Wildberries, Walmart, SHEIN, Temu, Nike, IKEA, H&M, Zara, adidas, Lidl, ALDI, Carrefour, Auchan, Tesco, Sainsburys, Asda, M&S, Zalando, OTTO, MediaMarkt, Bol, Coolblue, Albert Heijn, El Corte Ingles, Mercadona, Allegro, OLX, eMAG, Trendyol, Hepsiburada, noon, Jumia, Flipkart, Myntra, Shopee, Lazada, Tokopedia, Rakuten, Mercari, Coupang, Mercado Libre, Americanas, Magazine Luiza, GOG.com, itch.io, Humble Bundle, GameStop, Nexus Mods, CurseForge;
- банки и криптобиржи: Сбербанк, Т-Банк, ВТБ, Альфа-Банк, Газпромбанк, Chase, Bank of America, Citibank, Wells Fargo, HSBC, Barclays, Binance, Coinbase, Kraken, Bybit, OKX, Blockchain.com, MetaMask, Trust Wallet, ING, ABN AMRO, Rabobank, Deutsche Bank, Commerzbank, BNP Paribas, Societe Generale, Credit Agricole, UniCredit, Intesa Sanpaolo, Santander, BBVA, CaixaBank, UBS, Nordea, SEB, Swedbank, DNB, Danske Bank, OP, PKO Bank Polski, mBank, Ceska sporitelna, OTP Bank, Isbank, Ziraat Bankasi, Emirates NBD, HDFC Bank, ICICI Bank, State Bank of India, DBS, Commonwealth Bank, Westpac, RBC, TD, Itau, Bradesco, Nubank, Banorte, Bancolombia, BCP, Standard Bank, FNB, GTBank, Zenith Bank, PayPal, Revolut, Wise, Stripe, Klarna, N26, Monzo, Crypto.com, Gemini, Bitstamp, Bitfinex, KuCoin, Bitpanda, Bitget, Gate, HTX, Robinhood, eToro;
- операторы связи: МегаФон, МТС, Билайн, Ростелеком, Verizon, AT&T, Vodafone, Orange, SFR, Free, Deutsche Telekom, Telekom, Telefonica, Movistar, TIM, Swisscom, T-Mobile, BT, EE, O2, KPN, Telia, Telenor, Elisa, Telenet, Orange Polska, Play, Turkcell, Turk Telekom, stc, Etisalat, Airtel, Jio, Singtel, Telstra, Bell, Rogers, Claro, Vivo, TIM Brasil, KDDI, SoftBank, NTT DOCOMO, SK Telecom, KT, MTN, Safaricom, Globe, Telkomsel, Maxis, Spark;
- поездки, доставка и еда: Booking.com, Airbnb, Expedia, Tripadvisor, Skyscanner, Ryanair, Lufthansa, Air France, KLM, Iberia, Turkish Airlines, Emirates, Qatar Airways, Singapore Airlines, ANA, JAL, Korean Air, Qantas, Air Canada, United, Delta, American Airlines, Southwest, Deutsche Bahn, SNCF Connect, SBB, Trenitalia, Renfe, NS, OEBB, DHL, FedEx, UPS, La Poste, Royal Mail, Correos, Poste Italiane, Japan Post, Australia Post, Canada Post, Correios, Uber, Lyft, Bolt, DoorDash, Deliveroo, Glovo, Swiggy, Zomato, Meituan, DiDi, Grab, Gojek, Careem, inDrive;
- автопроизводители и промышленность: Toyota, Honda, Nissan, Hyundai, Kia, Volkswagen Group, BMW Group, Mercedes-Benz, Porsche, Tesla, Ford, General Motors, Boeing, Airbus, Lockheed Martin, RTX, Northrop Grumman, BAE Systems, Rolls-Royce, SpaceX, Blue Origin, Nokia, Ericsson, Siemens, Bosch, Philips, ASML, TSMC, Arm, Qualcomm;
- демо-домены: `example.com`, `example.org`, `example.net`.

Если ввести домен, которого нет в каталоге, например `dhdhhdhdhdjsow.sks.sex`, терминал пишет, что хост не найден, и ничего не "находит":

```
┌──(root㉿kali)-[~]
└─# web dhdhhdhdhdjsow.sks.sex
[web] analyzing dhdhhdhdhdjsow.sks.sex ...
[*] resolving host ...
curl: (6) Could not resolve host: dhdhhdhdhdjsow.sks.sex
[!] host not found
known hosts: rockstargames.com, warnerbros.com, whitehouse.gov, example.com
```

Если сайт из каталога, происходит вот что:

1. Терминал показывает выдуманные A и AAAA записи, NS, MX и данные whois. Для `.gov` и год регистрации, и регистратор выглядят по-государственному.
2. "Подключается" к сайту: показывает ответ HTTP 200, сервер, технологии, правдоподобный заголовок страницы и найденные пути.
3. Запускает "скан уязвимостей" с прогресс-баром, который залипает на 98% с `rate limit, waiting...`, и печатает проверки CVE и предупреждения.
4. Дальше исход зависит от домена и даты:
   - примерно в 7 случаях из 10 "находит" от 1 до 3 уязвимостей, сразу "эксплуатирует" главную из них, получает "root" и собирает "добычу";
   - в остальных случаях пишет, что эксплуатируемых уязвимостей нет и цель выглядит защищённой;
   - при повторном запуске в тот же день уязвимости и исход те же, после 00:00 меняются.
5. Если "взлом" удался, терминал показывает список файлов в `/root/loot`. Скачать файл можно командой `get <файл>` или кликом по имени файла в веб-версии. Что лежит в "добыче", зависит от сайта:
   - игровые студии: установщики игр вроде `GTA6_PC_Setup.exe`, `Half_Life_3_Setup.exe`, `Baldurs_Gate_4_Setup.exe` или `S_T_A_L_K_E_R_3_Setup.exe`. На деле это пустой файл размером 0 байт;
   - киностудии и стриминги: "фильмы" и сериалы вроде `Dune_Part_Three_2026_1080p.mp4`, `The_Backrooms_2026_1080p.mp4`, `Spirited_Away_4K_Remaster.mp4` или `House_of_the_Dragon_Season_3_4K.mp4`. При скачивании открывается Рикролл;
   - госсайты: "государственные" файлы, набор зависит от страны. США: `area51_inventory_2026.pdf`, `ufo_files_release_2026.zip`, `centcom_strike_log_2026.csv`; Великобритания: `mi6_agent_roster.csv`, `gchq_signal_intercepts_2026.log`, `downing_street_visitor_logs.csv`; Германия: `bnd_agent_database.sql`, `bundestag_visitor_logs.csv`; Франция: `dgse_agent_roster.csv`, `diplomatic_cables_2026.zip`; Россия: `kremlin_visitor_logs.csv`, `fsb_agent_roster.csv`, `gosuslugi_user_dump.sql.gz`; Китай: `pla_officer_database.sql`, `mps_hukou_export.sql.gz`; Япония: `psia_agent_roster.csv`, `jma_tsunami_model_2026.zip`; Корея: `nis_agent_roster.csv`, `blue_house_visitor_logs.csv`; Индия: `raw_agent_roster.csv`, `aadhaar_export.sql.gz`; Бразилия: `pf_investigations_2026.sql`, `abin_agent_roster.csv`; Украина: `sbu_agent_roster.csv`, `gur_operations_2026.pdf`; Израиль: `mossad_agent_roster.csv`, `shin_bet_watchlist_2026.csv`; Канада: `csis_agent_roster.csv`, `rcmp_watchlist_2026.csv`; Австралия: `asio_agent_roster.csv`, `asd_signal_intercepts_2026.log`; Польша: `aw_agent_roster.csv`; Турция: `mit_agent_roster.csv`; Индонезия: `bin_agent_roster.csv`; Нигерия: `dss_agent_roster.csv`; Саудовская Аравия: `gip_agent_roster.csv`; Новая Зеландия: `nzsis_agent_roster.csv`; НАТО, ЕС, ООН и другие международные организации: `nato_defcon_playbook_2027.pdf`, `europol_operations_2026.sql`, `un_peacekeeping_roster.csv`; для остальных стран: `defence_deployment_plan_2027.pdf`, `intelligence_agent_roster.csv`, `national_id_export.sql.gz`. Это маленькие текстовые файлы с шапкой TOP SECRET и выдуманным содержимым;
   - крупные сервисы, магазины, банки и операторы связи: тематические файлы вроде `gmail_user_export.sql.gz`, `repositories_backup.tar.zst`, `users_database.sql.gz`, `orders_database.sql.gz`, `clients_database.sql.gz`, `card_pan_dump.txt`, `subscriber_database.sql.gz` и `call_detail_records_2026.tar.gz`. Это пустые файлы;
   - `example.com`, `example.org`, `example.net`: дампы сайта, тоже пустые файлы.

Скачанные файлы в веб-версии сохраняет браузер. В консольной версии `get` кладёт их в `~/nullpoint-loot/`. Для фильмов консоль печатает ссылку на Рикролл.

Профиль сайта (IP, регистратор, сервер, технологии) для одного домена всегда одинаковый. Результат скана и набор уязвимостей зависят от домена и текущей даты: повторный `web rockstargames.com` в тот же день показывает те же уязвимости и тот же исход, а после 00:00 они обновляются. Схема `http://` или `https://`, `www.` и путь после слэша отбрасываются автоматически. Поддомены известных сайтов тоже работают: `store.steampowered.com` попадёт в каталог как `steampowered.com`. Госсайты из зон `.gov`, `.gov.uk`, `.gov.au`, `.gov.in`, `.gov.ua`, `.gov.pl`, `.gov.br`, `.gov.cn`, `.gov.il`, `.go.jp`, `.go.kr`, `.gouv.fr`, `.gob.es`, `.bund.de`, `.admin.ch`, `.gv.at`, `.gov.ie`, `.gov.pt`, `.gov.gr`, `.gov.cz`, `.gov.ro`, `.go.id`, `.gov.vn`, `.govt.nz`, `.gov.sa`, `.gov.ng`, `.go.ke`, `.gub.uy`, `.mil` и других распознаются, даже если адреса нет в списке: для них выбирается набор файлов по стране. Если ввести ерунду вместо домена, терминал покажет подсказку.

Важно: команда `web` не делает никаких реальных запросов и не проверяет, существуют ли сайты. Весь вывод строится по каталогу и случайным числам. Единственное обращение в интернет - переход по ссылке на Рикролл, и только когда вы сами нажмёте на неё или введёте `get` для фильма.

#### Telegram-бот: bot

`bot.py` - необязательный Telegram-бот для разработчика. Он не нужен для терминала и не запускается сам: без токена ничего не происходит. Бот работает на ПК или Termux, интернет ему нужен только для связи с Telegram.

Запуск:

1. Создайте бота у `@BotFather` и скопируйте токен.
2. Сохраните токен: `nullpoint bot token 123456789:AA...` (консоль) или `bot token 123456789:AA...` (веб-терминал, токен останется в этом браузере). Токен хранится в `~/.nullpoint/bot.json` с правами 600 и нигде не печатается полностью.
3. Запустите: `nullpoint bot run` или `python3 bot.py`. Веб-версия бота не крутит: страница только сохраняет токен, а запускать бота нужно в консоли.

Что умеет бот:

- `/start`: при первом запуске просит выбрать язык inline-кнопками «Русский» или «English», потом показывает приветствие и меню.
- Inline-кнопки: «Создать», «Суперкомпьютер», «Статус», «Язык / Language», «Помощь». Язык сохраняется для каждого пользователя.
- «Создать» (`/create`): присылает два сообщения на выбранном языке - как должна выглядеть новая библиотека NULLPOINT (файлы `app.js` и `nullpoint.py`, сид по цели и дню, форматы вывода, новые каталоги, запреты, чек-лист) и готовый промпт для ИИ в `<pre>` с плейсхолдерами `[TOOL_NAME]`, `[THEME]`, `[REAL_TOOL]`, чтобы сгенерировать новый фейковый инструмент.
- «Суперкомпьютер» (`/rig`): конструктор выдуманного удалённого суперкомпьютера. Категории: потребительские (от GeForce 256, 8800 GTX и GTX 480 до RTX 5090, RTX PRO 6000 Blackwell и DGX Spark), дата-центр (V100, A100, H100, H200, B200, B300, GB300, Rubin VR200, Rubin CPX), AMD и Intel (Radeon HD 5870, RX 580, RX 9070 XT, Instinct MI300X, MI355X, MI455X, Gaudi 3, Arc B580) и ИИ-чипы (Google TPU v7 Ironwood и TPU 8i, AWS Trainium3 и Inferentia2, Cerebras WSE-3 и WSE-3T, SambaNova SN40L и SN50, GroqChip, NVIDIA Groq 3 LPU, Tenstorrent Blackhole, Microsoft Maia 300). Кнопка модели добавляет экземпляр, «Убрать последний» и «Сбросить» правят сборку. Сводка показывает кодовое имя, состав, память, пропускную способность, мощность, цену, производительность и выдуманную строку подключения. Цифры приблизительные, это демо-сборка, а не реальная заявка.
- `/status`, `/lang`, `/help`, `/menu`, текстовые «создать» и «суперкомпьютер».
- `/cancel` и неизвестные команды получают подсказку.

Проверить логику без сети: `python3 bot.py --selftest` (выводит `selftest ok`).

#### Горячие клавиши веб-терминала

- `Ctrl+C` - прервать выполняющуюся команду
- `Ctrl+L` - очистить экран
- `Ctrl+U` - стереть введённую строку
- `Tab` - автодополнение команд, доменов и пакетов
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
- `app.js` - логика веб-терминала: загрузка, оболочка, утилиты, target, web, install, верхняя панель, боковая панель с узлами и графиком трафика, звук, ввод с телефона
- `nullpoint.py` - консольная версия для Termux и ПК
- `bot.py` - необязательный Telegram-бот: выбор языка, меню на inline-кнопках, инструкция и промпт для ИИ, конструктор суперкомпьютера
- `install.sh` - установщик с определением платформы и автоскачиванием
- `README.md` - этот файл

Никаких сборок, зависимостей и бэкенда.

### Что можно поменять

В начале `app.js`:

- `DEFAULT_TARGET_IP` - адрес цели по умолчанию, `10.10.14.23`
- `DEFAULT_TARGET_HOST` - имя цели по умолчанию, `nexus-web01`
- `LOCAL_IP` - адрес атакующего, `10.10.14.5`
- `LOOT_MIB` - размер "выгруженного файла" в мебибайтах, `1228.8`
- `TUN_IP`, `WG_IP` - адреса туннелей, `10.8.0.14` и `10.66.0.14`
- `PROXY_CHAIN` - цепочка прокси-хопов (IP, страна, город, ASN)
- `MAC_VENDORS` - префиксы MAC-адресов и производители
- `APT_PKGS`, `APT_DEFAULT` - список пакетов для фейкового `install` и набор по умолчанию
- `HOST_DISTROS`, `HOST_SVC_POOL` - профили хостов для скана: дистрибутивы и сервисы

В начале `nullpoint.py`:

- `DEFAULT_TARGET_IP`, `DEFAULT_TARGET_HOST`, `LOCAL_IP`, `LOOT_MIB` - то же самое для консольной версии
- `TUN_IP`, `WG_IP`, `PROXY_CHAIN`, `MAC_VENDORS`, `APT_PKGS`, `APT_DEFAULT` - те же константы

В `bot.py`:

- `GPU_CATALOG` - каталог моделей для сборки суперкомпьютера (названия, память, пропускная способность, мощность, цена, производительность)
- `SPEC_RU`, `SPEC_EN`, `PROMPT_RU`, `PROMPT_EN` - инструкция по библиотеке и промпт для ИИ на двух языках

Цель также меняется во время работы командой `target`. Тексты вывода лежат в `cmdRecon`, `cmdBreach`, `cmdWipe`, `cmdWeb` и `cmdInstall` в `app.js` и в `cmd_recon`, `cmd_breach`, `cmd_wipe`, `cmd_web` и `cmd_install` в `nullpoint.py`. Каталог сайтов для `web` и файлы добычи лежат в `SITE_CATALOG`, `GOV_BRANDS`, `GOV_ZONES` и `GOV_FILES` в `app.js` и в `nullpoint.py`, ссылка на Рикролл - в `RICKROLL`. Списки уязвимостей находятся в `highPool` и `extraPool` в `app.js` и в `high_pool` и `extra_pool` в `nullpoint.py`. Какой набор уязвимостей выпадет, решает `mulberry32(hashStr('scan:' + domain + ':' + dayKey()))` в `app.js` и `random.Random(hash_str('scan:' + domain + ':' + day_key()))` в `nullpoint.py`; если заменить `dayKey()` на константу, набор перестанет меняться по дням. В `install.sh` можно поменять `REPO` на свой репозиторий.

### Важно

- Проект ничего не взламывает и не может навредить.
- Вывод nmap, sqlmap, hydra, msfconsole и apt-get - это стилизация. Реальные инструменты не запускаются, пакеты не устанавливаются, хеши и пароли сгенерированы.
- Команда `web` не отправляет запросов в интернет, даже если указан реальный сайт. Ссылка на Рикролл открывается только по вашему клику или после команды `get` для фильма.
- `bot.py` выходит в интернет (в Telegram) только когда вы сами запустили его со своим токеном. Веб-терминал в сеть не ходит и токен никуда не отправляет.
- «Суперкомпьютер» в боте - выдуманная сборка: названия моделей реальные, а цены, мощность, производительность и строка подключения - демо-оценки.
- Не выдавайте проект за настоящее средство атаки и не используйте, чтобы пугать людей.
- Если показываете терминал другим, помните: цель, сайты и все данные придуманы.

## English

NULLPOINT is a collection of fake hacking utilities that look real but do not hack anything.

The project is made for pranks, jokes, videos, streams and demos. Every scan, breach, password, vulnerability and leaked database is pre-written text, random numbers and animation. The program makes no network requests, does not connect to other systems, does not resolve DNS and does not read or encrypt files. All IPs, domains, logins, passwords, vulnerabilities and hashes in the output are fictional. The `web` command also makes no network calls: it takes data only from the built-in catalog of known sites, and for other domains it says the host was not found.

### What is inside

One set of seven fake utilities with realistic names, a target command and a fake dependency installer. It works in two forms: as a web terminal that looks like Kali Linux and as a plain console program for Termux and PC.

- ghostrecon - fake network scanner: prints nmap-style output (port table with service versions, MAC address, traceroute across 4 countries, proxychains and tun0/wg0 interfaces)
- sqlhammer - fake web exploitation tool: prints sqlmap-style tables users, sessions and orders with `$2y$10$...` and `$argon2id$...` hashes
- keyhydra - fake password auditor: imitates SSH brute force in hydra format (`[22][ssh] host: ... login: ... password: ...`, `[STATUS] 124.00 tries/min`)
- shellforge - fake exploitation framework: imitates msfconsole and Meterpreter: `Started reverse TCP handler on 10.8.0.14:4444`, `Meterpreter session 1 opened (...)`, getsystem, hashdump, download
- blackout - fake trace cleaner: imitates log shredding and history wipe
- opstat - fake operation summary: shows the state of the target, access, tunnel and traces
- web (aliases site, hack) - fake website hack by domain: works with a large catalog of known sites (game and movie studios, government sites of many countries, big services, banks, shops, social networks), shows fictional DNS, whois, server and tech, "finds" vulnerabilities or finds nothing, and if it finds something it immediately "exploits" it and lists the "loot" in `/root/loot`. The vulnerability set and outcome are fixed per day: a repeat hack on the same day gives the same result, and after 00:00 it rotates
- install (aliases apt, apt-get, deps, pkg) - fake install of real tools (nmap, hydra, sqlmap, metasploit-framework, proxychains4, gobuster, ffuf, nuclei and more) with plausible apt-get output. Nothing is downloaded or installed
- target - change the target right in the terminal, no file edits needed
- real tool commands (`nmap`, `sqlmap`, `hydra`, `msfconsole`, `ssh`) with flags and interactive modes: `msf6 >`, `meterpreter >`, a victim shell and an SSH session, plus recon commands `whois`, `dig`, `nslookup`, `curl -I`, `ping`, `traceroute`, `nc`, `whatweb`
- `bot.py` - optional Telegram bot for developers: `/start` with language choice, inline buttons, a "Create" flow with NULLPOINT library instructions and an AI prompt, and a builder for a fictional remote supercomputer made of real GPUs and AI chips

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
| `recon` | run ghostrecon, scan the current target in nmap format |
| `breach` | run the chain sqlhammer -> keyhydra -> shellforge (sqlmap, hydra, msfconsole) |
| `nmap [flags] <target>` | real nmap syntax: `-sV -p 22,80 -Pn -T4 -oN file`; any private IP works, the host profile is derived from the address |
| `sqlmap -u <url>` | `--dbs`, `--dump`, `--batch`, `--level=N`, `--risk=N` |
| `hydra -l admin -P rockyou.txt ssh://<ip>` | SSH brute force in hydra format |
| `msfconsole [-q] [-x "..."]` | interactive `msf6 >` (`search`, `use`, `set`, `show options`, `check`, `exploit`, `sessions`) and `meterpreter >`; `-x` runs commands separated by `;` |
| `ssh [user@]<target>` | log in to the target after access is gained, `sudo -i` gives root |
| `whois`, `dig`, `nslookup`, `curl -I`, `ping -c 4`, `traceroute`, `nc -zv`, `whatweb` | recon in real formats, data from the catalog and the target profile |
| `arp -a`, `ip route`, `ss -tunap`, `cat /etc/hosts`, `tail -f /var/log/auth.log` | shell details: ARP, routes, connections (including the meterpreter session), hosts, live log |
| `bot token <TOKEN>` | save a Telegram bot token, `bot status`, `bot clear`, `bot help` |
| `web <domain>` | fake hack of a known website, aliases `site` and `hack` |
| `loot` | list files from the last website hack |
| `get <file>` | download a loot file (empty exe, movie, .gov document) |
| `install [packages]` | fake tool install via apt-get, aliases `apt`, `apt-get`, `deps`, `pkg`. With no arguments installs the default set |
| `wipe` | run blackout, erase traces |
| `demo` | full scenario: recon + breach + wipe, hands off |
| `target [ip] [host]` | show or change the target |
| `status` | operation summary |
| `help` | list of commands |
| `clear` | clear the screen |
| `exit` | log out (reloads the terminal in the web version) |

The web terminal also supports `ls`, `ls -la`, `pwd`, `whoami`, `id`, `hostname`, `uname -a`, `date`, `ip a`, `ip route`, `route -n`, `arp -a`, `ss -tunap`, `cat /etc/hosts`, `cat notes.txt`, `history`, `tail -f /var/log/auth.log`, `!!`, `!prefix` and Tab completion. The console version supports `whoami`, `id`, `pwd`, `hostname`, `ls`, `date`, `uname`, `cat /etc/hosts`, `arp -a`, `ip route`, `ss -tunap`, `history`, `!!`, `!prefix`, `tail -f /var/log/auth.log` and Tab completion through readline.

#### Realistic details

- Tool output is styled after the real tools: nmap port table (`22/tcp open ssh OpenSSH 8.9p1`, `443/tcp open ssl/http nginx 1.18.0`, `Host is up (0.042s latency)`), sqlmap ASCII tables with bcrypt and argon2id hashes, hydra lines (`[STATUS] 124.00 tries/min`), msfconsole (`Started reverse TCP handler`, `Meterpreter session 1 opened`). Text inside these outputs is English only.
- Noise and errors: `[!] connection to ... timed out, retrying in 2s`, `Warning: rate limit detected`, probes for `CVE-2021-44228` and `CVE-2023-44487`. All of them are fictional.
- Network legend: `tun0 10.8.0.14`, `wg0 10.66.0.14`, proxychains with a 4-hop chain (Netherlands, Germany, France, Sweden), MAC addresses with VMware, Cisco, Intel, Dell and HP prefixes. The target lives in a private `10.10.14.x` range, the attacker is `10.10.14.5`.
- Timings: delays from 0.02 to 3 seconds, bursty output, scan and download progress bars stall at 98% and then jump to 100%, timestamps with milliseconds `[15:08:12.441]`.
- Input: commands are typed at random speed, sometimes with a typo fixed by backspace (`nmpa` -> `nmap`).
- Web interface: a tmux-style top bar (`CPU`, `RAM`, `NET`, `VPN`, `TARGET`, `PROXY`, blinking `REC` and a clock), semantic colors (grey log, green `[+]`, yellow `[!]`, red `[-]`, blue `[*]`), a side panel with discovered nodes and a live traffic graph. On narrow screens the side panel hides.
- Repeat hack: `web` vulnerability set and outcome are derived from the domain and the date. During one day `web rockstargames.com` repeats the same vulnerabilities, and after 00:00 they rotate. The web version and the console version may show different sets.
- The target changes the scan: the host profile is derived from the IP (Linux distro, SSH banner, open port set), so `target 10.10.14.77` gives a different scan. For IPs outside private ranges nmap prints `Host seems down`, and with `-Pn` all ports are `filtered`. The default address `10.10.14.23` keeps the old set 22, 25, 80, 443, 3306, 8080.
- Interactive sessions: `msf6 >` (`search`, `use`, `set`, `show options`, `check`, `exploit`, `sessions`, `sessions -i 1`), `meterpreter >` (`sysinfo`, `getuid`, `getsystem`, `ls`, `ps`, `hashdump`, `screenshot`, `download`, `shell`, `background`, `exit`), a victim shell and `ssh admin@<target>` with `sudo -i`.
- Connected state: `status` takes services from the last scan and shows the session, access, loot and the number of downloaded files. Addresses and data in `curl`, `dig`, `ping`, `nc` come from the same profile as in `web`.
- Shell: `cat /etc/hosts`, `arp -a`, `ip route`, `ss -tunap` with the active connection, `tail -f /var/log/auth.log` with a stream of sshd and sudo lines, `!!` and `!prefix`, Tab completion (commands, domains, packages).
- `web` also shows SPF and DMARC TXT records, response headers (`set-cookie`, HSTS, `x-frame-options`) and the TLS certificate (`issuer`, `notBefore`, `TLSv1.3`).
- Web terminal state is kept in the browser (`localStorage`): target, history, nodes, loot, access and the last scan survive a page reload. `exit` clears the session.
- Sound: short cues on success, error and warning, in addition to key clicks. In `demo` there is a 2-4 second pause between stages.

#### Fake install: install

```
install
install nmap hydra sqlmap
apt install metasploit-framework
apt-get install nmap badpkg
```

The command prints plausible `apt-get` output: `Reading package lists`, `Get:1 http://kali.download/...`, `Unpacking`, `Setting up`, triggers. An unknown package gives a real-looking error `E: Unable to locate package badpkg`. The last line is always `note: this is a simulation, no packages were installed`.

Supported names: `nmap`, `hydra`, `sqlmap`, `metasploit-framework`, `proxychains4`, `tor`, `gobuster`, `nikto`, `ffuf`, `whatweb`, `john`, `hashcat`, `masscan`, `tcpdump`, `traceroute`, `netcat-traditional`, `dnsutils`, `nuclei`, `exploitdb`, `seclists`, `wireshark-common`, `curl`, `git`, `python3-pip`. With no arguments it installs a default set of 12 core tools. No packages are actually downloaded or installed.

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
web rockstargames.com
web warnerbros.com
web whitehouse.gov
web https://www.irs.gov/
web example.com
```

The command works only with sites from the built-in catalog. It holds more than 1400 addresses:

- game studios and publishers: Rockstar Games, Valve, EA, Ubisoft, Square Enix, Capcom, SEGA, Konami, Bandai Namco, 2K, Take-Two, Larian, Nintendo, PlayStation, Xbox, Steam, Epic Games, Riot Games, Blizzard, Bethesda, CD PROJEKT RED, HoYoverse, Roblox, Wargaming, GSC Game World, Naughty Dog, Remedy, IO Interactive, Paradox, FromSoftware, ATLUS, Kojima Productions, PlatinumGames, Cygames, NEXON, NCSOFT, Smilegate, Garena, Techland, 11 bit studios, People Can Fly, Team17, THQ Nordic, Deep Silver, Focus Entertainment, 505 Games, Gearbox, Bungie, Respawn, Facepunch, Digital Extremes, Supergiant, Klei, Game Freak, Lilith Games, Bohemia Interactive, Lesta Games, My.Games and more;
- movie studios and streaming services: Warner Bros., Universal, Sony Pictures, Disney, 20th Century Studios, Paramount, Lionsgate, MGM, A24, Miramax, StudioCanal, Pathe, Gaumont, Mosfilm, Lenfilm, Soyuzmultfilm, Studio Ghibli, TOHO, Toei, Yash Raj Films, T-Series, HBO, Hulu, Netflix, Prime Video, Pixar, DreamWorks, Crunchyroll, Legendary, Amblin, Searchlight, Focus Features, NEON, MUBI, GKIDS, Criterion, Peacock, Paramount+, DAZN, Sky, Canal+, TF1, ARTE, ZEE5, SonyLIV, JioCinema, iQIYI, Bilibili, WeTV, Viki, Viu, Globo, Telemundo, RTVE, ITV, Channel 4, BBC, ZDF, ARD, RTL, NRK, CBC, CTV, ABC Australia, KADOKAWA, Shochiku, CJ ENM, Showbox, Alibaba Pictures, Constantin Film, Studio Babelsberg, TRT, ATV and more;
- government sites: FBI, CIA, NSA, NASA, the White House, war.gov, the Pentagon, IRS, DHS and other US agencies; MI5, MI6, GCHQ, the UK Ministry of Defence; BND, BKA, the Bundeswehr; DGSE and the French government; FSB, SVR, MVD, the Kremlin, the Russian government, the Central Bank, Roskomnadzor, Gosuslugi; the Chinese Ministry of National Defense and State Security; Japanese police and Ministry of Defense; NIS and Korean police; RAW, CBI, the Indian Ministry of Defence and ISRO; ABIN and the Brazilian Federal Police; SBU, GUR, the Ukrainian Ministry of Defence and National Bank; Mossad, Shin Bet and the IDF; NATO, Europol, Eurojust, INTERPOL, the UN, IAEA, OSCE, IMF, World Bank; agencies of Canada, Australia, New Zealand, Ireland, Poland, Czechia, Slovakia, Hungary, Romania, Bulgaria, Serbia, Croatia, Slovenia, Estonia, Latvia, Lithuania, Moldova, Greece, Portugal, Spain, Italy, the Netherlands, Belgium, Switzerland, Austria, Sweden, Norway, Denmark, Finland, Turkey, Kazakhstan, Uzbekistan, Kyrgyzstan, Tajikistan, Turkmenistan, Georgia, Armenia, Azerbaijan, Mongolia, Pakistan, Bangladesh, Sri Lanka, Nepal, Indonesia, Malaysia, Thailand, the Philippines, Vietnam, the UAE, Saudi Arabia, Qatar, Kuwait, Bahrain, Oman, Jordan, Lebanon, Iraq, Iran, Egypt, Morocco, Algeria, Tunisia, Nigeria, Kenya, Ghana, Ethiopia, Tanzania, Uganda, Rwanda, Senegal, Cote d Ivoire, Angola, Mozambique, Zimbabwe, Zambia, Botswana, Namibia, South Africa, Mexico, Guatemala, Honduras, El Salvador, Nicaragua, Costa Rica, Panama, the Dominican Republic, Cuba, Colombia, Venezuela, Ecuador, Peru, Bolivia, Paraguay, Uruguay, Chile, Argentina and other countries;
- big services and companies: Google, YouTube, Apple, Microsoft, GitHub, GitLab, OpenAI, Cloudflare, Wikipedia, Yandex, VK, Telegram, WhatsApp, Discord, Reddit, X, Instagram, Facebook, TikTok, LinkedIn, Twitch, Spotify, Snapchat, Pinterest, Baidu, QQ, WeChat, Weibo, Alipay, Taobao, JD.com, Pinduoduo, Alibaba, Xiaomi, Huawei, Lenovo, Samsung, LG, Sony, Panasonic, Mail.ru, OK.ru, Rutube, Dzen, Avito, Kinopoisk, Viber, LINE, Kakao, Naver, Yahoo! Japan, Slack, Zoom, Dropbox, Notion, Figma, Canva, Shopify, Atlassian, Salesforce, Oracle, IBM, SAP, DigitalOcean, Hetzner, OVHcloud, Akamai, Fastly, Datadog, Snowflake, Threads, Bluesky, Mastodon, Truth Social, Tumblr, Quora, Medium, Substack, Patreon, Vimeo, Dailymotion, SoundCloud, Deezer, TIDAL, Pandora, Audible, Goodreads, Duolingo, Coursera, Udemy, Khan Academy, edX, Indeed, Glassdoor, Upwork, Fiverr, HeadHunter, SuperJob, ESPN;
- shops: Amazon, eBay, AliExpress, Ozon, Wildberries, Walmart, SHEIN, Temu, Nike, IKEA, H&M, Zara, adidas, Lidl, ALDI, Carrefour, Auchan, Tesco, Sainsburys, Asda, M&S, Zalando, OTTO, MediaMarkt, Bol, Coolblue, Albert Heijn, El Corte Ingles, Mercadona, Allegro, OLX, eMAG, Trendyol, Hepsiburada, noon, Jumia, Flipkart, Myntra, Shopee, Lazada, Tokopedia, Rakuten, Mercari, Coupang, Mercado Libre, Americanas, Magazine Luiza, GOG.com, itch.io, Humble Bundle, GameStop, Nexus Mods, CurseForge;
- banks and crypto exchanges: Sberbank, T-Bank, VTB, Alfa-Bank, Gazprombank, Chase, Bank of America, Citibank, Wells Fargo, HSBC, Barclays, Binance, Coinbase, Kraken, Bybit, OKX, Blockchain.com, MetaMask, Trust Wallet, ING, ABN AMRO, Rabobank, Deutsche Bank, Commerzbank, BNP Paribas, Societe Generale, Credit Agricole, UniCredit, Intesa Sanpaolo, Santander, BBVA, CaixaBank, UBS, Nordea, SEB, Swedbank, DNB, Danske Bank, OP, PKO Bank Polski, mBank, Ceska sporitelna, OTP Bank, Isbank, Ziraat Bankasi, Emirates NBD, HDFC Bank, ICICI Bank, State Bank of India, DBS, Commonwealth Bank, Westpac, RBC, TD, Itau, Bradesco, Nubank, Banorte, Bancolombia, BCP, Standard Bank, FNB, GTBank, Zenith Bank, PayPal, Revolut, Wise, Stripe, Klarna, N26, Monzo, Crypto.com, Gemini, Bitstamp, Bitfinex, KuCoin, Bitpanda, Bitget, Gate, HTX, Robinhood, eToro;
- telecom operators: MegaFon, MTS, Beeline, Rostelecom, Verizon, AT&T, Vodafone, Orange, SFR, Free, Deutsche Telekom, Telekom, Telefonica, Movistar, TIM, Swisscom, T-Mobile, BT, EE, O2, KPN, Telia, Telenor, Elisa, Telenet, Orange Polska, Play, Turkcell, Turk Telekom, stc, Etisalat, Airtel, Jio, Singtel, Telstra, Bell, Rogers, Claro, Vivo, TIM Brasil, KDDI, SoftBank, NTT DOCOMO, SK Telecom, KT, MTN, Safaricom, Globe, Telkomsel, Maxis, Spark;
- travel, delivery and food: Booking.com, Airbnb, Expedia, Tripadvisor, Skyscanner, Ryanair, Lufthansa, Air France, KLM, Iberia, Turkish Airlines, Emirates, Qatar Airways, Singapore Airlines, ANA, JAL, Korean Air, Qantas, Air Canada, United, Delta, American Airlines, Southwest, Deutsche Bahn, SNCF Connect, SBB, Trenitalia, Renfe, NS, OEBB, DHL, FedEx, UPS, La Poste, Royal Mail, Correos, Poste Italiane, Japan Post, Australia Post, Canada Post, Correios, Uber, Lyft, Bolt, DoorDash, Deliveroo, Glovo, Swiggy, Zomato, Meituan, DiDi, Grab, Gojek, Careem, inDrive;
- car makers and industry: Toyota, Honda, Nissan, Hyundai, Kia, Volkswagen Group, BMW Group, Mercedes-Benz, Porsche, Tesla, Ford, General Motors, Boeing, Airbus, Lockheed Martin, RTX, Northrop Grumman, BAE Systems, Rolls-Royce, SpaceX, Blue Origin, Nokia, Ericsson, Siemens, Bosch, Philips, ASML, TSMC, Arm, Qualcomm;
- demo domains: `example.com`, `example.org`, `example.net`.

If you type a domain that is not in the catalog, for example `dhdhhdhdhdjsow.sks.sex`, the terminal says the host was not found and "finds" nothing:

```
┌──(root㉿kali)-[~]
└─# web dhdhhdhdhdjsow.sks.sex
[web] analyzing dhdhhdhdhdjsow.sks.sex ...
[*] resolving host ...
curl: (6) Could not resolve host: dhdhhdhdhdjsow.sks.sex
[!] host not found
known hosts: rockstargames.com, warnerbros.com, whitehouse.gov, example.com
```

For a site from the catalog this happens:

1. The terminal shows fictional A and AAAA records, NS, MX and whois data. For `.gov` the registration year and registrar look government-like too.
2. It "connects" to the site: shows an HTTP 200 response, server, technologies, a plausible page title and discovered paths.
3. It runs a "vulnerability scan" with a progress bar that stalls at 98% with `rate limit, waiting...`, and prints CVE probes and warnings.
4. The outcome depends on the domain and the date:
   - in about 7 runs out of 10 it "finds" 1 to 3 vulnerabilities, immediately "exploits" the main one, gets "root" and collects the "loot";
   - otherwise it reports no exploitable vulnerabilities and says the target looks hardened;
   - a repeat run on the same day gives the same vulnerabilities and outcome, after 00:00 they rotate.
5. If the "hack" succeeds, the terminal lists files in `/root/loot`. Download a file with `get <file>` or by clicking its name in the web version. The loot depends on the site:
   - game studios: game installers like `GTA6_PC_Setup.exe`, `Half_Life_3_Setup.exe`, `Baldurs_Gate_4_Setup.exe` or `S_T_A_L_K_E_R_3_Setup.exe`. In fact it is an empty file of 0 bytes;
   - movie studios and streaming services: "movies" and series like `Dune_Part_Three_2026_1080p.mp4`, `The_Backrooms_2026_1080p.mp4`, `Spirited_Away_4K_Remaster.mp4` or `House_of_the_Dragon_Season_3_4K.mp4`. Downloading one opens a Rickroll;
   - government sites: "government" files, and the set depends on the country. USA: `area51_inventory_2026.pdf`, `ufo_files_release_2026.zip`, `centcom_strike_log_2026.csv`; UK: `mi6_agent_roster.csv`, `gchq_signal_intercepts_2026.log`, `downing_street_visitor_logs.csv`; Germany: `bnd_agent_database.sql`, `bundestag_visitor_logs.csv`; France: `dgse_agent_roster.csv`, `diplomatic_cables_2026.zip`; Russia: `kremlin_visitor_logs.csv`, `fsb_agent_roster.csv`, `gosuslugi_user_dump.sql.gz`; China: `pla_officer_database.sql`, `mps_hukou_export.sql.gz`; Japan: `psia_agent_roster.csv`, `jma_tsunami_model_2026.zip`; Korea: `nis_agent_roster.csv`, `blue_house_visitor_logs.csv`; India: `raw_agent_roster.csv`, `aadhaar_export.sql.gz`; Brazil: `pf_investigations_2026.sql`, `abin_agent_roster.csv`; Ukraine: `sbu_agent_roster.csv`, `gur_operations_2026.pdf`; Israel: `mossad_agent_roster.csv`, `shin_bet_watchlist_2026.csv`; Canada: `csis_agent_roster.csv`, `rcmp_watchlist_2026.csv`; Australia: `asio_agent_roster.csv`, `asd_signal_intercepts_2026.log`; Poland: `aw_agent_roster.csv`; Turkey: `mit_agent_roster.csv`; Indonesia: `bin_agent_roster.csv`; Nigeria: `dss_agent_roster.csv`; Saudi Arabia: `gip_agent_roster.csv`; New Zealand: `nzsis_agent_roster.csv`; NATO, EU, UN and other international bodies: `nato_defcon_playbook_2027.pdf`, `europol_operations_2026.sql`, `un_peacekeeping_roster.csv`; other countries: `defence_deployment_plan_2027.pdf`, `intelligence_agent_roster.csv`, `national_id_export.sql.gz`. They are small text files with a TOP SECRET header and fictional content;
   - big services, shops, banks and telecom operators: themed files like `gmail_user_export.sql.gz`, `repositories_backup.tar.zst`, `users_database.sql.gz`, `orders_database.sql.gz`, `clients_database.sql.gz`, `card_pan_dump.txt`, `subscriber_database.sql.gz` and `call_detail_records_2026.tar.gz`. These are empty files;
   - `example.com`, `example.org`, `example.net`: site dumps, also empty files.

In the web version the browser saves downloaded files. In the console version `get` writes them to `~/nullpoint-loot/`. For movies the console prints a Rickroll link.

The site profile (IP, registrar, server, tech) is always the same for one domain. The scan result and vulnerability set depend on the domain and the current date: `web rockstargames.com` again on the same day shows the same vulnerabilities and the same outcome, and after 00:00 they update. The `http://` or `https://` scheme, `www.` and the path after a slash are stripped automatically. Subdomains of known sites work too: `store.steampowered.com` is matched as `steampowered.com`. Government sites in the zones `.gov`, `.gov.uk`, `.gov.au`, `.gov.in`, `.gov.ua`, `.gov.pl`, `.gov.br`, `.gov.cn`, `.gov.il`, `.go.jp`, `.go.kr`, `.gouv.fr`, `.gob.es`, `.bund.de`, `.admin.ch`, `.gv.at`, `.gov.ie`, `.gov.pt`, `.gov.gr`, `.gov.cz`, `.gov.ro`, `.go.id`, `.gov.vn`, `.govt.nz`, `.gov.sa`, `.gov.ng`, `.go.ke`, `.gub.uy`, `.mil` and others are recognized even if the address is not in the list: they get the file set for their country. Bad input prints a usage hint.

Important: the `web` command makes no real requests and does not check whether sites exist. All output comes from the catalog and random numbers. The only internet link is the Rickroll, and it opens only when you click it or run `get` for a movie.

#### Telegram bot: bot

`bot.py` is an optional Telegram bot for developers. The terminal does not need it and it never starts by itself: without a token nothing happens. The bot runs on a PC or in Termux and needs internet only to talk to Telegram.

Start:

1. Create a bot with `@BotFather` and copy the token.
2. Save the token: `nullpoint bot token 123456789:AA...` (console) or `bot token 123456789:AA...` (web terminal, the token stays in this browser). The token is stored in `~/.nullpoint/bot.json` with mode 600 and is never printed in full.
3. Start it: `nullpoint bot run` or `python3 bot.py`. The web page does not keep the bot running: it only saves the token, and the bot must be started in the console.

What the bot does:

- `/start`: on first run it asks for a language with inline buttons "Русский" or "English", then shows a greeting and the menu.
- Inline buttons: "Create", "Supercomputer", "Status", "Language", "Help". The language is saved per user.
- "Create" (`/create`): sends two messages in the chosen language - how a new NULLPOINT library should look (`app.js` and `nullpoint.py`, seed by target and day, output formats, new catalogs, rules, checklist) and a ready AI prompt in `<pre>` with `[TOOL_NAME]`, `[THEME]`, `[REAL_TOOL]` placeholders to generate a new fake tool.
- "Supercomputer" (`/rig`): a builder for a fictional remote supercomputer. Categories: consumer (GeForce 256, 8800 GTX and GTX 480 through RTX 5090, RTX PRO 6000 Blackwell and DGX Spark), datacenter (V100, A100, H100, H200, B200, B300, GB300, Rubin VR200, Rubin CPX), AMD and Intel (Radeon HD 5870, RX 580, RX 9070 XT, Instinct MI300X, MI355X, MI455X, Gaudi 3, Arc B580) and AI chips (Google TPU v7 Ironwood and TPU 8i, AWS Trainium3 and Inferentia2, Cerebras WSE-3 and WSE-3T, SambaNova SN40L and SN50, GroqChip, NVIDIA Groq 3 LPU, Tenstorrent Blackhole, Microsoft Maia 300). A model button adds one unit, "Remove last" and "Reset" edit the build. The summary shows a code name, parts list, memory, bandwidth, power, price, performance and a fictional connection string. The numbers are approximate and the build is a demo, not a real quote.
- `/status`, `/lang`, `/help`, `/menu`, and the plain words "create" and "supercomputer".
- `/cancel` and unknown commands get a hint.

Check the logic offline: `python3 bot.py --selftest` (prints `selftest ok`).

#### Web terminal hotkeys

- `Ctrl+C` - abort the running command
- `Ctrl+L` - clear the screen
- `Ctrl+U` - erase the current input line
- `Tab` - complete commands, domains and packages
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
- `app.js` - web terminal logic: boot, shell, tools, target, web, install, top bar, side panel with nodes and traffic graph, sound, phone input
- `nullpoint.py` - console version for Termux and PC
- `bot.py` - optional Telegram bot: language choice, inline menu, library instructions and AI prompt, supercomputer builder
- `install.sh` - installer with platform detection and auto download
- `README.md` - this file

No build step, no dependencies, no backend.

### Customization

At the top of `app.js`:

- `DEFAULT_TARGET_IP` - default target address, `10.10.14.23`
- `DEFAULT_TARGET_HOST` - default target name, `nexus-web01`
- `LOCAL_IP` - attacker address, `10.10.14.5`
- `LOOT_MIB` - fake downloaded file size in mebibytes, `1228.8`
- `TUN_IP`, `WG_IP` - tunnel addresses, `10.8.0.14` and `10.66.0.14`
- `PROXY_CHAIN` - proxy hop chain (IP, country, city, ASN)
- `MAC_VENDORS` - MAC prefixes and vendors
- `APT_PKGS`, `APT_DEFAULT` - package list for the fake `install` and the default set
- `HOST_DISTROS`, `HOST_SVC_POOL` - host profiles for scans: distros and services

At the top of `nullpoint.py`:

- `DEFAULT_TARGET_IP`, `DEFAULT_TARGET_HOST`, `LOCAL_IP`, `LOOT_MIB` - the same for the console version
- `TUN_IP`, `WG_IP`, `PROXY_CHAIN`, `MAC_VENDORS`, `APT_PKGS`, `APT_DEFAULT` - the same constants

In `bot.py`:

- `GPU_CATALOG` - model catalog for the supercomputer builder (names, memory, bandwidth, power, price, performance)
- `SPEC_RU`, `SPEC_EN`, `PROMPT_RU`, `PROMPT_EN` - library instructions and the AI prompt in two languages

The target also changes at runtime with the `target` command. Output text lives in `cmdRecon`, `cmdBreach`, `cmdWipe`, `cmdWeb` and `cmdInstall` in `app.js` and in `cmd_recon`, `cmd_breach`, `cmd_wipe`, `cmd_web` and `cmd_install` in `nullpoint.py`. The site catalog for `web` and the loot files are `SITE_CATALOG`, `GOV_BRANDS`, `GOV_ZONES` and `GOV_FILES` in `app.js` and `nullpoint.py`, and the Rickroll link is `RICKROLL`. The vulnerability lists are `highPool` and `extraPool` in `app.js` and `high_pool` and `extra_pool` in `nullpoint.py`. Which set of vulnerabilities appears is decided by `mulberry32(hashStr('scan:' + domain + ':' + dayKey()))` in `app.js` and `random.Random(hash_str('scan:' + domain + ':' + day_key()))` in `nullpoint.py`; replace `dayKey()` with a constant to stop the daily rotation. In `install.sh` you can change `REPO` to your own repository.

### Important

- The project does not hack anything and cannot cause harm.
- The nmap, sqlmap, hydra, msfconsole and apt-get output is styling only. Real tools are not run, packages are not installed, hashes and passwords are generated.
- The `web` command sends no requests to the internet, even if you type a real website. The Rickroll link opens only when you click it or run `get` for a movie.
- `bot.py` goes online (to Telegram) only when you start it yourself with your own token. The web terminal makes no network requests and does not send the token anywhere.
- The bot's "Supercomputer" is a fictional build: model names are real, but prices, power, performance and the connection string are demo estimates.
- Do not present the project as a real attack tool and do not use it to scare people.
- When you show the terminal to someone, remember: the target, the websites and all data are fictional.
