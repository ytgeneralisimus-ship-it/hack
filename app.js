'use strict';

const output = document.getElementById('output');
const live = document.getElementById('live');
const term = document.getElementById('term');
const typedEl = document.getElementById('typed');
const soundBtn = document.getElementById('sound');
const titlebar = document.getElementById('titlebar');

const DEFAULT_TARGET_IP = '10.10.14.23';
const DEFAULT_TARGET_HOST = 'nexus-web01';
const LOCAL_IP = '10.10.14.5';
const LOOT_MIB = 1228.8;
const RICKROLL = 'https://www.youtube.com/watch?v=dQw4w9WgXcQ';

const TUN_IP = '10.8.0.14';
const WG_IP = '10.66.0.14';
const PROXY_CHAIN = [
  { ip: '185.244.25.61', cc: 'NL', city: 'Amsterdam', asn: 'AS9009 M247 Europe', rdns: 'edge-ams1.m247.net', ms: 12 },
  { ip: '91.132.137.42', cc: 'DE', city: 'Frankfurt', asn: 'AS24940 Hetzner Online', rdns: 'static.42.137.132.91.clients.your-server.de', ms: 14 },
  { ip: '138.199.21.17', cc: 'FR', city: 'Paris', asn: 'AS16276 OVH SAS', rdns: 'vps-21-17.ovh.net', ms: 21 },
  { ip: '194.26.135.88', cc: 'SE', city: 'Stockholm', asn: 'AS51396 Pfcloud UG', rdns: 'host-88-135-26-194.pfcloud.net', ms: 27 },
];
const MAC_VENDORS = [
  ['00:0C:29', 'VMware, Inc.'],
  ['00:50:56', 'VMware, Inc.'],
  ['00:1A:A1', 'Cisco Systems, Inc'],
  ['00:0C:41', 'Cisco-Linksys, LLC'],
  ['3C:97:0E', 'Intel Corporate'],
  ['A4:BB:6D', 'Intel Corporate'],
  ['00:14:22', 'Dell Inc.'],
  ['00:1F:29', 'Hewlett Packard'],
];
const APT_PKGS = {
  'nmap': ['7.95+dfsg-1', '1,902 kB', 'nmap'],
  'hydra': ['9.5-2', '142 kB', 'hydra'],
  'sqlmap': ['1.9.2-1', '9,842 kB', 'sqlmap'],
  'metasploit-framework': ['6.4.57-0kali1', '412 MB', 'metasploit-framework'],
  'proxychains4': ['4.17-1', '38 kB', 'proxychains4'],
  'tor': ['0.4.8.13-1', '3,214 kB', 'tor'],
  'gobuster': ['3.6-0kali1', '4,728 kB', 'gobuster'],
  'nikto': ['2.5.0-0kali1', '428 kB', 'nikto'],
  'ffuf': ['2.1.0-0kali2', '3,816 kB', 'ffuf'],
  'whatweb': ['0.5.5-0kali1', '1,984 kB', 'whatweb'],
  'john': ['1.9.0+jumbo-1', '18.4 MB', 'john'],
  'hashcat': ['6.2.6-1', '24.8 MB', 'hashcat'],
  'masscan': ['1.3.2-1', '512 kB', 'masscan'],
  'tcpdump': ['4.99.4-3', '486 kB', 'tcpdump'],
  'traceroute': ['2.1.1-1', '64 kB', 'traceroute'],
  'netcat-traditional': ['1.10-48', '74 kB', 'netcat-traditional'],
  'dnsutils': ['9.18.28-1', '362 kB', 'dnsutils'],
  'nuclei': ['3.3.5-0kali1', '21.4 MB', 'nuclei'],
  'exploitdb': ['2026122400', '42.1 MB', 'exploitdb'],
  'seclists': ['2026.3-0kali1', '88.4 MB', 'seclists'],
  'wireshark-common': ['4.2.2-1', '486 kB', 'wireshark-common'],
  'curl': ['8.5.0-2', '448 kB', 'curl'],
  'git': ['2.43.0-1', '8,420 kB', 'git'],
  'python3-pip': ['24.0+dfsg-1', '1,486 kB', 'python3-pip'],
};
const APT_DEFAULT = ['nmap', 'hydra', 'sqlmap', 'metasploit-framework', 'proxychains4', 'tor', 'gobuster', 'ffuf', 'whatweb', 'nikto', 'john', 'hashcat'];
const KNOWN_CMDS = new Set(['recon', 'ghostrecon', 'breach', 'web', 'site', 'hack', 'demo', 'wipe', 'target', 'status', 'opstat', 'install', 'apt', 'apt-get', 'deps', 'pkg', 'nmap', 'sqlmap', 'hydra', 'msfconsole', 'ssh', 'whois', 'dig', 'nslookup', 'curl', 'ping', 'traceroute', 'nc', 'whatweb', 'arp', 'ss', 'tail', 'bot', 'loot', 'get', 'history']);

function hex2(n) {
  return Number(n).toString(16).toUpperCase().padStart(2, '0');
}

function pickRng(rng, arr) {
  return arr[Math.floor(rng() * arr.length)];
}

function intRng(rng, a, b) {
  return a + Math.floor(rng() * (b - a + 1));
}

function randMac(rng) {
  const v = pickRng(rng, MAC_VENDORS);
  return `${v[0]}:${hex2(Math.floor(rng() * 256))}:${hex2(Math.floor(rng() * 256))}:${hex2(Math.floor(rng() * 256))} (${v[1]})`;
}

function dayKey(d = new Date()) {
  return `${d.getFullYear()}${pad2(d.getMonth() + 1)}${pad2(d.getDate())}`;
}

function nowTimeMs(d = new Date()) {
  return `${pad2(d.getHours())}:${pad2(d.getMinutes())}:${pad2(d.getSeconds())}.${String(d.getMilliseconds()).padStart(3, '0')}`;
}

const B64_CHARS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/';
const BCRYPT_CHARS = './ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789';

function randChars(rng, chars, n) {
  let out = '';
  for (let i = 0; i < n; i++) out += chars[Math.floor(rng() * chars.length)];
  return out;
}

function bcryptHash(rng) {
  return `$2y$10$${randChars(rng, BCRYPT_CHARS, 53)}`;
}

function argonHash(rng) {
  return `$argon2id$v=19$m=65536,t=3,p=4$${randChars(rng, B64_CHARS, 22)}$${randChars(rng, B64_CHARS, 43)}`;
}

function tsLog(level, text) {
  return `[${nowTimeMs()}] ${level} ${text}`;
}

const ALIASES = {
  'rockstar.com': 'rockstargames.com',
  'steamcommunity.com': 'steampowered.com',
  'disneyplus.com': 'disney.com',
  'paramount.com': 'paramountpictures.com',
  'hbomax.com': 'hbo.com',
  'max.com': 'hbo.com',
  'twitter.com': 'x.com',
  'wikimedia.org': 'wikipedia.org',
  'tinkoff.ru': 'tbank.ru',
  'fb.com': 'facebook.com',
  't.me': 'telegram.org',
  'ya.ru': 'yandex.ru',
  'gmail.com': 'google.com',
  'google.de': 'google.com',
  'google.fr': 'google.com',
  'google.co.uk': 'google.com',
  'google.es': 'google.com',
  'google.it': 'google.com',
  'google.co.jp': 'google.com',
  'google.com.br': 'google.com',
  'google.ru': 'google.com',
  'yandex.com': 'yandex.ru',
  'yandex.by': 'yandex.ru',
  'yandex.kz': 'yandex.ru',
  'vk.ru': 'vk.com',
  'sberbank.com': 'sberbank.ru',
  'sber.ru': 'sberbank.ru',
  'tbank.com': 'tbank.ru',
  'tinkoff.com': 'tbank.ru',
  'alfabank.com': 'alfabank.ru',
  'vtb.com': 'vtb.ru',
  'citi.com': 'citibank.com',
  'wildberries.com': 'wildberries.ru',
  'ozon.com': 'ozon.ru',
  'amazon.de': 'amazon.com',
  'amazon.co.uk': 'amazon.com',
  'amazon.co.jp': 'amazon.com',
  'amazon.fr': 'amazon.com',
  'amazon.it': 'amazon.com',
  'amazon.es': 'amazon.com',
  'amazon.in': 'amazon.com',
  'amazon.com.br': 'amazon.com',
  'amazon.com.mx': 'amazon.com',
  'amazon.ca': 'amazon.com',
  'amazon.com.au': 'amazon.com',
  'amazon.nl': 'amazon.com',
  'amazon.se': 'amazon.com',
  'amazon.pl': 'amazon.com',
  'amazon.sg': 'amazon.com',
  'amazon.ae': 'amazon.com',
  'amazon.sa': 'amazon.com',
  'amazon.com.tr': 'amazon.com',
  'ebay.de': 'ebay.com',
  'ebay.co.uk': 'ebay.com',
  'ebay.com.au': 'ebay.com',
  'chatgpt.com': 'openai.com',
  'mojang.com': 'minecraft.net',
  'xboxlive.com': 'xbox.com',
  'steamgames.com': 'steampowered.com',
};

const SITE_CATALOG = {
  'rockstargames.com': { cat: 'games', brand: 'Rockstar Games', title: 'Rockstar Games - Official Site', files: [['GTA6_PC_Setup.exe', '84.20 GB'], ['GTA_V_Enhanced_Setup.exe', '61.75 GB'], ['RDR2_Ultimate_Edition.exe', '43.10 GB']] },
  'ea.com': { cat: 'games', brand: 'EA', title: 'Electronic Arts - Official Site', files: [['FC26_Setup.exe', '52.40 GB'], ['Battlefield_6_Setup.exe', '71.30 GB'], ['The_Sims_5_Setup.exe', '18.20 GB']] },
  'ubisoft.com': { cat: 'games', brand: 'Ubisoft', title: 'Ubisoft | Official Site', files: [['Assassins_Creed_Shadows_Setup.exe', '68.50 GB'], ['Far_Cry_7_Setup.exe', '49.90 GB'], ['Rainbow_Six_Siege_X_Setup.exe', '61.20 GB']] },
  'steampowered.com': { cat: 'games', brand: 'Steam', title: 'Welcome to Steam', files: [['Counter_Strike_2_Setup.exe', '38.60 GB'], ['Elden_Ring_Complete_Edition_Setup.exe', '72.40 GB'], ['Cyberpunk_2077_Setup.exe', '74.80 GB']] },
  'epicgames.com': { cat: 'games', brand: 'Epic Games', title: 'Epic Games', files: [['Fortnite_Installer.exe', '41.30 GB'], ['Alan_Wake_2_Setup.exe', '68.90 GB'], ['Red_Dead_Redemption_2_Setup.exe', '119.60 GB']] },
  'playstation.com': { cat: 'games', brand: 'PlayStation', title: 'PlayStation Official Site', files: [['God_of_War_Ragnarok_PC_Setup.exe', '64.20 GB'], ['Spider_Man_2_PC_Setup.exe', '58.70 GB'], ['Ghost_of_Tsushima_PC_Setup.exe', '47.30 GB']] },
  'xbox.com': { cat: 'games', brand: 'Xbox', title: 'Xbox Official Site', files: [['Halo_Infinite_Setup.exe', '52.10 GB'], ['Forza_Horizon_6_Setup.exe', '78.40 GB'], ['Starfield_Setup.exe', '101.20 GB']] },
  'nintendo.com': { cat: 'games', brand: 'Nintendo', title: 'Nintendo Official Site', files: [['Zelda_Tears_of_the_Kingdom_PC.exe', '16.40 GB'], ['Mario_Kart_9_Setup.exe', '12.80 GB'], ['Pokemon_Legends_ZA_PC.exe', '14.30 GB']] },
  'riotgames.com': { cat: 'games', brand: 'Riot Games', title: 'Riot Games', files: [['League_of_Legends_Setup.exe', '34.70 GB'], ['Valorant_Setup.exe', '28.90 GB'], ['2XKO_Setup.exe', '31.50 GB']] },
  'blizzard.com': { cat: 'games', brand: 'Blizzard', title: 'Blizzard Entertainment', files: [['World_of_Warcraft_Midnight_Setup.exe', '96.30 GB'], ['Diablo_IV_Setup.exe', '82.10 GB'], ['Overwatch_2_Setup.exe', '44.60 GB']] },
  'bethesda.net': { cat: 'games', brand: 'Bethesda', title: 'Bethesda.net', files: [['Starfield_Shattered_Space_Setup.exe', '101.20 GB'], ['Fallout_5_Setup.exe', '88.40 GB'], ['The_Elder_Scrolls_VI_Setup.exe', '94.70 GB']] },
  'cdprojektred.com': { cat: 'games', brand: 'CD PROJEKT RED', title: 'CD PROJEKT RED', files: [['The_Witcher_4_Setup.exe', '91.30 GB'], ['Cyberpunk_2077_Setup.exe', '74.80 GB'], ['The_Witcher_3_NextGen_Setup.exe', '52.60 GB']] },
  'minecraft.net': { cat: 'games', brand: 'Minecraft', title: 'Minecraft | Official Site', files: [['Minecraft_Java_Edition_Setup.exe', '1.20 GB'], ['Minecraft_Bedrock_Setup.exe', '1.80 GB'], ['Minecraft_Dungeons_2_Setup.exe', '6.40 GB']] },
  'warnerbros.com': { cat: 'movies', brand: 'Warner Bros.', title: 'Warner Bros. | Official Site', files: [['Dune_Part_Three_2026_1080p.mp4', '3.40 GB'], ['The_Batman_Part_II_2026_1080p.mp4', '2.90 GB'], ['Mortal_Kombat_III_2026_1080p.mp4', '2.30 GB']] },
  'universalpictures.com': { cat: 'movies', brand: 'Universal Pictures', title: 'Universal Pictures | Official Site', files: [['Jurassic_World_Rebirth_2026_1080p.mp4', '2.80 GB'], ['Shrek_5_2026_1080p.mp4', '1.90 GB'], ['The_Mummy_Returns_2026_1080p.mp4', '2.40 GB']] },
  'sonypictures.com': { cat: 'movies', brand: 'Sony Pictures', title: 'Sony Pictures Entertainment', files: [['Spider_Man_Beyond_the_Spider_Verse_2026_1080p.mp4', '3.10 GB'], ['28_Years_Later_2026_1080p.mp4', '2.20 GB'], ['Karate_Kid_Legends_2026_1080p.mp4', '2.10 GB']] },
  'disney.com': { cat: 'movies', brand: 'Disney', title: 'The Walt Disney Company', files: [['Avatar_Fire_and_Ash_2026_1080p.mp4', '4.20 GB'], ['Zootopia_2_2026_1080p.mp4', '2.60 GB'], ['Avengers_Doomsday_2026_1080p.mp4', '3.80 GB']] },
  '20thcenturystudios.com': { cat: 'movies', brand: '20th Century Studios', title: '20th Century Studios', files: [['Predator_Badlands_2026_1080p.mp4', '2.50 GB'], ['Ice_Age_6_2026_1080p.mp4', '1.70 GB'], ['Alien_Romulus_2_2026_1080p.mp4', '2.60 GB']] },
  'paramountpictures.com': { cat: 'movies', brand: 'Paramount Pictures', title: 'Paramount Pictures', files: [['Mission_Impossible_Final_Reckoning_2026_1080p.mp4', '3.00 GB'], ['Sonic_4_2026_1080p.mp4', '2.00 GB'], ['Star_Trek_4_2026_1080p.mp4', '2.40 GB']] },
  'lionsgate.com': { cat: 'movies', brand: 'Lionsgate', title: 'Lionsgate | Official Site', files: [['John_Wick_Chapter_5_2026_1080p.mp4', '2.70 GB'], ['Saw_XI_2026_1080p.mp4', '1.90 GB'], ['The_Hunger_Games_Sunrise_2026_1080p.mp4', '2.30 GB']] },
  'mgm.com': { cat: 'movies', brand: 'MGM', title: 'MGM | Official Site', files: [['James_Bond_007_2026_1080p.mp4', '3.20 GB'], ['Legally_Blonde_3_2026_1080p.mp4', '1.60 GB'], ['RoboCop_Returns_2026_1080p.mp4', '2.20 GB']] },
  'netflix.com': { cat: 'movies', brand: 'Netflix', title: 'Netflix - Watch TV Shows Online, Watch Movies Online', files: [['Extraction_3_2026_1080p.mp4', '2.60 GB'], ['Wednesday_Season_3_4K.mp4', '6.20 GB'], ['Squid_Game_Season_4_1080p.mp4', '5.10 GB']] },
  'primevideo.com': { cat: 'movies', brand: 'Prime Video', title: 'Prime Video', files: [['The_Boys_Season_5_1080p.mp4', '5.80 GB'], ['Fallout_Season_2_1080p.mp4', '5.20 GB'], ['Reacher_Season_4_1080p.mp4', '4.70 GB']] },
  'pixar.com': { cat: 'movies', brand: 'Pixar', title: 'Pixar Animation Studios', files: [['Toy_Story_5_2026_1080p.mp4', '2.10 GB'], ['Inside_Out_3_2026_1080p.mp4', '2.00 GB'], ['Cars_4_2026_1080p.mp4', '1.80 GB']] },
  'dreamworks.com': { cat: 'movies', brand: 'DreamWorks', title: 'DreamWorks Animation', files: [['Shrek_5_2026_1080p.mp4', '1.90 GB'], ['Kung_Fu_Panda_5_2026_1080p.mp4', '2.10 GB'], ['How_to_Train_Your_Dragon_Remake_2026_1080p.mp4', '2.30 GB']] },
  'example.com': { cat: 'generic', brand: 'Example', title: 'Example Domain', files: [['example_site_dump.sql.gz', '212.40 MB'], ['users_table.csv', '18.20 MB']] },
  'example.org': { cat: 'generic', brand: 'Example', title: 'Example Domain', files: [['example_org_backup.tar.gz', '96.30 MB'], ['users.sql.gz', '12.80 MB']] },
  'example.net': { cat: 'generic', brand: 'Example', title: 'Example Domain', files: [['example_net_backup.tar.gz', '88.10 MB'], ['users.sql.gz', '9.60 MB']] },
  'valvesoftware.com': { cat: 'games', brand: 'Valve', title: 'Valve Corporation', files: [['Half_Life_3_Setup.exe', '72.40 GB'], ['Portal_3_Setup.exe', '41.20 GB'], ['Left_4_Dead_3_Setup.exe', '58.60 GB']] },
  'square-enix.com': { cat: 'games', brand: 'Square Enix', title: 'Square Enix', files: [['Final_Fantasy_XVII_Setup.exe', '128.40 GB'], ['Kingdom_Hearts_IV_Setup.exe', '64.20 GB'], ['Dragon_Quest_XII_Setup.exe', '58.90 GB']] },
  'capcom.com': { cat: 'games', brand: 'Capcom', title: 'Capcom', files: [['Resident_Evil_10_Setup.exe', '68.30 GB'], ['Monster_Hunter_Wilds_G_Setup.exe', '94.60 GB'], ['Street_Fighter_7_Setup.exe', '52.80 GB']] },
  'sega.com': { cat: 'games', brand: 'SEGA', title: 'SEGA Official Site', files: [['Sonic_Frontiers_2_Setup.exe', '48.20 GB'], ['Like_a_Dragon_9_Setup.exe', '86.40 GB'], ['Total_War_Medieval_III_Setup.exe', '74.80 GB']] },
  'konami.com': { cat: 'games', brand: 'Konami', title: 'Konami Official Site', files: [['Metal_Gear_Solid_Remake_Setup.exe', '62.40 GB'], ['Silent_Hill_Remake_Setup.exe', '54.60 GB'], ['eFootball_2027_Setup.exe', '38.20 GB']] },
  'bandainamcoent.com': { cat: 'games', brand: 'Bandai Namco', title: 'Bandai Namco Entertainment', files: [['Tekken_9_Setup.exe', '78.30 GB'], ['Elden_Ring_2_Setup.exe', '92.60 GB'], ['Dragon_Ball_Sparkling_Zero_2_Setup.exe', '44.80 GB']] },
  'take2games.com': { cat: 'games', brand: 'Take-Two', title: 'Take-Two Interactive', files: [['NBA_2K27_Setup.exe', '118.40 GB'], ['Mafia_Old_Country_2_Setup.exe', '72.60 GB'], ['BioShock_4_Setup.exe', '88.20 GB']] },
  '2k.com': { cat: 'games', brand: '2K', title: '2K Games', files: [['NBA_2K27_Setup.exe', '118.40 GB'], ['WWE_2K27_Setup.exe', '96.80 GB'], ['Civilization_VII_Setup.exe', '42.30 GB']] },
  'larian.com': { cat: 'games', brand: 'Larian Studios', title: 'Larian Studios', files: [['Baldurs_Gate_4_Setup.exe', '142.60 GB'], ['Divinity_Original_Sin_3_Setup.exe', '98.40 GB'], ['Baldurs_Gate_3_Definitive_Setup.exe', '121.20 GB']] },
  'roblox.com': { cat: 'games', brand: 'Roblox', title: 'Roblox', files: [['Roblox_Player_Setup.exe', '2.40 GB'], ['Roblox_Studio_Setup.exe', '3.10 GB'], ['Roblox_Corp_Source.tar.gz', '18.60 GB']] },
  'hoyoverse.com': { cat: 'games', brand: 'HoYoverse', title: 'HoYoverse', files: [['Genshin_Impact_7_Setup.exe', '96.40 GB'], ['Honkai_Star_Rail_2_Setup.exe', '64.80 GB'], ['Zenless_Zone_Zero_2_Setup.exe', '72.20 GB']] },
  'wargaming.net': { cat: 'games', brand: 'Wargaming', title: 'Wargaming.net', files: [['World_of_Tanks_2_Setup.exe', '112.40 GB'], ['World_of_Warships_3_Setup.exe', '84.60 GB'], ['World_of_Tanks_Blitz_2_Setup.exe', '24.80 GB']] },
  'gsc-game.com': { cat: 'games', brand: 'GSC Game World', title: 'GSC Game World', files: [['S_T_A_L_K_E_R_3_Setup.exe', '138.20 GB'], ['S_T_A_L_K_E_R_2_Setup.exe', '104.60 GB'], ['Cossacks_4_Setup.exe', '28.40 GB']] },
  'supercell.com': { cat: 'games', brand: 'Supercell', title: 'Supercell', files: [['Clash_of_Clans_PC_Setup.exe', '4.20 GB'], ['Brawl_Stars_2_Setup.exe', '3.60 GB'], ['Clash_Royale_2_Setup.exe', '2.80 GB']] },
  'krafton.com': { cat: 'games', brand: 'KRAFTON', title: 'KRAFTON', files: [['PUBG_2_Setup.exe', '84.60 GB'], ['inZOI_Setup.exe', '62.40 GB'], ['Subnautica_2_Setup.exe', '48.20 GB']] },
  'tencent.com': { cat: 'games', brand: 'Tencent Games', title: 'Tencent Games', files: [['Honor_of_Kings_PC_Setup.exe', '42.60 GB'], ['Delta_Force_Setup.exe', '96.20 GB'], ['CrossFire_X_Setup.exe', '58.40 GB']] },
  'netease.com': { cat: 'games', brand: 'NetEase Games', title: 'NetEase Games', files: [['Marvel_Rivals_2_Setup.exe', '74.80 GB'], ['Naraka_Bladepoint_2_Setup.exe', '68.20 GB'], ['Identity_V_Setup.exe', '46.60 GB']] },
  'naughtydog.com': { cat: 'games', brand: 'Naughty Dog', title: 'Naughty Dog', files: [['The_Last_of_Us_Part_III_Setup.exe', '112.40 GB'], ['Uncharted_5_Setup.exe', '94.80 GB'], ['Intergalactic_Setup.exe', '86.20 GB']] },
  'remedygames.com': { cat: 'games', brand: 'Remedy', title: 'Remedy Entertainment', files: [['Control_3_Setup.exe', '78.60 GB'], ['Alan_Wake_3_Setup.exe', '68.40 GB'], ['Max_Payne_4_Setup.exe', '54.20 GB']] },
  'ioi.dk': { cat: 'games', brand: 'IO Interactive', title: 'IO Interactive', files: [['Hitman_World_of_Assassination_2.exe', '72.40 GB'], ['Project_007_Setup.exe', '64.80 GB'], ['Kane_and_Lynch_3_Setup.exe', '42.60 GB']] },
  'paradoxinteractive.com': { cat: 'games', brand: 'Paradox Interactive', title: 'Paradox Interactive', files: [['Hearts_of_Iron_V_Setup.exe', '8.40 GB'], ['Stellaris_2_Setup.exe', '14.20 GB'], ['Crusader_Kings_IV_Definitive.exe', '12.60 GB']] },
  'a24.com': { cat: 'movies', brand: 'A24', title: 'A24 | Official Site', files: [['The_Backrooms_2026_1080p.mp4', '2.80 GB'], ['Marty_Supreme_2026_1080p.mp4', '2.40 GB'], ['The_Smashing_Machine_2026_1080p.mp4', '2.60 GB']] },
  'miramax.com': { cat: 'movies', brand: 'Miramax', title: 'Miramax', files: [['The_Crow_2_2026_1080p.mp4', '2.20 GB'], ['From_Dusk_Till_Dawn_Season_4_1080p.mp4', '5.60 GB'], ['Spy_Kids_6_2026_1080p.mp4', '1.90 GB']] },
  'studiocanal.com': { cat: 'movies', brand: 'StudioCanal', title: 'StudioCanal', files: [['Paddington_3_2026_1080p.mp4', '2.10 GB'], ['Cliffhanger_2_2026_1080p.mp4', '2.60 GB'], ['The_Last_Duel_2_2026_1080p.mp4', '2.80 GB']] },
  'pathe.fr': { cat: 'movies', brand: 'Pathe', title: 'Pathe Films', files: [['Asterix_5_2026_1080p.mp4', '2.30 GB'], ['Les_Miserables_2026_1080p.mp4', '2.70 GB'], ['Trois_Couleurs_Blanc_Remaster_2026.mp4', '2.90 GB']] },
  'gaumont.fr': { cat: 'movies', brand: 'Gaumont', title: 'Gaumont', files: [['Le_Grand_Bleu_2_2026_1080p.mp4', '2.40 GB'], ['Fantomas_2026_1080p.mp4', '2.20 GB'], ['OSS_117_Encore_2026_1080p.mp4', '2.10 GB']] },
  'mosfilm.ru': { cat: 'movies', brand: 'Mosfilm', title: 'Mosfilm', files: [['Stalker_4K_Remaster_2026.mp4', '3.80 GB'], ['Solaris_4K_Remaster_2026.mp4', '3.40 GB'], ['Ivan_Vasilievich_4K_Remaster_2026.mp4', '2.60 GB']] },
  'lenfilm.ru': { cat: 'movies', brand: 'Lenfilm', title: 'Lenfilm Studio', files: [['Sherlock_Holmes_4K_Remaster_2026.mp4', '2.80 GB'], ['The_Amphibian_Man_Remaster_2026.mp4', '2.10 GB'], ['The_Straw_Hat_Remaster_2026.mp4', '1.90 GB']] },
  'soyuzmultfilm.ru': { cat: 'movies', brand: 'Soyuzmultfilm', title: 'Soyuzmultfilm', files: [['Nu_Pogodi_Season_25_1080p.mp4', '3.20 GB'], ['Cheburashka_3_2026_1080p.mp4', '2.10 GB'], ['Prostokvashino_2026_1080p.mp4', '1.80 GB']] },
  'ghibli.jp': { cat: 'movies', brand: 'Studio Ghibli', title: 'Studio Ghibli', files: [['Spirited_Away_4K_Remaster.mp4', '4.60 GB'], ['My_Neighbor_Totoro_4K_Remaster.mp4', '3.80 GB'], ['The_Boy_and_the_Heron_4K.mp4', '3.40 GB']] },
  'toho.co.jp': { cat: 'movies', brand: 'TOHO', title: 'TOHO', files: [['Godzilla_Minus_Zero_2026_1080p.mp4', '3.20 GB'], ['Godzilla_x_Kong_3_2026_1080p.mp4', '3.60 GB'], ['Your_Name_4K_Remaster.mp4', '3.10 GB']] },
  'toei.co.jp': { cat: 'movies', brand: 'Toei', title: 'Toei Company', files: [['One_Piece_Film_Red_2_2026_1080p.mp4', '2.90 GB'], ['Dragon_Ball_Super_2_2026_1080p.mp4', '2.60 GB'], ['Kamen_Rider_2026_1080p.mp4', '2.20 GB']] },
  'yashrajfilms.com': { cat: 'movies', brand: 'Yash Raj Films', title: 'Yash Raj Films', files: [['War_3_2026_1080p.mp4', '3.10 GB'], ['Pathaan_2_2026_1080p.mp4', '3.00 GB'], ['Dhoom_4_2026_1080p.mp4', '2.80 GB']] },
  'tseries.com': { cat: 'movies', brand: 'T-Series', title: 'T-Series', files: [['Animal_Park_2026_1080p.mp4', '3.20 GB'], ['Bhool_Bhoolaiyaa_4_2026_1080p.mp4', '2.70 GB'], ['Singham_Again_2_2026_1080p.mp4', '2.90 GB']] },
  'hbo.com': { cat: 'movies', brand: 'HBO', title: 'HBO | Official Site', files: [['House_of_the_Dragon_Season_3_4K.mp4', '14.60 GB'], ['The_Last_of_Us_Season_3_4K.mp4', '12.80 GB'], ['Euphoria_Season_4_4K.mp4', '9.40 GB']] },
  'hulu.com': { cat: 'movies', brand: 'Hulu', title: 'Hulu', files: [['The_Bear_Season_5_1080p.mp4', '7.20 GB'], ['Only_Murders_in_the_Building_Season_6_1080p.mp4', '6.40 GB'], ['Alien_Earth_Season_2_1080p.mp4', '5.80 GB']] },
  'crunchyroll.com': { cat: 'movies', brand: 'Crunchyroll', title: 'Crunchyroll - Official Site', files: [['One_Piece_Egghead_1080p.mp4', '2.40 GB'], ['Jujutsu_Kaisen_Season_3_1080p.mp4', '8.60 GB'], ['Chainsaw_Man_Reze_Arc_1080p.mp4', '2.60 GB']] },
  'google.com': { cat: 'generic', brand: 'Google', title: 'Google', files: [['gmail_user_export.sql.gz', '2.14 GB'], ['search_index_2026.tar', '18.40 TB'], ['ads_api_keys.txt', '48 KB']] },
  'youtube.com': { cat: 'generic', brand: 'YouTube', title: 'YouTube', files: [['creator_payouts_2026.csv', '1.24 GB'], ['video_masters_archive.tar', '48.20 TB'], ['content_id_database.sql.gz', '3.86 GB']] },
  'apple.com': { cat: 'generic', brand: 'Apple', title: 'Apple', files: [['icloud_user_export.sql.gz', '4.20 GB'], ['app_store_receipts_2026.csv', '1.14 GB'], ['ios_source_2026.tar.xz', '8.60 GB']] },
  'microsoft.com': { cat: 'generic', brand: 'Microsoft', title: 'Microsoft - Official Home Page', files: [['windows_source_2026.tar.zst', '24.80 GB'], ['azure_customer_keys.json', '62.40 MB'], ['outlook_mailbox_export.tar', '3.28 GB']] },
  'github.com': { cat: 'generic', brand: 'GitHub', title: 'GitHub', files: [['repositories_backup.tar.zst', '14.20 TB'], ['users_database.sql.gz', '2.86 GB'], ['private_signing_keys.pem', '4 KB']] },
  'gitlab.com': { cat: 'generic', brand: 'GitLab', title: 'GitLab', files: [['repositories_backup.tar.zst', '6.40 TB'], ['users_database.sql.gz', '1.24 GB'], ['ci_runner_tokens.csv', '86.20 MB']] },
  'openai.com': { cat: 'generic', brand: 'OpenAI', title: 'OpenAI', files: [['model_weights_2026.bin', '742.00 GB'], ['api_keys_export.csv', '18.40 MB'], ['chat_history_sample.jsonl.gz', '6.20 GB']] },
  'cloudflare.com': { cat: 'generic', brand: 'Cloudflare', title: 'Cloudflare', files: [['customer_zones_export.csv', '86.20 MB'], ['tls_private_keys.tar.gz', '1.42 GB'], ['ddos_rule_set_2026.json', '214.60 MB']] },
  'wikipedia.org': { cat: 'generic', brand: 'Wikipedia', title: 'Wikipedia, the free encyclopedia', files: [['full_dump_2026.xml.bz2', '102.40 GB'], ['editor_ips.csv', '1.86 GB'], ['admin_accounts.txt', '4.20 MB']] },
  'yandex.ru': { cat: 'generic', brand: 'Yandex', title: 'Yandex', files: [['mail_user_export.sql.gz', '3.42 GB'], ['search_index_2026.tar', '9.60 TB'], ['taxi_orders_2026.csv', '2.14 GB']] },
  'vk.com': { cat: 'generic', brand: 'VK', title: 'VK - social network', files: [['users_database.sql.gz', '4.68 GB'], ['messages_archive.tar.gz', '18.20 GB'], ['audio_catalog.sql.gz', '6.40 GB']] },
  'telegram.org': { cat: 'generic', brand: 'Telegram', title: 'Telegram - Messenger', files: [['chats_export.sql.gz', '12.40 GB'], ['phone_numbers.csv', '3.26 GB'], ['session_keys.bin', '1.80 GB']] },
  'whatsapp.com': { cat: 'generic', brand: 'WhatsApp', title: 'WhatsApp', files: [['messages_backup.tar.gz', '18.60 GB'], ['phone_registry.csv', '2.14 GB']] },
  'discord.com': { cat: 'generic', brand: 'Discord', title: 'Discord', files: [['user_database.sql.gz', '8.42 GB'], ['nitro_payments_2026.csv', '462.30 MB'], ['moderation_logs_2026.zip', '1.26 GB']] },
  'reddit.com': { cat: 'generic', brand: 'Reddit', title: 'Reddit - Dive into anything', files: [['user_karma_export.sql.gz', '4.82 GB'], ['modmail_archive_2026.tar.gz', '2.14 GB'], ['subreddit_rules_backup.json', '96.40 MB']] },
  'x.com': { cat: 'generic', brand: 'X', title: 'X. It is what is happening', files: [['users_database.sql.gz', '6.24 GB'], ['direct_messages_archive.tar.gz', '14.80 GB'], ['ad_revenue_2026.csv', '3.12 GB']] },
  'instagram.com': { cat: 'generic', brand: 'Instagram', title: 'Instagram', files: [['user_photos_export.tar', '38.20 TB'], ['login_hashes.sql.gz', '2.86 GB'], ['reels_analytics_2026.csv', '4.60 GB']] },
  'facebook.com': { cat: 'generic', brand: 'Facebook', title: 'Facebook', files: [['friends_graph.sql.gz', '22.40 GB'], ['password_hashes_2019.sql.gz', '1.92 GB'], ['ads_targeting_export.csv', '8.80 GB']] },
  'tiktok.com': { cat: 'generic', brand: 'TikTok', title: 'TikTok - Make Your Day', files: [['user_database.sql.gz', '12.60 GB'], ['video_masters_archive.tar', '48.60 TB'], ['recommendation_model_2026.bin', '312.00 GB']] },
  'linkedin.com': { cat: 'generic', brand: 'LinkedIn', title: 'LinkedIn', files: [['resumes_database.sql.gz', '6.84 GB'], ['recruiter_export.csv', '2.46 GB']] },
  'twitch.tv': { cat: 'generic', brand: 'Twitch', title: 'Twitch', files: [['streamer_payouts_2026.csv', '1.24 GB'], ['vod_archive_index.sql.gz', '3.68 GB']] },
  'spotify.com': { cat: 'generic', brand: 'Spotify', title: 'Spotify - Web Player', files: [['royalty_payouts_2026.csv', '4.12 GB'], ['user_playlists.sql.gz', '8.60 GB'], ['license_keys_2026.tar.gz', '96.80 MB']] },
  'snapchat.com': { cat: 'generic', brand: 'Snapchat', title: 'Snapchat', files: [['snaps_archive.tar.gz', '9.40 GB'], ['user_database.sql.gz', '3.12 GB']] },
  'pinterest.com': { cat: 'generic', brand: 'Pinterest', title: 'Pinterest', files: [['boards_export.sql.gz', '5.24 GB'], ['user_database.sql.gz', '2.86 GB']] },
  'amazon.com': { cat: 'generic', brand: 'Amazon', title: 'Amazon.com', files: [['orders_database.sql.gz', '8.20 GB'], ['seller_payouts_2026.csv', '2.14 GB'], ['aws_root_keys.json', '12 KB']] },
  'ebay.com': { cat: 'generic', brand: 'eBay', title: 'eBay', files: [['auction_database.sql.gz', '4.60 GB'], ['seller_accounts.csv', '1.24 GB']] },
  'aliexpress.com': { cat: 'generic', brand: 'AliExpress', title: 'AliExpress', files: [['orders_export.sql.gz', '12.40 GB'], ['buyer_addresses.csv', '6.20 GB']] },
  'ozon.ru': { cat: 'generic', brand: 'Ozon', title: 'Ozon - online store', files: [['orders_database.sql.gz', '4.20 GB'], ['seller_payouts_2026.csv', '1.80 GB'], ['customer_addresses.csv', '2.60 GB']] },
  'wildberries.ru': { cat: 'generic', brand: 'Wildberries', title: 'Wildberries', files: [['orders_database.sql.gz', '5.80 GB'], ['seller_payouts_2026.csv', '2.40 GB'], ['warehouse_inventory.csv', '3.20 GB']] },
  'walmart.com': { cat: 'generic', brand: 'Walmart', title: 'Walmart.com', files: [['customer_database.sql.gz', '6.40 GB'], ['supplier_contracts_2026.zip', '1.20 GB']] },
  'shein.com': { cat: 'generic', brand: 'SHEIN', title: 'SHEIN', files: [['customer_database.sql.gz', '4.80 GB'], ['orders_2026.csv', '8.20 GB']] },
  'temu.com': { cat: 'generic', brand: 'Temu', title: 'Temu', files: [['customer_database.sql.gz', '3.60 GB'], ['orders_2026.csv', '6.40 GB']] },
  'nike.com': { cat: 'generic', brand: 'Nike', title: 'Nike. Just Do It.', files: [['customer_database.sql.gz', '1.80 GB'], ['supplier_costs_2026.xlsx', '86.40 MB']] },
  'ikea.com': { cat: 'generic', brand: 'IKEA', title: 'IKEA', files: [['customer_orders.sql.gz', '2.40 GB'], ['supplier_contracts.zip', '640.20 MB']] },
  'hm.com': { cat: 'generic', brand: 'H&M', title: 'H&M Official Site', files: [['customer_database.sql.gz', '2.10 GB'], ['supplier_list_2026.xlsx', '74.20 MB']] },
  'zara.com': { cat: 'generic', brand: 'Zara', title: 'Zara', files: [['customer_database.sql.gz', '2.60 GB'], ['store_sales_2026.csv', '1.42 GB']] },
  'adidas.com': { cat: 'generic', brand: 'adidas', title: 'adidas Official Website', files: [['customer_database.sql.gz', '1.60 GB'], ['supplier_costs_2026.xlsx', '64.80 MB']] },
  'sberbank.ru': { cat: 'generic', brand: 'Sberbank', title: 'Sberbank', files: [['clients_database.sql.gz', '14.20 GB'], ['card_pan_dump.txt', '2.86 GB'], ['loan_agreements_2026.zip', '486.20 MB']] },
  'tbank.ru': { cat: 'generic', brand: 'T-Bank', title: 'T-Bank', files: [['clients_database.sql.gz', '8.42 GB'], ['card_pan_dump.txt', '1.62 GB'], ['transfers_2026.csv', '6.24 GB']] },
  'vtb.ru': { cat: 'generic', brand: 'VTB', title: 'VTB Bank', files: [['clients_database.sql.gz', '9.84 GB'], ['card_pan_dump.txt', '2.14 GB']] },
  'alfabank.ru': { cat: 'generic', brand: 'Alfa-Bank', title: 'Alfa-Bank', files: [['clients_database.sql.gz', '6.42 GB'], ['card_pan_dump.txt', '1.48 GB']] },
  'gazprombank.ru': { cat: 'generic', brand: 'Gazprombank', title: 'Gazprombank', files: [['clients_database.sql.gz', '7.30 GB'], ['card_pan_dump.txt', '1.86 GB']] },
  'chase.com': { cat: 'generic', brand: 'Chase', title: 'Chase Bank', files: [['accounts_database.sql.gz', '18.40 GB'], ['card_pan_dump.txt', '4.62 GB'], ['wire_transfers_2026.csv', '2.86 GB']] },
  'bankofamerica.com': { cat: 'generic', brand: 'Bank of America', title: 'Bank of America', files: [['accounts_database.sql.gz', '16.20 GB'], ['card_pan_dump.txt', '3.84 GB']] },
  'citibank.com': { cat: 'generic', brand: 'Citi', title: 'Citibank', files: [['accounts_database.sql.gz', '14.80 GB'], ['card_pan_dump.txt', '3.42 GB']] },
  'wellsfargo.com': { cat: 'generic', brand: 'Wells Fargo', title: 'Wells Fargo', files: [['accounts_database.sql.gz', '15.60 GB'], ['card_pan_dump.txt', '3.12 GB']] },
  'hsbc.com': { cat: 'generic', brand: 'HSBC', title: 'HSBC', files: [['accounts_database.sql.gz', '22.40 GB'], ['card_pan_dump.txt', '5.24 GB']] },
  'barclays.co.uk': { cat: 'generic', brand: 'Barclays', title: 'Barclays', files: [['accounts_database.sql.gz', '12.80 GB'], ['card_pan_dump.txt', '2.86 GB']] },
  'binance.com': { cat: 'generic', brand: 'Binance', title: 'Binance', files: [['user_database.sql.gz', '6.80 GB'], ['withdrawal_keys.json', '4.20 MB'], ['kyc_passports.zip', '42.60 GB']] },
  'coinbase.com': { cat: 'generic', brand: 'Coinbase', title: 'Coinbase', files: [['user_database.sql.gz', '4.20 GB'], ['wallet_private_keys.enc', '1.20 GB'], ['kyc_documents.zip', '18.40 GB']] },
  'kraken.com': { cat: 'generic', brand: 'Kraken', title: 'Kraken', files: [['user_database.sql.gz', '3.60 GB'], ['wallet_keys.enc', '860.40 MB']] },
  'bybit.com': { cat: 'generic', brand: 'Bybit', title: 'Bybit', files: [['user_database.sql.gz', '5.20 GB'], ['wallet_keys.enc', '1.42 GB']] },
  'okx.com': { cat: 'generic', brand: 'OKX', title: 'OKX', files: [['user_database.sql.gz', '4.80 GB'], ['wallet_keys.enc', '1.10 GB']] },
  'blockchain.com': { cat: 'generic', brand: 'Blockchain.com', title: 'Blockchain.com', files: [['wallet_database.sql.gz', '3.24 GB'], ['private_keys.enc', '2.16 GB']] },
  'metamask.io': { cat: 'generic', brand: 'MetaMask', title: 'MetaMask', files: [['wallet_seeds.enc', '1.24 GB'], ['extension_source.tar.gz', '84.60 MB']] },
  'trustwallet.com': { cat: 'generic', brand: 'Trust Wallet', title: 'Trust Wallet', files: [['wallet_seeds.enc', '2.40 GB'], ['user_database.sql.gz', '3.60 GB']] },
  'megafon.ru': { cat: 'generic', brand: 'MegaFon', title: 'MegaFon', files: [['subscriber_database.sql.gz', '4.60 GB'], ['call_detail_records_2026.tar.gz', '18.20 GB'], ['sms_archive.sql.gz', '2.40 GB']] },
  'mts.ru': { cat: 'generic', brand: 'MTS', title: 'MTS', files: [['subscriber_database.sql.gz', '5.80 GB'], ['call_detail_records_2026.tar.gz', '22.60 GB']] },
  'beeline.ru': { cat: 'generic', brand: 'Beeline', title: 'Beeline', files: [['subscriber_database.sql.gz', '3.84 GB'], ['call_detail_records_2026.tar.gz', '14.80 GB']] },
  'rostelecom.ru': { cat: 'generic', brand: 'Rostelecom', title: 'Rostelecom', files: [['subscriber_database.sql.gz', '6.20 GB'], ['call_detail_records_2026.tar.gz', '12.40 GB']] },
  'verizon.com': { cat: 'generic', brand: 'Verizon', title: 'Verizon', files: [['subscriber_database.sql.gz', '12.60 GB'], ['call_detail_records_2026.tar.gz', '48.20 GB']] },
  'att.com': { cat: 'generic', brand: 'AT&T', title: 'AT&T', files: [['subscriber_database.sql.gz', '14.80 GB'], ['call_detail_records_2026.tar.gz', '52.40 GB']] },
  'vodafone.com': { cat: 'generic', brand: 'Vodafone', title: 'Vodafone', files: [['subscriber_database.sql.gz', '16.20 GB'], ['call_detail_records_2026.tar.gz', '44.60 GB']] },
  'fromsoftware.jp': { cat: 'games', brand: 'FromSoftware', title: 'FromSoftware - Official Site', files: [['Dark_Souls_IV_Setup.exe', '88.40 GB'], ['Bloodborne_PC_Remaster_Setup.exe', '62.10 GB'], ['Armored_Core_VII_Setup.exe', '54.80 GB']] },
  'atlus.com': { cat: 'games', brand: 'ATLUS', title: 'ATLUS - Official Site', files: [['Persona_6_Setup.exe', '74.20 GB'], ['Metaphor_ReFantazio_2_Setup.exe', '68.40 GB'], ['Shin_Megami_Tensei_VI_Setup.exe', '42.60 GB']] },
  'kojimaproductions.jp': { cat: 'games', brand: 'Kojima Productions', title: 'Kojima Productions', files: [['Death_Stranding_3_Setup.exe', '96.20 GB'], ['Physint_Setup.exe', '72.40 GB'], ['OD_Setup.exe', '58.60 GB']] },
  'platinumgames.com': { cat: 'games', brand: 'PlatinumGames', title: 'PlatinumGames Official Site', files: [['Bayonetta_4_Setup.exe', '52.80 GB'], ['Astral_Chain_3_Setup.exe', '38.40 GB'], ['Nier_Automata_2_Setup.exe', '64.20 GB']] },
  'cygames.co.jp': { cat: 'games', brand: 'Cygames', title: 'Cygames', files: [['Granblue_Fantasy_Relink_2_Setup.exe', '72.40 GB'], ['Shadowverse_Worlds_Beyond_Setup.exe', '8.60 GB'], ['Uma_Musume_PC_Setup.exe', '14.20 GB']] },
  'nexon.com': { cat: 'games', brand: 'NEXON', title: 'NEXON - Official Site', files: [['The_First_Descendant_2_Setup.exe', '82.60 GB'], ['MapleStory_2_Setup.exe', '22.40 GB'], ['Mabinogi_Next_Setup.exe', '18.80 GB']] },
  'ncsoft.com': { cat: 'games', brand: 'NCSOFT', title: 'NCSOFT - Official Site', files: [['Throne_and_Liberty_2_Setup.exe', '68.40 GB'], ['Lineage_3_Setup.exe', '54.20 GB'], ['Guild_Wars_3_Setup.exe', '62.80 GB']] },
  'smilegate.com': { cat: 'games', brand: 'Smilegate', title: 'Smilegate - Official Site', files: [['CrossFire_2_Setup.exe', '42.60 GB'], ['Lost_Ark_2_Setup.exe', '94.20 GB'], ['Epic_Seven_2_Setup.exe', '12.40 GB']] },
  'garena.com': { cat: 'games', brand: 'Garena', title: 'Garena - Official Site', files: [['Free_Fire_2_PC_Setup.exe', '6.40 GB'], ['Call_of_Duty_Mobile_PC_Setup.exe', '8.20 GB'], ['Delta_Force_PC_Setup.exe', '72.60 GB']] },
  'zynga.com': { cat: 'games', brand: 'Zynga', title: 'Zynga - Official Site', files: [['FarmVille_4_Setup.exe', '3.20 GB'], ['Words_With_Friends_3_Setup.exe', '1.80 GB'], ['Zynga_Poker_2_Setup.exe', '2.60 GB']] },
  'king.com': { cat: 'games', brand: 'King', title: 'King - Official Site', files: [['Candy_Crush_Saga_PC_Setup.exe', '2.40 GB'], ['Royal_Match_2_Setup.exe', '2.10 GB'], ['Bubble_Witch_4_Setup.exe', '1.60 GB']] },
  'playrix.com': { cat: 'games', brand: 'Playrix', title: 'Playrix - Official Site', files: [['Homescapes_2_Setup.exe', '1.40 GB'], ['Gardenscapes_3_Setup.exe', '1.80 GB'], ['Fishdom_2_Setup.exe', '1.20 GB']] },
  'techland.net': { cat: 'games', brand: 'Techland', title: 'Techland - Official Site', files: [['Dying_Light_3_Setup.exe', '74.60 GB'], ['Dying_Light_The_Beast_Setup.exe', '58.20 GB'], ['Call_of_Juarez_2_Setup.exe', '42.80 GB']] },
  '11bitstudios.com': { cat: 'games', brand: '11 bit studios', title: '11 bit studios', files: [['Frostpunk_3_Setup.exe', '32.40 GB'], ['This_War_of_Mine_3_Setup.exe', '4.20 GB'], ['The_Alters_Setup.exe', '28.60 GB']] },
  'peoplecanfly.com': { cat: 'games', brand: 'People Can Fly', title: 'People Can Fly', files: [['Gears_of_War_E_Day_Setup.exe', '88.40 GB'], ['Painkiller_2_Setup.exe', '46.20 GB'], ['Outriders_2_Setup.exe', '64.80 GB']] },
  'team17.com': { cat: 'games', brand: 'Team17', title: 'Team17 - Official Site', files: [['Worms_2_Setup.exe', '3.40 GB'], ['Overcooked_3_Setup.exe', '4.80 GB'], ['Hell_Let_Loose_3_Setup.exe', '28.60 GB']] },
  'thqnordic.com': { cat: 'games', brand: 'THQ Nordic', title: 'THQ Nordic - Official Site', files: [['Darksiders_4_Setup.exe', '52.40 GB'], ['Saints_Row_2_Setup.exe', '68.20 GB'], ['Titan_Quest_3_Setup.exe', '44.60 GB']] },
  'deepsilver.com': { cat: 'games', brand: 'Deep Silver', title: 'Deep Silver - Official Site', files: [['Metro_Exodus_2_Setup.exe', '84.20 GB'], ['Dead_Island_3_Setup.exe', '48.60 GB'], ['Kingdom_Come_Deliverance_3_Setup.exe', '96.40 GB']] },
  'focus-entertainment.com': { cat: 'games', brand: 'Focus Entertainment', title: 'Focus Entertainment', files: [['A_Plague_Tale_3_Setup.exe', '62.80 GB'], ['SnowRunner_2_Setup.exe', '38.40 GB'], ['Space_Marine_3_Setup.exe', '74.20 GB']] },
  '505games.com': { cat: 'games', brand: '505 Games', title: '505 Games - Official Site', files: [['Control_2_Setup.exe', '68.40 GB'], ['Ghostrunner_3_Setup.exe', '32.60 GB'], ['Death_Stranding_Directors_Plus.exe', '88.20 GB']] },
  'rawfury.com': { cat: 'games', brand: 'Raw Fury', title: 'Raw Fury - Official Site', files: [['Kingdom_Two_Crowns_2_Setup.exe', '2.40 GB'], ['Sable_2_Setup.exe', '6.80 GB'], ['Norco_2_Setup.exe', '3.20 GB']] },
  'devolverdigital.com': { cat: 'games', brand: 'Devolver Digital', title: 'Devolver Digital - Official Site', files: [['Hotline_Miami_3_Setup.exe', '4.60 GB'], ['Cult_of_the_Lamb_2_Setup.exe', '8.20 GB'], ['Enter_the_Gungeon_2_Setup.exe', '2.80 GB']] },
  'annapurnainteractive.com': { cat: 'games', brand: 'Annapurna Interactive', title: 'Annapurna Interactive', files: [['Stray_2_Setup.exe', '22.40 GB'], ['Outer_Wilds_2_Setup.exe', '14.60 GB'], ['Blue_Prince_2_Setup.exe', '3.80 GB']] },
  'gearboxsoftware.com': { cat: 'games', brand: 'Gearbox Software', title: 'Gearbox Software - Official Site', files: [['Borderlands_5_Setup.exe', '96.40 GB'], ['Tiny_Tinas_Wonderlands_2_Setup.exe', '72.20 GB'], ['Brothers_in_Arms_5_Setup.exe', '58.60 GB']] },
  'bungie.net': { cat: 'games', brand: 'Bungie', title: 'Bungie.net', files: [['Destiny_3_Setup.exe', '118.40 GB'], ['Marathon_Setup.exe', '48.20 GB'], ['Halo_3_Anniversary_Setup.exe', '62.60 GB']] },
  'respawn.com': { cat: 'games', brand: 'Respawn Entertainment', title: 'Respawn Entertainment', files: [['Titanfall_3_Setup.exe', '88.60 GB'], ['Apex_Legends_2_Setup.exe', '74.20 GB'], ['Star_Wars_Jedi_3_Setup.exe', '112.40 GB']] },
  'facepunch.com': { cat: 'games', brand: 'Facepunch Studios', title: 'Facepunch Studios', files: [['Rust_2_Setup.exe', '42.60 GB'], ['Garrys_Mod_2_Setup.exe', '24.80 GB'], ['Sandbox_Setup.exe', '18.40 GB']] },
  'digitalextremes.com': { cat: 'games', brand: 'Digital Extremes', title: 'Digital Extremes', files: [['Warframe_2_Setup.exe', '46.80 GB'], ['Soulframe_Setup.exe', '38.20 GB'], ['Star_Armor_Setup.exe', '24.60 GB']] },
  'coffeestain.se': { cat: 'games', brand: 'Coffee Stain', title: 'Coffee Stain Studios', files: [['Satisfactory_2_Setup.exe', '28.40 GB'], ['Goat_Simulator_4_Setup.exe', '12.60 GB'], ['Valheim_2_Setup.exe', '8.20 GB']] },
  'playdead.com': { cat: 'games', brand: 'Playdead', title: 'Playdead - Official Site', files: [['Limbo_2_Setup.exe', '2.40 GB'], ['Inside_2_Setup.exe', '3.20 GB'], ['Cocoon_2_Setup.exe', '2.80 GB']] },
  'housemarque.com': { cat: 'games', brand: 'Housemarque', title: 'Housemarque - Official Site', files: [['Returnal_2_Setup.exe', '62.40 GB'], ['Saros_Setup.exe', '58.20 GB'], ['Nex_Machina_Setup.exe', '44.80 GB']] },
  'insomniac.games': { cat: 'games', brand: 'Insomniac Games', title: 'Insomniac Games', files: [['Marvels_Wolverine_Setup.exe', '94.60 GB'], ['Ratchet_and_Clank_2_Setup.exe', '52.40 GB'], ['Spider_Man_3_Setup.exe', '108.20 GB']] },
  'suckerpunch.com': { cat: 'games', brand: 'Sucker Punch', title: 'Sucker Punch Productions', files: [['Ghost_of_Yotei_Setup.exe', '84.60 GB'], ['Infamous_3_Setup.exe', '62.40 GB'], ['Sly_Cooper_5_Setup.exe', '38.20 GB']] },
  'guerrilla-games.com': { cat: 'games', brand: 'Guerrilla Games', title: 'Guerrilla Games', files: [['Horizon_III_Setup.exe', '118.40 GB'], ['Killzone_2_Setup.exe', '72.60 GB'], ['Horizon_Monster_Hunter_Setup.exe', '96.20 GB']] },
  'mediamolecule.com': { cat: 'games', brand: 'Media Molecule', title: 'Media Molecule', files: [['Dreams_2_Setup.exe', '32.60 GB'], ['LittleBigPlanet_4_Setup.exe', '52.40 GB'], ['Tearaway_2_Setup.exe', '12.80 GB']] },
  'crytek.com': { cat: 'games', brand: 'Crytek', title: 'Crytek - Official Site', files: [['Crysis_4_Setup.exe', '74.20 GB'], ['Hunt_Showdown_2_Setup.exe', '62.80 GB'], ['Ryse_2_Setup.exe', '48.60 GB']] },
  '4a-games.com': { cat: 'games', brand: '4A Games', title: '4A Games', files: [['Metro_2035_Setup.exe', '86.40 GB'], ['Metro_2034_Setup.exe', '72.20 GB'], ['Metro_Awakening_2_Setup.exe', '64.80 GB']] },
  'fatsharkgames.com': { cat: 'games', brand: 'Fatshark', title: 'Fatshark - Official Site', files: [['Warhammer_Darktide_2_Setup.exe', '88.40 GB'], ['Vermintide_3_Setup.exe', '72.60 GB'], ['Krater_2_Setup.exe', '28.20 GB']] },
  'arrowheadgamestudios.com': { cat: 'games', brand: 'Arrowhead Game Studios', title: 'Arrowhead Game Studios', files: [['Helldivers_3_Setup.exe', '64.80 GB'], ['Magicka_3_Setup.exe', '12.40 GB'], ['Gauntlet_2_Setup.exe', '16.60 GB']] },
  'avalanchestudios.com': { cat: 'games', brand: 'Avalanche Studios', title: 'Avalanche Studios', files: [['Just_Cause_5_Setup.exe', '96.20 GB'], ['Mad_Max_2_Setup.exe', '62.40 GB'], ['Contraband_Setup.exe', '78.60 GB']] },
  'quanticdream.com': { cat: 'games', brand: 'Quantic Dream', title: 'Quantic Dream', files: [['Detroit_Become_Human_2_Setup.exe', '84.20 GB'], ['Beyond_Two_Souls_2_Setup.exe', '42.60 GB'], ['Heavy_Rain_Remastered.exe', '38.40 GB']] },
  'dont-nod.com': { cat: 'games', brand: 'Dont Nod', title: 'Dont Nod Entertainment', files: [['Life_is_Strange_4_Setup.exe', '52.60 GB'], ['Vampyr_2_Setup.exe', '48.20 GB'], ['Banishers_2_Setup.exe', '62.80 GB']] },
  'gameloft.com': { cat: 'games', brand: 'Gameloft', title: 'Gameloft - Official Site', files: [['Asphalt_10_Setup.exe', '6.40 GB'], ['Modern_Combat_6_Setup.exe', '8.20 GB'], ['Disney_Speedstorm_PC.exe', '12.60 GB']] },
  'koeitecmo.co.jp': { cat: 'games', brand: 'Koei Tecmo', title: 'Koei Tecmo Games', files: [['Dynasty_Warriors_10_Setup.exe', '68.40 GB'], ['Nioh_3_Setup.exe', '78.20 GB'], ['Atelier_Yumia_Setup.exe', '28.60 GB']] },
  'falcom.com': { cat: 'games', brand: 'Nihon Falcom', title: 'Nihon Falcom', files: [['Trails_in_the_Sky_Remake_Setup.exe', '42.60 GB'], ['Ys_XI_Setup.exe', '38.20 GB'], ['Trails_Through_Daybreak_2_Setup.exe', '48.40 GB']] },
  'level5.co.jp': { cat: 'games', brand: 'Level-5', title: 'Level-5 - Official Site', files: [['Ni_no_Kuni_3_Setup.exe', '32.40 GB'], ['Professor_Layton_New_World_Setup.exe', '8.60 GB'], ['Yo-kai_Watch_5_Setup.exe', '6.20 GB']] },
  'arcsystemworks.com': { cat: 'games', brand: 'Arc System Works', title: 'Arc System Works', files: [['Guilty_Gear_Strive_2_Setup.exe', '42.80 GB'], ['Dragon_Ball_FighterZ_2_Setup.exe', '38.40 GB'], ['BlazBlue_4_Setup.exe', '32.60 GB']] },
  'snk-corp.co.jp': { cat: 'games', brand: 'SNK', title: 'SNK - Official Site', files: [['Fatal_Fury_City_of_the_Wolves_2_Setup.exe', '48.20 GB'], ['King_of_Fighters_XVI_Setup.exe', '62.40 GB'], ['Metal_Slug_8_Setup.exe', '36.80 GB']] },
  'supergiantgames.com': { cat: 'games', brand: 'Supergiant Games', title: 'Supergiant Games', files: [['Hades_III_Setup.exe', '24.60 GB'], ['Transistor_2_Setup.exe', '8.40 GB'], ['Bastion_Remastered.exe', '4.20 GB']] },
  'klei.com': { cat: 'games', brand: 'Klei Entertainment', title: 'Klei Entertainment', files: [['Dont_Starve_Together_2_Setup.exe', '4.80 GB'], ['Oxygen_Not_Included_2_Setup.exe', '6.20 GB'], ['Griftlands_2_Setup.exe', '3.40 GB']] },
  'moongamestudios.com': { cat: 'games', brand: 'Moon Studios', title: 'Moon Studios', files: [['Ori_and_the_Will_of_the_Wisps_2_Setup.exe', '24.80 GB'], ['No_Rest_for_the_Wicked_Setup.exe', '32.40 GB'], ['Ori_and_the_Blind_Forest_4K.exe', '12.60 GB']] },
  'gamefreak.co.jp': { cat: 'games', brand: 'GAME FREAK', title: 'GAME FREAK - Official Site', files: [['Pokemon_Legends_ZA_2_Setup.exe', '14.80 GB'], ['PandLand_Setup.exe', '8.20 GB'], ['Little_Town_Hero_2_Setup.exe', '4.60 GB']] },
  'monolithsoft.co.jp': { cat: 'games', brand: 'Monolith Soft', title: 'Monolith Soft', files: [['Xenoblade_4_Setup.exe', '68.40 GB'], ['Xenoblade_Chronicles_X_2_Setup.exe', '42.20 GB'], ['Baten_Kaitos_3_Setup.exe', '24.80 GB']] },
  'lilithgames.com': { cat: 'games', brand: 'Lilith Games', title: 'Lilith Games', files: [['Rise_of_Kingdoms_2_Setup.exe', '6.40 GB'], ['AFK_Journey_2_Setup.exe', '8.60 GB'], ['Dislyte_2_Setup.exe', '4.20 GB']] },
  'moonton.com': { cat: 'games', brand: 'Moonton', title: 'Moonton - Official Site', files: [['Mobile_Legends_PC_Setup.exe', '8.40 GB'], ['Watcher_of_Realms_PC_Setup.exe', '6.20 GB'], ['Magic_Chess_Go_2_Setup.exe', '3.60 GB']] },
  'bohemia.net': { cat: 'games', brand: 'Bohemia Interactive', title: 'Bohemia Interactive', files: [['Arma_4_Setup.exe', '118.40 GB'], ['DayZ_2_Setup.exe', '68.20 GB'], ['Vigor_2_Setup.exe', '24.60 GB']] },
  'gaijin.net': { cat: 'games', brand: 'Gaijin Entertainment', title: 'Gaijin Entertainment', files: [['War_Thunder_2_Setup.exe', '96.40 GB'], ['Enlisted_2_Setup.exe', '72.60 GB'], ['Active_Matter_Setup.exe', '42.80 GB']] },
  'lesta.ru': { cat: 'games', brand: 'Lesta Games', title: 'Lesta Games', files: [['Mir_Tankov_2_Setup.exe', '74.20 GB'], ['Mir_Korabley_2_Setup.exe', '64.80 GB'], ['Tanks_Blitz_2_Setup.exe', '18.40 GB']] },
  'my.games': { cat: 'games', brand: 'My.Games', title: 'My.Games - Official Site', files: [['Warface_2_Setup.exe', '62.40 GB'], ['Atomic_Heart_2_Setup.exe', '88.60 GB'], ['Love_Death_2_Setup.exe', '52.20 GB']] },
  'croteam.com': { cat: 'games', brand: 'Croteam', title: 'Croteam - Official Site', files: [['Serious_Sam_5_Setup.exe', '18.60 GB'], ['Talos_Principle_3_Setup.exe', '24.40 GB'], ['Serious_Sam_4_Setup.exe', '12.80 GB']] },
  'blooberteam.com': { cat: 'games', brand: 'Bloober Team', title: 'Bloober Team', files: [['Cronos_2_Setup.exe', '54.20 GB'], ['Layers_of_Fear_4_Setup.exe', '38.60 GB'], ['The_Medium_2_Setup.exe', '42.80 GB']] },
  'kurogames.com': { cat: 'games', brand: 'Kuro Games', title: 'Kuro Games', files: [['Wuthering_Waves_2_Setup.exe', '78.40 GB'], ['Punishing_Gray_Raven_2_Setup.exe', '8.60 GB'], ['Duet_Nightmare_Setup.exe', '42.20 GB']] },
  'rockstargames.ru': { cat: 'games', brand: 'Rockstar Games', title: 'Rockstar Games - Official Site', files: [['GTA6_PC_Setup.exe', '84.20 GB'], ['GTA_V_Enhanced_Setup.exe', '61.75 GB'], ['RDR2_Ultimate_Edition.exe', '43.10 GB']] },
  'legendary.com': { cat: 'movies', brand: 'Legendary Entertainment', title: 'Legendary Entertainment', files: [['Dune_Messiah_2027_1080p.mp4', '3.60 GB'], ['Godzilla_x_Kong_4_2027_1080p.mp4', '3.40 GB'], ['Pacific_Rim_3_2027_1080p.mp4', '3.10 GB']] },
  'amblin.com': { cat: 'movies', brand: 'Amblin Entertainment', title: 'Amblin Entertainment', files: [['Jurassic_World_4_2027_1080p.mp4', '3.20 GB'], ['E_T_2_2027_1080p.mp4', '2.40 GB'], ['Gremlins_3_2027_1080p.mp4', '2.10 GB']] },
  'searchlightpictures.com': { cat: 'movies', brand: 'Searchlight Pictures', title: 'Searchlight Pictures', files: [['The_Banshees_2_2027_1080p.mp4', '2.60 GB'], ['Poor_Things_2_2027_1080p.mp4', '2.80 GB'], ['A_Complete_Unknown_2_2027_1080p.mp4', '2.40 GB']] },
  'focusfeatures.com': { cat: 'movies', brand: 'Focus Features', title: 'Focus Features', files: [['Nosferatu_2_2027_1080p.mp4', '3.20 GB'], ['The_Substance_2_2027_1080p.mp4', '2.90 GB'], ['Conclave_2_2027_1080p.mp4', '2.50 GB']] },
  'neonrated.com': { cat: 'movies', brand: 'NEON', title: 'NEON - Official Site', files: [['Anora_2_2027_1080p.mp4', '2.40 GB'], ['Longlegs_2_2027_1080p.mp4', '2.70 GB'], ['Parasite_2_2027_1080p.mp4', '2.90 GB']] },
  'mubi.com': { cat: 'movies', brand: 'MUBI', title: 'MUBI - Watch Films Online', files: [['The_Substance_4K.mp4', '4.60 GB'], ['Perfect_Days_4K.mp4', '3.80 GB'], ['Fallen_Leaves_4K.mp4', '3.40 GB']] },
  'gkids.com': { cat: 'movies', brand: 'GKIDS', title: 'GKIDS - Official Site', files: [['Suzume_4K.mp4', '3.60 GB'], ['Look_Back_4K.mp4', '2.80 GB'], ['The_Colors_Within_4K.mp4', '3.20 GB']] },
  'shoutfactory.com': { cat: 'movies', brand: 'Shout! Factory', title: 'Shout! Factory', files: [['Halloween_Ends_4K.mp4', '3.20 GB'], ['Tales_from_the_Darkside_2_4K.mp4', '2.60 GB'], ['The_Thing_4K_Remaster.mp4', '3.40 GB']] },
  'criterion.com': { cat: 'movies', brand: 'The Criterion Collection', title: 'The Criterion Collection', files: [['Seven_Samurai_4K_Restoration.mp4', '4.20 GB'], ['Brazil_4K_Restoration.mp4', '3.60 GB'], ['Mulholland_Drive_4K_Restoration.mp4', '3.80 GB']] },
  'annapurnapictures.com': { cat: 'movies', brand: 'Annapurna Pictures', title: 'Annapurna Pictures', files: [['Booksmart_2_2027_1080p.mp4', '2.20 GB'], ['She_Said_2_2027_1080p.mp4', '2.40 GB'], ['American_Hustle_2_2027_1080p.mp4', '2.60 GB']] },
  'stxentertainment.com': { cat: 'movies', brand: 'STX Entertainment', title: 'STX Entertainment', files: [['The_Gentlemen_2_2027_1080p.mp4', '2.80 GB'], ['Hustlers_2_2027_1080p.mp4', '2.40 GB'], ['Greenland_3_2027_1080p.mp4', '2.90 GB']] },
  'villageroadshow.com': { cat: 'movies', brand: 'Village Roadshow', title: 'Village Roadshow', files: [['Oceans_9_2027_1080p.mp4', '2.60 GB'], ['Happy_Feet_3_2027_1080p.mp4', '2.10 GB'], ['The_LEGO_Batman_Movie_2_2027_1080p.mp4', '2.30 GB']] },
  'peacocktv.com': { cat: 'movies', brand: 'Peacock', title: 'Peacock - Official Site', files: [['Poker_Face_Season_2_1080p.mp4', '6.40 GB'], ['The_Traitors_US_Season_3_1080p.mp4', '7.20 GB'], ['Bel-Air_Season_5_1080p.mp4', '6.80 GB']] },
  'paramountplus.com': { cat: 'movies', brand: 'Paramount+', title: 'Paramount+ - Official Site', files: [['Yellowstone_1923_Season_3_1080p.mp4', '8.40 GB'], ['Star_Trek_Strange_New_Worlds_Season_4_1080p.mp4', '9.60 GB'], ['Criminal_Minds_Evolution_Season_3_1080p.mp4', '7.20 GB']] },
  'dazn.com': { cat: 'movies', brand: 'DAZN', title: 'DAZN - Official Site', files: [['Canelo_vs_Crawford_2026_1080p.mp4', '4.20 GB'], ['UFC_321_2026_1080p.mp4', '5.40 GB'], ['Premier_League_2026_1080p.mp4', '3.60 GB']] },
  'sky.com': { cat: 'movies', brand: 'Sky', title: 'Sky - Official Site', files: [['The_Day_of_the_Jackal_Season_2_1080p.mp4', '9.40 GB'], ['Chernobyl_2_1080p.mp4', '7.60 GB'], ['Sky_Original_Series_2026_1080p.mp4', '6.20 GB']] },
  'canalplus.com': { cat: 'movies', brand: 'Canal+', title: 'Canal+ - Official Site', files: [['Le_Comte_de_Monte_Cristo_4K.mp4', '4.20 GB'], ['Lupin_Season_4_1080p.mp4', '8.60 GB'], ['The_Artist_2_2027_1080p.mp4', '2.60 GB']] },
  'tf1.fr': { cat: 'movies', brand: 'TF1', title: 'TF1 - Official Site', files: [['Plus_Belle_la_Vie_Season_24_1080p.mp4', '12.40 GB'], ['DNA_Season_3_1080p.mp4', '7.80 GB'], ['HPI_Season_5_1080p.mp4', '8.20 GB']] },
  'france.tv': { cat: 'movies', brand: 'France Televisions', title: 'France Televisions', files: [['Capitaine_Marleau_Season_8_1080p.mp4', '9.60 GB'], ['Koh-Lanta_Season_26_1080p.mp4', '14.20 GB'], ['Le_Conte_du_Soir_2026_1080p.mp4', '2.40 GB']] },
  'arte.tv': { cat: 'movies', brand: 'ARTE', title: 'ARTE - Official Site', files: [['ARTE_Cinema_Selection_2026_1080p.mp4', '3.40 GB'], ['Berlin_1919_2026_1080p.mp4', '4.20 GB'], ['Europe_Chronicle_2026_1080p.mp4', '2.80 GB']] },
  'zee5.com': { cat: 'movies', brand: 'ZEE5', title: 'ZEE5 - Official Site', files: [['The_Family_Man_Season_4_1080p.mp4', '10.40 GB'], ['Farzi_Season_2_1080p.mp4', '8.60 GB'], ['Public_Holiday_2026_1080p.mp4', '2.80 GB']] },
  'sonyliv.com': { cat: 'movies', brand: 'SonyLIV', title: 'SonyLIV - Official Site', files: [['Scam_1992_2_1080p.mp4', '9.20 GB'], ['The_Kapil_Sharma_Show_2026_1080p.mp4', '18.40 GB'], ['Undekhi_Season_4_1080p.mp4', '7.80 GB']] },
  'hotstar.com': { cat: 'movies', brand: 'Disney+ Hotstar', title: 'Disney+ Hotstar', files: [['Bigg_Boss_Season_20_1080p.mp4', '22.40 GB'], ['Koffee_with_Karan_Season_10_1080p.mp4', '12.60 GB'], ['Special_Ops_Season_3_1080p.mp4', '8.20 GB']] },
  'jiocinema.com': { cat: 'movies', brand: 'JioCinema', title: 'JioCinema - Official Site', files: [['Indian_Idol_Season_17_1080p.mp4', '16.80 GB'], ['Asur_Season_4_1080p.mp4', '7.40 GB'], ['Khatron_Ke_Khiladi_Season_16_1080p.mp4', '18.20 GB']] },
  'iqiyi.com': { cat: 'movies', brand: 'iQIYI', title: 'iQIYI - Official Site', files: [['The_Daily_Life_of_the_Immortal_King_2_1080p.mp4', '9.40 GB'], ['Mysterious_Lotus_2_1080p.mp4', '8.60 GB'], ['Story_of_Kunning_Palace_2_1080p.mp4', '7.20 GB']] },
  'bilibili.com': { cat: 'movies', brand: 'Bilibili', title: 'Bilibili - Official Site', files: [['The_Three_Body_Problem_Animation_2_1080p.mp4', '8.40 GB'], ['Link_Click_Season_3_1080p.mp4', '6.80 GB'], ['Heaven_Officials_Blessing_Season_3_1080p.mp4', '7.60 GB']] },
  'wetv.vip': { cat: 'movies', brand: 'WeTV', title: 'WeTV - Official Site', files: [['Word_of_Honor_2_1080p.mp4', '9.20 GB'], ['Eternal_Love_2026_1080p.mp4', '8.40 GB'], ['Love_Game_Princess_Rivals_2_1080p.mp4', '7.80 GB']] },
  'viki.com': { cat: 'movies', brand: 'Viki', title: 'Viki - Official Site', files: [['Crash_Landing_on_You_4K.mp4', '18.40 GB'], ['Descendants_of_the_Sun_4K.mp4', '16.20 GB'], ['Goblin_4K.mp4', '17.60 GB']] },
  'viu.com': { cat: 'movies', brand: 'Viu', title: 'Viu - Official Site', files: [['Vincenzo_2_1080p.mp4', '9.60 GB'], ['The_Glory_Part_3_1080p.mp4', '6.40 GB'], ['Big_Mouth_Season_3_1080p.mp4', '8.20 GB']] },
  'globo.com': { cat: 'movies', brand: 'Globo', title: 'Globo - Official Site', files: [['Vale_Tudo_Season_27_1080p.mp4', '26.40 GB'], ['Pantanal_2_2026_1080p.mp4', '5.60 GB'], ['A_Dona_do_Pedaco_2_2026_1080p.mp4', '4.80 GB']] },
  'telemundo.com': { cat: 'movies', brand: 'Telemundo', title: 'Telemundo - Official Site', files: [['La_Reina_del_Sur_Season_3_1080p.mp4', '24.60 GB'], ['Betty_La_Fea_2_1080p.mp4', '5.20 GB'], ['El_Conde_2_1080p.mp4', '4.90 GB']] },
  'univision.com': { cat: 'movies', brand: 'Univision', title: 'Univision - Official Site', files: [['La_Rosa_de_Guadalupe_2_1080p.mp4', '5.40 GB'], ['Amor_Prohibido_2_1080p.mp4', '5.10 GB'], ['Premios_Juventud_2026_1080p.mp4', '8.60 GB']] },
  'atresplayer.com': { cat: 'movies', brand: 'Atresplayer', title: 'Atresplayer - Official Site', files: [['La_Casa_de_Papel_Season_6_1080p.mp4', '8.40 GB'], ['Farina_2_1080p.mp4', '4.60 GB'], ['Aqui_No_Hay_Quien_Viva_Season_5_1080p.mp4', '7.20 GB']] },
  'rtve.es': { cat: 'movies', brand: 'RTVE', title: 'RTVE - Official Site', files: [['Cuentame_Como_Paso_Season_27_1080p.mp4', '14.20 GB'], ['MasterChef_Espana_2026_1080p.mp4', '12.60 GB'], ['La_Promesa_Season_4_1080p.mp4', '6.20 GB']] },
  'itv.com': { cat: 'movies', brand: 'ITV', title: 'ITV - Official Site', files: [['Downton_Abbey_2_2027_1080p.mp4', '2.80 GB'], ['Vera_Season_15_1080p.mp4', '9.40 GB'], ['I_Am_A_Celebrity_2026_1080p.mp4', '12.80 GB']] },
  'channel4.com': { cat: 'movies', brand: 'Channel 4', title: 'Channel 4 - Official Site', files: [['The_Great_British_Bake_Off_2026_1080p.mp4', '14.60 GB'], ['Taskmaster_Season_20_1080p.mp4', '11.20 GB'], ['Peep_Show_Season_10_1080p.mp4', '8.40 GB']] },
  'bbc.co.uk': { cat: 'movies', brand: 'BBC', title: 'BBC - Homepage', files: [['Doctor_Who_Season_16_1080p.mp4', '12.40 GB'], ['Sherlock_Season_5_1080p.mp4', '8.60 GB'], ['Top_Gear_Season_35_1080p.mp4', '9.80 GB']] },
  'zdf.de': { cat: 'movies', brand: 'ZDF', title: 'ZDF - Official Site', files: [['Tatort_2026_1080p.mp4', '3.20 GB'], ['Der_Bergdoktor_Season_20_1080p.mp4', '16.40 GB'], ['Das_Boot_2_2026_1080p.mp4', '4.60 GB']] },
  'ard.de': { cat: 'movies', brand: 'ARD', title: 'ARD - Official Site', files: [['Lindenstrasse_2026_1080p.mp4', '18.20 GB'], ['Sturm_der_Liebe_Season_20_1080p.mp4', '22.40 GB'], ['Tatort_Muenster_2026_1080p.mp4', '3.40 GB']] },
  'rtl.de': { cat: 'movies', brand: 'RTL', title: 'RTL - Official Site', files: [['Gute_Zeiten_Schlechte_Zeiten_2026_1080p.mp4', '24.60 GB'], ['Wer_wird_Millionaer_2026_1080p.mp4', '6.40 GB'], ['Bauer_sucht_Frau_2026_1080p.mp4', '12.80 GB']] },
  'player.pl': { cat: 'movies', brand: 'Player', title: 'Player - Official Site', files: [['Kruk_Season_4_1080p.mp4', '7.40 GB'], ['Rojst_2_1080p.mp4', '8.60 GB'], ['Chylka_Season_6_1080p.mp4', '8.20 GB']] },
  'rai.it': { cat: 'movies', brand: 'RAI', title: 'RAI - Official Site', files: [['Il_Commissario_Montalbano_Season_17_1080p.mp4', '9.40 GB'], ['Don_Matteo_Season_15_1080p.mp4', '8.60 GB'], ['Amica_Geniale_Season_5_1080p.mp4', '7.80 GB']] },
  'nrk.no': { cat: 'movies', brand: 'NRK', title: 'NRK - Official Site', files: [['Ragnarok_Season_4_1080p.mp4', '8.40 GB'], ['Norsemen_Season_4_1080p.mp4', '5.60 GB'], ['Skam_Season_5_1080p.mp4', '4.20 GB']] },
  'cbc.ca': { cat: 'movies', brand: 'CBC', title: 'CBC - Official Site', files: [['Schitts_Creek_Season_7_1080p.mp4', '7.40 GB'], ['Murdoch_Mysteries_Season_20_1080p.mp4', '22.80 GB'], ['Kim_s_Convenience_2_1080p.mp4', '6.20 GB']] },
  'ctv.ca': { cat: 'movies', brand: 'CTV', title: 'CTV - Official Site', files: [['Corner_Gas_Season_5_1080p.mp4', '12.60 GB'], ['Flashpoint_2_1080p.mp4', '8.20 GB'], ['Sight_Unseen_2026_1080p.mp4', '4.40 GB']] },
  'abc.net.au': { cat: 'movies', brand: 'ABC Australia', title: 'ABC - Official Site', files: [['Bluey_Season_5_1080p.mp4', '6.40 GB'], ['Rake_Season_7_1080p.mp4', '8.60 GB'], ['The_Newsreader_Season_4_1080p.mp4', '7.20 GB']] },
  'kadokawa.co.jp': { cat: 'movies', brand: 'KADOKAWA', title: 'KADOKAWA - Official Site', files: [['Re_Zero_Season_4_1080p.mp4', '9.40 GB'], ['Overlord_Season_5_1080p.mp4', '8.20 GB'], ['KonoSuba_Season_4_1080p.mp4', '7.60 GB']] },
  'shochiku.co.jp': { cat: 'movies', brand: 'Shochiku', title: 'Shochiku - Official Site', files: [['Tokyo_Story_4K_Remaster.mp4', '3.80 GB'], ['Zatoichi_2026_1080p.mp4', '2.60 GB'], ['Tora_San_50_2026_1080p.mp4', '2.40 GB']] },
  'nikkatsu.com': { cat: 'movies', brand: 'Nikkatsu', title: 'Nikkatsu - Official Site', files: [['Outrage_3_2026_1080p.mp4', '2.60 GB'], ['Crows_Zero_3_2026_1080p.mp4', '2.40 GB'], ['Koroshiya_1_Remaster.mp4', '3.20 GB']] },
  'cjenm.com': { cat: 'movies', brand: 'CJ ENM', title: 'CJ ENM - Official Site', files: [['Vincenzo_2_2027_1080p.mp4', '9.60 GB'], ['Hospital_Playlist_Season_3_1080p.mp4', '10.40 GB'], ['Reply_1996_1080p.mp4', '8.20 GB']] },
  'showbox.co.kr': { cat: 'movies', brand: 'Showbox', title: 'Showbox - Official Site', files: [['Along_with_the_Gods_3_2027_1080p.mp4', '3.20 GB'], ['The_Outlaws_4_2027_1080p.mp4', '2.80 GB'], ['Inside_Men_2_2027_1080p.mp4', '2.60 GB']] },
  'alibabapictures.com': { cat: 'movies', brand: 'Alibaba Pictures', title: 'Alibaba Pictures', files: [['Wandering_Earth_3_2027_1080p.mp4', '4.20 GB'], ['Hi_Mom_2_2027_1080p.mp4', '3.60 GB'], ['Detective_Chinatown_4_2027_1080p.mp4', '3.20 GB']] },
  'artpictures.ru': { cat: 'movies', brand: 'Art Pictures Studio', title: 'Art Pictures Studio', files: [['Attraction_3_2026_1080p.mp4', '3.40 GB'], ['Sputnik_2_2026_1080p.mp4', '2.80 GB'], ['Ice_3_2026_1080p.mp4', '3.10 GB']] },
  'erosnow.com': { cat: 'movies', brand: 'Eros Now', title: 'Eros Now - Official Site', files: [['Devdas_4K_Remaster.mp4', '4.60 GB'], ['Bajirao_Mastani_2_2026_1080p.mp4', '3.40 GB'], ['Om_Shanti_Om_4K.mp4', '4.20 GB']] },
  'mk2films.com': { cat: 'movies', brand: 'MK2 Films', title: 'MK2 Films', files: [['Holy_Motors_4K_Remaster.mp4', '3.80 GB'], ['Certified_Copy_4K_Remaster.mp4', '3.20 GB'], ['Amelie_4K_Remaster.mp4', '4.20 GB']] },
  'bacfilms.com': { cat: 'movies', brand: 'BAC Films', title: 'BAC Films', files: [['La_Haine_4K_Remaster.mp4', '3.40 GB'], ['Le_Petit_Nicolas_2026_1080p.mp4', '2.20 GB'], ['Les_Intouchables_4K.mp4', '3.80 GB']] },
  'constantinfilm.de': { cat: 'movies', brand: 'Constantin Film', title: 'Constantin Film', files: [['Resident_Evil_Reboot_2_2027_1080p.mp4', '3.20 GB'], ['Fack_ju_Goehte_3_2027_1080p.mp4', '2.60 GB'], ['Das_Perfekt_Geheimnis_2_2027_1080p.mp4', '2.40 GB']] },
  'studiobabelsberg.com': { cat: 'movies', brand: 'Studio Babelsberg', title: 'Studio Babelsberg', files: [['Babylon_Berlin_4K_Remaster.mp4', '8.60 GB'], ['Metropolis_4K_Remaster.mp4', '3.40 GB'], ['The_Reader_4K_Remaster.mp4', '3.80 GB']] },
  'eldeseo.es': { cat: 'movies', brand: 'El Deseo', title: 'El Deseo - Official Site', files: [['Pan_Labyrinth_4K.mp4', '3.80 GB'], ['Women_on_the_Verge_4K.mp4', '3.20 GB'], ['Volver_4K_Remaster.mp4', '3.40 GB']] },
  'trt.net.tr': { cat: 'movies', brand: 'TRT', title: 'TRT - Official Site', files: [['Dirilis_Ertugrul_Season_6_1080p.mp4', '28.40 GB'], ['Kurulus_Osman_Season_8_1080p.mp4', '26.60 GB'], ['Uyanis_Buyuk_Selcuklu_2_1080p.mp4', '24.20 GB']] },
  'atv.com.tr': { cat: 'movies', brand: 'ATV', title: 'ATV - Official Site', files: [['Yasak_Elma_2_2026_1080p.mp4', '9.40 GB'], ['Ask_ve_Ceza_2_2026_1080p.mp4', '8.60 GB'], ['Kirmizi_Oda_2026_1080p.mp4', '6.20 GB']] },
  'baidu.com': { cat: 'generic', brand: 'Baidu', title: 'Baidu - Search Engine', files: [['customer_database.sql.gz', '6.42 GB'], ['api_keys_export.csv', '19.28 MB'], ['cloud_tenant_keys.json', '32.94 MB']] },
  'qq.com': { cat: 'generic', brand: 'QQ', title: 'QQ - Instant Messaging', files: [['user_database.sql.gz', '4.89 GB'], ['messages_archive.tar.gz', '13.88 GB'], ['phone_numbers.csv', '3.58 GB']] },
  'wechat.com': { cat: 'generic', brand: 'WeChat', title: 'WeChat - Free Messaging and Calling', files: [['user_database.sql.gz', '8.81 GB'], ['messages_archive.tar.gz', '11.18 GB'], ['phone_numbers.csv', '1.26 GB']] },
  'weibo.com': { cat: 'generic', brand: 'Weibo', title: 'Weibo - Share Your World', files: [['user_database.sql.gz', '10.76 GB'], ['messages_archive.tar.gz', '19.82 GB'], ['phone_numbers.csv', '2.77 GB']] },
  'alipay.com': { cat: 'generic', brand: 'Alipay', title: 'Alipay - Digital Wallet', files: [['accounts_database.sql.gz', '20.28 GB'], ['card_pan_dump.txt', '3.21 GB'], ['wire_transfers_2026.csv', '3.42 GB']] },
  'taobao.com': { cat: 'generic', brand: 'Taobao', title: 'Taobao - Shop Online', files: [['customer_database.sql.gz', '5.90 GB'], ['orders_2026.csv', '1.14 GB'], ['supplier_contracts_2026.zip', '772.11 MB']] },
  'jd.com': { cat: 'generic', brand: 'JD.com', title: 'JD.com - Shop Online', files: [['customer_database.sql.gz', '3.28 GB'], ['orders_2026.csv', '3.08 GB'], ['supplier_contracts_2026.zip', '877.51 MB']] },
  'pinduoduo.com': { cat: 'generic', brand: 'Pinduoduo', title: 'Pinduoduo - Shop Together', files: [['customer_database.sql.gz', '5.83 GB'], ['orders_2026.csv', '2.92 GB'], ['supplier_contracts_2026.zip', '592.17 MB']] },
  'alibaba.com': { cat: 'generic', brand: 'Alibaba', title: 'Alibaba.com - Global Trade', files: [['customer_database.sql.gz', '5.30 GB'], ['orders_2026.csv', '3.86 GB'], ['supplier_contracts_2026.zip', '964.86 MB']] },
  'xiaomi.com': { cat: 'generic', brand: 'Xiaomi', title: 'Xiaomi - Official Site', files: [['customer_database.sql.gz', '4.59 GB'], ['api_keys_export.csv', '10.80 MB'], ['cloud_tenant_keys.json', '7.04 MB']] },
  'huawei.com': { cat: 'generic', brand: 'Huawei', title: 'Huawei - Official Site', files: [['customer_database.sql.gz', '7.14 GB'], ['api_keys_export.csv', '41.76 MB'], ['cloud_tenant_keys.json', '36.87 MB']] },
  'lenovo.com': { cat: 'generic', brand: 'Lenovo', title: 'Lenovo - Official Site', files: [['customer_database.sql.gz', '2.14 GB'], ['api_keys_export.csv', '45.87 MB'], ['cloud_tenant_keys.json', '37.79 MB']] },
  'samsung.com': { cat: 'generic', brand: 'Samsung', title: 'Samsung - Official Site', files: [['customer_database.sql.gz', '5.99 GB'], ['api_keys_export.csv', '71.81 MB'], ['cloud_tenant_keys.json', '28.97 MB']] },
  'lg.com': { cat: 'generic', brand: 'LG', title: 'LG - Official Site', files: [['customer_database.sql.gz', '3.92 GB'], ['api_keys_export.csv', '56.90 MB'], ['cloud_tenant_keys.json', '8.98 MB']] },
  'sony.com': { cat: 'generic', brand: 'Sony', title: 'Sony - Official Site', files: [['customer_database.sql.gz', '7.26 GB'], ['api_keys_export.csv', '61.68 MB'], ['cloud_tenant_keys.json', '34.58 MB']] },
  'panasonic.com': { cat: 'generic', brand: 'Panasonic', title: 'Panasonic - Official Site', files: [['customer_database.sql.gz', '8.45 GB'], ['api_keys_export.csv', '64.97 MB'], ['cloud_tenant_keys.json', '18.25 MB']] },
  'toyota.com': { cat: 'generic', brand: 'Toyota', title: 'Toyota - Official Site', files: [['vehicle_source_2027.tar.zst', '24.96 GB'], ['customer_database.sql.gz', '4.85 GB'], ['dealer_network.csv', '96.20 MB']] },
  'honda.com': { cat: 'generic', brand: 'Honda', title: 'Honda - Official Site', files: [['vehicle_source_2027.tar.zst', '8.15 GB'], ['customer_database.sql.gz', '2.80 GB'], ['dealer_network.csv', '102.93 MB']] },
  'nissan-global.com': { cat: 'generic', brand: 'Nissan', title: 'Nissan Motor Corporation', files: [['vehicle_source_2027.tar.zst', '17.96 GB'], ['customer_database.sql.gz', '4.51 GB'], ['dealer_network.csv', '116.49 MB']] },
  'hyundai.com': { cat: 'generic', brand: 'Hyundai', title: 'Hyundai - Official Site', files: [['vehicle_source_2027.tar.zst', '26.49 GB'], ['customer_database.sql.gz', '4.34 GB'], ['dealer_network.csv', '45.30 MB']] },
  'kia.com': { cat: 'generic', brand: 'Kia', title: 'Kia - Official Site', files: [['vehicle_source_2027.tar.zst', '12.20 GB'], ['customer_database.sql.gz', '7.40 GB'], ['dealer_network.csv', '77.73 MB']] },
  'volkswagen-group.com': { cat: 'generic', brand: 'Volkswagen Group', title: 'Volkswagen Group - Official Site', files: [['vehicle_source_2027.tar.zst', '10.50 GB'], ['customer_database.sql.gz', '4.02 GB'], ['dealer_network.csv', '83.55 MB']] },
  'bmwgroup.com': { cat: 'generic', brand: 'BMW Group', title: 'BMW Group - Official Site', files: [['vehicle_source_2027.tar.zst', '13.85 GB'], ['customer_database.sql.gz', '3.80 GB'], ['dealer_network.csv', '78.03 MB']] },
  'mercedes-benz.com': { cat: 'generic', brand: 'Mercedes-Benz', title: 'Mercedes-Benz - Official Site', files: [['vehicle_source_2027.tar.zst', '15.05 GB'], ['customer_database.sql.gz', '4.55 GB'], ['dealer_network.csv', '32.05 MB']] },
  'porsche.com': { cat: 'generic', brand: 'Porsche', title: 'Porsche - Official Site', files: [['vehicle_source_2027.tar.zst', '23.97 GB'], ['customer_database.sql.gz', '7.48 GB'], ['dealer_network.csv', '37.07 MB']] },
  'tesla.com': { cat: 'generic', brand: 'Tesla', title: 'Tesla - Electric Cars, Solar and Clean Energy', files: [['vehicle_source_2027.tar.zst', '25.56 GB'], ['customer_database.sql.gz', '5.79 GB'], ['dealer_network.csv', '32.15 MB']] },
  'ford.com': { cat: 'generic', brand: 'Ford', title: 'Ford - Official Site', files: [['vehicle_source_2027.tar.zst', '29.47 GB'], ['customer_database.sql.gz', '3.31 GB'], ['dealer_network.csv', '69.40 MB']] },
  'gm.com': { cat: 'generic', brand: 'General Motors', title: 'General Motors - Official Site', files: [['vehicle_source_2027.tar.zst', '18.78 GB'], ['customer_database.sql.gz', '7.42 GB'], ['dealer_network.csv', '86.37 MB']] },
  'boeing.com': { cat: 'generic', brand: 'Boeing', title: 'Boeing - Official Site', files: [['employee_database.sql.gz', '1.07 GB'], ['contracts_2026.zip', '337.05 MB'], ['scada_telemetry_2026.tar', '12.08 GB']] },
  'airbus.com': { cat: 'generic', brand: 'Airbus', title: 'Airbus - Official Site', files: [['employee_database.sql.gz', '1.12 GB'], ['contracts_2026.zip', '599.90 MB'], ['scada_telemetry_2026.tar', '2.97 GB']] },
  'lockheedmartin.com': { cat: 'generic', brand: 'Lockheed Martin', title: 'Lockheed Martin - Official Site', files: [['employee_database.sql.gz', '0.95 GB'], ['contracts_2026.zip', '654.72 MB'], ['scada_telemetry_2026.tar', '5.62 GB']] },
  'rtx.com': { cat: 'generic', brand: 'RTX', title: 'RTX - Official Site', files: [['employee_database.sql.gz', '2.91 GB'], ['contracts_2026.zip', '412.95 MB'], ['scada_telemetry_2026.tar', '11.37 GB']] },
  'northropgrumman.com': { cat: 'generic', brand: 'Northrop Grumman', title: 'Northrop Grumman - Official Site', files: [['employee_database.sql.gz', '1.24 GB'], ['contracts_2026.zip', '206.33 MB'], ['scada_telemetry_2026.tar', '11.15 GB']] },
  'baesystems.com': { cat: 'generic', brand: 'BAE Systems', title: 'BAE Systems - Official Site', files: [['employee_database.sql.gz', '1.90 GB'], ['contracts_2026.zip', '213.35 MB'], ['scada_telemetry_2026.tar', '13.79 GB']] },
  'rolls-royce.com': { cat: 'generic', brand: 'Rolls-Royce', title: 'Rolls-Royce - Official Site', files: [['employee_database.sql.gz', '2.13 GB'], ['contracts_2026.zip', '400.30 MB'], ['scada_telemetry_2026.tar', '7.72 GB']] },
  'spacex.com': { cat: 'generic', brand: 'SpaceX', title: 'SpaceX - Official Site', files: [['employee_database.sql.gz', '2.30 GB'], ['contracts_2026.zip', '526.10 MB'], ['scada_telemetry_2026.tar', '8.75 GB']] },
  'blueorigin.com': { cat: 'generic', brand: 'Blue Origin', title: 'Blue Origin - Official Site', files: [['employee_database.sql.gz', '2.46 GB'], ['contracts_2026.zip', '772.79 MB'], ['scada_telemetry_2026.tar', '14.69 GB']] },
  'nokia.com': { cat: 'generic', brand: 'Nokia', title: 'Nokia - Official Site', files: [['customer_database.sql.gz', '2.06 GB'], ['api_keys_export.csv', '61.84 MB'], ['cloud_tenant_keys.json', '28.63 MB']] },
  'ericsson.com': { cat: 'generic', brand: 'Ericsson', title: 'Ericsson - Official Site', files: [['customer_database.sql.gz', '4.90 GB'], ['api_keys_export.csv', '37.72 MB'], ['cloud_tenant_keys.json', '23.48 MB']] },
  'siemens.com': { cat: 'generic', brand: 'Siemens', title: 'Siemens - Official Site', files: [['employee_database.sql.gz', '1.44 GB'], ['contracts_2026.zip', '441.77 MB'], ['scada_telemetry_2026.tar', '12.49 GB']] },
  'bosch.com': { cat: 'generic', brand: 'Bosch', title: 'Bosch - Official Site', files: [['employee_database.sql.gz', '1.39 GB'], ['contracts_2026.zip', '677.21 MB'], ['scada_telemetry_2026.tar', '13.15 GB']] },
  'philips.com': { cat: 'generic', brand: 'Philips', title: 'Philips - Official Site', files: [['employee_database.sql.gz', '1.53 GB'], ['contracts_2026.zip', '448.09 MB'], ['scada_telemetry_2026.tar', '10.98 GB']] },
  'asml.com': { cat: 'generic', brand: 'ASML', title: 'ASML - Official Site', files: [['customer_database.sql.gz', '6.45 GB'], ['api_keys_export.csv', '80.20 MB'], ['cloud_tenant_keys.json', '22.76 MB']] },
  'tsmc.com': { cat: 'generic', brand: 'TSMC', title: 'TSMC - Official Site', files: [['customer_database.sql.gz', '8.17 GB'], ['api_keys_export.csv', '68.18 MB'], ['cloud_tenant_keys.json', '10.81 MB']] },
  'arm.com': { cat: 'generic', brand: 'Arm', title: 'Arm - Official Site', files: [['customer_database.sql.gz', '7.59 GB'], ['api_keys_export.csv', '48.92 MB'], ['cloud_tenant_keys.json', '9.25 MB']] },
  'qualcomm.com': { cat: 'generic', brand: 'Qualcomm', title: 'Qualcomm - Official Site', files: [['customer_database.sql.gz', '8.84 GB'], ['api_keys_export.csv', '16.32 MB'], ['cloud_tenant_keys.json', '32.90 MB']] },
  'mail.ru': { cat: 'generic', brand: 'Mail.ru', title: 'Mail.ru - Free Email', files: [['user_database.sql.gz', '5.01 GB'], ['mail_export.sql.gz', '15.22 GB'], ['cloud_files_index.sql.gz', '5.92 GB']] },
  'ok.ru': { cat: 'generic', brand: 'OK.ru', title: 'OK.ru - Social Network', files: [['user_database.sql.gz', '4.92 GB'], ['messages_archive.tar.gz', '19.20 GB'], ['phone_numbers.csv', '2.77 GB']] },
  'rutube.ru': { cat: 'generic', brand: 'Rutube', title: 'Rutube - Video Hosting', files: [['user_database.sql.gz', '2.42 GB'], ['content_masters_index.tar', '96.61 GB'], ['creator_payouts_2026.csv', '1.73 GB']] },
  'dzen.ru': { cat: 'generic', brand: 'Dzen', title: 'Dzen - Publishing Platform', files: [['user_database.sql.gz', '2.67 GB'], ['content_masters_index.tar', '48.21 GB'], ['creator_payouts_2026.csv', '1.05 GB']] },
  'avito.ru': { cat: 'generic', brand: 'Avito', title: 'Avito - Classifieds', files: [['customer_database.sql.gz', '2.31 GB'], ['orders_2026.csv', '1.29 GB'], ['supplier_contracts_2026.zip', '436.10 MB']] },
  'kinopoisk.ru': { cat: 'generic', brand: 'Kinopoisk', title: 'Kinopoisk - Movies and TV', files: [['user_database.sql.gz', '4.14 GB'], ['content_masters_index.tar', '78.03 GB'], ['creator_payouts_2026.csv', '1.99 GB']] },
  'aeroflot.ru': { cat: 'generic', brand: 'Aeroflot', title: 'Aeroflot - Russian Airlines', files: [['passenger_database.sql.gz', '7.44 GB'], ['bookings_2026.csv', '3.87 GB'], ['loyalty_accounts_export.sql.gz', '1.79 GB']] },
  'rzd.ru': { cat: 'generic', brand: 'Russian Railways', title: 'Russian Railways - Official Site', files: [['customer_database.sql.gz', '6.69 GB'], ['reservations_2026.csv', '5.81 GB'], ['card_pan_dump.txt', '2.24 GB']] },
  'lukoil.com': { cat: 'generic', brand: 'Lukoil', title: 'Lukoil - Official Site', files: [['employee_database.sql.gz', '1.20 GB'], ['contracts_2026.zip', '769.98 MB'], ['scada_telemetry_2026.tar', '7.26 GB']] },
  'gazprom.ru': { cat: 'generic', brand: 'Gazprom', title: 'Gazprom - Official Site', files: [['employee_database.sql.gz', '2.03 GB'], ['contracts_2026.zip', '246.39 MB'], ['scada_telemetry_2026.tar', '10.13 GB']] },
  'rosneft.ru': { cat: 'generic', brand: 'Rosneft', title: 'Rosneft - Official Site', files: [['employee_database.sql.gz', '2.81 GB'], ['contracts_2026.zip', '735.54 MB'], ['scada_telemetry_2026.tar', '8.88 GB']] },
  'rostec.ru': { cat: 'generic', brand: 'Rostec', title: 'Rostec - Official Site', files: [['employee_database.sql.gz', '2.18 GB'], ['contracts_2026.zip', '559.14 MB'], ['scada_telemetry_2026.tar', '14.75 GB']] },
  'rosatom.ru': { cat: 'generic', brand: 'Rosatom', title: 'Rosatom - Official Site', files: [['employee_database.sql.gz', '1.06 GB'], ['contracts_2026.zip', '878.92 MB'], ['scada_telemetry_2026.tar', '15.00 GB']] },
  'viber.com': { cat: 'generic', brand: 'Viber', title: 'Viber - Free Calls and Messages', files: [['user_database.sql.gz', '7.68 GB'], ['messages_archive.tar.gz', '23.20 GB'], ['phone_numbers.csv', '3.69 GB']] },
  'zalando.de': { cat: 'generic', brand: 'Zalando', title: 'Zalando - Fashion and Lifestyle', files: [['customer_database.sql.gz', '5.14 GB'], ['orders_2026.csv', '2.29 GB'], ['supplier_contracts_2026.zip', '876.93 MB']] },
  'otto.de': { cat: 'generic', brand: 'OTTO', title: 'OTTO - Official Site', files: [['customer_database.sql.gz', '4.55 GB'], ['orders_2026.csv', '2.83 GB'], ['supplier_contracts_2026.zip', '614.30 MB']] },
  'mediamarkt.de': { cat: 'generic', brand: 'MediaMarkt', title: 'MediaMarkt - Official Site', files: [['customer_database.sql.gz', '4.45 GB'], ['orders_2026.csv', '6.21 GB'], ['supplier_contracts_2026.zip', '576.45 MB']] },
  'lidl.com': { cat: 'generic', brand: 'Lidl', title: 'Lidl - Official Site', files: [['customer_database.sql.gz', '3.44 GB'], ['orders_2026.csv', '1.17 GB'], ['supplier_contracts_2026.zip', '853.63 MB']] },
  'aldi.com': { cat: 'generic', brand: 'ALDI', title: 'ALDI - Official Site', files: [['customer_database.sql.gz', '6.41 GB'], ['orders_2026.csv', '2.88 GB'], ['supplier_contracts_2026.zip', '460.56 MB']] },
  'carrefour.com': { cat: 'generic', brand: 'Carrefour', title: 'Carrefour - Official Site', files: [['customer_database.sql.gz', '6.33 GB'], ['orders_2026.csv', '2.21 GB'], ['supplier_contracts_2026.zip', '886.24 MB']] },
  'auchan.com': { cat: 'generic', brand: 'Auchan', title: 'Auchan - Official Site', files: [['customer_database.sql.gz', '6.16 GB'], ['orders_2026.csv', '4.44 GB'], ['supplier_contracts_2026.zip', '692.91 MB']] },
  'tesco.com': { cat: 'generic', brand: 'Tesco', title: 'Tesco - Official Site', files: [['customer_database.sql.gz', '3.72 GB'], ['orders_2026.csv', '5.22 GB'], ['supplier_contracts_2026.zip', '883.92 MB']] },
  'sainsburys.co.uk': { cat: 'generic', brand: 'Sainsburys', title: 'Sainsburys - Official Site', files: [['customer_database.sql.gz', '4.60 GB'], ['orders_2026.csv', '1.62 GB'], ['supplier_contracts_2026.zip', '500.16 MB']] },
  'asda.com': { cat: 'generic', brand: 'Asda', title: 'Asda - Official Site', files: [['customer_database.sql.gz', '7.05 GB'], ['orders_2026.csv', '1.02 GB'], ['supplier_contracts_2026.zip', '413.39 MB']] },
  'marksandspencer.com': { cat: 'generic', brand: 'M&S', title: 'M&S - Official Site', files: [['customer_database.sql.gz', '1.66 GB'], ['orders_2026.csv', '1.78 GB'], ['supplier_contracts_2026.zip', '913.03 MB']] },
  'bol.com': { cat: 'generic', brand: 'Bol', title: 'Bol - Official Site', files: [['customer_database.sql.gz', '7.25 GB'], ['orders_2026.csv', '1.29 GB'], ['supplier_contracts_2026.zip', '554.32 MB']] },
  'coolblue.nl': { cat: 'generic', brand: 'Coolblue', title: 'Coolblue - Official Site', files: [['customer_database.sql.gz', '6.96 GB'], ['orders_2026.csv', '2.80 GB'], ['supplier_contracts_2026.zip', '542.09 MB']] },
  'ah.nl': { cat: 'generic', brand: 'Albert Heijn', title: 'Albert Heijn - Official Site', files: [['customer_database.sql.gz', '2.97 GB'], ['orders_2026.csv', '3.22 GB'], ['supplier_contracts_2026.zip', '601.49 MB']] },
  'elcorteingles.es': { cat: 'generic', brand: 'El Corte Ingles', title: 'El Corte Ingles - Official Site', files: [['customer_database.sql.gz', '4.78 GB'], ['orders_2026.csv', '5.73 GB'], ['supplier_contracts_2026.zip', '920.60 MB']] },
  'mercadona.es': { cat: 'generic', brand: 'Mercadona', title: 'Mercadona - Official Site', files: [['customer_database.sql.gz', '5.86 GB'], ['orders_2026.csv', '3.95 GB'], ['supplier_contracts_2026.zip', '515.88 MB']] },
  'allegro.pl': { cat: 'generic', brand: 'Allegro', title: 'Allegro - Official Site', files: [['customer_database.sql.gz', '3.94 GB'], ['orders_2026.csv', '4.69 GB'], ['supplier_contracts_2026.zip', '471.04 MB']] },
  'olx.pl': { cat: 'generic', brand: 'OLX', title: 'OLX - Classifieds', files: [['customer_database.sql.gz', '3.23 GB'], ['orders_2026.csv', '6.43 GB'], ['supplier_contracts_2026.zip', '449.50 MB']] },
  'emag.ro': { cat: 'generic', brand: 'eMAG', title: 'eMAG - Official Site', files: [['customer_database.sql.gz', '1.99 GB'], ['orders_2026.csv', '1.60 GB'], ['supplier_contracts_2026.zip', '763.37 MB']] },
  'trendyol.com': { cat: 'generic', brand: 'Trendyol', title: 'Trendyol - Official Site', files: [['customer_database.sql.gz', '5.50 GB'], ['orders_2026.csv', '5.42 GB'], ['supplier_contracts_2026.zip', '471.63 MB']] },
  'hepsiburada.com': { cat: 'generic', brand: 'Hepsiburada', title: 'Hepsiburada - Official Site', files: [['customer_database.sql.gz', '3.16 GB'], ['orders_2026.csv', '3.22 GB'], ['supplier_contracts_2026.zip', '496.67 MB']] },
  'getir.com': { cat: 'generic', brand: 'Getir', title: 'Getir - Official Site', files: [['customer_database.sql.gz', '3.75 GB'], ['orders_2026.csv', '4.00 GB'], ['courier_locations_2026.tar', '10.97 GB']] },
  'noon.com': { cat: 'generic', brand: 'noon', title: 'noon - Official Site', files: [['customer_database.sql.gz', '4.46 GB'], ['orders_2026.csv', '3.58 GB'], ['supplier_contracts_2026.zip', '474.54 MB']] },
  'jumia.com': { cat: 'generic', brand: 'Jumia', title: 'Jumia - Official Site', files: [['customer_database.sql.gz', '3.75 GB'], ['orders_2026.csv', '3.44 GB'], ['supplier_contracts_2026.zip', '819.28 MB']] },
  'flipkart.com': { cat: 'generic', brand: 'Flipkart', title: 'Flipkart - Official Site', files: [['customer_database.sql.gz', '2.86 GB'], ['orders_2026.csv', '4.55 GB'], ['supplier_contracts_2026.zip', '629.44 MB']] },
  'myntra.com': { cat: 'generic', brand: 'Myntra', title: 'Myntra - Official Site', files: [['customer_database.sql.gz', '6.80 GB'], ['orders_2026.csv', '1.68 GB'], ['supplier_contracts_2026.zip', '681.85 MB']] },
  'shopee.com': { cat: 'generic', brand: 'Shopee', title: 'Shopee - Official Site', files: [['customer_database.sql.gz', '6.81 GB'], ['orders_2026.csv', '0.83 GB'], ['supplier_contracts_2026.zip', '431.45 MB']] },
  'lazada.com': { cat: 'generic', brand: 'Lazada', title: 'Lazada - Official Site', files: [['customer_database.sql.gz', '5.33 GB'], ['orders_2026.csv', '5.82 GB'], ['supplier_contracts_2026.zip', '412.81 MB']] },
  'tokopedia.com': { cat: 'generic', brand: 'Tokopedia', title: 'Tokopedia - Official Site', files: [['customer_database.sql.gz', '2.22 GB'], ['orders_2026.csv', '4.15 GB'], ['supplier_contracts_2026.zip', '869.36 MB']] },
  'rakuten.co.jp': { cat: 'generic', brand: 'Rakuten', title: 'Rakuten - Official Site', files: [['customer_database.sql.gz', '4.10 GB'], ['orders_2026.csv', '5.50 GB'], ['supplier_contracts_2026.zip', '562.47 MB']] },
  'mercari.com': { cat: 'generic', brand: 'Mercari', title: 'Mercari - Official Site', files: [['customer_database.sql.gz', '3.33 GB'], ['orders_2026.csv', '2.77 GB'], ['supplier_contracts_2026.zip', '963.69 MB']] },
  'yahoo.co.jp': { cat: 'generic', brand: 'Yahoo! Japan', title: 'Yahoo! JAPAN', files: [['customer_database.sql.gz', '3.68 GB'], ['api_keys_export.csv', '45.38 MB'], ['cloud_tenant_keys.json', '13.71 MB']] },
  'coupang.com': { cat: 'generic', brand: 'Coupang', title: 'Coupang - Official Site', files: [['customer_database.sql.gz', '4.22 GB'], ['orders_2026.csv', '5.14 GB'], ['supplier_contracts_2026.zip', '942.73 MB']] },
  'naver.com': { cat: 'generic', brand: 'Naver', title: 'Naver - Official Site', files: [['customer_database.sql.gz', '3.31 GB'], ['api_keys_export.csv', '35.09 MB'], ['cloud_tenant_keys.json', '10.09 MB']] },
  'kakao.com': { cat: 'generic', brand: 'Kakao', title: 'Kakao - Official Site', files: [['user_database.sql.gz', '5.26 GB'], ['messages_archive.tar.gz', '21.61 GB'], ['phone_numbers.csv', '2.47 GB']] },
  'line.me': { cat: 'generic', brand: 'LINE', title: 'LINE - Official Site', files: [['user_database.sql.gz', '13.44 GB'], ['messages_archive.tar.gz', '25.69 GB'], ['phone_numbers.csv', '2.00 GB']] },
  'mercadolibre.com': { cat: 'generic', brand: 'Mercado Libre', title: 'Mercado Libre - Official Site', files: [['customer_database.sql.gz', '6.05 GB'], ['orders_2026.csv', '1.14 GB'], ['supplier_contracts_2026.zip', '590.42 MB']] },
  'mercadopago.com': { cat: 'generic', brand: 'Mercado Pago', title: 'Mercado Pago - Official Site', files: [['accounts_database.sql.gz', '16.52 GB'], ['card_pan_dump.txt', '3.47 GB'], ['wire_transfers_2026.csv', '1.67 GB']] },
  'americanas.com.br': { cat: 'generic', brand: 'Americanas', title: 'Americanas - Official Site', files: [['customer_database.sql.gz', '6.48 GB'], ['orders_2026.csv', '1.46 GB'], ['supplier_contracts_2026.zip', '917.11 MB']] },
  'magazineluiza.com.br': { cat: 'generic', brand: 'Magazine Luiza', title: 'Magazine Luiza - Official Site', files: [['customer_database.sql.gz', '5.11 GB'], ['orders_2026.csv', '2.29 GB'], ['supplier_contracts_2026.zip', '677.77 MB']] },
  'rappi.com': { cat: 'generic', brand: 'Rappi', title: 'Rappi - Official Site', files: [['customer_database.sql.gz', '4.25 GB'], ['orders_2026.csv', '4.95 GB'], ['courier_locations_2026.tar', '3.03 GB']] },
  'ing.com': { cat: 'generic', brand: 'ING', title: 'ING - Official Site', files: [['accounts_database.sql.gz', '15.74 GB'], ['card_pan_dump.txt', '3.74 GB'], ['wire_transfers_2026.csv', '1.86 GB']] },
  'abnamro.nl': { cat: 'generic', brand: 'ABN AMRO', title: 'ABN AMRO - Official Site', files: [['accounts_database.sql.gz', '7.05 GB'], ['card_pan_dump.txt', '5.30 GB'], ['wire_transfers_2026.csv', '3.41 GB']] },
  'rabobank.nl': { cat: 'generic', brand: 'Rabobank', title: 'Rabobank - Official Site', files: [['accounts_database.sql.gz', '17.33 GB'], ['card_pan_dump.txt', '4.92 GB'], ['wire_transfers_2026.csv', '1.56 GB']] },
  'deutsche-bank.de': { cat: 'generic', brand: 'Deutsche Bank', title: 'Deutsche Bank - Official Site', files: [['accounts_database.sql.gz', '6.16 GB'], ['card_pan_dump.txt', '4.63 GB'], ['wire_transfers_2026.csv', '3.11 GB']] },
  'commerzbank.de': { cat: 'generic', brand: 'Commerzbank', title: 'Commerzbank - Official Site', files: [['accounts_database.sql.gz', '15.40 GB'], ['card_pan_dump.txt', '1.39 GB'], ['wire_transfers_2026.csv', '2.71 GB']] },
  'bnpparibas.com': { cat: 'generic', brand: 'BNP Paribas', title: 'BNP Paribas - Official Site', files: [['accounts_database.sql.gz', '8.73 GB'], ['card_pan_dump.txt', '4.57 GB'], ['wire_transfers_2026.csv', '3.76 GB']] },
  'societegenerale.com': { cat: 'generic', brand: 'Societe Generale', title: 'Societe Generale - Official Site', files: [['accounts_database.sql.gz', '19.73 GB'], ['card_pan_dump.txt', '2.27 GB'], ['wire_transfers_2026.csv', '3.73 GB']] },
  'credit-agricole.fr': { cat: 'generic', brand: 'Credit Agricole', title: 'Credit Agricole - Official Site', files: [['accounts_database.sql.gz', '17.71 GB'], ['card_pan_dump.txt', '5.19 GB'], ['wire_transfers_2026.csv', '3.13 GB']] },
  'unicredit.it': { cat: 'generic', brand: 'UniCredit', title: 'UniCredit - Official Site', files: [['accounts_database.sql.gz', '11.31 GB'], ['card_pan_dump.txt', '3.80 GB'], ['wire_transfers_2026.csv', '3.55 GB']] },
  'intesasanpaolo.com': { cat: 'generic', brand: 'Intesa Sanpaolo', title: 'Intesa Sanpaolo - Official Site', files: [['accounts_database.sql.gz', '9.40 GB'], ['card_pan_dump.txt', '2.38 GB'], ['wire_transfers_2026.csv', '3.87 GB']] },
  'santander.com': { cat: 'generic', brand: 'Santander', title: 'Santander - Official Site', files: [['accounts_database.sql.gz', '20.57 GB'], ['card_pan_dump.txt', '4.05 GB'], ['wire_transfers_2026.csv', '2.16 GB']] },
  'bbva.es': { cat: 'generic', brand: 'BBVA', title: 'BBVA - Official Site', files: [['accounts_database.sql.gz', '15.51 GB'], ['card_pan_dump.txt', '1.65 GB'], ['wire_transfers_2026.csv', '3.79 GB']] },
  'caixabank.com': { cat: 'generic', brand: 'CaixaBank', title: 'CaixaBank - Official Site', files: [['accounts_database.sql.gz', '20.87 GB'], ['card_pan_dump.txt', '1.73 GB'], ['wire_transfers_2026.csv', '1.17 GB']] },
  'ubs.com': { cat: 'generic', brand: 'UBS', title: 'UBS - Official Site', files: [['accounts_database.sql.gz', '9.13 GB'], ['card_pan_dump.txt', '4.50 GB'], ['wire_transfers_2026.csv', '1.37 GB']] },
  'nordea.com': { cat: 'generic', brand: 'Nordea', title: 'Nordea - Official Site', files: [['accounts_database.sql.gz', '14.08 GB'], ['card_pan_dump.txt', '4.98 GB'], ['wire_transfers_2026.csv', '2.57 GB']] },
  'seb.se': { cat: 'generic', brand: 'SEB', title: 'SEB - Official Site', files: [['accounts_database.sql.gz', '12.14 GB'], ['card_pan_dump.txt', '3.97 GB'], ['wire_transfers_2026.csv', '1.04 GB']] },
  'swedbank.se': { cat: 'generic', brand: 'Swedbank', title: 'Swedbank - Official Site', files: [['accounts_database.sql.gz', '17.30 GB'], ['card_pan_dump.txt', '3.98 GB'], ['wire_transfers_2026.csv', '3.43 GB']] },
  'dnb.no': { cat: 'generic', brand: 'DNB', title: 'DNB - Official Site', files: [['accounts_database.sql.gz', '18.31 GB'], ['card_pan_dump.txt', '5.09 GB'], ['wire_transfers_2026.csv', '3.53 GB']] },
  'danskebank.dk': { cat: 'generic', brand: 'Danske Bank', title: 'Danske Bank - Official Site', files: [['accounts_database.sql.gz', '15.14 GB'], ['card_pan_dump.txt', '3.07 GB'], ['wire_transfers_2026.csv', '2.53 GB']] },
  'op.fi': { cat: 'generic', brand: 'OP Financial Group', title: 'OP - Official Site', files: [['accounts_database.sql.gz', '6.20 GB'], ['card_pan_dump.txt', '4.73 GB'], ['wire_transfers_2026.csv', '2.24 GB']] },
  'pkobp.pl': { cat: 'generic', brand: 'PKO Bank Polski', title: 'PKO Bank Polski - Official Site', files: [['accounts_database.sql.gz', '22.72 GB'], ['card_pan_dump.txt', '5.43 GB'], ['wire_transfers_2026.csv', '3.37 GB']] },
  'mbank.pl': { cat: 'generic', brand: 'mBank', title: 'mBank - Official Site', files: [['accounts_database.sql.gz', '12.16 GB'], ['card_pan_dump.txt', '4.94 GB'], ['wire_transfers_2026.csv', '2.43 GB']] },
  'csas.cz': { cat: 'generic', brand: 'Ceska sporitelna', title: 'Ceska sporitelna - Official Site', files: [['accounts_database.sql.gz', '19.50 GB'], ['card_pan_dump.txt', '2.27 GB'], ['wire_transfers_2026.csv', '2.93 GB']] },
  'otpbank.hu': { cat: 'generic', brand: 'OTP Bank', title: 'OTP Bank - Official Site', files: [['accounts_database.sql.gz', '16.95 GB'], ['card_pan_dump.txt', '4.24 GB'], ['wire_transfers_2026.csv', '2.07 GB']] },
  'isbank.com.tr': { cat: 'generic', brand: 'Isbank', title: 'Isbank - Official Site', files: [['accounts_database.sql.gz', '18.74 GB'], ['card_pan_dump.txt', '4.42 GB'], ['wire_transfers_2026.csv', '1.67 GB']] },
  'ziraatbank.com.tr': { cat: 'generic', brand: 'Ziraat Bankasi', title: 'Ziraat Bankasi - Official Site', files: [['accounts_database.sql.gz', '7.01 GB'], ['card_pan_dump.txt', '2.31 GB'], ['wire_transfers_2026.csv', '1.85 GB']] },
  'emiratesnbd.com': { cat: 'generic', brand: 'Emirates NBD', title: 'Emirates NBD - Official Site', files: [['accounts_database.sql.gz', '15.18 GB'], ['card_pan_dump.txt', '2.53 GB'], ['wire_transfers_2026.csv', '3.07 GB']] },
  'hdfcbank.com': { cat: 'generic', brand: 'HDFC Bank', title: 'HDFC Bank - Official Site', files: [['accounts_database.sql.gz', '13.32 GB'], ['card_pan_dump.txt', '2.12 GB'], ['wire_transfers_2026.csv', '1.57 GB']] },
  'icicibank.com': { cat: 'generic', brand: 'ICICI Bank', title: 'ICICI Bank - Official Site', files: [['accounts_database.sql.gz', '11.64 GB'], ['card_pan_dump.txt', '3.43 GB'], ['wire_transfers_2026.csv', '1.17 GB']] },
  'sbi.co.in': { cat: 'generic', brand: 'State Bank of India', title: 'State Bank of India - Official Site', files: [['accounts_database.sql.gz', '20.71 GB'], ['card_pan_dump.txt', '2.64 GB'], ['wire_transfers_2026.csv', '3.85 GB']] },
  'dbs.com.sg': { cat: 'generic', brand: 'DBS Bank', title: 'DBS Bank - Official Site', files: [['accounts_database.sql.gz', '16.19 GB'], ['card_pan_dump.txt', '4.28 GB'], ['wire_transfers_2026.csv', '2.70 GB']] },
  'cba.com.au': { cat: 'generic', brand: 'Commonwealth Bank', title: 'Commonwealth Bank - Official Site', files: [['accounts_database.sql.gz', '12.83 GB'], ['card_pan_dump.txt', '1.92 GB'], ['wire_transfers_2026.csv', '3.91 GB']] },
  'westpac.com.au': { cat: 'generic', brand: 'Westpac', title: 'Westpac - Official Site', files: [['accounts_database.sql.gz', '10.97 GB'], ['card_pan_dump.txt', '1.21 GB'], ['wire_transfers_2026.csv', '3.23 GB']] },
  'rbc.com': { cat: 'generic', brand: 'RBC', title: 'RBC - Official Site', files: [['accounts_database.sql.gz', '22.63 GB'], ['card_pan_dump.txt', '5.06 GB'], ['wire_transfers_2026.csv', '1.04 GB']] },
  'td.com': { cat: 'generic', brand: 'TD', title: 'TD - Official Site', files: [['accounts_database.sql.gz', '15.29 GB'], ['card_pan_dump.txt', '4.31 GB'], ['wire_transfers_2026.csv', '1.08 GB']] },
  'itau.com.br': { cat: 'generic', brand: 'Itau', title: 'Itau - Official Site', files: [['accounts_database.sql.gz', '10.73 GB'], ['card_pan_dump.txt', '2.72 GB'], ['wire_transfers_2026.csv', '2.81 GB']] },
  'bradesco.com.br': { cat: 'generic', brand: 'Bradesco', title: 'Bradesco - Official Site', files: [['accounts_database.sql.gz', '11.49 GB'], ['card_pan_dump.txt', '4.87 GB'], ['wire_transfers_2026.csv', '1.58 GB']] },
  'nubank.com.br': { cat: 'generic', brand: 'Nubank', title: 'Nubank - Official Site', files: [['accounts_database.sql.gz', '11.35 GB'], ['card_pan_dump.txt', '4.17 GB'], ['wire_transfers_2026.csv', '1.08 GB']] },
  'banorte.com': { cat: 'generic', brand: 'Banorte', title: 'Banorte - Official Site', files: [['accounts_database.sql.gz', '12.65 GB'], ['card_pan_dump.txt', '2.69 GB'], ['wire_transfers_2026.csv', '3.66 GB']] },
  'bancolombia.com': { cat: 'generic', brand: 'Bancolombia', title: 'Bancolombia - Official Site', files: [['accounts_database.sql.gz', '10.12 GB'], ['card_pan_dump.txt', '3.42 GB'], ['wire_transfers_2026.csv', '2.61 GB']] },
  'bcp.com.pe': { cat: 'generic', brand: 'BCP', title: 'BCP - Official Site', files: [['accounts_database.sql.gz', '22.81 GB'], ['card_pan_dump.txt', '3.48 GB'], ['wire_transfers_2026.csv', '1.39 GB']] },
  'standardbank.co.za': { cat: 'generic', brand: 'Standard Bank', title: 'Standard Bank - Official Site', files: [['accounts_database.sql.gz', '12.22 GB'], ['card_pan_dump.txt', '5.45 GB'], ['wire_transfers_2026.csv', '1.56 GB']] },
  'fnb.co.za': { cat: 'generic', brand: 'FNB', title: 'FNB - Official Site', files: [['accounts_database.sql.gz', '20.64 GB'], ['card_pan_dump.txt', '3.38 GB'], ['wire_transfers_2026.csv', '1.88 GB']] },
  'gtbank.com': { cat: 'generic', brand: 'GTBank', title: 'GTBank - Official Site', files: [['accounts_database.sql.gz', '22.88 GB'], ['card_pan_dump.txt', '3.82 GB'], ['wire_transfers_2026.csv', '1.62 GB']] },
  'zenithbank.com': { cat: 'generic', brand: 'Zenith Bank', title: 'Zenith Bank - Official Site', files: [['accounts_database.sql.gz', '17.80 GB'], ['card_pan_dump.txt', '2.09 GB'], ['wire_transfers_2026.csv', '1.05 GB']] },
  'crypto.com': { cat: 'generic', brand: 'Crypto.com', title: 'Crypto.com - Official Site', files: [['user_database.sql.gz', '5.44 GB'], ['wallet_keys.enc', '2.06 GB'], ['kyc_documents.zip', '13.25 GB']] },
  'gemini.com': { cat: 'generic', brand: 'Gemini', title: 'Gemini - Official Site', files: [['user_database.sql.gz', '4.39 GB'], ['wallet_keys.enc', '1.90 GB'], ['kyc_documents.zip', '28.70 GB']] },
  'bitstamp.net': { cat: 'generic', brand: 'Bitstamp', title: 'Bitstamp - Official Site', files: [['user_database.sql.gz', '2.91 GB'], ['wallet_keys.enc', '1.21 GB'], ['kyc_documents.zip', '29.31 GB']] },
  'bitfinex.com': { cat: 'generic', brand: 'Bitfinex', title: 'Bitfinex - Official Site', files: [['user_database.sql.gz', '4.01 GB'], ['wallet_keys.enc', '2.03 GB'], ['kyc_documents.zip', '31.30 GB']] },
  'kucoin.com': { cat: 'generic', brand: 'KuCoin', title: 'KuCoin - Official Site', files: [['user_database.sql.gz', '7.96 GB'], ['wallet_keys.enc', '0.77 GB'], ['kyc_documents.zip', '30.42 GB']] },
  'bitpanda.com': { cat: 'generic', brand: 'Bitpanda', title: 'Bitpanda - Official Site', files: [['user_database.sql.gz', '3.51 GB'], ['wallet_keys.enc', '1.98 GB'], ['kyc_documents.zip', '18.86 GB']] },
  'bitget.com': { cat: 'generic', brand: 'Bitget', title: 'Bitget - Official Site', files: [['user_database.sql.gz', '2.52 GB'], ['wallet_keys.enc', '0.84 GB'], ['kyc_documents.zip', '12.14 GB']] },
  'gate.com': { cat: 'generic', brand: 'Gate', title: 'Gate - Official Site', files: [['user_database.sql.gz', '2.65 GB'], ['wallet_keys.enc', '2.04 GB'], ['kyc_documents.zip', '30.36 GB']] },
  'htx.com': { cat: 'generic', brand: 'HTX', title: 'HTX - Official Site', files: [['user_database.sql.gz', '6.60 GB'], ['wallet_keys.enc', '2.03 GB'], ['kyc_documents.zip', '36.23 GB']] },
  'robinhood.com': { cat: 'generic', brand: 'Robinhood', title: 'Robinhood - Official Site', files: [['user_database.sql.gz', '3.53 GB'], ['wallet_keys.enc', '0.94 GB'], ['kyc_documents.zip', '33.73 GB']] },
  'paypal.com': { cat: 'generic', brand: 'PayPal', title: 'PayPal - Official Site', files: [['accounts_database.sql.gz', '21.76 GB'], ['card_pan_dump.txt', '2.20 GB'], ['wire_transfers_2026.csv', '1.40 GB']] },
  'revolut.com': { cat: 'generic', brand: 'Revolut', title: 'Revolut - Official Site', files: [['accounts_database.sql.gz', '15.22 GB'], ['card_pan_dump.txt', '5.22 GB'], ['wire_transfers_2026.csv', '3.30 GB']] },
  'wise.com': { cat: 'generic', brand: 'Wise', title: 'Wise - Official Site', files: [['accounts_database.sql.gz', '15.18 GB'], ['card_pan_dump.txt', '1.96 GB'], ['wire_transfers_2026.csv', '2.39 GB']] },
  'stripe.com': { cat: 'generic', brand: 'Stripe', title: 'Stripe - Official Site', files: [['customer_database.sql.gz', '6.33 GB'], ['billing_export_2026.csv', '3.54 GB'], ['api_keys_export.csv', '70.09 MB']] },
  'klarna.com': { cat: 'generic', brand: 'Klarna', title: 'Klarna - Official Site', files: [['accounts_database.sql.gz', '20.31 GB'], ['card_pan_dump.txt', '1.63 GB'], ['wire_transfers_2026.csv', '3.25 GB']] },
  'n26.com': { cat: 'generic', brand: 'N26', title: 'N26 - Official Site', files: [['accounts_database.sql.gz', '7.41 GB'], ['card_pan_dump.txt', '5.17 GB'], ['wire_transfers_2026.csv', '1.37 GB']] },
  'monzo.com': { cat: 'generic', brand: 'Monzo', title: 'Monzo - Official Site', files: [['accounts_database.sql.gz', '6.85 GB'], ['card_pan_dump.txt', '3.29 GB'], ['wire_transfers_2026.csv', '2.42 GB']] },
  'etoro.com': { cat: 'generic', brand: 'eToro', title: 'eToro - Official Site', files: [['user_database.sql.gz', '3.73 GB'], ['wallet_keys.enc', '1.42 GB'], ['kyc_documents.zip', '11.75 GB']] },
  'orange.com': { cat: 'generic', brand: 'Orange', title: 'Orange - Official Site', files: [['subscriber_database.sql.gz', '14.17 GB'], ['call_detail_records_2026.tar.gz', '28.77 GB'], ['sms_archive.sql.gz', '3.59 GB']] },
  'sfr.fr': { cat: 'generic', brand: 'SFR', title: 'SFR - Official Site', files: [['subscriber_database.sql.gz', '10.79 GB'], ['call_detail_records_2026.tar.gz', '38.46 GB'], ['sms_archive.sql.gz', '2.72 GB']] },
  'free.fr': { cat: 'generic', brand: 'Free', title: 'Free - Official Site', files: [['subscriber_database.sql.gz', '4.97 GB'], ['call_detail_records_2026.tar.gz', '33.78 GB'], ['sms_archive.sql.gz', '3.62 GB']] },
  'deutschetelekom.com': { cat: 'generic', brand: 'Deutsche Telekom', title: 'Deutsche Telekom - Official Site', files: [['subscriber_database.sql.gz', '5.61 GB'], ['call_detail_records_2026.tar.gz', '49.20 GB'], ['sms_archive.sql.gz', '2.16 GB']] },
  'telekom.de': { cat: 'generic', brand: 'Telekom', title: 'Telekom - Official Site', files: [['subscriber_database.sql.gz', '11.90 GB'], ['call_detail_records_2026.tar.gz', '45.25 GB'], ['sms_archive.sql.gz', '4.20 GB']] },
  'telefonica.com': { cat: 'generic', brand: 'Telefonica', title: 'Telefonica - Official Site', files: [['subscriber_database.sql.gz', '6.60 GB'], ['call_detail_records_2026.tar.gz', '44.34 GB'], ['sms_archive.sql.gz', '5.81 GB']] },
  'movistar.es': { cat: 'generic', brand: 'Movistar', title: 'Movistar - Official Site', files: [['subscriber_database.sql.gz', '7.07 GB'], ['call_detail_records_2026.tar.gz', '46.99 GB'], ['sms_archive.sql.gz', '5.85 GB']] },
  'telecomitalia.com': { cat: 'generic', brand: 'Telecom Italia', title: 'Telecom Italia - Official Site', files: [['subscriber_database.sql.gz', '10.42 GB'], ['call_detail_records_2026.tar.gz', '56.82 GB'], ['sms_archive.sql.gz', '5.02 GB']] },
  'tim.it': { cat: 'generic', brand: 'TIM', title: 'TIM - Official Site', files: [['subscriber_database.sql.gz', '9.13 GB'], ['call_detail_records_2026.tar.gz', '58.70 GB'], ['sms_archive.sql.gz', '3.26 GB']] },
  'swisscom.ch': { cat: 'generic', brand: 'Swisscom', title: 'Swisscom - Official Site', files: [['subscriber_database.sql.gz', '16.98 GB'], ['call_detail_records_2026.tar.gz', '38.99 GB'], ['sms_archive.sql.gz', '5.99 GB']] },
  't-mobile.com': { cat: 'generic', brand: 'T-Mobile', title: 'T-Mobile - Official Site', files: [['subscriber_database.sql.gz', '8.08 GB'], ['call_detail_records_2026.tar.gz', '49.64 GB'], ['sms_archive.sql.gz', '5.33 GB']] },
  'bt.com': { cat: 'generic', brand: 'BT', title: 'BT - Official Site', files: [['subscriber_database.sql.gz', '9.25 GB'], ['call_detail_records_2026.tar.gz', '18.51 GB'], ['sms_archive.sql.gz', '5.62 GB']] },
  'ee.co.uk': { cat: 'generic', brand: 'EE', title: 'EE - Official Site', files: [['subscriber_database.sql.gz', '12.95 GB'], ['call_detail_records_2026.tar.gz', '34.75 GB'], ['sms_archive.sql.gz', '2.75 GB']] },
  'o2.co.uk': { cat: 'generic', brand: 'O2', title: 'O2 - Official Site', files: [['subscriber_database.sql.gz', '15.18 GB'], ['call_detail_records_2026.tar.gz', '32.92 GB'], ['sms_archive.sql.gz', '2.85 GB']] },
  'kpn.com': { cat: 'generic', brand: 'KPN', title: 'KPN - Official Site', files: [['subscriber_database.sql.gz', '9.27 GB'], ['call_detail_records_2026.tar.gz', '49.69 GB'], ['sms_archive.sql.gz', '4.55 GB']] },
  'telia.se': { cat: 'generic', brand: 'Telia', title: 'Telia - Official Site', files: [['subscriber_database.sql.gz', '9.13 GB'], ['call_detail_records_2026.tar.gz', '26.75 GB'], ['sms_archive.sql.gz', '2.60 GB']] },
  'telenor.com': { cat: 'generic', brand: 'Telenor', title: 'Telenor - Official Site', files: [['subscriber_database.sql.gz', '15.35 GB'], ['call_detail_records_2026.tar.gz', '43.08 GB'], ['sms_archive.sql.gz', '4.16 GB']] },
  'elisa.fi': { cat: 'generic', brand: 'Elisa', title: 'Elisa - Official Site', files: [['subscriber_database.sql.gz', '5.33 GB'], ['call_detail_records_2026.tar.gz', '34.55 GB'], ['sms_archive.sql.gz', '2.53 GB']] },
  'telenet.be': { cat: 'generic', brand: 'Telenet', title: 'Telenet - Official Site', files: [['subscriber_database.sql.gz', '5.18 GB'], ['call_detail_records_2026.tar.gz', '27.81 GB'], ['sms_archive.sql.gz', '5.84 GB']] },
  'orange.pl': { cat: 'generic', brand: 'Orange Polska', title: 'Orange Polska - Official Site', files: [['subscriber_database.sql.gz', '7.95 GB'], ['call_detail_records_2026.tar.gz', '40.24 GB'], ['sms_archive.sql.gz', '2.08 GB']] },
  'play.pl': { cat: 'generic', brand: 'Play', title: 'Play - Official Site', files: [['subscriber_database.sql.gz', '11.64 GB'], ['call_detail_records_2026.tar.gz', '15.95 GB'], ['sms_archive.sql.gz', '2.70 GB']] },
  'turkcell.com.tr': { cat: 'generic', brand: 'Turkcell', title: 'Turkcell - Official Site', files: [['subscriber_database.sql.gz', '8.60 GB'], ['call_detail_records_2026.tar.gz', '12.10 GB'], ['sms_archive.sql.gz', '5.93 GB']] },
  'turktelekom.com.tr': { cat: 'generic', brand: 'Turk Telekom', title: 'Turk Telekom - Official Site', files: [['subscriber_database.sql.gz', '10.15 GB'], ['call_detail_records_2026.tar.gz', '41.83 GB'], ['sms_archive.sql.gz', '5.07 GB']] },
  'stc.com.sa': { cat: 'generic', brand: 'stc', title: 'stc - Official Site', files: [['subscriber_database.sql.gz', '15.70 GB'], ['call_detail_records_2026.tar.gz', '39.71 GB'], ['sms_archive.sql.gz', '2.05 GB']] },
  'etisalat.ae': { cat: 'generic', brand: 'Etisalat', title: 'Etisalat - Official Site', files: [['subscriber_database.sql.gz', '12.50 GB'], ['call_detail_records_2026.tar.gz', '52.39 GB'], ['sms_archive.sql.gz', '3.95 GB']] },
  'airtel.in': { cat: 'generic', brand: 'Airtel', title: 'Airtel - Official Site', files: [['subscriber_database.sql.gz', '10.89 GB'], ['call_detail_records_2026.tar.gz', '12.92 GB'], ['sms_archive.sql.gz', '1.92 GB']] },
  'jio.com': { cat: 'generic', brand: 'Jio', title: 'Jio - Official Site', files: [['subscriber_database.sql.gz', '4.54 GB'], ['call_detail_records_2026.tar.gz', '29.30 GB'], ['sms_archive.sql.gz', '5.91 GB']] },
  'singtel.com': { cat: 'generic', brand: 'Singtel', title: 'Singtel - Official Site', files: [['subscriber_database.sql.gz', '17.85 GB'], ['call_detail_records_2026.tar.gz', '49.49 GB'], ['sms_archive.sql.gz', '3.28 GB']] },
  'telstra.com.au': { cat: 'generic', brand: 'Telstra', title: 'Telstra - Official Site', files: [['subscriber_database.sql.gz', '15.15 GB'], ['call_detail_records_2026.tar.gz', '33.30 GB'], ['sms_archive.sql.gz', '3.48 GB']] },
  'bell.ca': { cat: 'generic', brand: 'Bell', title: 'Bell - Official Site', files: [['subscriber_database.sql.gz', '10.67 GB'], ['call_detail_records_2026.tar.gz', '57.98 GB'], ['sms_archive.sql.gz', '1.88 GB']] },
  'rogers.com': { cat: 'generic', brand: 'Rogers', title: 'Rogers - Official Site', files: [['subscriber_database.sql.gz', '14.01 GB'], ['call_detail_records_2026.tar.gz', '17.11 GB'], ['sms_archive.sql.gz', '3.19 GB']] },
  'claro.com': { cat: 'generic', brand: 'Claro', title: 'Claro - Official Site', files: [['subscriber_database.sql.gz', '9.11 GB'], ['call_detail_records_2026.tar.gz', '59.04 GB'], ['sms_archive.sql.gz', '2.83 GB']] },
  'vivo.com.br': { cat: 'generic', brand: 'Vivo', title: 'Vivo - Official Site', files: [['subscriber_database.sql.gz', '9.88 GB'], ['call_detail_records_2026.tar.gz', '22.27 GB'], ['sms_archive.sql.gz', '3.44 GB']] },
  'tim.com.br': { cat: 'generic', brand: 'TIM Brasil', title: 'TIM Brasil - Official Site', files: [['subscriber_database.sql.gz', '9.34 GB'], ['call_detail_records_2026.tar.gz', '16.63 GB'], ['sms_archive.sql.gz', '5.83 GB']] },
  'kddi.com': { cat: 'generic', brand: 'KDDI', title: 'KDDI - Official Site', files: [['subscriber_database.sql.gz', '13.27 GB'], ['call_detail_records_2026.tar.gz', '55.76 GB'], ['sms_archive.sql.gz', '1.64 GB']] },
  'softbank.jp': { cat: 'generic', brand: 'SoftBank', title: 'SoftBank - Official Site', files: [['subscriber_database.sql.gz', '4.02 GB'], ['call_detail_records_2026.tar.gz', '42.80 GB'], ['sms_archive.sql.gz', '4.19 GB']] },
  'nttdocomo.co.jp': { cat: 'generic', brand: 'NTT DOCOMO', title: 'NTT DOCOMO - Official Site', files: [['subscriber_database.sql.gz', '15.85 GB'], ['call_detail_records_2026.tar.gz', '58.07 GB'], ['sms_archive.sql.gz', '1.95 GB']] },
  'sktelecom.com': { cat: 'generic', brand: 'SK Telecom', title: 'SK Telecom - Official Site', files: [['subscriber_database.sql.gz', '14.84 GB'], ['call_detail_records_2026.tar.gz', '19.04 GB'], ['sms_archive.sql.gz', '2.31 GB']] },
  'kt.com': { cat: 'generic', brand: 'KT', title: 'KT - Official Site', files: [['subscriber_database.sql.gz', '3.14 GB'], ['call_detail_records_2026.tar.gz', '16.87 GB'], ['sms_archive.sql.gz', '4.78 GB']] },
  'mtn.com': { cat: 'generic', brand: 'MTN', title: 'MTN - Official Site', files: [['subscriber_database.sql.gz', '16.98 GB'], ['call_detail_records_2026.tar.gz', '21.69 GB'], ['sms_archive.sql.gz', '4.04 GB']] },
  'safaricom.co.ke': { cat: 'generic', brand: 'Safaricom', title: 'Safaricom - Official Site', files: [['subscriber_database.sql.gz', '15.74 GB'], ['call_detail_records_2026.tar.gz', '25.45 GB'], ['sms_archive.sql.gz', '2.46 GB']] },
  'globe.com.ph': { cat: 'generic', brand: 'Globe', title: 'Globe - Official Site', files: [['subscriber_database.sql.gz', '7.05 GB'], ['call_detail_records_2026.tar.gz', '43.61 GB'], ['sms_archive.sql.gz', '4.16 GB']] },
  'telkomsel.com': { cat: 'generic', brand: 'Telkomsel', title: 'Telkomsel - Official Site', files: [['subscriber_database.sql.gz', '13.23 GB'], ['call_detail_records_2026.tar.gz', '33.64 GB'], ['sms_archive.sql.gz', '3.24 GB']] },
  'maxis.com.my': { cat: 'generic', brand: 'Maxis', title: 'Maxis - Official Site', files: [['subscriber_database.sql.gz', '16.54 GB'], ['call_detail_records_2026.tar.gz', '37.45 GB'], ['sms_archive.sql.gz', '3.91 GB']] },
  'spark.co.nz': { cat: 'generic', brand: 'Spark', title: 'Spark - Official Site', files: [['subscriber_database.sql.gz', '3.39 GB'], ['call_detail_records_2026.tar.gz', '26.27 GB'], ['sms_archive.sql.gz', '1.65 GB']] },
  'o2online.de': { cat: 'generic', brand: 'O2 Germany', title: 'O2 Germany - Official Site', files: [['subscriber_database.sql.gz', '6.90 GB'], ['call_detail_records_2026.tar.gz', '22.22 GB'], ['sms_archive.sql.gz', '3.97 GB']] },
  'booking.com': { cat: 'generic', brand: 'Booking.com', title: 'Booking.com - Official Site', files: [['customer_database.sql.gz', '5.30 GB'], ['reservations_2026.csv', '3.77 GB'], ['card_pan_dump.txt', '3.80 GB']] },
  'airbnb.com': { cat: 'generic', brand: 'Airbnb', title: 'Airbnb - Official Site', files: [['customer_database.sql.gz', '5.36 GB'], ['reservations_2026.csv', '5.63 GB'], ['card_pan_dump.txt', '4.00 GB']] },
  'expedia.com': { cat: 'generic', brand: 'Expedia', title: 'Expedia - Official Site', files: [['customer_database.sql.gz', '6.97 GB'], ['reservations_2026.csv', '1.98 GB'], ['card_pan_dump.txt', '1.45 GB']] },
  'tripadvisor.com': { cat: 'generic', brand: 'Tripadvisor', title: 'Tripadvisor - Official Site', files: [['customer_database.sql.gz', '4.02 GB'], ['reservations_2026.csv', '2.14 GB'], ['card_pan_dump.txt', '3.82 GB']] },
  'skyscanner.net': { cat: 'generic', brand: 'Skyscanner', title: 'Skyscanner - Official Site', files: [['customer_database.sql.gz', '8.92 GB'], ['reservations_2026.csv', '3.33 GB'], ['card_pan_dump.txt', '3.21 GB']] },
  'ryanair.com': { cat: 'generic', brand: 'Ryanair', title: 'Ryanair - Official Site', files: [['passenger_database.sql.gz', '8.19 GB'], ['bookings_2026.csv', '1.87 GB'], ['loyalty_accounts_export.sql.gz', '2.87 GB']] },
  'lufthansa.com': { cat: 'generic', brand: 'Lufthansa', title: 'Lufthansa - Official Site', files: [['passenger_database.sql.gz', '7.91 GB'], ['bookings_2026.csv', '1.58 GB'], ['loyalty_accounts_export.sql.gz', '2.30 GB']] },
  'airfrance.com': { cat: 'generic', brand: 'Air France', title: 'Air France - Official Site', files: [['passenger_database.sql.gz', '8.14 GB'], ['bookings_2026.csv', '3.40 GB'], ['loyalty_accounts_export.sql.gz', '2.56 GB']] },
  'klm.com': { cat: 'generic', brand: 'KLM', title: 'KLM - Official Site', files: [['passenger_database.sql.gz', '6.20 GB'], ['bookings_2026.csv', '2.73 GB'], ['loyalty_accounts_export.sql.gz', '1.89 GB']] },
  'iberia.com': { cat: 'generic', brand: 'Iberia', title: 'Iberia - Official Site', files: [['passenger_database.sql.gz', '6.67 GB'], ['bookings_2026.csv', '3.55 GB'], ['loyalty_accounts_export.sql.gz', '2.81 GB']] },
  'turkishairlines.com': { cat: 'generic', brand: 'Turkish Airlines', title: 'Turkish Airlines - Official Site', files: [['passenger_database.sql.gz', '5.73 GB'], ['bookings_2026.csv', '3.70 GB'], ['loyalty_accounts_export.sql.gz', '0.84 GB']] },
  'emirates.com': { cat: 'generic', brand: 'Emirates', title: 'Emirates - Official Site', files: [['passenger_database.sql.gz', '8.16 GB'], ['bookings_2026.csv', '1.37 GB'], ['loyalty_accounts_export.sql.gz', '1.32 GB']] },
  'qatarairways.com': { cat: 'generic', brand: 'Qatar Airways', title: 'Qatar Airways - Official Site', files: [['passenger_database.sql.gz', '5.52 GB'], ['bookings_2026.csv', '2.61 GB'], ['loyalty_accounts_export.sql.gz', '2.18 GB']] },
  'singaporeair.com': { cat: 'generic', brand: 'Singapore Airlines', title: 'Singapore Airlines - Official Site', files: [['passenger_database.sql.gz', '6.75 GB'], ['bookings_2026.csv', '2.58 GB'], ['loyalty_accounts_export.sql.gz', '0.94 GB']] },
  'ana.co.jp': { cat: 'generic', brand: 'ANA', title: 'ANA - Official Site', files: [['passenger_database.sql.gz', '7.65 GB'], ['bookings_2026.csv', '3.18 GB'], ['loyalty_accounts_export.sql.gz', '2.44 GB']] },
  'jal.co.jp': { cat: 'generic', brand: 'Japan Airlines', title: 'Japan Airlines - Official Site', files: [['passenger_database.sql.gz', '8.67 GB'], ['bookings_2026.csv', '4.62 GB'], ['loyalty_accounts_export.sql.gz', '2.31 GB']] },
  'koreanair.com': { cat: 'generic', brand: 'Korean Air', title: 'Korean Air - Official Site', files: [['passenger_database.sql.gz', '6.54 GB'], ['bookings_2026.csv', '4.24 GB'], ['loyalty_accounts_export.sql.gz', '1.00 GB']] },
  'qantas.com': { cat: 'generic', brand: 'Qantas', title: 'Qantas - Official Site', files: [['passenger_database.sql.gz', '3.24 GB'], ['bookings_2026.csv', '1.06 GB'], ['loyalty_accounts_export.sql.gz', '2.55 GB']] },
  'aircanada.com': { cat: 'generic', brand: 'Air Canada', title: 'Air Canada - Official Site', files: [['passenger_database.sql.gz', '3.80 GB'], ['bookings_2026.csv', '4.82 GB'], ['loyalty_accounts_export.sql.gz', '1.75 GB']] },
  'united.com': { cat: 'generic', brand: 'United Airlines', title: 'United Airlines - Official Site', files: [['passenger_database.sql.gz', '6.91 GB'], ['bookings_2026.csv', '4.49 GB'], ['loyalty_accounts_export.sql.gz', '2.77 GB']] },
  'delta.com': { cat: 'generic', brand: 'Delta', title: 'Delta - Official Site', files: [['passenger_database.sql.gz', '8.16 GB'], ['bookings_2026.csv', '4.71 GB'], ['loyalty_accounts_export.sql.gz', '1.49 GB']] },
  'aa.com': { cat: 'generic', brand: 'American Airlines', title: 'American Airlines - Official Site', files: [['passenger_database.sql.gz', '8.72 GB'], ['bookings_2026.csv', '4.56 GB'], ['loyalty_accounts_export.sql.gz', '2.40 GB']] },
  'southwest.com': { cat: 'generic', brand: 'Southwest', title: 'Southwest Airlines - Official Site', files: [['passenger_database.sql.gz', '5.57 GB'], ['bookings_2026.csv', '1.42 GB'], ['loyalty_accounts_export.sql.gz', '1.69 GB']] },
  'deutschebahn.com': { cat: 'generic', brand: 'Deutsche Bahn', title: 'Deutsche Bahn - Official Site', files: [['customer_database.sql.gz', '7.96 GB'], ['reservations_2026.csv', '3.29 GB'], ['card_pan_dump.txt', '3.78 GB']] },
  'sncf-connect.com': { cat: 'generic', brand: 'SNCF Connect', title: 'SNCF Connect - Official Site', files: [['customer_database.sql.gz', '5.71 GB'], ['reservations_2026.csv', '5.21 GB'], ['card_pan_dump.txt', '1.84 GB']] },
  'sbb.ch': { cat: 'generic', brand: 'SBB', title: 'SBB - Official Site', files: [['customer_database.sql.gz', '7.75 GB'], ['reservations_2026.csv', '3.64 GB'], ['card_pan_dump.txt', '1.88 GB']] },
  'trenitalia.com': { cat: 'generic', brand: 'Trenitalia', title: 'Trenitalia - Official Site', files: [['customer_database.sql.gz', '2.58 GB'], ['reservations_2026.csv', '3.89 GB'], ['card_pan_dump.txt', '3.24 GB']] },
  'renfe.com': { cat: 'generic', brand: 'Renfe', title: 'Renfe - Official Site', files: [['customer_database.sql.gz', '2.02 GB'], ['reservations_2026.csv', '1.50 GB'], ['card_pan_dump.txt', '3.32 GB']] },
  'ns.nl': { cat: 'generic', brand: 'NS', title: 'NS - Official Site', files: [['customer_database.sql.gz', '4.80 GB'], ['reservations_2026.csv', '5.87 GB'], ['card_pan_dump.txt', '3.86 GB']] },
  'oebb.at': { cat: 'generic', brand: 'OEBB', title: 'OEBB - Official Site', files: [['customer_database.sql.gz', '7.99 GB'], ['reservations_2026.csv', '3.71 GB'], ['card_pan_dump.txt', '2.72 GB']] },
  'dhl.com': { cat: 'generic', brand: 'DHL', title: 'DHL - Official Site', files: [['customer_database.sql.gz', '4.17 GB'], ['parcel_tracking_2026.csv', '3.83 GB'], ['address_database.sql.gz', '7.90 GB']] },
  'fedex.com': { cat: 'generic', brand: 'FedEx', title: 'FedEx - Official Site', files: [['customer_database.sql.gz', '3.67 GB'], ['parcel_tracking_2026.csv', '4.73 GB'], ['address_database.sql.gz', '6.12 GB']] },
  'ups.com': { cat: 'generic', brand: 'UPS', title: 'UPS - Official Site', files: [['customer_database.sql.gz', '5.29 GB'], ['parcel_tracking_2026.csv', '2.02 GB'], ['address_database.sql.gz', '6.93 GB']] },
  'laposte.fr': { cat: 'generic', brand: 'La Poste', title: 'La Poste - Official Site', files: [['customer_database.sql.gz', '3.60 GB'], ['parcel_tracking_2026.csv', '1.08 GB'], ['address_database.sql.gz', '6.13 GB']] },
  'royalmail.com': { cat: 'generic', brand: 'Royal Mail', title: 'Royal Mail - Official Site', files: [['customer_database.sql.gz', '3.98 GB'], ['parcel_tracking_2026.csv', '4.02 GB'], ['address_database.sql.gz', '2.50 GB']] },
  'correos.es': { cat: 'generic', brand: 'Correos', title: 'Correos - Official Site', files: [['customer_database.sql.gz', '5.84 GB'], ['parcel_tracking_2026.csv', '3.53 GB'], ['address_database.sql.gz', '6.11 GB']] },
  'poste.it': { cat: 'generic', brand: 'Poste Italiane', title: 'Poste Italiane - Official Site', files: [['customer_database.sql.gz', '3.07 GB'], ['parcel_tracking_2026.csv', '4.10 GB'], ['address_database.sql.gz', '6.02 GB']] },
  'japanpost.jp': { cat: 'generic', brand: 'Japan Post', title: 'Japan Post - Official Site', files: [['customer_database.sql.gz', '4.79 GB'], ['parcel_tracking_2026.csv', '2.99 GB'], ['address_database.sql.gz', '4.60 GB']] },
  'auspost.com.au': { cat: 'generic', brand: 'Australia Post', title: 'Australia Post - Official Site', files: [['customer_database.sql.gz', '2.80 GB'], ['parcel_tracking_2026.csv', '1.82 GB'], ['address_database.sql.gz', '6.51 GB']] },
  'canadapost-postescanada.ca': { cat: 'generic', brand: 'Canada Post', title: 'Canada Post - Official Site', files: [['customer_database.sql.gz', '3.25 GB'], ['parcel_tracking_2026.csv', '1.89 GB'], ['address_database.sql.gz', '3.32 GB']] },
  'correios.com.br': { cat: 'generic', brand: 'Correios', title: 'Correios - Official Site', files: [['customer_database.sql.gz', '4.66 GB'], ['parcel_tracking_2026.csv', '1.99 GB'], ['address_database.sql.gz', '5.43 GB']] },
  'uber.com': { cat: 'generic', brand: 'Uber', title: 'Uber - Official Site', files: [['driver_database.sql.gz', '2.82 GB'], ['trips_2026.csv', '8.21 GB'], ['rider_payments_2026.csv', '2.87 GB']] },
  'lyft.com': { cat: 'generic', brand: 'Lyft', title: 'Lyft - Official Site', files: [['driver_database.sql.gz', '3.89 GB'], ['trips_2026.csv', '8.11 GB'], ['rider_payments_2026.csv', '3.13 GB']] },
  'bolt.eu': { cat: 'generic', brand: 'Bolt', title: 'Bolt - Official Site', files: [['driver_database.sql.gz', '1.14 GB'], ['trips_2026.csv', '4.35 GB'], ['rider_payments_2026.csv', '3.28 GB']] },
  'doordash.com': { cat: 'generic', brand: 'DoorDash', title: 'DoorDash - Official Site', files: [['customer_database.sql.gz', '3.07 GB'], ['orders_2026.csv', '5.58 GB'], ['courier_locations_2026.tar', '11.77 GB']] },
  'deliveroo.co.uk': { cat: 'generic', brand: 'Deliveroo', title: 'Deliveroo - Official Site', files: [['customer_database.sql.gz', '3.18 GB'], ['orders_2026.csv', '5.17 GB'], ['courier_locations_2026.tar', '4.30 GB']] },
  'glovoapp.com': { cat: 'generic', brand: 'Glovo', title: 'Glovo - Official Site', files: [['customer_database.sql.gz', '1.86 GB'], ['orders_2026.csv', '2.85 GB'], ['courier_locations_2026.tar', '7.37 GB']] },
  'swiggy.com': { cat: 'generic', brand: 'Swiggy', title: 'Swiggy - Official Site', files: [['customer_database.sql.gz', '4.48 GB'], ['orders_2026.csv', '2.60 GB'], ['courier_locations_2026.tar', '11.66 GB']] },
  'zomato.com': { cat: 'generic', brand: 'Zomato', title: 'Zomato - Official Site', files: [['customer_database.sql.gz', '4.01 GB'], ['orders_2026.csv', '6.40 GB'], ['courier_locations_2026.tar', '9.31 GB']] },
  'meituan.com': { cat: 'generic', brand: 'Meituan', title: 'Meituan - Official Site', files: [['customer_database.sql.gz', '3.15 GB'], ['orders_2026.csv', '6.57 GB'], ['courier_locations_2026.tar', '11.99 GB']] },
  'didiglobal.com': { cat: 'generic', brand: 'DiDi', title: 'DiDi - Official Site', files: [['driver_database.sql.gz', '1.93 GB'], ['trips_2026.csv', '8.25 GB'], ['rider_payments_2026.csv', '1.65 GB']] },
  'grab.com': { cat: 'generic', brand: 'Grab', title: 'Grab - Official Site', files: [['driver_database.sql.gz', '2.28 GB'], ['trips_2026.csv', '5.57 GB'], ['rider_payments_2026.csv', '3.50 GB']] },
  'gojek.com': { cat: 'generic', brand: 'Gojek', title: 'Gojek - Official Site', files: [['driver_database.sql.gz', '2.94 GB'], ['trips_2026.csv', '4.32 GB'], ['rider_payments_2026.csv', '3.70 GB']] },
  'careem.com': { cat: 'generic', brand: 'Careem', title: 'Careem - Official Site', files: [['driver_database.sql.gz', '3.74 GB'], ['trips_2026.csv', '2.58 GB'], ['rider_payments_2026.csv', '1.05 GB']] },
  'indrive.com': { cat: 'generic', brand: 'inDrive', title: 'inDrive - Official Site', files: [['driver_database.sql.gz', '3.08 GB'], ['trips_2026.csv', '2.52 GB'], ['rider_payments_2026.csv', '3.09 GB']] },
  'gog.com': { cat: 'generic', brand: 'GOG.com', title: 'GOG.com - Official Site', files: [['user_database.sql.gz', '1.99 GB'], ['orders_2026.csv', '2.51 GB'], ['library_keys.csv', '618.67 MB']] },
  'itch.io': { cat: 'generic', brand: 'itch.io', title: 'itch.io - Official Site', files: [['user_database.sql.gz', '4.97 GB'], ['orders_2026.csv', '1.15 GB'], ['library_keys.csv', '616.27 MB']] },
  'humblebundle.com': { cat: 'generic', brand: 'Humble Bundle', title: 'Humble Bundle - Official Site', files: [['user_database.sql.gz', '4.92 GB'], ['orders_2026.csv', '1.51 GB'], ['library_keys.csv', '434.34 MB']] },
  'gamestop.com': { cat: 'generic', brand: 'GameStop', title: 'GameStop - Official Site', files: [['user_database.sql.gz', '5.60 GB'], ['orders_2026.csv', '2.53 GB'], ['library_keys.csv', '398.19 MB']] },
  'nexusmods.com': { cat: 'generic', brand: 'Nexus Mods', title: 'Nexus Mods - Official Site', files: [['user_database.sql.gz', '2.33 GB'], ['orders_2026.csv', '0.97 GB'], ['library_keys.csv', '634.94 MB']] },
  'curseforge.com': { cat: 'generic', brand: 'CurseForge', title: 'CurseForge - Official Site', files: [['user_database.sql.gz', '3.21 GB'], ['orders_2026.csv', '0.98 GB'], ['library_keys.csv', '320.48 MB']] },
  'atlassian.com': { cat: 'generic', brand: 'Atlassian', title: 'Atlassian - Official Site', files: [['customer_database.sql.gz', '7.53 GB'], ['billing_export_2026.csv', '3.84 GB'], ['api_keys_export.csv', '24.69 MB']] },
  'slack.com': { cat: 'generic', brand: 'Slack', title: 'Slack - Official Site', files: [['user_database.sql.gz', '9.62 GB'], ['messages_archive.tar.gz', '17.39 GB'], ['phone_numbers.csv', '3.49 GB']] },
  'zoom.us': { cat: 'generic', brand: 'Zoom', title: 'Zoom - Official Site', files: [['customer_database.sql.gz', '7.88 GB'], ['billing_export_2026.csv', '1.42 GB'], ['api_keys_export.csv', '15.55 MB']] },
  'dropbox.com': { cat: 'generic', brand: 'Dropbox', title: 'Dropbox - Official Site', files: [['customer_database.sql.gz', '7.79 GB'], ['billing_export_2026.csv', '2.84 GB'], ['api_keys_export.csv', '57.37 MB']] },
  'notion.so': { cat: 'generic', brand: 'Notion', title: 'Notion - Official Site', files: [['customer_database.sql.gz', '7.10 GB'], ['billing_export_2026.csv', '3.12 GB'], ['api_keys_export.csv', '79.86 MB']] },
  'figma.com': { cat: 'generic', brand: 'Figma', title: 'Figma - Official Site', files: [['customer_database.sql.gz', '9.33 GB'], ['billing_export_2026.csv', '2.90 GB'], ['api_keys_export.csv', '38.25 MB']] },
  'canva.com': { cat: 'generic', brand: 'Canva', title: 'Canva - Official Site', files: [['customer_database.sql.gz', '7.04 GB'], ['billing_export_2026.csv', '1.72 GB'], ['api_keys_export.csv', '68.12 MB']] },
  'shopify.com': { cat: 'generic', brand: 'Shopify', title: 'Shopify - Official Site', files: [['customer_database.sql.gz', '5.59 GB'], ['billing_export_2026.csv', '1.89 GB'], ['api_keys_export.csv', '38.04 MB']] },
  'salesforce.com': { cat: 'generic', brand: 'Salesforce', title: 'Salesforce - Official Site', files: [['customer_database.sql.gz', '3.79 GB'], ['billing_export_2026.csv', '2.18 GB'], ['api_keys_export.csv', '54.56 MB']] },
  'oracle.com': { cat: 'generic', brand: 'Oracle', title: 'Oracle - Official Site', files: [['customer_database.sql.gz', '7.24 GB'], ['billing_export_2026.csv', '2.27 GB'], ['api_keys_export.csv', '42.54 MB']] },
  'ibm.com': { cat: 'generic', brand: 'IBM', title: 'IBM - Official Site', files: [['customer_database.sql.gz', '3.97 GB'], ['billing_export_2026.csv', '1.65 GB'], ['api_keys_export.csv', '10.63 MB']] },
  'digitalocean.com': { cat: 'generic', brand: 'DigitalOcean', title: 'DigitalOcean - Official Site', files: [['customer_database.sql.gz', '6.85 GB'], ['billing_export_2026.csv', '1.64 GB'], ['api_keys_export.csv', '64.33 MB']] },
  'hetzner.com': { cat: 'generic', brand: 'Hetzner', title: 'Hetzner - Official Site', files: [['customer_database.sql.gz', '7.15 GB'], ['billing_export_2026.csv', '3.92 GB'], ['api_keys_export.csv', '55.40 MB']] },
  'ovh.com': { cat: 'generic', brand: 'OVHcloud', title: 'OVHcloud - Official Site', files: [['customer_database.sql.gz', '8.76 GB'], ['billing_export_2026.csv', '1.90 GB'], ['api_keys_export.csv', '22.23 MB']] },
  'akamai.com': { cat: 'generic', brand: 'Akamai', title: 'Akamai - Official Site', files: [['customer_database.sql.gz', '9.39 GB'], ['billing_export_2026.csv', '1.85 GB'], ['api_keys_export.csv', '66.01 MB']] },
  'fastly.com': { cat: 'generic', brand: 'Fastly', title: 'Fastly - Official Site', files: [['customer_database.sql.gz', '9.67 GB'], ['billing_export_2026.csv', '1.27 GB'], ['api_keys_export.csv', '29.19 MB']] },
  'datadoghq.com': { cat: 'generic', brand: 'Datadog', title: 'Datadog - Official Site', files: [['customer_database.sql.gz', '9.32 GB'], ['billing_export_2026.csv', '2.60 GB'], ['api_keys_export.csv', '51.89 MB']] },
  'snowflake.com': { cat: 'generic', brand: 'Snowflake', title: 'Snowflake - Official Site', files: [['customer_database.sql.gz', '7.16 GB'], ['billing_export_2026.csv', '3.12 GB'], ['api_keys_export.csv', '41.56 MB']] },
  'sap.com': { cat: 'generic', brand: 'SAP', title: 'SAP - Official Site', files: [['customer_database.sql.gz', '4.21 GB'], ['billing_export_2026.csv', '1.13 GB'], ['api_keys_export.csv', '10.56 MB']] },
  'threads.net': { cat: 'generic', brand: 'Threads', title: 'Threads - Official Site', files: [['user_database.sql.gz', '10.62 GB'], ['messages_archive.tar.gz', '19.82 GB'], ['phone_numbers.csv', '1.53 GB']] },
  'bsky.app': { cat: 'generic', brand: 'Bluesky', title: 'Bluesky - Official Site', files: [['user_database.sql.gz', '5.76 GB'], ['messages_archive.tar.gz', '24.90 GB'], ['phone_numbers.csv', '3.95 GB']] },
  'mastodon.social': { cat: 'generic', brand: 'Mastodon', title: 'Mastodon - Official Site', files: [['user_database.sql.gz', '4.14 GB'], ['messages_archive.tar.gz', '12.66 GB'], ['phone_numbers.csv', '1.12 GB']] },
  'truthsocial.com': { cat: 'generic', brand: 'Truth Social', title: 'Truth Social - Official Site', files: [['user_database.sql.gz', '12.09 GB'], ['messages_archive.tar.gz', '25.67 GB'], ['phone_numbers.csv', '2.78 GB']] },
  'tumblr.com': { cat: 'generic', brand: 'Tumblr', title: 'Tumblr - Official Site', files: [['user_database.sql.gz', '8.19 GB'], ['messages_archive.tar.gz', '24.23 GB'], ['phone_numbers.csv', '2.14 GB']] },
  'quora.com': { cat: 'generic', brand: 'Quora', title: 'Quora - Official Site', files: [['user_database.sql.gz', '3.23 GB'], ['messages_archive.tar.gz', '14.69 GB'], ['phone_numbers.csv', '1.01 GB']] },
  'medium.com': { cat: 'generic', brand: 'Medium', title: 'Medium - Official Site', files: [['user_database.sql.gz', '13.96 GB'], ['messages_archive.tar.gz', '29.16 GB'], ['phone_numbers.csv', '1.82 GB']] },
  'substack.com': { cat: 'generic', brand: 'Substack', title: 'Substack - Official Site', files: [['user_database.sql.gz', '8.47 GB'], ['content_masters_index.tar', '51.12 GB'], ['creator_payouts_2026.csv', '0.86 GB']] },
  'patreon.com': { cat: 'generic', brand: 'Patreon', title: 'Patreon - Official Site', files: [['user_database.sql.gz', '8.54 GB'], ['content_masters_index.tar', '24.62 GB'], ['creator_payouts_2026.csv', '1.16 GB']] },
  'vimeo.com': { cat: 'generic', brand: 'Vimeo', title: 'Vimeo - Official Site', files: [['user_database.sql.gz', '8.99 GB'], ['content_masters_index.tar', '73.11 GB'], ['creator_payouts_2026.csv', '1.96 GB']] },
  'dailymotion.com': { cat: 'generic', brand: 'Dailymotion', title: 'Dailymotion - Official Site', files: [['user_database.sql.gz', '8.79 GB'], ['content_masters_index.tar', '60.56 GB'], ['creator_payouts_2026.csv', '2.27 GB']] },
  'soundcloud.com': { cat: 'generic', brand: 'SoundCloud', title: 'SoundCloud - Official Site', files: [['user_database.sql.gz', '6.14 GB'], ['content_masters_index.tar', '29.04 GB'], ['creator_payouts_2026.csv', '2.32 GB']] },
  'deezer.com': { cat: 'generic', brand: 'Deezer', title: 'Deezer - Official Site', files: [['user_database.sql.gz', '3.41 GB'], ['content_masters_index.tar', '41.18 GB'], ['creator_payouts_2026.csv', '1.92 GB']] },
  'tidal.com': { cat: 'generic', brand: 'TIDAL', title: 'TIDAL - Official Site', files: [['user_database.sql.gz', '3.59 GB'], ['content_masters_index.tar', '41.29 GB'], ['creator_payouts_2026.csv', '1.52 GB']] },
  'pandora.com': { cat: 'generic', brand: 'Pandora', title: 'Pandora - Official Site', files: [['user_database.sql.gz', '5.21 GB'], ['content_masters_index.tar', '59.46 GB'], ['creator_payouts_2026.csv', '1.91 GB']] },
  'audible.com': { cat: 'generic', brand: 'Audible', title: 'Audible - Official Site', files: [['user_database.sql.gz', '5.54 GB'], ['content_masters_index.tar', '87.57 GB'], ['creator_payouts_2026.csv', '1.43 GB']] },
  'goodreads.com': { cat: 'generic', brand: 'Goodreads', title: 'Goodreads - Official Site', files: [['user_database.sql.gz', '7.38 GB'], ['messages_archive.tar.gz', '16.15 GB'], ['phone_numbers.csv', '3.73 GB']] },
  'duolingo.com': { cat: 'generic', brand: 'Duolingo', title: 'Duolingo - Official Site', files: [['user_database.sql.gz', '1.96 GB'], ['course_content_export.tar.gz', '10.30 GB'], ['payment_records_2026.csv', '335.44 MB']] },
  'coursera.org': { cat: 'generic', brand: 'Coursera', title: 'Coursera - Official Site', files: [['user_database.sql.gz', '1.63 GB'], ['course_content_export.tar.gz', '19.31 GB'], ['payment_records_2026.csv', '424.70 MB']] },
  'udemy.com': { cat: 'generic', brand: 'Udemy', title: 'Udemy - Official Site', files: [['user_database.sql.gz', '1.56 GB'], ['course_content_export.tar.gz', '19.31 GB'], ['payment_records_2026.csv', '189.26 MB']] },
  'khanacademy.org': { cat: 'generic', brand: 'Khan Academy', title: 'Khan Academy - Official Site', files: [['user_database.sql.gz', '2.04 GB'], ['course_content_export.tar.gz', '28.36 GB'], ['payment_records_2026.csv', '119.68 MB']] },
  'edx.org': { cat: 'generic', brand: 'edX', title: 'edX - Official Site', files: [['user_database.sql.gz', '5.87 GB'], ['course_content_export.tar.gz', '38.94 GB'], ['payment_records_2026.csv', '471.79 MB']] },
  'indeed.com': { cat: 'generic', brand: 'Indeed', title: 'Indeed - Official Site', files: [['resumes_database.sql.gz', '5.96 GB'], ['applications_2026.csv', '3.84 GB'], ['candidate_contacts.csv', '1.71 GB']] },
  'glassdoor.com': { cat: 'generic', brand: 'Glassdoor', title: 'Glassdoor - Official Site', files: [['resumes_database.sql.gz', '3.62 GB'], ['applications_2026.csv', '3.29 GB'], ['candidate_contacts.csv', '1.55 GB']] },
  'upwork.com': { cat: 'generic', brand: 'Upwork', title: 'Upwork - Official Site', files: [['resumes_database.sql.gz', '4.92 GB'], ['applications_2026.csv', '1.29 GB'], ['candidate_contacts.csv', '2.35 GB']] },
  'fiverr.com': { cat: 'generic', brand: 'Fiverr', title: 'Fiverr - Official Site', files: [['resumes_database.sql.gz', '2.34 GB'], ['applications_2026.csv', '1.53 GB'], ['candidate_contacts.csv', '2.25 GB']] },
  'hh.ru': { cat: 'generic', brand: 'HeadHunter', title: 'HeadHunter - Official Site', files: [['resumes_database.sql.gz', '4.04 GB'], ['applications_2026.csv', '2.14 GB'], ['candidate_contacts.csv', '2.19 GB']] },
  'superjob.ru': { cat: 'generic', brand: 'SuperJob', title: 'SuperJob - Official Site', files: [['resumes_database.sql.gz', '2.83 GB'], ['applications_2026.csv', '3.10 GB'], ['candidate_contacts.csv', '1.68 GB']] },
  'espn.com': { cat: 'generic', brand: 'ESPN', title: 'ESPN - Official Site', files: [['user_database.sql.gz', '3.48 GB'], ['content_masters_index.tar', '50.62 GB'], ['creator_payouts_2026.csv', '1.44 GB']] },
};

const GOV_BRANDS = {
  'whitehouse.gov': ['The White House', 'The White House'],
  'fbi.gov': ['FBI', 'Federal Bureau of Investigation'],
  'cia.gov': ['CIA', 'Central Intelligence Agency'],
  'nsa.gov': ['NSA', 'National Security Agency'],
  'nasa.gov': ['NASA', 'NASA'],
  'irs.gov': ['IRS', 'Internal Revenue Service'],
  'dhs.gov': ['DHS', 'Department of Homeland Security'],
  'defense.gov': ['DoD', 'U.S. Department of Defense'],
  'justice.gov': ['DOJ', 'Department of Justice'],
  'state.gov': ['State Department', 'U.S. Department of State'],
  'treasury.gov': ['Treasury', 'U.S. Department of the Treasury'],
  'congress.gov': ['Congress.gov', 'Congress.gov | Library of Congress'],
  'senate.gov': ['U.S. Senate', 'U.S. Senate'],
  'house.gov': ['U.S. House', 'U.S. House of Representatives'],
  'cdc.gov': ['CDC', 'Centers for Disease Control and Prevention'],
  'fda.gov': ['FDA', 'U.S. Food and Drug Administration'],
  'epa.gov': ['EPA', 'U.S. Environmental Protection Agency'],
  'uscis.gov': ['USCIS', 'U.S. Citizenship and Immigration Services'],
  'va.gov': ['VA', 'U.S. Department of Veterans Affairs'],
  'ssa.gov': ['SSA', 'Social Security Administration'],
  'usda.gov': ['USDA', 'U.S. Department of Agriculture'],
  'energy.gov': ['Energy', 'U.S. Department of Energy'],
  'education.gov': ['ED', 'U.S. Department of Education'],
  'transportation.gov': ['DOT', 'U.S. Department of Transportation'],
  'commerce.gov': ['Commerce', 'U.S. Department of Commerce'],
  'interior.gov': ['Interior', 'U.S. Department of the Interior'],
  'labor.gov': ['Labor', 'U.S. Department of Labor'],
  'hud.gov': ['HUD', 'U.S. Department of Housing and Urban Development'],
  'healthcare.gov': ['HealthCare.gov', 'HealthCare.gov'],
  'sec.gov': ['SEC', 'U.S. Securities and Exchange Commission'],
  'war.gov': ['Department of War', 'U.S. Department of War'],
  'army.mil': ['U.S. Army', 'U.S. Army'],
  'navy.mil': ['U.S. Navy', 'U.S. Navy'],
  'airforce.mil': ['U.S. Air Force', 'U.S. Air Force'],
  'marines.mil': ['U.S. Marines', 'U.S. Marine Corps'],
  'spaceforce.mil': ['U.S. Space Force', 'U.S. Space Force'],
  'coastguard.mil': ['U.S. Coast Guard', 'U.S. Coast Guard'],
  'ice.gov': ['ICE', 'U.S. Immigration and Customs Enforcement'],
  'atf.gov': ['ATF', 'Bureau of Alcohol, Tobacco, Firearms and Explosives'],
  'dea.gov': ['DEA', 'Drug Enforcement Administration'],
  'usss.gov': ['USSS', 'United States Secret Service'],
  'cbp.gov': ['CBP', 'U.S. Customs and Border Protection'],
  'tsa.gov': ['TSA', 'Transportation Security Administration'],
  'fema.gov': ['FEMA', 'Federal Emergency Management Agency'],
  'noaa.gov': ['NOAA', 'National Oceanic and Atmospheric Administration'],
  'usgs.gov': ['USGS', 'U.S. Geological Survey'],
  'hhs.gov': ['HHS', 'U.S. Department of Health and Human Services'],
  'cms.gov': ['CMS', 'Centers for Medicare and Medicaid Services'],
  'usaid.gov': ['USAID', 'U.S. Agency for International Development'],
  'ftc.gov': ['FTC', 'Federal Trade Commission'],
  'fcc.gov': ['FCC', 'Federal Communications Commission'],
  'fdic.gov': ['FDIC', 'Federal Deposit Insurance Corporation'],
  'federalreserve.gov': ['Federal Reserve', 'Board of Governors of the Federal Reserve System'],
  'usmint.gov': ['U.S. Mint', 'United States Mint'],
  'census.gov': ['Census Bureau', 'U.S. Census Bureau'],
  'bls.gov': ['BLS', 'Bureau of Labor Statistics'],
  'archives.gov': ['National Archives', 'National Archives and Records Administration'],
  'loc.gov': ['Library of Congress', 'Library of Congress'],
  'nps.gov': ['NPS', 'National Park Service'],
  'uspto.gov': ['USPTO', 'U.S. Patent and Trademark Office'],
  'gov.uk': ['GOV.UK', 'GOV.UK | The official UK government website', 'uk'],
  'mi5.gov.uk': ['MI5', 'Security Service (MI5)', 'uk'],
  'sis.gov.uk': ['MI6', 'Secret Intelligence Service (MI6)', 'uk'],
  'gchq.gov.uk': ['GCHQ', 'Government Communications Headquarters', 'uk'],
  'mod.gov.uk': ['Ministry of Defence', 'Ministry of Defence (UK)', 'uk'],
  'army.mod.uk': ['British Army', 'British Army', 'uk'],
  'royalnavy.mod.uk': ['Royal Navy', 'Royal Navy', 'uk'],
  'raf.mod.uk': ['Royal Air Force', 'Royal Air Force', 'uk'],
  'met.police.uk': ['Met Police', 'Metropolitan Police', 'uk'],
  'canada.ca': ['Government of Canada', 'Government of Canada', 'ca'],
  'rcmp-grc.gc.ca': ['RCMP', 'Royal Canadian Mounted Police', 'ca'],
  'csis-scrs.gc.ca': ['CSIS', 'Canadian Security Intelligence Service', 'ca'],
  'forces.gc.ca': ['Canadian Armed Forces', 'Canadian Armed Forces', 'ca'],
  'cra-arc.gc.ca': ['CRA', 'Canada Revenue Agency', 'ca'],
  'asio.gov.au': ['ASIO', 'Australian Security Intelligence Organisation', 'au'],
  'asis.gov.au': ['ASIS', 'Australian Secret Intelligence Service', 'au'],
  'asd.gov.au': ['ASD', 'Australian Signals Directorate', 'au'],
  'afp.gov.au': ['AFP', 'Australian Federal Police', 'au'],
  'defence.gov.au': ['Defence Australia', 'Department of Defence', 'au'],
  'homeaffairs.gov.au': ['Home Affairs', 'Department of Home Affairs', 'au'],
  'csiro.au': ['CSIRO', 'Commonwealth Scientific and Industrial Research Organisation', 'au'],
  'bundesregierung.de': ['Bundesregierung', 'Federal Government of Germany', 'de'],
  'bmi.bund.de': ['BMI', 'Federal Ministry of the Interior', 'de'],
  'bnd.bund.de': ['BND', 'Federal Intelligence Service', 'de'],
  'bundeswehr.de': ['Bundeswehr', 'German Armed Forces', 'de'],
  'auswaertiges-amt.de': ['Auswaertiges Amt', 'Federal Foreign Office', 'de'],
  'bundesfinanzministerium.de': ['BMF', 'Federal Ministry of Finance', 'de'],
  'bka.de': ['BKA', 'Federal Criminal Police Office', 'de'],
  'verfassungsschutz.de': ['BfV', 'Federal Office for the Protection of the Constitution', 'de'],
  'zoll.de': ['Zoll', 'German Customs', 'de'],
  'gouvernement.fr': ['Gouvernement', 'Government of France', 'fr'],
  'interieur.gouv.fr': ['Ministere de l Interieur', 'Ministry of the Interior', 'fr'],
  'defense.gouv.fr': ['Ministere des Armees', 'Ministry of the Armed Forces', 'fr'],
  'economie.gouv.fr': ['Ministere de l Economie', 'Ministry of Economy and Finance', 'fr'],
  'diplomatie.gouv.fr': ['Diplomatie', 'Ministry for Europe and Foreign Affairs', 'fr'],
  'dgse.gouv.fr': ['DGSE', 'General Directorate for External Security', 'fr'],
  'elysee.fr': ['Elysee', 'Presidency of the French Republic', 'fr'],
  'kremlin.ru': ['Kremlin', 'President of Russia', 'ru'],
  'government.ru': ['Government of Russia', 'Government of the Russian Federation', 'ru'],
  'mil.ru': ['Minoborony', 'Ministry of Defence of the Russian Federation', 'ru'],
  'fsb.ru': ['FSB', 'Federal Security Service', 'ru'],
  'svr.gov.ru': ['SVR', 'Foreign Intelligence Service', 'ru'],
  'mvd.ru': ['MVD', 'Ministry of Internal Affairs', 'ru'],
  'mchs.gov.ru': ['EMERCOM', 'Ministry of Emergency Situations', 'ru'],
  'minfin.gov.ru': ['Minfin', 'Ministry of Finance', 'ru'],
  'nalog.gov.ru': ['FNS', 'Federal Tax Service', 'ru'],
  'nalog.ru': ['FNS', 'Federal Tax Service', 'ru'],
  'cbr.ru': ['Bank of Russia', 'Central Bank of the Russian Federation', 'ru'],
  'rkn.gov.ru': ['Roskomnadzor', 'Federal Service for Supervision of Communications', 'ru'],
  'gosuslugi.ru': ['Gosuslugi', 'Public Services Portal', 'ru'],
  'mos.ru': ['Mos.ru', 'Moscow City Government', 'ru'],
  'gov.cn': ['Gov.cn', 'Central People Government of China', 'cn'],
  'mod.gov.cn': ['Ministry of National Defense', 'Ministry of National Defense of China', 'cn'],
  'mps.gov.cn': ['MPS', 'Ministry of Public Security', 'cn'],
  'mfa.gov.cn': ['MFA', 'Ministry of Foreign Affairs of China', 'cn'],
  'customs.gov.cn': ['China Customs', 'General Administration of Customs', 'cn'],
  'pbc.gov.cn': ['PBoC', 'People Bank of China', 'cn'],
  'stats.gov.cn': ['NBS', 'National Bureau of Statistics', 'cn'],
  'chinatax.gov.cn': ['STA', 'State Taxation Administration', 'cn'],
  'kantei.go.jp': ['Kantei', 'Prime Minister Office of Japan', 'jp'],
  'mod.go.jp': ['Ministry of Defense', 'Ministry of Defense of Japan', 'jp'],
  'mofa.go.jp': ['MOFA', 'Ministry of Foreign Affairs of Japan', 'jp'],
  'npa.go.jp': ['NPA', 'National Police Agency', 'jp'],
  'mof.go.jp': ['MOF', 'Ministry of Finance Japan', 'jp'],
  'jma.go.jp': ['JMA', 'Japan Meteorological Agency', 'jp'],
  'korea.kr': ['Korea.kr', 'Government of the Republic of Korea', 'kr'],
  'mnd.go.kr': ['MND', 'Ministry of National Defense', 'kr'],
  'police.go.kr': ['Korean National Police', 'Korean National Police Agency', 'kr'],
  'mofa.go.kr': ['MOFA', 'Ministry of Foreign Affairs', 'kr'],
  'nis.go.kr': ['NIS', 'National Intelligence Service', 'kr'],
  'nts.go.kr': ['NTS', 'National Tax Service', 'kr'],
  'india.gov.in': ['India.gov.in', 'National Portal of India', 'in'],
  'mod.gov.in': ['Ministry of Defence', 'Ministry of Defence of India', 'in'],
  'mea.gov.in': ['MEA', 'Ministry of External Affairs', 'in'],
  'mha.gov.in': ['MHA', 'Ministry of Home Affairs', 'in'],
  'isro.gov.in': ['ISRO', 'Indian Space Research Organisation', 'in'],
  'rbi.org.in': ['RBI', 'Reserve Bank of India', 'in'],
  'cbi.gov.in': ['CBI', 'Central Bureau of Investigation', 'in'],
  'nic.in': ['NIC', 'National Informatics Centre', 'in'],
  'gov.br': ['Gov.br', 'Government of Brazil', 'br'],
  'planalto.gov.br': ['Planalto', 'Presidency of Brazil', 'br'],
  'defesa.gov.br': ['Defesa', 'Ministry of Defence', 'br'],
  'pf.gov.br': ['Policia Federal', 'Federal Police of Brazil', 'br'],
  'abin.gov.br': ['ABIN', 'Brazilian Intelligence Agency', 'br'],
  'itamaraty.gov.br': ['Itamaraty', 'Ministry of Foreign Affairs', 'br'],
  'fazenda.gov.br': ['Fazenda', 'Ministry of Finance', 'br'],
  'president.gov.ua': ['President of Ukraine', 'Office of the President of Ukraine', 'ua'],
  'kmu.gov.ua': ['KMU', 'Cabinet of Ministers of Ukraine', 'ua'],
  'mod.gov.ua': ['Ministry of Defence', 'Ministry of Defence of Ukraine', 'ua'],
  'ssu.gov.ua': ['SSU', 'Security Service of Ukraine', 'ua'],
  'mvs.gov.ua': ['MVS', 'Ministry of Internal Affairs of Ukraine', 'ua'],
  'bank.gov.ua': ['NBU', 'National Bank of Ukraine', 'ua'],
  'diia.gov.ua': ['Diia', 'Diia Digital State Portal', 'ua'],
  'tax.gov.ua': ['STS', 'State Tax Service of Ukraine', 'ua'],
  'gov.il': ['Gov.il', 'Government of Israel', 'il'],
  'idf.il': ['IDF', 'Israel Defense Forces', 'il'],
  'mfa.gov.il': ['MFA', 'Ministry of Foreign Affairs of Israel', 'il'],
  'shabak.gov.il': ['Shin Bet', 'Israel Security Agency', 'il'],
  'police.gov.il': ['Israel Police', 'Israel Police', 'il'],
  'knesset.gov.il': ['Knesset', 'The Knesset', 'il'],
  'mod.gov.il': ['Ministry of Defense', 'Ministry of Defense of Israel', 'il'],
  'nato.int': ['NATO', 'North Atlantic Treaty Organization', 'int'],
  'europa.eu': ['European Union', 'European Union', 'int'],
  'europol.europa.eu': ['Europol', 'European Union Agency for Law Enforcement Cooperation', 'int'],
  'eurojust.europa.eu': ['Eurojust', 'European Union Agency for Criminal Justice Cooperation', 'int'],
  'interpol.int': ['INTERPOL', 'International Criminal Police Organization', 'int'],
  'un.org': ['United Nations', 'United Nations', 'int'],
  'iaea.org': ['IAEA', 'International Atomic Energy Agency', 'int'],
  'osce.org': ['OSCE', 'Organization for Security and Co-operation in Europe', 'int'],
  'worldbank.org': ['World Bank', 'World Bank Group', 'int'],
  'imf.org': ['IMF', 'International Monetary Fund', 'int'],
  'gov.pl': ['Gov.pl', 'Government of Poland', 'pl'],
  'mswia.gov.pl': ['MSWiA', 'Ministry of the Interior and Administration', 'pl'],
  'mon.gov.pl': ['MON', 'Ministry of National Defence', 'pl'],
  'abw.gov.pl': ['ABW', 'Internal Security Agency', 'pl'],
  'lamoncloa.gob.es': ['La Moncloa', 'Government of Spain', 'es'],
  'defensa.gob.es': ['Defensa', 'Ministry of Defence', 'es'],
  'interior.gob.es': ['Interior', 'Ministry of the Interior', 'es'],
  'exteriores.gob.es': ['Exteriores', 'Ministry of Foreign Affairs', 'es'],
  'governo.it': ['Governo', 'Government of Italy', 'it'],
  'difesa.it': ['Difesa', 'Ministry of Defence', 'it'],
  'interno.gov.it': ['Interno', 'Ministry of the Interior', 'it'],
  'esteri.it': ['Esteri', 'Ministry of Foreign Affairs', 'it'],
  'rijksoverheid.nl': ['Rijksoverheid', 'Government of the Netherlands', 'nl'],
  'defensie.nl': ['Defensie', 'Ministry of Defence', 'nl'],
  'aivd.nl': ['AIVD', 'General Intelligence and Security Service', 'nl'],
  'mivd.nl': ['MIVD', 'Military Intelligence and Security Service', 'nl'],
  'politie.nl': ['Politie', 'Netherlands Police', 'nl'],
  'turkiye.gov.tr': ['Turkiye.gov.tr', 'Government of Turkey', 'tr'],
  'msb.gov.tr': ['MSB', 'Ministry of National Defense', 'tr'],
  'mit.gov.tr': ['MIT', 'National Intelligence Organization', 'tr'],
  'egm.gov.tr': ['EGM', 'General Directorate of Security', 'tr'],
  'mfa.gov.tr': ['MFA', 'Ministry of Foreign Affairs', 'tr'],
  'gov.za': ['Gov.za', 'Government of South Africa', 'za'],
  'defence.gov.za': ['Defence', 'Department of Defence', 'za'],
  'saps.gov.za': ['SAPS', 'South African Police Service', 'za'],
  'dirco.gov.za': ['DIRCO', 'Department of International Relations', 'za'],
  'gov.sg': ['Gov.sg', 'Government of Singapore', 'sg'],
  'mindef.gov.sg': ['MINDEF', 'Ministry of Defence', 'sg'],
  'mha.gov.sg': ['MHA', 'Ministry of Home Affairs', 'sg'],
  'police.gov.sg': ['Singapore Police', 'Singapore Police Force', 'sg'],
  'admin.ch': ['Admin.ch', 'Swiss Government', 'ch'],
  'vbs.admin.ch': ['VBS', 'Federal Department of Defence', 'ch'],
  'fedpol.admin.ch': ['Fedpol', 'Federal Office of Police', 'ch'],
  'ndb.admin.ch': ['NDB', 'Federal Intelligence Service', 'ch'],
  'eda.admin.ch': ['EDA', 'Federal Department of Foreign Affairs', 'ch'],
  'regeringen.se': ['Regeringen', 'Government of Sweden', 'se'],
  'forsvarsmakten.se': ['Forsvarsmakten', 'Swedish Armed Forces', 'se'],
  'polisen.se': ['Polisen', 'Swedish Police Authority', 'se'],
  'sakerhetspolisen.se': ['SAPO', 'Swedish Security Service', 'se'],
  'regjeringen.no': ['Regjeringen', 'Government of Norway', 'no'],
  'forsvaret.no': ['Forsvaret', 'Norwegian Armed Forces', 'no'],
  'politiet.no': ['Politiet', 'Norwegian Police', 'no'],
  'pst.no': ['PST', 'Norwegian Police Security Service', 'no'],
  'valtioneuvosto.fi': ['Valtioneuvosto', 'Government of Finland', 'fi'],
  'puolustusvoimat.fi': ['Puolustusvoimat', 'Finnish Defence Forces', 'fi'],
  'poliisi.fi': ['Poliisi', 'Finnish Police', 'fi'],
  'supo.fi': ['SUPO', 'Finnish Security and Intelligence Service', 'fi'],
  'gv.at': ['GV.at', 'Austrian Government', 'at'],
  'bmlv.gv.at': ['BMLV', 'Federal Ministry of Defence', 'at'],
  'bmi.gv.at': ['BMI', 'Federal Ministry of the Interior', 'at'],
  'bundeskanzleramt.gv.at': ['BKA', 'Federal Chancellery', 'at'],
  'gob.mx': ['Gob.mx', 'Government of Mexico', 'mx'],
  'sedena.gob.mx': ['SEDENA', 'Secretariat of National Defense', 'mx'],
  'sre.gob.mx': ['SRE', 'Secretariat of Foreign Affairs', 'mx'],
  'argentina.gob.ar': ['Argentina.gob.ar', 'Government of Argentina', 'ar'],
  'mindef.gob.ar': ['Mindef', 'Ministry of Defence', 'ar'],
  'belgium.be': ['Belgium.be', 'Government of Belgium', 'be'],
  'mil.be': ['Defensie', 'Belgian Armed Forces', 'be'],
  'police.be': ['Police.be', 'Belgian Federal Police', 'be'],
  'cse-cst.gc.ca': ['CSE', 'Communications Security Establishment', 'ca'],
  'justice.gc.ca': ['Justice Canada', 'Department of Justice', 'ca'],
  'cic.gc.ca': ['IRCC', 'Immigration, Refugees and Citizenship Canada', 'ca'],
  'parl.ca': ['Parliament of Canada', 'Parliament of Canada', 'ca'],
  'pco-bcp.gc.ca': ['PCO', 'Privy Council Office', 'ca'],
  'phac-aspc.gc.ca': ['PHAC', 'Public Health Agency of Canada', 'ca'],
  'pmc.gov.au': ['PM&C', 'Department of the Prime Minister and Cabinet', 'au'],
  'aph.gov.au': ['Australian Parliament', 'Parliament of Australia', 'au'],
  'ato.gov.au': ['ATO', 'Australian Taxation Office', 'au'],
  'abf.gov.au': ['ABF', 'Australian Border Force', 'au'],
  'austrac.gov.au': ['AUSTRAC', 'Australian Transaction Reports and Analysis Centre', 'au'],
  'sejm.gov.pl': ['Sejm', 'Sejm of the Republic of Poland', 'pl'],
  'senat.gov.pl': ['Senat', 'Senate of the Republic of Poland', 'pl'],
  'prezydent.pl': ['Prezydent', 'President of the Republic of Poland', 'pl'],
  'skw.gov.pl': ['SKW', 'Military Counterintelligence Service', 'pl'],
  'policja.pl': ['Policja', 'Polish National Police', 'pl'],
  'podatki.gov.pl': ['KAS', 'National Revenue Administration', 'pl'],
  'policia.es': ['Policia Nacional', 'Spanish National Police', 'es'],
  'guardiacivil.es': ['Guardia Civil', 'Spanish Civil Guard', 'es'],
  'congreso.es': ['Congreso', 'Congress of Deputies', 'es'],
  'senado.es': ['Senado', 'Senate of Spain', 'es'],
  'hacienda.gob.es': ['Hacienda', 'Ministry of Finance', 'es'],
  'cni.es': ['CNI', 'National Intelligence Centre', 'es'],
  'poliziadistato.it': ['Polizia di Stato', 'Italian State Police', 'it'],
  'carabinieri.it': ['Carabinieri', 'Italian Carabinieri', 'it'],
  'guardiadifinanza.it': ['Guardia di Finanza', 'Italian Financial Guard', 'it'],
  'senato.it': ['Senato', 'Senate of the Republic of Italy', 'it'],
  'camera.it': ['Camera', 'Chamber of Deputies', 'it'],
  'quirinale.it': ['Quirinale', 'Presidency of the Italian Republic', 'it'],
  'tweedekamer.nl': ['Tweede Kamer', 'House of Representatives', 'nl'],
  'eerstekamer.nl': ['Eerste Kamer', 'Senate of the Netherlands', 'nl'],
  'belastingdienst.nl': ['Belastingdienst', 'Dutch Tax and Customs Administration', 'nl'],
  'om.nl': ['OM', 'Public Prosecution Service', 'nl'],
  'nctv.nl': ['NCTV', 'National Coordinator for Counterterrorism', 'nl'],
  'koninklijkhuis.nl': ['Koninklijk Huis', 'Dutch Royal House', 'nl'],
  'tccb.gov.tr': ['TCCB', 'Presidency of Turkey', 'tr'],
  'tbmm.gov.tr': ['TBMM', 'Grand National Assembly of Turkey', 'tr'],
  'jandarma.gov.tr': ['Jandarma', 'Turkish Gendarmerie', 'tr'],
  'sahilguvenlik.gov.tr': ['Sahil Guvenlik', 'Turkish Coast Guard', 'tr'],
  'gib.gov.tr': ['GIB', 'Revenue Administration of Turkey', 'tr'],
  'maliye.gov.tr': ['Maliye', 'Ministry of Treasury and Finance', 'tr'],
  'presidency.gov.za': ['Presidency', 'Presidency of South Africa', 'za'],
  'parliament.gov.za': ['Parliament', 'Parliament of South Africa', 'za'],
  'ssa.gov.za': ['SSA', 'State Security Agency', 'za'],
  'npa.gov.za': ['NPA', 'National Prosecuting Authority', 'za'],
  'treasury.gov.za': ['Treasury', 'National Treasury of South Africa', 'za'],
  'sars.gov.za': ['SARS', 'South African Revenue Service', 'za'],
  'mfa.gov.sg': ['MFA', 'Ministry of Foreign Affairs of Singapore', 'sg'],
  'mof.gov.sg': ['MOF', 'Ministry of Finance of Singapore', 'sg'],
  'mom.gov.sg': ['MOM', 'Ministry of Manpower', 'sg'],
  'ica.gov.sg': ['ICA', 'Immigration and Checkpoints Authority', 'sg'],
  'istana.gov.sg': ['Istana', 'The Istana', 'sg'],
  'mci.gov.sg': ['MCI', 'Ministry of Communications and Information', 'sg'],
  'parlament.ch': ['Parlament', 'Federal Assembly of Switzerland', 'ch'],
  'armee.ch': ['Schweizer Armee', 'Swiss Armed Forces', 'ch'],
  'estv.admin.ch': ['ESTV', 'Federal Tax Administration', 'ch'],
  'bj.admin.ch': ['BJ', 'Federal Office of Justice', 'ch'],
  'ezv.admin.ch': ['EZV', 'Federal Customs Administration', 'ch'],
  'riksdagen.se': ['Riksdag', 'Swedish Parliament', 'se'],
  'must.se': ['MUST', 'Military Intelligence and Security Service', 'se'],
  'skatteverket.se': ['Skatteverket', 'Swedish Tax Agency', 'se'],
  'tullverket.se': ['Tullverket', 'Swedish Customs', 'se'],
  'kungahuset.se': ['Kungahuset', 'Swedish Royal Court', 'se'],
  'stortinget.no': ['Stortinget', 'Parliament of Norway', 'no'],
  'nsm.no': ['NSM', 'National Security Authority', 'no'],
  'skatteetaten.no': ['Skatteetaten', 'Norwegian Tax Administration', 'no'],
  'toll.no': ['Tolletaten', 'Norwegian Customs', 'no'],
  'kongehuset.no': ['Kongehuset', 'Norwegian Royal House', 'no'],
  'eduskunta.fi': ['Eduskunta', 'Parliament of Finland', 'fi'],
  'presidentti.fi': ['Presidentti', 'President of Finland', 'fi'],
  'vero.fi': ['Vero', 'Finnish Tax Administration', 'fi'],
  'tulli.fi': ['Tulli', 'Finnish Customs', 'fi'],
  'raja.fi': ['Raja', 'Finnish Border Guard', 'fi'],
  'um.fi': ['UM', 'Ministry for Foreign Affairs of Finland', 'fi'],
  'parlament.gv.at': ['Parlament', 'Austrian Parliament', 'at'],
  'bmeia.gv.at': ['BMEIA', 'Federal Ministry for European and International Affairs', 'at'],
  'bmf.gv.at': ['BMF', 'Federal Ministry of Finance', 'at'],
  'justiz.gv.at': ['Justiz', 'Federal Ministry of Justice', 'at'],
  'polizei.gv.at': ['Polizei', 'Austrian Federal Police', 'at'],
  'dsn.gv.at': ['DSN', 'Directorate of State Security and Intelligence', 'at'],
  'premier.be': ['Premier', 'Prime Minister of Belgium', 'be'],
  'senate.be': ['Senaat', 'Belgian Senate', 'be'],
  'dekamer.be': ['De Kamer', 'Belgian Chamber of Representatives', 'be'],
  'vsse.be': ['VSSE', 'State Security Service of Belgium', 'be'],
  'finance.belgium.be': ['FOD Financien', 'Federal Public Service Finance', 'be'],
  'justitie.belgium.be': ['FOD Justitie', 'Federal Public Service Justice', 'be'],
  'presidencia.gob.mx': ['Presidencia', 'Presidency of Mexico', 'mx'],
  'senado.gob.mx': ['Senado', 'Senate of Mexico', 'mx'],
  'diputados.gob.mx': ['Diputados', 'Chamber of Deputies of Mexico', 'mx'],
  'fgr.gob.mx': ['FGR', 'Federal Attorney General', 'mx'],
  'sat.gob.mx': ['SAT', 'Tax Administration Service', 'mx'],
  'cisen.gob.mx': ['CNI', 'National Intelligence Centre of Mexico', 'mx'],
  'casarosada.gob.ar': ['Casa Rosada', 'Presidency of Argentina', 'ar'],
  'cancilleria.gob.ar': ['Cancilleria', 'Ministry of Foreign Affairs of Argentina', 'ar'],
  'afip.gob.ar': ['AFIP', 'Federal Administration of Public Revenue', 'ar'],
  'senado.gob.ar': ['Senado', 'Senate of Argentina', 'ar'],
  'minseg.gob.ar': ['Minseg', 'Ministry of Security of Argentina', 'ar'],
  'gov.ie': ['Gov.ie', 'Government of Ireland', 'ie'],
  'defence.ie': ['Defence Forces', 'Irish Defence Forces', 'ie'],
  'dfa.ie': ['DFA', 'Department of Foreign Affairs of Ireland', 'ie'],
  'garda.ie': ['An Garda Siochana', 'National Police Service of Ireland', 'ie'],
  'military.ie': ['Military.ie', 'Defence Forces of Ireland', 'ie'],
  'revenue.ie': ['Revenue', 'Irish Revenue Commissioners', 'ie'],
  'ncsc.gov.ie': ['NCSC', 'National Cyber Security Centre', 'ie'],
  'justice.ie': ['Justice', 'Department of Justice of Ireland', 'ie'],
  'oireachtas.ie': ['Oireachtas', 'Houses of the Oireachtas', 'ie'],
  'gov.gr': ['Gov.gr', 'Government of Greece', 'gr'],
  'mindef.gov.gr': ['Mindef', 'Ministry of National Defence', 'gr'],
  'mfa.gr': ['MFA', 'Ministry of Foreign Affairs of Greece', 'gr'],
  'astynomia.gr': ['Hellenic Police', 'Hellenic Police', 'gr'],
  'aade.gr': ['AADE', 'Independent Authority for Public Revenue', 'gr'],
  'minfin.gov.gr': ['Minfin', 'Ministry of Finance of Greece', 'gr'],
  'hellenicparliament.gr': ['Hellenic Parliament', 'Hellenic Parliament', 'gr'],
  'portugal.gov.pt': ['Portugal.gov.pt', 'Government of Portugal', 'pt'],
  'defesa.gov.pt': ['Defesa', 'Ministry of National Defence of Portugal', 'pt'],
  'psp.pt': ['PSP', 'Public Security Police', 'pt'],
  'gnr.pt': ['GNR', 'National Republican Guard', 'pt'],
  'sef.pt': ['SEF', 'Foreigners and Borders Service', 'pt'],
  'portaldasfinancas.gov.pt': ['Financas', 'Portuguese Tax and Customs Authority', 'pt'],
  'parlamento.pt': ['Parlamento', 'Assembly of the Republic', 'pt'],
  'presidencia.pt': ['Presidencia', 'Presidency of the Portuguese Republic', 'pt'],
  'gov.cz': ['Gov.cz', 'Government of the Czech Republic', 'cz'],
  'army.cz': ['Armada CR', 'Army of the Czech Republic', 'cz'],
  'mzv.gov.cz': ['MZV', 'Ministry of Foreign Affairs of Czechia', 'cz'],
  'mv.gov.cz': ['MV', 'Ministry of the Interior of Czechia', 'cz'],
  'policie.cz': ['Policie CR', 'Police of the Czech Republic', 'cz'],
  'nukib.gov.cz': ['NUKIB', 'National Cyber and Information Security Agency', 'cz'],
  'bis.cz': ['BIS', 'Security Information Service', 'cz'],
  'psp.cz': ['PSP CR', 'Chamber of Deputies of Czechia', 'cz'],
  'hrad.cz': ['Hrad', 'Prague Castle and President of Czechia', 'cz'],
  'gov.ro': ['Gov.ro', 'Government of Romania', 'ro'],
  'mapn.ro': ['MAPN', 'Ministry of National Defence of Romania', 'ro'],
  'mai.gov.ro': ['MAI', 'Ministry of Internal Affairs of Romania', 'ro'],
  'mae.ro': ['MAE', 'Ministry of Foreign Affairs of Romania', 'ro'],
  'politiaromana.ro': ['Politia Romana', 'Romanian Police', 'ro'],
  'sri.ro': ['SRI', 'Romanian Intelligence Service', 'ro'],
  'sie.ro': ['SIE', 'Foreign Intelligence Service of Romania', 'ro'],
  'mfinante.gov.ro': ['MFinante', 'Ministry of Finance of Romania', 'ro'],
  'regeringen.dk': ['Regeringen', 'Government of Denmark', 'dk'],
  'borger.dk': ['Borger.dk', 'Citizen Portal of Denmark', 'dk'],
  'forsvaret.dk': ['Forsvaret', 'Danish Defence', 'dk'],
  'fm.dk': ['FM', 'Danish Ministry of Defence', 'dk'],
  'politi.dk': ['Politi', 'Danish National Police', 'dk'],
  'pet.dk': ['PET', 'Danish Security and Intelligence Service', 'dk'],
  'fe-ddis.dk': ['FE', 'Danish Defence Intelligence Service', 'dk'],
  'um.dk': ['UM', 'Ministry of Foreign Affairs of Denmark', 'dk'],
  'gov.hu': ['Gov.hu', 'Government of Hungary', 'default'],
  'kormany.hu': ['Kormany', 'Hungarian Government', 'default'],
  'honvedelem.hu': ['Honvedelem', 'Ministry of Defence of Hungary', 'default'],
  'police.hu': ['Rendorseg', 'Hungarian National Police', 'default'],
  'miniszterelnok.hu': ['Miniszterelnok', 'Prime Minister of Hungary', 'default'],
  'nav.gov.hu': ['NAV', 'National Tax and Customs Administration', 'default'],
  'parlament.hu': ['Orszaggyules', 'National Assembly of Hungary', 'default'],
  'gov.bg': ['Gov.bg', 'Government of Bulgaria', 'default'],
  'mod.bg': ['Mod.bg', 'Ministry of Defence of Bulgaria', 'default'],
  'mvr.bg': ['MVR', 'Ministry of Interior of Bulgaria', 'default'],
  'mfa.bg': ['MFA', 'Ministry of Foreign Affairs of Bulgaria', 'default'],
  'dans.bg': ['DANS', 'State Agency for National Security', 'default'],
  'parliament.bg': ['Parliament', 'National Assembly of Bulgaria', 'default'],
  'srbija.gov.rs': ['Srbija.gov.rs', 'Government of Serbia', 'default'],
  'mod.gov.rs': ['Mod', 'Ministry of Defence of Serbia', 'default'],
  'mup.gov.rs': ['MUP', 'Ministry of Internal Affairs of Serbia', 'default'],
  'mfa.gov.rs': ['MFA', 'Ministry of Foreign Affairs of Serbia', 'default'],
  'bia.gov.rs': ['BIA', 'Security Information Agency', 'default'],
  'parlament.gov.rs': ['Parlament', 'National Assembly of Serbia', 'default'],
  'gov.hr': ['Gov.hr', 'Government of Croatia', 'default'],
  'morh.hr': ['MORH', 'Ministry of Defence of Croatia', 'default'],
  'mup.hr': ['MUP', 'Ministry of the Interior of Croatia', 'default'],
  'mvep.hr': ['MVEP', 'Ministry of Foreign Affairs of Croatia', 'default'],
  'soa.hr': ['SOA', 'Security and Intelligence Agency', 'default'],
  'policija.hr': ['Policija', 'Croatian Police', 'default'],
  'sabor.hr': ['Sabor', 'Croatian Parliament', 'default'],
  'gov.si': ['Gov.si', 'Government of Slovenia', 'default'],
  'mo.gov.si': ['MO', 'Ministry of Defence of Slovenia', 'default'],
  'mzz.gov.si': ['MZZ', 'Ministry of Foreign Affairs of Slovenia', 'default'],
  'mnz.gov.si': ['MNZ', 'Ministry of the Interior of Slovenia', 'default'],
  'policija.si': ['Policija', 'Slovenian Police', 'default'],
  'predsednik.si': ['Predsednik', 'President of Slovenia', 'default'],
  'gov.sk': ['Gov.sk', 'Government of Slovakia', 'default'],
  'mosr.sk': ['MOSR', 'Ministry of Defence of Slovakia', 'default'],
  'minv.sk': ['Minv', 'Ministry of Interior of Slovakia', 'default'],
  'mzv.sk': ['MZV', 'Ministry of Foreign Affairs of Slovakia', 'default'],
  'nrsr.sk': ['NRSR', 'National Council of Slovakia', 'default'],
  'prezident.sk': ['Prezident', 'President of Slovakia', 'default'],
  'valitsus.ee': ['Valitsus', 'Government of Estonia', 'default'],
  'kaitseministeerium.ee': ['Kaitseministeerium', 'Ministry of Defence of Estonia', 'default'],
  'siseministeerium.ee': ['Siseministeerium', 'Ministry of the Interior of Estonia', 'default'],
  'vm.ee': ['VM', 'Ministry of Foreign Affairs of Estonia', 'default'],
  'politsei.ee': ['Politsei', 'Estonian Police and Border Guard', 'default'],
  'kapo.ee': ['KAPO', 'Internal Security Service', 'default'],
  'riigikogu.ee': ['Riigikogu', 'Parliament of Estonia', 'default'],
  'president.ee': ['President', 'President of Estonia', 'default'],
  'gov.lv': ['Gov.lv', 'Government of Latvia', 'default'],
  'mod.gov.lv': ['MOD', 'Ministry of Defence of Latvia', 'default'],
  'iem.gov.lv': ['IEM', 'Ministry of the Interior of Latvia', 'default'],
  'mfa.gov.lv': ['MFA', 'Ministry of Foreign Affairs of Latvia', 'default'],
  'vp.gov.lv': ['VP', 'State Police of Latvia', 'default'],
  'saeima.lv': ['Saeima', 'Parliament of Latvia', 'default'],
  'lrv.lt': ['LRV', 'Government of Lithuania', 'default'],
  'kam.lt': ['KAM', 'Ministry of National Defence of Lithuania', 'default'],
  'vrm.lt': ['VRM', 'Ministry of the Interior of Lithuania', 'default'],
  'urm.lt': ['URM', 'Ministry of Foreign Affairs of Lithuania', 'default'],
  'policija.lt': ['Policija', 'Lithuanian Police', 'default'],
  'vsd.lt': ['VSD', 'State Security Department', 'default'],
  'lrs.lt': ['Seimas', 'Seimas of Lithuania', 'default'],
  'gov.md': ['Gov.md', 'Government of Moldova', 'default'],
  'armata.md': ['Armata', 'National Army of Moldova', 'default'],
  'mai.gov.md': ['MAI', 'Ministry of Internal Affairs of Moldova', 'default'],
  'mfa.gov.md': ['MFA', 'Ministry of Foreign Affairs of Moldova', 'default'],
  'sis.md': ['SIS', 'Information and Security Service', 'default'],
  'border.gov.md': ['Border Police', 'Border Police of Moldova', 'default'],
  'parlament.md': ['Parlament', 'Parliament of Moldova', 'default'],
  'gov.ge': ['Gov.ge', 'Government of Georgia', 'default'],
  'mod.gov.ge': ['MOD', 'Ministry of Defence of Georgia', 'default'],
  'mfa.gov.ge': ['MFA', 'Ministry of Foreign Affairs of Georgia', 'default'],
  'mia.gov.ge': ['MIA', 'Ministry of Internal Affairs of Georgia', 'default'],
  'police.ge': ['Police', 'Georgian National Police', 'default'],
  'ssg.gov.ge': ['SSG', 'State Security Service of Georgia', 'default'],
  'parliament.ge': ['Parliament', 'Parliament of Georgia', 'default'],
  'gov.am': ['Gov.am', 'Government of Armenia', 'default'],
  'mil.am': ['Mil.am', 'Ministry of Defence of Armenia', 'default'],
  'mfa.am': ['MFA', 'Ministry of Foreign Affairs of Armenia', 'default'],
  'police.am': ['Police', 'Police of Armenia', 'default'],
  'nss.am': ['NSS', 'National Security Service', 'default'],
  'parliament.am': ['Parliament', 'National Assembly of Armenia', 'default'],
  'gov.az': ['Gov.az', 'Government of Azerbaijan', 'default'],
  'mod.gov.az': ['MOD', 'Ministry of Defence of Azerbaijan', 'default'],
  'mfa.gov.az': ['MFA', 'Ministry of Foreign Affairs of Azerbaijan', 'default'],
  'mia.gov.az': ['MIA', 'Ministry of Internal Affairs of Azerbaijan', 'default'],
  'police.gov.az': ['Police', 'Police of Azerbaijan', 'default'],
  'migration.gov.az': ['Migration', 'State Migration Service', 'default'],
  'meclis.gov.az': ['Meclis', 'National Assembly of Azerbaijan', 'default'],
  'gov.kz': ['Gov.kz', 'Government of Kazakhstan', 'default'],
  'mod.gov.kz': ['MOD', 'Ministry of Defence of Kazakhstan', 'default'],
  'mfa.gov.kz': ['MFA', 'Ministry of Foreign Affairs of Kazakhstan', 'default'],
  'mvd.gov.kz': ['MVD', 'Ministry of Internal Affairs of Kazakhstan', 'default'],
  'knb.gov.kz': ['KNB', 'National Security Committee', 'default'],
  'akorda.kz': ['Akorda', 'President of Kazakhstan', 'default'],
  'egov.kz': ['eGov.kz', 'Electronic Government of Kazakhstan', 'default'],
  'gov.uz': ['Gov.uz', 'Government of Uzbekistan', 'default'],
  'mfa.uz': ['MFA', 'Ministry of Foreign Affairs of Uzbekistan', 'default'],
  'iiv.uz': ['IIV', 'Ministry of Internal Affairs of Uzbekistan', 'default'],
  'president.uz': ['President', 'President of Uzbekistan', 'default'],
  'sgb.uz': ['SGB', 'State Security Service of Uzbekistan', 'default'],
  'gov.kg': ['Gov.kg', 'Government of Kyrgyzstan', 'default'],
  'mod.gov.kg': ['MOD', 'Ministry of Defence of Kyrgyzstan', 'default'],
  'mfa.gov.kg': ['MFA', 'Ministry of Foreign Affairs of Kyrgyzstan', 'default'],
  'mvd.gov.kg': ['MVD', 'Ministry of Internal Affairs of Kyrgyzstan', 'default'],
  'gknb.gov.kg': ['GKNB', 'State Committee for National Security', 'default'],
  'president.kg': ['President', 'President of Kyrgyzstan', 'default'],
  'president.tj': ['President', 'President of Tajikistan', 'default'],
  'mfa.tj': ['MFA', 'Ministry of Foreign Affairs of Tajikistan', 'default'],
  'turkmenistan.gov.tm': ['Turkmenistan.gov.tm', 'Government of Turkmenistan', 'default'],
  'mfa.gov.tm': ['MFA', 'Ministry of Foreign Affairs of Turkmenistan', 'default'],
  'gov.mn': ['Gov.mn', 'Government of Mongolia', 'default'],
  'mod.gov.mn': ['MOD', 'Ministry of Defence of Mongolia', 'default'],
  'mfa.gov.mn': ['MFA', 'Ministry of Foreign Affairs of Mongolia', 'default'],
  'police.gov.mn': ['Police', 'Mongolian National Police', 'default'],
  'gia.gov.mn': ['GIA', 'General Intelligence Agency', 'default'],
  'president.mn': ['President', 'President of Mongolia', 'default'],
  'bmvg.de': ['BMVg', 'Federal Ministry of Defence', 'de'],
  'bpol.de': ['BPOL', 'Federal Police of Germany', 'de'],
  'bamf.de': ['BAMF', 'Federal Office for Migration and Refugees', 'de'],
  'bundestag.de': ['Bundestag', 'German Bundestag', 'de'],
  'bundesrat.de': ['Bundesrat', 'German Federal Council', 'de'],
  'bundesverfassungsgericht.de': ['BVerfG', 'Federal Constitutional Court', 'de'],
  'assemblee-nationale.fr': ['Assemblee nationale', 'French National Assembly', 'fr'],
  'senat.fr': ['Senat', 'French Senate', 'fr'],
  'gendarmerie.interieur.gouv.fr': ['Gendarmerie', 'French National Gendarmerie', 'fr'],
  'cnil.fr': ['CNIL', 'French Data Protection Authority', 'fr'],
  'conseil-etat.fr': ['Conseil d Etat', 'French Council of State', 'fr'],
  'douane.gouv.fr': ['Douane', 'French Customs', 'fr'],
  'fsin.gov.ru': ['FSIN', 'Federal Penitentiary Service', 'ru'],
  'fssp.gov.ru': ['FSSP', 'Federal Bailiff Service', 'ru'],
  'fso.gov.ru': ['FSO', 'Federal Protective Service', 'ru'],
  'roscosmos.ru': ['Roscosmos', 'State Space Corporation Roscosmos', 'ru'],
  'rosgvardia.ru': ['Rosgvardiya', 'National Guard of Russia', 'ru'],
  'mof.gov.cn': ['MOF', 'Ministry of Finance of China', 'cn'],
  'most.gov.cn': ['MOST', 'Ministry of Science and Technology', 'cn'],
  'nhc.gov.cn': ['NHC', 'National Health Commission', 'cn'],
  'moe.gov.cn': ['MOE', 'Ministry of Education of China', 'cn'],
  'cac.gov.cn': ['CAC', 'Cyberspace Administration of China', 'cn'],
  'mot.gov.cn': ['MOT', 'Ministry of Transport of China', 'cn'],
  'mhlw.go.jp': ['MHLW', 'Ministry of Health, Labour and Welfare', 'jp'],
  'meti.go.jp': ['METI', 'Ministry of Economy, Trade and Industry', 'jp'],
  'mext.go.jp': ['MEXT', 'Ministry of Education, Culture, Sports, Science and Technology', 'jp'],
  'mlit.go.jp': ['MLIT', 'Ministry of Land, Infrastructure, Transport and Tourism', 'jp'],
  'molit.go.kr': ['MOLIT', 'Ministry of Land, Infrastructure and Transport', 'kr'],
  'motie.go.kr': ['MOTIE', 'Ministry of Trade, Industry and Energy', 'kr'],
  'moef.go.kr': ['MOEF', 'Ministry of Economy and Finance', 'kr'],
  'mohw.go.kr': ['MOHW', 'Ministry of Health and Welfare', 'kr'],
  'drdo.gov.in': ['DRDO', 'Defence Research and Development Organisation', 'in'],
  'meity.gov.in': ['MeitY', 'Ministry of Electronics and Information Technology', 'in'],
  'pib.gov.in': ['PIB', 'Press Information Bureau', 'in'],
  'indianarmy.nic.in': ['Indian Army', 'Indian Army', 'in'],
  'indiannavy.nic.in': ['Indian Navy', 'Indian Navy', 'in'],
  'sansad.in': ['Sansad', 'Parliament of India', 'in'],
  'camara.leg.br': ['Camara', 'Chamber of Deputies of Brazil', 'br'],
  'senado.leg.br': ['Senado', 'Federal Senate of Brazil', 'br'],
  'stf.jus.br': ['STF', 'Supreme Federal Court', 'br'],
  'eb.mil.br': ['Exercito', 'Brazilian Army', 'br'],
  'marinha.mil.br': ['Marinha', 'Brazilian Navy', 'br'],
  'fab.mil.br': ['FAB', 'Brazilian Air Force', 'br'],
  'gur.gov.ua': ['GUR', 'Defence Intelligence of Ukraine', 'ua'],
  'police.gov.ua': ['Police', 'National Police of Ukraine', 'ua'],
  'rada.gov.ua': ['Verkhovna Rada', 'Verkhovna Rada of Ukraine', 'ua'],
  'mof.gov.ua': ['MOF', 'Ministry of Finance of Ukraine', 'ua'],
  'dsns.gov.ua': ['DSNS', 'State Emergency Service of Ukraine', 'ua'],
  'court.gov.ua': ['Court.gov.ua', 'Judiciary of Ukraine', 'ua'],
  'mossad.gov.il': ['Mossad', 'Institute for Intelligence and Special Operations', 'il'],
  'bankisrael.gov.il': ['Bank of Israel', 'Bank of Israel', 'il'],
  'taxes.gov.il': ['Tax Authority', 'Israel Tax Authority', 'il'],
  'cbs.gov.il': ['CBS', 'Central Bureau of Statistics of Israel', 'il'],
  'coe.int': ['Council of Europe', 'Council of Europe', 'int'],
  'wipo.int': ['WIPO', 'World Intellectual Property Organization', 'int'],
  'icao.int': ['ICAO', 'International Civil Aviation Organization', 'int'],
  'opcw.org': ['OPCW', 'Organisation for the Prohibition of Chemical Weapons', 'int'],
  'icj-cij.org': ['ICJ', 'International Court of Justice', 'int'],
  'frontex.europa.eu': ['Frontex', 'European Border and Coast Guard Agency', 'int'],
  'ecb.europa.eu': ['ECB', 'European Central Bank', 'int'],
  'eeas.europa.eu': ['EEAS', 'European External Action Service', 'int'],
  'enisa.europa.eu': ['ENISA', 'European Union Agency for Cybersecurity', 'int'],
  'ema.europa.eu': ['EMA', 'European Medicines Agency', 'int'],
  'who.int': ['WHO', 'World Health Organization', 'int'],
  'wto.org': ['WTO', 'World Trade Organization', 'int'],
  'indonesia.go.id': ['Indonesia.go.id', 'Government of Indonesia', 'id'],
  'kemhan.go.id': ['Kemhan', 'Ministry of Defence of Indonesia', 'id'],
  'kemlu.go.id': ['Kemlu', 'Ministry of Foreign Affairs of Indonesia', 'id'],
  'kemdagri.go.id': ['Kemendagri', 'Ministry of Home Affairs', 'id'],
  'polri.go.id': ['Polri', 'Indonesian National Police', 'id'],
  'bin.go.id': ['BIN', 'State Intelligence Agency', 'id'],
  'bssn.go.id': ['BSSN', 'National Cyber and Crypto Agency', 'id'],
  'kemenkeu.go.id': ['Kemenkeu', 'Ministry of Finance of Indonesia', 'id'],
  'malaysia.gov.my': ['Malaysia.gov.my', 'Government of Malaysia', 'default'],
  'mod.gov.my': ['MOD', 'Ministry of Defence of Malaysia', 'default'],
  'kln.gov.my': ['KLN', 'Ministry of Foreign Affairs of Malaysia', 'default'],
  'kdn.gov.my': ['KDN', 'Ministry of Home Affairs of Malaysia', 'default'],
  'rmp.gov.my': ['PDRM', 'Royal Malaysia Police', 'default'],
  'mof.gov.my': ['MOF', 'Ministry of Finance of Malaysia', 'default'],
  'parlimen.gov.my': ['Parlimen', 'Parliament of Malaysia', 'default'],
  'thaigov.go.th': ['Thaigov.go.th', 'Government of Thailand', 'default'],
  'mod.go.th': ['MOD', 'Ministry of Defence of Thailand', 'default'],
  'mfa.go.th': ['MFA', 'Ministry of Foreign Affairs of Thailand', 'default'],
  'moi.go.th': ['MOI', 'Ministry of Interior of Thailand', 'default'],
  'royalthaipolice.go.th': ['Royal Thai Police', 'Royal Thai Police', 'default'],
  'gov.ph': ['Gov.ph', 'Official Gazette of the Philippines', 'default'],
  'dnd.gov.ph': ['DND', 'Department of National Defense', 'default'],
  'dfa.gov.ph': ['DFA', 'Department of Foreign Affairs', 'default'],
  'dilg.gov.ph': ['DILG', 'Department of the Interior and Local Government', 'default'],
  'pnp.gov.ph': ['PNP', 'Philippine National Police', 'default'],
  'nbi.gov.ph': ['NBI', 'National Bureau of Investigation', 'default'],
  'president.gov.ph': ['President', 'President of the Philippines', 'default'],
  'senate.gov.ph': ['Senate', 'Senate of the Philippines', 'default'],
  'chinhphu.vn': ['Chinhphu.vn', 'Government of Vietnam', 'vn'],
  'mod.gov.vn': ['MOD', 'Ministry of Defence of Vietnam', 'vn'],
  'mofa.gov.vn': ['MOFA', 'Ministry of Foreign Affairs of Vietnam', 'vn'],
  'mps.gov.vn': ['MPS', 'Ministry of Public Security of Vietnam', 'vn'],
  'mof.gov.vn': ['MOF', 'Ministry of Finance of Vietnam', 'vn'],
  'sbv.gov.vn': ['SBV', 'State Bank of Vietnam', 'vn'],
  'quochoi.vn': ['Quoc hoi', 'National Assembly of Vietnam', 'vn'],
  'govt.nz': ['Govt.nz', 'Government of New Zealand', 'nz'],
  'defence.govt.nz': ['Defence', 'New Zealand Defence Force', 'nz'],
  'mfat.govt.nz': ['MFAT', 'Ministry of Foreign Affairs and Trade', 'nz'],
  'police.govt.nz': ['Police', 'New Zealand Police', 'nz'],
  'gcsb.govt.nz': ['GCSB', 'Government Communications Security Bureau', 'nz'],
  'nzsis.govt.nz': ['NZSIS', 'New Zealand Security Intelligence Service', 'nz'],
  'ird.govt.nz': ['IRD', 'Inland Revenue Department', 'nz'],
  'parliament.nz': ['Parliament', 'New Zealand Parliament', 'nz'],
  'pakistan.gov.pk': ['Pakistan.gov.pk', 'Government of Pakistan', 'pk'],
  'mod.gov.pk': ['MOD', 'Ministry of Defence of Pakistan', 'pk'],
  'mofa.gov.pk': ['MOFA', 'Ministry of Foreign Affairs of Pakistan', 'pk'],
  'interior.gov.pk': ['Interior', 'Ministry of Interior of Pakistan', 'pk'],
  'police.gov.pk': ['Police', 'Pakistan Police', 'pk'],
  'senate.gov.pk': ['Senate', 'Senate of Pakistan', 'pk'],
  'na.gov.pk': ['National Assembly', 'National Assembly of Pakistan', 'pk'],
  'bangladesh.gov.bd': ['Bangladesh.gov.bd', 'Government of Bangladesh', 'default'],
  'mod.gov.bd': ['MOD', 'Ministry of Defence of Bangladesh', 'default'],
  'mofa.gov.bd': ['MOFA', 'Ministry of Foreign Affairs of Bangladesh', 'default'],
  'police.gov.bd': ['Police', 'Bangladesh Police', 'default'],
  'dmp.gov.bd': ['DMP', 'Dhaka Metropolitan Police', 'default'],
  'nsi.gov.bd': ['NSI', 'National Security Intelligence', 'default'],
  'parliament.gov.bd': ['Parliament', 'Jatiya Sangsad', 'default'],
  'gov.lk': ['Gov.lk', 'Government of Sri Lanka', 'default'],
  'defence.lk': ['Defence', 'Ministry of Defence of Sri Lanka', 'default'],
  'mfa.gov.lk': ['MFA', 'Ministry of Foreign Affairs of Sri Lanka', 'default'],
  'police.lk': ['Police', 'Sri Lanka Police', 'default'],
  'parliament.lk': ['Parliament', 'Parliament of Sri Lanka', 'default'],
  'nepal.gov.np': ['Nepal.gov.np', 'Government of Nepal', 'default'],
  'mod.gov.np': ['MOD', 'Ministry of Defence of Nepal', 'default'],
  'mofa.gov.np': ['MOFA', 'Ministry of Foreign Affairs of Nepal', 'default'],
  'nepalpolice.gov.np': ['Nepal Police', 'Nepal Police', 'default'],
  'opmcm.gov.np': ['OPMCM', 'Office of the Prime Minister', 'default'],
  'parliament.gov.np': ['Parliament', 'Federal Parliament of Nepal', 'default'],
  'u.ae': ['U.ae', 'United Arab Emirates Government Portal', 'ae'],
  'moca.gov.ae': ['MOI', 'Ministry of Interior of the UAE', 'ae'],
  'mofa.gov.ae': ['MOFA', 'Ministry of Foreign Affairs of the UAE', 'ae'],
  'mod.gov.ae': ['MOD', 'Ministry of Defence of the UAE', 'ae'],
  'adpolice.gov.ae': ['Abu Dhabi Police', 'Abu Dhabi Police', 'ae'],
  'dubaipolice.gov.ae': ['Dubai Police', 'Dubai Police', 'ae'],
  'gov.sa': ['Gov.sa', 'Government of Saudi Arabia', 'sa'],
  'mod.gov.sa': ['MOD', 'Ministry of Defence of Saudi Arabia', 'sa'],
  'mofa.gov.sa': ['MOFA', 'Ministry of Foreign Affairs of Saudi Arabia', 'sa'],
  'moi.gov.sa': ['MOI', 'Ministry of Interior of Saudi Arabia', 'sa'],
  'gip.gov.sa': ['GIP', 'General Intelligence Presidency', 'sa'],
  'my.gov.sa': ['My.gov.sa', 'Saudi National Portal', 'sa'],
  'hukoomi.gov.qa': ['Hukoomi', 'Qatar Government Portal', 'default'],
  'mofa.gov.qa': ['MOFA', 'Ministry of Foreign Affairs of Qatar', 'default'],
  'moi.gov.qa': ['MOI', 'Ministry of Interior of Qatar', 'default'],
  'mod.gov.qa': ['MOD', 'Ministry of Defence of Qatar', 'default'],
  'mofa.gov.kw': ['MOFA', 'Ministry of Foreign Affairs of Kuwait', 'default'],
  'moi.gov.kw': ['MOI', 'Ministry of Interior of Kuwait', 'default'],
  'mod.gov.kw': ['MOD', 'Ministry of Defence of Kuwait', 'default'],
  'mofa.gov.bh': ['MOFA', 'Ministry of Foreign Affairs of Bahrain', 'default'],
  'moi.gov.bh': ['MOI', 'Ministry of Interior of Bahrain', 'default'],
  'mod.gov.bh': ['MOD', 'Ministry of Defence of Bahrain', 'default'],
  'my.gov.om': ['My.gov.om', 'Oman Government Portal', 'default'],
  'mofa.gov.om': ['MOFA', 'Ministry of Foreign Affairs of Oman', 'default'],
  'mod.gov.om': ['MOD', 'Ministry of Defence of Oman', 'default'],
  'rop.gov.om': ['ROP', 'Royal Oman Police', 'default'],
  'jordan.gov.jo': ['Jordan.gov.jo', 'Government of Jordan', 'default'],
  'mfa.gov.jo': ['MFA', 'Ministry of Foreign Affairs of Jordan', 'default'],
  'mod.gov.jo': ['MOD', 'Ministry of Defence of Jordan', 'default'],
  'moi.gov.jo': ['MOI', 'Ministry of Interior of Jordan', 'default'],
  'psd.gov.jo': ['PSD', 'Public Security Directorate', 'default'],
  'presidency.gov.lb': ['Presidency', 'Presidency of Lebanon', 'default'],
  'lebarmy.gov.lb': ['Lebanese Army', 'Lebanese Armed Forces', 'default'],
  'mfa.gov.lb': ['MFA', 'Ministry of Foreign Affairs of Lebanon', 'default'],
  'isf.gov.lb': ['ISF', 'Internal Security Forces', 'default'],
  'mofa.gov.iq': ['MOFA', 'Ministry of Foreign Affairs of Iraq', 'default'],
  'mod.gov.iq': ['MOD', 'Ministry of Defence of Iraq', 'default'],
  'moi.gov.iq': ['MOI', 'Ministry of Interior of Iraq', 'default'],
  'president.ir': ['President', 'Presidency of Iran', 'default'],
  'mfa.ir': ['MFA', 'Ministry of Foreign Affairs of Iran', 'default'],
  'police.ir': ['Police', 'Islamic Republic of Iran Police', 'default'],
  'gov.ma': ['Gov.ma', 'Government of Morocco', 'default'],
  'maroc.ma': ['Maroc.ma', 'Moroccan Government Portal', 'default'],
  'maec.gov.ma': ['MAEC', 'Ministry of Foreign Affairs of Morocco', 'default'],
  'interieur.gov.ma': ['Interieur', 'Ministry of the Interior of Morocco', 'default'],
  'premier-ministre.gov.dz': ['Premier ministre', 'Prime Minister of Algeria', 'default'],
  'mfa.gov.dz': ['MFA', 'Ministry of Foreign Affairs of Algeria', 'default'],
  'mnd.gov.dz': ['MND', 'Ministry of National Defence of Algeria', 'default'],
  'interieur.gov.dz': ['Interieur', 'Ministry of the Interior of Algeria', 'default'],
  'gov.tn': ['Gov.tn', 'Government of Tunisia', 'default'],
  'mfa.gov.tn': ['MFA', 'Ministry of Foreign Affairs of Tunisia', 'default'],
  'interieur.gov.tn': ['Interieur', 'Ministry of the Interior of Tunisia', 'default'],
  'gov.eg': ['Gov.eg', 'Government of Egypt', 'default'],
  'mod.gov.eg': ['MOD', 'Ministry of Defence of Egypt', 'default'],
  'mfa.gov.eg': ['MFA', 'Ministry of Foreign Affairs of Egypt', 'default'],
  'moi.gov.eg': ['MOI', 'Ministry of Interior of Egypt', 'default'],
  'nigeria.gov.ng': ['Nigeria.gov.ng', 'Government of Nigeria', 'ng'],
  'defence.gov.ng': ['Defence', 'Ministry of Defence of Nigeria', 'ng'],
  'mfa.gov.ng': ['MFA', 'Ministry of Foreign Affairs of Nigeria', 'ng'],
  'interior.gov.ng': ['Interior', 'Ministry of Interior of Nigeria', 'ng'],
  'npf.gov.ng': ['NPF', 'Nigeria Police Force', 'ng'],
  'dss.gov.ng': ['DSS', 'Department of State Services', 'ng'],
  'nass.gov.ng': ['NASS', 'National Assembly of Nigeria', 'ng'],
  'kenya.go.ke': ['Kenya.go.ke', 'Government of Kenya', 'ke'],
  'mod.go.ke': ['MOD', 'Ministry of Defence of Kenya', 'ke'],
  'mfa.go.ke': ['MFA', 'Ministry of Foreign Affairs of Kenya', 'ke'],
  'interior.go.ke': ['Interior', 'Ministry of Interior of Kenya', 'ke'],
  'police.go.ke': ['Police', 'National Police Service', 'ke'],
  'parliament.go.ke': ['Parliament', 'Parliament of Kenya', 'ke'],
  'ghana.gov.gh': ['Ghana.gov.gh', 'Government of Ghana', 'default'],
  'mod.gov.gh': ['MOD', 'Ministry of Defence of Ghana', 'default'],
  'mfa.gov.gh': ['MFA', 'Ministry of Foreign Affairs of Ghana', 'default'],
  'mint.gov.gh': ['MINT', 'Ministry of Interior of Ghana', 'default'],
  'police.gov.gh': ['Police', 'Ghana Police Service', 'default'],
  'parliament.gov.gh': ['Parliament', 'Parliament of Ghana', 'default'],
  'pmo.gov.et': ['PMO', 'Office of the Prime Minister of Ethiopia', 'default'],
  'mfa.gov.et': ['MFA', 'Ministry of Foreign Affairs of Ethiopia', 'default'],
  'mod.gov.et': ['MOD', 'Ministry of National Defence of Ethiopia', 'default'],
  'tanzania.go.tz': ['Tanzania.go.tz', 'Government of Tanzania', 'default'],
  'mod.go.tz': ['MOD', 'Ministry of Defence of Tanzania', 'default'],
  'mfa.go.tz': ['MFA', 'Ministry of Foreign Affairs of Tanzania', 'default'],
  'police.go.tz': ['Police', 'Tanzania Police Force', 'default'],
  'parliament.go.tz': ['Parliament', 'Parliament of Tanzania', 'default'],
  'uganda.go.ug': ['Uganda.go.ug', 'Government of Uganda', 'default'],
  'mod.go.ug': ['MOD', 'Ministry of Defence of Uganda', 'default'],
  'mfa.go.ug': ['MFA', 'Ministry of Foreign Affairs of Uganda', 'default'],
  'upf.go.ug': ['UPF', 'Uganda Police Force', 'default'],
  'parliament.go.ug': ['Parliament', 'Parliament of Uganda', 'default'],
  'gov.rw': ['Gov.rw', 'Government of Rwanda', 'default'],
  'mod.gov.rw': ['MOD', 'Ministry of Defence of Rwanda', 'default'],
  'minaffet.gov.rw': ['MINAFFET', 'Ministry of Foreign Affairs of Rwanda', 'default'],
  'police.gov.rw': ['Police', 'Rwanda National Police', 'default'],
  'niss.gov.rw': ['NISS', 'National Intelligence and Security Service', 'default'],
  'parliament.gov.rw': ['Parliament', 'Parliament of Rwanda', 'default'],
  'sec.gouv.sn': ['Sec.gouv.sn', 'Presidency of Senegal', 'default'],
  'diplomatie.gouv.sn': ['Diplomatie', 'Ministry of Foreign Affairs of Senegal', 'default'],
  'interieur.gouv.sn': ['Interieur', 'Ministry of the Interior of Senegal', 'default'],
  'gouv.ci': ['Gouv.ci', 'Government of Cote d Ivoire', 'default'],
  'diplomatie.gouv.ci': ['Diplomatie', 'Ministry of Foreign Affairs of Cote d Ivoire', 'default'],
  'governo.gov.ao': ['Governo', 'Government of Angola', 'default'],
  'minint.gov.ao': ['MININT', 'Ministry of Interior of Angola', 'default'],
  'mirex.gov.ao': ['MIREX', 'Ministry of Foreign Affairs of Angola', 'default'],
  'portaldogoverno.gov.mz': ['Portaldogoverno', 'Government of Mozambique', 'default'],
  'zim.gov.zw': ['Zim.gov.zw', 'Government of Zimbabwe', 'default'],
  'mod.gov.zw': ['MOD', 'Ministry of Defence of Zimbabwe', 'default'],
  'mfa.gov.zw': ['MFA', 'Ministry of Foreign Affairs of Zimbabwe', 'default'],
  'opc.gov.zw': ['OPC', 'Office of the President and Cabinet', 'default'],
  'gov.zm': ['Gov.zm', 'Government of Zambia', 'default'],
  'mod.gov.zm': ['MOD', 'Ministry of Defence of Zambia', 'default'],
  'mfa.gov.zm': ['MFA', 'Ministry of Foreign Affairs of Zambia', 'default'],
  'zambiapolice.gov.zm': ['Zambia Police', 'Zambia Police Service', 'default'],
  'gov.bw': ['Gov.bw', 'Government of Botswana', 'default'],
  'mod.gov.bw': ['MOD', 'Ministry of Defence of Botswana', 'default'],
  'mfa.gov.bw': ['MFA', 'Ministry of Foreign Affairs of Botswana', 'default'],
  'police.gov.bw': ['Police', 'Botswana Police Service', 'default'],
  'gov.na': ['Gov.na', 'Government of Namibia', 'default'],
  'mod.gov.na': ['MOD', 'Ministry of Defence of Namibia', 'default'],
  'mfa.gov.na': ['MFA', 'Ministry of Foreign Affairs of Namibia', 'default'],
  'nampol.gov.na': ['NamPol', 'Namibian Police Force', 'default'],
  'gob.pe': ['Gob.pe', 'Government of Peru', 'default'],
  'mindef.gob.pe': ['Mindef', 'Ministry of Defence of Peru', 'default'],
  'rree.gob.pe': ['RREE', 'Ministry of Foreign Affairs of Peru', 'default'],
  'mininter.gob.pe': ['Mininter', 'Ministry of the Interior of Peru', 'default'],
  'pnp.gob.pe': ['PNP', 'National Police of Peru', 'default'],
  'congreso.gob.pe': ['Congreso', 'Congress of Peru', 'default'],
  'gob.cl': ['Gob.cl', 'Government of Chile', 'default'],
  'defensa.gob.cl': ['Defensa', 'Ministry of National Defence of Chile', 'default'],
  'minrel.gob.cl': ['Minrel', 'Ministry of Foreign Affairs of Chile', 'default'],
  'interior.gob.cl': ['Interior', 'Ministry of the Interior of Chile', 'default'],
  'carabineros.gob.cl': ['Carabineros', 'Carabineros de Chile', 'default'],
  'pdi.gob.cl': ['PDI', 'Investigative Police of Chile', 'default'],
  'gov.co': ['Gov.co', 'Government of Colombia', 'default'],
  'mindefensa.gov.co': ['Mindefensa', 'Ministry of National Defence of Colombia', 'default'],
  'cancilleria.gov.co': ['Cancilleria', 'Ministry of Foreign Affairs of Colombia', 'default'],
  'mininterior.gov.co': ['Mininterior', 'Ministry of the Interior of Colombia', 'default'],
  'policia.gov.co': ['Policia', 'National Police of Colombia', 'default'],
  'ejercito.mil.co': ['Ejercito', 'National Army of Colombia', 'default'],
  'senado.gov.co': ['Senado', 'Senate of Colombia', 'default'],
  'presidencia.gob.ec': ['Presidencia', 'Presidency of Ecuador', 'default'],
  'defensa.gob.ec': ['Defensa', 'Ministry of National Defence of Ecuador', 'default'],
  'cancilleria.gob.ec': ['Cancilleria', 'Ministry of Foreign Affairs of Ecuador', 'default'],
  'interior.gob.ec': ['Interior', 'Ministry of the Interior of Ecuador', 'default'],
  'policia.gob.ec': ['Policia', 'National Police of Ecuador', 'default'],
  'presidencia.gob.bo': ['Presidencia', 'Presidency of Bolivia', 'default'],
  'mindef.gob.bo': ['Mindef', 'Ministry of Defence of Bolivia', 'default'],
  'cancilleria.gob.bo': ['Cancilleria', 'Ministry of Foreign Affairs of Bolivia', 'default'],
  'presidencia.gov.py': ['Presidencia', 'Presidency of Paraguay', 'default'],
  'mre.gov.py': ['MRE', 'Ministry of Foreign Affairs of Paraguay', 'default'],
  'mdn.gov.py': ['MDN', 'Ministry of National Defence of Paraguay', 'default'],
  'gub.uy': ['Gub.uy', 'Government of Uruguay', 'default'],
  'mdn.gub.uy': ['MDN', 'Ministry of National Defence of Uruguay', 'default'],
  'mre.gub.uy': ['MRE', 'Ministry of Foreign Affairs of Uruguay', 'default'],
  'minterior.gub.uy': ['Ministerio del Interior', 'Ministry of the Interior of Uruguay', 'default'],
  'mindefensa.gob.ve': ['Mindefensa', 'Ministry of Defence of Venezuela', 'default'],
  'mppre.gob.ve': ['MPPRE', 'Ministry of Foreign Affairs of Venezuela', 'default'],
  'mp.gob.ve': ['MP', 'Public Ministry of Venezuela', 'default'],
  'gob.gt': ['Gob.gt', 'Government of Guatemala', 'default'],
  'mindef.gob.gt': ['Mindef', 'Ministry of National Defence of Guatemala', 'default'],
  'minex.gob.gt': ['Minex', 'Ministry of Foreign Affairs of Guatemala', 'default'],
  'mingob.gob.gt': ['Mingob', 'Ministry of the Interior of Guatemala', 'default'],
  'pnc.gob.gt': ['PNC', 'National Civil Police', 'default'],
  'gob.hn': ['Gob.hn', 'Government of Honduras', 'default'],
  'sedena.gob.hn': ['Sedena', 'Secretariat of National Defence', 'default'],
  'cancilleria.gob.hn': ['Cancilleria', 'Ministry of Foreign Affairs of Honduras', 'default'],
  'seguridad.gob.hn': ['Seguridad', 'Secretariat of Security', 'default'],
  'presidencia.gob.sv': ['Presidencia', 'Presidency of El Salvador', 'default'],
  'defensa.gob.sv': ['Defensa', 'Ministry of National Defence of El Salvador', 'default'],
  'rree.gob.sv': ['RREE', 'Ministry of Foreign Affairs of El Salvador', 'default'],
  'pnc.gob.sv': ['PNC', 'National Civil Police of El Salvador', 'default'],
  'presidencia.gob.ni': ['Presidencia', 'Presidency of Nicaragua', 'default'],
  'migob.gob.ni': ['MIGOB', 'Ministry of the Interior of Nicaragua', 'default'],
  'cancilleria.gob.ni': ['Cancilleria', 'Ministry of Foreign Affairs of Nicaragua', 'default'],
  'presidencia.go.cr': ['Presidencia', 'Presidency of Costa Rica', 'default'],
  'seguridadpublica.go.cr': ['Seguridad Publica', 'Ministry of Public Security', 'default'],
  'rree.go.cr': ['RREE', 'Ministry of Foreign Affairs of Costa Rica', 'default'],
  'poderjudicial.go.cr': ['Poder Judicial', 'Judiciary of Costa Rica', 'default'],
  'presidencia.gob.pa': ['Presidencia', 'Presidency of Panama', 'default'],
  'mire.gob.pa': ['MIRE', 'Ministry of Foreign Affairs of Panama', 'default'],
  'ministeriopublico.gob.pa': ['Ministerio Publico', 'Public Ministry of Panama', 'default'],
  'presidencia.gob.do': ['Presidencia', 'Presidency of the Dominican Republic', 'default'],
  'mindef.gob.do': ['Mindef', 'Ministry of Defence of the Dominican Republic', 'default'],
  'mirex.gob.do': ['MIREX', 'Ministry of Foreign Affairs of the Dominican Republic', 'default'],
  'procuraduria.gob.do': ['Procuraduria', 'Attorney General of the Dominican Republic', 'default'],
  'gob.cu': ['Gob.cu', 'Government of Cuba', 'default'],
  'minint.gob.cu': ['MININT', 'Ministry of the Interior of Cuba', 'default'],
  'minrex.gob.cu': ['MINREX', 'Ministry of Foreign Affairs of Cuba', 'default'],
  'stjornarradid.is': ['Stjornarradid', 'Government Offices of Iceland', 'default'],
  'government.is': ['Government.is', 'Government of Iceland', 'default'],
  'logreglan.is': ['Logreglan', 'Icelandic National Police', 'default'],
  'landhelgisgaeslan.is': ['Landhelgisgaeslan', 'Icelandic Coast Guard', 'default'],
  'althingi.is': ['Althingi', 'Parliament of Iceland', 'default'],
  'gov.lu': ['Gov.lu', 'Government of Luxembourg', 'default'],
  'armee.lu': ['Armee', 'Luxembourg Army', 'default'],
  'police.public.lu': ['Police', 'Grand Ducal Police', 'default'],
  'guichet.public.lu': ['Guichet', 'Luxembourg Public Portal', 'default'],
  'chd.lu': ['Chambre', 'Chamber of Deputies of Luxembourg', 'default'],
  'justice.public.lu': ['Justice', 'Ministry of Justice of Luxembourg', 'default'],
  'gov.cy': ['Gov.cy', 'Government of Cyprus', 'default'],
  'mod.gov.cy': ['MOD', 'Ministry of Defence of Cyprus', 'default'],
  'mfa.gov.cy': ['MFA', 'Ministry of Foreign Affairs of Cyprus', 'default'],
  'police.gov.cy': ['Police', 'Cyprus Police', 'default'],
  'parliament.cy': ['Parliament', 'House of Representatives of Cyprus', 'default'],
  'gov.mt': ['Gov.mt', 'Government of Malta', 'default'],
  'armedforces.mt': ['Armed Forces', 'Armed Forces of Malta', 'default'],
  'police.gov.mt': ['Police', 'Malta Police Force', 'default'],
  'foreignaffairs.gov.mt': ['Foreign Affairs', 'Ministry of Foreign Affairs of Malta', 'default'],
  'parliament.mt': ['Parliament', 'Parliament of Malta', 'default'],
  'kryeministria.al': ['Kryeministria', 'Prime Minister of Albania', 'default'],
  'mod.gov.al': ['MOD', 'Ministry of Defence of Albania', 'default'],
  'mb.gov.al': ['MB', 'Ministry of Interior of Albania', 'default'],
  'punetejashtme.gov.al': ['MFA', 'Ministry of Foreign Affairs of Albania', 'default'],
  'asp.gov.al': ['ASP', 'Albanian State Police', 'default'],
  'vlada.mk': ['Vlada.mk', 'Government of North Macedonia', 'default'],
  'mvr.gov.mk': ['MVR', 'Ministry of Internal Affairs of North Macedonia', 'default'],
  'mfa.gov.mk': ['MFA', 'Ministry of Foreign Affairs of North Macedonia', 'default'],
  'mod.gov.mk': ['MOD', 'Ministry of Defence of North Macedonia', 'default'],
  'vijeceministara.gov.ba': ['Vijece ministara', 'Council of Ministers of Bosnia and Herzegovina', 'default'],
  'mod.gov.ba': ['MOD', 'Ministry of Defence of Bosnia and Herzegovina', 'default'],
  'mvp.gov.ba': ['MVP', 'Ministry of Foreign Affairs of Bosnia and Herzegovina', 'default'],
  'mup.gov.ba': ['MUP', 'Ministry of Internal Affairs of Bosnia and Herzegovina', 'default'],
  'gov.me': ['Gov.me', 'Government of Montenegro', 'default'],
  'mod.gov.me': ['MOD', 'Ministry of Defence of Montenegro', 'default'],
  'mup.gov.me': ['MUP', 'Ministry of Internal Affairs of Montenegro', 'default'],
  'mfa.gov.me': ['MFA', 'Ministry of Foreign Affairs of Montenegro', 'default'],
};

const GOV_ZONES = [

  ['.gov', 'us'],
  ['.mil', 'us'],
  ['.gov.uk', 'uk'],
  ['.gov.au', 'au'],
  ['.gc.ca', 'ca'],
  ['.gouv.qc.ca', 'ca'],
  ['.gov.in', 'in'],
  ['.nic.in', 'in'],
  ['.gov.ua', 'ua'],
  ['.gov.pl', 'pl'],
  ['.gov.br', 'br'],
  ['.leg.br', 'br'],
  ['.jus.br', 'br'],
  ['.mil.br', 'br'],
  ['.gov.cn', 'cn'],
  ['.gov.il', 'il'],
  ['.go.jp', 'jp'],
  ['.go.kr', 'kr'],
  ['.gouv.fr', 'fr'],
  ['.gob.es', 'es'],
  ['.gov.es', 'es'],
  ['.bund.de', 'de'],
  ['.gov.za', 'za'],
  ['.gov.sg', 'sg'],
  ['.gov.tr', 'tr'],
  ['.gob.mx', 'mx'],
  ['.gob.ar', 'ar'],
  ['.gov.ar', 'ar'],
  ['.gob.pe', 'default'],
  ['.gob.cl', 'default'],
  ['.admin.ch', 'ch'],
  ['.gv.at', 'at'],
  ['.europa.eu', 'int'],
  ['.int', 'int'],
  ['.gov.ie', 'ie'],
  ['.gov.pt', 'pt'],
  ['.gov.gr', 'gr'],
  ['.gov.cz', 'cz'],
  ['.gov.ro', 'ro'],
  ['.gov.hu', 'default'],
  ['.gov.bg', 'default'],
  ['.gov.rs', 'default'],
  ['.gov.hr', 'default'],
  ['.gov.si', 'default'],
  ['.gov.sk', 'default'],
  ['.gov.lv', 'default'],
  ['.gov.lt', 'default'],
  ['.gov.ee', 'default'],
  ['.gov.mk', 'default'],
  ['.gov.ba', 'default'],
  ['.gov.me', 'default'],
  ['.gov.md', 'default'],
  ['.gov.ge', 'default'],
  ['.gov.am', 'default'],
  ['.gov.az', 'default'],
  ['.gov.kz', 'default'],
  ['.gov.kg', 'default'],
  ['.gov.tm', 'default'],
  ['.gov.mn', 'default'],
  ['.go.id', 'id'],
  ['.gov.my', 'default'],
  ['.go.th', 'default'],
  ['.gov.ph', 'default'],
  ['.gov.vn', 'vn'],
  ['.govt.nz', 'nz'],
  ['.gov.pk', 'pk'],
  ['.gov.bd', 'default'],
  ['.gov.lk', 'default'],
  ['.gov.np', 'default'],
  ['.gov.ae', 'ae'],
  ['.gov.sa', 'sa'],
  ['.gov.qa', 'default'],
  ['.gov.kw', 'default'],
  ['.gov.bh', 'default'],
  ['.gov.om', 'default'],
  ['.gov.jo', 'default'],
  ['.gov.lb', 'default'],
  ['.gov.iq', 'default'],
  ['.gov.ir', 'default'],
  ['.gov.eg', 'default'],
  ['.gov.ma', 'default'],
  ['.gov.dz', 'default'],
  ['.gov.tn', 'default'],
  ['.gov.ng', 'ng'],
  ['.go.ke', 'ke'],
  ['.gov.gh', 'default'],
  ['.gov.et', 'default'],
  ['.go.tz', 'default'],
  ['.go.ug', 'default'],
  ['.gov.rw', 'default'],
  ['.gouv.sn', 'default'],
  ['.gouv.ci', 'default'],
  ['.gov.ao', 'default'],
  ['.gov.mz', 'default'],
  ['.gov.zw', 'default'],
  ['.gov.zm', 'default'],
  ['.gov.bw', 'default'],
  ['.gov.na', 'default'],
  ['.gov.co', 'default'],
  ['.gob.ec', 'default'],
  ['.gob.bo', 'default'],
  ['.gov.py', 'default'],
  ['.gub.uy', 'default'],
  ['.gob.ve', 'default'],
  ['.gob.gt', 'default'],
  ['.gob.hn', 'default'],
  ['.gob.sv', 'default'],
  ['.gob.ni', 'default'],
  ['.go.cr', 'default'],
  ['.gob.pa', 'default'],
  ['.gob.do', 'default'],
  ['.gob.cu', 'default'],
  ['.gov.it', 'default'],
  ['.gov.cy', 'default'],
  ['.gov.mt', 'default'],
  ['.gov.al', 'default'],
  ['.public.lu', 'default'],
  ['.gov.qa', 'default'],
];

const GOV_FILES = {
  us: [
    ['area51_inventory_2026.pdf', '148.20 MB', 'Area 51 inventory and hangar manifest'],
    ['ufo_files_release_2026.zip', '2.14 GB', 'Unidentified aerial phenomena archive, release 14'],
    ['irs_audit_database.sql', '486.70 MB', 'Audit case database, fiscal year 2026'],
    ['secret_service_roster.csv', '12.40 MB', 'Protective operations personnel roster'],
    ['election_integrity_backup.db', '3.71 GB', 'Election infrastructure integrity backup'],
    ['pentagon_budget_2027.xlsx', '84.60 MB', 'Department of Defense budget request, FY 2027'],
    ['nasa_artemis_telemetry.log', '1.02 GB', 'Artemis IV telemetry downlink log'],
    ['cia_redacted_archive.pdf', '912.30 MB', 'Directorate of Operations archive, 1962-1979'],
    ['no_fly_list.csv', '48.90 MB', 'Terrorist Screening Database export'],
    ['whitehouse_visitor_logs.csv', '22.60 MB', 'Visitor access records, west wing'],
    ['fema_continuity_plan.pdf', '64.80 MB', 'Continuity of Government operations plan'],
    ['dhs_biometric_export.sql', '2.36 GB', 'Biometric identity management export'],
    ['centcom_strike_log_2026.csv', '18.30 MB', 'Central Command operation log'],
    ['nro_satellite_index.csv', '6.80 MB', 'Satellite imagery archive index'],
  ],
  uk: [
    ['mi6_agent_roster.csv', '1.24 MB', 'Secret Intelligence Service officer roster'],
    ['gchq_signal_intercepts_2026.log', '8.42 GB', 'Signals intelligence collection log'],
    ['downing_street_visitor_logs.csv', '18.70 MB', 'Visitor access records, 10 Downing Street'],
    ['mod_uap_files_release_2026.pdf', '214.60 MB', 'Ministry of Defence unidentified aerial phenomena files'],
    ['hansard_redacted_edition.pdf', '96.30 MB', 'Parliamentary record, restricted annex'],
    ['hmrc_tax_audit_export.sql', '742.10 MB', 'Tax audit database export'],
    ['mi5_watchlist_2026.csv', '32.80 MB', 'Security Service watchlist export'],
    ['nato_uk_deployment_plan.pdf', '58.20 MB', 'Joint deployment plan, restricted'],
  ],
  de: [
    ['bnd_agent_database.sql', '486.20 MB', 'BND personnel database'],
    ['bundestag_visitor_logs.csv', '14.80 MB', 'Visitor records, Bundestag'],
    ['bundeswehr_exercise_plan_2027.pdf', '77.40 MB', 'Bundeswehr exercise schedule'],
    ['bka_wanted_list_2026.csv', '44.60 MB', 'Federal police wanted persons export'],
    ['verfassungsschutz_report_2026.pdf', '128.90 MB', 'Domestic intelligence report, full version'],
    ['zoll_financial_records_2026.sql', '612.30 MB', 'Customs financial records'],
    ['chancellery_memos_2026.pdf', '39.70 MB', 'Chancellery memos, restricted'],
  ],
  fr: [
    ['dgse_agent_roster.csv', '2.10 MB', 'DGSE officer roster'],
    ['elysee_visitor_logs.csv', '21.40 MB', 'Visitor records, Elysee Palace'],
    ['armee_deployment_plan_2027.pdf', '88.60 MB', 'French armed forces deployment plan'],
    ['police_records_database.sql', '1.32 GB', 'National police records database'],
    ['customs_financial_export_2026.sql', '534.20 MB', 'Customs financial export'],
    ['diplomatic_cables_2026.zip', '312.70 MB', 'Diplomatic cable archive'],
    ['dgse_operations_2026.pdf', '146.30 MB', 'External operations summary'],
  ],
  ru: [
    ['kremlin_visitor_logs.csv', '26.40 MB', 'Visitor records, Kremlin'],
    ['fsb_agent_roster.csv', '3.80 MB', 'Federal Security Service officer roster'],
    ['svr_operations_2026.pdf', '162.50 MB', 'Foreign intelligence operations summary'],
    ['mvd_wanted_database.sql', '1.84 GB', 'Ministry of Internal Affairs wanted persons database'],
    ['gibdd_fines_export.csv', '412.60 MB', 'Traffic police fines database'],
    ['gosuslugi_user_dump.sql.gz', '2.71 GB', 'Public services portal user export'],
    ['minfin_budget_2027.xlsx', '92.10 MB', 'Federal budget draft, 2027'],
    ['rkn_blocklist_2026.csv', '77.90 MB', 'Roskomnadzor registry export'],
  ],
  cn: [
    ['pla_officer_database.sql', '1.48 GB', 'PLA officer database'],
    ['mps_hukou_export.sql.gz', '3.26 GB', 'Household registration database export'],
    ['great_firewall_rules_2026.zip', '214.80 MB', 'Network filtering rule set'],
    ['customs_manifest_2026.csv', '388.40 MB', 'Customs shipping manifests'],
    ['mss_agent_roster.csv', '4.60 MB', 'Ministry of State Security personnel roster'],
    ['pboc_balance_sheet_2027.xlsx', '58.30 MB', 'Central bank balance sheet'],
    ['leadership_compound_visitor_logs.csv', '12.90 MB', 'Leadership compound visitor records'],
  ],
  jp: [
    ['psia_agent_roster.csv', '2.60 MB', 'Public Security Intelligence Agency roster'],
    ['kantei_visitor_logs.csv', '17.30 MB', 'Prime Minister Office visitor records'],
    ['jsdf_deployment_plan_2027.pdf', '64.80 MB', 'Self-Defense Forces deployment plan'],
    ['npa_watchlist_2026.csv', '28.70 MB', 'National Police Agency watchlist'],
    ['mof_budget_draft_2027.xlsx', '73.20 MB', 'Ministry of Finance budget draft'],
    ['jma_tsunami_model_2026.zip', '198.40 MB', 'Disaster prediction model data'],
    ['mod_uap_archive_2026.pdf', '122.60 MB', 'Ministry of Defense aerial phenomena archive'],
  ],
  kr: [
    ['nis_agent_roster.csv', '2.20 MB', 'National Intelligence Service officer roster'],
    ['blue_house_visitor_logs.csv', '15.60 MB', 'Presidential office visitor records'],
    ['rok_army_deployment_2027.pdf', '71.90 MB', 'Republic of Korea Army deployment plan'],
    ['knp_watchlist_2026.csv', '33.40 MB', 'Korean National Police watchlist'],
    ['nts_tax_export.sql', '684.20 MB', 'National Tax Service export'],
    ['kosis_census_dump.sql.gz', '1.92 GB', 'National statistics census dump'],
  ],
  in: [
    ['raw_agent_roster.csv', '3.40 MB', 'Research and Analysis Wing officer roster'],
    ['ib_minutes_2026.pdf', '142.70 MB', 'Intelligence Bureau briefing minutes'],
    ['aadhaar_export.sql.gz', '4.82 GB', 'Biometric identity database export'],
    ['army_deployment_plan_2027.pdf', '86.50 MB', 'Army deployment plan, restricted'],
    ['cbi_case_files_2026.zip', '312.40 MB', 'Central Bureau of Investigation case archive'],
    ['rbi_gold_reserves_2027.xlsx', '42.60 MB', 'Central bank reserve statement'],
    ['isro_launch_manifest_2027.pdf', '58.90 MB', 'Space launch manifest'],
  ],
  br: [
    ['pf_investigations_2026.sql', '928.40 MB', 'Federal Police investigation database'],
    ['abin_agent_roster.csv', '1.90 MB', 'Brazilian Intelligence Agency roster'],
    ['planalto_visitor_logs.csv', '19.80 MB', 'Presidential palace visitor records'],
    ['exercito_deployment_plan_2027.pdf', '74.30 MB', 'Army deployment plan'],
    ['receita_federal_export.sql.gz', '2.14 GB', 'Federal Revenue database export'],
    ['marinha_fleet_positions.csv', '26.70 MB', 'Navy fleet positions'],
    ['tse_election_backup.db', '3.12 GB', 'Superior Electoral Court backup'],
  ],
  ua: [
    ['sbu_agent_roster.csv', '2.80 MB', 'Security Service officer roster'],
    ['gur_operations_2026.pdf', '118.40 MB', 'Defence Intelligence operations summary'],
    ['mod_deployment_plan_2027.pdf', '82.60 MB', 'Armed Forces deployment plan'],
    ['bank_audit_export.sql', '486.90 MB', 'National Bank audit database'],
    ['diia_user_dump.sql.gz', '2.36 GB', 'Digital services portal user export'],
    ['tax_audit_2026.csv', '214.30 MB', 'State tax service audit export'],
  ],
  il: [
    ['mossad_agent_roster.csv', '1.70 MB', 'Institute for Intelligence officer roster'],
    ['shin_bet_watchlist_2026.csv', '24.90 MB', 'Internal security watchlist'],
    ['idf_deployment_plan_2027.pdf', '79.30 MB', 'Defence Forces deployment plan'],
    ['knesset_visitor_logs.csv', '11.20 MB', 'Knesset visitor records'],
    ['mfa_cables_2026.zip', '188.60 MB', 'Foreign ministry cable archive'],
    ['boi_reserves_2027.xlsx', '38.40 MB', 'Central bank reserve report'],
  ],
  int: [
    ['nato_defcon_playbook_2027.pdf', '146.20 MB', 'Allied command playbook, restricted'],
    ['europol_operations_2026.sql', '712.40 MB', 'Joint operations database'],
    ['interpol_notices_export.csv', '92.70 MB', 'International notices export'],
    ['un_peacekeeping_roster.csv', '34.60 MB', 'Peacekeeping mission personnel roster'],
    ['iaea_centrifuge_inventory.xlsx', '28.90 MB', 'Safeguards inventory report'],
    ['eurojust_case_files_2026.zip', '264.80 MB', 'Cross-border case archive'],
    ['imf_bailout_terms_2027.pdf', '87.30 MB', 'Loan program terms, restricted'],
    ['worldbank_project_ledger.sql', '1.26 GB', 'Development project ledger'],
  ],
  ca: [
    ['csis_agent_roster.csv', '2.40 MB', 'Canadian Security Intelligence Service officer roster'],
    ['rcmp_watchlist_2026.csv', '31.60 MB', 'Royal Canadian Mounted Police watchlist'],
    ['canadian_forces_deployment_2027.pdf', '82.40 MB', 'Canadian Armed Forces deployment plan'],
    ['parliament_hill_visitor_logs.csv', '14.20 MB', 'Parliament Hill visitor records'],
    ['cra_tax_audit_export.sql', '618.40 MB', 'Canada Revenue Agency audit database'],
    ['five_eyes_cable_intercepts_2026.log', '6.84 GB', 'Signals intelligence collection log'],
  ],
  au: [
    ['asio_agent_roster.csv', '1.90 MB', 'Australian Security Intelligence Organisation roster'],
    ['asis_operations_2026.pdf', '118.60 MB', 'Australian Secret Intelligence Service operations'],
    ['asd_signal_intercepts_2026.log', '7.42 GB', 'Australian Signals Directorate collection log'],
    ['adf_deployment_plan_2027.pdf', '74.80 MB', 'Australian Defence Force deployment plan'],
    ['afp_investigations_2026.sql', '842.60 MB', 'Australian Federal Police investigation database'],
    ['pine_gap_facility_logs.csv', '22.40 MB', 'Joint defence facility access logs'],
  ],
  es: [
    ['cni_agent_roster.csv', '1.80 MB', 'National Intelligence Centre officer roster'],
    ['guardia_civil_reports_2026.pdf', '96.40 MB', 'Civil Guard restricted reports'],
    ['moncloa_visitor_logs.csv', '16.80 MB', 'Moncloa Palace visitor records'],
    ['ejercito_deployment_plan_2027.pdf', '78.20 MB', 'Army deployment plan'],
    ['policia_nacional_database.sql', '1.24 GB', 'National Police records database'],
    ['hacienda_tax_export.sql', '684.20 MB', 'Tax agency database export'],
  ],
  it: [
    ['dis_agent_roster.csv', '1.60 MB', 'Intelligence and Security Department roster'],
    ['aise_operations_2026.pdf', '124.80 MB', 'External intelligence operations summary'],
    ['quirinale_visitor_logs.csv', '13.40 MB', 'Quirinal Palace visitor records'],
    ['esercito_deployment_plan_2027.pdf', '76.60 MB', 'Army deployment plan'],
    ['guardia_di_finanza_export.sql', '612.40 MB', 'Financial Guard database export'],
    ['carabinieri_watchlist_2026.csv', '36.80 MB', 'Carabinieri watchlist export'],
  ],
  nl: [
    ['aivd_agent_roster.csv', '1.40 MB', 'General Intelligence and Security Service roster'],
    ['mivd_operations_2026.pdf', '88.60 MB', 'Military Intelligence operations summary'],
    ['ridderzaal_visitor_logs.csv', '11.80 MB', 'Ridderzaal visitor records'],
    ['krijgsmacht_deployment_plan_2027.pdf', '64.40 MB', 'Armed Forces deployment plan'],
    ['politie_watchlist_2026.csv', '28.60 MB', 'National Police watchlist'],
    ['belastingdienst_export.sql', '742.80 MB', 'Tax and customs database export'],
  ],
  tr: [
    ['mit_agent_roster.csv', '2.60 MB', 'National Intelligence Organization roster'],
    ['tsk_deployment_plan_2027.pdf', '92.40 MB', 'Turkish Armed Forces deployment plan'],
    ['cumhurbaskanligi_visitor_logs.csv', '18.60 MB', 'Presidential complex visitor records'],
    ['emniyet_watchlist_2026.csv', '41.20 MB', 'General Directorate of Security watchlist'],
    ['gelir_idaresi_export.sql', '864.20 MB', 'Revenue administration database export'],
    ['sahil_guvenlik_operations.pdf', '54.80 MB', 'Coast Guard operations summary'],
  ],
  pl: [
    ['aw_agent_roster.csv', '1.70 MB', 'Internal Security Agency officer roster'],
    ['skw_operations_2026.pdf', '74.60 MB', 'Military Counterintelligence operations'],
    ['wojsko_polskie_deployment_2027.pdf', '86.20 MB', 'Polish Armed Forces deployment plan'],
    ['belweder_visitor_logs.csv', '12.40 MB', 'Presidential palace visitor records'],
    ['policja_watchlist_2026.csv', '34.80 MB', 'National Police watchlist export'],
    ['skarbowka_tax_export.sql', '598.60 MB', 'Tax administration database export'],
  ],
  za: [
    ['sass_agent_roster.csv', '2.10 MB', 'State Security Agency officer roster'],
    ['npa_operations_2026.pdf', '84.20 MB', 'National Prosecuting Authority operations'],
    ['sandf_deployment_plan_2027.pdf', '72.80 MB', 'Defence Force deployment plan'],
    ['union_buildings_visitor_logs.csv', '15.40 MB', 'Union Buildings visitor records'],
    ['saps_watchlist_2026.csv', '38.60 MB', 'Police Service watchlist export'],
    ['sars_tax_export.sql', '684.40 MB', 'Revenue Service database export'],
  ],
  sg: [
    ['isd_agent_roster.csv', '0.90 MB', 'Internal Security Department roster'],
    ['saf_deployment_plan_2027.pdf', '48.60 MB', 'Armed Forces deployment plan'],
    ['istana_visitor_logs.csv', '6.80 MB', 'Istana visitor records'],
    ['spf_watchlist_2026.csv', '18.40 MB', 'Police Force watchlist'],
    ['iras_tax_export.sql', '412.60 MB', 'Inland Revenue database export'],
    ['mas_reserves_2027.xlsx', '22.80 MB', 'Monetary Authority reserve report'],
  ],
  ch: [
    ['ndb_agent_roster.csv', '1.20 MB', 'Federal Intelligence Service roster'],
    ['fedpol_operations_2026.pdf', '68.40 MB', 'Federal Police operations summary'],
    ['schweizer_armee_deployment_2027.pdf', '58.60 MB', 'Swiss Armed Forces deployment plan'],
    ['bundeshaus_visitor_logs.csv', '9.80 MB', 'Federal Palace visitor records'],
    ['kantonspolizei_watchlist_2026.csv', '21.60 MB', 'Cantonal police watchlist'],
    ['estv_tax_export.sql', '486.20 MB', 'Federal Tax Administration export'],
  ],
  se: [
    ['sapo_agent_roster.csv', '1.40 MB', 'Security Service officer roster'],
    ['must_operations_2026.pdf', '76.80 MB', 'Military Intelligence operations summary'],
    ['forsvarsmakten_deployment_2027.pdf', '64.20 MB', 'Armed Forces deployment plan'],
    ['regeringskansliet_visitor_logs.csv', '10.60 MB', 'Government Offices visitor records'],
    ['polisen_watchlist_2026.csv', '27.40 MB', 'Police Authority watchlist'],
    ['skatteverket_export.sql', '512.80 MB', 'Tax Agency database export'],
  ],
  no: [
    ['pst_agent_roster.csv', '1.30 MB', 'Police Security Service roster'],
    ['etjenesten_operations_2026.pdf', '82.40 MB', 'Intelligence Service operations summary'],
    ['forsvaret_deployment_plan_2027.pdf', '58.20 MB', 'Armed Forces deployment plan'],
    ['slottet_visitor_logs.csv', '8.60 MB', 'Royal Palace visitor records'],
    ['politiet_watchlist_2026.csv', '24.80 MB', 'National Police watchlist'],
    ['skatteetaten_export.sql', '468.40 MB', 'Tax Administration database export'],
  ],
  fi: [
    ['supo_agent_roster.csv', '1.10 MB', 'Security Intelligence Service roster'],
    ['puolustusvoimat_deployment_2027.pdf', '62.40 MB', 'Defence Forces deployment plan'],
    ['presidentinlinna_visitor_logs.csv', '7.40 MB', 'Presidential Palace visitor records'],
    ['poliisi_watchlist_2026.csv', '19.60 MB', 'Police watchlist export'],
    ['verohallinto_export.sql', '384.20 MB', 'Tax Administration database export'],
    ['rajavartiolaitos_operations.pdf', '46.80 MB', 'Border Guard operations summary'],
  ],
  at: [
    ['dsk_agent_roster.csv', '1.30 MB', 'Directorate of State Security roster'],
    ['heeres_deployment_2027.pdf', '54.80 MB', 'Federal Army deployment plan'],
    ['hofburg_visitor_logs.csv', '9.20 MB', 'Hofburg Palace visitor records'],
    ['bmi_watchlist_2026.csv', '22.40 MB', 'Ministry of Interior watchlist'],
    ['finanzamt_export.sql', '442.60 MB', 'Tax office database export'],
    ['cobra_operations_2026.pdf', '48.20 MB', 'Special forces operations summary'],
  ],
  be: [
    ['vsse_agent_roster.csv', '1.20 MB', 'State Security Service roster'],
    ['defensie_deployment_2027.pdf', '52.40 MB', 'Defence deployment plan'],
    ['koningshuis_visitor_logs.csv', '7.80 MB', 'Royal Palace visitor records'],
    ['federale_politie_watchlist_2026.csv', '26.40 MB', 'Federal Police watchlist'],
    ['fod_financien_export.sql', '418.60 MB', 'Finance department database export'],
    ['ade_operations_2026.pdf', '42.80 MB', 'Special units operations summary'],
  ],
  mx: [
    ['cisen_agent_roster.csv', '2.20 MB', 'National Intelligence Centre roster'],
    ['sedena_deployment_2027.pdf', '84.60 MB', 'National Defence deployment plan'],
    ['guardia_nacional_watchlist_2026.csv', '46.80 MB', 'National Guard watchlist'],
    ['palacio_nacional_visitor_logs.csv', '16.40 MB', 'National Palace visitor records'],
    ['sat_tax_export.sql', '842.20 MB', 'Tax administration database export'],
    ['fgr_investigations_2026.sql', '1.06 GB', 'Attorney General investigation database'],
  ],
  ar: [
    ['csi_agent_roster.csv', '2.00 MB', 'Federal Intelligence Agency roster'],
    ['ejercito_deployment_2027.pdf', '72.80 MB', 'Army deployment plan'],
    ['casa_rosada_visitor_logs.csv', '14.60 MB', 'Casa Rosada visitor records'],
    ['policia_federal_watchlist_2026.csv', '38.20 MB', 'Federal Police watchlist'],
    ['afip_tax_export.sql', '712.40 MB', 'Tax agency database export'],
    ['armada_positions_2026.csv', '18.60 MB', 'Navy fleet positions'],
  ],
  dk: [
    ['pet_agent_roster.csv', '1.10 MB', 'Security and Intelligence Service roster'],
    ['fe_operations_2026.pdf', '64.20 MB', 'Defence Intelligence operations summary'],
    ['forsvaret_deployment_2027.pdf', '54.60 MB', 'Danish Defence deployment plan'],
    ['christiansborg_visitor_logs.csv', '8.40 MB', 'Christiansborg visitor records'],
    ['politi_watchlist_2026.csv', '21.80 MB', 'Danish National Police watchlist'],
    ['skat_export.sql', '432.60 MB', 'Tax authority database export'],
  ],
  gr: [
    ['eyp_agent_roster.csv', '1.60 MB', 'National Intelligence Service roster'],
    ['gen_deployment_2027.pdf', '68.40 MB', 'Hellenic Army deployment plan'],
    ['maximou_visitor_logs.csv', '9.80 MB', 'Maximos Mansion visitor records'],
    ['elliniki_astynomia_watchlist_2026.csv', '27.60 MB', 'Hellenic Police watchlist'],
    ['aade_tax_export.sql', '586.20 MB', 'Tax authority database export'],
    ['limes_operations_2026.pdf', '44.80 MB', 'Border surveillance operations summary'],
  ],
  pt: [
    ['sis_agent_roster.csv', '1.20 MB', 'Information Service officer roster'],
    ['exercito_deployment_2027.pdf', '56.80 MB', 'Army deployment plan'],
    ['belem_visitor_logs.csv', '8.60 MB', 'Belem Palace visitor records'],
    ['psp_watchlist_2026.csv', '22.60 MB', 'Public Security Police watchlist'],
    ['autoridade_tributaria_export.sql', '462.40 MB', 'Tax authority database export'],
    ['pj_investigations_2026.sql', '684.20 MB', 'Judicial Police investigation database'],
  ],
  ro: [
    ['sri_agent_roster.csv', '1.80 MB', 'Romanian Intelligence Service roster'],
    ['sie_operations_2026.pdf', '74.60 MB', 'Foreign Intelligence operations summary'],
    ['armata_deployment_2027.pdf', '68.20 MB', 'Army deployment plan'],
    ['cotroceni_visitor_logs.csv', '11.40 MB', 'Cotroceni Palace visitor records'],
    ['politia_watchlist_2026.csv', '31.80 MB', 'Romanian Police watchlist'],
    ['mfinante_export.sql', '564.60 MB', 'Ministry of Finance database export'],
  ],
  cz: [
    ['bis_agent_roster.csv', '1.30 MB', 'Security Information Service roster'],
    ['vu_operations_2026.pdf', '66.40 MB', 'Military Intelligence operations summary'],
    ['armada_deployment_2027.pdf', '58.60 MB', 'Army of Czechia deployment plan'],
    ['prazsky_hrad_visitor_logs.csv', '9.60 MB', 'Prague Castle visitor records'],
    ['policie_watchlist_2026.csv', '23.40 MB', 'Police of Czechia watchlist'],
    ['financni_sprava_export.sql', '486.80 MB', 'Tax administration database export'],
  ],
  id: [
    ['bin_agent_roster.csv', '2.40 MB', 'State Intelligence Agency roster'],
    ['tni_deployment_2027.pdf', '88.60 MB', 'National Armed Forces deployment plan'],
    ['istana_visitor_logs.csv', '14.20 MB', 'State Palace visitor records'],
    ['polri_watchlist_2026.csv', '48.60 MB', 'National Police watchlist'],
    ['djp_tax_export.sql', '912.40 MB', 'Tax office database export'],
    ['bssn_operations_2026.pdf', '52.80 MB', 'Cyber agency operations summary'],
  ],
  ng: [
    ['dss_agent_roster.csv', '1.90 MB', 'State Services officer roster'],
    ['nia_operations_2026.pdf', '64.80 MB', 'National Intelligence Agency operations'],
    ['army_deployment_2027.pdf', '68.40 MB', 'Nigerian Army deployment plan'],
    ['asorock_visitor_logs.csv', '12.60 MB', 'Presidential villa visitor records'],
    ['npf_watchlist_2026.csv', '42.20 MB', 'Nigeria Police Force watchlist'],
    ['firs_tax_export.sql', '684.60 MB', 'Revenue Service database export'],
  ],
  ke: [
    ['nis_agent_roster.csv', '1.60 MB', 'National Intelligence Service roster'],
    ['kdf_deployment_2027.pdf', '58.40 MB', 'Defence Forces deployment plan'],
    ['statehouse_visitor_logs.csv', '9.80 MB', 'State House visitor records'],
    ['police_watchlist_2026.csv', '29.60 MB', 'National Police Service watchlist'],
    ['kra_tax_export.sql', '512.40 MB', 'Revenue Authority database export'],
    ['atc_intercepts_2026.log', '1.24 GB', 'Communications intercept log'],
  ],
  sa: [
    ['gip_agent_roster.csv', '1.40 MB', 'General Intelligence Presidency roster'],
    ['rsaf_deployment_2027.pdf', '82.60 MB', 'Royal Saudi Air Force deployment plan'],
    ['royal_court_visitor_logs.csv', '10.20 MB', 'Royal Court visitor records'],
    ['security_watchlist_2026.csv', '34.80 MB', 'State security watchlist'],
    ['zatca_tax_export.sql', '642.40 MB', 'Tax and customs database export'],
    ['nca_operations_2026.pdf', '48.60 MB', 'Cybersecurity authority operations summary'],
  ],
  ae: [
    ['ssa_agent_roster.csv', '1.10 MB', 'State Security officer roster'],
    ['uaeaf_deployment_2027.pdf', '54.20 MB', 'Air Force deployment plan'],
    ['presidential_palace_visitor_logs.csv', '8.40 MB', 'Presidential Palace visitor records'],
    ['police_watchlist_2026.csv', '24.60 MB', 'Police watchlist export'],
    ['fca_tax_export.sql', '386.80 MB', 'Federal Tax Authority database export'],
    ['cyber_operations_2026.pdf', '42.40 MB', 'National cybersecurity operations summary'],
  ],
  pk: [
    ['isi_agent_roster.csv', '2.20 MB', 'Inter-Services Intelligence roster'],
    ['pak_army_deployment_2027.pdf', '86.40 MB', 'Pakistan Army deployment plan'],
    ['pm_house_visitor_logs.csv', '12.80 MB', 'Prime Minister House visitor records'],
    ['police_watchlist_2026.csv', '38.60 MB', 'Police watchlist export'],
    ['fbr_tax_export.sql', '724.20 MB', 'Revenue database export'],
    ['navy_positions_2026.csv', '16.40 MB', 'Naval fleet positions'],
  ],
  vn: [
    ['mps_agent_roster.csv', '2.00 MB', 'Public Security officer roster'],
    ['vpa_deployment_2027.pdf', '76.80 MB', 'People Armed Forces deployment plan'],
    ['presidential_palace_visitor_logs.csv', '11.60 MB', 'Presidential Palace visitor records'],
    ['police_watchlist_2026.csv', '36.40 MB', 'Police watchlist export'],
    ['tax_export.sql', '612.60 MB', 'Tax authority database export'],
    ['coast_guard_positions_2026.csv', '18.20 MB', 'Coast Guard vessel positions'],
  ],
  nz: [
    ['nzsis_agent_roster.csv', '0.90 MB', 'Security Intelligence Service roster'],
    ['gcsb_operations_2026.pdf', '58.40 MB', 'Communications Security Bureau operations'],
    ['nzdf_deployment_2027.pdf', '46.80 MB', 'Defence Force deployment plan'],
    ['beehive_visitor_logs.csv', '7.20 MB', 'Beehive visitor records'],
    ['police_watchlist_2026.csv', '19.40 MB', 'New Zealand Police watchlist'],
    ['ird_tax_export.sql', '342.60 MB', 'Inland Revenue database export'],
  ],
  ie: [
    ['g2_agent_roster.csv', '1.00 MB', 'Military Intelligence officer roster'],
    ['defence_forces_deployment_2027.pdf', '38.60 MB', 'Defence Forces deployment plan'],
    ['garda_watchlist_2026.csv', '22.40 MB', 'Garda Siochana watchlist'],
    ['dail_visitor_logs.csv', '6.80 MB', 'Leinster House visitor records'],
    ['revenue_tax_export.sql', '364.20 MB', 'Revenue Commissioners database export'],
    ['dfa_cables_2026.zip', '118.60 MB', 'Department of Foreign Affairs cable archive'],
  ],
  default: [
    ['defence_deployment_plan_2027.pdf', '68.40 MB', 'Defence deployment plan'],
    ['intelligence_agent_roster.csv', '2.30 MB', 'Intelligence service personnel roster'],
    ['president_visitor_logs.csv', '16.80 MB', 'Presidential office visitor records'],
    ['police_watchlist_2026.csv', '29.40 MB', 'National police watchlist'],
    ['tax_database_export.sql.gz', '1.48 GB', 'National tax database export'],
    ['national_id_export.sql.gz', '2.06 GB', 'National identity registry export'],
    ['cabinet_minutes_2026.pdf', '84.20 MB', 'Cabinet meeting minutes, restricted'],
  ],
};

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
  target: { ip: DEFAULT_TARGET_IP, host: DEFAULT_TARGET_HOST },
  loot: null,
  nodes: [],
  mode: null,
  sessions: [],
  cred: null,
  lastScan: null,
  downloaded: [],
  cpu: 23,
  ram: 1.8,
};

const kbd = document.getElementById('kbd');
const touchMode = !!(window.matchMedia && window.matchMedia('(pointer: coarse)').matches);
let mobileBase = '';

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

function isIPv4(s) {
  return /^(25[0-5]|2[0-4]\d|1?\d?\d)(\.(25[0-5]|2[0-4]\d|1?\d?\d)){3}$/.test(s);
}

function hashStr(s) {
  let h = 2166136261;
  for (let i = 0; i < s.length; i++) {
    h ^= s.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return h >>> 0;
}

function mulberry32(seed) {
  let a = seed >>> 0;
  return function () {
    a |= 0;
    a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function autoHost(ip) {
  const h = hashStr(ip);
  const kinds = ['web', 'app', 'api', 'srv', 'db', 'edge', 'core', 'mail', 'gw'];
  const kind = kinds[h % kinds.length];
  const num = 10 + (Math.floor(h / 7) % 90);
  return `nexus-${kind}${num}`;
}

function parseDomain(input) {
  let s = String(input || '').trim().toLowerCase();
  if (!s) return null;
  s = s.replace(/^https?:\/\//, '');
  s = s.split('/')[0].split('?')[0].split('#')[0];
  s = s.replace(/:\d+$/, '');
  if (s.startsWith('www.')) s = s.slice(4);
  if (!/^(?=.{3,253}$)([a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,24}$/.test(s)) return null;
  return s;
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
  if (kbd) {
    kbd.value = '';
    mobileBase = '';
  }
  applyPrompt();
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

async function typeAt(ctx, promptHtml, cmd, human = true) {
  const row = line(promptHtml + '<span class="t"></span><span class="cursor"></span>');
  const tEl = row.querySelector('.t');
  const cur = row.querySelector('.cursor');
  const typeChars = async (text) => {
    for (let i = 0; i < text.length; i++) {
      tEl.textContent += text[i];
      if (text[i] !== ' ') click(0.03, 0.9 + Math.random() * 0.3);
      await ctx.wait(16 + Math.random() * 52 + (text[i] === ' ' ? 30 : 0));
      if (Math.random() < 0.035) await ctx.wait(160 + Math.random() * 240);
      scrollBottom();
    }
  };
  const sp = cmd.indexOf(' ');
  const word = sp === -1 ? cmd : cmd.slice(0, sp);
  if (human && word.length >= 4 && Math.random() < 0.42) {
    const typo = word.slice(0, 2) + word[3] + word[2] + word.slice(4);
    await typeChars(typo);
    await ctx.wait(240 + Math.random() * 320);
    for (let i = 0; i < word.length - 2; i++) {
      tEl.textContent = tEl.textContent.slice(0, -1);
      click(0.05, 1.15);
      await ctx.wait(55 + Math.random() * 65);
    }
    await ctx.wait(120 + Math.random() * 160);
    await typeChars(cmd.slice(2));
  } else {
    await typeChars(cmd);
  }
  cur.remove();
  click(0.06, 0.8);
  scrollBottom();
  await ctx.wait(160 + Math.random() * 160);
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
  let raw = state.buffer;
  let cmd = raw.trim();
  state.buffer = '';
  typedEl.textContent = '';
  hidePrompt();
  if (!cmd) {
    showPrompt();
    return;
  }
  if (cmd === '!!' || /^![^!\s]+$/.test(cmd)) {
    const needle = cmd === '!!' ? '' : cmd.slice(1);
    let hit = null;
    for (let i = state.history.length - 1; i >= 0; i--) {
      if (!needle || state.history[i].startsWith(needle)) {
        hit = state.history[i];
        break;
      }
    }
    if (!hit) {
      line(`zsh: event not found: ${esc(needle)}`);
      showPrompt();
      return;
    }
    line(KALI.first);
    line(KALI.sign + esc(hit));
    runCommand(hit.trim());
    return;
  }
  state.history.push(raw);
  state.histIdx = state.history.length;
  saveSession();
  if (state.mode) {
    state.busy = true;
    const token = ++state.token;
    const ctx = makeCtx(token);
    const spec = promptSpec();
    line(spec.sign + esc(raw));
    (async () => {
      try {
        await handleModeInput(ctx, raw);
      } catch (e) {
        if (!(e instanceof AbortError)) console.error(e);
      } finally {
        if (token === state.token) {
          state.busy = false;
          showPrompt();
          saveSession();
        }
      }
    })();
    return;
  }
  const first = cmd.split(/\s+/)[0];
  if (KNOWN_CMDS.has(first) && raw.length >= 4 && Math.random() < 0.5) {
    state.busy = true;
    const token = ++state.token;
    const ctx = makeCtx(token);
    (async () => {
      try {
        line(KALI.first);
        await typeAt(ctx, KALI.sign, raw, true);
      } catch (e) {
        if (!(e instanceof AbortError)) console.error(e);
        return;
      }
      if (token !== state.token) return;
      state.busy = false;
      runCommand(cmd);
    })();
    return;
  }
  line(KALI.first);
  line(KALI.sign + esc(raw));
  runCommand(cmd);
}

function runCommand(cmd) {
  const pref = cmd.match(/^nullpoint(?:\s+([\s\S]*))?$/);
  if (pref) cmd = (pref[1] || '').trim();
  if (!cmd) {
    printHelp();
    showPrompt();
    return;
  }
  const first = cmd.split(/\s+/)[0];
  const rest = cmd.slice(first.length).trim();
  if (runRealCommand(first, rest)) return;

  switch (first) {
    case 'update':
      line('<y>[*]</y> the web terminal cannot update files on this device');
      line('<d>on PC or Termux run: nullpoint update   (the launcher updates itself every 6 hours)</d>');
      showPrompt();
      return;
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
    case 'target':
      printTarget(rest);
      showPrompt();
      return;
    case 'loot':
      printLoot();
      showPrompt();
      return;
    case 'get':
      getLoot(rest);
      showPrompt();
      return;
    case 'exit':
    case 'logout':
      state.busy = true;
      try { localStorage.removeItem(SESSION_KEY); } catch (e) {}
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
  if (first === 'web' || first === 'site' || first === 'hack') {
    startRun((ctx) => cmdWeb(ctx, rest));
    return;
  }

  if (first === 'install' || first === 'apt' || first === 'apt-get' || first === 'deps' || first === 'pkg') {
    startRun((ctx) => cmdInstall(ctx, rest.replace(/^(install|add)\s+/i, '')));
    return;
  }

  line(`zsh: command not found: ${esc(first)}`);
  showPrompt();
}

function printHelp() {
  line('<d>nullpoint toolkit - operator shortcuts</d>');
  line('  <c>recon</c>              nmap scan with proxy chain and route     <d>(ghostrecon)</d>');
  line('  <c>breach</c>             sqlmap -&gt; hydra -&gt; msfconsole chain');
  line('  <c>web</c> &lt;domain&gt;      fake hack a known site, same day - same result <d>(site, hack)</d>');
  line('  <c>loot</c>               list files from the last website hack');
  line('  <c>get</c> &lt;file&gt;        download a loot file <d>(empty exe, video, gov docs)</d>');
  line('  <c>install</c> [pkg...]  fake apt-get install of real tools <d>(apt, deps)</d>');
  line('  <c>wipe</c>               erase logs and history             <d>(blackout)</d>');
  line('  <c>demo</c>               full operation: recon + breach + wipe');
  line('  <c>target</c> [ip] [host] show or change the target');
  line('  <c>status</c>             operation summary                  <d>(opstat)</d>');
  line('  <c>update</c>             update NULLPOINT on PC or Termux  <d>(nullpoint update)</d>');
  line('  <c>clear</c>              clear the terminal');
  line('  <c>help</c>               this list');
  blank();
  line('<d>real tools (simulated, English output)</d>');
  line('  <c>nmap</c> [opts] &lt;target&gt;       real flags: -sV -sC -p- -p 22,80 -Pn -T4 -oN file -h');
  line('  <c>sqlmap</c> -u &lt;url&gt; [--dbs|--dump]');
  line('  <c>hydra</c> -l &lt;user&gt; -P &lt;list&gt; ssh://&lt;host&gt;');
  line('  <c>msfconsole</c> [-q] [-x &quot;use ...; set ...; exploit&quot;]  <d>(interactive msf6 &gt; and meterpreter &gt;)</d>');
  line('  <c>ssh</c> admin@&lt;target&gt;     shell on the target after access is gained');
  line('  <c>whois</c> | <c>dig</c> | <c>nslookup</c> | <c>curl -I</c> | <c>ping -c 4</c> | <c>traceroute</c> | <c>nc -zv</c> | <c>whatweb</c>');
  line('  <c>arp -a</c> | <c>ip route</c> | <c>ss -tunap</c> | <c>cat /etc/hosts</c> | <c>tail -f /var/log/auth.log</c>');
  line('  <c>history</c> | <c>!!</c> | <c>!prefix</c>   repeat commands, Tab completes names and domains');
  blank();
  line('<d>telegram bot</d>');
  line('  <c>bot token</c> &lt;TOKEN&gt;   save a @BotFather token, then run <c>nullpoint bot run</c> on PC or Termux');
  line('  <c>bot status</c> | <c>bot clear</c> | <c>bot help</c>');
  blank();
  line('<d>keys: Ctrl+C abort  Ctrl+L clear  Tab complete  double-click title bar fullscreen</d>');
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
    line(`target: ${state.target.host} (${state.target.ip})`);
    line(`web:    http://${state.target.ip}/login.php  (POST: user, pass)`);
    line(`ssh:    admin@${state.target.ip}:22`);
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
  line('3: tun0: &lt;POINTOPOINT,MULTICAST,NOARP,UP,LOWER_UP&gt; mtu 1500 qdisc fq_codel state UNKNOWN group default qlen 500');
  line('    link/none');
  line(`    inet ${TUN_IP}/24 scope global tun0`);
  line('       valid_lft forever preferred_lft forever');
  line('4: wg0: &lt;POINTOPOINT,NOARP,UP,LOWER_UP&gt; mtu 1420 qdisc noqueue state UNKNOWN group default qlen 1000');
  line('    link/none');
  line(`    inet ${WG_IP}/32 scope global wg0`);
  line('       valid_lft forever preferred_lft forever');
}

function printHistory() {
  state.history.forEach((h, i) => line(`${String(i + 1).padStart(4, ' ')}  ${esc(h)}`));
}

function printTarget(rest) {
  if (!rest) {
    line(`target: ${state.target.ip}  (${state.target.host})`);
    return;
  }
  const parts = rest.split(/\s+/);
  const ip = parts[0];
  const name = parts[1];
  if (!isIPv4(ip)) {
    line(`<r>[!]</r> invalid IPv4 address: ${esc(ip)}`);
    line('<d>usage: target &lt;ip&gt; [hostname]</d>');
    return;
  }
  const host = name || autoHost(ip);
  if (!/^[a-zA-Z0-9][a-zA-Z0-9.-]{0,62}$/.test(host)) {
    line(`<r>[!]</r> invalid hostname: ${esc(name)}`);
    line('<d>usage: target &lt;ip&gt; [hostname]</d>');
    return;
  }
  state.target.ip = ip;
  state.target.host = host;
  state.pwned = false;
  state.wiped = false;
  state.cred = null;
  state.sessions = [];
  state.lastScan = null;
  state.mode = null;
  saveSession();
  line(`<g>[+]</g> target updated: ${ip}  (${host})`);
  refreshStatus();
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

async function printBanner(ctx, text = 'ACCESS GRANTED') {
  blank();
  const art = document.createElement('div');
  art.className = 'artwrap';
  output.appendChild(art);
  for (const row of bannerLines(text)) {
    const d = document.createElement('div');
    d.className = 'artrow';
    d.textContent = row;
    art.appendChild(d);
    scrollBottom();
    if (row.trim()) click(0.025, 0.6);
    await ctx.wait(62);
  }
  trimOutput();
  blank();
  await ctx.wait(240);
}

async function cmdRecon(ctx) {
  return reconRun(ctx);
}

async function cmdReconLegacy(ctx) {
  const ip = state.target.ip;
  const host = state.target.host;
  const rng = mulberry32(hashStr('recon:' + ip + ':' + dayKey()));
  const lat = (0.028 + rng() * 0.05).toFixed(3);
  const mac = randMac(rng);
  const scanSecs = (31 + rng() * 19).toFixed(2);
  line('<d>[proxychains] config file found: /etc/proxychains4.conf</d>');
  await ctx.wait(140 + Math.random() * 160);
  line('<d>[proxychains] preloading /usr/lib/x86_64-linux-gnu/libproxychains.so.4</d>');
  line('<d>[proxychains] DLL init: proxychains-ng 4.17</d>');
  await ctx.wait(240 + Math.random() * 260);
  line(`<d>[proxychains] Strict chain  ...  127.0.0.1:9050  ...  ${PROXY_CHAIN[0].ip}:443  ...  OK</d>`);
  await ctx.wait(480 + Math.random() * 520);
  line(`<b>[*]</b> egress: tun0 ${TUN_IP}/24  wg0 ${WG_IP}/32  eth0 ${LOCAL_IP}/24`);
  await ctx.wait(160 + Math.random() * 140);
  line(`<b>[*]</b> route: ${TUN_IP} -&gt; ${PROXY_CHAIN.map((h) => `${h.ip} (${h.cc})`).join(' -&gt; ')} -&gt; ${esc(ip)}`);
  await ctx.wait(620 + Math.random() * 700);
  await typeCommand(ctx, `proxychains4 -q nmap -sS -sV -O -p- --min-rate 1500 ${ip}`);
  await ctx.wait(380 + Math.random() * 420);
  line(`Starting Nmap 7.95 ( https://nmap.org ) at ${nowDate()} ${tzName()}`);
  await ctx.wait(500 + Math.random() * 600);
  line('<b>[ * ]</b> 8.31% done; ETC: ' + nowTime() + ' (0:00:24 remaining)');
  await ctx.wait(700 + Math.random() * 900);
  line(`<y>[!]</y> connection to ${esc(ip)}:25 timed out, retrying in 2s ...`);
  await ctx.wait(1650 + Math.random() * 900);
  line('<b>[ * ]</b> 47.62% done; ETC: ' + nowTime() + ' (0:00:13 remaining)');
  await ctx.wait(620 + Math.random() * 800);
  line(`<y>[!]</y> Warning: rate limit detected on ${esc(ip)}:443, throttling to 750 pkt/s`);
  await ctx.wait(540 + Math.random() * 620);
  line('<b>[ * ]</b> 96.15% done; ETC: 0:00:02 (0:00:01 remaining)');
  await ctx.wait(780 + Math.random() * 900);
  line('Completed SYN Stealth Scan at ' + nowTime() + ', ' + scanSecs + 's elapsed (65535 total ports)');
  await ctx.wait(240 + Math.random() * 320);
  line('Initiating Service scan at ' + nowTime());
  await ctx.wait(900 + Math.random() * 800);
  blank();
  line('Nmap scan report for ' + esc(host) + ' (' + esc(ip) + ')');
  line(`Host is up (${lat}s latency).`);
  await ctx.wait(180 + Math.random() * 220);
  line('Not shown: 65528 filtered tcp ports (no-response)');
  line('<w>PORT      STATE SERVICE     VERSION</w>');
  const ports = [
    ['22/tcp', 'open', 'ssh', 'OpenSSH 8.9p1 Ubuntu 3ubuntu0.6 (Ubuntu Linux; protocol 2.0)'],
    ['25/tcp', 'open', 'smtp', 'Postfix smtpd'],
    ['80/tcp', 'open', 'http', 'nginx 1.18.0 (Ubuntu)'],
    ['443/tcp', 'open', 'ssl/http', 'nginx 1.18.0 (Ubuntu)'],
    ['3306/tcp', 'open', 'mysql', 'MySQL 8.0.35'],
    ['8080/tcp', 'open', 'http-proxy', 'Squid 5.7'],
  ];
  for (const p of ports) {
    line(`${pad(p[0], 10)}${pad(p[1], 6)}${pad(p[2], 12)}${p[3]}`);
    click(0.03, 0.9);
    await ctx.wait(180 + Math.random() * 420);
    if (p[0] === '443/tcp') {
      await ctx.wait(420 + Math.random() * 600);
      line(`<y>[!]</y> Warning: ${esc(ip)}:443 returned incomplete header, retrying in 2s`);
      await ctx.wait(1300 + Math.random() * 700);
    }
  }
  await ctx.wait(360 + Math.random() * 480);
  line(`MAC Address: ${mac}`);
  await ctx.wait(220 + Math.random() * 260);
  line('Device type: general purpose');
  line('Running: Linux 4.X|5.X');
  line('OS CPE: cpe:/o:linux:linux_kernel:4 cpe:/o:linux:linux_kernel:5');
  await ctx.wait(160 + Math.random() * 220);
  line('OS details: Linux 4.15 - 5.15');
  line('Network Distance: 5 hops');
  line('Service Info: OS: Linux; CPE: cpe:/o:linux:linux_kernel');
  await ctx.wait(420 + Math.random() * 480);
  line('<y>[!]</y> OSScan results may be unreliable because we could not find at least 1 open and 1 closed port');
  await ctx.wait(320 + Math.random() * 300);
  line('Service detection performed. Please report any incorrect results at https://nmap.org/submit/ .');
  blank();
  await ctx.wait(520 + Math.random() * 700);
  line(`<w>traceroute to ${esc(ip)} (${esc(ip)}), 30 hops max, 60 byte packets</w>`);
  const hops = [
    ` 1  _gateway (10.8.0.1)  0.842 ms  0.791 ms  0.770 ms`,
    ` 2  edge-ams1.m247.net (185.244.25.1) [Amsterdam, NL - AS9009 M247]  12.41 ms  12.38 ms  12.44 ms`,
    ` 3  ${PROXY_CHAIN[1].rdns} (${PROXY_CHAIN[1].ip}) [${PROXY_CHAIN[1].city}, ${PROXY_CHAIN[1].cc} - ${PROXY_CHAIN[1].asn}]  18.27 ms  18.31 ms  18.22 ms`,
    ` 4  ${PROXY_CHAIN[2].rdns} (${PROXY_CHAIN[2].ip}) [${PROXY_CHAIN[2].city}, ${PROXY_CHAIN[2].cc} - ${PROXY_CHAIN[2].asn}]  24.86 ms  24.71 ms  24.90 ms`,
    ` 5  ${PROXY_CHAIN[3].rdns} (${PROXY_CHAIN[3].ip}) [${PROXY_CHAIN[3].city}, ${PROXY_CHAIN[3].cc} - ${PROXY_CHAIN[3].asn}]  27.42 ms  27.38 ms  27.51 ms`,
    ' 6  * * *',
    ` 7  ${esc(host)} (${esc(ip)})  41.22 ms  41.08 ms  40.97 ms`,
  ];
  for (const h of hops) {
    line('<d>' + esc(h) + '</d>');
    await ctx.wait(130 + Math.random() * 320);
  }
  await ctx.wait(480 + Math.random() * 620);
  line(`Nmap done: 1 IP address (1 host up) scanned in ${scanSecs} seconds`);
  addNode(host, ip, '22 80 443 3306', 'target');
  blank();
  await ctx.wait(380 + Math.random() * 300);
}

async function cmdInstall(ctx, raw) {
  const wanted = raw.split(/\s+/).map((s) => s.trim().toLowerCase()).filter((s) => s && !s.startsWith('-'));
  const pkgs = [];
  const missing = [];
  const list = wanted.length ? wanted : APT_DEFAULT;
  for (const name of list) {
    const clean = name.replace(/^apt(-get)?$/, '');
    if (!clean) continue;
    if (APT_PKGS[clean]) {
      if (!pkgs.includes(clean)) pkgs.push(clean);
    } else {
      missing.push(clean);
    }
  }
  await typeCommand(ctx, `sudo apt-get install -y ${list.join(' ')}`);
  line('Reading package lists... Done');
  await ctx.wait(220 + Math.random() * 260);
  line('Building dependency tree... Done');
  line('Reading state information... Done');
  await ctx.wait(180 + Math.random() * 220);
  if (missing.length) {
    for (const name of missing) {
      line(`<r>E: Unable to locate package ${esc(name)}</r>`);
      const near = closestPkg(name);
      if (near) line(`<d>[!] did you mean: ${esc(near)} ?</d>`);
      await ctx.wait(120 + Math.random() * 120);
    }
    if (!pkgs.length) return;
  }
  line(`The following NEW packages will be installed:`);
  line('  ' + pkgs.join(' '));
  const totalKb = pkgs.reduce((sum, p) => sum + (parseFloat(APT_PKGS[p][1].replace(/,/g, '')) * (APT_PKGS[p][1].includes(' MB') ? 1024 : 1)), 0);
  const totalStr = totalKb > 1024 ? `${(totalKb / 1024).toFixed(1)} MB` : `${Math.round(totalKb)} kB`;
  line(`0 upgraded, ${pkgs.length} newly installed, 0 to remove and 412 not upgraded.`);
  line(`Need to get ${totalStr} of archives.`);
  line(`After this operation, ${(totalKb / 1024 * 3.1).toFixed(0)} MB of additional disk space will be used.`);
  await ctx.wait(420 + Math.random() * 420);
  let n = 0;
  for (const p of pkgs) {
    n += 1;
    const [ver, size] = APT_PKGS[p];
    line(`Get:${n} http://kali.download/kali kali-rolling/main amd64 ${esc(p)} amd64 ${esc(ver)} [${esc(size)}]`);
    await ctx.wait(140 + Math.random() * 300);
    if (p === 'metasploit-framework') {
      line(`<y>[!]</y> Warning: ${esc(p)} is large, download may stall at 98%`);
      await ctx.wait(520 + Math.random() * 400);
    }
  }
  line(`Fetched ${totalStr} in ${Math.max(4, Math.round(pkgs.length * 1.7))}s (${(totalKb / 1024 / Math.max(4, pkgs.length * 1.7)).toFixed(1)} MB/s)`);
  await ctx.wait(360 + Math.random() * 320);
  line('Reading changelogs... Done');
  line('(Reading database ... 393412 files and directories currently installed.)');
  await ctx.wait(360 + Math.random() * 380);
  for (const p of pkgs) {
    const ver = APT_PKGS[p][0];
    line(`Selecting previously unselected package ${esc(p)}.`);
    await ctx.wait(90 + Math.random() * 120);
    line(`Preparing to unpack .../${esc(p)}_${esc(ver)}_amd64.deb ...`);
    await ctx.wait(90 + Math.random() * 140);
    line(`Unpacking ${esc(p)} (${esc(ver)}) ...`);
    await ctx.wait(180 + Math.random() * 260);
    line(`Setting up ${esc(p)} (${esc(ver)}) ...`);
    await ctx.wait(160 + Math.random() * 260);
    if (p === 'nmap') {
      line('<d>update-alternatives: using /usr/bin/ncat to provide /usr/bin/nc (nc) in auto mode</d>');
    }
    if (p === 'metasploit-framework') {
      line('<d>update-alternatives: using /usr/bin/msfconsole to provide /usr/bin/msfconsole (msfconsole) in auto mode</d>');
    }
  }
  line('Processing triggers for man-db (2.12.0-1) ...');
  await ctx.wait(260 + Math.random() * 280);
  line('Processing triggers for kali-menu (2026.3.1) ...');
  await ctx.wait(220 + Math.random() * 240);
  line(`<g>[+]</g> installed: ${pkgs.join(', ')}`);
  line('<d>note: this is a simulation, no packages were installed</d>');
  cue('ok');
  blank();
}

async function cmdBreach(ctx) {
  const ip = state.target.ip;
  const host = state.target.host;
  const rng = mulberry32(hashStr('breach:' + ip + ':' + dayKey()));
  const b1 = bcryptHash(rng);
  const b2 = bcryptHash(rng);
  const a1 = argonHash(rng);
  const sessionTok = randChars(rng, '0123456789abcdef', 64);
  const sessionTok2 = randChars(rng, '0123456789abcdef', 64);
  const sessPort = intRng(rng, 48000, 58000);
  const tzMin = -new Date().getTimezoneOffset();
  const tzSign = tzMin >= 0 ? '+' : '-';
  const tzStr = `${tzSign}${pad2(Math.floor(Math.abs(tzMin) / 60))}${pad2(Math.abs(tzMin) % 60)}`;

  const asciiTable = (headers, rows) => {
    const widths = headers.map((h, i) => Math.max(h.length, ...rows.map((r) => String(r[i]).length)));
    const sep = '+' + widths.map((w) => '-'.repeat(w + 2)).join('+') + '+';
    const fmt = (r) => '| ' + r.map((c, i) => String(c).padEnd(widths[i])).join(' | ') + ' |';
    return [sep, fmt(headers), sep, ...rows.map(fmt), sep];
  };

  await typeCommand(ctx, `proxychains4 -q sqlmap -u "http://${ip}/login.php" --data "user=admin&pass=test" --dbs --batch --level=3 --risk=2`);
  blank();
  line('<c>        ___</c>');
  line('<c>       __H__</c>');
  line('<c> ___ ___[)]_____ ___ ___  {1.9.2#stable}</c>');
  line("<c>|_ -| . [,]     | .'| . |</c>");
  line('<c>|___|_  ["]_|_|_|__,|  _|</c>');
  line('<c>      |_|V...       |_|   https://sqlmap.org</c>');
  await ctx.wait(260 + Math.random() * 300);
  line('<d>[!] legal disclaimer: Usage of sqlmap for attacking targets without prior mutual consent is illegal.</d>');
  await ctx.wait(240 + Math.random() * 260);
  line(`<g>[*]</g> starting @ ${nowTime()} /${dateSlash()}/`);
  await ctx.wait(380 + Math.random() * 420);

  const slog = async (level, text, ms = 150) => {
    const tag = level === 'INFO' ? '<g>INFO</g>' : level === 'WARNING' ? '<y>WARNING</y>' : '<r>CRITICAL</r>';
    line(`[${nowTimeMs()}] [${tag}] ${esc(text)}`);
    await ctx.wait(ms + Math.random() * 190);
  };

  await slog('INFO', 'testing connection to the target URL');
  await slog('INFO', "testing if POST parameter 'user' is dynamic");
  await slog('WARNING', "POST parameter 'user' does not appear to be dynamic", 220);
  line('<y>[!]</y> connection timed out, retrying in 2s ...');
  await ctx.wait(1700 + Math.random() * 600);
  await slog('INFO', "POST parameter 'user' appears to be 'MySQL >= 5.0.12 AND time-based blind' injectable", 300);
  await slog('INFO', "testing if POST parameter 'pass' is dynamic");
  await slog('INFO', "POST parameter 'pass' appears to be 'MySQL >= 5.0.12 AND time-based blind' injectable", 280);
  await slog('INFO', 'checking if the injection point on POST parameter is a false positive');
  line('<y>[!]</y> Warning: rate limit detected by WAF (HTTP 429), backing off 2s');
  await ctx.wait(1500 + Math.random() * 500);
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
  await ctx.wait(360 + Math.random() * 380);
  await slog('INFO', 'the back-end DBMS is MySQL', 170);
  line('web server operating system: Linux Ubuntu 22.04 (jammy)');
  line('web application technology: nginx 1.18.0, PHP 8.1.2');
  line('back-end DBMS: MySQL >= 8.0.35');
  await ctx.wait(240 + Math.random() * 280);
  await slog('INFO', 'fetching database names', 300);
  line('available databases [5]:');
  for (const db of ['information_schema', 'mysql', 'performance_schema', 'sys']) line(`<g>[*]</g> ${db}`);
  line('<g>[*]</g> <w>nexus_prod</w>');
  await ctx.wait(420 + Math.random() * 420);
  await slog('INFO', "fetching tables for database 'nexus_prod'", 260);
  line('Database: nexus_prod');
  line('[7 tables]');
  line('+------------------+');
  line('| api_tokens       |');
  line('| orders           |');
  line('| payments         |');
  line('| sessions         |');
  line('| users            |');
  line('| audit_log        |');
  line('| schema_migrations|');
  line('+------------------+');
  await ctx.wait(420 + Math.random() * 420);
  await slog('INFO', "fetching columns for table 'users' in database 'nexus_prod'", 260);
  line('Database: nexus_prod');
  line('Table: users');
  line('[3 entries]');
  for (const row of asciiTable(['id', 'username', 'password_hash', 'role'], [
    [1, 'admin', b1, 'administrator'],
    [7, 'deploy', a1, 'operator'],
    [12, 'backup', b2, 'service'],
  ])) {
    line(esc(row));
    await ctx.wait(70 + Math.random() * 90);
  }
  await ctx.wait(480 + Math.random() * 460);
  await slog('INFO', "fetching columns for table 'sessions' in database 'nexus_prod'", 240);
  line('Database: nexus_prod');
  line('Table: sessions');
  line('[2 entries]');
  for (const row of asciiTable(['id', 'user_id', 'session_token', 'ip_addr', 'expires_at'], [
    [4181, 1, sessionTok, '10.10.14.88', '2027-01-07 09:14:22'],
    [4196, 7, sessionTok2, '10.10.14.31', '2027-01-07 11:02:47'],
  ])) {
    line(esc(row));
    await ctx.wait(70 + Math.random() * 90);
  }
  await ctx.wait(460 + Math.random() * 420);
  await slog('INFO', "fetching columns for table 'orders' in database 'nexus_prod'", 240);
  line('Database: nexus_prod');
  line('Table: orders');
  line('[4 entries]');
  for (const row of asciiTable(['order_id', 'user_id', 'item', 'total_usd', 'status', 'created_at'], [
    ['ORD-88214', 1, 'Nexus Pro Annual', '1188.00', 'paid', '2026-12-19 14:22:08'],
    ['ORD-88219', 7, 'Nexus API Tier 3', '540.00', 'paid', '2026-12-20 08:41:55'],
    ['ORD-88226', 12, 'Nexus Backup Addon', '96.00', 'pending', '2026-12-22 17:03:19'],
    ['ORD-88231', 1, 'Nexus Pro Monthly', '99.00', 'refunded', '2026-12-23 21:16:40'],
  ])) {
    line(esc(row));
    await ctx.wait(70 + Math.random() * 90);
  }
  await ctx.wait(520 + Math.random() * 480);
  await slog('WARNING', 'unable to flush output buffer, retrying in 2s', 1800);
  await slog('INFO', `fetched data logged to text files under '/root/.local/share/sqlmap/output/${ip}'`, 260);
  blank();
  line(`<g>[*]</g> ending @ ${nowTime()} /${dateSlash()}/`);
  blank();
  await ctx.wait(680 + Math.random() * 520);

  await typeCommand(ctx, `hydra -V -l admin -P /usr/share/wordlists/rockyou.txt -t 4 -o /root/.hydra/ssh.log ssh://${ip}`);
  line('<c>Hydra v9.5 (c) 2023 by van Hauser/THC &amp; David Maciejak - Please do not use in military or secret service organizations, or for illegal purposes (this is non-binding, these *** ignore laws and ethics anyway).</c>');
  line('');
  await ctx.wait(260 + Math.random() * 320);
  line(`Hydra (https://github.com/vanhauser-thc/thc-hydra) starting at ${nowDate().replace(' ', ' ')}:${nowTime().slice(6)}`);
  line('<y>[WARNING] Restorefile (you have 10 seconds to abort... (use option -I to skip waiting)) from a previous session found, to prevent overwriting, ./hydra.restore</y>');
  await ctx.wait(1300 + Math.random() * 700);
  line(`[DATA] max 4 tasks per 1 server, overall 4 tasks, 14344399 login tries (l:1/p:14344399), ~3586100 tries per task`);
  line(`[DATA] attacking ssh://${ip}:22/`);
  await ctx.wait(520 + Math.random() * 480);
  const attempts = ['123456', 'password', 'admin123', 'qwerty', 'letmein', 'nexus2025', 'Welcome1', 'admin@123'];
  let n = 0;
  for (const pw of attempts) {
    n += intRng(rng, 8, 42);
    line(`<d>[ATTEMPT] target ${esc(ip)} - login: "admin" - pass: "${esc(pw)}" - ${n} of 14344399</d>`);
    await ctx.wait(160 + Math.random() * 260);
    if (pw === 'qwerty') {
      line('<y>[STATUS] 124.00 tries/min, 124 tries in 00:01h, 14344275 to do in 1927:08h, 4 active</y>');
      await ctx.wait(620 + Math.random() * 520);
    }
    if (pw === 'letmein') {
      line(`<r>[ERROR] could not connect to ${esc(ip)}:22 - Connection refused, retrying in 2s</r>`);
      await ctx.wait(1700 + Math.random() * 600);
    }
  }
  line('<y>[STATUS] 612.00 tries/min, 612 tries in 00:02h, 14343787 to do in 390:37h, 4 active</y>');
  await ctx.wait(820 + Math.random() * 720);
  line(`<g>[22][ssh]</g> host: ${esc(ip)}   login: <w>admin</w>   password: <w>N3xus@2026!</w>`);
  await ctx.wait(620 + Math.random() * 520);
  line('<g>1 of 1 target successfully completed, 1 valid password found</g>');
  line(`Hydra (https://github.com/vanhauser-thc/thc-hydra) finished at ${nowDate()}`);
  line(`[INFO] session log saved to /root/.hydra/ssh.log`);
  blank();
  await ctx.wait(720 + Math.random() * 560);

  await typeCommand(ctx, 'msfconsole -q');
  line('<c>       =[ metasploit v6.4.57-dev                          ]</c>');
  line('<c>+ -- --=[ 2503 exploits - 1289 auxiliary - 432 post       ]</c>');
  line('<c>+ -- --=[ 1461 payloads - 47 encoders - 11 nops           ]</c>');
  line('<c>+ -- --=[ 9 evasion                                       ]</c>');
  blank();
  await ctx.wait(520 + Math.random() * 480);
  const msf = '<c>msf6 &gt;</c> ';
  const sf = '<c>msf6 exploit(linux/http/nexus_upload_rce) &gt;</c> ';
  line(`${msf}use exploit/linux/http/nexus_upload_rce`);
  await ctx.wait(320 + Math.random() * 260);
  line('<b>[*]</b> No payload configured, defaulting to cmd/unix/python/meterpreter/reverse_tcp');
  await ctx.wait(220 + Math.random() * 240);
  line(`${sf}set RHOSTS ${esc(ip)}`);
  line(`RHOSTS =&gt; ${esc(ip)}`);
  await ctx.wait(180 + Math.random() * 180);
  line(`${sf}set RPORT 8080`);
  line('RPORT =&gt; 8080');
  await ctx.wait(180 + Math.random() * 180);
  line(`${sf}set LHOST ${TUN_IP}`);
  line(`LHOST =&gt; ${TUN_IP}`);
  await ctx.wait(180 + Math.random() * 180);
  line(`${sf}set LPORT 4444`);
  line('LPORT =&gt; 4444');
  await ctx.wait(240 + Math.random() * 220);
  line(`${sf}check`);
  blank();
  await ctx.wait(780 + Math.random() * 680);
  line(`<b>[*]</b> ${esc(ip)}:8080 - checking target ...`);
  await ctx.wait(920 + Math.random() * 820);
  line('<g>[+]</g> The target appears to be vulnerable. Nexus Upload 4.2.1 detected.');
  await ctx.wait(460 + Math.random() * 420);
  line(`${sf}exploit`);
  await ctx.wait(280 + Math.random() * 220);
  line('<y>[!]</y> Warning: LHOST is a VPN address (tun0), handler will bind on 10.8.0.14');
  await ctx.wait(340 + Math.random() * 260);
  line(`<b>[*]</b> Started reverse TCP handler on ${TUN_IP}:4444`);
  await ctx.wait(420 + Math.random() * 320);
  line('<b>[*]</b> Running automatic check ("set AutoCheck false" to disable)');
  await ctx.wait(480 + Math.random() * 420);
  line('<g>[+]</g> The target is vulnerable.');
  line('<b>[*]</b> Uploading payload to /uploads/tmp_8f3a2c.jsp ...');
  await ctx.wait(680 + Math.random() * 520);
  line(`<y>[!]</y> connection timed out on ${esc(ip)}:8080, retrying in 2s ...`);
  await ctx.wait(1700 + Math.random() * 700);
  line('<b>[*]</b> Triggering payload...');
  await ctx.wait(540 + Math.random() * 440);
  line(`<b>[*]</b> Sending stage (24772 bytes) to ${esc(ip)}`);
  await ctx.wait(820 + Math.random() * 540);
  line(`<b>[*]</b> Meterpreter session 1 opened (${TUN_IP}:4444 -&gt; ${esc(ip)}:${sessPort}) at ${nowDate()}:${nowTime().slice(6)} ${tzStr}`);
  state.pwned = true;
  addNode(ip, ip, `${host} shell`, 'owned');
  blank();
  await ctx.wait(420 + Math.random() * 320);

  const MP = '<span class="ps">meterpreter &gt;</span> ';
  await typeAt(ctx, MP, 'getuid');
  line('Server username: www-data');
  await ctx.wait(320 + Math.random() * 260);
  await typeAt(ctx, MP, 'getsystem');
  line('...got system via technique 1 (Named Pipe Impersonation (In Memory/Admin)).');
  await ctx.wait(360 + Math.random() * 280);
  await typeAt(ctx, MP, 'getuid');
  line('Server username: root');
  await ctx.wait(280 + Math.random() * 220);
  await typeAt(ctx, MP, 'sysinfo');
  line(`Computer        : ${esc(host)}`);
  line('OS              : Ubuntu 22.04 (Linux 5.15.0-91-generic)');
  line('Architecture    : x64');
  line('Language        : en_US');
  line('Domain          : WORKGROUP');
  line('Logged On Users : 3');
  line('Meterpreter     : python/linux');
  await ctx.wait(360 + Math.random() * 300);
  await typeAt(ctx, MP, 'hashdump');
  line('admin:$6$tK9xQ2mR$Yb8xQ2vN5cJ7wK1pD4sA6fG9hM3zC0eR7uT2iO5pL8kF1nX:1000:1000:admin:/home/admin:/bin/bash');
  line('deploy:$6$pW4mR7vT$9cK2xL5nQ8wJ3fH6dA1sG4zB7vC0eM9uR2tY5iP8oN1kD:1001:1001:deploy:/home/deploy:/bin/bash');
  line('backup:$6$zL2cV8nB$3fH6dA1sG4zB7vC0eM9uR2tY5iP8oN1kD4wJ7fH6dA1sG:1002:1002:backup:/home/backup:/usr/sbin/nologin');
  await ctx.wait(520 + Math.random() * 420);
  await typeAt(ctx, MP, 'download /srv/backup/nexus_prod_2026.sql.gz /root/loot/');
  line(`<b>[*]</b> Downloading: /srv/backup/nexus_prod_2026.sql.gz -&gt; /root/loot/nexus_prod_2026.sql.gz`);
  const dlRow = line('');
  const t0 = performance.now();
  let lastTick = 0;
  for (;;) {
    const el = performance.now() - t0;
    let p;
    if (el < 2600) p = (el / 2600) * 0.98;
    else if (el < 4300) p = 0.98 + Math.sin(el / 70) * 0.0012;
    else p = Math.min(1, 0.98 + ((el - 4300) / 500) * 0.02);
    const rate = LOOT_MIB * p / Math.max(0.25, el / 1000);
    const eta = Math.max(0, Math.ceil((4500 - el) / 1000));
    dlRow.innerHTML = `<b>[*]</b> Downloaded ${(LOOT_MIB * p).toFixed(2)} MiB of 1.20 GiB (${(p * 100).toFixed(1)}%)  ${rate.toFixed(1)} MB/s  eta 0:0${Math.min(9, eta)}${el >= 2600 && el < 4300 ? '  <d>retrying chunk 19482...</d>' : ''}`;
    scrollBottom();
    if (performance.now() - lastTick > 160) {
      click(0.02, 0.65);
      lastTick = performance.now();
    }
    if (p >= 1) break;
    await ctx.wait(50 + Math.random() * 45);
  }
  await ctx.wait(200);
  line('<g>[+]</g> download   : /srv/backup/nexus_prod_2026.sql.gz -&gt; /root/loot/nexus_prod_2026.sql.gz');
  blank();
  await ctx.wait(360 + Math.random() * 300);

  await typeAt(ctx, MP, 'shell');
  line('Process 48213 created.');
  line('Channel 1 created.');
  await ctx.wait(520 + Math.random() * 360);
  await printBanner(ctx);
  line(`<g>[+]</g> root shell established on ${esc(host)} (${esc(ip)})`);
  line('<g>[+]</g> 1.20 GiB exfiltrated to /root/loot/nexus_prod_2026.sql.gz');
  blank();
  await ctx.wait(680 + Math.random() * 420);

  const SH = `<span class="gp">root@${esc(host)}</span>:<span class="gp2">~</span><span class="ps">#</span> `;
  await typeAt(ctx, SH, 'id');
  line('uid=0(root) gid=0(root) groups=0(root)');
  await ctx.wait(380 + Math.random() * 300);
  await typeAt(ctx, SH, 'exit');
  await ctx.wait(240 + Math.random() * 200);
  await typeAt(ctx, MP, 'exit');
  line('<b>[*]</b> Shutting down session 1 ...');
  await ctx.wait(380 + Math.random() * 260);
  line(`<b>[*]</b> ${esc(ip)} - Meterpreter session 1 closed.  Reason: User exit`);
  await ctx.wait(300 + Math.random() * 240);
  line(`${sf}exit`);
  await ctx.wait(320 + Math.random() * 260);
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
  line(`<g>[+]</g> /root/loot                     removed${state.loot ? ` (${state.loot.items.length} files)` : ' (1.20 GiB)'}`);
  state.loot = null;
  await ctx.wait(200);
  line('<y>[!]</y> journald rotated /var/log/syslog during overwrite, retrying in 2s ...');
  await ctx.wait(1500 + Math.random() * 500);
  line('<g>[+]</g> shell history                  cleared');
  await ctx.wait(220);
  line(`<w>[blackout]</w> 13 artifacts erased, 74.9 MB overwritten, 0 errors, ${nowTime()}`);
  state.wiped = true;
  state.history.length = 0;
  saveSession();
  blank();
  await ctx.wait(350);
}

async function cmdDemo(ctx) {
  await cmdRecon(ctx);
  await ctx.wait(2400 + Math.random() * 1400);
  await cmdBreach(ctx);
  await ctx.wait(2000 + Math.random() * 1200);
  await cmdWipe(ctx);
}

function lookupSite(domain) {
  const parts = domain.split('.');
  for (let i = 0; i < parts.length - 1; i++) {
    const name = parts.slice(i).join('.');
    const key = ALIASES[name] || name;
    if (SITE_CATALOG[key]) return SITE_CATALOG[key];
  }
  let known = null;
  for (let i = 0; i < parts.length - 1; i++) {
    const name = parts.slice(i).join('.');
    if (GOV_BRANDS[name]) {
      known = GOV_BRANDS[name];
      break;
    }
  }
  if (known) {
    const region = known[2] || 'us';
    return { cat: 'gov', brand: known[0], title: known[1], files: GOV_FILES[region] || GOV_FILES.default };
  }
  let zoneRegion = null;
  for (const [zone, region] of GOV_ZONES) {
    if (domain.endsWith(zone)) {
      zoneRegion = region;
      break;
    }
  }
  if (zoneRegion) {
    const label = parts[0];
    const brand = label.charAt(0).toUpperCase() + label.slice(1);
    const title = `${brand} | Official Government Portal`;
    return { cat: 'gov', brand, title, files: GOV_FILES[zoneRegion] || GOV_FILES.default };
  }
  return null;
}

function govBody(name, subject, org) {
  return [
    'TOP SECRET // NOFORN',
    `${org} // GOVERNMENT ARCHIVE`,
    '',
    `DOCUMENT: ${name}`,
    `SUBJECT: ${subject}`,
    'CLASSIFICATION: TOP SECRET',
    'PAGES: 1 OF 1 (214 pages withheld)',
    '',
    '1. All operations described in this file remain classified',
    '   under national security classification rules.',
    '2. Fiscal year 2027 budget allocation: $47,300,000,000.',
    '3. Personnel listed in Appendix A have been reassigned.',
    '4. Annex 18 is not subject to any public records request.',
    '5. [REDACTED]',
    '6. [REDACTED]',
    '',
    'Unauthorized disclosure is punishable by up to 10 years.',
    '',
  ].join('\n');
}

function downloadFile(name, content, mime) {
  const blob = new Blob([content], { type: mime });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = name;
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 4000);
  return blob.size;
}

function printLoot() {
  const loot = state.loot;
  if (!loot) {
    line('<d>[i] no loot yet - hack a site first: web rockstargames.com</d>');
    return;
  }
  line(`<g>[+]</g> loot from ${esc(loot.domain)} (${loot.items.length} files):`);
  for (const it of loot.items) {
    line(`      <a href="#" class="lootlink" data-loot="${esc(it.name)}">${esc(it.name)}</a>  <d>${esc(it.size)}</d>`);
  }
  line(`<d>download: get &lt;file&gt;   (example: get ${esc(loot.items[0].name)})</d>`);
}

function getLoot(raw) {
  const loot = state.loot;
  const name = raw.trim();
  if (!loot) {
    line('<y>[!]</y> no loot yet. hack a site first: web rockstargames.com');
    return;
  }
  if (!name) {
    line('<d>usage: get &lt;file&gt;   (loot lists files)</d>');
    return;
  }
  const low = name.toLowerCase();
  const item = loot.items.find((it) => it.name.toLowerCase() === low || it.name.toLowerCase() === low.replace(/^.*\//, ''));
  if (!item) {
    line(`get: ${esc(name)}: no such file in loot`);
    line('<d>type "loot" to list files</d>');
    return;
  }
  if (loot.kind === 'movie') {
    line(`<b>[*]</b> launching media player: ${esc(item.name)} ...`);
    window.open(RICKROLL, '_blank', 'noopener');
    line(`<d>if nothing opened: <a class="lootlink" href="${RICKROLL}" target="_blank" rel="noopener">play ${esc(item.name)}</a></d>`);
    return;
  }
  const isGov = loot.kind === 'gov';
  const bytes = downloadFile(item.name, isGov ? item.body : '', isGov ? 'text/plain' : 'application/octet-stream');
  line(`<g>[+]</g> saved: ${esc(item.name)} (${isGov ? bytes + ' bytes' : '0 bytes'})`);
}

async function cmdWeb(ctx, rawSite) {
  const domain = parseDomain(rawSite);
  if (!domain) {
    line('<y>[!]</y> invalid domain');
    line('<d>usage: web &lt;domain&gt;   example: web example.com</d>');
    return;
  }
  line(`<w>[web]</w> analyzing ${domain} ...`);
  await ctx.wait(280 + Math.random() * 240);
  line(`<b>[${nowTimeMs()}]</b> resolving host ...`);
  await ctx.wait(420 + Math.random() * 360);
  const site = lookupSite(domain);
  if (!site) {
    line(`curl: (6) Could not resolve host: ${esc(domain)}`);
    await ctx.wait(200);
    line('<r>[!]</r> host not found');
    line('<d>known hosts: rockstargames.com, warnerbros.com, whitehouse.gov, example.com</d>');
    blank();
    return;
  }
  const rng = mulberry32(hashStr(domain));
  const srng = mulberry32(hashStr('scan:' + domain + ':' + dayKey()));
  const int = (a, b) => a + Math.floor(rng() * (b - a + 1));
  const pick = (arr) => arr[Math.floor(rng() * arr.length)];
  const brandRaw = domain.split('.')[0].replace(/[-_]+/g, ' ').trim();
  const slug = brandRaw.replace(/[^a-z0-9]/g, '') || 'site';
  const brand = site.brand;
  const ip = `${pick([104, 172, 45, 91, 185, 138, 151, 193, 213, 77])}.${int(8, 250)}.${int(1, 254)}.${int(2, 253)}`;
  const ipv6 = `2606:4700:${int(1000, 4999).toString(16)}::${int(4096, 65535).toString(16)}:${int(4096, 65535).toString(16)}`;
  const ns1 = pick(['ns1.cloud-dns.net', 'dns1.registrar-servers.com', 'ns1.digitalocean.com', 'ns1.hostinger.com', 'ns1.reg.ru']);
  const ns2 = ns1.replace(/^(ns1|dns1)/, (m) => m.replace('1', '2'));
  const registrar = site.cat === 'gov' ? 'Cybersecurity and Infrastructure Security Agency' : pick(['NameCheap, Inc.', 'Cloudflare, Inc.', 'GoDaddy.com, LLC', 'REG.RU LLC', 'Hostinger operations, UAB', 'Tucows Domains Inc.']);
  const year = site.cat === 'gov' ? int(1988, 2004) : int(2013, 2023);
  const month = pad2(int(1, 12));
  const day = pad2(int(1, 28));
  const expYear = new Date().getFullYear() + int(1, 4);
  const serverPool = site.cat === 'gov' ? ['nginx/1.24.0', 'Apache/2.4.58 (Ubuntu)', 'nginx/1.26.1', 'Apache/2.4.52 (Ubuntu)'] : ['nginx/1.24.0', 'nginx/1.26.1', 'Apache/2.4.58 (Ubuntu)', 'openresty/1.25.3.1', 'Apache/2.4.52 (Ubuntu)', 'nginx/1.22.1'];
  const poweredPool = site.cat === 'gov' ? ['Drupal 10', 'ASP.NET', 'Java/17', 'PHP/8.2.13'] : site.cat === 'games' ? ['PHP/8.2.13', 'Next.js', 'Node.js/20.11', 'Ruby 3.3'] : site.cat === 'movies' ? ['PHP/8.1.27', 'Ruby on Rails 7.1', 'Node.js/20.11', 'Django/4.2.9'] : ['PHP/8.2.13', 'PHP/8.1.27', 'PHP/8.3.2', 'Express', 'Django/4.2.9', 'ASP.NET'];
  const server = pick(serverPool);
  const powered = pick(poweredPool);
  const jq = pick(['3.6.4', '3.7.1', '1.12.4', '2.2.4']);
  const title = site.title;

  line(`    A      ${ip}`);
  await ctx.wait(110 + Math.random() * 140);
  line(`    AAAA   ${ipv6}`);
  line(`    NS     ${ns1}, ${ns2}`);
  line(`    MX     mail.${domain} (10)`);
  line(`    TXT    "v=spf1 include:_spf.${domain} ~all"`);
  line(`    TXT    "v=DMARC1; p=quarantine; rua=mailto:dmarc@${domain}"`);
  await ctx.wait(280 + Math.random() * 320);
  line(`<b>[${nowTimeMs()}]</b> whois: registrar ${registrar} | created ${year}-${month}-${day} | expires ${expYear}-${month}-${day}`);
  await ctx.wait(320 + Math.random() * 280);
  await typeCommand(ctx, `curl -sS -D - -o /dev/null --max-time 10 https://${domain}/`);
  line('    HTTP/2 200 OK');
  line(`    server: ${server}`);
  line(`    x-powered-by: ${powered}`);
  line(`    title: ${title}`);
  line(`    set-cookie: PHPSESSID=${slug.slice(0, 8)}${randChars(mulberry32(hashStr('sid:' + domain + dayKey())), '0123456789abcdef', 24)}; path=/; secure; HttpOnly`);
  line('    strict-transport-security: max-age=31536000; includeSubDomains');
  line('    x-frame-options: SAMEORIGIN');
  line(`<b>[${nowTimeMs()}]</b> tls: subject=CN = *.${domain} | issuer=C = US, O = Let's Encrypt, CN = R11 | notBefore=${expYear - 1}-${month}-${day} 00:00:00 UTC | notAfter=${expYear}-${month}-${day} 23:59:59 UTC | TLSv1.3 TLS_AES_256_GCM_SHA384`);
  await ctx.wait(260 + Math.random() * 260);
  line(`<b>[${nowTimeMs()}]</b> crawling: robots.txt (200), sitemap.xml (200), /login (200), /admin (302), /.git/config (403)`);
  await ctx.wait(280 + Math.random() * 300);
  line(`<b>[${nowTimeMs()}]</b> fingerprint: ${server} | ${powered} | MySQL | jQuery ${jq}`);
  await ctx.wait(420 + Math.random() * 380);
  blank();
  await typeCommand(ctx, `nuclei -u https://${domain} -severity critical,high,medium -stats -silent`);
  line(`<b>[${nowTimeMs()}]</b> vulnerability scan: 148 checks (sqli, xss, lfi, ssrf, upload, auth, headers)`);
  const scanRow = line('');
  const paths = ['/', '/login', '/search', '/profile', '/api/v1/users', '/upload', '/admin', '/download', '/api/fetch', '/backup/'];
  const scanStart = performance.now();
  for (;;) {
    const el = performance.now() - scanStart;
    let p;
    if (el < 2500) p = (el / 2500) * 0.98;
    else if (el < 3800) p = 0.98 + Math.sin(el / 75) * 0.0012;
    else p = Math.min(1, 0.98 + ((el - 3800) / 320) * 0.02);
    const shown = Math.min(98, Math.floor(p * 100));
    const filled = Math.round(p * 20);
    const bar = '█'.repeat(filled) + '░'.repeat(20 - filled);
    const curPath = paths[Math.min(paths.length - 1, Math.floor(p * paths.length))];
    scanRow.innerHTML = `<b>[${nowTimeMs()}] [scan]</b> ${bar} ${String(p >= 1 ? 100 : shown).padStart(3, ' ')}%  ${curPath}${el >= 2500 && el < 3800 ? ' <d>rate limit, waiting...</d>' : ''}`;
    scrollBottom();
    if (p >= 1) break;
    await ctx.wait(70 + Math.random() * 55);
  }
  await ctx.wait(420 + Math.random() * 380);
  const noiseRoll = srng();
  if (noiseRoll < 0.5) {
    line(`<y>[!]</y> connection timed out on ${esc(domain)}/api/v1/users, retrying in 2s ...`);
    await ctx.wait(1700 + Math.random() * 700);
  }
  line(`<y>[!]</y> Warning: rate limit detected (HTTP 429), throttling to 8 req/s`);
  await ctx.wait(700 + Math.random() * 500);
  line(`<d>[${nowTimeMs()}] [INFO] checked CVE-2021-44228 (Log4Shell) JNDI probe: no callback</d>`);
  line(`<d>[${nowTimeMs()}] [INFO] checked CVE-2023-44487 (HTTP/2 rapid reset): not vulnerable</d>`);
  await ctx.wait(360 + Math.random() * 320);

  const found = srng() < 0.72;
  const sInt = (a, b) => a + Math.floor(srng() * (b - a + 1));
  const sPick = (arr) => arr[Math.floor(srng() * arr.length)];
  if (!found) {
    line('<b>[i]</b> scan complete: 0 exploitable findings');
    await ctx.wait(220 + Math.random() * 200);
    line('<y>[low]</y> missing security headers (CSP, HSTS)');
    line(`<y>[low]</y> server version disclosure: ${server}`);
    await ctx.wait(280 + Math.random() * 240);
    line('<b>[i]</b> no known exploit path, target appears hardened');
    await ctx.wait(260 + Math.random() * 220);
    line(`<d>daily fingerprint ${dayKey()}: result repeats today and rotates after 00:00</d>`);
    blank();
    return;
  }

  const highPool = [
    ['CRIT', 'Authentication bypass', '/admin/login', 'CWE-287'],
    ['HIGH', 'SQL injection', '/search?q=', 'CWE-89'],
    ['HIGH', 'Blind SQL injection', '/api/v1/items?id=', 'CWE-89'],
    ['HIGH', 'Arbitrary file upload', '/admin/upload.php', 'CWE-434'],
    ['HIGH', 'Local file inclusion', '/download?file=', 'CWE-98'],
    ['HIGH', 'Server-side request forgery', '/api/fetch?url=', 'CWE-918'],
    ['HIGH', 'OS command injection', '/ping?host=', 'CWE-78'],
    ['HIGH', 'Exposed .env file (DB credentials)', '/.env', 'CWE-538'],
    ['HIGH', 'Stored XSS', '/profile/display-name', 'CWE-79'],
    ['HIGH', 'Insecure direct object reference', '/api/invoices/1042', 'CWE-639'],
  ];
  const extraPool = [
    ['MED', 'Reflected XSS', '/search?q=', 'CWE-79'],
    ['MED', 'Directory listing', '/backup/', 'CWE-548'],
    ['MED', 'Open redirect', '/redirect?next=', 'CWE-601'],
    ['MED', 'Outdated jQuery', '/assets/js/jquery.min.js', 'CWE-1104'],
    ['LOW', 'Missing security headers', '/', 'CWE-693'],
    ['LOW', 'Cookie without HttpOnly flag', '/login', 'CWE-1004'],
    ['LOW', 'Server version disclosure', '/', 'CWE-200'],
  ];
  const primary = sPick(highPool);
  const extras = [];
  const extraCount = sInt(0, 2);
  const pool = extraPool.slice();
  for (let i = 0; i < extraCount && pool.length; i++) {
    const idx = Math.floor(srng() * pool.length);
    extras.push(pool.splice(idx, 1)[0]);
  }
  const vulns = [primary].concat(extras);
  const sevTag = (sev) => (sev === 'CRIT' ? '<r><w>[CRIT]</w></r>' : sev === 'HIGH' ? '<r>[HIGH]</r>' : sev === 'MED' ? '<y>[MED]</y>' : '<c>[LOW]</c>');
  line(`<g>[+]</g> ${vulns.length} ${vulns.length === 1 ? 'vulnerability' : 'vulnerabilities'} found`);
  await ctx.wait(240 + Math.random() * 220);
  for (const v of vulns) {
    line(`  [${nowTimeMs()}] ${sevTag(v[0])} ${pad(v[1], 34)} ${pad(v[2], 28)} ${v[3]}`);
    await ctx.wait(180 + Math.random() * 260);
  }
  await ctx.wait(480 + Math.random() * 420);
  blank();
  line(`<b>[*]</b> auto-exploiting: ${primary[1]} @ ${primary[2]} (${primary[3]})`);
  await ctx.wait(650 + Math.random() * 520);
  line(`<b>[${nowTimeMs()}]</b> sending payload ...`);
  await ctx.wait(560 + Math.random() * 420);
  line('<y>[!]</y> WAF returned 403 (rule 942100), retrying with tamper script space2comment');
  await ctx.wait(1500 + Math.random() * 700);
  line(`<b>[${nowTimeMs()}]</b> verifying code execution ...`);
  await ctx.wait(680 + Math.random() * 480);
  line(`<b>[*]</b> Started reverse TCP handler on ${TUN_IP}:4444`);
  await ctx.wait(340 + Math.random() * 300);
  line(`<g>[+]</g> shell obtained: www-data@${domain} (/var/www/${slug})`);
  await ctx.wait(380 + Math.random() * 340);
  line(`<b>[*]</b> Meterpreter session 1 opened (${TUN_IP}:4444 -&gt; ${ip}:${sInt(40000, 59000)}) at ${nowDate()}:${nowTime().slice(6)}`);
  await ctx.wait(360 + Math.random() * 300);
  line('<b>[*]</b> escalating privileges ...');
  await ctx.wait(620 + Math.random() * 460);
  line(`<g>[+]</g> root access confirmed (uid=0)`);
  await ctx.wait(320 + Math.random() * 280);
  addNode(domain, ip, server, 'site');
  const kind = site.cat === 'games' ? 'exe' : site.cat === 'movies' ? 'movie' : site.cat === 'gov' ? 'gov' : 'file';
  let items = [];
  if (site.cat === 'games') {
    line('<b>[*]</b> locating game builds and installer depots ...');
    await ctx.wait(520 + Math.random() * 380);
    line('    storage: /mnt/builds/publishing (NFS 42 TB)');
    line('    builds: 3 installers, 1 preload depot');
    await ctx.wait(360 + Math.random() * 280);
    items = site.files.map((f) => ({ name: f[0], size: f[1], body: '' }));
  } else if (site.cat === 'movies') {
    line('<b>[*]</b> locating media library and master files ...');
    await ctx.wait(520 + Math.random() * 380);
    line('    storage: /mnt/media/vault (NFS 180 TB)');
    line('    library: 3 masters, 4K HDR, Dolby Vision');
    await ctx.wait(360 + Math.random() * 280);
    items = site.files.map((f) => ({ name: f[0], size: f[1], body: '' }));
  } else if (site.cat === 'gov') {
    line('<b>[*]</b> locating classified archives and databases ...');
    await ctx.wait(520 + Math.random() * 380);
    line('    storage: /srv/archives/classified (LUKS encrypted)');
    const pool = site.files.slice();
    const lrng = mulberry32(hashStr('loot:' + domain));
    for (let i = 0; i < 4; i++) {
      const f = pool.splice(Math.floor(lrng() * pool.length), 1)[0];
      items.push({ name: f[0], size: f[1], body: govBody(f[0], f[2], brand) });
    }
    line(`    vault: ${items.length} documents, 1 database dump`);
    await ctx.wait(360 + Math.random() * 280);
  } else {
    line('<b>[*]</b> enumerating databases and backups ...');
    await ctx.wait(520 + Math.random() * 380);
    const dbName = `${slug.slice(0, 12)}_prod`;
    const users = int(320, 98000);
    const admins = int(1, 4);
    line(`    database: ${dbName} (MySQL 8.0.36)`);
    line('    tables: users, sessions, orders, payments, api_tokens');
    line(`    users: ${users.toLocaleString('en-US')} rows (${admins} admin, ${int(2, 24)} editors)`);
    await ctx.wait(380 + Math.random() * 300);
    items = site.files.map((f) => ({ name: f[0], size: f[1], body: '' }));
  }
  state.loot = { domain, kind, items };
  blank();
  line(`<g>[+]</g> ${items.length} ${items.length === 1 ? 'file' : 'files'} staged in /root/loot:`);
  for (const it of items) {
    line(`      <a href="#" class="lootlink" data-loot="${esc(it.name)}">${esc(it.name)}</a>  <d>${esc(it.size)}</d>`);
    await ctx.wait(120 + Math.random() * 140);
  }
  line(`<d>download: get &lt;file&gt;   (example: get ${esc(items[0].name)})</d>`);
  await ctx.wait(380 + Math.random() * 300);
  await printBanner(ctx);
  line(`<g>[+]</g> ${domain} pwned - ${items.length} ${items.length === 1 ? 'file' : 'files'} ready for download`);
  await ctx.wait(300 + Math.random() * 260);
  blank();
}

async function cmdStatus(ctx) {
  line('<c>opstat 2.0</c> - operation summary');
  await ctx.wait(180);
  line(`  target    ${state.target.ip}  (${state.target.host})`);
  let services = '<d>none (run recon)</d>';
  if (state.lastScan) {
    if (state.lastScan.down) services = '<y>unreachable</y> (host seems down)';
    else services = state.lastScan.ports.length ? state.lastScan.ports.join(', ') : '<d>none (all filtered)</d>';
  }
  line(`  services  ${services}`);
  line(`  tunnel    tun0 ${TUN_IP} (wg0 ${WG_IP}) -&gt; ${PROXY_CHAIN.length} proxy hops (${PROXY_CHAIN.map((h) => h.cc).join('/')})`);
  line('  vector    sqlhammer -&gt; keyhydra -&gt; shellforge');
  let session = '<d>none</d>';
  if (state.sessions.length) session = `meterpreter ${state.sessions[0].id} (${state.sessions[0].ip}:${state.sessions[0].port})`;
  else if (state.mode && state.mode.type === 'ssh') session = `ssh ${state.mode.user}@${state.mode.host}`;
  line(`  session   ${session}`);
  let access = '<d>none</d>';
  if (state.pwned) access = '<g>root (uid=0)</g>';
  else if (state.cred) access = `<y>credentials only</y> (${esc(state.cred.user)})`;
  line(`  access    ${access}`);
  let loot = '<d>none</d>';
  if (state.loot && state.loot.items) loot = `/root/loot/${state.loot.items.length} files (${state.loot.domain})`;
  else if (state.pwned) loot = '/root/loot/nexus_prod_2026.sql.gz   1.20 GiB';
  if (state.downloaded.length) loot += `  |  ${state.downloaded.length} downloaded`;
  line(`  loot      ${loot}`);
  line(`  traces    ${state.wiped ? '<g>clean</g>' : state.pwned ? '<y>exposed</y>' : '<d>n/a</d>'}`);
  await ctx.wait(150);
  blank();
}

output.addEventListener('click', (e) => {
  const a = e.target.closest ? e.target.closest('a.lootlink[data-loot]') : null;
  if (!a || state.busy) return;
  e.preventDefault();
  const cmd = `get ${a.dataset.loot}`;
  line(KALI.first);
  line(KALI.sign + esc(cmd));
  state.history.push(cmd);
  getLoot(a.dataset.loot);
  showPrompt();
});

document.addEventListener('pointerdown', () => {
  audioUnlocked = true;
});

term.addEventListener('click', () => {
  if (touchMode && !state.busy) {
    mobileBase = state.buffer;
    kbd.value = '';
    kbd.focus({ preventScroll: true });
  }
});

kbd.addEventListener('keydown', (e) => {
  if (e.key === 'Enter') {
    e.preventDefault();
    if (state.busy) return;
    state.buffer = mobileBase + kbd.value;
    submitInput();
    return;
  }
  if (e.key === 'Backspace' && kbd.value === '') {
    e.preventDefault();
    if (state.busy) return;
    if (state.buffer.length) {
      state.buffer = state.buffer.slice(0, -1);
      mobileBase = state.buffer;
      click(0.055, 0.9);
      updateInput();
    }
  }
});

kbd.addEventListener('input', () => {
  if (state.busy) {
    kbd.value = '';
    return;
  }
  state.buffer = mobileBase + kbd.value;
  state.histIdx = state.history.length;
  click(0.05, 1);
  updateInput();
});

document.addEventListener('keydown', (e) => {
  audioUnlocked = true;
  if (e.target === kbd) return;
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
    completeInput();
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

const elCpu = document.getElementById('st-cpu');
const elRam = document.getElementById('st-ram');
const elNet = document.getElementById('st-net');
const elVpn = document.getElementById('st-vpn');
const elTarget = document.getElementById('st-target');
const elProxy = document.getElementById('st-proxy');
const elClock = document.getElementById('st-clock');
const elLink = document.getElementById('st-link');
const elChain = document.getElementById('st-chain');
const elCursor = document.getElementById('st-cursor');
const elNodes = document.getElementById('nodes');
const elNodesCount = document.getElementById('nodes-count');
const elSideClock = document.getElementById('side-clock');
const elRate = document.getElementById('traffic-rate');
const elRx = document.getElementById('rx-val');
const elTx = document.getElementById('tx-val');
const trafficCanvas = document.getElementById('traffic');
const sessStart = Date.now();
const traffic = { rx: [], tx: [], rxVal: 0, txVal: 0 };

function addNode(host, ip, info, role = 'host') {
  if (!ip) return;
  const found = state.nodes.find((n) => n.ip === ip);
  if (found) {
    found.host = host || found.host;
    found.info = info || found.info;
  } else {
    state.nodes.push({ host: host || ip, ip, info: info || '', role });
  }
  if (state.nodes.length > 8) state.nodes.shift();
  renderNodes();
}

function renderNodes() {
  if (!elNodes) return;
  elNodes.innerHTML = state.nodes.map((n) => `<div class="node"><span class="ndot"></span><div class="nmeta"><b>${esc(n.host)}</b><span>${esc(n.ip)}${n.info ? ' · ' + esc(n.info) : ''}</span></div></div>`).join('');
  if (elNodesCount) elNodesCount.textContent = String(state.nodes.length).padStart(2, '0');
}

function refreshStatus() {
  if (elTarget) elTarget.textContent = `${state.target.ip} ${state.target.host}`;
  if (elNet) elNet.textContent = `tun0 ${TUN_IP}`;
  if (elVpn) {
    elVpn.textContent = 'active';
    elVpn.className = 'ok';
  }
  if (elChain) elChain.textContent = `${PROXY_CHAIN.length} hops`;
}

function tickStatus() {
  state.cpu = Math.max(9, Math.min(86, (state.cpu || 23) + (Math.random() * 14 - 7)));
  if (elCpu) elCpu.textContent = `${Math.round(state.cpu)}%`;
  state.ram = 1.55 + Math.sin(Date.now() / 9000) * 0.25 + Math.random() * 0.35 + (state.busy ? 0.4 : 0);
  if (elRam) elRam.textContent = `${state.ram.toFixed(1)}G`;
  if (elClock) elClock.textContent = nowTime();
  if (elLink) elLink.textContent = `tun0 up ${TUN_IP}`;
  if (elCursor) elCursor.textContent = state.busy ? 'busy' : 'idle';
  if (elSideClock) {
    const s = Math.floor((Date.now() - sessStart) / 1000);
    elSideClock.textContent = `${pad2(Math.floor(s / 60))}:${pad2(s % 60)}`;
  }
  refreshStatus();
}

function tickTraffic() {
  const busy = state.busy;
  const base = busy ? 2.2 : 0.25;
  traffic.rxVal = Math.max(0.05, traffic.rxVal * 0.55 + Math.random() * base * (busy ? 3.4 : 0.9) + (Math.random() < 0.08 ? base * 4 : 0));
  traffic.txVal = Math.max(0.02, traffic.txVal * 0.55 + Math.random() * base * (busy ? 1.3 : 0.35) + (Math.random() < 0.06 ? base * 2 : 0));
  traffic.rx.push(traffic.rxVal);
  traffic.tx.push(traffic.txVal);
  if (traffic.rx.length > 56) {
    traffic.rx.shift();
    traffic.tx.shift();
  }
  if (elRx) elRx.textContent = `${traffic.rxVal.toFixed(1)} MB/s`;
  if (elTx) elTx.textContent = `${traffic.txVal.toFixed(1)} MB/s`;
  if (elRate) elRate.textContent = `${(traffic.rxVal + traffic.txVal).toFixed(1)} MB/s`;
  if (!trafficCanvas) return;
  const g = trafficCanvas.getContext('2d');
  if (!g) return;
  const w = trafficCanvas.width;
  const h = trafficCanvas.height;
  g.clearRect(0, 0, w, h);
  g.strokeStyle = '#1c1c1c';
  g.lineWidth = 1;
  for (let x = 0; x <= w; x += 31) {
    g.beginPath();
    g.moveTo(x + 0.5, 0);
    g.lineTo(x + 0.5, h);
    g.stroke();
  }
  for (let y = 0; y <= h; y += 23) {
    g.beginPath();
    g.moveTo(0, y + 0.5);
    g.lineTo(w, y + 0.5);
    g.stroke();
  }
  const max = Math.max(4, ...traffic.rx, ...traffic.tx);
  const draw = (arr, color) => {
    if (arr.length < 2) return;
    g.strokeStyle = color;
    g.lineWidth = 1.6;
    g.beginPath();
    arr.forEach((v, i) => {
      const x = (i / 55) * w;
      const y = h - 4 - (v / max) * (h - 12);
      if (i === 0) g.moveTo(x, y);
      else g.lineTo(x, y);
    });
    g.stroke();
  };
  draw(traffic.tx, '#4d9fff');
  draw(traffic.rx, '#3ddc5a');
}

const SESSION_KEY = 'nullpoint_session_v1';
const BOT_KEY = 'nullpoint_bot_token';
const TOKEN_RE = /^\d{6,12}:[A-Za-z0-9_-]{30,}$/;
const REAL_CMDS = ['recon', 'breach', 'web', 'loot', 'get', 'install', 'wipe', 'demo', 'target', 'status', 'clear', 'exit', 'help', 'whois', 'dig', 'nslookup', 'curl', 'ping', 'traceroute', 'nc', 'whatweb', 'arp', 'ip', 'ss', 'cat', 'tail', 'history', 'nmap', 'sqlmap', 'hydra', 'msfconsole', 'ssh', 'bot', 'whoami', 'id', 'pwd', 'hostname', 'uname', 'ls', 'date', 'logout'];

function cue(kind) {
  if (!state.soundOn || !audioUnlocked) return;
  const ctx = ensureAudio();
  if (!ctx) return;
  if (ctx.state === 'suspended') ctx.resume();
  const tones = { ok: [880, 1320], err: [220, 165], warn: [660, 660] };
  const pair = tones[kind] || tones.ok;
  pair.forEach((freq, i) => {
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = kind === 'err' ? 'sawtooth' : 'sine';
    osc.frequency.value = freq;
    const t0 = ctx.currentTime + i * 0.09;
    gain.gain.setValueAtTime(0.0001, t0);
    gain.gain.exponentialRampToValueAtTime(kind === 'warn' ? 0.035 : 0.05, t0 + 0.012);
    gain.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.085);
    osc.connect(gain);
    gain.connect(ctx.destination);
    osc.start(t0);
    osc.stop(t0 + 0.1);
  });
}

function saveSession() {
  try {
    localStorage.setItem(SESSION_KEY, JSON.stringify({
      v: 1,
      target: state.target,
      pwned: state.pwned,
      wiped: state.wiped,
      cred: state.cred,
      lastScan: state.lastScan,
      sessions: state.sessions,
      loot: state.loot,
      nodes: state.nodes,
      downloaded: state.downloaded,
      history: state.history.slice(-200),
    }));
  } catch (e) {}
}

function loadSession() {
  try {
    const raw = localStorage.getItem(SESSION_KEY);
    if (!raw) return;
    const d = JSON.parse(raw);
    if (!d || d.v !== 1) return;
    if (d.target && isIPv4(d.target.ip) && /^[a-zA-Z0-9][a-zA-Z0-9.-]{0,62}$/.test(d.target.host || '')) state.target = { ip: d.target.ip, host: d.target.host };
    state.pwned = !!d.pwned;
    state.wiped = !!d.wiped;
    state.cred = d.cred && typeof d.cred === 'object' && d.cred.user ? d.cred : null;
    state.lastScan = d.lastScan && typeof d.lastScan === 'object' ? d.lastScan : null;
    state.sessions = Array.isArray(d.sessions) ? d.sessions : [];
    state.loot = d.loot && Array.isArray(d.loot.items) ? d.loot : null;
    state.nodes = Array.isArray(d.nodes) ? d.nodes.filter((n) => n && n.ip) : [];
    state.downloaded = Array.isArray(d.downloaded) ? d.downloaded : [];
    state.history = Array.isArray(d.history) ? d.history.filter((h) => typeof h === 'string').slice(-200) : [];
    state.histIdx = state.history.length;
  } catch (e) {}
}

function promptSpec() {
  const m = state.mode;
  if (!m) return { first: KALI.first, sign: KALI.sign };
  if (m.type === 'msf') {
    const base = m.module ? m.module.split('/')[0] + '(' + m.module.split('/').slice(1).join('/') + ')' : '';
    const label = m.module ? `msf6 ${base}` : 'msf6';
    return { first: null, sign: `<span class="ps">${esc(label)} &gt;</span> ` };
  }
  if (m.type === 'meterpreter') return { first: null, sign: '<span class="ps">meterpreter &gt;</span> ' };
  if (m.type === 'sh') return { first: null, sign: `<span class="gp">${m.root ? 'root' : 'www-data'}@${esc(state.target.host)}</span>:<span class="gp2">${m.root ? '~' : '/var/www/html'}</span><span class="ps">${m.root ? '#' : '$'}</span> ` };
  if (m.type === 'ssh') return { first: null, sign: `<span class="gp">${m.root ? 'root' : esc(m.user || 'admin')}@${esc(state.target.host)}</span>:<span class="gp2">~</span><span class="ps">${m.root ? '#' : '$'}</span> ` };
  return { first: KALI.first, sign: KALI.sign };
}

function applyPrompt() {
  const spec = promptSpec();
  const first = document.getElementById('pr-first');
  const sign = document.getElementById('pr-sign');
  if (first) first.style.display = spec.first ? '' : 'none';
  if (sign) sign.innerHTML = spec.sign;
}

function isPrivateIp(ip) {
  const p = ip.split('.').map(Number);
  if (p[0] === 10) return true;
  if (p[0] === 172 && p[1] >= 16 && p[1] <= 31) return true;
  if (p[0] === 192 && p[1] === 168) return true;
  if (p[0] === 127) return true;
  return false;
}

const HOST_DISTROS = [
  { name: 'Ubuntu 22.04 (jammy)', ssh: 'OpenSSH 8.9p1 Ubuntu 3ubuntu0.6 (Ubuntu Linux; protocol 2.0)', web: 'nginx 1.18.0 (Ubuntu)', kernel: '5.15.0-91-generic', osdet: 'Linux 5.15 - 6.1', osline: 'Ubuntu 22.04.5 LTS' },
  { name: 'Ubuntu 20.04 (focal)', ssh: 'OpenSSH 8.2p1 Ubuntu 4ubuntu0.11 (Ubuntu Linux; protocol 2.0)', web: 'nginx 1.18.0 (Ubuntu)', kernel: '5.4.0-150-generic', osdet: 'Linux 5.4', osline: 'Ubuntu 20.04.6 LTS' },
  { name: 'Ubuntu 24.04 (noble)', ssh: 'OpenSSH 9.6p1 Ubuntu 3ubuntu13.5 (Ubuntu Linux; protocol 2.0)', web: 'nginx 1.24.0 (Ubuntu)', kernel: '6.8.0-45-generic', osdet: 'Linux 6.8', osline: 'Ubuntu 24.04.1 LTS' },
  { name: 'Debian GNU/Linux 12 (bookworm)', ssh: 'OpenSSH 9.2p1 Debian 2+deb12u2 (protocol 2.0)', web: 'nginx 1.22.1', kernel: '6.1.0-18-amd64', osdet: 'Linux 6.1', osline: 'Debian GNU/Linux 12' },
  { name: 'Debian GNU/Linux 11 (bullseye)', ssh: 'OpenSSH 8.4p1 Debian 5+deb11u3 (protocol 2.0)', web: 'nginx 1.18.0', kernel: '5.10.0-28-amd64', osdet: 'Linux 5.10', osline: 'Debian GNU/Linux 11' },
];

const HOST_SVC_POOL = [
  { num: 21, svc: 'ftp', ver: 'vsftpd 3.0.5' },
  { num: 25, svc: 'smtp', ver: 'Postfix smtpd' },
  { num: 53, svc: 'domain', ver: 'ISC BIND 9.18.28' },
  { num: 143, svc: 'imap', ver: 'Dovecot imapd' },
  { num: 993, svc: 'imaps', ver: 'Dovecot imapd' },
  { num: 3306, svc: 'mysql', ver: 'MySQL 8.0.35' },
  { num: 5432, svc: 'postgresql', ver: 'PostgreSQL 15.4' },
  { num: 6379, svc: 'redis', ver: 'Redis key-value store 7.0.15' },
  { num: 9200, svc: 'http', ver: 'Elasticsearch REST API 8.12.2' },
  { num: 27017, svc: 'mongodb', ver: 'MongoDB 6.0.12' },
  { num: 5900, svc: 'vnc', ver: 'VNC (protocol 3.8)' },
  { num: 11211, svc: 'memcache', ver: 'Memcached 1.6.18' },
];

function hostProfile(ip) {
  if (!isPrivateIp(ip)) return { ip, down: true, ports: [], mac: '' };
  if (ip === DEFAULT_TARGET_IP) {
    return {
      ip,
      down: false,
      distro: HOST_DISTROS[0],
      mac: '00:0C:29:6F:4B:1D (VMware, Inc.)',
      latency: '0.042',
      ports: [
        { num: 22, svc: 'ssh', ver: 'OpenSSH 8.9p1 Ubuntu 3ubuntu0.6 (Ubuntu Linux; protocol 2.0)' },
        { num: 25, svc: 'smtp', ver: 'Postfix smtpd' },
        { num: 80, svc: 'http', ver: 'nginx 1.18.0 (Ubuntu)' },
        { num: 443, svc: 'ssl/http', ver: 'nginx 1.18.0 (Ubuntu)' },
        { num: 3306, svc: 'mysql', ver: 'MySQL 8.0.35' },
        { num: 8080, svc: 'http-proxy', ver: 'Squid 5.7' },
      ],
    };
  }
  const rng = mulberry32(hashStr('host:' + ip));
  const distro = HOST_DISTROS[Math.floor(rng() * HOST_DISTROS.length)];
  const open = [{ num: 22, svc: 'ssh', ver: distro.ssh }];
  const webPick = rng();
  if (webPick < 0.45) {
    open.push({ num: 80, svc: 'http', ver: distro.web });
    open.push({ num: 443, svc: 'ssl/http', ver: distro.web });
  } else if (webPick < 0.7) {
    open.push({ num: 80, svc: 'http', ver: distro.web });
    open.push({ num: 8080, svc: 'http-proxy', ver: 'Squid 5.7' });
  } else if (webPick < 0.88) {
    open.push({ num: 443, svc: 'ssl/http', ver: distro.web });
    open.push({ num: 8443, svc: 'ssl/http', ver: distro.web });
  } else {
    open.push({ num: 8080, svc: 'http-proxy', ver: 'Squid 5.7' });
    open.push({ num: 8000, svc: 'http', ver: 'Python http.server 3.11.2' });
  }
  const pool = HOST_SVC_POOL.slice();
  const extra = 4 + Math.floor(rng() * 4);
  for (let i = 0; i < extra && pool.length; i++) {
    const s = pool.splice(Math.floor(rng() * pool.length), 1)[0];
    if (!open.some((o) => o.num === s.num)) open.push({ num: s.num, svc: s.svc, ver: s.ver });
  }
  open.sort((a, b) => a.num - b.num);
  const mac = randMac(rng);
  const latency = (0.021 + rng() * 0.09).toFixed(3);
  return { ip, down: false, distro, mac, latency, ports: open };
}

function portLabel(num) {
  return `${String(num).padStart(2, ' ')}/tcp`;
}

function closestPkg(name) {
  const keys = Object.keys(APT_PKGS);
  let best = null;
  let bestDist = 3;
  const lev = (a, b) => {
    const dp = Array.from({ length: a.length + 1 }, (_, i) => [i].concat(new Array(b.length).fill(0)));
    for (let j = 0; j <= b.length; j++) dp[0][j] = j;
    for (let i = 1; i <= a.length; i++) {
      for (let j = 1; j <= b.length; j++) {
        dp[i][j] = Math.min(dp[i - 1][j] + 1, dp[i][j - 1] + 1, dp[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
      }
    }
    return dp[a.length][b.length];
  };
  for (const k of keys) {
    const d = lev(name, k);
    if (d < bestDist) {
      bestDist = d;
      best = k;
    }
  }
  return best;
}

function traceHops(ip, host) {
  const h = Math.abs(hashStr('trace:' + ip)) % 5;
  const j = (n) => (n + h * 0.37 + (Math.round(n) % 3) * 0.11).toFixed(2);
  const p = PROXY_CHAIN;
  return [
    ` 1  _gateway (10.8.0.1)  ${j(0.84)} ms  ${j(0.79)} ms  ${j(0.77)} ms`,
    ` 2  edge-ams1.m247.net (185.244.25.1) [Amsterdam, NL - AS9009 M247]  ${j(12.41)} ms  ${j(12.38)} ms  ${j(12.44)} ms`,
    ` 3  ${p[1].rdns} (${p[1].ip}) [${p[1].city}, ${p[1].cc} - ${p[1].asn}]  ${j(18.27)} ms  ${j(18.31)} ms  ${j(18.22)} ms`,
    ` 4  ${p[2].rdns} (${p[2].ip}) [${p[2].city}, ${p[2].cc} - ${p[2].asn}]  ${j(24.86)} ms  ${j(24.71)} ms  ${j(24.9)} ms`,
    ` 5  ${p[3].rdns} (${p[3].ip}) [${p[3].city}, ${p[3].cc} - ${p[3].asn}]  ${j(27.42)} ms  ${j(27.38)} ms  ${j(27.51)} ms`,
    ' 6  * * *',
    ` 7  ${host} (${ip})  ${j(41.22)} ms  ${j(41.08)} ms  ${j(40.97)} ms`,
  ];
}

function parsePortSpec(spec) {
  const set = new Set();
  for (const part of spec.split(',')) {
    const p = part.trim();
    if (!p) continue;
    const m = /^(\d+)(?:-(\d+))?$/.exec(p);
    if (!m) return undefined;
    const a = Number(m[1]);
    const b = m[2] ? Number(m[2]) : a;
    if (a < 1 || b > 65535 || a > b) return undefined;
    for (let i = a; i <= b && set.size < 70000; i++) set.add(i);
  }
  return set;
}

async function runNmapBody(ctx, ip, host, prof, opts = {}) {
  const seed = opts.seed || mulberry32(hashStr('nmap:' + ip + ':' + dayKey()));
  const scanSecs = opts.scanSecs || (31 + seed() * 19).toFixed(2);
  const all = opts.all !== false;
  const filter = opts.filter || null;
  const total = all ? 65535 : (filter ? filter.size : 65535);
  const open = prof.down ? [] : prof.ports.filter((p) => all || !filter || filter.has(p.num));
  line(`Starting Nmap 7.95 ( https://nmap.org ) at ${nowDate()} ${tzName()}`);
  await ctx.wait(380 + Math.random() * 320);
  line(`<b>[ * ]</b> ${(7 + seed() * 5).toFixed(2)}% done; ETC: ${nowTime()} (0:00:24 remaining)`);
  await ctx.wait(540 + Math.random() * 420);
  if (!prof.down) {
    for (const p of open) {
      line(`Discovered open port ${portLabel(p.num)} on ${esc(ip)}`);
      await ctx.wait(90 + Math.random() * 160);
    }
  }
  line('<b>[ * ]</b> 47.62% done; ETC: ' + nowTime() + ' (0:00:13 remaining)');
  await ctx.wait(460 + Math.random() * 360);
  if (!prof.down) {
    line(`<y>[!]</y> connection to ${esc(ip)}:${open.length > 1 ? 25 : (open[0] ? open[0].num : 80)} timed out, retrying in 2s ...`);
    await ctx.wait(1400 + Math.random() * 500);
  }
  line('<b>[ * ]</b> 96.15% done; ETC: 0:00:02 (0:00:01 remaining)');
  await ctx.wait(520 + Math.random() * 340);
  if (!prof.down) {
    line(`<y>[!]</y> Warning: rate limit detected on ${esc(ip)}:${open.length ? open[open.length - 1].num : 443}, throttling to 750 pkt/s`);
    await ctx.wait(340 + Math.random() * 260);
  }
  line('Completed SYN Stealth Scan at ' + nowTime() + ', ' + scanSecs + 's elapsed (' + total + ' total ports)');
  await ctx.wait(180 + Math.random() * 160);
  if (!prof.down) {
    line('Initiating Service scan at ' + nowTime());
    await ctx.wait(420 + Math.random() * 340);
  }
  blank();
  if (prof.down) {
    if (opts.assumeUp) {
      line(`Nmap scan report for ${esc(host)} (${esc(ip)})`);
      line('Host is up.');
      line(`All ${total} scanned ports on ${esc(ip)} are filtered (no-response)`);
      line(`Nmap done: 1 IP address (1 host up) scanned in ${scanSecs} seconds`);
    } else {
      line('Note: Host seems down. If it is really up, but blocking our ping probes, try -Pn');
      blank();
      line(`Nmap done: 1 IP address (0 hosts up) scanned in ${scanSecs} seconds`);
    }
    return;
  }
  line('Nmap scan report for ' + esc(host) + ' (' + esc(ip) + ')');
  line(opts.assumeUp ? 'Host is up.' : `Host is up (${prof.latency}s latency).`);
  await ctx.wait(120 + Math.random() * 140);
  line(`Not shown: ${total - open.length} filtered tcp ports (no-response)`);
  line('<w>PORT      STATE SERVICE     VERSION</w>');
  for (const p of open) {
    line(`${pad(portLabel(p.num), 10)}${pad('open', 6)}${pad(p.svc, 12)}${p.ver}`);
    click(0.03, 0.9);
    await ctx.wait(140 + Math.random() * 260);
    if (p.num === 443 && !opts.quiet) {
      await ctx.wait(260 + Math.random() * 320);
      line(`<y>[!]</y> Warning: ${esc(ip)}:443 returned incomplete header, retrying in 2s`);
      await ctx.wait(1000 + Math.random() * 500);
    }
  }
  await ctx.wait(220 + Math.random() * 260);
  if (!open.length) {
    line('Service detection performed. Please report any incorrect results at https://nmap.org/submit/ .');
    blank();
    line(`Nmap done: 1 IP address (1 host up) scanned in ${scanSecs} seconds`);
    return;
  }
  line(`MAC Address: ${prof.mac}`);
  await ctx.wait(160 + Math.random() * 180);
  line('Device type: general purpose');
  line('Running: Linux 4.X|5.X');
  line('OS CPE: cpe:/o:linux:linux_kernel:4 cpe:/o:linux:linux_kernel:5');
  await ctx.wait(120 + Math.random() * 160);
  line(`OS details: ${prof.distro.osdet}`);
  line('Network Distance: 5 hops');
  line('Service Info: OS: Linux; CPE: cpe:/o:linux:linux_kernel');
  await ctx.wait(280 + Math.random() * 260);
  line('<y>[!]</y> OSScan results may be unreliable because we could not find at least 1 open and 1 closed port');
  await ctx.wait(200 + Math.random() * 180);
  line('Service detection performed. Please report any incorrect results at https://nmap.org/submit/ .');
  blank();
  if (!opts.noTrace) {
    await ctx.wait(300 + Math.random() * 340);
    line(`<w>traceroute to ${esc(ip)} (${esc(ip)}), 30 hops max, 60 byte packets</w>`);
    for (const h of traceHops(ip, host)) {
      line('<d>' + esc(h) + '</d>');
      await ctx.wait(90 + Math.random() * 200);
    }
  }
  await ctx.wait(260 + Math.random() * 260);
  line(`Nmap done: 1 IP address (1 host up) scanned in ${scanSecs} seconds`);
}

async function reconRun(ctx) {
  const ip = state.target.ip;
  const host = state.target.host;
  line('<d>[proxychains] config file found: /etc/proxychains4.conf</d>');
  await ctx.wait(120 + Math.random() * 140);
  line('<d>[proxychains] preloading /usr/lib/x86_64-linux-gnu/libproxychains.so.4</d>');
  line('<d>[proxychains] DLL init: proxychains-ng 4.17</d>');
  await ctx.wait(200 + Math.random() * 220);
  line(`<d>[proxychains] Strict chain  ...  127.0.0.1:9050  ...  ${PROXY_CHAIN[0].ip}:443  ...  OK</d>`);
  await ctx.wait(360 + Math.random() * 360);
  line(`<b>[*]</b> egress: tun0 ${TUN_IP}/24  wg0 ${WG_IP}/32  eth0 ${LOCAL_IP}/24`);
  await ctx.wait(120 + Math.random() * 100);
  line(`<b>[*]</b> route: ${TUN_IP} -&gt; ${PROXY_CHAIN.map((h) => `${h.ip} (${h.cc})`).join(' -&gt; ')} -&gt; ${esc(ip)}`);
  await ctx.wait(460 + Math.random() * 460);
  await typeCommand(ctx, `proxychains4 -q nmap -sS -sV -O -p- --min-rate 1500 ${ip}`);
  await ctx.wait(300 + Math.random() * 280);
  const prof = hostProfile(ip);
  await runNmapBody(ctx, ip, host, prof, { seed: mulberry32(hashStr('recon:' + ip + ':' + dayKey())) });
  state.lastScan = { ip, host, down: !!prof.down, ports: prof.down ? [] : prof.ports.map((p) => p.num) };
  if (!prof.down) addNode(host, ip, prof.ports.map((p) => p.num).join(' '), 'target');
  saveSession();
  cue(prof.down ? 'err' : 'ok');
  blank();
  await ctx.wait(300 + Math.random() * 240);
}

function printNmapUsage() {
  line('Nmap 7.95 ( https://nmap.org )');
  line('Usage: nmap [Scan Type(s)] [Options] {target specification}');
  line('TARGET SPECIFICATION:');
  line('  Can pass hostnames, IP addresses, networks, etc.');
  line('  Ex: scanme.nmap.org, 192.168.0.1, 10.0.0.0/8');
  line('SCAN TECHNIQUES:');
  line('  -sS/sT/sU  TCP SYN/Connect()/UDP scans');
  line('  -sV        Probe open ports to determine service/version info');
  line('  -Pn        Treat all hosts as online (skip host discovery)');
  line('PORT SPECIFICATION:');
  line('  -p <port ranges>  Only scan specified ports (ex: -p 22,80,443 or -p-)');
  line('OUTPUT:');
  line('  -oN <filespec>  Normal output');
  line('  -oX <filespec>  XML output');
}

async function cmdNmap(ctx, rest) {
  const toks = rest.split(/\s+/).filter(Boolean);
  let filter = null;
  let all = true;
  let assumeUp = false;
  let noTrace = false;
  let target = '';
  for (let i = 0; i < toks.length; i++) {
    const t = toks[i];
    if (t === '-h' || t === '--help') {
      printNmapUsage();
      return;
    }
    if (!t.startsWith('-')) {
      if (!target) target = t;
      continue;
    }
    if (t === '-p-') {
      all = true;
      filter = null;
      continue;
    }
    if (t === '-p' || (t.startsWith('-p') && t.length > 2)) {
      const val = t === '-p' ? toks[++i] : t.slice(2);
      if (!val) {
        line("nmap: option requires an argument -- 'p'");
        line("See the output of 'nmap -h' for more information.");
        cue('err');
        return;
      }
      const set = parsePortSpec(val);
      if (set === undefined) {
        line(`Unable to parse port specification: ${esc(val)}`);
        cue('err');
        return;
      }
      all = false;
      filter = set;
      continue;
    }
    if (t === '--min-rate' || t === '-oN' || t === '-oX' || t === '--max-retries' || t === '--host-timeout' || t === '-e' || t === '-iL') {
      if (!toks[i + 1]) {
        line(`nmap: option requires an argument -- '${esc(t.replace(/^-+/, ''))}'`);
        cue('err');
        return;
      }
      i++;
      continue;
    }
    if (/^-T[0-5]$/.test(t)) continue;
    if (['-sV', '-sC', '-sS', '-sT', '-sU', '-A', '-O', '-Pn', '-v', '-vv', '-n', '-sn', '--open', '-d', '-4', '-f', '--version-all', '-sCS'].includes(t)) {
      if (t === '-Pn') assumeUp = true;
      if (t === '--open') noTrace = false;
      continue;
    }
    line(`nmap: unrecognized option '${esc(t)}'`);
    line("See the output of 'nmap -h' for more information.");
    cue('err');
    return;
  }
  if (!target) {
    printNmapUsage();
    cue('err');
    return;
  }
  let ip = null;
  let host = target;
  let isCurrent = false;
  if (isIPv4(target)) {
    ip = target;
    if (ip === state.target.ip) {
      host = state.target.host;
      isCurrent = true;
    } else {
      host = autoHost(ip);
    }
  } else if (target === state.target.host) {
    ip = state.target.ip;
    host = state.target.host;
    isCurrent = true;
  } else if (target === 'localhost') {
    ip = LOCAL_IP;
    host = 'kali';
  } else {
    line(`Failed to resolve "${esc(target)}".`);
    blank();
    line('WARNING: No targets were specified, so 0 hosts scanned.');
    line('Nmap done: 0 IP addresses (0 hosts up) scanned in 0.03 seconds');
    cue('err');
    return;
  }
  const prof = hostProfile(ip);
  await ctx.wait(260 + Math.random() * 260);
  await runNmapBody(ctx, ip, host, prof, { seed: mulberry32(hashStr('nmap:' + ip + ':' + dayKey())), filter: all ? null : filter, all, assumeUp, noTrace });
  if (!prof.down) addNode(host, ip, prof.ports.map((p) => p.num).join(' '), isCurrent ? 'target' : 'host');
  if (isCurrent) state.lastScan = { ip, host, down: !!prof.down, ports: prof.down ? [] : prof.ports.map((p) => p.num) };
  saveSession();
  cue(prof.down ? 'err' : 'ok');
  blank();
}

let lastTab = { buf: '', time: 0 };

function completeInput() {
  if (state.busy) return;
  const buf = state.buffer;
  const parts = buf.split(/\s+/);
  const endsSpace = /\s$/.test(buf);
  const first = parts[0] || '';
  let pool = [];
  let prefix = '';
  let base = '';
  if (parts.length === 1 && !endsSpace) {
    pool = REAL_CMDS.slice();
    prefix = first;
  } else if (!endsSpace) {
    prefix = parts[parts.length - 1];
    if (['web', 'site', 'hack', 'dig', 'whois', 'nslookup', 'curl', 'whatweb', 'ping', 'traceroute'].includes(first)) {
      pool = Object.keys(SITE_CATALOG).concat(Object.keys(GOV_BRANDS), Object.keys(ALIASES));
      if (prefix.includes('/')) prefix = prefix.split('/').pop();
    } else if (['install', 'apt', 'apt-get', 'deps', 'pkg'].includes(first)) {
      pool = Object.keys(APT_PKGS);
    } else if (first === 'ssh') {
      pool = ['admin@' + state.target.ip, 'admin@' + state.target.host];
    } else if (first === 'nc') {
      pool = [state.target.ip];
    }
  } else {
    lastTab = { buf: '', time: 0 };
    return;
  }
  base = buf.slice(0, buf.length - prefix.length);
  const matches = pool.filter((x) => x.startsWith(prefix)).sort();
  if (!matches.length) return;
  if (matches.length === 1) {
    state.buffer = base + matches[0] + ' ';
    updateInput();
    click(0.05, 1);
    lastTab = { buf: '', time: 0 };
    return;
  }
  let common = matches[0];
  for (const m of matches.slice(1)) {
    let i = 0;
    while (i < common.length && i < m.length && common[i] === m[i]) i++;
    common = common.slice(0, i);
  }
  if (common.length > prefix.length) {
    state.buffer = base + common;
    updateInput();
    click(0.05, 1);
    lastTab = { buf: '', time: 0 };
    return;
  }
  const now = Date.now();
  if (lastTab.buf === buf && now - lastTab.time < 1200) {
    line(`<d>${matches.slice(0, 40).map(esc).join('  ')}${matches.length > 40 ? '  ...' : ''}</d>`);
    lastTab = { buf: '', time: 0 };
  } else {
    lastTab = { buf, time: now };
  }
}

function getBotToken() {
  try { return localStorage.getItem(BOT_KEY) || ''; } catch (e) { return ''; }
}

function maskToken(tok) {
  const [id, sec] = String(tok || '').split(':');
  return `${id}:${(sec || '').slice(0, 2)}...`;
}

function cmdBot(rest) {
  const parts = rest.split(/\s+/).filter(Boolean);
  const sub = (parts[0] || '').toLowerCase();
  if (sub === 'token') {
    const tok = (parts[1] || '').trim().replace(/^<+|>+$/g, '');
    if (!TOKEN_RE.test(tok)) {
      line('<y>[!]</y> invalid bot token format, expected 123456789:AA...');
      line('<d>get a token from @BotFather in Telegram</d>');
      cue('err');
      return;
    }
    try {
      localStorage.setItem(BOT_KEY, tok);
    } catch (e) {
      line('<r>[!]</r> cannot save token in this browser');
      cue('err');
      return;
    }
    line(`<g>[+]</g> bot token saved in this browser (bot id ${esc(tok.split(':')[0])}, ${esc(maskToken(tok))})`);
    line('<b>[*]</b> the web terminal does not keep the bot running. Start it on PC or Termux: <c>nullpoint bot run</c>');
    line('<d>or: python3 bot.py --token &lt;TOKEN&gt;   (bot reads ~/.nullpoint/bot.json after `nullpoint bot token`)</d>');
    line('<d>in Telegram: /start, language buttons, create, supercomputer, status</d>');
    return;
  }
  if (sub === 'status') {
    const tok = getBotToken();
    if (tok) {
      line(`<g>[+]</g> bot token saved in this browser (${esc(maskToken(tok))})`);
      line('<d>start the bot: nullpoint bot run   (or: python3 bot.py)</d>');
    } else {
      line('<d>[-] no bot token saved</d>');
    }
    return;
  }
  if (sub === 'clear' || sub === 'remove' || sub === 'off') {
    try { localStorage.removeItem(BOT_KEY); } catch (e) {}
    line('<g>[+]</g> bot token removed from this browser');
    return;
  }
  line('<c>nullpoint bot</c> - Telegram bot for developers (instruction helper + supercomputer builder)');
  line('  <c>bot token</c> &lt;TOKEN&gt;   save a @BotFather token in this browser');
  line('  <c>bot status</c>         show the saved token (masked)');
  line('  <c>bot clear</c>          remove the saved token');
  line('  <c>bot run</c>            (console version) start the bot right in the terminal');
  line('<d>steps: 1) create a bot with @BotFather and copy the token  2) bot token &lt;TOKEN&gt;  3) nullpoint bot run on PC or Termux</d>');
  line('<d>in Telegram: /start asks for language, then inline buttons: create, supercomputer, status, help</d>');
}

function asciiTable(headers, rows) {
  const widths = headers.map((h, i) => Math.max(String(h).length, ...rows.map((r) => String(r[i]).length)));
  const sep = '+' + widths.map((w) => '-'.repeat(w + 2)).join('+') + '+';
  const fmt = (r) => '| ' + r.map((c, i) => String(c).padEnd(widths[i])).join(' | ') + ' |';
  return [sep, fmt(headers), sep, ...rows.map(fmt), sep];
}

function breachRng(ip) {
  return mulberry32(hashStr('breach:' + ip + ':' + dayKey()));
}

function breachHashes(ip) {
  const rng = breachRng(ip);
  const b1 = bcryptHash(rng);
  const b2 = bcryptHash(rng);
  const a1 = argonHash(rng);
  const tok1 = randChars(rng, '0123456789abcdef', 64);
  const tok2 = randChars(rng, '0123456789abcdef', 64);
  const port = intRng(rng, 48000, 58000);
  return { rng, b1, b2, a1, tok1, tok2, port };
}

function sqlmapBanner() {
  line('<c>        ___</c>');
  line('<c>       __H__</c>');
  line('<c> ___ ___[(]_____ ___ ___  {1.9.2#stable}</c>');
  line("<c>|_ -| . [,]     | .'| . |</c>");
  line('<c>|___|_  ["]_|_|_|__,|  _|</c>');
  line('<c>      |_|V...       |_|   https://sqlmap.org</c>');
}

function parseUrlHost(u) {
  let s = String(u || '').trim();
  s = s.replace(/^[a-z]+:\/\//i, '');
  return s.split('/')[0].split('?')[0].replace(/:\d+$/, '').replace(/^www\./, '').toLowerCase();
}

function printSqlTables(ip) {
  const h = breachHashes(ip);
  line('Database: nexus_prod');
  line('[7 tables]');
  for (const r of asciiTable(['Tables_in_nexus_prod'], [['api_tokens'], ['audit_log'], ['orders'], ['payments'], ['schema_migrations'], ['sessions'], ['users']])) line(esc(r));
  line("fetching columns for table 'users' in database 'nexus_prod'");
  line('Database: nexus_prod');
  line('Table: users');
  line('[3 entries]');
  for (const r of asciiTable(['id', 'username', 'password_hash', 'role'], [[1, 'admin', h.b1, 'administrator'], [7, 'deploy', h.a1, 'operator'], [12, 'backup', h.b2, 'service']])) line(esc(r));
  line("fetching columns for table 'sessions' in database 'nexus_prod'");
  line('Database: nexus_prod');
  line('Table: sessions');
  line('[2 entries]');
  for (const r of asciiTable(['id', 'user_id', 'session_token', 'ip_addr', 'expires_at'], [[4181, 1, h.tok1, '10.10.14.88', '2027-01-07 09:14:22'], [4196, 7, h.tok2, '10.10.14.31', '2027-01-07 11:02:47']])) line(esc(r));
  line("fetching columns for table 'orders' in database 'nexus_prod'");
  line('Database: nexus_prod');
  line('Table: orders');
  line('[4 entries]');
  for (const r of asciiTable(['order_id', 'user_id', 'item', 'total_usd', 'status', 'created_at'], [['ORD-88214', 1, 'Nexus Pro Annual', '1188.00', 'paid', '2026-12-19 14:22:08'], ['ORD-88219', 7, 'Nexus API Tier 3', '540.00', 'paid', '2026-12-20 08:41:55'], ['ORD-88226', 12, 'Nexus Backup Addon', '96.00', 'pending', '2026-12-22 17:03:19'], ['ORD-88231', 1, 'Nexus Pro Monthly', '99.00', 'refunded', '2026-12-23 21:16:40']])) line(esc(r));
}

async function cmdSqlmap(ctx, rest) {
  const toks = rest.split(/\s+/).filter(Boolean);
  let url = '';
  let mode = 'detect';
  for (let i = 0; i < toks.length; i++) {
    const t = toks[i];
    if (t === '-u' || t === '--url') {
      url = toks[++i] || '';
      if (!url) {
        line('sqlmap: error: option requires an argument: ' + t);
        line('<y>[!]</y> usage: sqlmap -u &lt;url&gt; [--dbs] [--dump] [--batch] [--level=N] [--risk=N]');
        cue('err');
        return;
      }
      continue;
    }
    if (t.startsWith('--url=')) {
      url = t.slice(6);
      continue;
    }
    if (t === '--dbs') { mode = 'dbs'; continue; }
    if (t === '--dump' || t === '--dump-all') { mode = 'dump'; continue; }
    if (t === '--tables') { mode = 'tables'; continue; }
    if (['--batch', '--random-agent', '--smart', '--current-db', '--current-user', '--passwords', '--os-shell', '--privileges', '--schema'].includes(t)) continue;
    if (t.startsWith('--') && !t.includes('=')) {
      if (['--threads', '--level', '--risk', '--data', '--cookie', '--tamper', '--technique', '-D', '-T', '-p'].includes(t)) { i++; continue; }
      if (/^--(threads|level|risk|data|cookie|tamper|technique|dbms|os|db)=/.test(t) || t === '-D' || t === '-T') continue;
      line(`sqlmap: error: no such option: ${esc(t)}`);
      line('Usage: sqlmap [options]');
      cue('err');
      return;
    }
    if (['-D', '-T', '-p'].includes(t)) { i++; continue; }
    if (t.startsWith('-')) {
      line(`sqlmap: error: no such option: ${esc(t)}`);
      line('Usage: sqlmap [options]');
      cue('err');
      return;
    }
  }
  if (!url) {
    line('<y>[!]</y> usage: sqlmap -u &lt;url&gt; [--dbs] [--dump] [--batch] [--level=N] [--risk=N]');
    cue('err');
    return;
  }
  const rawHost = parseUrlHost(url);
  const dom = parseDomain(rawHost);
  const site = dom ? lookupSite(dom) : null;
  const targetIp = isIPv4(rawHost) ? rawHost : (rawHost === state.target.host ? state.target.ip : null);
  const hprof = targetIp ? hostProfile(targetIp) : null;
  line('<d>[!] legal disclaimer: Usage of sqlmap for attacking targets without prior mutual consent is illegal.</d>');
  await ctx.wait(180 + Math.random() * 160);
  sqlmapBanner();
  await ctx.wait(200 + Math.random() * 180);
  line(`<g>[*]</g> starting @ ${nowTime()} /${dateSlash()}/`);
  await ctx.wait(220 + Math.random() * 200);
  line(`<g>[INFO]</g> testing connection to the target URL`);
  await ctx.wait(240 + Math.random() * 200);
  if ((targetIp && hprof.down) || (!targetIp && !site)) {
    line('<y>WARNING</y> target is not reachable, retrying once in 2s ...');
    await ctx.wait(1200 + Math.random() * 400);
    line(`<r>CRITICAL</r> connection timed out to the target URL`);
    line(`<g>[*]</g> ending @ ${nowTime()} /${dateSlash()}/`);
    cue('err');
    blank();
    return;
  }
  const osLine = hprof ? `${hprof.distro.osline} (${hprof.distro.name.split(' ')[0].toLowerCase()})` : 'Ubuntu 22.04 (jammy)';
  const webTech = hprof ? `${hprof.distro.web.split(' ')[0]} 3ubuntu0.6, PHP 8.1.2` : 'nginx 1.24.0, PHP 8.2.13';
  line('<g>[INFO]</g> testing if GET parameter \'id\' is dynamic');
  await ctx.wait(260 + Math.random() * 220);
  line('<g>[INFO]</g> GET parameter \'id\' appears to be \'MySQL &gt;= 5.0.12 AND time-based blind\' injectable');
  await ctx.wait(220 + Math.random() * 200);
  line('---');
  line('Parameter: id (GET)');
  line('    Type: boolean-based blind');
  line('    Title: AND boolean-based blind - WHERE or HAVING clause');
  line('    Payload: id=1 AND 4821=4821');
  line('---');
  line('<g>[INFO]</g> the back-end DBMS is MySQL');
  line(`web server operating system: Linux ${osLine}`);
  line(`web application technology: ${webTech}`);
  line('back-end DBMS: MySQL &gt;= 8.0.35');
  await ctx.wait(220 + Math.random() * 200);
  if (mode === 'dbs') {
    line('<g>[INFO]</g> fetching database names');
    line('available databases [5]:');
    for (const db of ['information_schema', 'mysql', 'performance_schema', 'sys']) line(`<g>[*]</g> ${db}`);
    line('<g>[*]</g> <w>nexus_prod</w>');
    await ctx.wait(220 + Math.random() * 200);
  } else if (mode === 'tables') {
    line('<g>[INFO]</g> fetching tables for database: nexus_prod');
    line('Database: nexus_prod');
    line('[7 tables]');
    for (const r of asciiTable(['Tables_in_nexus_prod'], [['api_tokens'], ['audit_log'], ['orders'], ['payments'], ['schema_migrations'], ['sessions'], ['users']])) line(esc(r));
    await ctx.wait(200 + Math.random() * 200);
  } else if (mode === 'dump') {
    line('<g>[INFO]</g> fetching tables for database: nexus_prod');
    printSqlTables(targetIp || state.target.ip);
    await ctx.wait(220 + Math.random() * 200);
  }
  line(`<g>[*]</g> ending @ ${nowTime()} /${dateSlash()}/`);
  cue('ok');
  blank();
}

const HYDRA_USAGE = 'Usage: hydra [[[-l LOGIN|-L FILE] [-p PASS|-P FILE]] | [-C FILE]] [-e nsr] [-o FILE] [-t TASKS] [-M FILE [-T TASKS]] [-w TIME] [-W TIME] [-f] [-s PORT] [-S] [-vV] [-d] [-O FILE] [-q] server service [OPT]';

async function cmdHydra(ctx, rest) {
  const toks = rest.split(/\s+/).filter(Boolean);
  let login = 'admin';
  let passlist = 'rockyou.txt';
  let tasks = 4;
  let port = 22;
  let fixedPass = '';
  const pos = [];
  const want = ['-l', '-L', '-p', '-P', '-t', '-s', '-o', '-w', '-e'];
  const plain = ['-V', '-v', '-Vv', '-f', '-I', '-q', '-S', '-d', '-u'];
  for (let i = 0; i < toks.length; i++) {
    const t = toks[i];
    if (t.startsWith('-') && !want.includes(t) && !plain.includes(t)) {
      line(`[ERROR] Unknown option: ${esc(t)}`);
      line(HYDRA_USAGE);
      cue('err');
      return;
    }
    if (want.includes(t)) {
      const v = toks[++i];
      if (v === undefined) {
        line(`[ERROR] Option ${esc(t)} requires an argument`);
        line(HYDRA_USAGE);
        cue('err');
        return;
      }
      if (t === '-l') login = v;
      else if (t === '-p') fixedPass = v;
      else if (t === '-L' || t === '-P') passlist = v.split('/').pop();
      else if (t === '-t') tasks = Math.max(1, Math.min(64, Number(v) || 4));
      else if (t === '-s') port = Number(v) || 22;
      continue;
    }
    if (t.startsWith('-')) continue;
    pos.push(t);
  }
  let ip = '';
  let service = '';
  if (pos.length === 1 && pos[0].includes('://')) {
    const cut = pos[0].split('://');
    service = cut[0];
    ip = cut[1].split('/')[0].replace(/:\d+$/, '');
    const pm = /:(\d+)/.exec(cut[1]);
    if (pm) port = Number(pm[1]);
  } else if (pos.length >= 2) {
    ip = pos[0];
    service = pos[1].toLowerCase();
  } else {
    line('[ERROR] Not enough arguments, target and service required');
    line(HYDRA_USAGE);
    cue('err');
    return;
  }
  if (service !== 'ssh') {
    line(`[ERROR] Unknown service: ${esc(service)}`);
    line(HYDRA_USAGE);
    cue('err');
    return;
  }
  if (ip === state.target.host) ip = state.target.ip;
  if (!isIPv4(ip)) {
    line(`[ERROR] could not resolve host: ${esc(ip)}`);
    cue('err');
    return;
  }
  const prof = hostProfile(ip);
  line('<c>Hydra v9.5 (c) 2023 by van Hauser/THC &amp; David Maciejak - Please do not use in military or secret service organizations, or for illegal purposes (this is non-binding, these *** ignore laws and ethics anyway).</c>');
  line('');
  await ctx.wait(160 + Math.random() * 140);
  line(`Hydra (https://github.com/vanhauser-thc/thc-hydra) starting at ${nowDate()}:${nowTime().slice(6)}`);
  line('<y>[WARNING] Restorefile (you have 10 seconds to abort... (use option -I to skip waiting)) from a previous session found, to prevent overwriting, ./hydra.restore</y>');
  await ctx.wait(800 + Math.random() * 420);
  line(`[DATA] max ${tasks} tasks per 1 server, overall ${tasks} tasks, 14344399 login tries (l:1/p:14344399), ~${Math.round(14344399 / tasks)} tries per task`);
  line(`[DATA] attacking ssh://${ip}:${port}/`);
  await ctx.wait(260 + Math.random() * 220);
  if (prof.down) {
    for (const pw of ['123456', 'password', 'admin123']) {
      line(`<r>[ERROR] could not connect to ${ip}:${port} - Connection timed out</r>`);
      line(`<d>[ATTEMPT] target ${ip} - login: "${esc(login)}" - pass: "${pw}" - ${pw.length * 17} of 14344399</d>`);
      await ctx.wait(220 + Math.random() * 180);
    }
    line('<y>[STATUS] 0.00 tries/min, 0 tries in 00:00h, 0 to do in 00:00h, 0 active</y>');
    line('0 of 1 target completed, 0 valid password found');
    line(`Hydra (https://github.com/vanhauser-thc/thc-hydra) finished at ${nowDate()}:${nowTime().slice(6)}`);
    cue('err');
    blank();
    return;
  }
  const rng = breachRng(ip);
  const attempts = ['123456', 'password', 'admin123', 'qwerty', 'letmein', 'nexus2025', 'Welcome1', 'admin@123'];
  let n = 0;
  for (const pw of attempts) {
    n += 8 + Math.floor(rng() * 34);
    line(`<d>[ATTEMPT] target ${ip} - login: "${esc(login)}" - pass: "${esc(pw)}" - ${n} of 14344399</d>`);
    await ctx.wait(70 + Math.random() * 120);
    if (pw === 'qwerty') line('<y>[STATUS] 124.00 tries/min, 124 tries in 00:01h, 14344275 to do in 1927:08h, 4 active</y>');
    if (pw === 'letmein') {
      line(`<r>[ERROR] could not connect to ${ip}:${port} - Connection refused, retrying in 2s</r>`);
      await ctx.wait(600 + Math.random() * 260);
    }
  }
  const found = fixedPass || 'N3xus@2026!';
  line('<y>[STATUS] 612.00 tries/min, 612 tries in 00:02h, 14343787 to do in 390:37h, 4 active</y>');
  await ctx.wait(240 + Math.random() * 200);
  line(`<g>[${port}][ssh]</g> host: ${ip}   login: <w>${esc(login)}</w>   password: <w>${esc(found)}</w>`);
  await ctx.wait(160 + Math.random() * 140);
  state.cred = { user: login, password: found };
  saveSession();
  line('<g>1 of 1 target successfully completed, 1 valid password found</g>');
  line(`Hydra (https://github.com/vanhauser-thc/thc-hydra) finished at ${nowDate()}:${nowTime().slice(6)}   wordlist: ${esc(passlist)}`);
  cue('ok');
  blank();
}

const MSF_MODULES = {
  'exploit/linux/http/nexus_upload_rce': { date: '2025-11-18', rank: 'excellent', check: 'Yes', desc: 'Nexus Web Portal 4.x Unauthenticated File Upload RCE' },
  'auxiliary/scanner/ssh/ssh_login': { date: '2011-05-23', rank: 'normal', check: 'No', desc: 'SSH Login Check Scanner' },
  'exploit/multi/handler': { date: '2006-08-21', rank: 'manual', check: 'No', desc: 'Generic Payload Handler' },
  'post/linux/gather/enum_system': { date: '2011-01-01', rank: 'normal', check: 'No', desc: 'Linux System Information Discovery' },
};

async function msfBanner(ctx) {
  line('<c>       =[ metasploit v6.4.57-dev                          ]</c>');
  line('<c>+ -- --=[ 2503 exploits - 1289 auxiliary - 432 post       ]</c>');
  line('<c>+ -- --=[ 1461 payloads - 47 encoders - 11 nops           ]</c>');
  line('<c>+ -- --=[ 9 evasion                                       ]</c>');
  blank();
  await ctx.wait(220 + Math.random() * 200);
}

function normModule(name) {
  let n = String(name || '').trim();
  if (!n) return '';
  if (!n.includes('/')) n = 'exploit/' + n;
  if (!/^(exploit|auxiliary|post|payload)\//.test(n)) n = 'exploit/' + n;
  return n;
}

async function cmdMsfconsole(ctx, rest) {
  let script = null;
  let scan = rest;
  const xm = /(?:^|\s)-x\s+(?:"([^"]*)"|'([^']*)'|(\S+))/.exec(rest);
  if (xm) {
    script = xm[1] !== undefined ? xm[1] : xm[2] !== undefined ? xm[2] : xm[3];
    scan = rest.replace(xm[0], ' ').trim();
  } else if (/(?:^|\s)-x(?:\s|$)/.test(rest)) {
    line('[-] Missing argument for -x');
    cue('err');
    return;
  }
  const toks = scan.split(/\s+/).filter(Boolean);
  for (let i = 0; i < toks.length; i++) {
    const t = toks[i];
    if (t === '-q') continue;
    if (t === '-n' || t === '-r') {
      i++;
      continue;
    }
    line(`[-] Unknown option: ${esc(t)}`);
    line('Usage: msfconsole [-h] [-v] [-q] [-x <commands>]');
    cue('err');
    return;
  }
  await msfBanner(ctx);
  state.mode = { type: 'msf', module: null, opts: {} };
  saveSession();
  if (script !== null) {
    const cmds = script.split(';').map((s) => s.trim()).filter(Boolean);
    for (const c of cmds) {
      line(promptSpec().sign + esc(c));
      await handleModeInput(ctx, c);
      await ctx.wait(70 + Math.random() * 110);
    }
    state.mode = null;
    blank();
  }
}

async function handleModeInput(ctx, raw) {
  const m = state.mode;
  if (!m) return;
  if (m.type === 'msf') return handleMsf(ctx, raw);
  if (m.type === 'meterpreter') return handleMeterpreter(ctx, raw);
  if (m.type === 'sh') return handleVictimSh(ctx, raw);
  if (m.type === 'ssh') return handleSsh(ctx, raw);
}

async function handleMsf(ctx, raw) {
  const parts = raw.trim().split(/\s+/).filter(Boolean);
  const cmd = (parts[0] || '').toLowerCase();
  const m = state.mode;
  if (!m || m.type !== 'msf') return;
  if (!m.opts) m.opts = {};
  if (!cmd) return;
  if (cmd === 'help' || cmd === '?') {
    line('Core Commands');
    line('=============');
    line('    Command        Description');
    line('    -------        -----------');
    line('    back           Move back from the current context');
    line('    check          Check if a target is vulnerable');
    line('    exploit        Run the selected module (alias: run)');
    line('    search         Search module names and descriptions');
    line('    sessions       List or interact with sessions');
    line('    set            Set a module option');
    line('    show options   Show module options');
    line('    use            Select a module by name');
    line('    exit           Exit msfconsole');
    return;
  }
  if (cmd === 'search') {
    const term = parts.slice(1).join(' ').toLowerCase();
    const rows = Object.entries(MSF_MODULES).filter(([k, v]) => !term || (k + ' ' + v.desc).toLowerCase().includes(term) || term.split(/\s+/).every((w) => (k + ' ' + v.desc).toLowerCase().includes(w)));
    line('Matching Modules');
    line('================');
    blank();
    if (rows.length) {
      line('   #  Name                                                   Disclosure Date  Rank       Check  Description');
      line('   -  ----                                                   ---------------  ----       -----  -----------');
      rows.forEach(([k, v], i) => line(`${String(i).padStart(4, ' ')}  ${pad(k, 54)} ${pad(v.date, 16)} ${pad(v.rank, 10)} ${pad(v.check, 6)} ${v.desc}`));
    }
    blank();
    line('Interact with a module by name or search term: set NAME to the module name or search term.');
    return;
  }
  if (cmd === 'use') {
    const mod = normModule(parts[1] || '');
    if (!mod || !MSF_MODULES[mod]) {
      line(`[-] Failed to load module: ${esc(parts[1] || '')}`);
      return;
    }
    m.module = mod;
    if (mod.startsWith('exploit/')) line('[*] No payload configured, defaulting to cmd/unix/python/meterpreter/reverse_tcp');
    if (mod.includes('nexus') && !m.opts.RPORT) m.opts.RPORT = '8080';
    return;
  }
  if (cmd === 'show' && (parts[1] === 'options' || parts[1] === 'advanced')) {
    if (!m.module) {
      line("[-] You must 'use' a module first.");
      return;
    }
    blank();
    line(`Module options (${m.module}):`);
    blank();
    line('   Name       Current Setting  Required  Description');
    line('   ----       ---------------  --------  -----------');
    line(`   ${pad('RHOSTS', 11)}${pad(m.opts.RHOSTS || '', 17)}${pad('yes', 10)}The target host(s)`);
    if (m.module.includes('nexus')) {
      line(`   ${pad('RPORT', 11)}${pad(m.opts.RPORT || '', 17)}${pad('yes', 10)}The target port (TCP)`);
      line(`   ${pad('TARGETURI', 11)}${pad('/', 17)}${pad('yes', 10)}The base path to the Nexus web portal`);
      line(`   ${pad('SSL', 11)}${pad('false', 17)}${pad('no', 10)}Negotiate SSL/TLS for outgoing connections`);
      blank();
      blank();
      line('Payload options (cmd/unix/python/meterpreter/reverse_tcp):');
      blank();
      line('   Name       Current Setting  Required  Description');
      line('   ----       ---------------  --------  -----------');
    }
    line(`   ${pad('LHOST', 11)}${pad(m.opts.LHOST || '', 17)}${pad('yes', 10)}The listen address (an interface may be specified)`);
    line(`   ${pad('LPORT', 11)}${pad(m.opts.LPORT || '4444', 17)}${pad('yes', 10)}The listen port`);
    return;
  }
  if (cmd === 'set' || cmd === 'setg') {
    if (parts.length < 3) {
      line('[-] Usage: set <option> <value>');
      return;
    }
    const key = parts[1].toUpperCase();
    const val = parts.slice(2).join(' ');
    if ((key === 'RHOSTS' || key === 'LHOST') && !isIPv4(val)) {
      line(`[-] Invalid ${key} value: ${esc(val)}`);
      return;
    }
    if ((key === 'RPORT' || key === 'LPORT') && (!/^\d{1,5}$/.test(val) || Number(val) < 1 || Number(val) > 65535)) {
      line(`[-] Invalid ${key} value: ${esc(val)}`);
      return;
    }
    m.opts[key] = val;
    line(`${key} => ${val}`);
    return;
  }
  if (cmd === 'unset') {
    if (parts[1]) {
      delete m.opts[parts[1].toUpperCase()];
      line(`Unsetting ${parts[1].toUpperCase()}...`);
    }
    return;
  }
  if (cmd === 'check') {
    if (!m.module) {
      line("[-] You must 'use' a module first.");
      return;
    }
    const ip = m.opts.RHOSTS || '';
    if (!ip) {
      line('[-] Msf::OptionValidateError The following options are missing: RHOSTS');
      return;
    }
    const prof = hostProfile(ip);
    await ctx.wait(240 + Math.random() * 200);
    line(`[*] ${ip}:${m.opts.RPORT || 8080} - checking target ...`);
    await ctx.wait(380 + Math.random() * 300);
    if (m.module === 'exploit/linux/http/nexus_upload_rce') {
      line(prof.down ? '[-] Check failed: connection timed out' : '[+] The target appears to be vulnerable. Nexus Upload 4.2.1 detected.');
    } else if (m.module === 'auxiliary/scanner/ssh/ssh_login') {
      line(prof.down ? `[-] ${ip}:22 - Host seems down` : `[+] ${ip}:22 - SSH server version: ${prof.ports.find((p) => p.num === 22).ver}`);
    } else {
      line('[-] Check failed: No check method available for this module');
    }
    return;
  }
  if (cmd === 'run' || cmd === 'exploit' || cmd === 'rexploit') {
    await msfExploit(ctx);
    return;
  }
  if (cmd === 'sessions') {
    await msfSessions(ctx, parts);
    return;
  }
  if (cmd === 'banner') {
    await msfBanner(ctx);
    return;
  }
  if (cmd === 'back') {
    m.module = null;
    return;
  }
  if (cmd === 'exit' || cmd === 'quit') {
    state.mode = null;
    saveSession();
    return;
  }
  line(`[-] Unknown command: ${esc(raw.trim())}.`);
}

function nextSessionId() {
  let id = 1;
  for (const s of state.sessions) if (s.id >= id) id = s.id + 1;
  return id;
}

async function msfExploit(ctx) {
  const m = state.mode;
  if (!m || m.type !== 'msf') return;
  if (!m.module) {
    line("[-] You must 'use' a module first.");
    return;
  }
  if (!m.opts.RHOSTS) {
    line('[-] Msf::OptionValidateError The following options are missing: RHOSTS');
    return;
  }
  const ip = m.opts.RHOSTS;
  const rport = Number(m.opts.RPORT || 8080);
  const host = ip === state.target.ip ? state.target.host : autoHost(ip);
  const prof = hostProfile(ip);
  if (m.module === 'exploit/linux/http/nexus_upload_rce') {
    if (prof.down) {
      line(`[*] ${ip}:${rport} - checking target ...`);
      await ctx.wait(360);
      line('[-] Exploit aborted due to failure: unreachable - connection timed out');
      return;
    }
    line(`[*] Started reverse TCP handler on ${m.opts.LHOST || TUN_IP}:${m.opts.LPORT || 4444}`);
    await ctx.wait(280 + Math.random() * 220);
    line('[*] Running automatic check ("set AutoCheck false" to disable)');
    await ctx.wait(320 + Math.random() * 260);
    line('[+] The target is vulnerable.');
    line('[*] Uploading payload to /uploads/tmp_8f3a2c.jsp ...');
    await ctx.wait(420 + Math.random() * 320);
    line(`[!] connection timed out on ${ip}:${rport}, retrying in 2s ...`);
    await ctx.wait(800 + Math.random() * 360);
    line('[*] Triggering payload...');
    await ctx.wait(320 + Math.random() * 260);
    line(`[*] Sending stage (24772 bytes) to ${ip}`);
    await ctx.wait(460 + Math.random() * 300);
    const sid = nextSessionId();
    const rng = breachRng(ip);
    const sport = 40000 + Math.floor(rng() * 19000);
    line(`[*] Meterpreter session ${sid} opened (${TUN_IP}:4444 -> ${ip}:${sport}) at ${nowDate()}:${nowTime().slice(6)}`);
    state.sessions.push({ id: sid, type: 'meterpreter', ip, host, port: sport, root: false, user: 'www-data' });
    state.pwned = true;
    if (!state.cred) state.cred = { user: 'admin', password: 'N3xus@2026!' };
    addNode(host, ip, 'shell session', 'owned');
    saveSession();
    cue('ok');
    return;
  }
  if (m.module === 'exploit/multi/handler') {
    line(`[*] Started reverse TCP handler on ${m.opts.LHOST || TUN_IP}:${m.opts.LPORT || 4444}`);
    await ctx.wait(280 + Math.random() * 220);
    line('[*] Starting the payload handler...');
    return;
  }
  if (m.module === 'auxiliary/scanner/ssh/ssh_login') {
    if (prof.down) {
      line(`[-] ${ip}:22 - Host seems down`);
      return;
    }
    line(`[*] ${ip}:22 - Starting SSH Login scan`);
    await ctx.wait(320 + Math.random() * 220);
    line(`[+] ${ip}:22 - Success: 'admin:N3xus@2026!' 'uid=0(root) gid=0(root) groups=0(root) Linux ${host} 5.15.0-91-generic'`);
    state.cred = { user: 'admin', password: 'N3xus@2026!' };
    saveSession();
    line('[*] Scanned 1 of 1 hosts (100% complete)');
    line('[*] Auxiliary module execution completed');
    return;
  }
  if (m.module === 'post/linux/gather/enum_system') {
    if (!state.sessions.length) {
      line('[-] Post failed: No sessions to run against.');
      return;
    }
    line(`[*] Running module against ${host}`);
    await ctx.wait(200);
    line(`[+] Hostname: ${host}`);
    line(`[+] OS: Linux ${prof.distro ? prof.distro.osline : 'Ubuntu 22.04'}`);
    line('[+] Users: admin, deploy, backup');
    line('[+] Cron entries: 4');
    line(`[+] Network interfaces: eth0 ${ip}`);
    line('[*] Post module execution completed');
    return;
  }
  line(`[-] Exploit failed [not compatible]: ${ip}`);
}

async function msfSessions(ctx, parts) {
  const m = state.mode;
  const idx = parts.indexOf('-i');
  if (idx !== -1) {
    const id = Number(parts[idx + 1] || '');
    const s = state.sessions.find((x) => x.id === id) || state.sessions[0];
    if (!s) {
      line(`[-] Invalid session identifier: ${esc(parts[idx + 1] || '')}`);
      return;
    }
    line(`[*] Starting interaction with ${s.id}...`);
    blank();
    state.mode = { type: 'meterpreter', sid: s.id, root: !!s.root, ip: s.ip, host: s.host, port: s.port, msf: { module: m.module || 'exploit/linux/http/nexus_upload_rce', opts: { ...(m.opts || {}) } } };
    return;
  }
  const kIdx = parts.indexOf('-k');
  if (kIdx !== -1) {
    const id = Number(parts[kIdx + 1] || '');
    const s = state.sessions.find((x) => x.id === id);
    if (!s) {
      line(`[-] Invalid session identifier: ${esc(parts[kIdx + 1] || '')}`);
      return;
    }
    state.sessions = state.sessions.filter((x) => x.id !== id);
    line(`[*] ${s.ip} - Meterpreter session ${s.id} closed.  Reason: User exit`);
    saveSession();
    return;
  }
  if (!state.sessions.length) {
    line('There are no sessions to interact with.');
    return;
  }
  line('Active sessions');
  line('===============');
  blank();
  line('  Id  Name  Type                     Information                          Connection');
  line('  --  ----  ----                     -----------                          ----------');
  for (const s of state.sessions) {
    line(`  ${pad(s.id, 4)}${pad('', 6)}meterpreter python/linux   ${pad((s.root ? 'root' : 'www-data') + ' @ ' + s.host + ' (' + s.ip + ')', 38)} ${TUN_IP}:4444 -> ${s.ip}:${s.port} (via exploit)`);
  }
}

function msfReturnState(m) {
  return { type: 'msf', module: (m.msf && m.msf.module) || 'exploit/linux/http/nexus_upload_rce', opts: (m.msf && m.msf.opts) || { RHOSTS: m.ip, RPORT: '8080' } };
}

async function handleMeterpreter(ctx, raw) {
  const parts = raw.trim().split(/\s+/).filter(Boolean);
  const cmd = (parts[0] || '').toLowerCase();
  const m = state.mode;
  if (!m || m.type !== 'meterpreter') return;
  const sess = state.sessions.find((s) => s.id === m.sid);
  const setRoot = () => { if (sess) sess.root = !!m.root; };
  if (!cmd) return;
  if (cmd === 'help' || cmd === '?') {
    line('Core Commands');
    line('=============');
    line('    Command        Description');
    line('    -------        -----------');
    line('    background     Backgrounds the current session');
    line('    download       Download a file from the target');
    line('    exit           Terminate the meterpreter session');
    line('    getsystem      Attempt to elevate your privilege');
    line('    getuid         Get the user that the server is running as');
    line('    hashdump       Dumps the contents of the SAM database or shadow file');
    line('    ls             List files in the current directory');
    line('    ps             List running processes');
    line('    screenshot     Grab a screenshot of the interactive desktop');
    line('    shell          Drop into a system command shell');
    line('    sysinfo        Gets information about the remote system');
    return;
  }
  if (cmd === 'sysinfo') {
    const prof = hostProfile(m.ip);
    line(`Computer        : ${m.host}`);
    line(`OS              : ${prof.distro ? prof.distro.osline : 'Ubuntu 22.04 (Linux 5.15.0-91-generic)'}`);
    line('Architecture    : x64');
    line('Language        : en_US');
    line('Domain          : WORKGROUP');
    line('Logged On Users : 3');
    line('Meterpreter     : python/linux');
    return;
  }
  if (cmd === 'getuid') {
    line(`Server username: ${m.root ? 'root' : 'www-data'}`);
    return;
  }
  if (cmd === 'getsystem') {
    if (m.root) {
      line('[-] Already running as root');
    } else {
      m.root = true;
      setRoot();
      line('...got system via technique 1 (Named Pipe Impersonation (In Memory/Admin)).');
      saveSession();
    }
    return;
  }
  if (cmd === 'ls' || cmd === 'dir') {
    line(`Listing: ${parts[1] || '/var/www/html'}`);
    line('=============');
    blank();
    line('Mode              Size  Type  Last modified              Name');
    line('----              ----  ----  -------------              ----');
    line('100644/rw-r--r--  1654  fil   2026-11-02 09:14:22 -0500  index.php');
    line('100644/rw-r--r--  8821  fil   2026-12-18 16:03:41 -0500  login.php');
    line('100644/rw-r--r--  1204  fil   2026-10-27 11:41:07 -0500  config.php');
    line('40755/rwxr-xr-x    4096  dir   2026-12-20 08:22:15 -0500  uploads');
    line('40700/rwx------    4096  dir   2026-12-23 23:11:09 -0500  backup');
    return;
  }
  if (cmd === 'ps' || cmd === 'pslist') {
    line(' PID   PPID  Name          Arch  Session  User          Path');
    line(' ---   ----  ----          ----  -------  ----          ----');
    line(' 1     0     systemd        x64   0        root          /sbin/init');
    line(' 812   1     sshd           x64   0        root          /usr/sbin/sshd');
    line(' 917   1     nginx          x64   0        www-data      /usr/sbin/nginx');
    line(' 942   1     mysqld         x64   0        mysql         /usr/sbin/mysqld');
    line(' 1204  1     php-fpm7.4     x64   0        www-data      /usr/sbin/php-fpm7.4');
    line(' 48213 1204  tmp_8f3a2c.jsp x64   0        www-data      /var/www/html/uploads/tmp_8f3a2c.jsp');
    return;
  }
  if (cmd === 'hashdump') {
    line('admin:$6$tK9xQ2mR$Yb8xQ2vN5cJ7wK1pD4sA6fG9hM3zC0eR7uT2iO5pL8kF1nX:1000:1000:admin:/home/admin:/bin/bash');
    line('deploy:$6$pW4mR7vT$9cK2xL5nQ8wJ3fH6dA1sG4zB7vC0eM9uR2tY5iP8oN1kD:1001:1001:deploy:/home/deploy:/bin/bash');
    line('backup:$6$zL2cV8nB$3fH6dA1sG4zB7vC0eM9uR2tY5iP8oN1kD4wJ7fH6dA1sG:1002:1002:backup:/home/backup:/usr/sbin/nologin');
    return;
  }
  if (cmd === 'screenshot') {
    line(`[+] Screenshot saved to: /root/loot/desktop_${stampCompact()}.jpeg`);
    return;
  }
  if (cmd === 'download') {
    const remote = parts[1] || '/srv/backup/nexus_prod_2026.sql.gz';
    const base = remote.split('/').pop();
    const dest = parts[2] ? (/\/$/.test(parts[2]) ? parts[2] + base : parts[2]) : '/root/loot/' + base;
    line(`[*] Downloading: ${esc(remote)} -> ${esc(dest)}`);
    const row = line('');
    const totalSteps = 42;
    for (let step = 0; step <= totalSteps; step++) {
      let p;
      if (step < 24) p = (step / 24) * 0.98;
      else if (step < 34) p = 0.98 + Math.sin(step) * 0.001;
      else p = 0.98 + ((step - 34) / (totalSteps - 34)) * 0.02;
      const speed = (2.2 + Math.sin(step / 3) * 0.6 + (step >= 24 && step < 34 ? -1.2 : 0)).toFixed(1);
      const eta = Math.max(0, Math.ceil((totalSteps - step) * 0.1));
      row.innerHTML = `<b>[*]</b> Downloaded ${(LOOT_MIB * p).toFixed(2)} MiB of 1.20 GiB (${(p * 100).toFixed(1)}%)  ${speed} MB/s  eta 0:0${Math.min(9, eta)}${step >= 24 && step < 34 ? '  <d>retrying chunk 19482...</d>' : ''}`;
      scrollBottom();
      await ctx.wait(30 + Math.random() * 40);
    }
    line(`<g>[+]</g> download   : ${esc(remote)} -> ${esc(dest)}`);
    state.downloaded.push(base);
    saveSession();
    return;
  }
  if (cmd === 'shell') {
    line('Process 48213 created.');
    line('Channel 1 created.');
    state.mode = { type: 'sh', root: !!m.root, sid: m.sid, ip: m.ip, host: m.host, port: m.port, msf: m.msf };
    await ctx.wait(200);
    return;
  }
  if (cmd === 'background' || cmd === 'bg') {
    line(`[*] Backgrounding session ${m.sid}...`);
    state.mode = msfReturnState(m);
    saveSession();
    return;
  }
  if (cmd === 'exit' || cmd === 'quit') {
    line(`[*] Shutting down session ${m.sid} ...`);
    await ctx.wait(160);
    line(`[*] ${m.ip} - Meterpreter session ${m.sid} closed.  Reason: User exit`);
    state.sessions = state.sessions.filter((s) => s.id !== m.sid);
    state.mode = msfReturnState(m);
    saveSession();
    return;
  }
  if (cmd === 'ipconfig' || cmd === 'ifconfig') {
    line('Interface  eth0');
    line('============');
    line(`IPv4 Address : ${m.ip}`);
    line('Netmask      : 255.255.255.0');
    line('MAC Address  : 00:0c:29:6f:4b:1d');
    return;
  }
  if (cmd === 'cat') {
    if (parts[1] === '/etc/passwd') {
      line('root:x:0:0:root:/root:/bin/bash');
      line('daemon:x:1:1:daemon:/usr/sbin:/usr/sbin/nologin');
      line('www-data:x:33:33:www-data:/var/www:/usr/sbin/nologin');
      line('admin:x:1000:1000:admin:/home/admin:/bin/bash');
      line('deploy:x:1001:1001:deploy:/home/deploy:/bin/bash');
      line('backup:x:1002:1002:backup:/home/backup:/usr/sbin/nologin');
    } else {
      line(`cat: ${esc(parts[1] || '')}: No such file or directory`);
    }
    return;
  }
  line(`[-] Unknown command: ${esc(cmd)}.`);
}

async function handleVictimSh(ctx, raw) {
  const m = state.mode;
  if (!m || m.type !== 'sh') return;
  const parts = raw.trim().split(/\s+/).filter(Boolean);
  const cmd = (parts[0] || '').toLowerCase();
  const root = !!m.root;
  if (!cmd) return;
  if (cmd === 'exit' || cmd === 'quit') {
    line('exit');
    state.mode = { type: 'meterpreter', sid: m.sid, root, ip: m.ip, host: m.host, port: m.port, msf: m.msf };
    saveSession();
    return;
  }
  if (cmd === 'whoami') { line(root ? 'root' : 'www-data'); return; }
  if (cmd === 'id') { line(root ? 'uid=0(root) gid=0(root) groups=0(root)' : 'uid=33(www-data) gid=33(www-data) groups=33(www-data)'); return; }
  if (cmd === 'pwd') { line('/var/www/html'); return; }
  if (cmd === 'hostname') { line(state.target.host); return; }
  if (cmd === 'ls') { line('backup  config.php  index.php  login.php  uploads'); return; }
  if (cmd === 'cat') {
    const f = parts[1] || '';
    if (f === '/etc/hostname') { line(state.target.host); return; }
    if (f === 'config.php') {
      line('&lt;?php');
      line("define('DB_HOST', '127.0.0.1');");
      line("define('DB_NAME', 'nexus_prod');");
      line("define('DB_USER', 'nexus_app');");
      line("define('DB_PASS', '***');");
      return;
    }
    line(`cat: ${esc(f)}: No such file or directory`);
    return;
  }
  line(`sh: 1: ${esc(cmd)}: not found`);
}

async function cmdSsh(ctx, rest) {
  const toks = rest.split(/\s+/).filter(Boolean);
  let dest = '';
  for (let i = 0; i < toks.length; i++) {
    const t = toks[i];
    if (t === '-p') {
      i++;
      continue;
    }
    if (/^-[46AaCfGgKkMNnqsTtVvXxYy]+$/.test(t)) continue;
    if (t.startsWith('-')) {
      line(`unknown option -- ${esc(t.slice(1))}`);
      line('usage: ssh [-p port] [user@]hostname [command]');
      cue('err');
      return;
    }
    if (!dest) dest = t;
  }
  if (!dest) {
    line('usage: ssh [-p port] [user@]hostname [command]');
    cue('err');
    return;
  }
  let user = 'admin';
  let host = dest;
  const at = dest.indexOf('@');
  if (at !== -1) {
    user = dest.slice(0, at) || 'admin';
    host = dest.slice(at + 1);
  }
  let ip = null;
  let isTarget = false;
  if (isIPv4(host)) {
    ip = host;
    isTarget = ip === state.target.ip;
  } else if (host === state.target.host) {
    ip = state.target.ip;
    isTarget = true;
  }
  if (!ip) {
    line(`ssh: Could not resolve hostname ${esc(host)}: Name or service not known`);
    cue('err');
    return;
  }
  if (!isTarget) {
    line(`ssh: connect to host ${esc(host)} port 22: Connection refused`);
    cue('err');
    return;
  }
  const prof = hostProfile(ip);
  if (prof.down) {
    line(`ssh: connect to host ${esc(ip)} port 22: Connection timed out`);
    cue('err');
    return;
  }
  line(`${esc(user)}@${esc(host)}'s password: `);
  await ctx.wait(480 + Math.random() * 320);
  const ok = state.pwned || (state.cred && state.cred.user === user);
  if (!ok) {
    line('Permission denied, please try again.');
    await ctx.wait(460 + Math.random() * 300);
    line(`${esc(user)}@${esc(ip)}: Permission denied (publickey,password).`);
    cue('err');
    blank();
    return;
  }
  const d = prof.distro || HOST_DISTROS[0];
  await ctx.wait(160);
  line(`Welcome to ${d.osline} (GNU/Linux ${d.kernel} x86_64)`);
  blank();
  line(' * Documentation:  https://help.ubuntu.com');
  line(' * Management:     https://landscape.canonical.com');
  line(' * Support:        https://ubuntu.com/pro');
  blank();
  line(`Last login: ${loginStamp(new Date())} from ${LOCAL_IP}`);
  state.mode = { type: 'ssh', user, root: false, ip, host };
  saveSession();
}

async function handleSsh(ctx, raw) {
  const m = state.mode;
  if (!m || m.type !== 'ssh') return;
  const parts = raw.trim().split(/\s+/).filter(Boolean);
  const cmd = (parts[0] || '').toLowerCase();
  const prof = hostProfile(m.ip);
  const d = prof.distro || HOST_DISTROS[0];
  const root = !!m.root;
  if (!cmd) return;
  if (cmd === 'exit' || cmd === 'quit' || cmd === 'logout') {
    if (root) {
      m.root = false;
      saveSession();
      return;
    }
    line('logout');
    await ctx.wait(100);
    line(`Connection to ${m.ip} closed.`);
    state.mode = null;
    saveSession();
    return;
  }
  if (cmd === 'clear') {
    output.innerHTML = '';
    return;
  }
  if (cmd === 'whoami') { line(root ? 'root' : m.user); return; }
  if (cmd === 'id') { line(root ? 'uid=0(root) gid=0(root) groups=0(root)' : `uid=1000(${m.user}) gid=1000(${m.user}) groups=1000(${m.user}),27(sudo)`); return; }
  if (cmd === 'pwd') { line(root ? '/root' : '/home/' + m.user); return; }
  if (cmd === 'hostname') { line(m.host); return; }
  if (cmd === 'uname') { line(`Linux ${m.host} ${d.kernel} #1 SMP PREEMPT_DYNAMIC ${d.name.includes('Ubuntu') ? 'Ubuntu' : 'Debian'} ${d.kernel} x86_64 GNU/Linux`); return; }
  if (cmd === 'ls') { line(root ? 'backup  loot  notes.txt  scripts  snap  webapp' : 'backup  notes.txt  scripts  webapp'); return; }
  if (cmd === 'history') {
    state.history.slice(-15).forEach((h, i) => line(`${String(i + 1).padStart(5, ' ')}  ${esc(h)}`));
    return;
  }
  if (cmd === 'cat') {
    const f = parts[1] || '';
    if (f === 'notes.txt') {
      line(`target: ${m.host} (${m.ip})`);
      line(`web:    http://${m.ip}/login.php  (POST: user, pass)`);
      line(`ssh:    admin@${m.ip}:22`);
      line('db:     nexus_prod @ mysql 8.0.35');
      line('owner:  Nexus Corp IT  (netops@nexus-corp.local)');
      return;
    }
    if (f === 'backup/nexus_prod_2026.sql.gz') { line('backup/nexus_prod_2026.sql.gz: gzip compressed data, 1.20 GiB'); return; }
    if (f === '/etc/hostname') { line(m.host); return; }
    if (f === '/etc/hosts') {
      line('127.0.0.1 localhost');
      line(`127.0.1.1 ${m.host}`);
      line(`${m.ip} ${m.host} nexus.corp.local`);
      return;
    }
    if (f === '/etc/os-release') {
      line(`PRETTY_NAME="${d.osline}"`);
      line('ID=ubuntu');
      line('VERSION_ID="22.04"');
      return;
    }
    if (f === '/etc/passwd') {
      line('root:x:0:0:root:/root:/bin/bash');
      line('www-data:x:33:33:www-data:/var/www:/usr/sbin/nologin');
      line(`admin:x:1000:1000:admin:/home/admin:/bin/bash`);
      line('deploy:x:1001:1001:deploy:/home/deploy:/bin/bash');
      return;
    }
    line(`cat: ${esc(f)}: No such file or directory`);
    return;
  }
  if (cmd === 'sudo' && ((parts[1] || '') === '-i' || (parts[1] || '') === '-s')) {
    if (root) return;
    line(`[sudo] password for ${esc(m.user)}: `);
    await ctx.wait(340 + Math.random() * 220);
    if (state.pwned || state.cred) {
      m.root = true;
      saveSession();
    } else {
      line('Sorry, try again.');
      await ctx.wait(200);
      line('sudo: 1 incorrect password attempt');
      cue('err');
    }
    return;
  }
  line(`bash: ${esc(cmd)}: command not found`);
}

function siteFacts(domain) {
  const site = lookupSite(domain);
  if (!site) return null;
  const rng = mulberry32(hashStr(domain));
  const int = (a, b) => a + Math.floor(rng() * (b - a + 1));
  const pick = (arr) => arr[Math.floor(rng() * arr.length)];
  const ip = `${pick([104, 172, 45, 91, 185, 138, 151, 193, 213, 77])}.${int(8, 250)}.${int(1, 254)}.${int(2, 253)}`;
  const ipv6 = `2606:4700:${int(1000, 4999).toString(16)}::${int(4096, 65535).toString(16)}:${int(4096, 65535).toString(16)}`;
  const ns1 = pick(['ns1.cloud-dns.net', 'dns1.registrar-servers.com', 'ns1.digitalocean.com', 'ns1.hostinger.com', 'ns1.reg.ru']);
  const ns2 = ns1.replace(/^(ns1|dns1)/, (m) => m.replace('1', '2'));
  const registrar = site.cat === 'gov' ? 'Cybersecurity and Infrastructure Security Agency' : pick(['NameCheap, Inc.', 'Cloudflare, Inc.', 'GoDaddy.com, LLC', 'REG.RU LLC', 'Hostinger operations, UAB', 'Tucows Domains Inc.']);
  const year = site.cat === 'gov' ? int(1988, 2004) : int(2013, 2023);
  const month = pad2(int(1, 12));
  const day = pad2(int(1, 28));
  const expYear = new Date().getFullYear() + int(1, 4);
  const serverPool = site.cat === 'gov' ? ['nginx/1.24.0', 'Apache/2.4.58 (Ubuntu)', 'nginx/1.26.1', 'Apache/2.4.52 (Ubuntu)'] : ['nginx/1.24.0', 'nginx/1.26.1', 'Apache/2.4.58 (Ubuntu)', 'openresty/1.25.3.1', 'Apache/2.4.52 (Ubuntu)', 'nginx/1.22.1'];
  const poweredPool = site.cat === 'gov' ? ['Drupal 10', 'ASP.NET', 'Java/17', 'PHP/8.2.13'] : site.cat === 'games' ? ['PHP/8.2.13', 'Next.js', 'Node.js/20.11', 'Ruby 3.3'] : site.cat === 'movies' ? ['PHP/8.1.27', 'Ruby on Rails 7.1', 'Node.js/20.11', 'Django/4.2.9'] : ['PHP/8.2.13', 'PHP/8.1.27', 'PHP/8.3.2', 'Express', 'Django/4.2.9', 'ASP.NET'];
  const server = pick(serverPool);
  const powered = pick(poweredPool);
  const jq = pick(['3.6.4', '3.7.1', '1.12.4', '2.2.4']);
  return { site, ip, ipv6, ns1, ns2, registrar, year, month, day, expYear, server, powered, jq, title: site.title };
}

function cmdWhois(rest) {
  const first = (rest.split(/\s+/)[0] || '').toLowerCase();
  const d = parseDomain(first);
  if (!d) {
    line('whois: usage: whois <domain>');
    cue('err');
    return;
  }
  const f = siteFacts(d);
  if (!f) {
    line(`No match for "${esc(d)}".`);
    return;
  }
  line(`   Domain Name: ${d.toUpperCase()}`);
  line(`   Registry Domain ID: ${String(hashStr('rid:' + d)).slice(0, 9)}_DOMAIN_COM-VRSN`);
  line(`   Registrar WHOIS Server: whois.${f.registrar.toLowerCase().includes('cloudflare') ? 'cloudflare' : 'registrar'}.com`);
  line(`   Registrar: ${f.registrar}`);
  line(`   Updated Date: ${f.expYear - 1}-${f.month}-${f.day}T04:12:08Z`);
  line(`   Creation Date: ${f.year}-${f.month}-${f.day}T09:41:37Z`);
  line(`   Registry Expiry Date: ${f.expYear}-${f.month}-${f.day}T09:41:37Z`);
  line('   Domain Status: clientTransferProhibited https://icann.org/epp#clientTransferProhibited');
  line(`   Name Server: ${f.ns1.toUpperCase()}`);
  line(`   Name Server: ${f.ns2.toUpperCase()}`);
  line('   DNSSEC: unsigned');
  line(`>>> Last update of whois database: ${nowDate()} <<<`);
}

function digRecords(f, d, type) {
  if (type === 'A') return [`${d}.\t\t300\tIN\tA\t${f.ip}`];
  if (type === 'AAAA') return [`${d}.\t\t300\tIN\tAAAA\t${f.ipv6}`];
  if (type === 'NS') return [`${d}.\t\t86400\tIN\tNS\t${f.ns1}.`, `${d}.\t\t86400\tIN\tNS\t${f.ns2}.`];
  if (type === 'MX') return [`${d}.\t\t300\tIN\tMX\t10 mail.${d}.`];
  if (type === 'TXT') return [`${d}.\t\t300\tIN\tTXT\t"v=spf1 include:_spf.${d} ~all"`, `${d}.\t\t300\tIN\tTXT\t"v=DMARC1; p=quarantine; rua=mailto:dmarc@${d}"`];
  return [];
}

function digFail(name, type, serverIp, id) {
  line(`;; ->>HEADER<<- opcode: QUERY, status: NXDOMAIN, id: ${id}`);
  line(';; flags: qr rd ra; QUERY: 1, ANSWER: 0, AUTHORITY: 1, ADDITIONAL: 1');
  blank();
  line(';; QUESTION SECTION:');
  line(`;${esc(name)}.\t\t\tIN\t${type}`);
  blank();
  line(';; AUTHORITY SECTION:');
  line('.\t\t10800\tIN\tSOA\ta.root-servers.net. nstld.verisign-grs.com. 1797800001 1800 900 604800 86400');
  blank();
  line(';; Query time: 12 msec');
  line(`;; SERVER: ${serverIp}#53(${serverIp}) (UDP)`);
  line(`;; WHEN: ${nowDate()} ${tzName()}`);
  line(';; MSG SIZE  rcvd: 108');
}

function cmdDig(rest) {
  const toks = rest.split(/\s+/).filter(Boolean);
  let server = '';
  let name = '';
  let type = 'A';
  for (const t of toks) {
    if (t.startsWith('@')) {
      server = t.slice(1);
      continue;
    }
    if (/^(A|AAAA|MX|NS|TXT|SOA|ANY)$/i.test(t)) {
      type = t.toUpperCase();
      continue;
    }
    if (!name) name = t.toLowerCase();
  }
  if (!name) {
    line('Usage:  dig [@global-server] [domain] [q-type] [q-class] {q-opt}');
    cue('err');
    return;
  }
  const serverIp = server && isIPv4(server) ? server : '10.8.0.1';
  const id = 10000 + (hashStr('dig:' + name + ':' + type + ':' + dayKey()) % 50000);
  blank();
  line(`; <<>> DiG 9.18.28-1-Debian <<>> ${esc(toks.join(' '))}`);
  line(';; global options: +cmd');
  line(';; Got answer:');
  const d = parseDomain(name);
  const f = d ? siteFacts(d) : null;
  if (!f) {
    digFail(name, type, serverIp, id);
    return;
  }
  const recs = digRecords(f, d, type === 'ANY' ? 'A' : type);
  line(`;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: ${id}`);
  line(`;; flags: qr rd ra; QUERY: 1, ANSWER: ${recs.length}, AUTHORITY: 0, ADDITIONAL: 1`);
  blank();
  line(';; QUESTION SECTION:');
  line(`;${d}.\t\t\tIN\t${type}`);
  blank();
  if (recs.length) {
    line(';; ANSWER SECTION:');
    for (const r of recs) line(esc(r));
    blank();
  }
  line(`;; Query time: ${8 + (hashStr(name) % 40)} msec`);
  line(`;; SERVER: ${serverIp}#53(${serverIp}) (UDP)`);
  line(`;; WHEN: ${nowDate()} ${tzName()}`);
  line(`;; MSG SIZE  rcvd: ${recs.length ? 56 + recs.length * 18 : 108}`);
}

function cmdNslookup(rest) {
  const toks = rest.split(/\s+/).filter(Boolean);
  const name = (toks[0] || '').toLowerCase();
  const type = (toks[1] || 'A').toUpperCase();
  if (!name) {
    line('Usage: nslookup [-opt ...] host');
    cue('err');
    return;
  }
  line('Server:\t\t127.0.0.53');
  line('Address:\t127.0.0.53#53');
  blank();
  const d = parseDomain(name);
  const f = d ? siteFacts(d) : null;
  if (!f) {
    line(`** server can't find ${esc(name)}: NXDOMAIN`);
    return;
  }
  line('Non-authoritative answer:');
  if (type === 'MX') { line(`${d}\tmail exchanger = 10 mail.${d}.`); return; }
  if (type === 'NS') { line(`${d}\tnameserver = ${f.ns1}.`); line(`${d}\tnameserver = ${f.ns2}.`); return; }
  if (type === 'TXT') { line(`${d}\ttext = "v=spf1 include:_spf.${d} ~all"`); line(`${d}\ttext = "v=DMARC1; p=quarantine; rua=mailto:dmarc@${d}"`); return; }
  if (type === 'AAAA') { line(`Name:\t${d}`); line(`Address: ${f.ipv6}`); return; }
  line(`Name:\t${d}`);
  line(`Address: ${f.ip}`);
}

function resolveHostTarget(h) {
  const s = String(h || '').toLowerCase();
  if (isIPv4(s)) return { ip: s, host: s === state.target.ip ? state.target.host : autoHost(s) };
  if (s === state.target.host) return { ip: state.target.ip, host: state.target.host };
  const d = parseDomain(s);
  if (d) {
    const f = siteFacts(d);
    if (f) return { ip: f.ip, host: d, domain: d, facts: f };
  }
  return null;
}

function httpHeaders(host, f) {
  const h = [];
  h.push('HTTP/2 200');
  h.push(`date: ${new Date().toUTCString()}`);
  h.push('content-type: text/html; charset=UTF-8');
  h.push(`server: ${f.server}`);
  h.push(`x-powered-by: ${f.powered}`);
  h.push(`set-cookie: PHPSESSID=${randChars(mulberry32(hashStr('sid:' + host + dayKey())), '0123456789abcdef', 26)}; path=/; secure; HttpOnly`);
  h.push('strict-transport-security: max-age=31536000; includeSubDomains');
  h.push('x-frame-options: SAMEORIGIN');
  h.push('cf-cache-status: DYNAMIC');
  h.push(`content-length: ${1200 + (hashStr(host) % 4800)}`);
  return h;
}

function curlBody(host, f, pathPart) {
  const rows = ['<!DOCTYPE html>', '<html lang="en">', '<head>', '  <meta charset="utf-8">', `  <title>${f.title}</title>`, '  <link rel="stylesheet" href="/assets/css/main.css">', '</head>', '<body>'];
  if ((pathPart || '').includes('login')) {
    rows.push(`  <h1>${f.title}</h1>`, '  <form method="post" action="/login.php">', '    <input type="text" name="user" placeholder="Username">', '    <input type="password" name="pass" placeholder="Password">', '    <button type="submit">Sign in</button>', '  </form>');
  } else {
    rows.push(`  <h1>${f.title}</h1>`, '  <p>Welcome. Please sign in to continue.</p>');
  }
  rows.push('</body>', '</html>');
  for (const r of rows) line(esc(r));
}

function cmdCurl(rest) {
  const toks = rest.split(/\s+/).filter(Boolean);
  let head = false;
  let include = false;
  let url = '';
  const needVal = ['-X', '-H', '-d', '--max-time', '-m', '-o', '-A', '-w', '-e', '-u', '--connect-timeout', '--data', '--data-raw'];
  for (let i = 0; i < toks.length; i++) {
    const t = toks[i];
    if (t === '-I' || t === '--head') { head = true; continue; }
    if (t === '-i' || t === '--include') { include = true; continue; }
    if (['-s', '--silent', '-S', '--show-error', '-sS', '-Ss', '-k', '--insecure', '-L', '--location', '-v', '--verbose', '--compressed', '-f', '--fail', '-4', '-6', '-N', '-sS', '-S', '-o', '/dev/null'].includes(t)) continue;
    if (needVal.includes(t)) { i++; continue; }
    if (t.startsWith('-')) {
      if (/^--(max-time|connect-timeout|data|data-raw|header|user-agent|output|write-out)=/.test(t) || /^-(X|H|d|A|o|m|w|e|u).+/.test(t)) continue;
      line(`curl: option ${esc(t)}: is unknown`);
      line("curl: try 'curl --help' or 'curl --manual' for more information");
      cue('err');
      return;
    }
    if (!url) url = t;
  }
  if (!url) {
    line('curl: no URL specified');
    line("curl: try 'curl --help' or 'curl --manual' for more information");
    cue('err');
    return;
  }
  const raw = url.replace(/^[a-z]+:\/\//i, '');
  const host = raw.split('/')[0].split('?')[0].replace(/:\d+$/, '').toLowerCase();
  const pathPart = '/' + raw.split('/').slice(1).join('/');
  const st = resolveHostTarget(host);
  if (!st) {
    line(`curl: (6) Could not resolve host: ${esc(host)}`);
    cue('err');
    return;
  }
  const prof = hostProfile(st.ip);
  const srvMatch = prof.distro ? /^([a-zA-Z]+)[\/ ]([0-9.]+)/.exec(prof.distro.web) : null;
  const localServer = st.ip === state.target.ip ? 'nginx/1.18.0' : srvMatch ? `${srvMatch[1]}/${srvMatch[2]}` : 'nginx/1.18.0';
  const f = st.facts || {
    server: localServer,
    powered: 'PHP/8.1.2',
    title: st.ip === state.target.ip || host === state.target.host ? 'Nexus Corp | Employee Portal' : 'Welcome',
  };
  if (!st.facts && prof.down) {
    line(`curl: (28) Connection timed out after ${10000 + (hashStr(host) % 3000)} milliseconds`);
    cue('err');
    return;
  }
  if (head) {
    for (const h of httpHeaders(host, f)) line(esc(h));
    blank();
    return;
  }
  if (include) {
    for (const h of httpHeaders(host, f)) line(esc(h));
    blank();
  }
  curlBody(host, f, pathPart);
}

function cmdPing(rest) {
  const toks = rest.split(/\s+/).filter(Boolean);
  let count = 4;
  let host = '';
  for (let i = 0; i < toks.length; i++) {
    const t = toks[i];
    if (t === '-c') { count = Math.max(1, Math.min(10, Number(toks[++i]) || 4)); continue; }
    if (/^-c\d+$/.test(t)) { count = Math.max(1, Math.min(10, Number(t.slice(2)) || 4)); continue; }
    if (['-W', '-w', '-i', '-s', '-t', '-I'].includes(t)) { i++; continue; }
    if (['-4', '-6', '-n', '-q', '-D', '-O'].includes(t)) continue;
    if (t.startsWith('-')) {
      line(`ping: invalid option -- '${esc(t.slice(1, 2))}'`);
      line('Usage: ping [options] destination');
      cue('err');
      return;
    }
    if (!host) host = t.toLowerCase();
  }
  if (!host) {
    line('ping: usage error: Destination address required');
    cue('err');
    return;
  }
  const st = resolveHostTarget(host);
  if (!st) {
    line(`ping: ${esc(host)}: Temporary failure in name resolution`);
    cue('err');
    return;
  }
  const ip = st.ip;
  const prof = hostProfile(ip);
  line(`PING ${esc(host)} (${ip}) 56(84) bytes of data.`);
  if (prof.down && !st.facts) {
    blank();
    line(`--- ${esc(host)} ping statistics ---`);
    line(`${count} packets transmitted, 0 received, 100% packet loss, time ${count * 1000 + 4}ms`);
    cue('err');
    return;
  }
  const rng = mulberry32(hashStr('ping:' + ip + ':' + dayKey()));
  const base = st.facts ? 9 + (hashStr(host) % 14) : Math.max(1, parseFloat(prof.latency) * 1000) + 0.6;
  const times = [];
  for (let i = 1; i <= count; i++) {
    const ms = Math.max(0.2, base + rng() * (base * 0.2 + 1.0));
    times.push(ms);
    const ttl = st.facts ? 55 + Math.floor(rng() * 4) : 63 + Math.floor(rng() * 2);
    line(`64 bytes from ${ip}: icmp_seq=${i} ttl=${ttl} time=${ms.toFixed(1)} ms`);
  }
  blank();
  line(`--- ${esc(host)} ping statistics ---`);
  line(`${count} packets transmitted, ${count} received, 0% packet loss, time ${count * 1000 + 4}ms`);
  const min = Math.min(...times);
  const max = Math.max(...times);
  const avg = times.reduce((a, b) => a + b, 0) / times.length;
  line(`rtt min/avg/max/mdev = ${min.toFixed(3)}/${avg.toFixed(3)}/${max.toFixed(3)}/${Math.max(0.001, (max - min) / 3).toFixed(3)} ms`);
}

function cmdTraceroute(rest) {
  const toks = rest.split(/\s+/).filter(Boolean);
  let host = '';
  for (let i = 0; i < toks.length; i++) {
    const t = toks[i];
    if (['-m', '-p', '-q', '-w', '-s', '-i', '-g', '-f'].includes(t)) { i++; continue; }
    if (['-n', '-I', '-T', '-4', '-6', '-d', '-r'].includes(t)) continue;
    if (t.startsWith('-')) {
      line(`traceroute: invalid option -- '${esc(t.slice(1, 2))}'`);
      cue('err');
      return;
    }
    if (!host) host = t.toLowerCase();
  }
  if (!host) {
    line('Usage: traceroute [-46dFITnreAUDV] [-f first_ttl] [-g gate,...] host [packetlen]');
    cue('err');
    return;
  }
  const st = resolveHostTarget(host);
  if (!st) {
    line(`traceroute: bad address '${esc(host)}'`);
    cue('err');
    return;
  }
  line(`traceroute to ${esc(host)} (${st.ip}), 30 hops max, 60 byte packets`);
  if (st.facts) {
    line(' 1  _gateway (10.8.0.1)  0.842 ms  0.791 ms  0.770 ms');
    line(' 2  edge-ams1.m247.net (185.244.25.1)  12.41 ms  12.38 ms  12.44 ms');
    line(` 3  ${PROXY_CHAIN[1].rdns} (${PROXY_CHAIN[1].ip})  18.27 ms  18.31 ms  18.22 ms`);
    line(` 4  ${PROXY_CHAIN[2].rdns} (${PROXY_CHAIN[2].ip})  24.86 ms  24.71 ms  24.90 ms`);
    line(` 5  ${PROXY_CHAIN[3].rdns} (${PROXY_CHAIN[3].ip})  27.42 ms  27.38 ms  27.51 ms`);
    line(' 6  * * *');
    line(` 7  ${st.facts.ip}  41.22 ms  41.08 ms  40.97 ms`);
    return;
  }
  const prof = hostProfile(st.ip);
  if (prof.down) {
    line(' 1  _gateway (10.8.0.1)  0.842 ms  0.791 ms  0.770 ms');
    for (let i = 2; i <= 10; i++) line(` ${i}  * * *`);
    cue('err');
    return;
  }
  for (const h of traceHops(st.ip, st.host)) line(h);
}

function cmdNc(rest) {
  const toks = rest.split(/\s+/).filter(Boolean);
  let verbose = false;
  let host = '';
  let portStr = '';
  const needVal = ['-w', '-s', '-p', '-i', '-q', '-X', '-x', '-I', '-O', '-T', '-V', '-W', '-M', '-m', '-e', '-C', '-P'];
  for (let i = 0; i < toks.length; i++) {
    const t = toks[i];
    if (t.startsWith('-') && t.length > 1 && !/^-\d+$/.test(t)) {
      if (t.includes('v')) verbose = true;
      if (needVal.includes(t)) { i++; continue; }
      if (/^-[46cDdFhklNnrStUuvz]+$/.test(t)) continue;
      line(`nc: invalid option -- '${esc(t.replace(/^-+/, '').slice(0, 1))}'`);
      line('usage: nc [-46cDdFhklNnrStUuvz] [-C cert] [-e name] [-I length] [-i interval] [-M ttl] [-m minttl] [-O length] [-P proxy_username] [-p source_port] [-q seconds] [-s source] [-T keyword] [-V rtable] [-W recvlimit] [-w timeout] [-X proxy_protocol] [-x proxy_address[:port]] [destination] [port]');
      cue('err');
      return;
    }
    if (!host) host = t.toLowerCase();
    else if (!portStr) portStr = t;
  }
  if (!host || !portStr) {
    line('usage: nc [-46cDdFhklNnrStUuvz] [destination] [port]');
    cue('err');
    return;
  }
  const port = Number(portStr);
  if (!Number.isInteger(port) || port < 1 || port > 65535) {
    line(`nc: port number invalid: ${esc(portStr)}`);
    cue('err');
    return;
  }
  const st = resolveHostTarget(host);
  if (!st) {
    line(`nc: getaddrinfo for host "${esc(host)}" port ${port}: Name or service not known`);
    cue('err');
    return;
  }
  const prof = hostProfile(st.ip);
  let open = false;
  let svc = 'tcp';
  if (st.facts) {
    open = port === 80 || port === 443 || port === 8080;
    svc = port === 443 ? 'https' : 'http';
  } else if (!prof.down) {
    const p = prof.ports.find((x) => x.num === port);
    if (p) {
      open = true;
      svc = p.svc.split('/')[0];
    }
  }
  if (open) {
    if (verbose) line(`Connection to ${st.ip} ${port} port [tcp/${svc}] succeeded!`);
    return;
  }
  if (prof.down && !st.facts) line(`nc: connect to ${esc(st.ip)} port ${port} (tcp) failed: Operation timed out`);
  else line(`nc: connect to ${esc(st.ip)} port ${port} (tcp) failed: Connection refused`);
  cue('err');
}

function cmdWhatweb(rest) {
  const toks = rest.split(/\s+/).filter(Boolean);
  let url = '';
  const needVal = ['-a', '--aggression', '-U', '--user-agent', '--log', '--max-threads', '-t'];
  for (let i = 0; i < toks.length; i++) {
    const t = toks[i];
    if (needVal.includes(t)) { i++; continue; }
    if (/^-a\d+$/.test(t) || ['-q', '--no-errors', '-v', '--verbose', '--color=never'].includes(t)) continue;
    if (t.startsWith('-')) {
      line(`whatweb: error: no such option: ${esc(t)}`);
      cue('err');
      return;
    }
    if (!url) url = t;
  }
  if (!url) {
    line('whatweb: error: missing URL');
    line('Usage: whatweb [options] <URLs>');
    cue('err');
    return;
  }
  const raw = url.replace(/^[a-z]+:\/\//i, '');
  const host = raw.split('/')[0].replace(/:\d+$/, '').toLowerCase();
  const st = resolveHostTarget(host);
  if (!st) {
    line(`[!] unable to resolve: ${esc(host)}`);
    cue('err');
    return;
  }
  if (st.facts) {
    const f = st.facts;
    line(`${esc(url.replace(/\/$/, ''))} [200 OK] Country[United States][US], IP[${f.ip}], Title[${esc(f.title)}], HTTPServer[${esc(f.server)}], X-Powered-By[${esc(f.powered)}], Script[jquery/${f.jq}], Strict-Transport-Security[max-age=31536000]`);
    return;
  }
  const prof = hostProfile(st.ip);
  if (prof.down) {
    line(`[!] unable to resolve: ${esc(host)}`);
    cue('err');
    return;
  }
  line(`http://${esc(host)}/ [200 OK] IP[${st.ip}], Title[Nexus Corp | Employee Portal], HTTPServer[${esc(prof.distro ? prof.distro.web : 'nginx/1.18.0 (Ubuntu)')}], X-Powered-By[PHP/8.1.2], Cookies[PHPSESSID], HTML5, Script[jquery/3.6.4]`);
}

function syslogStamp(d = new Date()) {
  const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  return `${months[d.getMonth()]} ${String(d.getDate()).padStart(2, ' ')} ${nowTime(d)}`;
}

function makeAuthLine(i) {
  const h = Math.abs(hashStr('auth:' + i + ':' + dayKey()));
  const pid = 1900 + ((h >> 3) % 2300);
  const port = 40000 + ((h >> 7) % 24000);
  const pool = [
    `kali sshd[${pid}]: Failed password for invalid user admin from 10.10.14.5 port ${port} ssh2`,
    `kali sshd[${pid}]: Invalid user oracle from 10.10.14.5 port ${port}`,
    `kali sshd[${pid}]: Connection closed by invalid user admin 10.10.14.5 port ${port} [preauth]`,
    `kali sudo:     root : TTY=pts/0 ; PWD=/root ; USER=root ; COMMAND=/usr/bin/nmap -sV ${state.target.ip}`,
    'kali kernel: [ 4821.193847] tun0: Renamed to tun0',
    `kali systemd[1]: Started Session ${10 + (i % 8)} of user root.`,
    `kali fail2ban.filter[912]: INFO [sshd] Found 10.10.14.5 - ${nowTime()}`,
    `kali CRON[${pid}]: (root) CMD (/usr/local/bin/blackout --check >/dev/null 2>&1)`,
  ];
  return `${syslogStamp()} ${pool[i % pool.length]}`;
}

async function cmdTail(ctx, rest) {
  const toks = rest.split(/\s+/).filter(Boolean);
  let follow = false;
  let n = 10;
  let file = '/var/log/auth.log';
  for (let i = 0; i < toks.length; i++) {
    const t = toks[i];
    if (t === '-f' || t === '-F') { follow = true; continue; }
    if (t === '-n') { n = Math.max(1, Math.min(40, Number(toks[++i]) || 10)); continue; }
    if (/^-\d+$/.test(t)) { n = Math.max(1, Math.min(40, Number(t.slice(1)) || 10)); continue; }
    if (t.startsWith('-')) {
      line(`tail: invalid option -- '${esc(t.slice(1, 2))}'`);
      line('usage: tail [-f] [-n lines] [file]');
      cue('err');
      return;
    }
    file = t;
  }
  if (file !== '/var/log/auth.log' && file !== 'auth.log') {
    line(`tail: cannot open '${esc(file)}' for reading: No such file or directory`);
    cue('err');
    return;
  }
  for (let i = 0; i < n; i++) line('<d>' + esc(makeAuthLine(i)) + '</d>');
  if (!follow) return;
  let i = n;
  for (;;) {
    await ctx.wait(700 + Math.random() * 1500);
    line('<d>' + esc(makeAuthLine(i)) + '</d>');
    i++;
  }
}

function cmdArp(rest) {
  const toks = rest.split(/\s+/).filter(Boolean);
  if (toks[0] && !['-a', '-n', '-an', '-v', '-vn'].includes(toks[0])) {
    line('Usage: arp [-vn] [-H type] [-i if] -a [hostname]');
    cue('err');
    return;
  }
  const prof = hostProfile(state.target.ip);
  const mac = prof.mac ? prof.mac.split(' ')[0].toLowerCase() : '00:0c:29:6f:4b:1d';
  line('_gateway (10.8.0.1) at 02:42:ac:11:00:01 [ether] on tun0');
  line(`? (${state.target.ip}) at ${mac} [ether] on eth0`);
  line('? (10.10.14.1) at 00:50:56:c0:00:08 [ether] on eth0');
  line('? (10.10.14.2) at 00:0c:29:8a:1f:22 [ether] on eth0');
}

function cmdIpRoute() {
  line('default via 10.8.0.1 dev tun0 proto static metric 50');
  line('default via 10.10.14.1 dev eth0 proto dhcp src 10.10.14.5 metric 100');
  line('10.8.0.0/24 dev tun0 proto kernel scope link src 10.8.0.14');
  line('10.66.0.14 dev wg0 proto kernel scope link src 10.66.0.14 metric 500');
  line('10.10.14.0/24 dev eth0 proto kernel scope link src 10.10.14.5 metric 100');
}

function cmdRouteN() {
  line('Kernel IP routing table');
  line('Destination     Gateway         Genmask         Flags Metric Ref    Use Iface');
  line('0.0.0.0         10.8.0.1        0.0.0.0         UG    50     0        0 tun0');
  line('0.0.0.0         10.10.14.1      0.0.0.0         UG    100    0        0 eth0');
  line('10.8.0.0        0.0.0.0         255.255.255.0   U     0      0        0 tun0');
  line('10.10.14.0      0.0.0.0         255.255.255.0   U     100    0        0 eth0');
}

function cmdSs() {
  line('Netid State  Recv-Q Send-Q Local Address:Port   Peer Address:Port  Process');
  line('tcp   LISTEN 0      128    127.0.0.1:9050       0.0.0.0:*          users:(("tor",pid=712,fd=6))');
  line('tcp   LISTEN 0      4096   0.0.0.0:22           0.0.0.0:*          users:(("sshd",pid=812,fd=3))');
  line('udp   UNCONN 0      0      10.8.0.14:68         0.0.0.0:*          users:(("systemd-network",pid=402,fd=19))');
  if (state.sessions.length) {
    const s = state.sessions[0];
    line(`tcp   ESTAB  0      0      10.8.0.14:4444       ${s.ip}:${s.port}        users:(("msfconsole",pid=48213,fd=11))`);
  }
  if (state.mode && state.mode.type === 'ssh') {
    line(`tcp   ESTAB  0      0      10.8.0.14:52344      ${state.mode.ip}:22       users:(("ssh",pid=49310,fd=5))`);
  }
}

function cmdCatFile(path) {
  if (path === '/etc/hosts') {
    line('127.0.0.1\tlocalhost');
    line('127.0.1.1\tkali');
    blank();
    line('::1\tlocalhost ip6-localhost ip6-loopback');
    line(`${LOCAL_IP}\tkali.nullpoint.local kali`);
    line(`${state.target.ip}\t${state.target.host} nexus.corp.local`);
    return;
  }
  if (path === '/etc/hostname') { line('kali'); return; }
  if (path === '/etc/resolv.conf') {
    line('# Generated by NetworkManager');
    line('nameserver 10.8.0.1');
    line('nameserver 1.1.1.1');
    return;
  }
  if (path === '/etc/passwd') {
    line('root:x:0:0:root:/root:/bin/bash');
    line('www-data:x:33:33:www-data:/var/www:/usr/sbin/nologin');
    line('kali:x:1000:1000:kali:/home/kali:/bin/zsh');
    return;
  }
  if (path === '/etc/os-release') {
    line('PRETTY_NAME="Kali GNU/Linux Rolling"');
    line('NAME="Kali GNU/Linux"');
    line('VERSION_ID="2026.3"');
    line('VERSION_CODENAME=kali-rolling');
    line('ID=kali');
  }
}

function runRealCommand(first, rest) {
  if (first === 'cat') {
    const p = rest.split(/\s+/)[0] || '';
    if (['/etc/hosts', '/etc/hostname', '/etc/os-release', '/etc/resolv.conf', '/etc/passwd'].includes(p)) {
      cmdCatFile(p);
      showPrompt();
      return true;
    }
    return false;
  }
  if (first === 'ip') {
    const a = rest.split(/\s+/).filter(Boolean);
    if (a[0] === 'route') { cmdIpRoute(); showPrompt(); return true; }
    if (a[0] === 'r') { cmdRouteN(); showPrompt(); return true; }
    return false;
  }
  if (first === 'route') {
    cmdRouteN();
    showPrompt();
    return true;
  }
  if (first === 'arp') { cmdArp(rest); showPrompt(); return true; }
  if (first === 'ss') { cmdSs(); showPrompt(); return true; }
  if (first === 'tail') { startRun((ctx) => cmdTail(ctx, rest)); return true; }
  if (first === 'whois') { cmdWhois(rest); showPrompt(); return true; }
  if (first === 'dig') { cmdDig(rest); showPrompt(); return true; }
  if (first === 'nslookup') { cmdNslookup(rest); showPrompt(); return true; }
  if (first === 'curl') { cmdCurl(rest); showPrompt(); return true; }
  if (first === 'ping') { cmdPing(rest); showPrompt(); return true; }
  if (first === 'traceroute' || first === 'tracert') { cmdTraceroute(rest); showPrompt(); return true; }
  if (first === 'nc' || first === 'ncat' || first === 'netcat') { cmdNc(rest); showPrompt(); return true; }
  if (first === 'whatweb') { cmdWhatweb(rest); showPrompt(); return true; }
  if (first === 'bot') { cmdBot(rest); showPrompt(); return true; }
  if (first === 'nmap') { startRun((ctx) => cmdNmap(ctx, rest)); return true; }
  if (first === 'sqlmap') { startRun((ctx) => cmdSqlmap(ctx, rest)); return true; }
  if (first === 'hydra') { startRun((ctx) => cmdHydra(ctx, rest)); return true; }
  if (first === 'msfconsole' || first === 'msf') { startRun((ctx) => cmdMsfconsole(ctx, rest)); return true; }
  if (first === 'ssh') { startRun((ctx) => cmdSsh(ctx, rest)); return true; }
  return false;
}

function initDashboard() {
  if (!state.nodes.length) {
    addNode('gateway', '10.8.0.1', 'tun0', 'gw');
    addNode('kali', TUN_IP, `wg0 ${WG_IP}`, 'local');
  }
  renderNodes();
  tickStatus();
  tickTraffic();
  setInterval(tickStatus, 1000);
  setInterval(tickTraffic, 420);
}

loadSession();
initDashboard();
setInterval(saveSession, 1500);

boot();
