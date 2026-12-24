'use strict';

const output = document.getElementById('output');
const live = document.getElementById('live');
const term = document.getElementById('term');
const typedEl = document.getElementById('typed');
const soundBtn = document.getElementById('sound');
const titlebar = document.getElementById('titlebar');

const TARGET_IP = '10.10.14.23';
const TARGET_HOST = 'nexus-web01';
const LOCAL_IP = '10.10.14.5';
const LOOT_MIB = 1228.8;

const KALI = {
  first: '<span class="pb">┌──(</span><span class="pu">root㉿kali</span><span class="pb">)-[</span><span class="pp">~</span><span class="pb">]</span>',
  sign: '<span class="pb">└─</span><span class="ps">#</span> ',
};

const GLYPHS = {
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
};

const state = {
  busy: false,
  token: 0,
  buffer: '',
  history: [],
  histIdx: 0,
  soundOn: true,
  pwned: false,
  wiped: false,
};

const pad2 = (n) => String(n).padStart(2, '0');
const pad = (s, n) => String(s).padEnd(n);
const esc = (s) => String(s).replace(/[&<>"]/g, (ch) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[ch]));

function nowDate(d = new Date()) {
  return `${d.getFullYear()}-${pad2(d.getMonth() + 1)}-${pad2(d.getDate())} ${pad2(d.getHours())}:${pad2(d.getMinutes())}`;
}

function nowTime(d = new Date()) {
  return `${pad2(d.getHours())}:${pad2(d.getMinutes())}:${pad2(d.getSeconds())}`;
}

function dateSlash(d = new Date()) {
  return `${d.getFullYear()}/${pad2(d.getMonth() + 1)}/${pad2(d.getDate())}`;
}

function stampCompact(d = new Date()) {
  return `${d.getFullYear()}${pad2(d.getMonth() + 1)}${pad2(d.getDate())}_${pad2(d.getHours())}${pad2(d.getMinutes())}${pad2(d.getSeconds())}`;
}

function tzName() {
  try {
    const parts = new Intl.DateTimeFormat('en-US', { timeZoneName: 'short' }).formatToParts(new Date());
    const tz = parts.find((p) => p.type === 'timeZoneName');
    return tz ? tz.value : 'UTC';
  } catch (e) {
    return 'UTC';
  }
}

function loginStamp(d) {
  const days = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
  const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  return `${days[d.getDay()]} ${months[d.getMonth()]} ${String(d.getDate()).padStart(2, ' ')} ${nowTime(d)}`;
}

let audioCtx = null;
let noiseBuf = null;
let audioUnlocked = false;

function ensureAudio() {
  if (audioCtx) return audioCtx;
  const Ctor = window.AudioContext || window.webkitAudioContext;
  if (!Ctor) return null;
  audioCtx = new Ctor();
  const len = Math.floor(audioCtx.sampleRate * 0.02);
  noiseBuf = audioCtx.createBuffer(1, len, audioCtx.sampleRate);
  const ch = noiseBuf.getChannelData(0);
  for (let i = 0; i < len; i++) ch[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / len, 5);
  return audioCtx;
}

function click(vol = 0.1, rate = 1) {
  if (!state.soundOn || !audioUnlocked) return;
  const ctx = ensureAudio();
  if (!ctx || !noiseBuf) return;
  if (ctx.state === 'suspended') ctx.resume();
  const src = ctx.createBufferSource();
  src.buffer = noiseBuf;
  src.playbackRate.value = rate * (0.9 + Math.random() * 0.2);
  const flt = ctx.createBiquadFilter();
  flt.type = 'bandpass';
  flt.frequency.value = 2400 + Math.random() * 600;
  flt.Q.value = 0.9;
  const gain = ctx.createGain();
  gain.gain.value = vol;
  src.connect(flt);
  flt.connect(gain);
  gain.connect(ctx.destination);
  src.start();
}

function scrollBottom() {
  term.scrollTop = term.scrollHeight;
}

function trimOutput() {
  while (output.childElementCount > 3200) {
    output.removeChild(output.firstElementChild);
  }
}

function line(html = '', cls = '') {
  const div = document.createElement('div');
  div.className = cls ? `line ${cls}` : 'line';
  div.innerHTML = html;
  output.appendChild(div);
  trimOutput();
  scrollBottom();
  return div;
}

function blank() {
  return line('');
}

function bannerLines(text) {
  return [0, 1, 2, 3, 4, 5].map((row) =>
    text.split('').map((ch) => (GLYPHS[ch] || GLYPHS[' '])[row]).join(' ')
  );
}

class AbortError extends Error {}

function makeCtx(token) {
  return {
    wait(ms) {
      return new Promise((resolve, reject) => {
        setTimeout(() => (token === state.token ? resolve() : reject(new AbortError())), Math.max(0, ms));
      });
    },
  };
}

function hidePrompt() {
  state.buffer = '';
  typedEl.textContent = '';
  live.classList.add('hidden');
}

function showPrompt() {
  state.buffer = '';
  state.histIdx = state.history.length;
  typedEl.textContent = '';
  live.classList.remove('hidden');
  scrollBottom();
}

async function startRun(fn) {
  if (state.busy) return;
  state.busy = true;
  const token = ++state.token;
  hidePrompt();
  const ctx = makeCtx(token);
  try {
    await fn(ctx);
  } catch (e) {
    if (!(e instanceof AbortError)) console.error(e);
  } finally {
    if (token === state.token) {
      state.busy = false;
      showPrompt();
    }
  }
}

function abortRun() {
  if (!state.busy) return;
  state.token++;
  state.busy = false;
  output.querySelectorAll('.cursor').forEach((c) => c.remove());
  line('^C');
  showPrompt();
}

async function typeAt(ctx, promptHtml, cmd) {
  const row = line(promptHtml + '<span class="t"></span><span class="cursor"></span>');
  const tEl = row.querySelector('.t');
  const cur = row.querySelector('.cursor');
  for (let i = 0; i < cmd.length; i++) {
    tEl.textContent += cmd[i];
    if (i % 2 === 0) click(0.035, 1.05);
    await ctx.wait(8 + Math.random() * 20 + (cmd[i] === ' ' ? 16 : 0));
  }
  cur.remove();
  click(0.06, 0.8);
  scrollBottom();
  await ctx.wait(140 + Math.random() * 110);
}

async function typeCommand(ctx, cmd) {
  line(KALI.first);
  await typeAt(ctx, KALI.sign, cmd);
}

function updateInput() {
  typedEl.textContent = state.buffer;
  scrollBottom();
}

function submitInput() {
  const raw = state.buffer;
  const cmd = raw.trim();
  line(KALI.first);
  line(KALI.sign + esc(raw));
  state.buffer = '';
  typedEl.textContent = '';
  hidePrompt();
  if (!cmd) {
    showPrompt();
    return;
  }
  state.history.push(cmd);
  runCommand(cmd);
}

function runCommand(cmd) {
  const first = cmd.split(/\s+/)[0];
  const rest = cmd.slice(first.length).trim();

  switch (first) {
    case 'clear':
      output.innerHTML = '';
      showPrompt();
      return;
    case 'help':
      printHelp();
      showPrompt();
      return;
    case 'whoami':
      line('root');
      showPrompt();
      return;
    case 'id':
      line('uid=0(root) gid=0(root) groups=0(root)');
      showPrompt();
      return;
    case 'pwd':
      line('/root');
      showPrompt();
      return;
    case 'hostname':
      line('kali');
      showPrompt();
      return;
    case 'date':
      line(`${loginStamp(new Date())} ${tzName()} ${new Date().getFullYear()}`);
      showPrompt();
      return;
    case 'uname':
      line('Linux kali 6.6.15-amd64 #1 SMP PREEMPT_DYNAMIC Debian 6.6.15-2kali1 (2026-01-08) x86_64 GNU/Linux');
      showPrompt();
      return;
    case 'ls':
      printLs(rest);
      showPrompt();
      return;
    case 'cat':
      printCat(rest);
      showPrompt();
      return;
    case 'ip':
      if (rest === 'a' || rest === 'addr' || rest === 'address') {
        printIp();
        showPrompt();
        return;
      }
      line(`Object "${esc(rest)}" is unknown, try "ip help".`);
      showPrompt();
      return;
    case 'history':
      printHistory();
      showPrompt();
      return;
    case 'exit':
    case 'logout':
      state.busy = true;
      line('logout');
      setTimeout(() => location.reload(), 700);
      return;
  }

  if (first === 'recon' || first === 'ghostrecon') {
    startRun(cmdRecon);
    return;
  }
  if (first === 'breach') {
    startRun(cmdBreach);
    return;
  }
  if (first === 'wipe') {
    startRun(cmdWipe);
    return;
  }
  if (first === 'demo') {
    startRun(cmdDemo);
    return;
  }
  if (first === 'status' || first === 'opstat') {
    startRun(cmdStatus);
    return;
  }

  line(`zsh: command not found: ${esc(first)}`);
  showPrompt();
}

function printHelp() {
  line('<d>nullpoint toolkit - operator shortcuts</d>');
  line('  <c>recon</c>      network scan of the target        <d>(ghostrecon)</d>');
  line('  <c>breach</c>     exploit chain                     <d>(sqlhammer -&gt; keyhydra -&gt; shellforge)</d>');
  line('  <c>wipe</c>       erase logs and history            <d>(blackout)</d>');
  line('  <c>demo</c>       full operation: recon + breach + wipe');
  line('  <c>status</c>     operation summary                 <d>(opstat)</d>');
  line('  <c>clear</c>      clear the terminal');
  line('  <c>help</c>       this list');
  blank();
  line('<d>keys: Ctrl+C abort  Ctrl+L clear  double-click title bar fullscreen</d>');
}

function printLs(rest) {
  if (rest.includes('l')) {
    line('total 28');
    line('drwxr-xr-x  2 root root 4096 Dec 24 20:41 Desktop');
    line('drwxr-xr-x  2 root root 4096 Dec 24 20:41 Documents');
    line('drwxr-xr-x  3 root root 4096 Dec 24 21:02 Downloads');
    line('drwxr-xr-x  2 root root 4096 Dec 24 21:18 loot');
    line('-rw-r--r--  1 root root  312 Dec 24 20:52 notes.txt');
    line('drwxr-xr-x  4 root root 4096 Dec 24 20:39 tools');
    return;
  }
  line('<b>Desktop</b>  <b>Documents</b>  <b>Downloads</b>  <b>loot</b>  notes.txt  <b>tools</b>');
}

function printCat(rest) {
  const name = rest.split(/\s+/)[0];
  if (name === 'notes.txt') {
    line(`target: ${TARGET_HOST} (${TARGET_IP})`);
    line(`web:    http://${TARGET_IP}/login.php  (POST: user, pass)`);
    line(`ssh:    admin@${TARGET_IP}:22`);
    line('db:     nexus_prod @ mysql 8.0.35');
    line('owner:  Nexus Corp IT  (netops@nexus-corp.local)');
    return;
  }
  if (name === '') {
    line('cat: missing operand');
    return;
  }
  line(`cat: ${esc(name)}: No such file or directory`);
}

function printIp() {
  line('1: lo: &lt;LOOPBACK,UP,LOWER_UP&gt; mtu 65536 qdisc noqueue state UNKNOWN group default qlen 1000');
  line('    link/loopback 00:00:00:00:00:00 brd 00:00:00:00:00:00');
  line('    inet 127.0.0.1/8 scope host lo');
  line('       valid_lft forever preferred_lft forever');
  line('2: eth0: &lt;BROADCAST,MULTICAST,UP,LOWER_UP&gt; mtu 1500 qdisc fq_codel state UP group default qlen 1000');
  line('    link/ether 08:00:27:4b:d6:1f brd ff:ff:ff:ff:ff:ff');
  line(`    inet ${LOCAL_IP}/24 brd 10.10.14.255 scope global dynamic noprefixroute eth0`);
  line('       valid_lft 84523sec preferred_lft 84523sec');
}

function printHistory() {
  state.history.forEach((h, i) => line(`${String(i + 1).padStart(4, ' ')}  ${esc(h)}`));
}

async function boot() {
  state.busy = true;
  const token = ++state.token;
  hidePrompt();
  const ctx = makeCtx(token);
  const d = new Date(Date.now() - 47 * 60000);
  const lines = [
    ['[    0.000000] Linux version 6.6.15-amd64 (debian-kernel@lists.debian.org) (gcc-13 (Debian 13.2.0-17) #1 SMP PREEMPT_DYNAMIC Debian 6.6.15-2kali1)', 70],
    ['[    0.000000] Command line: BOOT_IMAGE=/boot/vmlinuz-6.6.15-amd64 root=UUID=8f3c2a91-4d7e-4a62-9b1d-4e0c7a2f9d31 ro quiet splash', 55],
    ['[    0.118304] e1000: enp0s3 NIC Link is Up 1000 Mbps Full Duplex', 90],
    ['[    0.294771] EXT4-fs (sda1): mounted filesystem 8f3c2a91-4d7e-4a62-9b1d-4e0c7a2f9d31 r/w with ordered data mode.', 90],
    ['<g>[  OK  ]</g> Created slice system-modprobe.slice.', 75],
    ['<g>[  OK  ]</g> Started Journal Service.', 70],
    ['<g>[  OK  ]</g> Started D-Bus System Message Bus.', 70],
    ['<g>[  OK  ]</g> Started Network Manager.', 110],
    ['<g>[  OK  ]</g> Reached target Network.', 70],
    ['<g>[  OK  ]</g> Started OpenSSH server daemon.', 80],
    ['<g>[  OK  ]</g> Started firewalld daemon.', 80],
    ['<g>[  OK  ]</g> Started Dispatcher daemon for systemd-networkd.', 80],
    ['<g>[  OK  ]</g> Reached target Multi-User System.', 70],
    ['<g>[  OK  ]</g> Reached target Graphical Interface.', 150],
    ['Kali GNU/Linux Rolling 2026.4 kali tty1', 160],
    ['', 80],
    ['kali login: root (automatic login)', 200],
    ['Password: ', 160],
    [`Last login: ${loginStamp(d)} from 10.10.14.1`, 120],
    ['', 60],
  ];
  try {
    for (const [html, ms] of lines) {
      line(html);
      if (html) click(0.02, 0.8);
      await ctx.wait(ms + Math.random() * 30);
    }
  } catch (e) {
    if (!(e instanceof AbortError)) console.error(e);
  }
  if (token === state.token) {
    state.busy = false;
    showPrompt();
  }
}

async function cmdRecon(ctx) {
  line(`Starting GhostRecon 2.4.1 ( https://nullpoint.sh/ghostrecon ) at ${nowDate()} ${tzName()}`);
  await ctx.wait(430);
  line(`Scan report for ${TARGET_IP} (${TARGET_HOST})`);
  line('Host is up (0.011s latency).');
  await ctx.wait(90);
  line('Not shown: 65530 filtered tcp ports (no-response)');
  line('<w>PORT      STATE SERVICE     VERSION</w>');
  const ports = [
    ['22/tcp', 'open', 'ssh', 'OpenSSH 8.9p1 Ubuntu 3ubuntu0.6 (Ubuntu Linux; protocol 2.0)'],
    ['25/tcp', 'open', 'smtp', 'Postfix smtpd'],
    ['80/tcp', 'open', 'http', 'Apache httpd 2.4.52 ((Ubuntu))'],
    ['443/tcp', 'open', 'ssl/http', 'Apache httpd 2.4.52 ((Ubuntu))'],
    ['3306/tcp', 'open', 'mysql', 'MySQL 8.0.35'],
    ['8080/tcp', 'open', 'http-proxy', 'Squid 5.7'],
  ];
  for (const p of ports) {
    line(`${pad(p[0], 10)}${pad(p[1], 6)}${pad(p[2], 12)}${p[3]}`);
    click(0.03, 0.9);
    await ctx.wait(150 + Math.random() * 190);
  }
  line('MAC Address: 00:0C:29:7F:A3:1C (VMware)');
  await ctx.wait(140);
  line('Device type: general purpose');
  line('Running: Linux 5.X');
  line('OS CPE: cpe:/o:linux:linux_kernel:5');
  line('OS details: Linux 5.4 - 5.15');
  line('Network Distance: 1 hop');
  line('Service Info: OS: Linux; CPE: cpe:/o:linux:linux_kernel');
  blank();
  await ctx.wait(260);
  line(`GhostRecon done: 1 IP address (1 host up) scanned in ${(13.4 + Math.random() * 2.2).toFixed(2)} seconds`);
  await ctx.wait(300);
}

async function cmdBreach(ctx) {
  await typeCommand(ctx, `sqlhammer -u "http://${TARGET_IP}/login.php" --data "user=admin&pass=test" --dbs`);
  blank();
  await ctx.wait(160);
  line('<c>[ SqlHammer 0.9.8 ]</c> web database exploitation toolkit');
  line(`<g>[*]</g> starting @ ${nowTime()} /${dateSlash()}/`);
  await ctx.wait(300);

  const slog = async (level, text, ms = 150) => {
    const tag = level === 'INFO' ? '<g>[INFO]</g>' : level === 'WARNING' ? '<y>[WARNING]</y>' : '<r>[CRITICAL]</r>';
    line(`[${nowTime()}] ${tag} ${text}`);
    await ctx.wait(ms + Math.random() * 90);
  };

  await slog('INFO', 'testing connection to the target URL');
  await slog('INFO', "testing if POST parameter 'user' is dynamic");
  await slog('WARNING', "POST parameter 'user' does not appear to be dynamic", 200);
  await slog('INFO', "POST parameter 'user' appears to be 'MySQL >= 5.0.12 AND time-based blind' injectable", 250);
  await slog('INFO', "testing if POST parameter 'pass' is dynamic");
  await slog('INFO', "POST parameter 'pass' appears to be 'MySQL >= 5.0.12 AND time-based blind' injectable", 260);
  line('injectable parameters: 2');
  line('---');
  line('Parameter: user (POST)');
  line('    Type: boolean-based blind');
  line('    Title: AND boolean-based blind - WHERE or HAVING clause');
  line("    Payload: user=admin' AND 4821=4821-- xKqZ&pass=test");
  blank();
  line('    Type: time-based blind');
  line('    Title: MySQL >= 5.0.12 AND time-based blind (query SLEEP)');
  line("    Payload: user=admin' AND (SELECT 5137 FROM (SELECT(SLEEP(5)))kXmR)-- bYpN&pass=test");
  line('---');
  await ctx.wait(330);
  await slog('INFO', 'the back-end DBMS is MySQL', 170);
  line('web server operating system: Linux Ubuntu 22.04 (jammy)');
  line('web application technology: Apache 2.4.52, PHP 8.1.2');
  line('back-end DBMS: MySQL >= 8.0.35');
  await slog('INFO', 'fetching database names', 300);
  line('available databases [5]:');
  for (const db of ['information_schema', 'mysql', 'performance_schema', 'sys']) line(`<g>[*]</g> ${db}`);
  line('<g>[*]</g> <w>nexus_prod</w>');
  await ctx.wait(280);
  await slog('INFO', "fetched data logged to text files under '/root/.local/share/sqlhammer/output/10.10.14.23'", 210);
  blank();
  line(`<g>[*]</g> ending @ ${nowTime()} /${dateSlash()}/`);
  blank();
  await ctx.wait(620);

  await typeCommand(ctx, `keyhydra -l admin -P /usr/share/wordlists/rockyou.txt -t 4 ssh://${TARGET_IP}`);
  line('<c>KeyHydra 4.2</c> - parallel login auditor');
  await ctx.wait(180);
  line(`[INFO] target   ssh://${TARGET_IP}:22  OpenSSH 8.9p1 Ubuntu 3ubuntu0.6`);
  line('[INFO] login    admin');
  line('[INFO] wordlist /usr/share/wordlists/rockyou.txt (14344399 candidates)');
  line('[INFO] threads  4, max tasks per server 4');
  await ctx.wait(190);
  line(`[INFO] attacking ssh://${TARGET_IP}:22/`);
  await ctx.wait(1500 + Math.random() * 700);
  line(`<g>[22][ssh]</g> host: ${TARGET_IP}   login: <w>admin</w>   password: <w>N3xus@2026!</w>`);
  await ctx.wait(560);
  line('<g>[RESULT]</g> 1 valid credential found in 00:00:14 (14344399 candidates)');
  line(`[INFO] session log saved to /root/.keyhydra/session_${stampCompact()}.log`);
  blank();
  await ctx.wait(650);

  await typeCommand(ctx, 'shellforge -q');
  line('<c>shellforge 6.4.2</c> - exploitation framework (nullpoint labs)');
  await ctx.wait(220);
  const sf = '<r>sforge exploit(linux/http/nexus_upload_rce) &gt;</r> ';
  line('<r>sforge &gt;</r> use exploit/linux/http/nexus_upload_rce');
  await ctx.wait(180);
  line('<b>[*]</b> No payload configured, defaulting to cmd/unix/python/session/reverse_tcp');
  await ctx.wait(160);
  line(`${sf}set RHOSTS ${TARGET_IP}`);
  line(`RHOSTS =&gt; ${TARGET_IP}`);
  await ctx.wait(130);
  line(`${sf}set RPORT 8080`);
  line('RPORT =&gt; 8080');
  await ctx.wait(130);
  line(`${sf}set LHOST ${LOCAL_IP}`);
  line(`LHOST =&gt; ${LOCAL_IP}`);
  await ctx.wait(130);
  line(`${sf}set LPORT 4444`);
  line('LPORT =&gt; 4444');
  await ctx.wait(230);
  line(`${sf}check`);
  blank();
  await ctx.wait(720);
  line(`<b>[*]</b> ${TARGET_IP}:8080 - checking target ...`);
  await ctx.wait(820);
  line('<g>[+]</g> The target appears to be vulnerable. Version 4.2.1 detected.');
  await ctx.wait(430);
  line(`${sf}exploit`);
  blank();
  await ctx.wait(520);
  line(`<b>[*]</b> Started reverse TCP handler on ${LOCAL_IP}:4444`);
  await ctx.wait(380);
  line('<b>[*]</b> Running automatic check ("set AutoCheck false" to disable)');
  await ctx.wait(480);
  line('<g>[+]</g> The target is vulnerable.');
  line('<b>[*]</b> Uploading payload to /uploads/tmp_8f3a2c.jsp ...');
  await ctx.wait(680);
  line('<b>[*]</b> Triggering payload...');
  await ctx.wait(540);
  line(`<b>[*]</b> Sending stage (24772 bytes) to ${TARGET_IP}`);
  await ctx.wait(820);
  line(`<b>[*]</b> Session 1 opened (${LOCAL_IP}:4444 -&gt; ${TARGET_IP}:53124) at ${nowDate()} ${tzName()}`);
  state.pwned = true;
  blank();
  await ctx.wait(380);

  const SP = '<span class="ps">session(1) &gt;</span> ';
  await typeAt(ctx, SP, 'getuid');
  line('Server username: root');
  await ctx.wait(280);
  await typeAt(ctx, SP, 'sysinfo');
  line(`Computer        : ${TARGET_HOST}`);
  line('OS              : Ubuntu 22.04 (Linux 5.15.0-91-generic)');
  line('Architecture    : x64');
  line('Language        : en_US');
  line('Domain          : WORKGROUP');
  line('Logged On Users : 3');
  line('Agent           : python/linux');
  await ctx.wait(340);
  await typeAt(ctx, SP, 'hashdump');
  line('root:$6$tK9xQ2mR$Yb8xQ2vN5cJ7wK1pD4sA6fG9hM3zC0eR7uT2iO5pL8kF1nX:0:0:root:/root:/bin/bash');
  line('nexus:$6$pW4mR7vT$9cK2xL5nQ8wJ3fH6dA1sG4zB7vC0eM9uR2tY5iP8oN1kD:1000:1000:Nexus Admin:/home/nexus:/bin/bash');
  line('www-data:$6$zL2cV8nB$3fH6dA1sG4zB7vC0eM9uR2tY5iP8oN1kD4wJ7fH6dA1sG:33:33:www-data:/var/www:/usr/sbin/nologin');
  await ctx.wait(520);
  await typeAt(ctx, SP, 'download /srv/backup/nexus_prod_2026.sql.gz /root/loot/');
  line('<b>[*]</b> Downloading: /srv/backup/nexus_prod_2026.sql.gz -&gt; /root/loot/nexus_prod_2026.sql.gz');
  const dlRow = line('');
  const t0 = performance.now();
  let lastTick = 0;
  for (;;) {
    const p = Math.min(1, (performance.now() - t0) / 4600);
    dlRow.innerHTML = `<b>[*]</b> Downloaded ${(LOOT_MIB * p).toFixed(2)} MiB of 1.20 GiB (${(p * 100).toFixed(1)}%)`;
    scrollBottom();
    if (performance.now() - lastTick > 160) {
      click(0.02, 0.65);
      lastTick = performance.now();
    }
    if (p >= 1) break;
    await ctx.wait(50 + Math.random() * 45);
  }
  await ctx.wait(200);
  line('<b>[*]</b> download   : /srv/backup/nexus_prod_2026.sql.gz -&gt; /root/loot/nexus_prod_2026.sql.gz');
  blank();
  await ctx.wait(320);

  await typeAt(ctx, SP, 'shell');
  line('Process 48213 created.');
  line('Channel 1 created.');
  await ctx.wait(520);
  blank();
  const art = document.createElement('div');
  art.className = 'artwrap';
  output.appendChild(art);
  for (const row of bannerLines('ACCESS GRANTED')) {
    const d = document.createElement('div');
    d.className = 'artrow';
    d.textContent = row;
    art.appendChild(d);
    scrollBottom();
    if (row.trim()) click(0.025, 0.6);
    await ctx.wait(70);
  }
  trimOutput();
  blank();
  await ctx.wait(260);
  line(`<g>[+]</g> root shell established on ${TARGET_HOST} (${TARGET_IP})`);
  line('<g>[+]</g> 1.20 GiB exfiltrated to /root/loot/nexus_prod_2026.sql.gz');
  blank();
  await ctx.wait(650);

  const SH = '<span class="gp">root@nexus-web01</span>:<span class="gp2">~</span><span class="ps">#</span> ';
  await typeAt(ctx, SH, 'id');
  line('uid=0(root) gid=0(root) groups=0(root)');
  await ctx.wait(380);
  await typeAt(ctx, SH, 'exit');
  await ctx.wait(220);
  await typeAt(ctx, SP, 'exit');
  line('<b>[*]</b> Shutting down session 1 ...');
  await ctx.wait(360);
  line(`<b>[*]</b> ${TARGET_IP} - Session 1 closed.  Reason: User exit`);
  await ctx.wait(280);
  line(`${sf}exit`);
  await ctx.wait(300);
  blank();
}

async function cmdWipe(ctx) {
  await typeCommand(ctx, 'blackout --logs auth,syslog,kern,apache --history --loot --passes 3');
  line('<c>blackout 1.3</c> - trace cleanup utility');
  line('<b>[*]</b> starting cleanup, 3 overwrite passes (random data)');
  await ctx.wait(260);
  const files = [
    ['/var/log/auth.log', '12.4 MB'],
    ['/var/log/syslog', '31.7 MB'],
    ['/var/log/kern.log', '4.2 MB'],
    ['/var/log/apache2/access.log', '18.9 MB'],
    ['/var/log/apache2/error.log', '6.1 MB'],
    ['/var/log/wtmp', '1.1 MB'],
    ['/var/log/btmp', '0.3 MB'],
  ];
  for (const [path, size] of files) {
    const row = line(`<b>[*]</b> shredding ${pad(path, 30)} ${pad(size, 9)} pass 1/3`);
    await ctx.wait(170);
    row.innerHTML = `<b>[*]</b> shredding ${pad(path, 30)} ${pad(size, 9)} pass 2/3`;
    await ctx.wait(150);
    row.innerHTML = `<b>[*]</b> shredding ${pad(path, 30)} ${pad(size, 9)} pass 3/3`;
    await ctx.wait(130);
    row.innerHTML = `<g>[+]</g> removed   ${pad(path, 30)} ${pad(size, 9)} 3 passes`;
    scrollBottom();
    await ctx.wait(70);
  }
  await ctx.wait(200);
  line('<g>[+]</g> /root/.bash_history            overwritten (3 passes)');
  line('<g>[+]</g> /root/.zsh_history             overwritten (3 passes)');
  line('<g>[+]</g> /root/.local/share/sqlhammer   session logs removed');
  line('<g>[+]</g> /root/.keyhydra                session logs removed');
  line('<g>[+]</g> /root/loot                     removed (1.20 GiB)');
  await ctx.wait(200);
  line('<g>[+]</g> shell history                  cleared');
  await ctx.wait(220);
  line(`<w>[blackout]</w> 13 artifacts erased, 74.9 MB overwritten, 0 errors, ${nowTime()}`);
  state.wiped = true;
  state.history.length = 0;
  blank();
  await ctx.wait(350);
}

async function cmdDemo(ctx) {
  await typeCommand(ctx, `ghostrecon -sV -O -p- --fast ${TARGET_IP}`);
  await cmdRecon(ctx);
  await ctx.wait(550);
  await cmdBreach(ctx);
  await ctx.wait(450);
  await cmdWipe(ctx);
}

async function cmdStatus(ctx) {
  line('<c>opstat 2.0</c> - operation summary');
  await ctx.wait(180);
  line(`  target    ${TARGET_IP}  (${TARGET_HOST})`);
  line('  services  22, 25, 80, 443, 3306, 8080');
  line('  vector    sqlhammer -&gt; keyhydra -&gt; shellforge');
  line(`  access    ${state.pwned ? '<g>root (uid=0)</g>' : '<d>none</d>'}`);
  line(`  loot      ${state.pwned ? '/root/loot/nexus_prod_2026.sql.gz   1.20 GiB' : '<d>none</d>'}`);
  line(`  traces    ${state.wiped ? '<g>clean</g>' : state.pwned ? '<y>exposed</y>' : '<d>n/a</d>'}`);
  await ctx.wait(150);
  blank();
}

document.addEventListener('pointerdown', () => {
  audioUnlocked = true;
});

document.addEventListener('keydown', (e) => {
  audioUnlocked = true;
  if (e.metaKey || e.altKey) return;
  if (e.ctrlKey) {
    const k = e.key.toLowerCase();
    if (k === 'c') {
      e.preventDefault();
      abortRun();
      return;
    }
    if (k === 'l') {
      e.preventDefault();
      if (!state.busy) {
        output.innerHTML = '';
        showPrompt();
      }
      return;
    }
    if (k === 'u') {
      e.preventDefault();
      if (!state.busy) {
        state.buffer = '';
        updateInput();
      }
      return;
    }
    return;
  }
  if (state.busy) return;
  if (e.key === 'Enter') {
    e.preventDefault();
    submitInput();
    return;
  }
  if (e.key === 'Backspace') {
    e.preventDefault();
    if (state.buffer.length) {
      state.buffer = state.buffer.slice(0, -1);
      state.histIdx = state.history.length;
      click(0.055, 0.9);
      updateInput();
    }
    return;
  }
  if (e.key === 'Tab') {
    e.preventDefault();
    return;
  }
  if (e.key === 'ArrowUp') {
    e.preventDefault();
    if (!state.history.length) return;
    if (state.histIdx > 0) state.histIdx -= 1;
    state.buffer = state.history[state.histIdx] || '';
    updateInput();
    return;
  }
  if (e.key === 'ArrowDown') {
    e.preventDefault();
    if (state.histIdx < state.history.length - 1) {
      state.histIdx += 1;
      state.buffer = state.history[state.histIdx] || '';
    } else {
      state.histIdx = state.history.length;
      state.buffer = '';
    }
    updateInput();
    return;
  }
  if (e.key.length === 1) {
    e.preventDefault();
    state.buffer += e.key;
    state.histIdx = state.history.length;
    click(0.07, 1);
    updateInput();
  }
});

document.addEventListener('paste', (e) => {
  if (state.busy) return;
  const data = (e.clipboardData || window.clipboardData).getData('text') || '';
  const clean = data.replace(/[\r\n]+/g, ' ').replace(/\t/g, ' ');
  state.buffer += clean;
  state.histIdx = state.history.length;
  updateInput();
});

soundBtn.addEventListener('mousedown', (e) => e.preventDefault());
soundBtn.addEventListener('click', () => {
  state.soundOn = !state.soundOn;
  soundBtn.textContent = `sound: ${state.soundOn ? 'on' : 'off'}`;
  if (state.soundOn) click(0.08);
});

titlebar.addEventListener('dblclick', () => {
  if (document.fullscreenElement) {
    document.exitFullscreen();
  } else if (document.documentElement.requestFullscreen) {
    document.documentElement.requestFullscreen();
  }
});

window.addEventListener('resize', scrollBottom);

boot();
