#!/usr/bin/env python3
import os
import sys
import time
import random
import re
import shutil
import zlib

if os.name == 'nt':
    os.system('')

DEFAULT_TARGET_IP = '10.10.14.23'
DEFAULT_TARGET_HOST = 'nexus-web01'
LOCAL_IP = '10.10.14.5'
LOOT_MIB = 1228.8
SPEED = 0.02 if os.environ.get('NULLPOINT_FAST') == '1' else 1.0
TTY = sys.stdout.isatty()

STATE = {
    'ip': DEFAULT_TARGET_IP,
    'host': DEFAULT_TARGET_HOST,
    'pwned': False,
    'wiped': False,
}

GLYPHS = {
    'A': [' █████╗ ', '██╔══██╗', '███████║', '██╔══██║', '██║  ██║', '╚═╝  ╚═╝'],
    'C': [' ██████╗', '██╔════╝', '██║     ', '██║     ', '╚██████╗', ' ╚═════╝'],
    'D': ['██████╗ ', '██╔══██╗', '██║  ██║', '██║  ██║', '██████╔╝', '╚═════╝ '],
    'E': ['███████╗', '██╔════╝', '█████╗  ', '██╔══╝  ', '███████╗', '╚══════╝'],
    'G': [' ██████╗ ', '██╔════╝ ', '██║  ███╗', '██║   ██║', '╚██████╔╝', ' ╚═════╝ '],
    'N': ['███╗   ██╗', '████╗  ██║', '██╔██╗ ██║', '██║╚██╗██║', '██║ ╚████║', '╚═╝  ╚═══╝'],
    'R': ['██████╗ ', '██╔══██╗', '██████╔╝', '██╔══██╗', '██║  ██║', '╚═╝  ╚═╝'],
    'S': ['███████╗', '██╔════╝', '███████╗', '╚════██║', '███████║', '╚══════╝'],
    'T': ['████████╗', '╚══██╔══╝', '   ██║   ', '   ██║   ', '   ██║   ', '   ╚═╝   '],
    ' ': ['   ', '   ', '   ', '   ', '   ', '   '],
}

IPV4_RE = re.compile(r'^(25[0-5]|2[0-4]\d|1?\d?\d)(\.(25[0-5]|2[0-4]\d|1?\d?\d)){3}$')
HOST_RE = re.compile(r'^[a-zA-Z0-9][a-zA-Z0-9.-]{0,62}$')
DOMAIN_RE = re.compile(r'^(?=.{3,253}$)([a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,24}$')


def col(code, s):
    if not TTY:
        return s
    return '\033[' + code + 'm' + s + '\033[0m'


def green(s):
    return col('92', s)


def red(s):
    return col('91', s)


def yellow(s):
    return col('93', s)


def blue(s):
    return col('94', s)


def cyan(s):
    return col('96', s)


def dim(s):
    return col('90', s)


def bold(s):
    return col('1', s)


def white(s):
    return col('97', s)


def wait(t):
    if t > 0:
        time.sleep(t * SPEED)


def now_date():
    return time.strftime('%Y-%m-%d %H:%M')


def now_time():
    return time.strftime('%H:%M:%S')


def date_slash():
    return time.strftime('%Y/%m/%d')


def stamp_compact():
    return time.strftime('%Y%m%d_%H%M%S')


def tz_name():
    return time.strftime('%Z') or 'UTC'


def login_stamp():
    return time.strftime('%a %b %d %H:%M:%S %Y')


def hash_str(s):
    return zlib.crc32(s.encode('utf-8')) & 0xffffffff


def auto_host(ip):
    h = hash_str(ip)
    kinds = ['web', 'app', 'api', 'srv', 'db', 'edge', 'core', 'mail', 'gw']
    kind = kinds[h % len(kinds)]
    num = 10 + (h // 7) % 90
    return f'nexus-{kind}{num}'


def parse_domain(raw):
    s = (raw or '').strip().lower()
    if not s:
        return None
    s = re.sub(r'^https?://', '', s)
    s = s.split('/')[0].split('?')[0].split('#')[0]
    s = re.sub(r':\d+$', '', s)
    if s.startswith('www.'):
        s = s[4:]
    return s if DOMAIN_RE.match(s) else None


def kali_first():
    return blue('┌──(') + white('root㉿kali') + blue(')-[') + blue('~') + blue(']')


def kali_sign():
    return blue('└─') + red('#') + ' '


def type_at(prompt, cmd):
    sys.stdout.write(prompt)
    sys.stdout.flush()
    for ch in cmd:
        sys.stdout.write(ch)
        sys.stdout.flush()
        wait(0.010 + random.random() * 0.022 + (0.016 if ch == ' ' else 0))
    sys.stdout.write('\n')
    sys.stdout.flush()
    wait(0.16 + random.random() * 0.1)


def scripted(cmd):
    print(kali_first(), flush=True)
    type_at(kali_sign(), cmd)


def print_banner():
    rows = [' '.join((GLYPHS.get(ch) or GLYPHS[' '])[row] for ch in 'ACCESS GRANTED') for row in range(6)]
    cols = shutil.get_terminal_size((100, 24)).columns
    print()
    if cols >= len(rows[0]) + 2:
        for r in rows:
            print(green(bold(r)), flush=True)
            wait(0.06)
    else:
        width = len('ACCESS GRANTED') + 6
        print(green(bold('╔' + '═' * width + '╗')), flush=True)
        wait(0.08)
        print(green(bold('║  ACCESS GRANTED  ║')), flush=True)
        wait(0.08)
        print(green(bold('╚' + '═' * width + '╝')), flush=True)
    print(flush=True)
    wait(0.24)


def download_progress(total, seconds, total_label=None):
    label = total_label or f'{total:.2f} MiB'
    steps = 44
    delay = seconds / steps
    clear = '\033[K' if TTY else '        '
    for i in range(1, steps + 1):
        p = i / steps
        text = f'{blue("[*]")} Downloaded {total * p:.2f} MiB of {label} ({p * 100:.1f}%)'
        sys.stdout.write('\r' + text + clear)
        sys.stdout.flush()
        wait(delay)
    sys.stdout.write('\n')
    sys.stdout.flush()


def cmd_target(rest):
    if not rest:
        print(f'target: {STATE["ip"]}  ({STATE["host"]})')
        return
    parts = rest.split()
    ip = parts[0]
    name = parts[1] if len(parts) > 1 else None
    if not IPV4_RE.match(ip):
        print(red('[!]') + f' invalid IPv4 address: {ip}')
        print(dim('usage: target <ip> [hostname]'))
        return
    host = name or auto_host(ip)
    if not HOST_RE.match(host):
        print(red('[!]') + f' invalid hostname: {name}')
        print(dim('usage: target <ip> [hostname]'))
        return
    STATE['ip'] = ip
    STATE['host'] = host
    STATE['pwned'] = False
    STATE['wiped'] = False
    print(green('[+]') + f' target updated: {ip}  ({host})')


def cmd_recon():
    print(f'Starting GhostRecon 2.4.1 ( https://nullpoint.sh/ghostrecon ) at {now_date()} {tz_name()}')
    wait(0.43)
    print(f'Scan report for {STATE["ip"]} ({STATE["host"]})')
    print('Host is up (0.011s latency).')
    wait(0.09)
    print('Not shown: 65530 filtered tcp ports (no-response)')
    print(white('PORT      STATE SERVICE     VERSION'))
    ports = [
        ('22/tcp', 'open', 'ssh', 'OpenSSH 8.9p1 Ubuntu 3ubuntu0.6 (Ubuntu Linux; protocol 2.0)'),
        ('25/tcp', 'open', 'smtp', 'Postfix smtpd'),
        ('80/tcp', 'open', 'http', 'Apache httpd 2.4.52 ((Ubuntu))'),
        ('443/tcp', 'open', 'ssl/http', 'Apache httpd 2.4.52 ((Ubuntu))'),
        ('3306/tcp', 'open', 'mysql', 'MySQL 8.0.35'),
        ('8080/tcp', 'open', 'http-proxy', 'Squid 5.7'),
    ]
    for port, st, svc, ver in ports:
        print(f'{port:<10}{st:<6}{svc:<12}{ver}')
        wait(0.15 + random.random() * 0.19)
    print('MAC Address: 00:0C:29:7F:A3:1C (VMware)')
    wait(0.14)
    print('Device type: general purpose')
    print('Running: Linux 5.X')
    print('OS CPE: cpe:/o:linux:linux_kernel:5')
    print('OS details: Linux 5.4 - 5.15')
    print('Network Distance: 1 hop')
    print('Service Info: OS: Linux; CPE: cpe:/o:linux:linux_kernel')
    print()
    wait(0.26)
    print(f'GhostRecon done: 1 IP address (1 host up) scanned in {13.4 + random.random() * 2.2:.2f} seconds')
    wait(0.3)


def cmd_breach():
    ip = STATE['ip']
    host = STATE['host']
    scripted(f'sqlhammer -u "http://{ip}/login.php" --data "user=admin&pass=test" --dbs')
    print()
    wait(0.16)
    print(cyan('[ SqlHammer 0.9.8 ]') + ' web database exploitation toolkit')
    print(green('[*]') + f' starting @ {now_time()} /{date_slash()}/')
    wait(0.3)

    def slog(level, text, ms=0.15):
        if level == 'INFO':
            tag = green('[INFO]')
        elif level == 'WARNING':
            tag = yellow('[WARNING]')
        else:
            tag = red('[CRITICAL]')
        print(f'[{now_time()}] {tag} {text}')
        wait(ms + random.random() * 0.09)

    slog('INFO', 'testing connection to the target URL')
    slog('INFO', "testing if POST parameter 'user' is dynamic")
    slog('WARNING', "POST parameter 'user' does not appear to be dynamic", 0.2)
    slog('INFO', "POST parameter 'user' appears to be 'MySQL >= 5.0.12 AND time-based blind' injectable", 0.25)
    slog('INFO', "testing if POST parameter 'pass' is dynamic")
    slog('INFO', "POST parameter 'pass' appears to be 'MySQL >= 5.0.12 AND time-based blind' injectable", 0.26)
    print('injectable parameters: 2')
    print('---')
    print('Parameter: user (POST)')
    print('    Type: boolean-based blind')
    print('    Title: AND boolean-based blind - WHERE or HAVING clause')
    print("    Payload: user=admin' AND 4821=4821-- xKqZ&pass=test")
    print()
    print('    Type: time-based blind')
    print('    Title: MySQL >= 5.0.12 AND time-based blind (query SLEEP)')
    print("    Payload: user=admin' AND (SELECT 5137 FROM (SELECT(SLEEP(5)))kXmR)-- bYpN&pass=test")
    print('---')
    wait(0.33)
    slog('INFO', 'the back-end DBMS is MySQL', 0.17)
    print('web server operating system: Linux Ubuntu 22.04 (jammy)')
    print('web application technology: Apache 2.4.52, PHP 8.1.2')
    print('back-end DBMS: MySQL >= 8.0.35')
    slog('INFO', 'fetching database names', 0.3)
    print('available databases [5]:')
    for db in ['information_schema', 'mysql', 'performance_schema', 'sys']:
        print(green('[*]') + f' {db}')
    print(green('[*]') + ' ' + bold('nexus_prod'))
    wait(0.28)
    slog('INFO', "fetched data logged to text files under '/root/.local/share/sqlhammer/output/10.10.14.23'", 0.21)
    print()
    print(green('[*]') + f' ending @ {now_time()} /{date_slash()}/')
    print()
    wait(0.62)

    scripted(f'keyhydra -l admin -P /usr/share/wordlists/rockyou.txt -t 4 ssh://{ip}')
    print(cyan('KeyHydra 4.2') + ' - parallel login auditor')
    wait(0.18)
    print(f'[INFO] target   ssh://{ip}:22  OpenSSH 8.9p1 Ubuntu 3ubuntu0.6')
    print('[INFO] login    admin')
    print('[INFO] wordlist /usr/share/wordlists/rockyou.txt (14344399 candidates)')
    print('[INFO] threads  4, max tasks per server 4')
    wait(0.19)
    print(f'[INFO] attacking ssh://{ip}:22/')
    wait(1.5 + random.random() * 0.7)
    print(green('[22][ssh]') + f' host: {ip}   login: ' + bold('admin') + '   password: ' + bold('N3xus@2026!'))
    wait(0.56)
    print(green('[RESULT]') + ' 1 valid credential found in 00:00:14 (14344399 candidates)')
    print(f'[INFO] session log saved to /root/.keyhydra/session_{stamp_compact()}.log')
    print()
    wait(0.65)

    scripted('shellforge -q')
    print(cyan('shellforge 6.4.2') + ' - exploitation framework (nullpoint labs)')
    wait(0.22)
    sf = red('sforge exploit(linux/http/nexus_upload_rce) >') + ' '
    print(red('sforge >') + ' use exploit/linux/http/nexus_upload_rce')
    wait(0.18)
    print(blue('[*]') + ' No payload configured, defaulting to cmd/unix/python/session/reverse_tcp')
    wait(0.16)
    print(sf + f'set RHOSTS {ip}')
    print(f'RHOSTS => {ip}')
    wait(0.13)
    print(sf + 'set RPORT 8080')
    print('RPORT => 8080')
    wait(0.13)
    print(sf + f'set LHOST {LOCAL_IP}')
    print(f'LHOST => {LOCAL_IP}')
    wait(0.13)
    print(sf + 'set LPORT 4444')
    print('LPORT => 4444')
    wait(0.23)
    print(sf + 'check')
    print()
    wait(0.72)
    print(blue('[*]') + f' {ip}:8080 - checking target ...')
    wait(0.82)
    print(green('[+]') + ' The target appears to be vulnerable. Version 4.2.1 detected.')
    wait(0.43)
    print(sf + 'exploit')
    print()
    wait(0.52)
    print(blue('[*]') + f' Started reverse TCP handler on {LOCAL_IP}:4444')
    wait(0.38)
    print(blue('[*]') + ' Running automatic check ("set AutoCheck false" to disable)')
    wait(0.48)
    print(green('[+]') + ' The target is vulnerable.')
    print(blue('[*]') + ' Uploading payload to /uploads/tmp_8f3a2c.jsp ...')
    wait(0.68)
    print(blue('[*]') + ' Triggering payload...')
    wait(0.54)
    print(blue('[*]') + f' Sending stage (24772 bytes) to {ip}')
    wait(0.82)
    print(blue('[*]') + f' Session 1 opened ({LOCAL_IP}:4444 -> {ip}:53124) at {now_date()} {tz_name()}')
    STATE['pwned'] = True
    print()
    wait(0.38)

    sp = red('session(1) >') + ' '
    type_at(sp, 'getuid')
    print('Server username: root')
    wait(0.28)
    type_at(sp, 'sysinfo')
    print(f'Computer        : {host}')
    print('OS              : Ubuntu 22.04 (Linux 5.15.0-91-generic)')
    print('Architecture    : x64')
    print('Language        : en_US')
    print('Domain          : WORKGROUP')
    print('Logged On Users : 3')
    print('Agent           : python/linux')
    wait(0.34)
    type_at(sp, 'hashdump')
    print('root:$6$tK9xQ2mR$Yb8xQ2vN5cJ7wK1pD4sA6fG9hM3zC0eR7uT2iO5pL8kF1nX:0:0:root:/root:/bin/bash')
    print('nexus:$6$pW4mR7vT$9cK2xL5nQ8wJ3fH6dA1sG4zB7vC0eM9uR2tY5iP8oN1kD:1000:1000:Nexus Admin:/home/nexus:/bin/bash')
    print('www-data:$6$zL2cV8nB$3fH6dA1sG4zB7vC0eM9uR2tY5iP8oN1kD4wJ7fH6dA1sG:33:33:www-data:/var/www:/usr/sbin/nologin')
    wait(0.52)
    type_at(sp, 'download /srv/backup/nexus_prod_2026.sql.gz /root/loot/')
    print(blue('[*]') + ' Downloading: /srv/backup/nexus_prod_2026.sql.gz -> /root/loot/nexus_prod_2026.sql.gz')
    download_progress(LOOT_MIB, 4.6, '1.20 GiB')
    wait(0.2)
    print(blue('[*]') + ' download   : /srv/backup/nexus_prod_2026.sql.gz -> /root/loot/nexus_prod_2026.sql.gz')
    print()
    wait(0.32)

    type_at(sp, 'shell')
    print('Process 48213 created.')
    print('Channel 1 created.')
    wait(0.52)
    print()
    print_banner()
    print(green('[+]') + f' root shell established on {host} ({ip})')
    print(green('[+]') + ' 1.20 GiB exfiltrated to /root/loot/nexus_prod_2026.sql.gz')
    print()
    wait(0.65)

    sh = green(f'root@{host}') + ':' + blue('~') + red('#') + ' '
    type_at(sh, 'id')
    print('uid=0(root) gid=0(root) groups=0(root)')
    wait(0.38)
    type_at(sh, 'exit')
    wait(0.22)
    type_at(sp, 'exit')
    print(blue('[*]') + ' Shutting down session 1 ...')
    wait(0.36)
    print(blue('[*]') + f' {ip} - Session 1 closed.  Reason: User exit')
    wait(0.28)
    print(sf + 'exit')
    wait(0.3)
    print()


def cmd_wipe():
    scripted('blackout --logs auth,syslog,kern,apache --history --loot --passes 3')
    print(cyan('blackout 1.3') + ' - trace cleanup utility')
    print(blue('[*]') + ' starting cleanup, 3 overwrite passes (random data)')
    wait(0.26)
    files = [
        ('/var/log/auth.log', '12.4 MB'),
        ('/var/log/syslog', '31.7 MB'),
        ('/var/log/kern.log', '4.2 MB'),
        ('/var/log/apache2/access.log', '18.9 MB'),
        ('/var/log/apache2/error.log', '6.1 MB'),
        ('/var/log/wtmp', '1.1 MB'),
        ('/var/log/btmp', '0.3 MB'),
    ]
    for path, size in files:
        for pno in (1, 2, 3):
            print(blue('[*]') + f' shredding {path:<30} {size:<9} pass {pno}/3')
            wait(0.11)
        print(green('[+]') + f' removed   {path:<30} {size:<9} 3 passes')
        wait(0.07)
    wait(0.2)
    print(green('[+]') + ' /root/.bash_history            overwritten (3 passes)')
    print(green('[+]') + ' /root/.zsh_history             overwritten (3 passes)')
    print(green('[+]') + ' /root/.local/share/sqlhammer   session logs removed')
    print(green('[+]') + ' /root/.keyhydra                session logs removed')
    print(green('[+]') + ' /root/loot                     removed (1.20 GiB)')
    wait(0.2)
    print(green('[+]') + ' shell history                  cleared')
    wait(0.22)
    print(bold('[blackout]') + f' 13 artifacts erased, 74.9 MB overwritten, 0 errors, {now_time()}')
    STATE['wiped'] = True
    print()
    wait(0.35)


def cmd_demo():
    scripted(f'ghostrecon -sV -O -p- --fast {STATE["ip"]}')
    cmd_recon()
    wait(0.55)
    cmd_breach()
    wait(0.45)
    cmd_wipe()


def cmd_status():
    print(cyan('opstat 2.0') + ' - operation summary')
    wait(0.18)
    print(f'  target    {STATE["ip"]}  ({STATE["host"]})')
    print('  services  22, 25, 80, 443, 3306, 8080')
    print('  vector    sqlhammer -> keyhydra -> shellforge')
    access = green('root (uid=0)') if STATE['pwned'] else dim('none')
    loot = '/root/loot/nexus_prod_2026.sql.gz   1.20 GiB' if STATE['pwned'] else dim('none')
    if STATE['wiped']:
        traces = green('clean')
    elif STATE['pwned']:
        traces = yellow('exposed')
    else:
        traces = dim('n/a')
    print(f'  access    {access}')
    print(f'  loot      {loot}')
    print(f'  traces    {traces}')
    wait(0.15)
    print()


def cmd_web(rest):
    domain = parse_domain(rest)
    if not domain:
        print(yellow('[!]') + ' invalid domain')
        print(dim('usage: web <domain>   example: web example.com'))
        return
    rng = random.Random(hash_str(domain))

    def ri(a, b):
        return a + int(rng.random() * (b - a + 1))

    def rp(arr):
        return arr[int(rng.random() * len(arr))]

    brand_raw = re.sub(r'[-_]+', ' ', domain.split('.')[0]).strip()
    brand = brand_raw[:1].upper() + brand_raw[1:]
    slug = re.sub(r'[^a-z0-9]', '', brand_raw) or 'site'
    ip = f'{rp([104, 172, 45, 91, 185, 138, 151, 193, 213, 77])}.{ri(8, 250)}.{ri(1, 254)}.{ri(2, 253)}'
    ipv6 = f'2606:4700:{ri(1000, 4999):x}::{ri(4096, 65535):x}:{ri(4096, 65535):x}'
    ns1 = rp(['ns1.cloud-dns.net', 'dns1.registrar-servers.com', 'ns1.digitalocean.com', 'ns1.hostinger.com', 'ns1.reg.ru'])
    ns2 = re.sub(r'^(ns1|dns1)', lambda m: m.group(0).replace('1', '2'), ns1)
    registrar = rp(['NameCheap, Inc.', 'Cloudflare, Inc.', 'GoDaddy.com, LLC', 'REG.RU LLC', 'Hostinger operations, UAB', 'Tucows Domains Inc.'])
    year = ri(2013, 2023)
    month = f'{ri(1, 12):02d}'
    day = f'{ri(1, 28):02d}'
    exp_year = time.localtime().tm_year + ri(1, 4)
    server = rp(['nginx/1.24.0', 'nginx/1.26.1', 'Apache/2.4.58 (Ubuntu)', 'openresty/1.25.3.1', 'Apache/2.4.52 (Ubuntu)', 'nginx/1.22.1'])
    powered = rp(['PHP/8.2.13', 'PHP/8.1.27', 'PHP/8.3.2', 'Express', 'Django/4.2.9', 'ASP.NET'])
    jq = rp(['3.6.4', '3.7.1', '1.12.4', '2.2.4'])
    title = rp([f'{brand} - official site', f'{brand} | Home', f'{brand} - Login', f'{brand} Cloud Platform'])

    print(white('[web]') + f' analyzing {domain} ...')
    wait(0.28)
    print(blue('[*]') + ' resolving host ...')
    wait(0.42)
    print(f'    A      {ip}')
    wait(0.11)
    print(f'    AAAA   {ipv6}')
    print(f'    NS     {ns1}, {ns2}')
    print(f'    MX     mail.{domain} (10)')
    wait(0.28)
    print(blue('[*]') + f' whois: registrar {registrar} | created {year}-{month}-{day} | expires {exp_year}-{month}-{day}')
    wait(0.32)
    print(blue('[*]') + f' fetching https://{domain}/ ...')
    wait(0.52)
    print('    HTTP/2 200 OK')
    print(f'    server: {server}')
    print(f'    x-powered-by: {powered}')
    print(f'    title: {title}')
    wait(0.26)
    print(blue('[*]') + ' crawling: robots.txt (200), sitemap.xml (200), /login (200), /admin (302), /.git/config (403)')
    wait(0.28)
    print(blue('[*]') + f' fingerprint: {server} | {powered} | MySQL | jQuery {jq}')
    wait(0.42)
    print()
    print(blue('[*]') + ' vulnerability scan: 148 checks (sqli, xss, lfi, ssrf, upload, auth, headers)')
    paths = ['/', '/login', '/search', '/profile', '/api/v1/users', '/upload', '/admin', '/download', '/api/fetch', '/backup/']
    steps = 30
    clear = '\033[K' if TTY else '        '
    for i in range(1, steps + 1):
        p = i / steps
        filled = round(p * 20)
        bar = '█' * filled + '░' * (20 - filled)
        cur_path = paths[min(len(paths) - 1, int(p * len(paths)))]
        text = f'{blue("[scan]")} {bar} {round(p * 100):3d}%  {cur_path}'
        sys.stdout.write('\r' + text + clear)
        sys.stdout.flush()
        wait(2.9 / steps)
    sys.stdout.write('\n')
    sys.stdout.flush()
    wait(0.42)

    if random.random() >= 0.72:
        print(blue('[i]') + ' scan complete: 0 exploitable findings')
        wait(0.18)
        print(yellow('[low]') + ' missing security headers (CSP, HSTS)')
        print(yellow('[low]') + f' server version disclosure: {server}')
        wait(0.26)
        print(blue('[i]') + ' no known exploit path, target appears hardened')
        wait(0.24)
        print(dim(f'try "web {domain}" again or pick another site'))
        print()
        return

    high_pool = [
        ('CRIT', 'Authentication bypass', '/admin/login', 'CWE-287'),
        ('HIGH', 'SQL injection', '/search?q=', 'CWE-89'),
        ('HIGH', 'Blind SQL injection', '/api/v1/items?id=', 'CWE-89'),
        ('HIGH', 'Arbitrary file upload', '/admin/upload.php', 'CWE-434'),
        ('HIGH', 'Local file inclusion', '/download?file=', 'CWE-98'),
        ('HIGH', 'Server-side request forgery', '/api/fetch?url=', 'CWE-918'),
        ('HIGH', 'OS command injection', '/ping?host=', 'CWE-78'),
        ('HIGH', 'Exposed .env file (DB credentials)', '/.env', 'CWE-538'),
        ('HIGH', 'Stored XSS', '/profile/display-name', 'CWE-79'),
        ('HIGH', 'Insecure direct object reference', '/api/invoices/1042', 'CWE-639'),
    ]
    extra_pool = [
        ('MED', 'Reflected XSS', '/search?q=', 'CWE-79'),
        ('MED', 'Directory listing', '/backup/', 'CWE-548'),
        ('MED', 'Open redirect', '/redirect?next=', 'CWE-601'),
        ('MED', 'Outdated jQuery', '/assets/js/jquery.min.js', 'CWE-1104'),
        ('LOW', 'Missing security headers', '/', 'CWE-693'),
        ('LOW', 'Cookie without HttpOnly flag', '/login', 'CWE-1004'),
        ('LOW', 'Server version disclosure', '/', 'CWE-200'),
    ]

    def sev_tag(sev):
        if sev == 'CRIT':
            return red(bold('[CRIT]'))
        if sev == 'HIGH':
            return red('[HIGH]')
        if sev == 'MED':
            return yellow('[MED]')
        return cyan('[LOW]')

    primary = random.choice(high_pool)
    extras = []
    pool = list(extra_pool)
    for _ in range(random.randint(0, 2)):
        if not pool:
            break
        extras.append(pool.pop(random.randrange(len(pool))))
    vulns = [primary] + extras
    word = 'vulnerability' if len(vulns) == 1 else 'vulnerabilities'
    print(green('[+]') + f' {len(vulns)} {word} found')
    wait(0.22)
    for v in vulns:
        print(f'  {sev_tag(v[0])} {v[1]:<34} {v[2]:<28} {v[3]}')
        wait(0.16 + random.random() * 0.14)
    wait(0.45)
    print()
    print(blue('[*]') + f' auto-exploiting: {primary[1]} @ {primary[2]} ({primary[3]})')
    wait(0.65)
    print(blue('[*]') + ' sending payload ...')
    wait(0.52)
    print(blue('[*]') + ' verifying code execution ...')
    wait(0.68)
    print(green('[+]') + f' shell obtained: www-data@{domain} (/var/www/{slug})')
    wait(0.38)
    print(blue('[*]') + ' escalating privileges ...')
    wait(0.62)
    print(green('[+]') + ' root access confirmed (uid=0)')
    wait(0.32)
    print(blue('[*]') + ' enumerating databases and backups ...')
    wait(0.52)
    db_name = f'{slug[:12]}_prod'
    users = ri(320, 98000)
    admins = ri(1, 4)
    print(f'    database: {db_name} (MySQL 8.0.36)')
    print('    tables: users, sessions, orders, payments, api_tokens')
    print(f'    users: {users:,} rows ({admins} admin, {ri(2, 24)} editors)')
    wait(0.38)
    print()
    total_mb = ri(48, 420) + 0.37
    print(blue('[*]') + f' archiving /var/www/{slug} and {db_name} ...')
    download_progress(total_mb, 3.4)
    wait(0.22)
    loot = f'/root/loot/{domain}_{now_date()[:10]}.tar.gz'
    print(green('[+]') + f' saved: {loot} ({total_mb:.2f} MiB)')
    wait(0.26)
    print(green('[+]') + f' {users:,} accounts, {admins} admin hashes, {ri(3, 12)} API keys extracted')
    wait(0.52)
    print_banner()
    print(green('[+]') + f' {domain} pwned - loot saved to {loot}')
    wait(0.3)
    print()


def print_help():
    print(dim('nullpoint toolkit - operator shortcuts'))
    print('  ' + cyan('recon') + '              network scan of the target         ' + dim('(ghostrecon)'))
    print('  ' + cyan('breach') + '             exploit chain                      ' + dim('(sqlhammer -> keyhydra -> shellforge)'))
    print('  ' + cyan('web') + ' <domain>       fake hack a website, random result ' + dim('(aliases: site, hack)'))
    print('  ' + cyan('wipe') + '               erase logs and history             ' + dim('(blackout)'))
    print('  ' + cyan('demo') + '               full operation: recon + breach + wipe')
    print('  ' + cyan('target') + ' [ip] [host] show or change the target')
    print('  ' + cyan('status') + '             operation summary                  ' + dim('(opstat)'))
    print('  ' + cyan('clear') + '              clear the terminal')
    print('  ' + cyan('help') + '               this list')
    print()
    print(dim('keys: Ctrl+C abort, Ctrl+D exit'))


def run_command(cmd):
    parts = cmd.split()
    c = parts[0]
    rest = cmd[len(c):].strip()
    if c in ('exit', 'logout'):
        print('logout')
        return False
    if c == 'clear':
        sys.stdout.write('\033[2J\033[H' if TTY else '\n' * 40)
        sys.stdout.flush()
        return True
    if c in ('help', '?'):
        print_help()
        return True
    if c == 'target':
        cmd_target(rest)
        return True
    if c == 'whoami':
        print('root')
        return True
    if c == 'id':
        print('uid=0(root) gid=0(root) groups=0(root)')
        return True
    if c == 'pwd':
        print('/root')
        return True
    if c == 'hostname':
        print('kali')
        return True
    if c in ('recon', 'ghostrecon'):
        cmd_recon()
        return True
    if c == 'breach':
        cmd_breach()
        return True
    if c == 'wipe':
        cmd_wipe()
        return True
    if c == 'demo':
        cmd_demo()
        return True
    if c in ('status', 'opstat'):
        cmd_status()
        return True
    if c in ('web', 'site', 'hack'):
        cmd_web(rest)
        return True
    print(f'zsh: command not found: {parts[0]}')
    return True


def main_loop():
    while True:
        print(kali_first())
        try:
            raw = input(kali_sign())
        except EOFError:
            print('logout')
            return
        except KeyboardInterrupt:
            print()
            print('^C')
            continue
        cmd = raw.strip()
        if not cmd:
            continue
        try:
            keep = run_command(cmd)
        except KeyboardInterrupt:
            sys.stdout.write('\n^C\n')
            sys.stdout.flush()
            continue
        if not keep:
            return


def main():
    args = sys.argv[1:]
    if '-h' in args or '--help' in args:
        print('NULLPOINT - fake hacking toolkit (simulation only)')
        print('usage: nullpoint [--help] [--version]')
        print('commands: help, target, recon, breach, web <domain>, wipe, demo, status, clear, exit')
        return
    if '--version' in args:
        print('nullpoint 1.1')
        return
    main_loop()


if __name__ == '__main__':
    main()
