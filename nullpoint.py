#!/usr/bin/env python3
import os
import sys
import time
import random
import re
import shutil
import zlib
import math
import json
import shlex
import difflib
import subprocess
import tarfile
import tempfile
import urllib.error
import urllib.request

if os.name == 'nt':
    os.system('')

DEFAULT_TARGET_IP = '10.10.14.23'
DEFAULT_TARGET_HOST = 'nexus-web01'
LOCAL_IP = '10.10.14.5'
LOOT_MIB = 1228.8
SPEED = 0.02 if os.environ.get('NULLPOINT_FAST') == '1' else 1.0
TTY = sys.stdout.isatty()
RICKROLL = 'https://www.youtube.com/watch?v=dQw4w9WgXcQ'
LOOT_DIR = os.path.join(os.path.expanduser('~'), 'nullpoint-loot')
APP_DIR = os.path.dirname(os.path.abspath(__file__))
UPDATE_REPO = 'ytgeneralisimus-ship-it/hack'
UPDATE_REF_MAIN = 'main'
UPDATE_REF_FALLBACK = 'freebuff/17f58fe034e2577cc53b3ec1'
UPDATE_BASE = 'https://github.com'
UPDATE_RAW_BASE = 'https://raw.githubusercontent.com'
UPDATE_API_BASE = 'https://api.github.com'
UPDATE_STATE = os.path.join(os.path.expanduser('~'), '.nullpoint', 'update.json')
UPDATE_EVERY = 6 * 3600
UPDATE_SKIP = {'bot.json', 'update.json', '.installed'}

ALIASES = {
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
}

SITE_CATALOG = {
    'rockstargames.com': ('games', 'Rockstar Games', 'Rockstar Games - Official Site', [('GTA6_PC_Setup.exe', '84.20 GB'), ('GTA_V_Enhanced_Setup.exe', '61.75 GB'), ('RDR2_Ultimate_Edition.exe', '43.10 GB')]),
    'ea.com': ('games', 'EA', 'Electronic Arts - Official Site', [('FC26_Setup.exe', '52.40 GB'), ('Battlefield_6_Setup.exe', '71.30 GB'), ('The_Sims_5_Setup.exe', '18.20 GB')]),
    'ubisoft.com': ('games', 'Ubisoft', 'Ubisoft | Official Site', [('Assassins_Creed_Shadows_Setup.exe', '68.50 GB'), ('Far_Cry_7_Setup.exe', '49.90 GB'), ('Rainbow_Six_Siege_X_Setup.exe', '61.20 GB')]),
    'steampowered.com': ('games', 'Steam', 'Welcome to Steam', [('Counter_Strike_2_Setup.exe', '38.60 GB'), ('Elden_Ring_Complete_Edition_Setup.exe', '72.40 GB'), ('Cyberpunk_2077_Setup.exe', '74.80 GB')]),
    'epicgames.com': ('games', 'Epic Games', 'Epic Games', [('Fortnite_Installer.exe', '41.30 GB'), ('Alan_Wake_2_Setup.exe', '68.90 GB'), ('Red_Dead_Redemption_2_Setup.exe', '119.60 GB')]),
    'playstation.com': ('games', 'PlayStation', 'PlayStation Official Site', [('God_of_War_Ragnarok_PC_Setup.exe', '64.20 GB'), ('Spider_Man_2_PC_Setup.exe', '58.70 GB'), ('Ghost_of_Tsushima_PC_Setup.exe', '47.30 GB')]),
    'xbox.com': ('games', 'Xbox', 'Xbox Official Site', [('Halo_Infinite_Setup.exe', '52.10 GB'), ('Forza_Horizon_6_Setup.exe', '78.40 GB'), ('Starfield_Setup.exe', '101.20 GB')]),
    'nintendo.com': ('games', 'Nintendo', 'Nintendo Official Site', [('Zelda_Tears_of_the_Kingdom_PC.exe', '16.40 GB'), ('Mario_Kart_9_Setup.exe', '12.80 GB'), ('Pokemon_Legends_ZA_PC.exe', '14.30 GB')]),
    'riotgames.com': ('games', 'Riot Games', 'Riot Games', [('League_of_Legends_Setup.exe', '34.70 GB'), ('Valorant_Setup.exe', '28.90 GB'), ('2XKO_Setup.exe', '31.50 GB')]),
    'blizzard.com': ('games', 'Blizzard', 'Blizzard Entertainment', [('World_of_Warcraft_Midnight_Setup.exe', '96.30 GB'), ('Diablo_IV_Setup.exe', '82.10 GB'), ('Overwatch_2_Setup.exe', '44.60 GB')]),
    'bethesda.net': ('games', 'Bethesda', 'Bethesda.net', [('Starfield_Shattered_Space_Setup.exe', '101.20 GB'), ('Fallout_5_Setup.exe', '88.40 GB'), ('The_Elder_Scrolls_VI_Setup.exe', '94.70 GB')]),
    'cdprojektred.com': ('games', 'CD PROJEKT RED', 'CD PROJEKT RED', [('The_Witcher_4_Setup.exe', '91.30 GB'), ('Cyberpunk_2077_Setup.exe', '74.80 GB'), ('The_Witcher_3_NextGen_Setup.exe', '52.60 GB')]),
    'minecraft.net': ('games', 'Minecraft', 'Minecraft | Official Site', [('Minecraft_Java_Edition_Setup.exe', '1.20 GB'), ('Minecraft_Bedrock_Setup.exe', '1.80 GB'), ('Minecraft_Dungeons_2_Setup.exe', '6.40 GB')]),
    'warnerbros.com': ('movies', 'Warner Bros.', 'Warner Bros. | Official Site', [('Dune_Part_Three_2026_1080p.mp4', '3.40 GB'), ('The_Batman_Part_II_2026_1080p.mp4', '2.90 GB'), ('Mortal_Kombat_III_2026_1080p.mp4', '2.30 GB')]),
    'universalpictures.com': ('movies', 'Universal Pictures', 'Universal Pictures | Official Site', [('Jurassic_World_Rebirth_2026_1080p.mp4', '2.80 GB'), ('Shrek_5_2026_1080p.mp4', '1.90 GB'), ('The_Mummy_Returns_2026_1080p.mp4', '2.40 GB')]),
    'sonypictures.com': ('movies', 'Sony Pictures', 'Sony Pictures Entertainment', [('Spider_Man_Beyond_the_Spider_Verse_2026_1080p.mp4', '3.10 GB'), ('28_Years_Later_2026_1080p.mp4', '2.20 GB'), ('Karate_Kid_Legends_2026_1080p.mp4', '2.10 GB')]),
    'disney.com': ('movies', 'Disney', 'The Walt Disney Company', [('Avatar_Fire_and_Ash_2026_1080p.mp4', '4.20 GB'), ('Zootopia_2_2026_1080p.mp4', '2.60 GB'), ('Avengers_Doomsday_2026_1080p.mp4', '3.80 GB')]),
    '20thcenturystudios.com': ('movies', '20th Century Studios', '20th Century Studios', [('Predator_Badlands_2026_1080p.mp4', '2.50 GB'), ('Ice_Age_6_2026_1080p.mp4', '1.70 GB'), ('Alien_Romulus_2_2026_1080p.mp4', '2.60 GB')]),
    'paramountpictures.com': ('movies', 'Paramount Pictures', 'Paramount Pictures', [('Mission_Impossible_Final_Reckoning_2026_1080p.mp4', '3.00 GB'), ('Sonic_4_2026_1080p.mp4', '2.00 GB'), ('Star_Trek_4_2026_1080p.mp4', '2.40 GB')]),
    'lionsgate.com': ('movies', 'Lionsgate', 'Lionsgate | Official Site', [('John_Wick_Chapter_5_2026_1080p.mp4', '2.70 GB'), ('Saw_XI_2026_1080p.mp4', '1.90 GB'), ('The_Hunger_Games_Sunrise_2026_1080p.mp4', '2.30 GB')]),
    'mgm.com': ('movies', 'MGM', 'MGM | Official Site', [('James_Bond_007_2026_1080p.mp4', '3.20 GB'), ('Legally_Blonde_3_2026_1080p.mp4', '1.60 GB'), ('RoboCop_Returns_2026_1080p.mp4', '2.20 GB')]),
    'netflix.com': ('movies', 'Netflix', 'Netflix - Watch TV Shows Online, Watch Movies Online', [('Extraction_3_2026_1080p.mp4', '2.60 GB'), ('Wednesday_Season_3_4K.mp4', '6.20 GB'), ('Squid_Game_Season_4_1080p.mp4', '5.10 GB')]),
    'primevideo.com': ('movies', 'Prime Video', 'Prime Video', [('The_Boys_Season_5_1080p.mp4', '5.80 GB'), ('Fallout_Season_2_1080p.mp4', '5.20 GB'), ('Reacher_Season_4_1080p.mp4', '4.70 GB')]),
    'pixar.com': ('movies', 'Pixar', 'Pixar Animation Studios', [('Toy_Story_5_2026_1080p.mp4', '2.10 GB'), ('Inside_Out_3_2026_1080p.mp4', '2.00 GB'), ('Cars_4_2026_1080p.mp4', '1.80 GB')]),
    'dreamworks.com': ('movies', 'DreamWorks', 'DreamWorks Animation', [('Shrek_5_2026_1080p.mp4', '1.90 GB'), ('Kung_Fu_Panda_5_2026_1080p.mp4', '2.10 GB'), ('How_to_Train_Your_Dragon_Remake_2026_1080p.mp4', '2.30 GB')]),
    'example.com': ('generic', 'Example', 'Example Domain', [('example_site_dump.sql.gz', '212.40 MB'), ('users_table.csv', '18.20 MB')]),
    'example.org': ('generic', 'Example', 'Example Domain', [('example_org_backup.tar.gz', '96.30 MB'), ('users.sql.gz', '12.80 MB')]),
    'example.net': ('generic', 'Example', 'Example Domain', [('example_net_backup.tar.gz', '88.10 MB'), ('users.sql.gz', '9.60 MB')]),
    'valvesoftware.com': ('games', 'Valve', 'Valve Corporation', [('Half_Life_3_Setup.exe', '72.40 GB'), ('Portal_3_Setup.exe', '41.20 GB'), ('Left_4_Dead_3_Setup.exe', '58.60 GB')]),
    'square-enix.com': ('games', 'Square Enix', 'Square Enix', [('Final_Fantasy_XVII_Setup.exe', '128.40 GB'), ('Kingdom_Hearts_IV_Setup.exe', '64.20 GB'), ('Dragon_Quest_XII_Setup.exe', '58.90 GB')]),
    'capcom.com': ('games', 'Capcom', 'Capcom', [('Resident_Evil_10_Setup.exe', '68.30 GB'), ('Monster_Hunter_Wilds_G_Setup.exe', '94.60 GB'), ('Street_Fighter_7_Setup.exe', '52.80 GB')]),
    'sega.com': ('games', 'SEGA', 'SEGA Official Site', [('Sonic_Frontiers_2_Setup.exe', '48.20 GB'), ('Like_a_Dragon_9_Setup.exe', '86.40 GB'), ('Total_War_Medieval_III_Setup.exe', '74.80 GB')]),
    'konami.com': ('games', 'Konami', 'Konami Official Site', [('Metal_Gear_Solid_Remake_Setup.exe', '62.40 GB'), ('Silent_Hill_Remake_Setup.exe', '54.60 GB'), ('eFootball_2027_Setup.exe', '38.20 GB')]),
    'bandainamcoent.com': ('games', 'Bandai Namco', 'Bandai Namco Entertainment', [('Tekken_9_Setup.exe', '78.30 GB'), ('Elden_Ring_2_Setup.exe', '92.60 GB'), ('Dragon_Ball_Sparkling_Zero_2_Setup.exe', '44.80 GB')]),
    'take2games.com': ('games', 'Take-Two', 'Take-Two Interactive', [('NBA_2K27_Setup.exe', '118.40 GB'), ('Mafia_Old_Country_2_Setup.exe', '72.60 GB'), ('BioShock_4_Setup.exe', '88.20 GB')]),
    '2k.com': ('games', '2K', '2K Games', [('NBA_2K27_Setup.exe', '118.40 GB'), ('WWE_2K27_Setup.exe', '96.80 GB'), ('Civilization_VII_Setup.exe', '42.30 GB')]),
    'larian.com': ('games', 'Larian Studios', 'Larian Studios', [('Baldurs_Gate_4_Setup.exe', '142.60 GB'), ('Divinity_Original_Sin_3_Setup.exe', '98.40 GB'), ('Baldurs_Gate_3_Definitive_Setup.exe', '121.20 GB')]),
    'roblox.com': ('games', 'Roblox', 'Roblox', [('Roblox_Player_Setup.exe', '2.40 GB'), ('Roblox_Studio_Setup.exe', '3.10 GB'), ('Roblox_Corp_Source.tar.gz', '18.60 GB')]),
    'hoyoverse.com': ('games', 'HoYoverse', 'HoYoverse', [('Genshin_Impact_7_Setup.exe', '96.40 GB'), ('Honkai_Star_Rail_2_Setup.exe', '64.80 GB'), ('Zenless_Zone_Zero_2_Setup.exe', '72.20 GB')]),
    'wargaming.net': ('games', 'Wargaming', 'Wargaming.net', [('World_of_Tanks_2_Setup.exe', '112.40 GB'), ('World_of_Warships_3_Setup.exe', '84.60 GB'), ('World_of_Tanks_Blitz_2_Setup.exe', '24.80 GB')]),
    'gsc-game.com': ('games', 'GSC Game World', 'GSC Game World', [('S_T_A_L_K_E_R_3_Setup.exe', '138.20 GB'), ('S_T_A_L_K_E_R_2_Setup.exe', '104.60 GB'), ('Cossacks_4_Setup.exe', '28.40 GB')]),
    'supercell.com': ('games', 'Supercell', 'Supercell', [('Clash_of_Clans_PC_Setup.exe', '4.20 GB'), ('Brawl_Stars_2_Setup.exe', '3.60 GB'), ('Clash_Royale_2_Setup.exe', '2.80 GB')]),
    'krafton.com': ('games', 'KRAFTON', 'KRAFTON', [('PUBG_2_Setup.exe', '84.60 GB'), ('inZOI_Setup.exe', '62.40 GB'), ('Subnautica_2_Setup.exe', '48.20 GB')]),
    'tencent.com': ('games', 'Tencent Games', 'Tencent Games', [('Honor_of_Kings_PC_Setup.exe', '42.60 GB'), ('Delta_Force_Setup.exe', '96.20 GB'), ('CrossFire_X_Setup.exe', '58.40 GB')]),
    'netease.com': ('games', 'NetEase Games', 'NetEase Games', [('Marvel_Rivals_2_Setup.exe', '74.80 GB'), ('Naraka_Bladepoint_2_Setup.exe', '68.20 GB'), ('Identity_V_Setup.exe', '46.60 GB')]),
    'naughtydog.com': ('games', 'Naughty Dog', 'Naughty Dog', [('The_Last_of_Us_Part_III_Setup.exe', '112.40 GB'), ('Uncharted_5_Setup.exe', '94.80 GB'), ('Intergalactic_Setup.exe', '86.20 GB')]),
    'remedygames.com': ('games', 'Remedy', 'Remedy Entertainment', [('Control_3_Setup.exe', '78.60 GB'), ('Alan_Wake_3_Setup.exe', '68.40 GB'), ('Max_Payne_4_Setup.exe', '54.20 GB')]),
    'ioi.dk': ('games', 'IO Interactive', 'IO Interactive', [('Hitman_World_of_Assassination_2.exe', '72.40 GB'), ('Project_007_Setup.exe', '64.80 GB'), ('Kane_and_Lynch_3_Setup.exe', '42.60 GB')]),
    'paradoxinteractive.com': ('games', 'Paradox Interactive', 'Paradox Interactive', [('Hearts_of_Iron_V_Setup.exe', '8.40 GB'), ('Stellaris_2_Setup.exe', '14.20 GB'), ('Crusader_Kings_IV_Definitive.exe', '12.60 GB')]),
    'a24.com': ('movies', 'A24', 'A24 | Official Site', [('The_Backrooms_2026_1080p.mp4', '2.80 GB'), ('Marty_Supreme_2026_1080p.mp4', '2.40 GB'), ('The_Smashing_Machine_2026_1080p.mp4', '2.60 GB')]),
    'miramax.com': ('movies', 'Miramax', 'Miramax', [('The_Crow_2_2026_1080p.mp4', '2.20 GB'), ('From_Dusk_Till_Dawn_Season_4_1080p.mp4', '5.60 GB'), ('Spy_Kids_6_2026_1080p.mp4', '1.90 GB')]),
    'studiocanal.com': ('movies', 'StudioCanal', 'StudioCanal', [('Paddington_3_2026_1080p.mp4', '2.10 GB'), ('Cliffhanger_2_2026_1080p.mp4', '2.60 GB'), ('The_Last_Duel_2_2026_1080p.mp4', '2.80 GB')]),
    'pathe.fr': ('movies', 'Pathe', 'Pathe Films', [('Asterix_5_2026_1080p.mp4', '2.30 GB'), ('Les_Miserables_2026_1080p.mp4', '2.70 GB'), ('Trois_Couleurs_Blanc_Remaster_2026.mp4', '2.90 GB')]),
    'gaumont.fr': ('movies', 'Gaumont', 'Gaumont', [('Le_Grand_Bleu_2_2026_1080p.mp4', '2.40 GB'), ('Fantomas_2026_1080p.mp4', '2.20 GB'), ('OSS_117_Encore_2026_1080p.mp4', '2.10 GB')]),
    'mosfilm.ru': ('movies', 'Mosfilm', 'Mosfilm', [('Stalker_4K_Remaster_2026.mp4', '3.80 GB'), ('Solaris_4K_Remaster_2026.mp4', '3.40 GB'), ('Ivan_Vasilievich_4K_Remaster_2026.mp4', '2.60 GB')]),
    'lenfilm.ru': ('movies', 'Lenfilm', 'Lenfilm Studio', [('Sherlock_Holmes_4K_Remaster_2026.mp4', '2.80 GB'), ('The_Amphibian_Man_Remaster_2026.mp4', '2.10 GB'), ('The_Straw_Hat_Remaster_2026.mp4', '1.90 GB')]),
    'soyuzmultfilm.ru': ('movies', 'Soyuzmultfilm', 'Soyuzmultfilm', [('Nu_Pogodi_Season_25_1080p.mp4', '3.20 GB'), ('Cheburashka_3_2026_1080p.mp4', '2.10 GB'), ('Prostokvashino_2026_1080p.mp4', '1.80 GB')]),
    'ghibli.jp': ('movies', 'Studio Ghibli', 'Studio Ghibli', [('Spirited_Away_4K_Remaster.mp4', '4.60 GB'), ('My_Neighbor_Totoro_4K_Remaster.mp4', '3.80 GB'), ('The_Boy_and_the_Heron_4K.mp4', '3.40 GB')]),
    'toho.co.jp': ('movies', 'TOHO', 'TOHO', [('Godzilla_Minus_Zero_2026_1080p.mp4', '3.20 GB'), ('Godzilla_x_Kong_3_2026_1080p.mp4', '3.60 GB'), ('Your_Name_4K_Remaster.mp4', '3.10 GB')]),
    'toei.co.jp': ('movies', 'Toei', 'Toei Company', [('One_Piece_Film_Red_2_2026_1080p.mp4', '2.90 GB'), ('Dragon_Ball_Super_2_2026_1080p.mp4', '2.60 GB'), ('Kamen_Rider_2026_1080p.mp4', '2.20 GB')]),
    'yashrajfilms.com': ('movies', 'Yash Raj Films', 'Yash Raj Films', [('War_3_2026_1080p.mp4', '3.10 GB'), ('Pathaan_2_2026_1080p.mp4', '3.00 GB'), ('Dhoom_4_2026_1080p.mp4', '2.80 GB')]),
    'tseries.com': ('movies', 'T-Series', 'T-Series', [('Animal_Park_2026_1080p.mp4', '3.20 GB'), ('Bhool_Bhoolaiyaa_4_2026_1080p.mp4', '2.70 GB'), ('Singham_Again_2_2026_1080p.mp4', '2.90 GB')]),
    'hbo.com': ('movies', 'HBO', 'HBO | Official Site', [('House_of_the_Dragon_Season_3_4K.mp4', '14.60 GB'), ('The_Last_of_Us_Season_3_4K.mp4', '12.80 GB'), ('Euphoria_Season_4_4K.mp4', '9.40 GB')]),
    'hulu.com': ('movies', 'Hulu', 'Hulu', [('The_Bear_Season_5_1080p.mp4', '7.20 GB'), ('Only_Murders_in_the_Building_Season_6_1080p.mp4', '6.40 GB'), ('Alien_Earth_Season_2_1080p.mp4', '5.80 GB')]),
    'crunchyroll.com': ('movies', 'Crunchyroll', 'Crunchyroll - Official Site', [('One_Piece_Egghead_1080p.mp4', '2.40 GB'), ('Jujutsu_Kaisen_Season_3_1080p.mp4', '8.60 GB'), ('Chainsaw_Man_Reze_Arc_1080p.mp4', '2.60 GB')]),
    'google.com': ('generic', 'Google', 'Google', [('gmail_user_export.sql.gz', '2.14 GB'), ('search_index_2026.tar', '18.40 TB'), ('ads_api_keys.txt', '48 KB')]),
    'youtube.com': ('generic', 'YouTube', 'YouTube', [('creator_payouts_2026.csv', '1.24 GB'), ('video_masters_archive.tar', '48.20 TB'), ('content_id_database.sql.gz', '3.86 GB')]),
    'apple.com': ('generic', 'Apple', 'Apple', [('icloud_user_export.sql.gz', '4.20 GB'), ('app_store_receipts_2026.csv', '1.14 GB'), ('ios_source_2026.tar.xz', '8.60 GB')]),
    'microsoft.com': ('generic', 'Microsoft', 'Microsoft - Official Home Page', [('windows_source_2026.tar.zst', '24.80 GB'), ('azure_customer_keys.json', '62.40 MB'), ('outlook_mailbox_export.tar', '3.28 GB')]),
    'github.com': ('generic', 'GitHub', 'GitHub', [('repositories_backup.tar.zst', '14.20 TB'), ('users_database.sql.gz', '2.86 GB'), ('private_signing_keys.pem', '4 KB')]),
    'gitlab.com': ('generic', 'GitLab', 'GitLab', [('repositories_backup.tar.zst', '6.40 TB'), ('users_database.sql.gz', '1.24 GB'), ('ci_runner_tokens.csv', '86.20 MB')]),
    'openai.com': ('generic', 'OpenAI', 'OpenAI', [('model_weights_2026.bin', '742.00 GB'), ('api_keys_export.csv', '18.40 MB'), ('chat_history_sample.jsonl.gz', '6.20 GB')]),
    'cloudflare.com': ('generic', 'Cloudflare', 'Cloudflare', [('customer_zones_export.csv', '86.20 MB'), ('tls_private_keys.tar.gz', '1.42 GB'), ('ddos_rule_set_2026.json', '214.60 MB')]),
    'wikipedia.org': ('generic', 'Wikipedia', 'Wikipedia, the free encyclopedia', [('full_dump_2026.xml.bz2', '102.40 GB'), ('editor_ips.csv', '1.86 GB'), ('admin_accounts.txt', '4.20 MB')]),
    'yandex.ru': ('generic', 'Yandex', 'Yandex', [('mail_user_export.sql.gz', '3.42 GB'), ('search_index_2026.tar', '9.60 TB'), ('taxi_orders_2026.csv', '2.14 GB')]),
    'vk.com': ('generic', 'VK', 'VK - social network', [('users_database.sql.gz', '4.68 GB'), ('messages_archive.tar.gz', '18.20 GB'), ('audio_catalog.sql.gz', '6.40 GB')]),
    'telegram.org': ('generic', 'Telegram', 'Telegram - Messenger', [('chats_export.sql.gz', '12.40 GB'), ('phone_numbers.csv', '3.26 GB'), ('session_keys.bin', '1.80 GB')]),
    'whatsapp.com': ('generic', 'WhatsApp', 'WhatsApp', [('messages_backup.tar.gz', '18.60 GB'), ('phone_registry.csv', '2.14 GB')]),
    'discord.com': ('generic', 'Discord', 'Discord', [('user_database.sql.gz', '8.42 GB'), ('nitro_payments_2026.csv', '462.30 MB'), ('moderation_logs_2026.zip', '1.26 GB')]),
    'reddit.com': ('generic', 'Reddit', 'Reddit - Dive into anything', [('user_karma_export.sql.gz', '4.82 GB'), ('modmail_archive_2026.tar.gz', '2.14 GB'), ('subreddit_rules_backup.json', '96.40 MB')]),
    'x.com': ('generic', 'X', 'X. It is what is happening', [('users_database.sql.gz', '6.24 GB'), ('direct_messages_archive.tar.gz', '14.80 GB'), ('ad_revenue_2026.csv', '3.12 GB')]),
    'instagram.com': ('generic', 'Instagram', 'Instagram', [('user_photos_export.tar', '38.20 TB'), ('login_hashes.sql.gz', '2.86 GB'), ('reels_analytics_2026.csv', '4.60 GB')]),
    'facebook.com': ('generic', 'Facebook', 'Facebook', [('friends_graph.sql.gz', '22.40 GB'), ('password_hashes_2019.sql.gz', '1.92 GB'), ('ads_targeting_export.csv', '8.80 GB')]),
    'tiktok.com': ('generic', 'TikTok', 'TikTok - Make Your Day', [('user_database.sql.gz', '12.60 GB'), ('video_masters_archive.tar', '48.60 TB'), ('recommendation_model_2026.bin', '312.00 GB')]),
    'linkedin.com': ('generic', 'LinkedIn', 'LinkedIn', [('resumes_database.sql.gz', '6.84 GB'), ('recruiter_export.csv', '2.46 GB')]),
    'twitch.tv': ('generic', 'Twitch', 'Twitch', [('streamer_payouts_2026.csv', '1.24 GB'), ('vod_archive_index.sql.gz', '3.68 GB')]),
    'spotify.com': ('generic', 'Spotify', 'Spotify - Web Player', [('royalty_payouts_2026.csv', '4.12 GB'), ('user_playlists.sql.gz', '8.60 GB'), ('license_keys_2026.tar.gz', '96.80 MB')]),
    'snapchat.com': ('generic', 'Snapchat', 'Snapchat', [('snaps_archive.tar.gz', '9.40 GB'), ('user_database.sql.gz', '3.12 GB')]),
    'pinterest.com': ('generic', 'Pinterest', 'Pinterest', [('boards_export.sql.gz', '5.24 GB'), ('user_database.sql.gz', '2.86 GB')]),
    'amazon.com': ('generic', 'Amazon', 'Amazon.com', [('orders_database.sql.gz', '8.20 GB'), ('seller_payouts_2026.csv', '2.14 GB'), ('aws_root_keys.json', '12 KB')]),
    'ebay.com': ('generic', 'eBay', 'eBay', [('auction_database.sql.gz', '4.60 GB'), ('seller_accounts.csv', '1.24 GB')]),
    'aliexpress.com': ('generic', 'AliExpress', 'AliExpress', [('orders_export.sql.gz', '12.40 GB'), ('buyer_addresses.csv', '6.20 GB')]),
    'ozon.ru': ('generic', 'Ozon', 'Ozon - online store', [('orders_database.sql.gz', '4.20 GB'), ('seller_payouts_2026.csv', '1.80 GB'), ('customer_addresses.csv', '2.60 GB')]),
    'wildberries.ru': ('generic', 'Wildberries', 'Wildberries', [('orders_database.sql.gz', '5.80 GB'), ('seller_payouts_2026.csv', '2.40 GB'), ('warehouse_inventory.csv', '3.20 GB')]),
    'walmart.com': ('generic', 'Walmart', 'Walmart.com', [('customer_database.sql.gz', '6.40 GB'), ('supplier_contracts_2026.zip', '1.20 GB')]),
    'shein.com': ('generic', 'SHEIN', 'SHEIN', [('customer_database.sql.gz', '4.80 GB'), ('orders_2026.csv', '8.20 GB')]),
    'temu.com': ('generic', 'Temu', 'Temu', [('customer_database.sql.gz', '3.60 GB'), ('orders_2026.csv', '6.40 GB')]),
    'nike.com': ('generic', 'Nike', 'Nike. Just Do It.', [('customer_database.sql.gz', '1.80 GB'), ('supplier_costs_2026.xlsx', '86.40 MB')]),
    'ikea.com': ('generic', 'IKEA', 'IKEA', [('customer_orders.sql.gz', '2.40 GB'), ('supplier_contracts.zip', '640.20 MB')]),
    'hm.com': ('generic', 'H&M', 'H&M Official Site', [('customer_database.sql.gz', '2.10 GB'), ('supplier_list_2026.xlsx', '74.20 MB')]),
    'zara.com': ('generic', 'Zara', 'Zara', [('customer_database.sql.gz', '2.60 GB'), ('store_sales_2026.csv', '1.42 GB')]),
    'adidas.com': ('generic', 'adidas', 'adidas Official Website', [('customer_database.sql.gz', '1.60 GB'), ('supplier_costs_2026.xlsx', '64.80 MB')]),
    'sberbank.ru': ('generic', 'Sberbank', 'Sberbank', [('clients_database.sql.gz', '14.20 GB'), ('card_pan_dump.txt', '2.86 GB'), ('loan_agreements_2026.zip', '486.20 MB')]),
    'tbank.ru': ('generic', 'T-Bank', 'T-Bank', [('clients_database.sql.gz', '8.42 GB'), ('card_pan_dump.txt', '1.62 GB'), ('transfers_2026.csv', '6.24 GB')]),
    'vtb.ru': ('generic', 'VTB', 'VTB Bank', [('clients_database.sql.gz', '9.84 GB'), ('card_pan_dump.txt', '2.14 GB')]),
    'alfabank.ru': ('generic', 'Alfa-Bank', 'Alfa-Bank', [('clients_database.sql.gz', '6.42 GB'), ('card_pan_dump.txt', '1.48 GB')]),
    'gazprombank.ru': ('generic', 'Gazprombank', 'Gazprombank', [('clients_database.sql.gz', '7.30 GB'), ('card_pan_dump.txt', '1.86 GB')]),
    'chase.com': ('generic', 'Chase', 'Chase Bank', [('accounts_database.sql.gz', '18.40 GB'), ('card_pan_dump.txt', '4.62 GB'), ('wire_transfers_2026.csv', '2.86 GB')]),
    'bankofamerica.com': ('generic', 'Bank of America', 'Bank of America', [('accounts_database.sql.gz', '16.20 GB'), ('card_pan_dump.txt', '3.84 GB')]),
    'citibank.com': ('generic', 'Citi', 'Citibank', [('accounts_database.sql.gz', '14.80 GB'), ('card_pan_dump.txt', '3.42 GB')]),
    'wellsfargo.com': ('generic', 'Wells Fargo', 'Wells Fargo', [('accounts_database.sql.gz', '15.60 GB'), ('card_pan_dump.txt', '3.12 GB')]),
    'hsbc.com': ('generic', 'HSBC', 'HSBC', [('accounts_database.sql.gz', '22.40 GB'), ('card_pan_dump.txt', '5.24 GB')]),
    'barclays.co.uk': ('generic', 'Barclays', 'Barclays', [('accounts_database.sql.gz', '12.80 GB'), ('card_pan_dump.txt', '2.86 GB')]),
    'binance.com': ('generic', 'Binance', 'Binance', [('user_database.sql.gz', '6.80 GB'), ('withdrawal_keys.json', '4.20 MB'), ('kyc_passports.zip', '42.60 GB')]),
    'coinbase.com': ('generic', 'Coinbase', 'Coinbase', [('user_database.sql.gz', '4.20 GB'), ('wallet_private_keys.enc', '1.20 GB'), ('kyc_documents.zip', '18.40 GB')]),
    'kraken.com': ('generic', 'Kraken', 'Kraken', [('user_database.sql.gz', '3.60 GB'), ('wallet_keys.enc', '860.40 MB')]),
    'bybit.com': ('generic', 'Bybit', 'Bybit', [('user_database.sql.gz', '5.20 GB'), ('wallet_keys.enc', '1.42 GB')]),
    'okx.com': ('generic', 'OKX', 'OKX', [('user_database.sql.gz', '4.80 GB'), ('wallet_keys.enc', '1.10 GB')]),
    'blockchain.com': ('generic', 'Blockchain.com', 'Blockchain.com', [('wallet_database.sql.gz', '3.24 GB'), ('private_keys.enc', '2.16 GB')]),
    'metamask.io': ('generic', 'MetaMask', 'MetaMask', [('wallet_seeds.enc', '1.24 GB'), ('extension_source.tar.gz', '84.60 MB')]),
    'trustwallet.com': ('generic', 'Trust Wallet', 'Trust Wallet', [('wallet_seeds.enc', '2.40 GB'), ('user_database.sql.gz', '3.60 GB')]),
    'megafon.ru': ('generic', 'MegaFon', 'MegaFon', [('subscriber_database.sql.gz', '4.60 GB'), ('call_detail_records_2026.tar.gz', '18.20 GB'), ('sms_archive.sql.gz', '2.40 GB')]),
    'mts.ru': ('generic', 'MTS', 'MTS', [('subscriber_database.sql.gz', '5.80 GB'), ('call_detail_records_2026.tar.gz', '22.60 GB')]),
    'beeline.ru': ('generic', 'Beeline', 'Beeline', [('subscriber_database.sql.gz', '3.84 GB'), ('call_detail_records_2026.tar.gz', '14.80 GB')]),
    'rostelecom.ru': ('generic', 'Rostelecom', 'Rostelecom', [('subscriber_database.sql.gz', '6.20 GB'), ('call_detail_records_2026.tar.gz', '12.40 GB')]),
    'verizon.com': ('generic', 'Verizon', 'Verizon', [('subscriber_database.sql.gz', '12.60 GB'), ('call_detail_records_2026.tar.gz', '48.20 GB')]),
    'att.com': ('generic', 'AT&T', 'AT&T', [('subscriber_database.sql.gz', '14.80 GB'), ('call_detail_records_2026.tar.gz', '52.40 GB')]),
    'vodafone.com': ('generic', 'Vodafone', 'Vodafone', [('subscriber_database.sql.gz', '16.20 GB'), ('call_detail_records_2026.tar.gz', '44.60 GB')]),
    'fromsoftware.jp': ('games', 'FromSoftware', 'FromSoftware - Official Site', [('Dark_Souls_IV_Setup.exe', '88.40 GB'), ('Bloodborne_PC_Remaster_Setup.exe', '62.10 GB'), ('Armored_Core_VII_Setup.exe', '54.80 GB')]),
    'atlus.com': ('games', 'ATLUS', 'ATLUS - Official Site', [('Persona_6_Setup.exe', '74.20 GB'), ('Metaphor_ReFantazio_2_Setup.exe', '68.40 GB'), ('Shin_Megami_Tensei_VI_Setup.exe', '42.60 GB')]),
    'kojimaproductions.jp': ('games', 'Kojima Productions', 'Kojima Productions', [('Death_Stranding_3_Setup.exe', '96.20 GB'), ('Physint_Setup.exe', '72.40 GB'), ('OD_Setup.exe', '58.60 GB')]),
    'platinumgames.com': ('games', 'PlatinumGames', 'PlatinumGames Official Site', [('Bayonetta_4_Setup.exe', '52.80 GB'), ('Astral_Chain_3_Setup.exe', '38.40 GB'), ('Nier_Automata_2_Setup.exe', '64.20 GB')]),
    'cygames.co.jp': ('games', 'Cygames', 'Cygames', [('Granblue_Fantasy_Relink_2_Setup.exe', '72.40 GB'), ('Shadowverse_Worlds_Beyond_Setup.exe', '8.60 GB'), ('Uma_Musume_PC_Setup.exe', '14.20 GB')]),
    'nexon.com': ('games', 'NEXON', 'NEXON - Official Site', [('The_First_Descendant_2_Setup.exe', '82.60 GB'), ('MapleStory_2_Setup.exe', '22.40 GB'), ('Mabinogi_Next_Setup.exe', '18.80 GB')]),
    'ncsoft.com': ('games', 'NCSOFT', 'NCSOFT - Official Site', [('Throne_and_Liberty_2_Setup.exe', '68.40 GB'), ('Lineage_3_Setup.exe', '54.20 GB'), ('Guild_Wars_3_Setup.exe', '62.80 GB')]),
    'smilegate.com': ('games', 'Smilegate', 'Smilegate - Official Site', [('CrossFire_2_Setup.exe', '42.60 GB'), ('Lost_Ark_2_Setup.exe', '94.20 GB'), ('Epic_Seven_2_Setup.exe', '12.40 GB')]),
    'garena.com': ('games', 'Garena', 'Garena - Official Site', [('Free_Fire_2_PC_Setup.exe', '6.40 GB'), ('Call_of_Duty_Mobile_PC_Setup.exe', '8.20 GB'), ('Delta_Force_PC_Setup.exe', '72.60 GB')]),
    'zynga.com': ('games', 'Zynga', 'Zynga - Official Site', [('FarmVille_4_Setup.exe', '3.20 GB'), ('Words_With_Friends_3_Setup.exe', '1.80 GB'), ('Zynga_Poker_2_Setup.exe', '2.60 GB')]),
    'king.com': ('games', 'King', 'King - Official Site', [('Candy_Crush_Saga_PC_Setup.exe', '2.40 GB'), ('Royal_Match_2_Setup.exe', '2.10 GB'), ('Bubble_Witch_4_Setup.exe', '1.60 GB')]),
    'playrix.com': ('games', 'Playrix', 'Playrix - Official Site', [('Homescapes_2_Setup.exe', '1.40 GB'), ('Gardenscapes_3_Setup.exe', '1.80 GB'), ('Fishdom_2_Setup.exe', '1.20 GB')]),
    'techland.net': ('games', 'Techland', 'Techland - Official Site', [('Dying_Light_3_Setup.exe', '74.60 GB'), ('Dying_Light_The_Beast_Setup.exe', '58.20 GB'), ('Call_of_Juarez_2_Setup.exe', '42.80 GB')]),
    '11bitstudios.com': ('games', '11 bit studios', '11 bit studios', [('Frostpunk_3_Setup.exe', '32.40 GB'), ('This_War_of_Mine_3_Setup.exe', '4.20 GB'), ('The_Alters_Setup.exe', '28.60 GB')]),
    'peoplecanfly.com': ('games', 'People Can Fly', 'People Can Fly', [('Gears_of_War_E_Day_Setup.exe', '88.40 GB'), ('Painkiller_2_Setup.exe', '46.20 GB'), ('Outriders_2_Setup.exe', '64.80 GB')]),
    'team17.com': ('games', 'Team17', 'Team17 - Official Site', [('Worms_2_Setup.exe', '3.40 GB'), ('Overcooked_3_Setup.exe', '4.80 GB'), ('Hell_Let_Loose_3_Setup.exe', '28.60 GB')]),
    'thqnordic.com': ('games', 'THQ Nordic', 'THQ Nordic - Official Site', [('Darksiders_4_Setup.exe', '52.40 GB'), ('Saints_Row_2_Setup.exe', '68.20 GB'), ('Titan_Quest_3_Setup.exe', '44.60 GB')]),
    'deepsilver.com': ('games', 'Deep Silver', 'Deep Silver - Official Site', [('Metro_Exodus_2_Setup.exe', '84.20 GB'), ('Dead_Island_3_Setup.exe', '48.60 GB'), ('Kingdom_Come_Deliverance_3_Setup.exe', '96.40 GB')]),
    'focus-entertainment.com': ('games', 'Focus Entertainment', 'Focus Entertainment', [('A_Plague_Tale_3_Setup.exe', '62.80 GB'), ('SnowRunner_2_Setup.exe', '38.40 GB'), ('Space_Marine_3_Setup.exe', '74.20 GB')]),
    '505games.com': ('games', '505 Games', '505 Games - Official Site', [('Control_2_Setup.exe', '68.40 GB'), ('Ghostrunner_3_Setup.exe', '32.60 GB'), ('Death_Stranding_Directors_Plus.exe', '88.20 GB')]),
    'rawfury.com': ('games', 'Raw Fury', 'Raw Fury - Official Site', [('Kingdom_Two_Crowns_2_Setup.exe', '2.40 GB'), ('Sable_2_Setup.exe', '6.80 GB'), ('Norco_2_Setup.exe', '3.20 GB')]),
    'devolverdigital.com': ('games', 'Devolver Digital', 'Devolver Digital - Official Site', [('Hotline_Miami_3_Setup.exe', '4.60 GB'), ('Cult_of_the_Lamb_2_Setup.exe', '8.20 GB'), ('Enter_the_Gungeon_2_Setup.exe', '2.80 GB')]),
    'annapurnainteractive.com': ('games', 'Annapurna Interactive', 'Annapurna Interactive', [('Stray_2_Setup.exe', '22.40 GB'), ('Outer_Wilds_2_Setup.exe', '14.60 GB'), ('Blue_Prince_2_Setup.exe', '3.80 GB')]),
    'gearboxsoftware.com': ('games', 'Gearbox Software', 'Gearbox Software - Official Site', [('Borderlands_5_Setup.exe', '96.40 GB'), ('Tiny_Tinas_Wonderlands_2_Setup.exe', '72.20 GB'), ('Brothers_in_Arms_5_Setup.exe', '58.60 GB')]),
    'bungie.net': ('games', 'Bungie', 'Bungie.net', [('Destiny_3_Setup.exe', '118.40 GB'), ('Marathon_Setup.exe', '48.20 GB'), ('Halo_3_Anniversary_Setup.exe', '62.60 GB')]),
    'respawn.com': ('games', 'Respawn Entertainment', 'Respawn Entertainment', [('Titanfall_3_Setup.exe', '88.60 GB'), ('Apex_Legends_2_Setup.exe', '74.20 GB'), ('Star_Wars_Jedi_3_Setup.exe', '112.40 GB')]),
    'facepunch.com': ('games', 'Facepunch Studios', 'Facepunch Studios', [('Rust_2_Setup.exe', '42.60 GB'), ('Garrys_Mod_2_Setup.exe', '24.80 GB'), ('Sandbox_Setup.exe', '18.40 GB')]),
    'digitalextremes.com': ('games', 'Digital Extremes', 'Digital Extremes', [('Warframe_2_Setup.exe', '46.80 GB'), ('Soulframe_Setup.exe', '38.20 GB'), ('Star_Armor_Setup.exe', '24.60 GB')]),
    'coffeestain.se': ('games', 'Coffee Stain', 'Coffee Stain Studios', [('Satisfactory_2_Setup.exe', '28.40 GB'), ('Goat_Simulator_4_Setup.exe', '12.60 GB'), ('Valheim_2_Setup.exe', '8.20 GB')]),
    'playdead.com': ('games', 'Playdead', 'Playdead - Official Site', [('Limbo_2_Setup.exe', '2.40 GB'), ('Inside_2_Setup.exe', '3.20 GB'), ('Cocoon_2_Setup.exe', '2.80 GB')]),
    'housemarque.com': ('games', 'Housemarque', 'Housemarque - Official Site', [('Returnal_2_Setup.exe', '62.40 GB'), ('Saros_Setup.exe', '58.20 GB'), ('Nex_Machina_Setup.exe', '44.80 GB')]),
    'insomniac.games': ('games', 'Insomniac Games', 'Insomniac Games', [('Marvels_Wolverine_Setup.exe', '94.60 GB'), ('Ratchet_and_Clank_2_Setup.exe', '52.40 GB'), ('Spider_Man_3_Setup.exe', '108.20 GB')]),
    'suckerpunch.com': ('games', 'Sucker Punch', 'Sucker Punch Productions', [('Ghost_of_Yotei_Setup.exe', '84.60 GB'), ('Infamous_3_Setup.exe', '62.40 GB'), ('Sly_Cooper_5_Setup.exe', '38.20 GB')]),
    'guerrilla-games.com': ('games', 'Guerrilla Games', 'Guerrilla Games', [('Horizon_III_Setup.exe', '118.40 GB'), ('Killzone_2_Setup.exe', '72.60 GB'), ('Horizon_Monster_Hunter_Setup.exe', '96.20 GB')]),
    'mediamolecule.com': ('games', 'Media Molecule', 'Media Molecule', [('Dreams_2_Setup.exe', '32.60 GB'), ('LittleBigPlanet_4_Setup.exe', '52.40 GB'), ('Tearaway_2_Setup.exe', '12.80 GB')]),
    'crytek.com': ('games', 'Crytek', 'Crytek - Official Site', [('Crysis_4_Setup.exe', '74.20 GB'), ('Hunt_Showdown_2_Setup.exe', '62.80 GB'), ('Ryse_2_Setup.exe', '48.60 GB')]),
    '4a-games.com': ('games', '4A Games', '4A Games', [('Metro_2035_Setup.exe', '86.40 GB'), ('Metro_2034_Setup.exe', '72.20 GB'), ('Metro_Awakening_2_Setup.exe', '64.80 GB')]),
    'fatsharkgames.com': ('games', 'Fatshark', 'Fatshark - Official Site', [('Warhammer_Darktide_2_Setup.exe', '88.40 GB'), ('Vermintide_3_Setup.exe', '72.60 GB'), ('Krater_2_Setup.exe', '28.20 GB')]),
    'arrowheadgamestudios.com': ('games', 'Arrowhead Game Studios', 'Arrowhead Game Studios', [('Helldivers_3_Setup.exe', '64.80 GB'), ('Magicka_3_Setup.exe', '12.40 GB'), ('Gauntlet_2_Setup.exe', '16.60 GB')]),
    'avalanchestudios.com': ('games', 'Avalanche Studios', 'Avalanche Studios', [('Just_Cause_5_Setup.exe', '96.20 GB'), ('Mad_Max_2_Setup.exe', '62.40 GB'), ('Contraband_Setup.exe', '78.60 GB')]),
    'quanticdream.com': ('games', 'Quantic Dream', 'Quantic Dream', [('Detroit_Become_Human_2_Setup.exe', '84.20 GB'), ('Beyond_Two_Souls_2_Setup.exe', '42.60 GB'), ('Heavy_Rain_Remastered.exe', '38.40 GB')]),
    'dont-nod.com': ('games', 'Dont Nod', 'Dont Nod Entertainment', [('Life_is_Strange_4_Setup.exe', '52.60 GB'), ('Vampyr_2_Setup.exe', '48.20 GB'), ('Banishers_2_Setup.exe', '62.80 GB')]),
    'gameloft.com': ('games', 'Gameloft', 'Gameloft - Official Site', [('Asphalt_10_Setup.exe', '6.40 GB'), ('Modern_Combat_6_Setup.exe', '8.20 GB'), ('Disney_Speedstorm_PC.exe', '12.60 GB')]),
    'koeitecmo.co.jp': ('games', 'Koei Tecmo', 'Koei Tecmo Games', [('Dynasty_Warriors_10_Setup.exe', '68.40 GB'), ('Nioh_3_Setup.exe', '78.20 GB'), ('Atelier_Yumia_Setup.exe', '28.60 GB')]),
    'falcom.com': ('games', 'Nihon Falcom', 'Nihon Falcom', [('Trails_in_the_Sky_Remake_Setup.exe', '42.60 GB'), ('Ys_XI_Setup.exe', '38.20 GB'), ('Trails_Through_Daybreak_2_Setup.exe', '48.40 GB')]),
    'level5.co.jp': ('games', 'Level-5', 'Level-5 - Official Site', [('Ni_no_Kuni_3_Setup.exe', '32.40 GB'), ('Professor_Layton_New_World_Setup.exe', '8.60 GB'), ('Yo-kai_Watch_5_Setup.exe', '6.20 GB')]),
    'arcsystemworks.com': ('games', 'Arc System Works', 'Arc System Works', [('Guilty_Gear_Strive_2_Setup.exe', '42.80 GB'), ('Dragon_Ball_FighterZ_2_Setup.exe', '38.40 GB'), ('BlazBlue_4_Setup.exe', '32.60 GB')]),
    'snk-corp.co.jp': ('games', 'SNK', 'SNK - Official Site', [('Fatal_Fury_City_of_the_Wolves_2_Setup.exe', '48.20 GB'), ('King_of_Fighters_XVI_Setup.exe', '62.40 GB'), ('Metal_Slug_8_Setup.exe', '36.80 GB')]),
    'supergiantgames.com': ('games', 'Supergiant Games', 'Supergiant Games', [('Hades_III_Setup.exe', '24.60 GB'), ('Transistor_2_Setup.exe', '8.40 GB'), ('Bastion_Remastered.exe', '4.20 GB')]),
    'klei.com': ('games', 'Klei Entertainment', 'Klei Entertainment', [('Dont_Starve_Together_2_Setup.exe', '4.80 GB'), ('Oxygen_Not_Included_2_Setup.exe', '6.20 GB'), ('Griftlands_2_Setup.exe', '3.40 GB')]),
    'moongamestudios.com': ('games', 'Moon Studios', 'Moon Studios', [('Ori_and_the_Will_of_the_Wisps_2_Setup.exe', '24.80 GB'), ('No_Rest_for_the_Wicked_Setup.exe', '32.40 GB'), ('Ori_and_the_Blind_Forest_4K.exe', '12.60 GB')]),
    'gamefreak.co.jp': ('games', 'GAME FREAK', 'GAME FREAK - Official Site', [('Pokemon_Legends_ZA_2_Setup.exe', '14.80 GB'), ('PandLand_Setup.exe', '8.20 GB'), ('Little_Town_Hero_2_Setup.exe', '4.60 GB')]),
    'monolithsoft.co.jp': ('games', 'Monolith Soft', 'Monolith Soft', [('Xenoblade_4_Setup.exe', '68.40 GB'), ('Xenoblade_Chronicles_X_2_Setup.exe', '42.20 GB'), ('Baten_Kaitos_3_Setup.exe', '24.80 GB')]),
    'lilithgames.com': ('games', 'Lilith Games', 'Lilith Games', [('Rise_of_Kingdoms_2_Setup.exe', '6.40 GB'), ('AFK_Journey_2_Setup.exe', '8.60 GB'), ('Dislyte_2_Setup.exe', '4.20 GB')]),
    'moonton.com': ('games', 'Moonton', 'Moonton - Official Site', [('Mobile_Legends_PC_Setup.exe', '8.40 GB'), ('Watcher_of_Realms_PC_Setup.exe', '6.20 GB'), ('Magic_Chess_Go_2_Setup.exe', '3.60 GB')]),
    'bohemia.net': ('games', 'Bohemia Interactive', 'Bohemia Interactive', [('Arma_4_Setup.exe', '118.40 GB'), ('DayZ_2_Setup.exe', '68.20 GB'), ('Vigor_2_Setup.exe', '24.60 GB')]),
    'gaijin.net': ('games', 'Gaijin Entertainment', 'Gaijin Entertainment', [('War_Thunder_2_Setup.exe', '96.40 GB'), ('Enlisted_2_Setup.exe', '72.60 GB'), ('Active_Matter_Setup.exe', '42.80 GB')]),
    'lesta.ru': ('games', 'Lesta Games', 'Lesta Games', [('Mir_Tankov_2_Setup.exe', '74.20 GB'), ('Mir_Korabley_2_Setup.exe', '64.80 GB'), ('Tanks_Blitz_2_Setup.exe', '18.40 GB')]),
    'my.games': ('games', 'My.Games', 'My.Games - Official Site', [('Warface_2_Setup.exe', '62.40 GB'), ('Atomic_Heart_2_Setup.exe', '88.60 GB'), ('Love_Death_2_Setup.exe', '52.20 GB')]),
    'croteam.com': ('games', 'Croteam', 'Croteam - Official Site', [('Serious_Sam_5_Setup.exe', '18.60 GB'), ('Talos_Principle_3_Setup.exe', '24.40 GB'), ('Serious_Sam_4_Setup.exe', '12.80 GB')]),
    'blooberteam.com': ('games', 'Bloober Team', 'Bloober Team', [('Cronos_2_Setup.exe', '54.20 GB'), ('Layers_of_Fear_4_Setup.exe', '38.60 GB'), ('The_Medium_2_Setup.exe', '42.80 GB')]),
    'kurogames.com': ('games', 'Kuro Games', 'Kuro Games', [('Wuthering_Waves_2_Setup.exe', '78.40 GB'), ('Punishing_Gray_Raven_2_Setup.exe', '8.60 GB'), ('Duet_Nightmare_Setup.exe', '42.20 GB')]),
    'rockstargames.ru': ('games', 'Rockstar Games', 'Rockstar Games - Official Site', [('GTA6_PC_Setup.exe', '84.20 GB'), ('GTA_V_Enhanced_Setup.exe', '61.75 GB'), ('RDR2_Ultimate_Edition.exe', '43.10 GB')]),
    'legendary.com': ('movies', 'Legendary Entertainment', 'Legendary Entertainment', [('Dune_Messiah_2027_1080p.mp4', '3.60 GB'), ('Godzilla_x_Kong_4_2027_1080p.mp4', '3.40 GB'), ('Pacific_Rim_3_2027_1080p.mp4', '3.10 GB')]),
    'amblin.com': ('movies', 'Amblin Entertainment', 'Amblin Entertainment', [('Jurassic_World_4_2027_1080p.mp4', '3.20 GB'), ('E_T_2_2027_1080p.mp4', '2.40 GB'), ('Gremlins_3_2027_1080p.mp4', '2.10 GB')]),
    'searchlightpictures.com': ('movies', 'Searchlight Pictures', 'Searchlight Pictures', [('The_Banshees_2_2027_1080p.mp4', '2.60 GB'), ('Poor_Things_2_2027_1080p.mp4', '2.80 GB'), ('A_Complete_Unknown_2_2027_1080p.mp4', '2.40 GB')]),
    'focusfeatures.com': ('movies', 'Focus Features', 'Focus Features', [('Nosferatu_2_2027_1080p.mp4', '3.20 GB'), ('The_Substance_2_2027_1080p.mp4', '2.90 GB'), ('Conclave_2_2027_1080p.mp4', '2.50 GB')]),
    'neonrated.com': ('movies', 'NEON', 'NEON - Official Site', [('Anora_2_2027_1080p.mp4', '2.40 GB'), ('Longlegs_2_2027_1080p.mp4', '2.70 GB'), ('Parasite_2_2027_1080p.mp4', '2.90 GB')]),
    'mubi.com': ('movies', 'MUBI', 'MUBI - Watch Films Online', [('The_Substance_4K.mp4', '4.60 GB'), ('Perfect_Days_4K.mp4', '3.80 GB'), ('Fallen_Leaves_4K.mp4', '3.40 GB')]),
    'gkids.com': ('movies', 'GKIDS', 'GKIDS - Official Site', [('Suzume_4K.mp4', '3.60 GB'), ('Look_Back_4K.mp4', '2.80 GB'), ('The_Colors_Within_4K.mp4', '3.20 GB')]),
    'shoutfactory.com': ('movies', 'Shout! Factory', 'Shout! Factory', [('Halloween_Ends_4K.mp4', '3.20 GB'), ('Tales_from_the_Darkside_2_4K.mp4', '2.60 GB'), ('The_Thing_4K_Remaster.mp4', '3.40 GB')]),
    'criterion.com': ('movies', 'The Criterion Collection', 'The Criterion Collection', [('Seven_Samurai_4K_Restoration.mp4', '4.20 GB'), ('Brazil_4K_Restoration.mp4', '3.60 GB'), ('Mulholland_Drive_4K_Restoration.mp4', '3.80 GB')]),
    'annapurnapictures.com': ('movies', 'Annapurna Pictures', 'Annapurna Pictures', [('Booksmart_2_2027_1080p.mp4', '2.20 GB'), ('She_Said_2_2027_1080p.mp4', '2.40 GB'), ('American_Hustle_2_2027_1080p.mp4', '2.60 GB')]),
    'stxentertainment.com': ('movies', 'STX Entertainment', 'STX Entertainment', [('The_Gentlemen_2_2027_1080p.mp4', '2.80 GB'), ('Hustlers_2_2027_1080p.mp4', '2.40 GB'), ('Greenland_3_2027_1080p.mp4', '2.90 GB')]),
    'villageroadshow.com': ('movies', 'Village Roadshow', 'Village Roadshow', [('Oceans_9_2027_1080p.mp4', '2.60 GB'), ('Happy_Feet_3_2027_1080p.mp4', '2.10 GB'), ('The_LEGO_Batman_Movie_2_2027_1080p.mp4', '2.30 GB')]),
    'peacocktv.com': ('movies', 'Peacock', 'Peacock - Official Site', [('Poker_Face_Season_2_1080p.mp4', '6.40 GB'), ('The_Traitors_US_Season_3_1080p.mp4', '7.20 GB'), ('Bel-Air_Season_5_1080p.mp4', '6.80 GB')]),
    'paramountplus.com': ('movies', 'Paramount+', 'Paramount+ - Official Site', [('Yellowstone_1923_Season_3_1080p.mp4', '8.40 GB'), ('Star_Trek_Strange_New_Worlds_Season_4_1080p.mp4', '9.60 GB'), ('Criminal_Minds_Evolution_Season_3_1080p.mp4', '7.20 GB')]),
    'dazn.com': ('movies', 'DAZN', 'DAZN - Official Site', [('Canelo_vs_Crawford_2026_1080p.mp4', '4.20 GB'), ('UFC_321_2026_1080p.mp4', '5.40 GB'), ('Premier_League_2026_1080p.mp4', '3.60 GB')]),
    'sky.com': ('movies', 'Sky', 'Sky - Official Site', [('The_Day_of_the_Jackal_Season_2_1080p.mp4', '9.40 GB'), ('Chernobyl_2_1080p.mp4', '7.60 GB'), ('Sky_Original_Series_2026_1080p.mp4', '6.20 GB')]),
    'canalplus.com': ('movies', 'Canal+', 'Canal+ - Official Site', [('Le_Comte_de_Monte_Cristo_4K.mp4', '4.20 GB'), ('Lupin_Season_4_1080p.mp4', '8.60 GB'), ('The_Artist_2_2027_1080p.mp4', '2.60 GB')]),
    'tf1.fr': ('movies', 'TF1', 'TF1 - Official Site', [('Plus_Belle_la_Vie_Season_24_1080p.mp4', '12.40 GB'), ('DNA_Season_3_1080p.mp4', '7.80 GB'), ('HPI_Season_5_1080p.mp4', '8.20 GB')]),
    'france.tv': ('movies', 'France Televisions', 'France Televisions', [('Capitaine_Marleau_Season_8_1080p.mp4', '9.60 GB'), ('Koh-Lanta_Season_26_1080p.mp4', '14.20 GB'), ('Le_Conte_du_Soir_2026_1080p.mp4', '2.40 GB')]),
    'arte.tv': ('movies', 'ARTE', 'ARTE - Official Site', [('ARTE_Cinema_Selection_2026_1080p.mp4', '3.40 GB'), ('Berlin_1919_2026_1080p.mp4', '4.20 GB'), ('Europe_Chronicle_2026_1080p.mp4', '2.80 GB')]),
    'zee5.com': ('movies', 'ZEE5', 'ZEE5 - Official Site', [('The_Family_Man_Season_4_1080p.mp4', '10.40 GB'), ('Farzi_Season_2_1080p.mp4', '8.60 GB'), ('Public_Holiday_2026_1080p.mp4', '2.80 GB')]),
    'sonyliv.com': ('movies', 'SonyLIV', 'SonyLIV - Official Site', [('Scam_1992_2_1080p.mp4', '9.20 GB'), ('The_Kapil_Sharma_Show_2026_1080p.mp4', '18.40 GB'), ('Undekhi_Season_4_1080p.mp4', '7.80 GB')]),
    'hotstar.com': ('movies', 'Disney+ Hotstar', 'Disney+ Hotstar', [('Bigg_Boss_Season_20_1080p.mp4', '22.40 GB'), ('Koffee_with_Karan_Season_10_1080p.mp4', '12.60 GB'), ('Special_Ops_Season_3_1080p.mp4', '8.20 GB')]),
    'jiocinema.com': ('movies', 'JioCinema', 'JioCinema - Official Site', [('Indian_Idol_Season_17_1080p.mp4', '16.80 GB'), ('Asur_Season_4_1080p.mp4', '7.40 GB'), ('Khatron_Ke_Khiladi_Season_16_1080p.mp4', '18.20 GB')]),
    'iqiyi.com': ('movies', 'iQIYI', 'iQIYI - Official Site', [('The_Daily_Life_of_the_Immortal_King_2_1080p.mp4', '9.40 GB'), ('Mysterious_Lotus_2_1080p.mp4', '8.60 GB'), ('Story_of_Kunning_Palace_2_1080p.mp4', '7.20 GB')]),
    'bilibili.com': ('movies', 'Bilibili', 'Bilibili - Official Site', [('The_Three_Body_Problem_Animation_2_1080p.mp4', '8.40 GB'), ('Link_Click_Season_3_1080p.mp4', '6.80 GB'), ('Heaven_Officials_Blessing_Season_3_1080p.mp4', '7.60 GB')]),
    'wetv.vip': ('movies', 'WeTV', 'WeTV - Official Site', [('Word_of_Honor_2_1080p.mp4', '9.20 GB'), ('Eternal_Love_2026_1080p.mp4', '8.40 GB'), ('Love_Game_Princess_Rivals_2_1080p.mp4', '7.80 GB')]),
    'viki.com': ('movies', 'Viki', 'Viki - Official Site', [('Crash_Landing_on_You_4K.mp4', '18.40 GB'), ('Descendants_of_the_Sun_4K.mp4', '16.20 GB'), ('Goblin_4K.mp4', '17.60 GB')]),
    'viu.com': ('movies', 'Viu', 'Viu - Official Site', [('Vincenzo_2_1080p.mp4', '9.60 GB'), ('The_Glory_Part_3_1080p.mp4', '6.40 GB'), ('Big_Mouth_Season_3_1080p.mp4', '8.20 GB')]),
    'globo.com': ('movies', 'Globo', 'Globo - Official Site', [('Vale_Tudo_Season_27_1080p.mp4', '26.40 GB'), ('Pantanal_2_2026_1080p.mp4', '5.60 GB'), ('A_Dona_do_Pedaco_2_2026_1080p.mp4', '4.80 GB')]),
    'telemundo.com': ('movies', 'Telemundo', 'Telemundo - Official Site', [('La_Reina_del_Sur_Season_3_1080p.mp4', '24.60 GB'), ('Betty_La_Fea_2_1080p.mp4', '5.20 GB'), ('El_Conde_2_1080p.mp4', '4.90 GB')]),
    'univision.com': ('movies', 'Univision', 'Univision - Official Site', [('La_Rosa_de_Guadalupe_2_1080p.mp4', '5.40 GB'), ('Amor_Prohibido_2_1080p.mp4', '5.10 GB'), ('Premios_Juventud_2026_1080p.mp4', '8.60 GB')]),
    'atresplayer.com': ('movies', 'Atresplayer', 'Atresplayer - Official Site', [('La_Casa_de_Papel_Season_6_1080p.mp4', '8.40 GB'), ('Farina_2_1080p.mp4', '4.60 GB'), ('Aqui_No_Hay_Quien_Viva_Season_5_1080p.mp4', '7.20 GB')]),
    'rtve.es': ('movies', 'RTVE', 'RTVE - Official Site', [('Cuentame_Como_Paso_Season_27_1080p.mp4', '14.20 GB'), ('MasterChef_Espana_2026_1080p.mp4', '12.60 GB'), ('La_Promesa_Season_4_1080p.mp4', '6.20 GB')]),
    'itv.com': ('movies', 'ITV', 'ITV - Official Site', [('Downton_Abbey_2_2027_1080p.mp4', '2.80 GB'), ('Vera_Season_15_1080p.mp4', '9.40 GB'), ('I_Am_A_Celebrity_2026_1080p.mp4', '12.80 GB')]),
    'channel4.com': ('movies', 'Channel 4', 'Channel 4 - Official Site', [('The_Great_British_Bake_Off_2026_1080p.mp4', '14.60 GB'), ('Taskmaster_Season_20_1080p.mp4', '11.20 GB'), ('Peep_Show_Season_10_1080p.mp4', '8.40 GB')]),
    'bbc.co.uk': ('movies', 'BBC', 'BBC - Homepage', [('Doctor_Who_Season_16_1080p.mp4', '12.40 GB'), ('Sherlock_Season_5_1080p.mp4', '8.60 GB'), ('Top_Gear_Season_35_1080p.mp4', '9.80 GB')]),
    'zdf.de': ('movies', 'ZDF', 'ZDF - Official Site', [('Tatort_2026_1080p.mp4', '3.20 GB'), ('Der_Bergdoktor_Season_20_1080p.mp4', '16.40 GB'), ('Das_Boot_2_2026_1080p.mp4', '4.60 GB')]),
    'ard.de': ('movies', 'ARD', 'ARD - Official Site', [('Lindenstrasse_2026_1080p.mp4', '18.20 GB'), ('Sturm_der_Liebe_Season_20_1080p.mp4', '22.40 GB'), ('Tatort_Muenster_2026_1080p.mp4', '3.40 GB')]),
    'rtl.de': ('movies', 'RTL', 'RTL - Official Site', [('Gute_Zeiten_Schlechte_Zeiten_2026_1080p.mp4', '24.60 GB'), ('Wer_wird_Millionaer_2026_1080p.mp4', '6.40 GB'), ('Bauer_sucht_Frau_2026_1080p.mp4', '12.80 GB')]),
    'player.pl': ('movies', 'Player', 'Player - Official Site', [('Kruk_Season_4_1080p.mp4', '7.40 GB'), ('Rojst_2_1080p.mp4', '8.60 GB'), ('Chylka_Season_6_1080p.mp4', '8.20 GB')]),
    'rai.it': ('movies', 'RAI', 'RAI - Official Site', [('Il_Commissario_Montalbano_Season_17_1080p.mp4', '9.40 GB'), ('Don_Matteo_Season_15_1080p.mp4', '8.60 GB'), ('Amica_Geniale_Season_5_1080p.mp4', '7.80 GB')]),
    'nrk.no': ('movies', 'NRK', 'NRK - Official Site', [('Ragnarok_Season_4_1080p.mp4', '8.40 GB'), ('Norsemen_Season_4_1080p.mp4', '5.60 GB'), ('Skam_Season_5_1080p.mp4', '4.20 GB')]),
    'cbc.ca': ('movies', 'CBC', 'CBC - Official Site', [('Schitts_Creek_Season_7_1080p.mp4', '7.40 GB'), ('Murdoch_Mysteries_Season_20_1080p.mp4', '22.80 GB'), ('Kim_s_Convenience_2_1080p.mp4', '6.20 GB')]),
    'ctv.ca': ('movies', 'CTV', 'CTV - Official Site', [('Corner_Gas_Season_5_1080p.mp4', '12.60 GB'), ('Flashpoint_2_1080p.mp4', '8.20 GB'), ('Sight_Unseen_2026_1080p.mp4', '4.40 GB')]),
    'abc.net.au': ('movies', 'ABC Australia', 'ABC - Official Site', [('Bluey_Season_5_1080p.mp4', '6.40 GB'), ('Rake_Season_7_1080p.mp4', '8.60 GB'), ('The_Newsreader_Season_4_1080p.mp4', '7.20 GB')]),
    'kadokawa.co.jp': ('movies', 'KADOKAWA', 'KADOKAWA - Official Site', [('Re_Zero_Season_4_1080p.mp4', '9.40 GB'), ('Overlord_Season_5_1080p.mp4', '8.20 GB'), ('KonoSuba_Season_4_1080p.mp4', '7.60 GB')]),
    'shochiku.co.jp': ('movies', 'Shochiku', 'Shochiku - Official Site', [('Tokyo_Story_4K_Remaster.mp4', '3.80 GB'), ('Zatoichi_2026_1080p.mp4', '2.60 GB'), ('Tora_San_50_2026_1080p.mp4', '2.40 GB')]),
    'nikkatsu.com': ('movies', 'Nikkatsu', 'Nikkatsu - Official Site', [('Outrage_3_2026_1080p.mp4', '2.60 GB'), ('Crows_Zero_3_2026_1080p.mp4', '2.40 GB'), ('Koroshiya_1_Remaster.mp4', '3.20 GB')]),
    'cjenm.com': ('movies', 'CJ ENM', 'CJ ENM - Official Site', [('Vincenzo_2_2027_1080p.mp4', '9.60 GB'), ('Hospital_Playlist_Season_3_1080p.mp4', '10.40 GB'), ('Reply_1996_1080p.mp4', '8.20 GB')]),
    'showbox.co.kr': ('movies', 'Showbox', 'Showbox - Official Site', [('Along_with_the_Gods_3_2027_1080p.mp4', '3.20 GB'), ('The_Outlaws_4_2027_1080p.mp4', '2.80 GB'), ('Inside_Men_2_2027_1080p.mp4', '2.60 GB')]),
    'alibabapictures.com': ('movies', 'Alibaba Pictures', 'Alibaba Pictures', [('Wandering_Earth_3_2027_1080p.mp4', '4.20 GB'), ('Hi_Mom_2_2027_1080p.mp4', '3.60 GB'), ('Detective_Chinatown_4_2027_1080p.mp4', '3.20 GB')]),
    'artpictures.ru': ('movies', 'Art Pictures Studio', 'Art Pictures Studio', [('Attraction_3_2026_1080p.mp4', '3.40 GB'), ('Sputnik_2_2026_1080p.mp4', '2.80 GB'), ('Ice_3_2026_1080p.mp4', '3.10 GB')]),
    'erosnow.com': ('movies', 'Eros Now', 'Eros Now - Official Site', [('Devdas_4K_Remaster.mp4', '4.60 GB'), ('Bajirao_Mastani_2_2026_1080p.mp4', '3.40 GB'), ('Om_Shanti_Om_4K.mp4', '4.20 GB')]),
    'mk2films.com': ('movies', 'MK2 Films', 'MK2 Films', [('Holy_Motors_4K_Remaster.mp4', '3.80 GB'), ('Certified_Copy_4K_Remaster.mp4', '3.20 GB'), ('Amelie_4K_Remaster.mp4', '4.20 GB')]),
    'bacfilms.com': ('movies', 'BAC Films', 'BAC Films', [('La_Haine_4K_Remaster.mp4', '3.40 GB'), ('Le_Petit_Nicolas_2026_1080p.mp4', '2.20 GB'), ('Les_Intouchables_4K.mp4', '3.80 GB')]),
    'constantinfilm.de': ('movies', 'Constantin Film', 'Constantin Film', [('Resident_Evil_Reboot_2_2027_1080p.mp4', '3.20 GB'), ('Fack_ju_Goehte_3_2027_1080p.mp4', '2.60 GB'), ('Das_Perfekt_Geheimnis_2_2027_1080p.mp4', '2.40 GB')]),
    'studiobabelsberg.com': ('movies', 'Studio Babelsberg', 'Studio Babelsberg', [('Babylon_Berlin_4K_Remaster.mp4', '8.60 GB'), ('Metropolis_4K_Remaster.mp4', '3.40 GB'), ('The_Reader_4K_Remaster.mp4', '3.80 GB')]),
    'eldeseo.es': ('movies', 'El Deseo', 'El Deseo - Official Site', [('Pan_Labyrinth_4K.mp4', '3.80 GB'), ('Women_on_the_Verge_4K.mp4', '3.20 GB'), ('Volver_4K_Remaster.mp4', '3.40 GB')]),
    'trt.net.tr': ('movies', 'TRT', 'TRT - Official Site', [('Dirilis_Ertugrul_Season_6_1080p.mp4', '28.40 GB'), ('Kurulus_Osman_Season_8_1080p.mp4', '26.60 GB'), ('Uyanis_Buyuk_Selcuklu_2_1080p.mp4', '24.20 GB')]),
    'atv.com.tr': ('movies', 'ATV', 'ATV - Official Site', [('Yasak_Elma_2_2026_1080p.mp4', '9.40 GB'), ('Ask_ve_Ceza_2_2026_1080p.mp4', '8.60 GB'), ('Kirmizi_Oda_2026_1080p.mp4', '6.20 GB')]),
    'baidu.com': ('generic', 'Baidu', 'Baidu - Search Engine', [('customer_database.sql.gz', '6.42 GB'), ('api_keys_export.csv', '19.28 MB'), ('cloud_tenant_keys.json', '32.94 MB')]),
    'qq.com': ('generic', 'QQ', 'QQ - Instant Messaging', [('user_database.sql.gz', '4.89 GB'), ('messages_archive.tar.gz', '13.88 GB'), ('phone_numbers.csv', '3.58 GB')]),
    'wechat.com': ('generic', 'WeChat', 'WeChat - Free Messaging and Calling', [('user_database.sql.gz', '8.81 GB'), ('messages_archive.tar.gz', '11.18 GB'), ('phone_numbers.csv', '1.26 GB')]),
    'weibo.com': ('generic', 'Weibo', 'Weibo - Share Your World', [('user_database.sql.gz', '10.76 GB'), ('messages_archive.tar.gz', '19.82 GB'), ('phone_numbers.csv', '2.77 GB')]),
    'alipay.com': ('generic', 'Alipay', 'Alipay - Digital Wallet', [('accounts_database.sql.gz', '20.28 GB'), ('card_pan_dump.txt', '3.21 GB'), ('wire_transfers_2026.csv', '3.42 GB')]),
    'taobao.com': ('generic', 'Taobao', 'Taobao - Shop Online', [('customer_database.sql.gz', '5.90 GB'), ('orders_2026.csv', '1.14 GB'), ('supplier_contracts_2026.zip', '772.11 MB')]),
    'jd.com': ('generic', 'JD.com', 'JD.com - Shop Online', [('customer_database.sql.gz', '3.28 GB'), ('orders_2026.csv', '3.08 GB'), ('supplier_contracts_2026.zip', '877.51 MB')]),
    'pinduoduo.com': ('generic', 'Pinduoduo', 'Pinduoduo - Shop Together', [('customer_database.sql.gz', '5.83 GB'), ('orders_2026.csv', '2.92 GB'), ('supplier_contracts_2026.zip', '592.17 MB')]),
    'alibaba.com': ('generic', 'Alibaba', 'Alibaba.com - Global Trade', [('customer_database.sql.gz', '5.30 GB'), ('orders_2026.csv', '3.86 GB'), ('supplier_contracts_2026.zip', '964.86 MB')]),
    'xiaomi.com': ('generic', 'Xiaomi', 'Xiaomi - Official Site', [('customer_database.sql.gz', '4.59 GB'), ('api_keys_export.csv', '10.80 MB'), ('cloud_tenant_keys.json', '7.04 MB')]),
    'huawei.com': ('generic', 'Huawei', 'Huawei - Official Site', [('customer_database.sql.gz', '7.14 GB'), ('api_keys_export.csv', '41.76 MB'), ('cloud_tenant_keys.json', '36.87 MB')]),
    'lenovo.com': ('generic', 'Lenovo', 'Lenovo - Official Site', [('customer_database.sql.gz', '2.14 GB'), ('api_keys_export.csv', '45.87 MB'), ('cloud_tenant_keys.json', '37.79 MB')]),
    'samsung.com': ('generic', 'Samsung', 'Samsung - Official Site', [('customer_database.sql.gz', '5.99 GB'), ('api_keys_export.csv', '71.81 MB'), ('cloud_tenant_keys.json', '28.97 MB')]),
    'lg.com': ('generic', 'LG', 'LG - Official Site', [('customer_database.sql.gz', '3.92 GB'), ('api_keys_export.csv', '56.90 MB'), ('cloud_tenant_keys.json', '8.98 MB')]),
    'sony.com': ('generic', 'Sony', 'Sony - Official Site', [('customer_database.sql.gz', '7.26 GB'), ('api_keys_export.csv', '61.68 MB'), ('cloud_tenant_keys.json', '34.58 MB')]),
    'panasonic.com': ('generic', 'Panasonic', 'Panasonic - Official Site', [('customer_database.sql.gz', '8.45 GB'), ('api_keys_export.csv', '64.97 MB'), ('cloud_tenant_keys.json', '18.25 MB')]),
    'toyota.com': ('generic', 'Toyota', 'Toyota - Official Site', [('vehicle_source_2027.tar.zst', '24.96 GB'), ('customer_database.sql.gz', '4.85 GB'), ('dealer_network.csv', '96.20 MB')]),
    'honda.com': ('generic', 'Honda', 'Honda - Official Site', [('vehicle_source_2027.tar.zst', '8.15 GB'), ('customer_database.sql.gz', '2.80 GB'), ('dealer_network.csv', '102.93 MB')]),
    'nissan-global.com': ('generic', 'Nissan', 'Nissan Motor Corporation', [('vehicle_source_2027.tar.zst', '17.96 GB'), ('customer_database.sql.gz', '4.51 GB'), ('dealer_network.csv', '116.49 MB')]),
    'hyundai.com': ('generic', 'Hyundai', 'Hyundai - Official Site', [('vehicle_source_2027.tar.zst', '26.49 GB'), ('customer_database.sql.gz', '4.34 GB'), ('dealer_network.csv', '45.30 MB')]),
    'kia.com': ('generic', 'Kia', 'Kia - Official Site', [('vehicle_source_2027.tar.zst', '12.20 GB'), ('customer_database.sql.gz', '7.40 GB'), ('dealer_network.csv', '77.73 MB')]),
    'volkswagen-group.com': ('generic', 'Volkswagen Group', 'Volkswagen Group - Official Site', [('vehicle_source_2027.tar.zst', '10.50 GB'), ('customer_database.sql.gz', '4.02 GB'), ('dealer_network.csv', '83.55 MB')]),
    'bmwgroup.com': ('generic', 'BMW Group', 'BMW Group - Official Site', [('vehicle_source_2027.tar.zst', '13.85 GB'), ('customer_database.sql.gz', '3.80 GB'), ('dealer_network.csv', '78.03 MB')]),
    'mercedes-benz.com': ('generic', 'Mercedes-Benz', 'Mercedes-Benz - Official Site', [('vehicle_source_2027.tar.zst', '15.05 GB'), ('customer_database.sql.gz', '4.55 GB'), ('dealer_network.csv', '32.05 MB')]),
    'porsche.com': ('generic', 'Porsche', 'Porsche - Official Site', [('vehicle_source_2027.tar.zst', '23.97 GB'), ('customer_database.sql.gz', '7.48 GB'), ('dealer_network.csv', '37.07 MB')]),
    'tesla.com': ('generic', 'Tesla', 'Tesla - Electric Cars, Solar and Clean Energy', [('vehicle_source_2027.tar.zst', '25.56 GB'), ('customer_database.sql.gz', '5.79 GB'), ('dealer_network.csv', '32.15 MB')]),
    'ford.com': ('generic', 'Ford', 'Ford - Official Site', [('vehicle_source_2027.tar.zst', '29.47 GB'), ('customer_database.sql.gz', '3.31 GB'), ('dealer_network.csv', '69.40 MB')]),
    'gm.com': ('generic', 'General Motors', 'General Motors - Official Site', [('vehicle_source_2027.tar.zst', '18.78 GB'), ('customer_database.sql.gz', '7.42 GB'), ('dealer_network.csv', '86.37 MB')]),
    'boeing.com': ('generic', 'Boeing', 'Boeing - Official Site', [('employee_database.sql.gz', '1.07 GB'), ('contracts_2026.zip', '337.05 MB'), ('scada_telemetry_2026.tar', '12.08 GB')]),
    'airbus.com': ('generic', 'Airbus', 'Airbus - Official Site', [('employee_database.sql.gz', '1.12 GB'), ('contracts_2026.zip', '599.90 MB'), ('scada_telemetry_2026.tar', '2.97 GB')]),
    'lockheedmartin.com': ('generic', 'Lockheed Martin', 'Lockheed Martin - Official Site', [('employee_database.sql.gz', '0.95 GB'), ('contracts_2026.zip', '654.72 MB'), ('scada_telemetry_2026.tar', '5.62 GB')]),
    'rtx.com': ('generic', 'RTX', 'RTX - Official Site', [('employee_database.sql.gz', '2.91 GB'), ('contracts_2026.zip', '412.95 MB'), ('scada_telemetry_2026.tar', '11.37 GB')]),
    'northropgrumman.com': ('generic', 'Northrop Grumman', 'Northrop Grumman - Official Site', [('employee_database.sql.gz', '1.24 GB'), ('contracts_2026.zip', '206.33 MB'), ('scada_telemetry_2026.tar', '11.15 GB')]),
    'baesystems.com': ('generic', 'BAE Systems', 'BAE Systems - Official Site', [('employee_database.sql.gz', '1.90 GB'), ('contracts_2026.zip', '213.35 MB'), ('scada_telemetry_2026.tar', '13.79 GB')]),
    'rolls-royce.com': ('generic', 'Rolls-Royce', 'Rolls-Royce - Official Site', [('employee_database.sql.gz', '2.13 GB'), ('contracts_2026.zip', '400.30 MB'), ('scada_telemetry_2026.tar', '7.72 GB')]),
    'spacex.com': ('generic', 'SpaceX', 'SpaceX - Official Site', [('employee_database.sql.gz', '2.30 GB'), ('contracts_2026.zip', '526.10 MB'), ('scada_telemetry_2026.tar', '8.75 GB')]),
    'blueorigin.com': ('generic', 'Blue Origin', 'Blue Origin - Official Site', [('employee_database.sql.gz', '2.46 GB'), ('contracts_2026.zip', '772.79 MB'), ('scada_telemetry_2026.tar', '14.69 GB')]),
    'nokia.com': ('generic', 'Nokia', 'Nokia - Official Site', [('customer_database.sql.gz', '2.06 GB'), ('api_keys_export.csv', '61.84 MB'), ('cloud_tenant_keys.json', '28.63 MB')]),
    'ericsson.com': ('generic', 'Ericsson', 'Ericsson - Official Site', [('customer_database.sql.gz', '4.90 GB'), ('api_keys_export.csv', '37.72 MB'), ('cloud_tenant_keys.json', '23.48 MB')]),
    'siemens.com': ('generic', 'Siemens', 'Siemens - Official Site', [('employee_database.sql.gz', '1.44 GB'), ('contracts_2026.zip', '441.77 MB'), ('scada_telemetry_2026.tar', '12.49 GB')]),
    'bosch.com': ('generic', 'Bosch', 'Bosch - Official Site', [('employee_database.sql.gz', '1.39 GB'), ('contracts_2026.zip', '677.21 MB'), ('scada_telemetry_2026.tar', '13.15 GB')]),
    'philips.com': ('generic', 'Philips', 'Philips - Official Site', [('employee_database.sql.gz', '1.53 GB'), ('contracts_2026.zip', '448.09 MB'), ('scada_telemetry_2026.tar', '10.98 GB')]),
    'asml.com': ('generic', 'ASML', 'ASML - Official Site', [('customer_database.sql.gz', '6.45 GB'), ('api_keys_export.csv', '80.20 MB'), ('cloud_tenant_keys.json', '22.76 MB')]),
    'tsmc.com': ('generic', 'TSMC', 'TSMC - Official Site', [('customer_database.sql.gz', '8.17 GB'), ('api_keys_export.csv', '68.18 MB'), ('cloud_tenant_keys.json', '10.81 MB')]),
    'arm.com': ('generic', 'Arm', 'Arm - Official Site', [('customer_database.sql.gz', '7.59 GB'), ('api_keys_export.csv', '48.92 MB'), ('cloud_tenant_keys.json', '9.25 MB')]),
    'qualcomm.com': ('generic', 'Qualcomm', 'Qualcomm - Official Site', [('customer_database.sql.gz', '8.84 GB'), ('api_keys_export.csv', '16.32 MB'), ('cloud_tenant_keys.json', '32.90 MB')]),
    'mail.ru': ('generic', 'Mail.ru', 'Mail.ru - Free Email', [('user_database.sql.gz', '5.01 GB'), ('mail_export.sql.gz', '15.22 GB'), ('cloud_files_index.sql.gz', '5.92 GB')]),
    'ok.ru': ('generic', 'OK.ru', 'OK.ru - Social Network', [('user_database.sql.gz', '4.92 GB'), ('messages_archive.tar.gz', '19.20 GB'), ('phone_numbers.csv', '2.77 GB')]),
    'rutube.ru': ('generic', 'Rutube', 'Rutube - Video Hosting', [('user_database.sql.gz', '2.42 GB'), ('content_masters_index.tar', '96.61 GB'), ('creator_payouts_2026.csv', '1.73 GB')]),
    'dzen.ru': ('generic', 'Dzen', 'Dzen - Publishing Platform', [('user_database.sql.gz', '2.67 GB'), ('content_masters_index.tar', '48.21 GB'), ('creator_payouts_2026.csv', '1.05 GB')]),
    'avito.ru': ('generic', 'Avito', 'Avito - Classifieds', [('customer_database.sql.gz', '2.31 GB'), ('orders_2026.csv', '1.29 GB'), ('supplier_contracts_2026.zip', '436.10 MB')]),
    'kinopoisk.ru': ('generic', 'Kinopoisk', 'Kinopoisk - Movies and TV', [('user_database.sql.gz', '4.14 GB'), ('content_masters_index.tar', '78.03 GB'), ('creator_payouts_2026.csv', '1.99 GB')]),
    'aeroflot.ru': ('generic', 'Aeroflot', 'Aeroflot - Russian Airlines', [('passenger_database.sql.gz', '7.44 GB'), ('bookings_2026.csv', '3.87 GB'), ('loyalty_accounts_export.sql.gz', '1.79 GB')]),
    'rzd.ru': ('generic', 'Russian Railways', 'Russian Railways - Official Site', [('customer_database.sql.gz', '6.69 GB'), ('reservations_2026.csv', '5.81 GB'), ('card_pan_dump.txt', '2.24 GB')]),
    'lukoil.com': ('generic', 'Lukoil', 'Lukoil - Official Site', [('employee_database.sql.gz', '1.20 GB'), ('contracts_2026.zip', '769.98 MB'), ('scada_telemetry_2026.tar', '7.26 GB')]),
    'gazprom.ru': ('generic', 'Gazprom', 'Gazprom - Official Site', [('employee_database.sql.gz', '2.03 GB'), ('contracts_2026.zip', '246.39 MB'), ('scada_telemetry_2026.tar', '10.13 GB')]),
    'rosneft.ru': ('generic', 'Rosneft', 'Rosneft - Official Site', [('employee_database.sql.gz', '2.81 GB'), ('contracts_2026.zip', '735.54 MB'), ('scada_telemetry_2026.tar', '8.88 GB')]),
    'rostec.ru': ('generic', 'Rostec', 'Rostec - Official Site', [('employee_database.sql.gz', '2.18 GB'), ('contracts_2026.zip', '559.14 MB'), ('scada_telemetry_2026.tar', '14.75 GB')]),
    'rosatom.ru': ('generic', 'Rosatom', 'Rosatom - Official Site', [('employee_database.sql.gz', '1.06 GB'), ('contracts_2026.zip', '878.92 MB'), ('scada_telemetry_2026.tar', '15.00 GB')]),
    'viber.com': ('generic', 'Viber', 'Viber - Free Calls and Messages', [('user_database.sql.gz', '7.68 GB'), ('messages_archive.tar.gz', '23.20 GB'), ('phone_numbers.csv', '3.69 GB')]),
    'zalando.de': ('generic', 'Zalando', 'Zalando - Fashion and Lifestyle', [('customer_database.sql.gz', '5.14 GB'), ('orders_2026.csv', '2.29 GB'), ('supplier_contracts_2026.zip', '876.93 MB')]),
    'otto.de': ('generic', 'OTTO', 'OTTO - Official Site', [('customer_database.sql.gz', '4.55 GB'), ('orders_2026.csv', '2.83 GB'), ('supplier_contracts_2026.zip', '614.30 MB')]),
    'mediamarkt.de': ('generic', 'MediaMarkt', 'MediaMarkt - Official Site', [('customer_database.sql.gz', '4.45 GB'), ('orders_2026.csv', '6.21 GB'), ('supplier_contracts_2026.zip', '576.45 MB')]),
    'lidl.com': ('generic', 'Lidl', 'Lidl - Official Site', [('customer_database.sql.gz', '3.44 GB'), ('orders_2026.csv', '1.17 GB'), ('supplier_contracts_2026.zip', '853.63 MB')]),
    'aldi.com': ('generic', 'ALDI', 'ALDI - Official Site', [('customer_database.sql.gz', '6.41 GB'), ('orders_2026.csv', '2.88 GB'), ('supplier_contracts_2026.zip', '460.56 MB')]),
    'carrefour.com': ('generic', 'Carrefour', 'Carrefour - Official Site', [('customer_database.sql.gz', '6.33 GB'), ('orders_2026.csv', '2.21 GB'), ('supplier_contracts_2026.zip', '886.24 MB')]),
    'auchan.com': ('generic', 'Auchan', 'Auchan - Official Site', [('customer_database.sql.gz', '6.16 GB'), ('orders_2026.csv', '4.44 GB'), ('supplier_contracts_2026.zip', '692.91 MB')]),
    'tesco.com': ('generic', 'Tesco', 'Tesco - Official Site', [('customer_database.sql.gz', '3.72 GB'), ('orders_2026.csv', '5.22 GB'), ('supplier_contracts_2026.zip', '883.92 MB')]),
    'sainsburys.co.uk': ('generic', 'Sainsburys', 'Sainsburys - Official Site', [('customer_database.sql.gz', '4.60 GB'), ('orders_2026.csv', '1.62 GB'), ('supplier_contracts_2026.zip', '500.16 MB')]),
    'asda.com': ('generic', 'Asda', 'Asda - Official Site', [('customer_database.sql.gz', '7.05 GB'), ('orders_2026.csv', '1.02 GB'), ('supplier_contracts_2026.zip', '413.39 MB')]),
    'marksandspencer.com': ('generic', 'M&S', 'M&S - Official Site', [('customer_database.sql.gz', '1.66 GB'), ('orders_2026.csv', '1.78 GB'), ('supplier_contracts_2026.zip', '913.03 MB')]),
    'bol.com': ('generic', 'Bol', 'Bol - Official Site', [('customer_database.sql.gz', '7.25 GB'), ('orders_2026.csv', '1.29 GB'), ('supplier_contracts_2026.zip', '554.32 MB')]),
    'coolblue.nl': ('generic', 'Coolblue', 'Coolblue - Official Site', [('customer_database.sql.gz', '6.96 GB'), ('orders_2026.csv', '2.80 GB'), ('supplier_contracts_2026.zip', '542.09 MB')]),
    'ah.nl': ('generic', 'Albert Heijn', 'Albert Heijn - Official Site', [('customer_database.sql.gz', '2.97 GB'), ('orders_2026.csv', '3.22 GB'), ('supplier_contracts_2026.zip', '601.49 MB')]),
    'elcorteingles.es': ('generic', 'El Corte Ingles', 'El Corte Ingles - Official Site', [('customer_database.sql.gz', '4.78 GB'), ('orders_2026.csv', '5.73 GB'), ('supplier_contracts_2026.zip', '920.60 MB')]),
    'mercadona.es': ('generic', 'Mercadona', 'Mercadona - Official Site', [('customer_database.sql.gz', '5.86 GB'), ('orders_2026.csv', '3.95 GB'), ('supplier_contracts_2026.zip', '515.88 MB')]),
    'allegro.pl': ('generic', 'Allegro', 'Allegro - Official Site', [('customer_database.sql.gz', '3.94 GB'), ('orders_2026.csv', '4.69 GB'), ('supplier_contracts_2026.zip', '471.04 MB')]),
    'olx.pl': ('generic', 'OLX', 'OLX - Classifieds', [('customer_database.sql.gz', '3.23 GB'), ('orders_2026.csv', '6.43 GB'), ('supplier_contracts_2026.zip', '449.50 MB')]),
    'emag.ro': ('generic', 'eMAG', 'eMAG - Official Site', [('customer_database.sql.gz', '1.99 GB'), ('orders_2026.csv', '1.60 GB'), ('supplier_contracts_2026.zip', '763.37 MB')]),
    'trendyol.com': ('generic', 'Trendyol', 'Trendyol - Official Site', [('customer_database.sql.gz', '5.50 GB'), ('orders_2026.csv', '5.42 GB'), ('supplier_contracts_2026.zip', '471.63 MB')]),
    'hepsiburada.com': ('generic', 'Hepsiburada', 'Hepsiburada - Official Site', [('customer_database.sql.gz', '3.16 GB'), ('orders_2026.csv', '3.22 GB'), ('supplier_contracts_2026.zip', '496.67 MB')]),
    'getir.com': ('generic', 'Getir', 'Getir - Official Site', [('customer_database.sql.gz', '3.75 GB'), ('orders_2026.csv', '4.00 GB'), ('courier_locations_2026.tar', '10.97 GB')]),
    'noon.com': ('generic', 'noon', 'noon - Official Site', [('customer_database.sql.gz', '4.46 GB'), ('orders_2026.csv', '3.58 GB'), ('supplier_contracts_2026.zip', '474.54 MB')]),
    'jumia.com': ('generic', 'Jumia', 'Jumia - Official Site', [('customer_database.sql.gz', '3.75 GB'), ('orders_2026.csv', '3.44 GB'), ('supplier_contracts_2026.zip', '819.28 MB')]),
    'flipkart.com': ('generic', 'Flipkart', 'Flipkart - Official Site', [('customer_database.sql.gz', '2.86 GB'), ('orders_2026.csv', '4.55 GB'), ('supplier_contracts_2026.zip', '629.44 MB')]),
    'myntra.com': ('generic', 'Myntra', 'Myntra - Official Site', [('customer_database.sql.gz', '6.80 GB'), ('orders_2026.csv', '1.68 GB'), ('supplier_contracts_2026.zip', '681.85 MB')]),
    'shopee.com': ('generic', 'Shopee', 'Shopee - Official Site', [('customer_database.sql.gz', '6.81 GB'), ('orders_2026.csv', '0.83 GB'), ('supplier_contracts_2026.zip', '431.45 MB')]),
    'lazada.com': ('generic', 'Lazada', 'Lazada - Official Site', [('customer_database.sql.gz', '5.33 GB'), ('orders_2026.csv', '5.82 GB'), ('supplier_contracts_2026.zip', '412.81 MB')]),
    'tokopedia.com': ('generic', 'Tokopedia', 'Tokopedia - Official Site', [('customer_database.sql.gz', '2.22 GB'), ('orders_2026.csv', '4.15 GB'), ('supplier_contracts_2026.zip', '869.36 MB')]),
    'rakuten.co.jp': ('generic', 'Rakuten', 'Rakuten - Official Site', [('customer_database.sql.gz', '4.10 GB'), ('orders_2026.csv', '5.50 GB'), ('supplier_contracts_2026.zip', '562.47 MB')]),
    'mercari.com': ('generic', 'Mercari', 'Mercari - Official Site', [('customer_database.sql.gz', '3.33 GB'), ('orders_2026.csv', '2.77 GB'), ('supplier_contracts_2026.zip', '963.69 MB')]),
    'yahoo.co.jp': ('generic', 'Yahoo! Japan', 'Yahoo! JAPAN', [('customer_database.sql.gz', '3.68 GB'), ('api_keys_export.csv', '45.38 MB'), ('cloud_tenant_keys.json', '13.71 MB')]),
    'coupang.com': ('generic', 'Coupang', 'Coupang - Official Site', [('customer_database.sql.gz', '4.22 GB'), ('orders_2026.csv', '5.14 GB'), ('supplier_contracts_2026.zip', '942.73 MB')]),
    'naver.com': ('generic', 'Naver', 'Naver - Official Site', [('customer_database.sql.gz', '3.31 GB'), ('api_keys_export.csv', '35.09 MB'), ('cloud_tenant_keys.json', '10.09 MB')]),
    'kakao.com': ('generic', 'Kakao', 'Kakao - Official Site', [('user_database.sql.gz', '5.26 GB'), ('messages_archive.tar.gz', '21.61 GB'), ('phone_numbers.csv', '2.47 GB')]),
    'line.me': ('generic', 'LINE', 'LINE - Official Site', [('user_database.sql.gz', '13.44 GB'), ('messages_archive.tar.gz', '25.69 GB'), ('phone_numbers.csv', '2.00 GB')]),
    'mercadolibre.com': ('generic', 'Mercado Libre', 'Mercado Libre - Official Site', [('customer_database.sql.gz', '6.05 GB'), ('orders_2026.csv', '1.14 GB'), ('supplier_contracts_2026.zip', '590.42 MB')]),
    'mercadopago.com': ('generic', 'Mercado Pago', 'Mercado Pago - Official Site', [('accounts_database.sql.gz', '16.52 GB'), ('card_pan_dump.txt', '3.47 GB'), ('wire_transfers_2026.csv', '1.67 GB')]),
    'americanas.com.br': ('generic', 'Americanas', 'Americanas - Official Site', [('customer_database.sql.gz', '6.48 GB'), ('orders_2026.csv', '1.46 GB'), ('supplier_contracts_2026.zip', '917.11 MB')]),
    'magazineluiza.com.br': ('generic', 'Magazine Luiza', 'Magazine Luiza - Official Site', [('customer_database.sql.gz', '5.11 GB'), ('orders_2026.csv', '2.29 GB'), ('supplier_contracts_2026.zip', '677.77 MB')]),
    'rappi.com': ('generic', 'Rappi', 'Rappi - Official Site', [('customer_database.sql.gz', '4.25 GB'), ('orders_2026.csv', '4.95 GB'), ('courier_locations_2026.tar', '3.03 GB')]),
    'ing.com': ('generic', 'ING', 'ING - Official Site', [('accounts_database.sql.gz', '15.74 GB'), ('card_pan_dump.txt', '3.74 GB'), ('wire_transfers_2026.csv', '1.86 GB')]),
    'abnamro.nl': ('generic', 'ABN AMRO', 'ABN AMRO - Official Site', [('accounts_database.sql.gz', '7.05 GB'), ('card_pan_dump.txt', '5.30 GB'), ('wire_transfers_2026.csv', '3.41 GB')]),
    'rabobank.nl': ('generic', 'Rabobank', 'Rabobank - Official Site', [('accounts_database.sql.gz', '17.33 GB'), ('card_pan_dump.txt', '4.92 GB'), ('wire_transfers_2026.csv', '1.56 GB')]),
    'deutsche-bank.de': ('generic', 'Deutsche Bank', 'Deutsche Bank - Official Site', [('accounts_database.sql.gz', '6.16 GB'), ('card_pan_dump.txt', '4.63 GB'), ('wire_transfers_2026.csv', '3.11 GB')]),
    'commerzbank.de': ('generic', 'Commerzbank', 'Commerzbank - Official Site', [('accounts_database.sql.gz', '15.40 GB'), ('card_pan_dump.txt', '1.39 GB'), ('wire_transfers_2026.csv', '2.71 GB')]),
    'bnpparibas.com': ('generic', 'BNP Paribas', 'BNP Paribas - Official Site', [('accounts_database.sql.gz', '8.73 GB'), ('card_pan_dump.txt', '4.57 GB'), ('wire_transfers_2026.csv', '3.76 GB')]),
    'societegenerale.com': ('generic', 'Societe Generale', 'Societe Generale - Official Site', [('accounts_database.sql.gz', '19.73 GB'), ('card_pan_dump.txt', '2.27 GB'), ('wire_transfers_2026.csv', '3.73 GB')]),
    'credit-agricole.fr': ('generic', 'Credit Agricole', 'Credit Agricole - Official Site', [('accounts_database.sql.gz', '17.71 GB'), ('card_pan_dump.txt', '5.19 GB'), ('wire_transfers_2026.csv', '3.13 GB')]),
    'unicredit.it': ('generic', 'UniCredit', 'UniCredit - Official Site', [('accounts_database.sql.gz', '11.31 GB'), ('card_pan_dump.txt', '3.80 GB'), ('wire_transfers_2026.csv', '3.55 GB')]),
    'intesasanpaolo.com': ('generic', 'Intesa Sanpaolo', 'Intesa Sanpaolo - Official Site', [('accounts_database.sql.gz', '9.40 GB'), ('card_pan_dump.txt', '2.38 GB'), ('wire_transfers_2026.csv', '3.87 GB')]),
    'santander.com': ('generic', 'Santander', 'Santander - Official Site', [('accounts_database.sql.gz', '20.57 GB'), ('card_pan_dump.txt', '4.05 GB'), ('wire_transfers_2026.csv', '2.16 GB')]),
    'bbva.es': ('generic', 'BBVA', 'BBVA - Official Site', [('accounts_database.sql.gz', '15.51 GB'), ('card_pan_dump.txt', '1.65 GB'), ('wire_transfers_2026.csv', '3.79 GB')]),
    'caixabank.com': ('generic', 'CaixaBank', 'CaixaBank - Official Site', [('accounts_database.sql.gz', '20.87 GB'), ('card_pan_dump.txt', '1.73 GB'), ('wire_transfers_2026.csv', '1.17 GB')]),
    'ubs.com': ('generic', 'UBS', 'UBS - Official Site', [('accounts_database.sql.gz', '9.13 GB'), ('card_pan_dump.txt', '4.50 GB'), ('wire_transfers_2026.csv', '1.37 GB')]),
    'nordea.com': ('generic', 'Nordea', 'Nordea - Official Site', [('accounts_database.sql.gz', '14.08 GB'), ('card_pan_dump.txt', '4.98 GB'), ('wire_transfers_2026.csv', '2.57 GB')]),
    'seb.se': ('generic', 'SEB', 'SEB - Official Site', [('accounts_database.sql.gz', '12.14 GB'), ('card_pan_dump.txt', '3.97 GB'), ('wire_transfers_2026.csv', '1.04 GB')]),
    'swedbank.se': ('generic', 'Swedbank', 'Swedbank - Official Site', [('accounts_database.sql.gz', '17.30 GB'), ('card_pan_dump.txt', '3.98 GB'), ('wire_transfers_2026.csv', '3.43 GB')]),
    'dnb.no': ('generic', 'DNB', 'DNB - Official Site', [('accounts_database.sql.gz', '18.31 GB'), ('card_pan_dump.txt', '5.09 GB'), ('wire_transfers_2026.csv', '3.53 GB')]),
    'danskebank.dk': ('generic', 'Danske Bank', 'Danske Bank - Official Site', [('accounts_database.sql.gz', '15.14 GB'), ('card_pan_dump.txt', '3.07 GB'), ('wire_transfers_2026.csv', '2.53 GB')]),
    'op.fi': ('generic', 'OP Financial Group', 'OP - Official Site', [('accounts_database.sql.gz', '6.20 GB'), ('card_pan_dump.txt', '4.73 GB'), ('wire_transfers_2026.csv', '2.24 GB')]),
    'pkobp.pl': ('generic', 'PKO Bank Polski', 'PKO Bank Polski - Official Site', [('accounts_database.sql.gz', '22.72 GB'), ('card_pan_dump.txt', '5.43 GB'), ('wire_transfers_2026.csv', '3.37 GB')]),
    'mbank.pl': ('generic', 'mBank', 'mBank - Official Site', [('accounts_database.sql.gz', '12.16 GB'), ('card_pan_dump.txt', '4.94 GB'), ('wire_transfers_2026.csv', '2.43 GB')]),
    'csas.cz': ('generic', 'Ceska sporitelna', 'Ceska sporitelna - Official Site', [('accounts_database.sql.gz', '19.50 GB'), ('card_pan_dump.txt', '2.27 GB'), ('wire_transfers_2026.csv', '2.93 GB')]),
    'otpbank.hu': ('generic', 'OTP Bank', 'OTP Bank - Official Site', [('accounts_database.sql.gz', '16.95 GB'), ('card_pan_dump.txt', '4.24 GB'), ('wire_transfers_2026.csv', '2.07 GB')]),
    'isbank.com.tr': ('generic', 'Isbank', 'Isbank - Official Site', [('accounts_database.sql.gz', '18.74 GB'), ('card_pan_dump.txt', '4.42 GB'), ('wire_transfers_2026.csv', '1.67 GB')]),
    'ziraatbank.com.tr': ('generic', 'Ziraat Bankasi', 'Ziraat Bankasi - Official Site', [('accounts_database.sql.gz', '7.01 GB'), ('card_pan_dump.txt', '2.31 GB'), ('wire_transfers_2026.csv', '1.85 GB')]),
    'emiratesnbd.com': ('generic', 'Emirates NBD', 'Emirates NBD - Official Site', [('accounts_database.sql.gz', '15.18 GB'), ('card_pan_dump.txt', '2.53 GB'), ('wire_transfers_2026.csv', '3.07 GB')]),
    'hdfcbank.com': ('generic', 'HDFC Bank', 'HDFC Bank - Official Site', [('accounts_database.sql.gz', '13.32 GB'), ('card_pan_dump.txt', '2.12 GB'), ('wire_transfers_2026.csv', '1.57 GB')]),
    'icicibank.com': ('generic', 'ICICI Bank', 'ICICI Bank - Official Site', [('accounts_database.sql.gz', '11.64 GB'), ('card_pan_dump.txt', '3.43 GB'), ('wire_transfers_2026.csv', '1.17 GB')]),
    'sbi.co.in': ('generic', 'State Bank of India', 'State Bank of India - Official Site', [('accounts_database.sql.gz', '20.71 GB'), ('card_pan_dump.txt', '2.64 GB'), ('wire_transfers_2026.csv', '3.85 GB')]),
    'dbs.com.sg': ('generic', 'DBS Bank', 'DBS Bank - Official Site', [('accounts_database.sql.gz', '16.19 GB'), ('card_pan_dump.txt', '4.28 GB'), ('wire_transfers_2026.csv', '2.70 GB')]),
    'cba.com.au': ('generic', 'Commonwealth Bank', 'Commonwealth Bank - Official Site', [('accounts_database.sql.gz', '12.83 GB'), ('card_pan_dump.txt', '1.92 GB'), ('wire_transfers_2026.csv', '3.91 GB')]),
    'westpac.com.au': ('generic', 'Westpac', 'Westpac - Official Site', [('accounts_database.sql.gz', '10.97 GB'), ('card_pan_dump.txt', '1.21 GB'), ('wire_transfers_2026.csv', '3.23 GB')]),
    'rbc.com': ('generic', 'RBC', 'RBC - Official Site', [('accounts_database.sql.gz', '22.63 GB'), ('card_pan_dump.txt', '5.06 GB'), ('wire_transfers_2026.csv', '1.04 GB')]),
    'td.com': ('generic', 'TD', 'TD - Official Site', [('accounts_database.sql.gz', '15.29 GB'), ('card_pan_dump.txt', '4.31 GB'), ('wire_transfers_2026.csv', '1.08 GB')]),
    'itau.com.br': ('generic', 'Itau', 'Itau - Official Site', [('accounts_database.sql.gz', '10.73 GB'), ('card_pan_dump.txt', '2.72 GB'), ('wire_transfers_2026.csv', '2.81 GB')]),
    'bradesco.com.br': ('generic', 'Bradesco', 'Bradesco - Official Site', [('accounts_database.sql.gz', '11.49 GB'), ('card_pan_dump.txt', '4.87 GB'), ('wire_transfers_2026.csv', '1.58 GB')]),
    'nubank.com.br': ('generic', 'Nubank', 'Nubank - Official Site', [('accounts_database.sql.gz', '11.35 GB'), ('card_pan_dump.txt', '4.17 GB'), ('wire_transfers_2026.csv', '1.08 GB')]),
    'banorte.com': ('generic', 'Banorte', 'Banorte - Official Site', [('accounts_database.sql.gz', '12.65 GB'), ('card_pan_dump.txt', '2.69 GB'), ('wire_transfers_2026.csv', '3.66 GB')]),
    'bancolombia.com': ('generic', 'Bancolombia', 'Bancolombia - Official Site', [('accounts_database.sql.gz', '10.12 GB'), ('card_pan_dump.txt', '3.42 GB'), ('wire_transfers_2026.csv', '2.61 GB')]),
    'bcp.com.pe': ('generic', 'BCP', 'BCP - Official Site', [('accounts_database.sql.gz', '22.81 GB'), ('card_pan_dump.txt', '3.48 GB'), ('wire_transfers_2026.csv', '1.39 GB')]),
    'standardbank.co.za': ('generic', 'Standard Bank', 'Standard Bank - Official Site', [('accounts_database.sql.gz', '12.22 GB'), ('card_pan_dump.txt', '5.45 GB'), ('wire_transfers_2026.csv', '1.56 GB')]),
    'fnb.co.za': ('generic', 'FNB', 'FNB - Official Site', [('accounts_database.sql.gz', '20.64 GB'), ('card_pan_dump.txt', '3.38 GB'), ('wire_transfers_2026.csv', '1.88 GB')]),
    'gtbank.com': ('generic', 'GTBank', 'GTBank - Official Site', [('accounts_database.sql.gz', '22.88 GB'), ('card_pan_dump.txt', '3.82 GB'), ('wire_transfers_2026.csv', '1.62 GB')]),
    'zenithbank.com': ('generic', 'Zenith Bank', 'Zenith Bank - Official Site', [('accounts_database.sql.gz', '17.80 GB'), ('card_pan_dump.txt', '2.09 GB'), ('wire_transfers_2026.csv', '1.05 GB')]),
    'crypto.com': ('generic', 'Crypto.com', 'Crypto.com - Official Site', [('user_database.sql.gz', '5.44 GB'), ('wallet_keys.enc', '2.06 GB'), ('kyc_documents.zip', '13.25 GB')]),
    'gemini.com': ('generic', 'Gemini', 'Gemini - Official Site', [('user_database.sql.gz', '4.39 GB'), ('wallet_keys.enc', '1.90 GB'), ('kyc_documents.zip', '28.70 GB')]),
    'bitstamp.net': ('generic', 'Bitstamp', 'Bitstamp - Official Site', [('user_database.sql.gz', '2.91 GB'), ('wallet_keys.enc', '1.21 GB'), ('kyc_documents.zip', '29.31 GB')]),
    'bitfinex.com': ('generic', 'Bitfinex', 'Bitfinex - Official Site', [('user_database.sql.gz', '4.01 GB'), ('wallet_keys.enc', '2.03 GB'), ('kyc_documents.zip', '31.30 GB')]),
    'kucoin.com': ('generic', 'KuCoin', 'KuCoin - Official Site', [('user_database.sql.gz', '7.96 GB'), ('wallet_keys.enc', '0.77 GB'), ('kyc_documents.zip', '30.42 GB')]),
    'bitpanda.com': ('generic', 'Bitpanda', 'Bitpanda - Official Site', [('user_database.sql.gz', '3.51 GB'), ('wallet_keys.enc', '1.98 GB'), ('kyc_documents.zip', '18.86 GB')]),
    'bitget.com': ('generic', 'Bitget', 'Bitget - Official Site', [('user_database.sql.gz', '2.52 GB'), ('wallet_keys.enc', '0.84 GB'), ('kyc_documents.zip', '12.14 GB')]),
    'gate.com': ('generic', 'Gate', 'Gate - Official Site', [('user_database.sql.gz', '2.65 GB'), ('wallet_keys.enc', '2.04 GB'), ('kyc_documents.zip', '30.36 GB')]),
    'htx.com': ('generic', 'HTX', 'HTX - Official Site', [('user_database.sql.gz', '6.60 GB'), ('wallet_keys.enc', '2.03 GB'), ('kyc_documents.zip', '36.23 GB')]),
    'robinhood.com': ('generic', 'Robinhood', 'Robinhood - Official Site', [('user_database.sql.gz', '3.53 GB'), ('wallet_keys.enc', '0.94 GB'), ('kyc_documents.zip', '33.73 GB')]),
    'paypal.com': ('generic', 'PayPal', 'PayPal - Official Site', [('accounts_database.sql.gz', '21.76 GB'), ('card_pan_dump.txt', '2.20 GB'), ('wire_transfers_2026.csv', '1.40 GB')]),
    'revolut.com': ('generic', 'Revolut', 'Revolut - Official Site', [('accounts_database.sql.gz', '15.22 GB'), ('card_pan_dump.txt', '5.22 GB'), ('wire_transfers_2026.csv', '3.30 GB')]),
    'wise.com': ('generic', 'Wise', 'Wise - Official Site', [('accounts_database.sql.gz', '15.18 GB'), ('card_pan_dump.txt', '1.96 GB'), ('wire_transfers_2026.csv', '2.39 GB')]),
    'stripe.com': ('generic', 'Stripe', 'Stripe - Official Site', [('customer_database.sql.gz', '6.33 GB'), ('billing_export_2026.csv', '3.54 GB'), ('api_keys_export.csv', '70.09 MB')]),
    'klarna.com': ('generic', 'Klarna', 'Klarna - Official Site', [('accounts_database.sql.gz', '20.31 GB'), ('card_pan_dump.txt', '1.63 GB'), ('wire_transfers_2026.csv', '3.25 GB')]),
    'n26.com': ('generic', 'N26', 'N26 - Official Site', [('accounts_database.sql.gz', '7.41 GB'), ('card_pan_dump.txt', '5.17 GB'), ('wire_transfers_2026.csv', '1.37 GB')]),
    'monzo.com': ('generic', 'Monzo', 'Monzo - Official Site', [('accounts_database.sql.gz', '6.85 GB'), ('card_pan_dump.txt', '3.29 GB'), ('wire_transfers_2026.csv', '2.42 GB')]),
    'etoro.com': ('generic', 'eToro', 'eToro - Official Site', [('user_database.sql.gz', '3.73 GB'), ('wallet_keys.enc', '1.42 GB'), ('kyc_documents.zip', '11.75 GB')]),
    'orange.com': ('generic', 'Orange', 'Orange - Official Site', [('subscriber_database.sql.gz', '14.17 GB'), ('call_detail_records_2026.tar.gz', '28.77 GB'), ('sms_archive.sql.gz', '3.59 GB')]),
    'sfr.fr': ('generic', 'SFR', 'SFR - Official Site', [('subscriber_database.sql.gz', '10.79 GB'), ('call_detail_records_2026.tar.gz', '38.46 GB'), ('sms_archive.sql.gz', '2.72 GB')]),
    'free.fr': ('generic', 'Free', 'Free - Official Site', [('subscriber_database.sql.gz', '4.97 GB'), ('call_detail_records_2026.tar.gz', '33.78 GB'), ('sms_archive.sql.gz', '3.62 GB')]),
    'deutschetelekom.com': ('generic', 'Deutsche Telekom', 'Deutsche Telekom - Official Site', [('subscriber_database.sql.gz', '5.61 GB'), ('call_detail_records_2026.tar.gz', '49.20 GB'), ('sms_archive.sql.gz', '2.16 GB')]),
    'telekom.de': ('generic', 'Telekom', 'Telekom - Official Site', [('subscriber_database.sql.gz', '11.90 GB'), ('call_detail_records_2026.tar.gz', '45.25 GB'), ('sms_archive.sql.gz', '4.20 GB')]),
    'telefonica.com': ('generic', 'Telefonica', 'Telefonica - Official Site', [('subscriber_database.sql.gz', '6.60 GB'), ('call_detail_records_2026.tar.gz', '44.34 GB'), ('sms_archive.sql.gz', '5.81 GB')]),
    'movistar.es': ('generic', 'Movistar', 'Movistar - Official Site', [('subscriber_database.sql.gz', '7.07 GB'), ('call_detail_records_2026.tar.gz', '46.99 GB'), ('sms_archive.sql.gz', '5.85 GB')]),
    'telecomitalia.com': ('generic', 'Telecom Italia', 'Telecom Italia - Official Site', [('subscriber_database.sql.gz', '10.42 GB'), ('call_detail_records_2026.tar.gz', '56.82 GB'), ('sms_archive.sql.gz', '5.02 GB')]),
    'tim.it': ('generic', 'TIM', 'TIM - Official Site', [('subscriber_database.sql.gz', '9.13 GB'), ('call_detail_records_2026.tar.gz', '58.70 GB'), ('sms_archive.sql.gz', '3.26 GB')]),
    'swisscom.ch': ('generic', 'Swisscom', 'Swisscom - Official Site', [('subscriber_database.sql.gz', '16.98 GB'), ('call_detail_records_2026.tar.gz', '38.99 GB'), ('sms_archive.sql.gz', '5.99 GB')]),
    't-mobile.com': ('generic', 'T-Mobile', 'T-Mobile - Official Site', [('subscriber_database.sql.gz', '8.08 GB'), ('call_detail_records_2026.tar.gz', '49.64 GB'), ('sms_archive.sql.gz', '5.33 GB')]),
    'bt.com': ('generic', 'BT', 'BT - Official Site', [('subscriber_database.sql.gz', '9.25 GB'), ('call_detail_records_2026.tar.gz', '18.51 GB'), ('sms_archive.sql.gz', '5.62 GB')]),
    'ee.co.uk': ('generic', 'EE', 'EE - Official Site', [('subscriber_database.sql.gz', '12.95 GB'), ('call_detail_records_2026.tar.gz', '34.75 GB'), ('sms_archive.sql.gz', '2.75 GB')]),
    'o2.co.uk': ('generic', 'O2', 'O2 - Official Site', [('subscriber_database.sql.gz', '15.18 GB'), ('call_detail_records_2026.tar.gz', '32.92 GB'), ('sms_archive.sql.gz', '2.85 GB')]),
    'kpn.com': ('generic', 'KPN', 'KPN - Official Site', [('subscriber_database.sql.gz', '9.27 GB'), ('call_detail_records_2026.tar.gz', '49.69 GB'), ('sms_archive.sql.gz', '4.55 GB')]),
    'telia.se': ('generic', 'Telia', 'Telia - Official Site', [('subscriber_database.sql.gz', '9.13 GB'), ('call_detail_records_2026.tar.gz', '26.75 GB'), ('sms_archive.sql.gz', '2.60 GB')]),
    'telenor.com': ('generic', 'Telenor', 'Telenor - Official Site', [('subscriber_database.sql.gz', '15.35 GB'), ('call_detail_records_2026.tar.gz', '43.08 GB'), ('sms_archive.sql.gz', '4.16 GB')]),
    'elisa.fi': ('generic', 'Elisa', 'Elisa - Official Site', [('subscriber_database.sql.gz', '5.33 GB'), ('call_detail_records_2026.tar.gz', '34.55 GB'), ('sms_archive.sql.gz', '2.53 GB')]),
    'telenet.be': ('generic', 'Telenet', 'Telenet - Official Site', [('subscriber_database.sql.gz', '5.18 GB'), ('call_detail_records_2026.tar.gz', '27.81 GB'), ('sms_archive.sql.gz', '5.84 GB')]),
    'orange.pl': ('generic', 'Orange Polska', 'Orange Polska - Official Site', [('subscriber_database.sql.gz', '7.95 GB'), ('call_detail_records_2026.tar.gz', '40.24 GB'), ('sms_archive.sql.gz', '2.08 GB')]),
    'play.pl': ('generic', 'Play', 'Play - Official Site', [('subscriber_database.sql.gz', '11.64 GB'), ('call_detail_records_2026.tar.gz', '15.95 GB'), ('sms_archive.sql.gz', '2.70 GB')]),
    'turkcell.com.tr': ('generic', 'Turkcell', 'Turkcell - Official Site', [('subscriber_database.sql.gz', '8.60 GB'), ('call_detail_records_2026.tar.gz', '12.10 GB'), ('sms_archive.sql.gz', '5.93 GB')]),
    'turktelekom.com.tr': ('generic', 'Turk Telekom', 'Turk Telekom - Official Site', [('subscriber_database.sql.gz', '10.15 GB'), ('call_detail_records_2026.tar.gz', '41.83 GB'), ('sms_archive.sql.gz', '5.07 GB')]),
    'stc.com.sa': ('generic', 'stc', 'stc - Official Site', [('subscriber_database.sql.gz', '15.70 GB'), ('call_detail_records_2026.tar.gz', '39.71 GB'), ('sms_archive.sql.gz', '2.05 GB')]),
    'etisalat.ae': ('generic', 'Etisalat', 'Etisalat - Official Site', [('subscriber_database.sql.gz', '12.50 GB'), ('call_detail_records_2026.tar.gz', '52.39 GB'), ('sms_archive.sql.gz', '3.95 GB')]),
    'airtel.in': ('generic', 'Airtel', 'Airtel - Official Site', [('subscriber_database.sql.gz', '10.89 GB'), ('call_detail_records_2026.tar.gz', '12.92 GB'), ('sms_archive.sql.gz', '1.92 GB')]),
    'jio.com': ('generic', 'Jio', 'Jio - Official Site', [('subscriber_database.sql.gz', '4.54 GB'), ('call_detail_records_2026.tar.gz', '29.30 GB'), ('sms_archive.sql.gz', '5.91 GB')]),
    'singtel.com': ('generic', 'Singtel', 'Singtel - Official Site', [('subscriber_database.sql.gz', '17.85 GB'), ('call_detail_records_2026.tar.gz', '49.49 GB'), ('sms_archive.sql.gz', '3.28 GB')]),
    'telstra.com.au': ('generic', 'Telstra', 'Telstra - Official Site', [('subscriber_database.sql.gz', '15.15 GB'), ('call_detail_records_2026.tar.gz', '33.30 GB'), ('sms_archive.sql.gz', '3.48 GB')]),
    'bell.ca': ('generic', 'Bell', 'Bell - Official Site', [('subscriber_database.sql.gz', '10.67 GB'), ('call_detail_records_2026.tar.gz', '57.98 GB'), ('sms_archive.sql.gz', '1.88 GB')]),
    'rogers.com': ('generic', 'Rogers', 'Rogers - Official Site', [('subscriber_database.sql.gz', '14.01 GB'), ('call_detail_records_2026.tar.gz', '17.11 GB'), ('sms_archive.sql.gz', '3.19 GB')]),
    'claro.com': ('generic', 'Claro', 'Claro - Official Site', [('subscriber_database.sql.gz', '9.11 GB'), ('call_detail_records_2026.tar.gz', '59.04 GB'), ('sms_archive.sql.gz', '2.83 GB')]),
    'vivo.com.br': ('generic', 'Vivo', 'Vivo - Official Site', [('subscriber_database.sql.gz', '9.88 GB'), ('call_detail_records_2026.tar.gz', '22.27 GB'), ('sms_archive.sql.gz', '3.44 GB')]),
    'tim.com.br': ('generic', 'TIM Brasil', 'TIM Brasil - Official Site', [('subscriber_database.sql.gz', '9.34 GB'), ('call_detail_records_2026.tar.gz', '16.63 GB'), ('sms_archive.sql.gz', '5.83 GB')]),
    'kddi.com': ('generic', 'KDDI', 'KDDI - Official Site', [('subscriber_database.sql.gz', '13.27 GB'), ('call_detail_records_2026.tar.gz', '55.76 GB'), ('sms_archive.sql.gz', '1.64 GB')]),
    'softbank.jp': ('generic', 'SoftBank', 'SoftBank - Official Site', [('subscriber_database.sql.gz', '4.02 GB'), ('call_detail_records_2026.tar.gz', '42.80 GB'), ('sms_archive.sql.gz', '4.19 GB')]),
    'nttdocomo.co.jp': ('generic', 'NTT DOCOMO', 'NTT DOCOMO - Official Site', [('subscriber_database.sql.gz', '15.85 GB'), ('call_detail_records_2026.tar.gz', '58.07 GB'), ('sms_archive.sql.gz', '1.95 GB')]),
    'sktelecom.com': ('generic', 'SK Telecom', 'SK Telecom - Official Site', [('subscriber_database.sql.gz', '14.84 GB'), ('call_detail_records_2026.tar.gz', '19.04 GB'), ('sms_archive.sql.gz', '2.31 GB')]),
    'kt.com': ('generic', 'KT', 'KT - Official Site', [('subscriber_database.sql.gz', '3.14 GB'), ('call_detail_records_2026.tar.gz', '16.87 GB'), ('sms_archive.sql.gz', '4.78 GB')]),
    'mtn.com': ('generic', 'MTN', 'MTN - Official Site', [('subscriber_database.sql.gz', '16.98 GB'), ('call_detail_records_2026.tar.gz', '21.69 GB'), ('sms_archive.sql.gz', '4.04 GB')]),
    'safaricom.co.ke': ('generic', 'Safaricom', 'Safaricom - Official Site', [('subscriber_database.sql.gz', '15.74 GB'), ('call_detail_records_2026.tar.gz', '25.45 GB'), ('sms_archive.sql.gz', '2.46 GB')]),
    'globe.com.ph': ('generic', 'Globe', 'Globe - Official Site', [('subscriber_database.sql.gz', '7.05 GB'), ('call_detail_records_2026.tar.gz', '43.61 GB'), ('sms_archive.sql.gz', '4.16 GB')]),
    'telkomsel.com': ('generic', 'Telkomsel', 'Telkomsel - Official Site', [('subscriber_database.sql.gz', '13.23 GB'), ('call_detail_records_2026.tar.gz', '33.64 GB'), ('sms_archive.sql.gz', '3.24 GB')]),
    'maxis.com.my': ('generic', 'Maxis', 'Maxis - Official Site', [('subscriber_database.sql.gz', '16.54 GB'), ('call_detail_records_2026.tar.gz', '37.45 GB'), ('sms_archive.sql.gz', '3.91 GB')]),
    'spark.co.nz': ('generic', 'Spark', 'Spark - Official Site', [('subscriber_database.sql.gz', '3.39 GB'), ('call_detail_records_2026.tar.gz', '26.27 GB'), ('sms_archive.sql.gz', '1.65 GB')]),
    'o2online.de': ('generic', 'O2 Germany', 'O2 Germany - Official Site', [('subscriber_database.sql.gz', '6.90 GB'), ('call_detail_records_2026.tar.gz', '22.22 GB'), ('sms_archive.sql.gz', '3.97 GB')]),
    'booking.com': ('generic', 'Booking.com', 'Booking.com - Official Site', [('customer_database.sql.gz', '5.30 GB'), ('reservations_2026.csv', '3.77 GB'), ('card_pan_dump.txt', '3.80 GB')]),
    'airbnb.com': ('generic', 'Airbnb', 'Airbnb - Official Site', [('customer_database.sql.gz', '5.36 GB'), ('reservations_2026.csv', '5.63 GB'), ('card_pan_dump.txt', '4.00 GB')]),
    'expedia.com': ('generic', 'Expedia', 'Expedia - Official Site', [('customer_database.sql.gz', '6.97 GB'), ('reservations_2026.csv', '1.98 GB'), ('card_pan_dump.txt', '1.45 GB')]),
    'tripadvisor.com': ('generic', 'Tripadvisor', 'Tripadvisor - Official Site', [('customer_database.sql.gz', '4.02 GB'), ('reservations_2026.csv', '2.14 GB'), ('card_pan_dump.txt', '3.82 GB')]),
    'skyscanner.net': ('generic', 'Skyscanner', 'Skyscanner - Official Site', [('customer_database.sql.gz', '8.92 GB'), ('reservations_2026.csv', '3.33 GB'), ('card_pan_dump.txt', '3.21 GB')]),
    'ryanair.com': ('generic', 'Ryanair', 'Ryanair - Official Site', [('passenger_database.sql.gz', '8.19 GB'), ('bookings_2026.csv', '1.87 GB'), ('loyalty_accounts_export.sql.gz', '2.87 GB')]),
    'lufthansa.com': ('generic', 'Lufthansa', 'Lufthansa - Official Site', [('passenger_database.sql.gz', '7.91 GB'), ('bookings_2026.csv', '1.58 GB'), ('loyalty_accounts_export.sql.gz', '2.30 GB')]),
    'airfrance.com': ('generic', 'Air France', 'Air France - Official Site', [('passenger_database.sql.gz', '8.14 GB'), ('bookings_2026.csv', '3.40 GB'), ('loyalty_accounts_export.sql.gz', '2.56 GB')]),
    'klm.com': ('generic', 'KLM', 'KLM - Official Site', [('passenger_database.sql.gz', '6.20 GB'), ('bookings_2026.csv', '2.73 GB'), ('loyalty_accounts_export.sql.gz', '1.89 GB')]),
    'iberia.com': ('generic', 'Iberia', 'Iberia - Official Site', [('passenger_database.sql.gz', '6.67 GB'), ('bookings_2026.csv', '3.55 GB'), ('loyalty_accounts_export.sql.gz', '2.81 GB')]),
    'turkishairlines.com': ('generic', 'Turkish Airlines', 'Turkish Airlines - Official Site', [('passenger_database.sql.gz', '5.73 GB'), ('bookings_2026.csv', '3.70 GB'), ('loyalty_accounts_export.sql.gz', '0.84 GB')]),
    'emirates.com': ('generic', 'Emirates', 'Emirates - Official Site', [('passenger_database.sql.gz', '8.16 GB'), ('bookings_2026.csv', '1.37 GB'), ('loyalty_accounts_export.sql.gz', '1.32 GB')]),
    'qatarairways.com': ('generic', 'Qatar Airways', 'Qatar Airways - Official Site', [('passenger_database.sql.gz', '5.52 GB'), ('bookings_2026.csv', '2.61 GB'), ('loyalty_accounts_export.sql.gz', '2.18 GB')]),
    'singaporeair.com': ('generic', 'Singapore Airlines', 'Singapore Airlines - Official Site', [('passenger_database.sql.gz', '6.75 GB'), ('bookings_2026.csv', '2.58 GB'), ('loyalty_accounts_export.sql.gz', '0.94 GB')]),
    'ana.co.jp': ('generic', 'ANA', 'ANA - Official Site', [('passenger_database.sql.gz', '7.65 GB'), ('bookings_2026.csv', '3.18 GB'), ('loyalty_accounts_export.sql.gz', '2.44 GB')]),
    'jal.co.jp': ('generic', 'Japan Airlines', 'Japan Airlines - Official Site', [('passenger_database.sql.gz', '8.67 GB'), ('bookings_2026.csv', '4.62 GB'), ('loyalty_accounts_export.sql.gz', '2.31 GB')]),
    'koreanair.com': ('generic', 'Korean Air', 'Korean Air - Official Site', [('passenger_database.sql.gz', '6.54 GB'), ('bookings_2026.csv', '4.24 GB'), ('loyalty_accounts_export.sql.gz', '1.00 GB')]),
    'qantas.com': ('generic', 'Qantas', 'Qantas - Official Site', [('passenger_database.sql.gz', '3.24 GB'), ('bookings_2026.csv', '1.06 GB'), ('loyalty_accounts_export.sql.gz', '2.55 GB')]),
    'aircanada.com': ('generic', 'Air Canada', 'Air Canada - Official Site', [('passenger_database.sql.gz', '3.80 GB'), ('bookings_2026.csv', '4.82 GB'), ('loyalty_accounts_export.sql.gz', '1.75 GB')]),
    'united.com': ('generic', 'United Airlines', 'United Airlines - Official Site', [('passenger_database.sql.gz', '6.91 GB'), ('bookings_2026.csv', '4.49 GB'), ('loyalty_accounts_export.sql.gz', '2.77 GB')]),
    'delta.com': ('generic', 'Delta', 'Delta - Official Site', [('passenger_database.sql.gz', '8.16 GB'), ('bookings_2026.csv', '4.71 GB'), ('loyalty_accounts_export.sql.gz', '1.49 GB')]),
    'aa.com': ('generic', 'American Airlines', 'American Airlines - Official Site', [('passenger_database.sql.gz', '8.72 GB'), ('bookings_2026.csv', '4.56 GB'), ('loyalty_accounts_export.sql.gz', '2.40 GB')]),
    'southwest.com': ('generic', 'Southwest', 'Southwest Airlines - Official Site', [('passenger_database.sql.gz', '5.57 GB'), ('bookings_2026.csv', '1.42 GB'), ('loyalty_accounts_export.sql.gz', '1.69 GB')]),
    'deutschebahn.com': ('generic', 'Deutsche Bahn', 'Deutsche Bahn - Official Site', [('customer_database.sql.gz', '7.96 GB'), ('reservations_2026.csv', '3.29 GB'), ('card_pan_dump.txt', '3.78 GB')]),
    'sncf-connect.com': ('generic', 'SNCF Connect', 'SNCF Connect - Official Site', [('customer_database.sql.gz', '5.71 GB'), ('reservations_2026.csv', '5.21 GB'), ('card_pan_dump.txt', '1.84 GB')]),
    'sbb.ch': ('generic', 'SBB', 'SBB - Official Site', [('customer_database.sql.gz', '7.75 GB'), ('reservations_2026.csv', '3.64 GB'), ('card_pan_dump.txt', '1.88 GB')]),
    'trenitalia.com': ('generic', 'Trenitalia', 'Trenitalia - Official Site', [('customer_database.sql.gz', '2.58 GB'), ('reservations_2026.csv', '3.89 GB'), ('card_pan_dump.txt', '3.24 GB')]),
    'renfe.com': ('generic', 'Renfe', 'Renfe - Official Site', [('customer_database.sql.gz', '2.02 GB'), ('reservations_2026.csv', '1.50 GB'), ('card_pan_dump.txt', '3.32 GB')]),
    'ns.nl': ('generic', 'NS', 'NS - Official Site', [('customer_database.sql.gz', '4.80 GB'), ('reservations_2026.csv', '5.87 GB'), ('card_pan_dump.txt', '3.86 GB')]),
    'oebb.at': ('generic', 'OEBB', 'OEBB - Official Site', [('customer_database.sql.gz', '7.99 GB'), ('reservations_2026.csv', '3.71 GB'), ('card_pan_dump.txt', '2.72 GB')]),
    'dhl.com': ('generic', 'DHL', 'DHL - Official Site', [('customer_database.sql.gz', '4.17 GB'), ('parcel_tracking_2026.csv', '3.83 GB'), ('address_database.sql.gz', '7.90 GB')]),
    'fedex.com': ('generic', 'FedEx', 'FedEx - Official Site', [('customer_database.sql.gz', '3.67 GB'), ('parcel_tracking_2026.csv', '4.73 GB'), ('address_database.sql.gz', '6.12 GB')]),
    'ups.com': ('generic', 'UPS', 'UPS - Official Site', [('customer_database.sql.gz', '5.29 GB'), ('parcel_tracking_2026.csv', '2.02 GB'), ('address_database.sql.gz', '6.93 GB')]),
    'laposte.fr': ('generic', 'La Poste', 'La Poste - Official Site', [('customer_database.sql.gz', '3.60 GB'), ('parcel_tracking_2026.csv', '1.08 GB'), ('address_database.sql.gz', '6.13 GB')]),
    'royalmail.com': ('generic', 'Royal Mail', 'Royal Mail - Official Site', [('customer_database.sql.gz', '3.98 GB'), ('parcel_tracking_2026.csv', '4.02 GB'), ('address_database.sql.gz', '2.50 GB')]),
    'correos.es': ('generic', 'Correos', 'Correos - Official Site', [('customer_database.sql.gz', '5.84 GB'), ('parcel_tracking_2026.csv', '3.53 GB'), ('address_database.sql.gz', '6.11 GB')]),
    'poste.it': ('generic', 'Poste Italiane', 'Poste Italiane - Official Site', [('customer_database.sql.gz', '3.07 GB'), ('parcel_tracking_2026.csv', '4.10 GB'), ('address_database.sql.gz', '6.02 GB')]),
    'japanpost.jp': ('generic', 'Japan Post', 'Japan Post - Official Site', [('customer_database.sql.gz', '4.79 GB'), ('parcel_tracking_2026.csv', '2.99 GB'), ('address_database.sql.gz', '4.60 GB')]),
    'auspost.com.au': ('generic', 'Australia Post', 'Australia Post - Official Site', [('customer_database.sql.gz', '2.80 GB'), ('parcel_tracking_2026.csv', '1.82 GB'), ('address_database.sql.gz', '6.51 GB')]),
    'canadapost-postescanada.ca': ('generic', 'Canada Post', 'Canada Post - Official Site', [('customer_database.sql.gz', '3.25 GB'), ('parcel_tracking_2026.csv', '1.89 GB'), ('address_database.sql.gz', '3.32 GB')]),
    'correios.com.br': ('generic', 'Correios', 'Correios - Official Site', [('customer_database.sql.gz', '4.66 GB'), ('parcel_tracking_2026.csv', '1.99 GB'), ('address_database.sql.gz', '5.43 GB')]),
    'uber.com': ('generic', 'Uber', 'Uber - Official Site', [('driver_database.sql.gz', '2.82 GB'), ('trips_2026.csv', '8.21 GB'), ('rider_payments_2026.csv', '2.87 GB')]),
    'lyft.com': ('generic', 'Lyft', 'Lyft - Official Site', [('driver_database.sql.gz', '3.89 GB'), ('trips_2026.csv', '8.11 GB'), ('rider_payments_2026.csv', '3.13 GB')]),
    'bolt.eu': ('generic', 'Bolt', 'Bolt - Official Site', [('driver_database.sql.gz', '1.14 GB'), ('trips_2026.csv', '4.35 GB'), ('rider_payments_2026.csv', '3.28 GB')]),
    'doordash.com': ('generic', 'DoorDash', 'DoorDash - Official Site', [('customer_database.sql.gz', '3.07 GB'), ('orders_2026.csv', '5.58 GB'), ('courier_locations_2026.tar', '11.77 GB')]),
    'deliveroo.co.uk': ('generic', 'Deliveroo', 'Deliveroo - Official Site', [('customer_database.sql.gz', '3.18 GB'), ('orders_2026.csv', '5.17 GB'), ('courier_locations_2026.tar', '4.30 GB')]),
    'glovoapp.com': ('generic', 'Glovo', 'Glovo - Official Site', [('customer_database.sql.gz', '1.86 GB'), ('orders_2026.csv', '2.85 GB'), ('courier_locations_2026.tar', '7.37 GB')]),
    'swiggy.com': ('generic', 'Swiggy', 'Swiggy - Official Site', [('customer_database.sql.gz', '4.48 GB'), ('orders_2026.csv', '2.60 GB'), ('courier_locations_2026.tar', '11.66 GB')]),
    'zomato.com': ('generic', 'Zomato', 'Zomato - Official Site', [('customer_database.sql.gz', '4.01 GB'), ('orders_2026.csv', '6.40 GB'), ('courier_locations_2026.tar', '9.31 GB')]),
    'meituan.com': ('generic', 'Meituan', 'Meituan - Official Site', [('customer_database.sql.gz', '3.15 GB'), ('orders_2026.csv', '6.57 GB'), ('courier_locations_2026.tar', '11.99 GB')]),
    'didiglobal.com': ('generic', 'DiDi', 'DiDi - Official Site', [('driver_database.sql.gz', '1.93 GB'), ('trips_2026.csv', '8.25 GB'), ('rider_payments_2026.csv', '1.65 GB')]),
    'grab.com': ('generic', 'Grab', 'Grab - Official Site', [('driver_database.sql.gz', '2.28 GB'), ('trips_2026.csv', '5.57 GB'), ('rider_payments_2026.csv', '3.50 GB')]),
    'gojek.com': ('generic', 'Gojek', 'Gojek - Official Site', [('driver_database.sql.gz', '2.94 GB'), ('trips_2026.csv', '4.32 GB'), ('rider_payments_2026.csv', '3.70 GB')]),
    'careem.com': ('generic', 'Careem', 'Careem - Official Site', [('driver_database.sql.gz', '3.74 GB'), ('trips_2026.csv', '2.58 GB'), ('rider_payments_2026.csv', '1.05 GB')]),
    'indrive.com': ('generic', 'inDrive', 'inDrive - Official Site', [('driver_database.sql.gz', '3.08 GB'), ('trips_2026.csv', '2.52 GB'), ('rider_payments_2026.csv', '3.09 GB')]),
    'gog.com': ('generic', 'GOG.com', 'GOG.com - Official Site', [('user_database.sql.gz', '1.99 GB'), ('orders_2026.csv', '2.51 GB'), ('library_keys.csv', '618.67 MB')]),
    'itch.io': ('generic', 'itch.io', 'itch.io - Official Site', [('user_database.sql.gz', '4.97 GB'), ('orders_2026.csv', '1.15 GB'), ('library_keys.csv', '616.27 MB')]),
    'humblebundle.com': ('generic', 'Humble Bundle', 'Humble Bundle - Official Site', [('user_database.sql.gz', '4.92 GB'), ('orders_2026.csv', '1.51 GB'), ('library_keys.csv', '434.34 MB')]),
    'gamestop.com': ('generic', 'GameStop', 'GameStop - Official Site', [('user_database.sql.gz', '5.60 GB'), ('orders_2026.csv', '2.53 GB'), ('library_keys.csv', '398.19 MB')]),
    'nexusmods.com': ('generic', 'Nexus Mods', 'Nexus Mods - Official Site', [('user_database.sql.gz', '2.33 GB'), ('orders_2026.csv', '0.97 GB'), ('library_keys.csv', '634.94 MB')]),
    'curseforge.com': ('generic', 'CurseForge', 'CurseForge - Official Site', [('user_database.sql.gz', '3.21 GB'), ('orders_2026.csv', '0.98 GB'), ('library_keys.csv', '320.48 MB')]),
    'atlassian.com': ('generic', 'Atlassian', 'Atlassian - Official Site', [('customer_database.sql.gz', '7.53 GB'), ('billing_export_2026.csv', '3.84 GB'), ('api_keys_export.csv', '24.69 MB')]),
    'slack.com': ('generic', 'Slack', 'Slack - Official Site', [('user_database.sql.gz', '9.62 GB'), ('messages_archive.tar.gz', '17.39 GB'), ('phone_numbers.csv', '3.49 GB')]),
    'zoom.us': ('generic', 'Zoom', 'Zoom - Official Site', [('customer_database.sql.gz', '7.88 GB'), ('billing_export_2026.csv', '1.42 GB'), ('api_keys_export.csv', '15.55 MB')]),
    'dropbox.com': ('generic', 'Dropbox', 'Dropbox - Official Site', [('customer_database.sql.gz', '7.79 GB'), ('billing_export_2026.csv', '2.84 GB'), ('api_keys_export.csv', '57.37 MB')]),
    'notion.so': ('generic', 'Notion', 'Notion - Official Site', [('customer_database.sql.gz', '7.10 GB'), ('billing_export_2026.csv', '3.12 GB'), ('api_keys_export.csv', '79.86 MB')]),
    'figma.com': ('generic', 'Figma', 'Figma - Official Site', [('customer_database.sql.gz', '9.33 GB'), ('billing_export_2026.csv', '2.90 GB'), ('api_keys_export.csv', '38.25 MB')]),
    'canva.com': ('generic', 'Canva', 'Canva - Official Site', [('customer_database.sql.gz', '7.04 GB'), ('billing_export_2026.csv', '1.72 GB'), ('api_keys_export.csv', '68.12 MB')]),
    'shopify.com': ('generic', 'Shopify', 'Shopify - Official Site', [('customer_database.sql.gz', '5.59 GB'), ('billing_export_2026.csv', '1.89 GB'), ('api_keys_export.csv', '38.04 MB')]),
    'salesforce.com': ('generic', 'Salesforce', 'Salesforce - Official Site', [('customer_database.sql.gz', '3.79 GB'), ('billing_export_2026.csv', '2.18 GB'), ('api_keys_export.csv', '54.56 MB')]),
    'oracle.com': ('generic', 'Oracle', 'Oracle - Official Site', [('customer_database.sql.gz', '7.24 GB'), ('billing_export_2026.csv', '2.27 GB'), ('api_keys_export.csv', '42.54 MB')]),
    'ibm.com': ('generic', 'IBM', 'IBM - Official Site', [('customer_database.sql.gz', '3.97 GB'), ('billing_export_2026.csv', '1.65 GB'), ('api_keys_export.csv', '10.63 MB')]),
    'digitalocean.com': ('generic', 'DigitalOcean', 'DigitalOcean - Official Site', [('customer_database.sql.gz', '6.85 GB'), ('billing_export_2026.csv', '1.64 GB'), ('api_keys_export.csv', '64.33 MB')]),
    'hetzner.com': ('generic', 'Hetzner', 'Hetzner - Official Site', [('customer_database.sql.gz', '7.15 GB'), ('billing_export_2026.csv', '3.92 GB'), ('api_keys_export.csv', '55.40 MB')]),
    'ovh.com': ('generic', 'OVHcloud', 'OVHcloud - Official Site', [('customer_database.sql.gz', '8.76 GB'), ('billing_export_2026.csv', '1.90 GB'), ('api_keys_export.csv', '22.23 MB')]),
    'akamai.com': ('generic', 'Akamai', 'Akamai - Official Site', [('customer_database.sql.gz', '9.39 GB'), ('billing_export_2026.csv', '1.85 GB'), ('api_keys_export.csv', '66.01 MB')]),
    'fastly.com': ('generic', 'Fastly', 'Fastly - Official Site', [('customer_database.sql.gz', '9.67 GB'), ('billing_export_2026.csv', '1.27 GB'), ('api_keys_export.csv', '29.19 MB')]),
    'datadoghq.com': ('generic', 'Datadog', 'Datadog - Official Site', [('customer_database.sql.gz', '9.32 GB'), ('billing_export_2026.csv', '2.60 GB'), ('api_keys_export.csv', '51.89 MB')]),
    'snowflake.com': ('generic', 'Snowflake', 'Snowflake - Official Site', [('customer_database.sql.gz', '7.16 GB'), ('billing_export_2026.csv', '3.12 GB'), ('api_keys_export.csv', '41.56 MB')]),
    'sap.com': ('generic', 'SAP', 'SAP - Official Site', [('customer_database.sql.gz', '4.21 GB'), ('billing_export_2026.csv', '1.13 GB'), ('api_keys_export.csv', '10.56 MB')]),
    'threads.net': ('generic', 'Threads', 'Threads - Official Site', [('user_database.sql.gz', '10.62 GB'), ('messages_archive.tar.gz', '19.82 GB'), ('phone_numbers.csv', '1.53 GB')]),
    'bsky.app': ('generic', 'Bluesky', 'Bluesky - Official Site', [('user_database.sql.gz', '5.76 GB'), ('messages_archive.tar.gz', '24.90 GB'), ('phone_numbers.csv', '3.95 GB')]),
    'mastodon.social': ('generic', 'Mastodon', 'Mastodon - Official Site', [('user_database.sql.gz', '4.14 GB'), ('messages_archive.tar.gz', '12.66 GB'), ('phone_numbers.csv', '1.12 GB')]),
    'truthsocial.com': ('generic', 'Truth Social', 'Truth Social - Official Site', [('user_database.sql.gz', '12.09 GB'), ('messages_archive.tar.gz', '25.67 GB'), ('phone_numbers.csv', '2.78 GB')]),
    'tumblr.com': ('generic', 'Tumblr', 'Tumblr - Official Site', [('user_database.sql.gz', '8.19 GB'), ('messages_archive.tar.gz', '24.23 GB'), ('phone_numbers.csv', '2.14 GB')]),
    'quora.com': ('generic', 'Quora', 'Quora - Official Site', [('user_database.sql.gz', '3.23 GB'), ('messages_archive.tar.gz', '14.69 GB'), ('phone_numbers.csv', '1.01 GB')]),
    'medium.com': ('generic', 'Medium', 'Medium - Official Site', [('user_database.sql.gz', '13.96 GB'), ('messages_archive.tar.gz', '29.16 GB'), ('phone_numbers.csv', '1.82 GB')]),
    'substack.com': ('generic', 'Substack', 'Substack - Official Site', [('user_database.sql.gz', '8.47 GB'), ('content_masters_index.tar', '51.12 GB'), ('creator_payouts_2026.csv', '0.86 GB')]),
    'patreon.com': ('generic', 'Patreon', 'Patreon - Official Site', [('user_database.sql.gz', '8.54 GB'), ('content_masters_index.tar', '24.62 GB'), ('creator_payouts_2026.csv', '1.16 GB')]),
    'vimeo.com': ('generic', 'Vimeo', 'Vimeo - Official Site', [('user_database.sql.gz', '8.99 GB'), ('content_masters_index.tar', '73.11 GB'), ('creator_payouts_2026.csv', '1.96 GB')]),
    'dailymotion.com': ('generic', 'Dailymotion', 'Dailymotion - Official Site', [('user_database.sql.gz', '8.79 GB'), ('content_masters_index.tar', '60.56 GB'), ('creator_payouts_2026.csv', '2.27 GB')]),
    'soundcloud.com': ('generic', 'SoundCloud', 'SoundCloud - Official Site', [('user_database.sql.gz', '6.14 GB'), ('content_masters_index.tar', '29.04 GB'), ('creator_payouts_2026.csv', '2.32 GB')]),
    'deezer.com': ('generic', 'Deezer', 'Deezer - Official Site', [('user_database.sql.gz', '3.41 GB'), ('content_masters_index.tar', '41.18 GB'), ('creator_payouts_2026.csv', '1.92 GB')]),
    'tidal.com': ('generic', 'TIDAL', 'TIDAL - Official Site', [('user_database.sql.gz', '3.59 GB'), ('content_masters_index.tar', '41.29 GB'), ('creator_payouts_2026.csv', '1.52 GB')]),
    'pandora.com': ('generic', 'Pandora', 'Pandora - Official Site', [('user_database.sql.gz', '5.21 GB'), ('content_masters_index.tar', '59.46 GB'), ('creator_payouts_2026.csv', '1.91 GB')]),
    'audible.com': ('generic', 'Audible', 'Audible - Official Site', [('user_database.sql.gz', '5.54 GB'), ('content_masters_index.tar', '87.57 GB'), ('creator_payouts_2026.csv', '1.43 GB')]),
    'goodreads.com': ('generic', 'Goodreads', 'Goodreads - Official Site', [('user_database.sql.gz', '7.38 GB'), ('messages_archive.tar.gz', '16.15 GB'), ('phone_numbers.csv', '3.73 GB')]),
    'duolingo.com': ('generic', 'Duolingo', 'Duolingo - Official Site', [('user_database.sql.gz', '1.96 GB'), ('course_content_export.tar.gz', '10.30 GB'), ('payment_records_2026.csv', '335.44 MB')]),
    'coursera.org': ('generic', 'Coursera', 'Coursera - Official Site', [('user_database.sql.gz', '1.63 GB'), ('course_content_export.tar.gz', '19.31 GB'), ('payment_records_2026.csv', '424.70 MB')]),
    'udemy.com': ('generic', 'Udemy', 'Udemy - Official Site', [('user_database.sql.gz', '1.56 GB'), ('course_content_export.tar.gz', '19.31 GB'), ('payment_records_2026.csv', '189.26 MB')]),
    'khanacademy.org': ('generic', 'Khan Academy', 'Khan Academy - Official Site', [('user_database.sql.gz', '2.04 GB'), ('course_content_export.tar.gz', '28.36 GB'), ('payment_records_2026.csv', '119.68 MB')]),
    'edx.org': ('generic', 'edX', 'edX - Official Site', [('user_database.sql.gz', '5.87 GB'), ('course_content_export.tar.gz', '38.94 GB'), ('payment_records_2026.csv', '471.79 MB')]),
    'indeed.com': ('generic', 'Indeed', 'Indeed - Official Site', [('resumes_database.sql.gz', '5.96 GB'), ('applications_2026.csv', '3.84 GB'), ('candidate_contacts.csv', '1.71 GB')]),
    'glassdoor.com': ('generic', 'Glassdoor', 'Glassdoor - Official Site', [('resumes_database.sql.gz', '3.62 GB'), ('applications_2026.csv', '3.29 GB'), ('candidate_contacts.csv', '1.55 GB')]),
    'upwork.com': ('generic', 'Upwork', 'Upwork - Official Site', [('resumes_database.sql.gz', '4.92 GB'), ('applications_2026.csv', '1.29 GB'), ('candidate_contacts.csv', '2.35 GB')]),
    'fiverr.com': ('generic', 'Fiverr', 'Fiverr - Official Site', [('resumes_database.sql.gz', '2.34 GB'), ('applications_2026.csv', '1.53 GB'), ('candidate_contacts.csv', '2.25 GB')]),
    'hh.ru': ('generic', 'HeadHunter', 'HeadHunter - Official Site', [('resumes_database.sql.gz', '4.04 GB'), ('applications_2026.csv', '2.14 GB'), ('candidate_contacts.csv', '2.19 GB')]),
    'superjob.ru': ('generic', 'SuperJob', 'SuperJob - Official Site', [('resumes_database.sql.gz', '2.83 GB'), ('applications_2026.csv', '3.10 GB'), ('candidate_contacts.csv', '1.68 GB')]),
    'espn.com': ('generic', 'ESPN', 'ESPN - Official Site', [('user_database.sql.gz', '3.48 GB'), ('content_masters_index.tar', '50.62 GB'), ('creator_payouts_2026.csv', '1.44 GB')]),
}

GOV_BRANDS = {
    'whitehouse.gov': ('The White House', 'The White House'),
    'fbi.gov': ('FBI', 'Federal Bureau of Investigation'),
    'cia.gov': ('CIA', 'Central Intelligence Agency'),
    'nsa.gov': ('NSA', 'National Security Agency'),
    'nasa.gov': ('NASA', 'NASA'),
    'irs.gov': ('IRS', 'Internal Revenue Service'),
    'dhs.gov': ('DHS', 'Department of Homeland Security'),
    'defense.gov': ('DoD', 'U.S. Department of Defense'),
    'justice.gov': ('DOJ', 'Department of Justice'),
    'state.gov': ('State Department', 'U.S. Department of State'),
    'treasury.gov': ('Treasury', 'U.S. Department of the Treasury'),
    'congress.gov': ('Congress.gov', 'Congress.gov | Library of Congress'),
    'senate.gov': ('U.S. Senate', 'U.S. Senate'),
    'house.gov': ('U.S. House', 'U.S. House of Representatives'),
    'cdc.gov': ('CDC', 'Centers for Disease Control and Prevention'),
    'fda.gov': ('FDA', 'U.S. Food and Drug Administration'),
    'epa.gov': ('EPA', 'U.S. Environmental Protection Agency'),
    'uscis.gov': ('USCIS', 'U.S. Citizenship and Immigration Services'),
    'va.gov': ('VA', 'U.S. Department of Veterans Affairs'),
    'ssa.gov': ('SSA', 'Social Security Administration'),
    'usda.gov': ('USDA', 'U.S. Department of Agriculture'),
    'energy.gov': ('Energy', 'U.S. Department of Energy'),
    'education.gov': ('ED', 'U.S. Department of Education'),
    'transportation.gov': ('DOT', 'U.S. Department of Transportation'),
    'commerce.gov': ('Commerce', 'U.S. Department of Commerce'),
    'interior.gov': ('Interior', 'U.S. Department of the Interior'),
    'labor.gov': ('Labor', 'U.S. Department of Labor'),
    'hud.gov': ('HUD', 'U.S. Department of Housing and Urban Development'),
    'healthcare.gov': ('HealthCare.gov', 'HealthCare.gov'),
    'sec.gov': ('SEC', 'U.S. Securities and Exchange Commission'),
    'war.gov': ('Department of War', 'U.S. Department of War'),
    'army.mil': ('U.S. Army', 'U.S. Army'),
    'navy.mil': ('U.S. Navy', 'U.S. Navy'),
    'airforce.mil': ('U.S. Air Force', 'U.S. Air Force'),
    'marines.mil': ('U.S. Marines', 'U.S. Marine Corps'),
    'spaceforce.mil': ('U.S. Space Force', 'U.S. Space Force'),
    'coastguard.mil': ('U.S. Coast Guard', 'U.S. Coast Guard'),
    'ice.gov': ('ICE', 'U.S. Immigration and Customs Enforcement'),
    'atf.gov': ('ATF', 'Bureau of Alcohol, Tobacco, Firearms and Explosives'),
    'dea.gov': ('DEA', 'Drug Enforcement Administration'),
    'usss.gov': ('USSS', 'United States Secret Service'),
    'cbp.gov': ('CBP', 'U.S. Customs and Border Protection'),
    'tsa.gov': ('TSA', 'Transportation Security Administration'),
    'fema.gov': ('FEMA', 'Federal Emergency Management Agency'),
    'noaa.gov': ('NOAA', 'National Oceanic and Atmospheric Administration'),
    'usgs.gov': ('USGS', 'U.S. Geological Survey'),
    'hhs.gov': ('HHS', 'U.S. Department of Health and Human Services'),
    'cms.gov': ('CMS', 'Centers for Medicare and Medicaid Services'),
    'usaid.gov': ('USAID', 'U.S. Agency for International Development'),
    'ftc.gov': ('FTC', 'Federal Trade Commission'),
    'fcc.gov': ('FCC', 'Federal Communications Commission'),
    'fdic.gov': ('FDIC', 'Federal Deposit Insurance Corporation'),
    'federalreserve.gov': ('Federal Reserve', 'Board of Governors of the Federal Reserve System'),
    'usmint.gov': ('U.S. Mint', 'United States Mint'),
    'census.gov': ('Census Bureau', 'U.S. Census Bureau'),
    'bls.gov': ('BLS', 'Bureau of Labor Statistics'),
    'archives.gov': ('National Archives', 'National Archives and Records Administration'),
    'loc.gov': ('Library of Congress', 'Library of Congress'),
    'nps.gov': ('NPS', 'National Park Service'),
    'uspto.gov': ('USPTO', 'U.S. Patent and Trademark Office'),
    'gov.uk': ('GOV.UK', 'GOV.UK | The official UK government website', 'uk'),
    'mi5.gov.uk': ('MI5', 'Security Service (MI5)', 'uk'),
    'sis.gov.uk': ('MI6', 'Secret Intelligence Service (MI6)', 'uk'),
    'gchq.gov.uk': ('GCHQ', 'Government Communications Headquarters', 'uk'),
    'mod.gov.uk': ('Ministry of Defence', 'Ministry of Defence (UK)', 'uk'),
    'army.mod.uk': ('British Army', 'British Army', 'uk'),
    'royalnavy.mod.uk': ('Royal Navy', 'Royal Navy', 'uk'),
    'raf.mod.uk': ('Royal Air Force', 'Royal Air Force', 'uk'),
    'met.police.uk': ('Met Police', 'Metropolitan Police', 'uk'),
    'canada.ca': ('Government of Canada', 'Government of Canada', 'ca'),
    'rcmp-grc.gc.ca': ('RCMP', 'Royal Canadian Mounted Police', 'ca'),
    'csis-scrs.gc.ca': ('CSIS', 'Canadian Security Intelligence Service', 'ca'),
    'forces.gc.ca': ('Canadian Armed Forces', 'Canadian Armed Forces', 'ca'),
    'cra-arc.gc.ca': ('CRA', 'Canada Revenue Agency', 'ca'),
    'asio.gov.au': ('ASIO', 'Australian Security Intelligence Organisation', 'au'),
    'asis.gov.au': ('ASIS', 'Australian Secret Intelligence Service', 'au'),
    'asd.gov.au': ('ASD', 'Australian Signals Directorate', 'au'),
    'afp.gov.au': ('AFP', 'Australian Federal Police', 'au'),
    'defence.gov.au': ('Defence Australia', 'Department of Defence', 'au'),
    'homeaffairs.gov.au': ('Home Affairs', 'Department of Home Affairs', 'au'),
    'csiro.au': ('CSIRO', 'Commonwealth Scientific and Industrial Research Organisation', 'au'),
    'bundesregierung.de': ('Bundesregierung', 'Federal Government of Germany', 'de'),
    'bmi.bund.de': ('BMI', 'Federal Ministry of the Interior', 'de'),
    'bnd.bund.de': ('BND', 'Federal Intelligence Service', 'de'),
    'bundeswehr.de': ('Bundeswehr', 'German Armed Forces', 'de'),
    'auswaertiges-amt.de': ('Auswaertiges Amt', 'Federal Foreign Office', 'de'),
    'bundesfinanzministerium.de': ('BMF', 'Federal Ministry of Finance', 'de'),
    'bka.de': ('BKA', 'Federal Criminal Police Office', 'de'),
    'verfassungsschutz.de': ('BfV', 'Federal Office for the Protection of the Constitution', 'de'),
    'zoll.de': ('Zoll', 'German Customs', 'de'),
    'gouvernement.fr': ('Gouvernement', 'Government of France', 'fr'),
    'interieur.gouv.fr': ('Ministere de l Interieur', 'Ministry of the Interior', 'fr'),
    'defense.gouv.fr': ('Ministere des Armees', 'Ministry of the Armed Forces', 'fr'),
    'economie.gouv.fr': ('Ministere de l Economie', 'Ministry of Economy and Finance', 'fr'),
    'diplomatie.gouv.fr': ('Diplomatie', 'Ministry for Europe and Foreign Affairs', 'fr'),
    'dgse.gouv.fr': ('DGSE', 'General Directorate for External Security', 'fr'),
    'elysee.fr': ('Elysee', 'Presidency of the French Republic', 'fr'),
    'kremlin.ru': ('Kremlin', 'President of Russia', 'ru'),
    'government.ru': ('Government of Russia', 'Government of the Russian Federation', 'ru'),
    'mil.ru': ('Minoborony', 'Ministry of Defence of the Russian Federation', 'ru'),
    'fsb.ru': ('FSB', 'Federal Security Service', 'ru'),
    'svr.gov.ru': ('SVR', 'Foreign Intelligence Service', 'ru'),
    'mvd.ru': ('MVD', 'Ministry of Internal Affairs', 'ru'),
    'mchs.gov.ru': ('EMERCOM', 'Ministry of Emergency Situations', 'ru'),
    'minfin.gov.ru': ('Minfin', 'Ministry of Finance', 'ru'),
    'nalog.gov.ru': ('FNS', 'Federal Tax Service', 'ru'),
    'nalog.ru': ('FNS', 'Federal Tax Service', 'ru'),
    'cbr.ru': ('Bank of Russia', 'Central Bank of the Russian Federation', 'ru'),
    'rkn.gov.ru': ('Roskomnadzor', 'Federal Service for Supervision of Communications', 'ru'),
    'gosuslugi.ru': ('Gosuslugi', 'Public Services Portal', 'ru'),
    'mos.ru': ('Mos.ru', 'Moscow City Government', 'ru'),
    'gov.cn': ('Gov.cn', 'Central People Government of China', 'cn'),
    'mod.gov.cn': ('Ministry of National Defense', 'Ministry of National Defense of China', 'cn'),
    'mps.gov.cn': ('MPS', 'Ministry of Public Security', 'cn'),
    'mfa.gov.cn': ('MFA', 'Ministry of Foreign Affairs of China', 'cn'),
    'customs.gov.cn': ('China Customs', 'General Administration of Customs', 'cn'),
    'pbc.gov.cn': ('PBoC', 'People Bank of China', 'cn'),
    'stats.gov.cn': ('NBS', 'National Bureau of Statistics', 'cn'),
    'chinatax.gov.cn': ('STA', 'State Taxation Administration', 'cn'),
    'kantei.go.jp': ('Kantei', 'Prime Minister Office of Japan', 'jp'),
    'mod.go.jp': ('Ministry of Defense', 'Ministry of Defense of Japan', 'jp'),
    'mofa.go.jp': ('MOFA', 'Ministry of Foreign Affairs of Japan', 'jp'),
    'npa.go.jp': ('NPA', 'National Police Agency', 'jp'),
    'mof.go.jp': ('MOF', 'Ministry of Finance Japan', 'jp'),
    'jma.go.jp': ('JMA', 'Japan Meteorological Agency', 'jp'),
    'korea.kr': ('Korea.kr', 'Government of the Republic of Korea', 'kr'),
    'mnd.go.kr': ('MND', 'Ministry of National Defense', 'kr'),
    'police.go.kr': ('Korean National Police', 'Korean National Police Agency', 'kr'),
    'mofa.go.kr': ('MOFA', 'Ministry of Foreign Affairs', 'kr'),
    'nis.go.kr': ('NIS', 'National Intelligence Service', 'kr'),
    'nts.go.kr': ('NTS', 'National Tax Service', 'kr'),
    'india.gov.in': ('India.gov.in', 'National Portal of India', 'in'),
    'mod.gov.in': ('Ministry of Defence', 'Ministry of Defence of India', 'in'),
    'mea.gov.in': ('MEA', 'Ministry of External Affairs', 'in'),
    'mha.gov.in': ('MHA', 'Ministry of Home Affairs', 'in'),
    'isro.gov.in': ('ISRO', 'Indian Space Research Organisation', 'in'),
    'rbi.org.in': ('RBI', 'Reserve Bank of India', 'in'),
    'cbi.gov.in': ('CBI', 'Central Bureau of Investigation', 'in'),
    'nic.in': ('NIC', 'National Informatics Centre', 'in'),
    'gov.br': ('Gov.br', 'Government of Brazil', 'br'),
    'planalto.gov.br': ('Planalto', 'Presidency of Brazil', 'br'),
    'defesa.gov.br': ('Defesa', 'Ministry of Defence', 'br'),
    'pf.gov.br': ('Policia Federal', 'Federal Police of Brazil', 'br'),
    'abin.gov.br': ('ABIN', 'Brazilian Intelligence Agency', 'br'),
    'itamaraty.gov.br': ('Itamaraty', 'Ministry of Foreign Affairs', 'br'),
    'fazenda.gov.br': ('Fazenda', 'Ministry of Finance', 'br'),
    'president.gov.ua': ('President of Ukraine', 'Office of the President of Ukraine', 'ua'),
    'kmu.gov.ua': ('KMU', 'Cabinet of Ministers of Ukraine', 'ua'),
    'mod.gov.ua': ('Ministry of Defence', 'Ministry of Defence of Ukraine', 'ua'),
    'ssu.gov.ua': ('SSU', 'Security Service of Ukraine', 'ua'),
    'mvs.gov.ua': ('MVS', 'Ministry of Internal Affairs of Ukraine', 'ua'),
    'bank.gov.ua': ('NBU', 'National Bank of Ukraine', 'ua'),
    'diia.gov.ua': ('Diia', 'Diia Digital State Portal', 'ua'),
    'tax.gov.ua': ('STS', 'State Tax Service of Ukraine', 'ua'),
    'gov.il': ('Gov.il', 'Government of Israel', 'il'),
    'idf.il': ('IDF', 'Israel Defense Forces', 'il'),
    'mfa.gov.il': ('MFA', 'Ministry of Foreign Affairs of Israel', 'il'),
    'shabak.gov.il': ('Shin Bet', 'Israel Security Agency', 'il'),
    'police.gov.il': ('Israel Police', 'Israel Police', 'il'),
    'knesset.gov.il': ('Knesset', 'The Knesset', 'il'),
    'mod.gov.il': ('Ministry of Defense', 'Ministry of Defense of Israel', 'il'),
    'nato.int': ('NATO', 'North Atlantic Treaty Organization', 'int'),
    'europa.eu': ('European Union', 'European Union', 'int'),
    'europol.europa.eu': ('Europol', 'European Union Agency for Law Enforcement Cooperation', 'int'),
    'eurojust.europa.eu': ('Eurojust', 'European Union Agency for Criminal Justice Cooperation', 'int'),
    'interpol.int': ('INTERPOL', 'International Criminal Police Organization', 'int'),
    'un.org': ('United Nations', 'United Nations', 'int'),
    'iaea.org': ('IAEA', 'International Atomic Energy Agency', 'int'),
    'osce.org': ('OSCE', 'Organization for Security and Co-operation in Europe', 'int'),
    'worldbank.org': ('World Bank', 'World Bank Group', 'int'),
    'imf.org': ('IMF', 'International Monetary Fund', 'int'),
    'gov.pl': ('Gov.pl', 'Government of Poland', 'pl'),
    'mswia.gov.pl': ('MSWiA', 'Ministry of the Interior and Administration', 'pl'),
    'mon.gov.pl': ('MON', 'Ministry of National Defence', 'pl'),
    'abw.gov.pl': ('ABW', 'Internal Security Agency', 'pl'),
    'lamoncloa.gob.es': ('La Moncloa', 'Government of Spain', 'es'),
    'defensa.gob.es': ('Defensa', 'Ministry of Defence', 'es'),
    'interior.gob.es': ('Interior', 'Ministry of the Interior', 'es'),
    'exteriores.gob.es': ('Exteriores', 'Ministry of Foreign Affairs', 'es'),
    'governo.it': ('Governo', 'Government of Italy', 'it'),
    'difesa.it': ('Difesa', 'Ministry of Defence', 'it'),
    'interno.gov.it': ('Interno', 'Ministry of the Interior', 'it'),
    'esteri.it': ('Esteri', 'Ministry of Foreign Affairs', 'it'),
    'rijksoverheid.nl': ('Rijksoverheid', 'Government of the Netherlands', 'nl'),
    'defensie.nl': ('Defensie', 'Ministry of Defence', 'nl'),
    'aivd.nl': ('AIVD', 'General Intelligence and Security Service', 'nl'),
    'mivd.nl': ('MIVD', 'Military Intelligence and Security Service', 'nl'),
    'politie.nl': ('Politie', 'Netherlands Police', 'nl'),
    'turkiye.gov.tr': ('Turkiye.gov.tr', 'Government of Turkey', 'tr'),
    'msb.gov.tr': ('MSB', 'Ministry of National Defense', 'tr'),
    'mit.gov.tr': ('MIT', 'National Intelligence Organization', 'tr'),
    'egm.gov.tr': ('EGM', 'General Directorate of Security', 'tr'),
    'mfa.gov.tr': ('MFA', 'Ministry of Foreign Affairs', 'tr'),
    'gov.za': ('Gov.za', 'Government of South Africa', 'za'),
    'defence.gov.za': ('Defence', 'Department of Defence', 'za'),
    'saps.gov.za': ('SAPS', 'South African Police Service', 'za'),
    'dirco.gov.za': ('DIRCO', 'Department of International Relations', 'za'),
    'gov.sg': ('Gov.sg', 'Government of Singapore', 'sg'),
    'mindef.gov.sg': ('MINDEF', 'Ministry of Defence', 'sg'),
    'mha.gov.sg': ('MHA', 'Ministry of Home Affairs', 'sg'),
    'police.gov.sg': ('Singapore Police', 'Singapore Police Force', 'sg'),
    'admin.ch': ('Admin.ch', 'Swiss Government', 'ch'),
    'vbs.admin.ch': ('VBS', 'Federal Department of Defence', 'ch'),
    'fedpol.admin.ch': ('Fedpol', 'Federal Office of Police', 'ch'),
    'ndb.admin.ch': ('NDB', 'Federal Intelligence Service', 'ch'),
    'eda.admin.ch': ('EDA', 'Federal Department of Foreign Affairs', 'ch'),
    'regeringen.se': ('Regeringen', 'Government of Sweden', 'se'),
    'forsvarsmakten.se': ('Forsvarsmakten', 'Swedish Armed Forces', 'se'),
    'polisen.se': ('Polisen', 'Swedish Police Authority', 'se'),
    'sakerhetspolisen.se': ('SAPO', 'Swedish Security Service', 'se'),
    'regjeringen.no': ('Regjeringen', 'Government of Norway', 'no'),
    'forsvaret.no': ('Forsvaret', 'Norwegian Armed Forces', 'no'),
    'politiet.no': ('Politiet', 'Norwegian Police', 'no'),
    'pst.no': ('PST', 'Norwegian Police Security Service', 'no'),
    'valtioneuvosto.fi': ('Valtioneuvosto', 'Government of Finland', 'fi'),
    'puolustusvoimat.fi': ('Puolustusvoimat', 'Finnish Defence Forces', 'fi'),
    'poliisi.fi': ('Poliisi', 'Finnish Police', 'fi'),
    'supo.fi': ('SUPO', 'Finnish Security and Intelligence Service', 'fi'),
    'gv.at': ('GV.at', 'Austrian Government', 'at'),
    'bmlv.gv.at': ('BMLV', 'Federal Ministry of Defence', 'at'),
    'bmi.gv.at': ('BMI', 'Federal Ministry of the Interior', 'at'),
    'bundeskanzleramt.gv.at': ('BKA', 'Federal Chancellery', 'at'),
    'gob.mx': ('Gob.mx', 'Government of Mexico', 'mx'),
    'sedena.gob.mx': ('SEDENA', 'Secretariat of National Defense', 'mx'),
    'sre.gob.mx': ('SRE', 'Secretariat of Foreign Affairs', 'mx'),
    'argentina.gob.ar': ('Argentina.gob.ar', 'Government of Argentina', 'ar'),
    'mindef.gob.ar': ('Mindef', 'Ministry of Defence', 'ar'),
    'belgium.be': ('Belgium.be', 'Government of Belgium', 'be'),
    'mil.be': ('Defensie', 'Belgian Armed Forces', 'be'),
    'police.be': ('Police.be', 'Belgian Federal Police', 'be'),
    'cse-cst.gc.ca': ('CSE', 'Communications Security Establishment', 'ca'),
    'justice.gc.ca': ('Justice Canada', 'Department of Justice', 'ca'),
    'cic.gc.ca': ('IRCC', 'Immigration, Refugees and Citizenship Canada', 'ca'),
    'parl.ca': ('Parliament of Canada', 'Parliament of Canada', 'ca'),
    'pco-bcp.gc.ca': ('PCO', 'Privy Council Office', 'ca'),
    'phac-aspc.gc.ca': ('PHAC', 'Public Health Agency of Canada', 'ca'),
    'pmc.gov.au': ('PM&C', 'Department of the Prime Minister and Cabinet', 'au'),
    'aph.gov.au': ('Australian Parliament', 'Parliament of Australia', 'au'),
    'ato.gov.au': ('ATO', 'Australian Taxation Office', 'au'),
    'abf.gov.au': ('ABF', 'Australian Border Force', 'au'),
    'austrac.gov.au': ('AUSTRAC', 'Australian Transaction Reports and Analysis Centre', 'au'),
    'sejm.gov.pl': ('Sejm', 'Sejm of the Republic of Poland', 'pl'),
    'senat.gov.pl': ('Senat', 'Senate of the Republic of Poland', 'pl'),
    'prezydent.pl': ('Prezydent', 'President of the Republic of Poland', 'pl'),
    'skw.gov.pl': ('SKW', 'Military Counterintelligence Service', 'pl'),
    'policja.pl': ('Policja', 'Polish National Police', 'pl'),
    'podatki.gov.pl': ('KAS', 'National Revenue Administration', 'pl'),
    'policia.es': ('Policia Nacional', 'Spanish National Police', 'es'),
    'guardiacivil.es': ('Guardia Civil', 'Spanish Civil Guard', 'es'),
    'congreso.es': ('Congreso', 'Congress of Deputies', 'es'),
    'senado.es': ('Senado', 'Senate of Spain', 'es'),
    'hacienda.gob.es': ('Hacienda', 'Ministry of Finance', 'es'),
    'cni.es': ('CNI', 'National Intelligence Centre', 'es'),
    'poliziadistato.it': ('Polizia di Stato', 'Italian State Police', 'it'),
    'carabinieri.it': ('Carabinieri', 'Italian Carabinieri', 'it'),
    'guardiadifinanza.it': ('Guardia di Finanza', 'Italian Financial Guard', 'it'),
    'senato.it': ('Senato', 'Senate of the Republic of Italy', 'it'),
    'camera.it': ('Camera', 'Chamber of Deputies', 'it'),
    'quirinale.it': ('Quirinale', 'Presidency of the Italian Republic', 'it'),
    'tweedekamer.nl': ('Tweede Kamer', 'House of Representatives', 'nl'),
    'eerstekamer.nl': ('Eerste Kamer', 'Senate of the Netherlands', 'nl'),
    'belastingdienst.nl': ('Belastingdienst', 'Dutch Tax and Customs Administration', 'nl'),
    'om.nl': ('OM', 'Public Prosecution Service', 'nl'),
    'nctv.nl': ('NCTV', 'National Coordinator for Counterterrorism', 'nl'),
    'koninklijkhuis.nl': ('Koninklijk Huis', 'Dutch Royal House', 'nl'),
    'tccb.gov.tr': ('TCCB', 'Presidency of Turkey', 'tr'),
    'tbmm.gov.tr': ('TBMM', 'Grand National Assembly of Turkey', 'tr'),
    'jandarma.gov.tr': ('Jandarma', 'Turkish Gendarmerie', 'tr'),
    'sahilguvenlik.gov.tr': ('Sahil Guvenlik', 'Turkish Coast Guard', 'tr'),
    'gib.gov.tr': ('GIB', 'Revenue Administration of Turkey', 'tr'),
    'maliye.gov.tr': ('Maliye', 'Ministry of Treasury and Finance', 'tr'),
    'presidency.gov.za': ('Presidency', 'Presidency of South Africa', 'za'),
    'parliament.gov.za': ('Parliament', 'Parliament of South Africa', 'za'),
    'ssa.gov.za': ('SSA', 'State Security Agency', 'za'),
    'npa.gov.za': ('NPA', 'National Prosecuting Authority', 'za'),
    'treasury.gov.za': ('Treasury', 'National Treasury of South Africa', 'za'),
    'sars.gov.za': ('SARS', 'South African Revenue Service', 'za'),
    'mfa.gov.sg': ('MFA', 'Ministry of Foreign Affairs of Singapore', 'sg'),
    'mof.gov.sg': ('MOF', 'Ministry of Finance of Singapore', 'sg'),
    'mom.gov.sg': ('MOM', 'Ministry of Manpower', 'sg'),
    'ica.gov.sg': ('ICA', 'Immigration and Checkpoints Authority', 'sg'),
    'istana.gov.sg': ('Istana', 'The Istana', 'sg'),
    'mci.gov.sg': ('MCI', 'Ministry of Communications and Information', 'sg'),
    'parlament.ch': ('Parlament', 'Federal Assembly of Switzerland', 'ch'),
    'armee.ch': ('Schweizer Armee', 'Swiss Armed Forces', 'ch'),
    'estv.admin.ch': ('ESTV', 'Federal Tax Administration', 'ch'),
    'bj.admin.ch': ('BJ', 'Federal Office of Justice', 'ch'),
    'ezv.admin.ch': ('EZV', 'Federal Customs Administration', 'ch'),
    'riksdagen.se': ('Riksdag', 'Swedish Parliament', 'se'),
    'must.se': ('MUST', 'Military Intelligence and Security Service', 'se'),
    'skatteverket.se': ('Skatteverket', 'Swedish Tax Agency', 'se'),
    'tullverket.se': ('Tullverket', 'Swedish Customs', 'se'),
    'kungahuset.se': ('Kungahuset', 'Swedish Royal Court', 'se'),
    'stortinget.no': ('Stortinget', 'Parliament of Norway', 'no'),
    'nsm.no': ('NSM', 'National Security Authority', 'no'),
    'skatteetaten.no': ('Skatteetaten', 'Norwegian Tax Administration', 'no'),
    'toll.no': ('Tolletaten', 'Norwegian Customs', 'no'),
    'kongehuset.no': ('Kongehuset', 'Norwegian Royal House', 'no'),
    'eduskunta.fi': ('Eduskunta', 'Parliament of Finland', 'fi'),
    'presidentti.fi': ('Presidentti', 'President of Finland', 'fi'),
    'vero.fi': ('Vero', 'Finnish Tax Administration', 'fi'),
    'tulli.fi': ('Tulli', 'Finnish Customs', 'fi'),
    'raja.fi': ('Raja', 'Finnish Border Guard', 'fi'),
    'um.fi': ('UM', 'Ministry for Foreign Affairs of Finland', 'fi'),
    'parlament.gv.at': ('Parlament', 'Austrian Parliament', 'at'),
    'bmeia.gv.at': ('BMEIA', 'Federal Ministry for European and International Affairs', 'at'),
    'bmf.gv.at': ('BMF', 'Federal Ministry of Finance', 'at'),
    'justiz.gv.at': ('Justiz', 'Federal Ministry of Justice', 'at'),
    'polizei.gv.at': ('Polizei', 'Austrian Federal Police', 'at'),
    'dsn.gv.at': ('DSN', 'Directorate of State Security and Intelligence', 'at'),
    'premier.be': ('Premier', 'Prime Minister of Belgium', 'be'),
    'senate.be': ('Senaat', 'Belgian Senate', 'be'),
    'dekamer.be': ('De Kamer', 'Belgian Chamber of Representatives', 'be'),
    'vsse.be': ('VSSE', 'State Security Service of Belgium', 'be'),
    'finance.belgium.be': ('FOD Financien', 'Federal Public Service Finance', 'be'),
    'justitie.belgium.be': ('FOD Justitie', 'Federal Public Service Justice', 'be'),
    'presidencia.gob.mx': ('Presidencia', 'Presidency of Mexico', 'mx'),
    'senado.gob.mx': ('Senado', 'Senate of Mexico', 'mx'),
    'diputados.gob.mx': ('Diputados', 'Chamber of Deputies of Mexico', 'mx'),
    'fgr.gob.mx': ('FGR', 'Federal Attorney General', 'mx'),
    'sat.gob.mx': ('SAT', 'Tax Administration Service', 'mx'),
    'cisen.gob.mx': ('CNI', 'National Intelligence Centre of Mexico', 'mx'),
    'casarosada.gob.ar': ('Casa Rosada', 'Presidency of Argentina', 'ar'),
    'cancilleria.gob.ar': ('Cancilleria', 'Ministry of Foreign Affairs of Argentina', 'ar'),
    'afip.gob.ar': ('AFIP', 'Federal Administration of Public Revenue', 'ar'),
    'senado.gob.ar': ('Senado', 'Senate of Argentina', 'ar'),
    'minseg.gob.ar': ('Minseg', 'Ministry of Security of Argentina', 'ar'),
    'gov.ie': ('Gov.ie', 'Government of Ireland', 'ie'),
    'defence.ie': ('Defence Forces', 'Irish Defence Forces', 'ie'),
    'dfa.ie': ('DFA', 'Department of Foreign Affairs of Ireland', 'ie'),
    'garda.ie': ('An Garda Siochana', 'National Police Service of Ireland', 'ie'),
    'military.ie': ('Military.ie', 'Defence Forces of Ireland', 'ie'),
    'revenue.ie': ('Revenue', 'Irish Revenue Commissioners', 'ie'),
    'ncsc.gov.ie': ('NCSC', 'National Cyber Security Centre', 'ie'),
    'justice.ie': ('Justice', 'Department of Justice of Ireland', 'ie'),
    'oireachtas.ie': ('Oireachtas', 'Houses of the Oireachtas', 'ie'),
    'gov.gr': ('Gov.gr', 'Government of Greece', 'gr'),
    'mindef.gov.gr': ('Mindef', 'Ministry of National Defence', 'gr'),
    'mfa.gr': ('MFA', 'Ministry of Foreign Affairs of Greece', 'gr'),
    'astynomia.gr': ('Hellenic Police', 'Hellenic Police', 'gr'),
    'aade.gr': ('AADE', 'Independent Authority for Public Revenue', 'gr'),
    'minfin.gov.gr': ('Minfin', 'Ministry of Finance of Greece', 'gr'),
    'hellenicparliament.gr': ('Hellenic Parliament', 'Hellenic Parliament', 'gr'),
    'portugal.gov.pt': ('Portugal.gov.pt', 'Government of Portugal', 'pt'),
    'defesa.gov.pt': ('Defesa', 'Ministry of National Defence of Portugal', 'pt'),
    'psp.pt': ('PSP', 'Public Security Police', 'pt'),
    'gnr.pt': ('GNR', 'National Republican Guard', 'pt'),
    'sef.pt': ('SEF', 'Foreigners and Borders Service', 'pt'),
    'portaldasfinancas.gov.pt': ('Financas', 'Portuguese Tax and Customs Authority', 'pt'),
    'parlamento.pt': ('Parlamento', 'Assembly of the Republic', 'pt'),
    'presidencia.pt': ('Presidencia', 'Presidency of the Portuguese Republic', 'pt'),
    'gov.cz': ('Gov.cz', 'Government of the Czech Republic', 'cz'),
    'army.cz': ('Armada CR', 'Army of the Czech Republic', 'cz'),
    'mzv.gov.cz': ('MZV', 'Ministry of Foreign Affairs of Czechia', 'cz'),
    'mv.gov.cz': ('MV', 'Ministry of the Interior of Czechia', 'cz'),
    'policie.cz': ('Policie CR', 'Police of the Czech Republic', 'cz'),
    'nukib.gov.cz': ('NUKIB', 'National Cyber and Information Security Agency', 'cz'),
    'bis.cz': ('BIS', 'Security Information Service', 'cz'),
    'psp.cz': ('PSP CR', 'Chamber of Deputies of Czechia', 'cz'),
    'hrad.cz': ('Hrad', 'Prague Castle and President of Czechia', 'cz'),
    'gov.ro': ('Gov.ro', 'Government of Romania', 'ro'),
    'mapn.ro': ('MAPN', 'Ministry of National Defence of Romania', 'ro'),
    'mai.gov.ro': ('MAI', 'Ministry of Internal Affairs of Romania', 'ro'),
    'mae.ro': ('MAE', 'Ministry of Foreign Affairs of Romania', 'ro'),
    'politiaromana.ro': ('Politia Romana', 'Romanian Police', 'ro'),
    'sri.ro': ('SRI', 'Romanian Intelligence Service', 'ro'),
    'sie.ro': ('SIE', 'Foreign Intelligence Service of Romania', 'ro'),
    'mfinante.gov.ro': ('MFinante', 'Ministry of Finance of Romania', 'ro'),
    'regeringen.dk': ('Regeringen', 'Government of Denmark', 'dk'),
    'borger.dk': ('Borger.dk', 'Citizen Portal of Denmark', 'dk'),
    'forsvaret.dk': ('Forsvaret', 'Danish Defence', 'dk'),
    'fm.dk': ('FM', 'Danish Ministry of Defence', 'dk'),
    'politi.dk': ('Politi', 'Danish National Police', 'dk'),
    'pet.dk': ('PET', 'Danish Security and Intelligence Service', 'dk'),
    'fe-ddis.dk': ('FE', 'Danish Defence Intelligence Service', 'dk'),
    'um.dk': ('UM', 'Ministry of Foreign Affairs of Denmark', 'dk'),
    'gov.hu': ('Gov.hu', 'Government of Hungary', 'default'),
    'kormany.hu': ('Kormany', 'Hungarian Government', 'default'),
    'honvedelem.hu': ('Honvedelem', 'Ministry of Defence of Hungary', 'default'),
    'police.hu': ('Rendorseg', 'Hungarian National Police', 'default'),
    'miniszterelnok.hu': ('Miniszterelnok', 'Prime Minister of Hungary', 'default'),
    'nav.gov.hu': ('NAV', 'National Tax and Customs Administration', 'default'),
    'parlament.hu': ('Orszaggyules', 'National Assembly of Hungary', 'default'),
    'gov.bg': ('Gov.bg', 'Government of Bulgaria', 'default'),
    'mod.bg': ('Mod.bg', 'Ministry of Defence of Bulgaria', 'default'),
    'mvr.bg': ('MVR', 'Ministry of Interior of Bulgaria', 'default'),
    'mfa.bg': ('MFA', 'Ministry of Foreign Affairs of Bulgaria', 'default'),
    'dans.bg': ('DANS', 'State Agency for National Security', 'default'),
    'parliament.bg': ('Parliament', 'National Assembly of Bulgaria', 'default'),
    'srbija.gov.rs': ('Srbija.gov.rs', 'Government of Serbia', 'default'),
    'mod.gov.rs': ('Mod', 'Ministry of Defence of Serbia', 'default'),
    'mup.gov.rs': ('MUP', 'Ministry of Internal Affairs of Serbia', 'default'),
    'mfa.gov.rs': ('MFA', 'Ministry of Foreign Affairs of Serbia', 'default'),
    'bia.gov.rs': ('BIA', 'Security Information Agency', 'default'),
    'parlament.gov.rs': ('Parlament', 'National Assembly of Serbia', 'default'),
    'gov.hr': ('Gov.hr', 'Government of Croatia', 'default'),
    'morh.hr': ('MORH', 'Ministry of Defence of Croatia', 'default'),
    'mup.hr': ('MUP', 'Ministry of the Interior of Croatia', 'default'),
    'mvep.hr': ('MVEP', 'Ministry of Foreign Affairs of Croatia', 'default'),
    'soa.hr': ('SOA', 'Security and Intelligence Agency', 'default'),
    'policija.hr': ('Policija', 'Croatian Police', 'default'),
    'sabor.hr': ('Sabor', 'Croatian Parliament', 'default'),
    'gov.si': ('Gov.si', 'Government of Slovenia', 'default'),
    'mo.gov.si': ('MO', 'Ministry of Defence of Slovenia', 'default'),
    'mzz.gov.si': ('MZZ', 'Ministry of Foreign Affairs of Slovenia', 'default'),
    'mnz.gov.si': ('MNZ', 'Ministry of the Interior of Slovenia', 'default'),
    'policija.si': ('Policija', 'Slovenian Police', 'default'),
    'predsednik.si': ('Predsednik', 'President of Slovenia', 'default'),
    'gov.sk': ('Gov.sk', 'Government of Slovakia', 'default'),
    'mosr.sk': ('MOSR', 'Ministry of Defence of Slovakia', 'default'),
    'minv.sk': ('Minv', 'Ministry of Interior of Slovakia', 'default'),
    'mzv.sk': ('MZV', 'Ministry of Foreign Affairs of Slovakia', 'default'),
    'nrsr.sk': ('NRSR', 'National Council of Slovakia', 'default'),
    'prezident.sk': ('Prezident', 'President of Slovakia', 'default'),
    'valitsus.ee': ('Valitsus', 'Government of Estonia', 'default'),
    'kaitseministeerium.ee': ('Kaitseministeerium', 'Ministry of Defence of Estonia', 'default'),
    'siseministeerium.ee': ('Siseministeerium', 'Ministry of the Interior of Estonia', 'default'),
    'vm.ee': ('VM', 'Ministry of Foreign Affairs of Estonia', 'default'),
    'politsei.ee': ('Politsei', 'Estonian Police and Border Guard', 'default'),
    'kapo.ee': ('KAPO', 'Internal Security Service', 'default'),
    'riigikogu.ee': ('Riigikogu', 'Parliament of Estonia', 'default'),
    'president.ee': ('President', 'President of Estonia', 'default'),
    'gov.lv': ('Gov.lv', 'Government of Latvia', 'default'),
    'mod.gov.lv': ('MOD', 'Ministry of Defence of Latvia', 'default'),
    'iem.gov.lv': ('IEM', 'Ministry of the Interior of Latvia', 'default'),
    'mfa.gov.lv': ('MFA', 'Ministry of Foreign Affairs of Latvia', 'default'),
    'vp.gov.lv': ('VP', 'State Police of Latvia', 'default'),
    'saeima.lv': ('Saeima', 'Parliament of Latvia', 'default'),
    'lrv.lt': ('LRV', 'Government of Lithuania', 'default'),
    'kam.lt': ('KAM', 'Ministry of National Defence of Lithuania', 'default'),
    'vrm.lt': ('VRM', 'Ministry of the Interior of Lithuania', 'default'),
    'urm.lt': ('URM', 'Ministry of Foreign Affairs of Lithuania', 'default'),
    'policija.lt': ('Policija', 'Lithuanian Police', 'default'),
    'vsd.lt': ('VSD', 'State Security Department', 'default'),
    'lrs.lt': ('Seimas', 'Seimas of Lithuania', 'default'),
    'gov.md': ('Gov.md', 'Government of Moldova', 'default'),
    'armata.md': ('Armata', 'National Army of Moldova', 'default'),
    'mai.gov.md': ('MAI', 'Ministry of Internal Affairs of Moldova', 'default'),
    'mfa.gov.md': ('MFA', 'Ministry of Foreign Affairs of Moldova', 'default'),
    'sis.md': ('SIS', 'Information and Security Service', 'default'),
    'border.gov.md': ('Border Police', 'Border Police of Moldova', 'default'),
    'parlament.md': ('Parlament', 'Parliament of Moldova', 'default'),
    'gov.ge': ('Gov.ge', 'Government of Georgia', 'default'),
    'mod.gov.ge': ('MOD', 'Ministry of Defence of Georgia', 'default'),
    'mfa.gov.ge': ('MFA', 'Ministry of Foreign Affairs of Georgia', 'default'),
    'mia.gov.ge': ('MIA', 'Ministry of Internal Affairs of Georgia', 'default'),
    'police.ge': ('Police', 'Georgian National Police', 'default'),
    'ssg.gov.ge': ('SSG', 'State Security Service of Georgia', 'default'),
    'parliament.ge': ('Parliament', 'Parliament of Georgia', 'default'),
    'gov.am': ('Gov.am', 'Government of Armenia', 'default'),
    'mil.am': ('Mil.am', 'Ministry of Defence of Armenia', 'default'),
    'mfa.am': ('MFA', 'Ministry of Foreign Affairs of Armenia', 'default'),
    'police.am': ('Police', 'Police of Armenia', 'default'),
    'nss.am': ('NSS', 'National Security Service', 'default'),
    'parliament.am': ('Parliament', 'National Assembly of Armenia', 'default'),
    'gov.az': ('Gov.az', 'Government of Azerbaijan', 'default'),
    'mod.gov.az': ('MOD', 'Ministry of Defence of Azerbaijan', 'default'),
    'mfa.gov.az': ('MFA', 'Ministry of Foreign Affairs of Azerbaijan', 'default'),
    'mia.gov.az': ('MIA', 'Ministry of Internal Affairs of Azerbaijan', 'default'),
    'police.gov.az': ('Police', 'Police of Azerbaijan', 'default'),
    'migration.gov.az': ('Migration', 'State Migration Service', 'default'),
    'meclis.gov.az': ('Meclis', 'National Assembly of Azerbaijan', 'default'),
    'gov.kz': ('Gov.kz', 'Government of Kazakhstan', 'default'),
    'mod.gov.kz': ('MOD', 'Ministry of Defence of Kazakhstan', 'default'),
    'mfa.gov.kz': ('MFA', 'Ministry of Foreign Affairs of Kazakhstan', 'default'),
    'mvd.gov.kz': ('MVD', 'Ministry of Internal Affairs of Kazakhstan', 'default'),
    'knb.gov.kz': ('KNB', 'National Security Committee', 'default'),
    'akorda.kz': ('Akorda', 'President of Kazakhstan', 'default'),
    'egov.kz': ('eGov.kz', 'Electronic Government of Kazakhstan', 'default'),
    'gov.uz': ('Gov.uz', 'Government of Uzbekistan', 'default'),
    'mfa.uz': ('MFA', 'Ministry of Foreign Affairs of Uzbekistan', 'default'),
    'iiv.uz': ('IIV', 'Ministry of Internal Affairs of Uzbekistan', 'default'),
    'president.uz': ('President', 'President of Uzbekistan', 'default'),
    'sgb.uz': ('SGB', 'State Security Service of Uzbekistan', 'default'),
    'gov.kg': ('Gov.kg', 'Government of Kyrgyzstan', 'default'),
    'mod.gov.kg': ('MOD', 'Ministry of Defence of Kyrgyzstan', 'default'),
    'mfa.gov.kg': ('MFA', 'Ministry of Foreign Affairs of Kyrgyzstan', 'default'),
    'mvd.gov.kg': ('MVD', 'Ministry of Internal Affairs of Kyrgyzstan', 'default'),
    'gknb.gov.kg': ('GKNB', 'State Committee for National Security', 'default'),
    'president.kg': ('President', 'President of Kyrgyzstan', 'default'),
    'president.tj': ('President', 'President of Tajikistan', 'default'),
    'mfa.tj': ('MFA', 'Ministry of Foreign Affairs of Tajikistan', 'default'),
    'turkmenistan.gov.tm': ('Turkmenistan.gov.tm', 'Government of Turkmenistan', 'default'),
    'mfa.gov.tm': ('MFA', 'Ministry of Foreign Affairs of Turkmenistan', 'default'),
    'gov.mn': ('Gov.mn', 'Government of Mongolia', 'default'),
    'mod.gov.mn': ('MOD', 'Ministry of Defence of Mongolia', 'default'),
    'mfa.gov.mn': ('MFA', 'Ministry of Foreign Affairs of Mongolia', 'default'),
    'police.gov.mn': ('Police', 'Mongolian National Police', 'default'),
    'gia.gov.mn': ('GIA', 'General Intelligence Agency', 'default'),
    'president.mn': ('President', 'President of Mongolia', 'default'),
    'bmvg.de': ('BMVg', 'Federal Ministry of Defence', 'de'),
    'bpol.de': ('BPOL', 'Federal Police of Germany', 'de'),
    'bamf.de': ('BAMF', 'Federal Office for Migration and Refugees', 'de'),
    'bundestag.de': ('Bundestag', 'German Bundestag', 'de'),
    'bundesrat.de': ('Bundesrat', 'German Federal Council', 'de'),
    'bundesverfassungsgericht.de': ('BVerfG', 'Federal Constitutional Court', 'de'),
    'assemblee-nationale.fr': ('Assemblee nationale', 'French National Assembly', 'fr'),
    'senat.fr': ('Senat', 'French Senate', 'fr'),
    'gendarmerie.interieur.gouv.fr': ('Gendarmerie', 'French National Gendarmerie', 'fr'),
    'cnil.fr': ('CNIL', 'French Data Protection Authority', 'fr'),
    'conseil-etat.fr': ('Conseil d Etat', 'French Council of State', 'fr'),
    'douane.gouv.fr': ('Douane', 'French Customs', 'fr'),
    'fsin.gov.ru': ('FSIN', 'Federal Penitentiary Service', 'ru'),
    'fssp.gov.ru': ('FSSP', 'Federal Bailiff Service', 'ru'),
    'fso.gov.ru': ('FSO', 'Federal Protective Service', 'ru'),
    'roscosmos.ru': ('Roscosmos', 'State Space Corporation Roscosmos', 'ru'),
    'rosgvardia.ru': ('Rosgvardiya', 'National Guard of Russia', 'ru'),
    'mof.gov.cn': ('MOF', 'Ministry of Finance of China', 'cn'),
    'most.gov.cn': ('MOST', 'Ministry of Science and Technology', 'cn'),
    'nhc.gov.cn': ('NHC', 'National Health Commission', 'cn'),
    'moe.gov.cn': ('MOE', 'Ministry of Education of China', 'cn'),
    'cac.gov.cn': ('CAC', 'Cyberspace Administration of China', 'cn'),
    'mot.gov.cn': ('MOT', 'Ministry of Transport of China', 'cn'),
    'mhlw.go.jp': ('MHLW', 'Ministry of Health, Labour and Welfare', 'jp'),
    'meti.go.jp': ('METI', 'Ministry of Economy, Trade and Industry', 'jp'),
    'mext.go.jp': ('MEXT', 'Ministry of Education, Culture, Sports, Science and Technology', 'jp'),
    'mlit.go.jp': ('MLIT', 'Ministry of Land, Infrastructure, Transport and Tourism', 'jp'),
    'molit.go.kr': ('MOLIT', 'Ministry of Land, Infrastructure and Transport', 'kr'),
    'motie.go.kr': ('MOTIE', 'Ministry of Trade, Industry and Energy', 'kr'),
    'moef.go.kr': ('MOEF', 'Ministry of Economy and Finance', 'kr'),
    'mohw.go.kr': ('MOHW', 'Ministry of Health and Welfare', 'kr'),
    'drdo.gov.in': ('DRDO', 'Defence Research and Development Organisation', 'in'),
    'meity.gov.in': ('MeitY', 'Ministry of Electronics and Information Technology', 'in'),
    'pib.gov.in': ('PIB', 'Press Information Bureau', 'in'),
    'indianarmy.nic.in': ('Indian Army', 'Indian Army', 'in'),
    'indiannavy.nic.in': ('Indian Navy', 'Indian Navy', 'in'),
    'sansad.in': ('Sansad', 'Parliament of India', 'in'),
    'camara.leg.br': ('Camara', 'Chamber of Deputies of Brazil', 'br'),
    'senado.leg.br': ('Senado', 'Federal Senate of Brazil', 'br'),
    'stf.jus.br': ('STF', 'Supreme Federal Court', 'br'),
    'eb.mil.br': ('Exercito', 'Brazilian Army', 'br'),
    'marinha.mil.br': ('Marinha', 'Brazilian Navy', 'br'),
    'fab.mil.br': ('FAB', 'Brazilian Air Force', 'br'),
    'gur.gov.ua': ('GUR', 'Defence Intelligence of Ukraine', 'ua'),
    'police.gov.ua': ('Police', 'National Police of Ukraine', 'ua'),
    'rada.gov.ua': ('Verkhovna Rada', 'Verkhovna Rada of Ukraine', 'ua'),
    'mof.gov.ua': ('MOF', 'Ministry of Finance of Ukraine', 'ua'),
    'dsns.gov.ua': ('DSNS', 'State Emergency Service of Ukraine', 'ua'),
    'court.gov.ua': ('Court.gov.ua', 'Judiciary of Ukraine', 'ua'),
    'mossad.gov.il': ('Mossad', 'Institute for Intelligence and Special Operations', 'il'),
    'bankisrael.gov.il': ('Bank of Israel', 'Bank of Israel', 'il'),
    'taxes.gov.il': ('Tax Authority', 'Israel Tax Authority', 'il'),
    'cbs.gov.il': ('CBS', 'Central Bureau of Statistics of Israel', 'il'),
    'coe.int': ('Council of Europe', 'Council of Europe', 'int'),
    'wipo.int': ('WIPO', 'World Intellectual Property Organization', 'int'),
    'icao.int': ('ICAO', 'International Civil Aviation Organization', 'int'),
    'opcw.org': ('OPCW', 'Organisation for the Prohibition of Chemical Weapons', 'int'),
    'icj-cij.org': ('ICJ', 'International Court of Justice', 'int'),
    'frontex.europa.eu': ('Frontex', 'European Border and Coast Guard Agency', 'int'),
    'ecb.europa.eu': ('ECB', 'European Central Bank', 'int'),
    'eeas.europa.eu': ('EEAS', 'European External Action Service', 'int'),
    'enisa.europa.eu': ('ENISA', 'European Union Agency for Cybersecurity', 'int'),
    'ema.europa.eu': ('EMA', 'European Medicines Agency', 'int'),
    'who.int': ('WHO', 'World Health Organization', 'int'),
    'wto.org': ('WTO', 'World Trade Organization', 'int'),
    'indonesia.go.id': ('Indonesia.go.id', 'Government of Indonesia', 'id'),
    'kemhan.go.id': ('Kemhan', 'Ministry of Defence of Indonesia', 'id'),
    'kemlu.go.id': ('Kemlu', 'Ministry of Foreign Affairs of Indonesia', 'id'),
    'kemdagri.go.id': ('Kemendagri', 'Ministry of Home Affairs', 'id'),
    'polri.go.id': ('Polri', 'Indonesian National Police', 'id'),
    'bin.go.id': ('BIN', 'State Intelligence Agency', 'id'),
    'bssn.go.id': ('BSSN', 'National Cyber and Crypto Agency', 'id'),
    'kemenkeu.go.id': ('Kemenkeu', 'Ministry of Finance of Indonesia', 'id'),
    'malaysia.gov.my': ('Malaysia.gov.my', 'Government of Malaysia', 'default'),
    'mod.gov.my': ('MOD', 'Ministry of Defence of Malaysia', 'default'),
    'kln.gov.my': ('KLN', 'Ministry of Foreign Affairs of Malaysia', 'default'),
    'kdn.gov.my': ('KDN', 'Ministry of Home Affairs of Malaysia', 'default'),
    'rmp.gov.my': ('PDRM', 'Royal Malaysia Police', 'default'),
    'mof.gov.my': ('MOF', 'Ministry of Finance of Malaysia', 'default'),
    'parlimen.gov.my': ('Parlimen', 'Parliament of Malaysia', 'default'),
    'thaigov.go.th': ('Thaigov.go.th', 'Government of Thailand', 'default'),
    'mod.go.th': ('MOD', 'Ministry of Defence of Thailand', 'default'),
    'mfa.go.th': ('MFA', 'Ministry of Foreign Affairs of Thailand', 'default'),
    'moi.go.th': ('MOI', 'Ministry of Interior of Thailand', 'default'),
    'royalthaipolice.go.th': ('Royal Thai Police', 'Royal Thai Police', 'default'),
    'gov.ph': ('Gov.ph', 'Official Gazette of the Philippines', 'default'),
    'dnd.gov.ph': ('DND', 'Department of National Defense', 'default'),
    'dfa.gov.ph': ('DFA', 'Department of Foreign Affairs', 'default'),
    'dilg.gov.ph': ('DILG', 'Department of the Interior and Local Government', 'default'),
    'pnp.gov.ph': ('PNP', 'Philippine National Police', 'default'),
    'nbi.gov.ph': ('NBI', 'National Bureau of Investigation', 'default'),
    'president.gov.ph': ('President', 'President of the Philippines', 'default'),
    'senate.gov.ph': ('Senate', 'Senate of the Philippines', 'default'),
    'chinhphu.vn': ('Chinhphu.vn', 'Government of Vietnam', 'vn'),
    'mod.gov.vn': ('MOD', 'Ministry of Defence of Vietnam', 'vn'),
    'mofa.gov.vn': ('MOFA', 'Ministry of Foreign Affairs of Vietnam', 'vn'),
    'mps.gov.vn': ('MPS', 'Ministry of Public Security of Vietnam', 'vn'),
    'mof.gov.vn': ('MOF', 'Ministry of Finance of Vietnam', 'vn'),
    'sbv.gov.vn': ('SBV', 'State Bank of Vietnam', 'vn'),
    'quochoi.vn': ('Quoc hoi', 'National Assembly of Vietnam', 'vn'),
    'govt.nz': ('Govt.nz', 'Government of New Zealand', 'nz'),
    'defence.govt.nz': ('Defence', 'New Zealand Defence Force', 'nz'),
    'mfat.govt.nz': ('MFAT', 'Ministry of Foreign Affairs and Trade', 'nz'),
    'police.govt.nz': ('Police', 'New Zealand Police', 'nz'),
    'gcsb.govt.nz': ('GCSB', 'Government Communications Security Bureau', 'nz'),
    'nzsis.govt.nz': ('NZSIS', 'New Zealand Security Intelligence Service', 'nz'),
    'ird.govt.nz': ('IRD', 'Inland Revenue Department', 'nz'),
    'parliament.nz': ('Parliament', 'New Zealand Parliament', 'nz'),
    'pakistan.gov.pk': ('Pakistan.gov.pk', 'Government of Pakistan', 'pk'),
    'mod.gov.pk': ('MOD', 'Ministry of Defence of Pakistan', 'pk'),
    'mofa.gov.pk': ('MOFA', 'Ministry of Foreign Affairs of Pakistan', 'pk'),
    'interior.gov.pk': ('Interior', 'Ministry of Interior of Pakistan', 'pk'),
    'police.gov.pk': ('Police', 'Pakistan Police', 'pk'),
    'senate.gov.pk': ('Senate', 'Senate of Pakistan', 'pk'),
    'na.gov.pk': ('National Assembly', 'National Assembly of Pakistan', 'pk'),
    'bangladesh.gov.bd': ('Bangladesh.gov.bd', 'Government of Bangladesh', 'default'),
    'mod.gov.bd': ('MOD', 'Ministry of Defence of Bangladesh', 'default'),
    'mofa.gov.bd': ('MOFA', 'Ministry of Foreign Affairs of Bangladesh', 'default'),
    'police.gov.bd': ('Police', 'Bangladesh Police', 'default'),
    'dmp.gov.bd': ('DMP', 'Dhaka Metropolitan Police', 'default'),
    'nsi.gov.bd': ('NSI', 'National Security Intelligence', 'default'),
    'parliament.gov.bd': ('Parliament', 'Jatiya Sangsad', 'default'),
    'gov.lk': ('Gov.lk', 'Government of Sri Lanka', 'default'),
    'defence.lk': ('Defence', 'Ministry of Defence of Sri Lanka', 'default'),
    'mfa.gov.lk': ('MFA', 'Ministry of Foreign Affairs of Sri Lanka', 'default'),
    'police.lk': ('Police', 'Sri Lanka Police', 'default'),
    'parliament.lk': ('Parliament', 'Parliament of Sri Lanka', 'default'),
    'nepal.gov.np': ('Nepal.gov.np', 'Government of Nepal', 'default'),
    'mod.gov.np': ('MOD', 'Ministry of Defence of Nepal', 'default'),
    'mofa.gov.np': ('MOFA', 'Ministry of Foreign Affairs of Nepal', 'default'),
    'nepalpolice.gov.np': ('Nepal Police', 'Nepal Police', 'default'),
    'opmcm.gov.np': ('OPMCM', 'Office of the Prime Minister', 'default'),
    'parliament.gov.np': ('Parliament', 'Federal Parliament of Nepal', 'default'),
    'u.ae': ('U.ae', 'United Arab Emirates Government Portal', 'ae'),
    'moca.gov.ae': ('MOI', 'Ministry of Interior of the UAE', 'ae'),
    'mofa.gov.ae': ('MOFA', 'Ministry of Foreign Affairs of the UAE', 'ae'),
    'mod.gov.ae': ('MOD', 'Ministry of Defence of the UAE', 'ae'),
    'adpolice.gov.ae': ('Abu Dhabi Police', 'Abu Dhabi Police', 'ae'),
    'dubaipolice.gov.ae': ('Dubai Police', 'Dubai Police', 'ae'),
    'gov.sa': ('Gov.sa', 'Government of Saudi Arabia', 'sa'),
    'mod.gov.sa': ('MOD', 'Ministry of Defence of Saudi Arabia', 'sa'),
    'mofa.gov.sa': ('MOFA', 'Ministry of Foreign Affairs of Saudi Arabia', 'sa'),
    'moi.gov.sa': ('MOI', 'Ministry of Interior of Saudi Arabia', 'sa'),
    'gip.gov.sa': ('GIP', 'General Intelligence Presidency', 'sa'),
    'my.gov.sa': ('My.gov.sa', 'Saudi National Portal', 'sa'),
    'hukoomi.gov.qa': ('Hukoomi', 'Qatar Government Portal', 'default'),
    'mofa.gov.qa': ('MOFA', 'Ministry of Foreign Affairs of Qatar', 'default'),
    'moi.gov.qa': ('MOI', 'Ministry of Interior of Qatar', 'default'),
    'mod.gov.qa': ('MOD', 'Ministry of Defence of Qatar', 'default'),
    'mofa.gov.kw': ('MOFA', 'Ministry of Foreign Affairs of Kuwait', 'default'),
    'moi.gov.kw': ('MOI', 'Ministry of Interior of Kuwait', 'default'),
    'mod.gov.kw': ('MOD', 'Ministry of Defence of Kuwait', 'default'),
    'mofa.gov.bh': ('MOFA', 'Ministry of Foreign Affairs of Bahrain', 'default'),
    'moi.gov.bh': ('MOI', 'Ministry of Interior of Bahrain', 'default'),
    'mod.gov.bh': ('MOD', 'Ministry of Defence of Bahrain', 'default'),
    'my.gov.om': ('My.gov.om', 'Oman Government Portal', 'default'),
    'mofa.gov.om': ('MOFA', 'Ministry of Foreign Affairs of Oman', 'default'),
    'mod.gov.om': ('MOD', 'Ministry of Defence of Oman', 'default'),
    'rop.gov.om': ('ROP', 'Royal Oman Police', 'default'),
    'jordan.gov.jo': ('Jordan.gov.jo', 'Government of Jordan', 'default'),
    'mfa.gov.jo': ('MFA', 'Ministry of Foreign Affairs of Jordan', 'default'),
    'mod.gov.jo': ('MOD', 'Ministry of Defence of Jordan', 'default'),
    'moi.gov.jo': ('MOI', 'Ministry of Interior of Jordan', 'default'),
    'psd.gov.jo': ('PSD', 'Public Security Directorate', 'default'),
    'presidency.gov.lb': ('Presidency', 'Presidency of Lebanon', 'default'),
    'lebarmy.gov.lb': ('Lebanese Army', 'Lebanese Armed Forces', 'default'),
    'mfa.gov.lb': ('MFA', 'Ministry of Foreign Affairs of Lebanon', 'default'),
    'isf.gov.lb': ('ISF', 'Internal Security Forces', 'default'),
    'mofa.gov.iq': ('MOFA', 'Ministry of Foreign Affairs of Iraq', 'default'),
    'mod.gov.iq': ('MOD', 'Ministry of Defence of Iraq', 'default'),
    'moi.gov.iq': ('MOI', 'Ministry of Interior of Iraq', 'default'),
    'president.ir': ('President', 'Presidency of Iran', 'default'),
    'mfa.ir': ('MFA', 'Ministry of Foreign Affairs of Iran', 'default'),
    'police.ir': ('Police', 'Islamic Republic of Iran Police', 'default'),
    'gov.ma': ('Gov.ma', 'Government of Morocco', 'default'),
    'maroc.ma': ('Maroc.ma', 'Moroccan Government Portal', 'default'),
    'maec.gov.ma': ('MAEC', 'Ministry of Foreign Affairs of Morocco', 'default'),
    'interieur.gov.ma': ('Interieur', 'Ministry of the Interior of Morocco', 'default'),
    'premier-ministre.gov.dz': ('Premier ministre', 'Prime Minister of Algeria', 'default'),
    'mfa.gov.dz': ('MFA', 'Ministry of Foreign Affairs of Algeria', 'default'),
    'mnd.gov.dz': ('MND', 'Ministry of National Defence of Algeria', 'default'),
    'interieur.gov.dz': ('Interieur', 'Ministry of the Interior of Algeria', 'default'),
    'gov.tn': ('Gov.tn', 'Government of Tunisia', 'default'),
    'mfa.gov.tn': ('MFA', 'Ministry of Foreign Affairs of Tunisia', 'default'),
    'interieur.gov.tn': ('Interieur', 'Ministry of the Interior of Tunisia', 'default'),
    'gov.eg': ('Gov.eg', 'Government of Egypt', 'default'),
    'mod.gov.eg': ('MOD', 'Ministry of Defence of Egypt', 'default'),
    'mfa.gov.eg': ('MFA', 'Ministry of Foreign Affairs of Egypt', 'default'),
    'moi.gov.eg': ('MOI', 'Ministry of Interior of Egypt', 'default'),
    'nigeria.gov.ng': ('Nigeria.gov.ng', 'Government of Nigeria', 'ng'),
    'defence.gov.ng': ('Defence', 'Ministry of Defence of Nigeria', 'ng'),
    'mfa.gov.ng': ('MFA', 'Ministry of Foreign Affairs of Nigeria', 'ng'),
    'interior.gov.ng': ('Interior', 'Ministry of Interior of Nigeria', 'ng'),
    'npf.gov.ng': ('NPF', 'Nigeria Police Force', 'ng'),
    'dss.gov.ng': ('DSS', 'Department of State Services', 'ng'),
    'nass.gov.ng': ('NASS', 'National Assembly of Nigeria', 'ng'),
    'kenya.go.ke': ('Kenya.go.ke', 'Government of Kenya', 'ke'),
    'mod.go.ke': ('MOD', 'Ministry of Defence of Kenya', 'ke'),
    'mfa.go.ke': ('MFA', 'Ministry of Foreign Affairs of Kenya', 'ke'),
    'interior.go.ke': ('Interior', 'Ministry of Interior of Kenya', 'ke'),
    'police.go.ke': ('Police', 'National Police Service', 'ke'),
    'parliament.go.ke': ('Parliament', 'Parliament of Kenya', 'ke'),
    'ghana.gov.gh': ('Ghana.gov.gh', 'Government of Ghana', 'default'),
    'mod.gov.gh': ('MOD', 'Ministry of Defence of Ghana', 'default'),
    'mfa.gov.gh': ('MFA', 'Ministry of Foreign Affairs of Ghana', 'default'),
    'mint.gov.gh': ('MINT', 'Ministry of Interior of Ghana', 'default'),
    'police.gov.gh': ('Police', 'Ghana Police Service', 'default'),
    'parliament.gov.gh': ('Parliament', 'Parliament of Ghana', 'default'),
    'pmo.gov.et': ('PMO', 'Office of the Prime Minister of Ethiopia', 'default'),
    'mfa.gov.et': ('MFA', 'Ministry of Foreign Affairs of Ethiopia', 'default'),
    'mod.gov.et': ('MOD', 'Ministry of National Defence of Ethiopia', 'default'),
    'tanzania.go.tz': ('Tanzania.go.tz', 'Government of Tanzania', 'default'),
    'mod.go.tz': ('MOD', 'Ministry of Defence of Tanzania', 'default'),
    'mfa.go.tz': ('MFA', 'Ministry of Foreign Affairs of Tanzania', 'default'),
    'police.go.tz': ('Police', 'Tanzania Police Force', 'default'),
    'parliament.go.tz': ('Parliament', 'Parliament of Tanzania', 'default'),
    'uganda.go.ug': ('Uganda.go.ug', 'Government of Uganda', 'default'),
    'mod.go.ug': ('MOD', 'Ministry of Defence of Uganda', 'default'),
    'mfa.go.ug': ('MFA', 'Ministry of Foreign Affairs of Uganda', 'default'),
    'upf.go.ug': ('UPF', 'Uganda Police Force', 'default'),
    'parliament.go.ug': ('Parliament', 'Parliament of Uganda', 'default'),
    'gov.rw': ('Gov.rw', 'Government of Rwanda', 'default'),
    'mod.gov.rw': ('MOD', 'Ministry of Defence of Rwanda', 'default'),
    'minaffet.gov.rw': ('MINAFFET', 'Ministry of Foreign Affairs of Rwanda', 'default'),
    'police.gov.rw': ('Police', 'Rwanda National Police', 'default'),
    'niss.gov.rw': ('NISS', 'National Intelligence and Security Service', 'default'),
    'parliament.gov.rw': ('Parliament', 'Parliament of Rwanda', 'default'),
    'sec.gouv.sn': ('Sec.gouv.sn', 'Presidency of Senegal', 'default'),
    'diplomatie.gouv.sn': ('Diplomatie', 'Ministry of Foreign Affairs of Senegal', 'default'),
    'interieur.gouv.sn': ('Interieur', 'Ministry of the Interior of Senegal', 'default'),
    'gouv.ci': ('Gouv.ci', 'Government of Cote d Ivoire', 'default'),
    'diplomatie.gouv.ci': ('Diplomatie', 'Ministry of Foreign Affairs of Cote d Ivoire', 'default'),
    'governo.gov.ao': ('Governo', 'Government of Angola', 'default'),
    'minint.gov.ao': ('MININT', 'Ministry of Interior of Angola', 'default'),
    'mirex.gov.ao': ('MIREX', 'Ministry of Foreign Affairs of Angola', 'default'),
    'portaldogoverno.gov.mz': ('Portaldogoverno', 'Government of Mozambique', 'default'),
    'zim.gov.zw': ('Zim.gov.zw', 'Government of Zimbabwe', 'default'),
    'mod.gov.zw': ('MOD', 'Ministry of Defence of Zimbabwe', 'default'),
    'mfa.gov.zw': ('MFA', 'Ministry of Foreign Affairs of Zimbabwe', 'default'),
    'opc.gov.zw': ('OPC', 'Office of the President and Cabinet', 'default'),
    'gov.zm': ('Gov.zm', 'Government of Zambia', 'default'),
    'mod.gov.zm': ('MOD', 'Ministry of Defence of Zambia', 'default'),
    'mfa.gov.zm': ('MFA', 'Ministry of Foreign Affairs of Zambia', 'default'),
    'zambiapolice.gov.zm': ('Zambia Police', 'Zambia Police Service', 'default'),
    'gov.bw': ('Gov.bw', 'Government of Botswana', 'default'),
    'mod.gov.bw': ('MOD', 'Ministry of Defence of Botswana', 'default'),
    'mfa.gov.bw': ('MFA', 'Ministry of Foreign Affairs of Botswana', 'default'),
    'police.gov.bw': ('Police', 'Botswana Police Service', 'default'),
    'gov.na': ('Gov.na', 'Government of Namibia', 'default'),
    'mod.gov.na': ('MOD', 'Ministry of Defence of Namibia', 'default'),
    'mfa.gov.na': ('MFA', 'Ministry of Foreign Affairs of Namibia', 'default'),
    'nampol.gov.na': ('NamPol', 'Namibian Police Force', 'default'),
    'gob.pe': ('Gob.pe', 'Government of Peru', 'default'),
    'mindef.gob.pe': ('Mindef', 'Ministry of Defence of Peru', 'default'),
    'rree.gob.pe': ('RREE', 'Ministry of Foreign Affairs of Peru', 'default'),
    'mininter.gob.pe': ('Mininter', 'Ministry of the Interior of Peru', 'default'),
    'pnp.gob.pe': ('PNP', 'National Police of Peru', 'default'),
    'congreso.gob.pe': ('Congreso', 'Congress of Peru', 'default'),
    'gob.cl': ('Gob.cl', 'Government of Chile', 'default'),
    'defensa.gob.cl': ('Defensa', 'Ministry of National Defence of Chile', 'default'),
    'minrel.gob.cl': ('Minrel', 'Ministry of Foreign Affairs of Chile', 'default'),
    'interior.gob.cl': ('Interior', 'Ministry of the Interior of Chile', 'default'),
    'carabineros.gob.cl': ('Carabineros', 'Carabineros de Chile', 'default'),
    'pdi.gob.cl': ('PDI', 'Investigative Police of Chile', 'default'),
    'gov.co': ('Gov.co', 'Government of Colombia', 'default'),
    'mindefensa.gov.co': ('Mindefensa', 'Ministry of National Defence of Colombia', 'default'),
    'cancilleria.gov.co': ('Cancilleria', 'Ministry of Foreign Affairs of Colombia', 'default'),
    'mininterior.gov.co': ('Mininterior', 'Ministry of the Interior of Colombia', 'default'),
    'policia.gov.co': ('Policia', 'National Police of Colombia', 'default'),
    'ejercito.mil.co': ('Ejercito', 'National Army of Colombia', 'default'),
    'senado.gov.co': ('Senado', 'Senate of Colombia', 'default'),
    'presidencia.gob.ec': ('Presidencia', 'Presidency of Ecuador', 'default'),
    'defensa.gob.ec': ('Defensa', 'Ministry of National Defence of Ecuador', 'default'),
    'cancilleria.gob.ec': ('Cancilleria', 'Ministry of Foreign Affairs of Ecuador', 'default'),
    'interior.gob.ec': ('Interior', 'Ministry of the Interior of Ecuador', 'default'),
    'policia.gob.ec': ('Policia', 'National Police of Ecuador', 'default'),
    'presidencia.gob.bo': ('Presidencia', 'Presidency of Bolivia', 'default'),
    'mindef.gob.bo': ('Mindef', 'Ministry of Defence of Bolivia', 'default'),
    'cancilleria.gob.bo': ('Cancilleria', 'Ministry of Foreign Affairs of Bolivia', 'default'),
    'presidencia.gov.py': ('Presidencia', 'Presidency of Paraguay', 'default'),
    'mre.gov.py': ('MRE', 'Ministry of Foreign Affairs of Paraguay', 'default'),
    'mdn.gov.py': ('MDN', 'Ministry of National Defence of Paraguay', 'default'),
    'gub.uy': ('Gub.uy', 'Government of Uruguay', 'default'),
    'mdn.gub.uy': ('MDN', 'Ministry of National Defence of Uruguay', 'default'),
    'mre.gub.uy': ('MRE', 'Ministry of Foreign Affairs of Uruguay', 'default'),
    'minterior.gub.uy': ('Ministerio del Interior', 'Ministry of the Interior of Uruguay', 'default'),
    'mindefensa.gob.ve': ('Mindefensa', 'Ministry of Defence of Venezuela', 'default'),
    'mppre.gob.ve': ('MPPRE', 'Ministry of Foreign Affairs of Venezuela', 'default'),
    'mp.gob.ve': ('MP', 'Public Ministry of Venezuela', 'default'),
    'gob.gt': ('Gob.gt', 'Government of Guatemala', 'default'),
    'mindef.gob.gt': ('Mindef', 'Ministry of National Defence of Guatemala', 'default'),
    'minex.gob.gt': ('Minex', 'Ministry of Foreign Affairs of Guatemala', 'default'),
    'mingob.gob.gt': ('Mingob', 'Ministry of the Interior of Guatemala', 'default'),
    'pnc.gob.gt': ('PNC', 'National Civil Police', 'default'),
    'gob.hn': ('Gob.hn', 'Government of Honduras', 'default'),
    'sedena.gob.hn': ('Sedena', 'Secretariat of National Defence', 'default'),
    'cancilleria.gob.hn': ('Cancilleria', 'Ministry of Foreign Affairs of Honduras', 'default'),
    'seguridad.gob.hn': ('Seguridad', 'Secretariat of Security', 'default'),
    'presidencia.gob.sv': ('Presidencia', 'Presidency of El Salvador', 'default'),
    'defensa.gob.sv': ('Defensa', 'Ministry of National Defence of El Salvador', 'default'),
    'rree.gob.sv': ('RREE', 'Ministry of Foreign Affairs of El Salvador', 'default'),
    'pnc.gob.sv': ('PNC', 'National Civil Police of El Salvador', 'default'),
    'presidencia.gob.ni': ('Presidencia', 'Presidency of Nicaragua', 'default'),
    'migob.gob.ni': ('MIGOB', 'Ministry of the Interior of Nicaragua', 'default'),
    'cancilleria.gob.ni': ('Cancilleria', 'Ministry of Foreign Affairs of Nicaragua', 'default'),
    'presidencia.go.cr': ('Presidencia', 'Presidency of Costa Rica', 'default'),
    'seguridadpublica.go.cr': ('Seguridad Publica', 'Ministry of Public Security', 'default'),
    'rree.go.cr': ('RREE', 'Ministry of Foreign Affairs of Costa Rica', 'default'),
    'poderjudicial.go.cr': ('Poder Judicial', 'Judiciary of Costa Rica', 'default'),
    'presidencia.gob.pa': ('Presidencia', 'Presidency of Panama', 'default'),
    'mire.gob.pa': ('MIRE', 'Ministry of Foreign Affairs of Panama', 'default'),
    'ministeriopublico.gob.pa': ('Ministerio Publico', 'Public Ministry of Panama', 'default'),
    'presidencia.gob.do': ('Presidencia', 'Presidency of the Dominican Republic', 'default'),
    'mindef.gob.do': ('Mindef', 'Ministry of Defence of the Dominican Republic', 'default'),
    'mirex.gob.do': ('MIREX', 'Ministry of Foreign Affairs of the Dominican Republic', 'default'),
    'procuraduria.gob.do': ('Procuraduria', 'Attorney General of the Dominican Republic', 'default'),
    'gob.cu': ('Gob.cu', 'Government of Cuba', 'default'),
    'minint.gob.cu': ('MININT', 'Ministry of the Interior of Cuba', 'default'),
    'minrex.gob.cu': ('MINREX', 'Ministry of Foreign Affairs of Cuba', 'default'),
    'stjornarradid.is': ('Stjornarradid', 'Government Offices of Iceland', 'default'),
    'government.is': ('Government.is', 'Government of Iceland', 'default'),
    'logreglan.is': ('Logreglan', 'Icelandic National Police', 'default'),
    'landhelgisgaeslan.is': ('Landhelgisgaeslan', 'Icelandic Coast Guard', 'default'),
    'althingi.is': ('Althingi', 'Parliament of Iceland', 'default'),
    'gov.lu': ('Gov.lu', 'Government of Luxembourg', 'default'),
    'armee.lu': ('Armee', 'Luxembourg Army', 'default'),
    'police.public.lu': ('Police', 'Grand Ducal Police', 'default'),
    'guichet.public.lu': ('Guichet', 'Luxembourg Public Portal', 'default'),
    'chd.lu': ('Chambre', 'Chamber of Deputies of Luxembourg', 'default'),
    'justice.public.lu': ('Justice', 'Ministry of Justice of Luxembourg', 'default'),
    'gov.cy': ('Gov.cy', 'Government of Cyprus', 'default'),
    'mod.gov.cy': ('MOD', 'Ministry of Defence of Cyprus', 'default'),
    'mfa.gov.cy': ('MFA', 'Ministry of Foreign Affairs of Cyprus', 'default'),
    'police.gov.cy': ('Police', 'Cyprus Police', 'default'),
    'parliament.cy': ('Parliament', 'House of Representatives of Cyprus', 'default'),
    'gov.mt': ('Gov.mt', 'Government of Malta', 'default'),
    'armedforces.mt': ('Armed Forces', 'Armed Forces of Malta', 'default'),
    'police.gov.mt': ('Police', 'Malta Police Force', 'default'),
    'foreignaffairs.gov.mt': ('Foreign Affairs', 'Ministry of Foreign Affairs of Malta', 'default'),
    'parliament.mt': ('Parliament', 'Parliament of Malta', 'default'),
    'kryeministria.al': ('Kryeministria', 'Prime Minister of Albania', 'default'),
    'mod.gov.al': ('MOD', 'Ministry of Defence of Albania', 'default'),
    'mb.gov.al': ('MB', 'Ministry of Interior of Albania', 'default'),
    'punetejashtme.gov.al': ('MFA', 'Ministry of Foreign Affairs of Albania', 'default'),
    'asp.gov.al': ('ASP', 'Albanian State Police', 'default'),
    'vlada.mk': ('Vlada.mk', 'Government of North Macedonia', 'default'),
    'mvr.gov.mk': ('MVR', 'Ministry of Internal Affairs of North Macedonia', 'default'),
    'mfa.gov.mk': ('MFA', 'Ministry of Foreign Affairs of North Macedonia', 'default'),
    'mod.gov.mk': ('MOD', 'Ministry of Defence of North Macedonia', 'default'),
    'vijeceministara.gov.ba': ('Vijece ministara', 'Council of Ministers of Bosnia and Herzegovina', 'default'),
    'mod.gov.ba': ('MOD', 'Ministry of Defence of Bosnia and Herzegovina', 'default'),
    'mvp.gov.ba': ('MVP', 'Ministry of Foreign Affairs of Bosnia and Herzegovina', 'default'),
    'mup.gov.ba': ('MUP', 'Ministry of Internal Affairs of Bosnia and Herzegovina', 'default'),
    'gov.me': ('Gov.me', 'Government of Montenegro', 'default'),
    'mod.gov.me': ('MOD', 'Ministry of Defence of Montenegro', 'default'),
    'mup.gov.me': ('MUP', 'Ministry of Internal Affairs of Montenegro', 'default'),
    'mfa.gov.me': ('MFA', 'Ministry of Foreign Affairs of Montenegro', 'default'),
}

GOV_ZONES = [

    ('.gov', 'us'),
    ('.mil', 'us'),
    ('.gov.uk', 'uk'),
    ('.gov.au', 'au'),
    ('.gc.ca', 'ca'),
    ('.gouv.qc.ca', 'ca'),
    ('.gov.in', 'in'),
    ('.nic.in', 'in'),
    ('.gov.ua', 'ua'),
    ('.gov.pl', 'pl'),
    ('.gov.br', 'br'),
    ('.leg.br', 'br'),
    ('.jus.br', 'br'),
    ('.mil.br', 'br'),
    ('.gov.cn', 'cn'),
    ('.gov.il', 'il'),
    ('.go.jp', 'jp'),
    ('.go.kr', 'kr'),
    ('.gouv.fr', 'fr'),
    ('.gob.es', 'es'),
    ('.gov.es', 'es'),
    ('.bund.de', 'de'),
    ('.gov.za', 'za'),
    ('.gov.sg', 'sg'),
    ('.gov.tr', 'tr'),
    ('.gob.mx', 'mx'),
    ('.gob.ar', 'ar'),
    ('.gov.ar', 'ar'),
    ('.gob.pe', 'default'),
    ('.gob.cl', 'default'),
    ('.admin.ch', 'ch'),
    ('.gv.at', 'at'),
    ('.europa.eu', 'int'),
    ('.int', 'int'),
    ('.gov.ie', 'ie'),
    ('.gov.pt', 'pt'),
    ('.gov.gr', 'gr'),
    ('.gov.cz', 'cz'),
    ('.gov.ro', 'ro'),
    ('.gov.hu', 'default'),
    ('.gov.bg', 'default'),
    ('.gov.rs', 'default'),
    ('.gov.hr', 'default'),
    ('.gov.si', 'default'),
    ('.gov.sk', 'default'),
    ('.gov.lv', 'default'),
    ('.gov.lt', 'default'),
    ('.gov.ee', 'default'),
    ('.gov.mk', 'default'),
    ('.gov.ba', 'default'),
    ('.gov.me', 'default'),
    ('.gov.md', 'default'),
    ('.gov.ge', 'default'),
    ('.gov.am', 'default'),
    ('.gov.az', 'default'),
    ('.gov.kz', 'default'),
    ('.gov.kg', 'default'),
    ('.gov.tm', 'default'),
    ('.gov.mn', 'default'),
    ('.go.id', 'id'),
    ('.gov.my', 'default'),
    ('.go.th', 'default'),
    ('.gov.ph', 'default'),
    ('.gov.vn', 'vn'),
    ('.govt.nz', 'nz'),
    ('.gov.pk', 'pk'),
    ('.gov.bd', 'default'),
    ('.gov.lk', 'default'),
    ('.gov.np', 'default'),
    ('.gov.ae', 'ae'),
    ('.gov.sa', 'sa'),
    ('.gov.qa', 'default'),
    ('.gov.kw', 'default'),
    ('.gov.bh', 'default'),
    ('.gov.om', 'default'),
    ('.gov.jo', 'default'),
    ('.gov.lb', 'default'),
    ('.gov.iq', 'default'),
    ('.gov.ir', 'default'),
    ('.gov.eg', 'default'),
    ('.gov.ma', 'default'),
    ('.gov.dz', 'default'),
    ('.gov.tn', 'default'),
    ('.gov.ng', 'ng'),
    ('.go.ke', 'ke'),
    ('.gov.gh', 'default'),
    ('.gov.et', 'default'),
    ('.go.tz', 'default'),
    ('.go.ug', 'default'),
    ('.gov.rw', 'default'),
    ('.gouv.sn', 'default'),
    ('.gouv.ci', 'default'),
    ('.gov.ao', 'default'),
    ('.gov.mz', 'default'),
    ('.gov.zw', 'default'),
    ('.gov.zm', 'default'),
    ('.gov.bw', 'default'),
    ('.gov.na', 'default'),
    ('.gov.co', 'default'),
    ('.gob.ec', 'default'),
    ('.gob.bo', 'default'),
    ('.gov.py', 'default'),
    ('.gub.uy', 'default'),
    ('.gob.ve', 'default'),
    ('.gob.gt', 'default'),
    ('.gob.hn', 'default'),
    ('.gob.sv', 'default'),
    ('.gob.ni', 'default'),
    ('.go.cr', 'default'),
    ('.gob.pa', 'default'),
    ('.gob.do', 'default'),
    ('.gob.cu', 'default'),
    ('.gov.it', 'default'),
    ('.gov.cy', 'default'),
    ('.gov.mt', 'default'),
    ('.gov.al', 'default'),
    ('.public.lu', 'default'),
    ('.gov.qa', 'default'),
]

GOV_FILES = {
    'us': [
        ('area51_inventory_2026.pdf', '148.20 MB', 'Area 51 inventory and hangar manifest'),
        ('ufo_files_release_2026.zip', '2.14 GB', 'Unidentified aerial phenomena archive, release 14'),
        ('irs_audit_database.sql', '486.70 MB', 'Audit case database, fiscal year 2026'),
        ('secret_service_roster.csv', '12.40 MB', 'Protective operations personnel roster'),
        ('election_integrity_backup.db', '3.71 GB', 'Election infrastructure integrity backup'),
        ('pentagon_budget_2027.xlsx', '84.60 MB', 'Department of Defense budget request, FY 2027'),
        ('nasa_artemis_telemetry.log', '1.02 GB', 'Artemis IV telemetry downlink log'),
        ('cia_redacted_archive.pdf', '912.30 MB', 'Directorate of Operations archive, 1962-1979'),
        ('no_fly_list.csv', '48.90 MB', 'Terrorist Screening Database export'),
        ('whitehouse_visitor_logs.csv', '22.60 MB', 'Visitor access records, west wing'),
        ('fema_continuity_plan.pdf', '64.80 MB', 'Continuity of Government operations plan'),
        ('dhs_biometric_export.sql', '2.36 GB', 'Biometric identity management export'),
        ('centcom_strike_log_2026.csv', '18.30 MB', 'Central Command operation log'),
        ('nro_satellite_index.csv', '6.80 MB', 'Satellite imagery archive index'),
    ],
    'uk': [
        ('mi6_agent_roster.csv', '1.24 MB', 'Secret Intelligence Service officer roster'),
        ('gchq_signal_intercepts_2026.log', '8.42 GB', 'Signals intelligence collection log'),
        ('downing_street_visitor_logs.csv', '18.70 MB', 'Visitor access records, 10 Downing Street'),
        ('mod_uap_files_release_2026.pdf', '214.60 MB', 'Ministry of Defence unidentified aerial phenomena files'),
        ('hansard_redacted_edition.pdf', '96.30 MB', 'Parliamentary record, restricted annex'),
        ('hmrc_tax_audit_export.sql', '742.10 MB', 'Tax audit database export'),
        ('mi5_watchlist_2026.csv', '32.80 MB', 'Security Service watchlist export'),
        ('nato_uk_deployment_plan.pdf', '58.20 MB', 'Joint deployment plan, restricted'),
    ],
    'de': [
        ('bnd_agent_database.sql', '486.20 MB', 'BND personnel database'),
        ('bundestag_visitor_logs.csv', '14.80 MB', 'Visitor records, Bundestag'),
        ('bundeswehr_exercise_plan_2027.pdf', '77.40 MB', 'Bundeswehr exercise schedule'),
        ('bka_wanted_list_2026.csv', '44.60 MB', 'Federal police wanted persons export'),
        ('verfassungsschutz_report_2026.pdf', '128.90 MB', 'Domestic intelligence report, full version'),
        ('zoll_financial_records_2026.sql', '612.30 MB', 'Customs financial records'),
        ('chancellery_memos_2026.pdf', '39.70 MB', 'Chancellery memos, restricted'),
    ],
    'fr': [
        ('dgse_agent_roster.csv', '2.10 MB', 'DGSE officer roster'),
        ('elysee_visitor_logs.csv', '21.40 MB', 'Visitor records, Elysee Palace'),
        ('armee_deployment_plan_2027.pdf', '88.60 MB', 'French armed forces deployment plan'),
        ('police_records_database.sql', '1.32 GB', 'National police records database'),
        ('customs_financial_export_2026.sql', '534.20 MB', 'Customs financial export'),
        ('diplomatic_cables_2026.zip', '312.70 MB', 'Diplomatic cable archive'),
        ('dgse_operations_2026.pdf', '146.30 MB', 'External operations summary'),
    ],
    'ru': [
        ('kremlin_visitor_logs.csv', '26.40 MB', 'Visitor records, Kremlin'),
        ('fsb_agent_roster.csv', '3.80 MB', 'Federal Security Service officer roster'),
        ('svr_operations_2026.pdf', '162.50 MB', 'Foreign intelligence operations summary'),
        ('mvd_wanted_database.sql', '1.84 GB', 'Ministry of Internal Affairs wanted persons database'),
        ('gibdd_fines_export.csv', '412.60 MB', 'Traffic police fines database'),
        ('gosuslugi_user_dump.sql.gz', '2.71 GB', 'Public services portal user export'),
        ('minfin_budget_2027.xlsx', '92.10 MB', 'Federal budget draft, 2027'),
        ('rkn_blocklist_2026.csv', '77.90 MB', 'Roskomnadzor registry export'),
    ],
    'cn': [
        ('pla_officer_database.sql', '1.48 GB', 'PLA officer database'),
        ('mps_hukou_export.sql.gz', '3.26 GB', 'Household registration database export'),
        ('great_firewall_rules_2026.zip', '214.80 MB', 'Network filtering rule set'),
        ('customs_manifest_2026.csv', '388.40 MB', 'Customs shipping manifests'),
        ('mss_agent_roster.csv', '4.60 MB', 'Ministry of State Security personnel roster'),
        ('pboc_balance_sheet_2027.xlsx', '58.30 MB', 'Central bank balance sheet'),
        ('leadership_compound_visitor_logs.csv', '12.90 MB', 'Leadership compound visitor records'),
    ],
    'jp': [
        ('psia_agent_roster.csv', '2.60 MB', 'Public Security Intelligence Agency roster'),
        ('kantei_visitor_logs.csv', '17.30 MB', 'Prime Minister Office visitor records'),
        ('jsdf_deployment_plan_2027.pdf', '64.80 MB', 'Self-Defense Forces deployment plan'),
        ('npa_watchlist_2026.csv', '28.70 MB', 'National Police Agency watchlist'),
        ('mof_budget_draft_2027.xlsx', '73.20 MB', 'Ministry of Finance budget draft'),
        ('jma_tsunami_model_2026.zip', '198.40 MB', 'Disaster prediction model data'),
        ('mod_uap_archive_2026.pdf', '122.60 MB', 'Ministry of Defense aerial phenomena archive'),
    ],
    'kr': [
        ('nis_agent_roster.csv', '2.20 MB', 'National Intelligence Service officer roster'),
        ('blue_house_visitor_logs.csv', '15.60 MB', 'Presidential office visitor records'),
        ('rok_army_deployment_2027.pdf', '71.90 MB', 'Republic of Korea Army deployment plan'),
        ('knp_watchlist_2026.csv', '33.40 MB', 'Korean National Police watchlist'),
        ('nts_tax_export.sql', '684.20 MB', 'National Tax Service export'),
        ('kosis_census_dump.sql.gz', '1.92 GB', 'National statistics census dump'),
    ],
    'in': [
        ('raw_agent_roster.csv', '3.40 MB', 'Research and Analysis Wing officer roster'),
        ('ib_minutes_2026.pdf', '142.70 MB', 'Intelligence Bureau briefing minutes'),
        ('aadhaar_export.sql.gz', '4.82 GB', 'Biometric identity database export'),
        ('army_deployment_plan_2027.pdf', '86.50 MB', 'Army deployment plan, restricted'),
        ('cbi_case_files_2026.zip', '312.40 MB', 'Central Bureau of Investigation case archive'),
        ('rbi_gold_reserves_2027.xlsx', '42.60 MB', 'Central bank reserve statement'),
        ('isro_launch_manifest_2027.pdf', '58.90 MB', 'Space launch manifest'),
    ],
    'br': [
        ('pf_investigations_2026.sql', '928.40 MB', 'Federal Police investigation database'),
        ('abin_agent_roster.csv', '1.90 MB', 'Brazilian Intelligence Agency roster'),
        ('planalto_visitor_logs.csv', '19.80 MB', 'Presidential palace visitor records'),
        ('exercito_deployment_plan_2027.pdf', '74.30 MB', 'Army deployment plan'),
        ('receita_federal_export.sql.gz', '2.14 GB', 'Federal Revenue database export'),
        ('marinha_fleet_positions.csv', '26.70 MB', 'Navy fleet positions'),
        ('tse_election_backup.db', '3.12 GB', 'Superior Electoral Court backup'),
    ],
    'ua': [
        ('sbu_agent_roster.csv', '2.80 MB', 'Security Service officer roster'),
        ('gur_operations_2026.pdf', '118.40 MB', 'Defence Intelligence operations summary'),
        ('mod_deployment_plan_2027.pdf', '82.60 MB', 'Armed Forces deployment plan'),
        ('bank_audit_export.sql', '486.90 MB', 'National Bank audit database'),
        ('diia_user_dump.sql.gz', '2.36 GB', 'Digital services portal user export'),
        ('tax_audit_2026.csv', '214.30 MB', 'State tax service audit export'),
    ],
    'il': [
        ('mossad_agent_roster.csv', '1.70 MB', 'Institute for Intelligence officer roster'),
        ('shin_bet_watchlist_2026.csv', '24.90 MB', 'Internal security watchlist'),
        ('idf_deployment_plan_2027.pdf', '79.30 MB', 'Defence Forces deployment plan'),
        ('knesset_visitor_logs.csv', '11.20 MB', 'Knesset visitor records'),
        ('mfa_cables_2026.zip', '188.60 MB', 'Foreign ministry cable archive'),
        ('boi_reserves_2027.xlsx', '38.40 MB', 'Central bank reserve report'),
    ],
    'int': [
        ('nato_defcon_playbook_2027.pdf', '146.20 MB', 'Allied command playbook, restricted'),
        ('europol_operations_2026.sql', '712.40 MB', 'Joint operations database'),
        ('interpol_notices_export.csv', '92.70 MB', 'International notices export'),
        ('un_peacekeeping_roster.csv', '34.60 MB', 'Peacekeeping mission personnel roster'),
        ('iaea_centrifuge_inventory.xlsx', '28.90 MB', 'Safeguards inventory report'),
        ('eurojust_case_files_2026.zip', '264.80 MB', 'Cross-border case archive'),
        ('imf_bailout_terms_2027.pdf', '87.30 MB', 'Loan program terms, restricted'),
        ('worldbank_project_ledger.sql', '1.26 GB', 'Development project ledger'),
    ],
    'ca': [
        ('csis_agent_roster.csv', '2.40 MB', 'Canadian Security Intelligence Service officer roster'),
        ('rcmp_watchlist_2026.csv', '31.60 MB', 'Royal Canadian Mounted Police watchlist'),
        ('canadian_forces_deployment_2027.pdf', '82.40 MB', 'Canadian Armed Forces deployment plan'),
        ('parliament_hill_visitor_logs.csv', '14.20 MB', 'Parliament Hill visitor records'),
        ('cra_tax_audit_export.sql', '618.40 MB', 'Canada Revenue Agency audit database'),
        ('five_eyes_cable_intercepts_2026.log', '6.84 GB', 'Signals intelligence collection log'),
    ],
    'au': [
        ('asio_agent_roster.csv', '1.90 MB', 'Australian Security Intelligence Organisation roster'),
        ('asis_operations_2026.pdf', '118.60 MB', 'Australian Secret Intelligence Service operations'),
        ('asd_signal_intercepts_2026.log', '7.42 GB', 'Australian Signals Directorate collection log'),
        ('adf_deployment_plan_2027.pdf', '74.80 MB', 'Australian Defence Force deployment plan'),
        ('afp_investigations_2026.sql', '842.60 MB', 'Australian Federal Police investigation database'),
        ('pine_gap_facility_logs.csv', '22.40 MB', 'Joint defence facility access logs'),
    ],
    'es': [
        ('cni_agent_roster.csv', '1.80 MB', 'National Intelligence Centre officer roster'),
        ('guardia_civil_reports_2026.pdf', '96.40 MB', 'Civil Guard restricted reports'),
        ('moncloa_visitor_logs.csv', '16.80 MB', 'Moncloa Palace visitor records'),
        ('ejercito_deployment_plan_2027.pdf', '78.20 MB', 'Army deployment plan'),
        ('policia_nacional_database.sql', '1.24 GB', 'National Police records database'),
        ('hacienda_tax_export.sql', '684.20 MB', 'Tax agency database export'),
    ],
    'it': [
        ('dis_agent_roster.csv', '1.60 MB', 'Intelligence and Security Department roster'),
        ('aise_operations_2026.pdf', '124.80 MB', 'External intelligence operations summary'),
        ('quirinale_visitor_logs.csv', '13.40 MB', 'Quirinal Palace visitor records'),
        ('esercito_deployment_plan_2027.pdf', '76.60 MB', 'Army deployment plan'),
        ('guardia_di_finanza_export.sql', '612.40 MB', 'Financial Guard database export'),
        ('carabinieri_watchlist_2026.csv', '36.80 MB', 'Carabinieri watchlist export'),
    ],
    'nl': [
        ('aivd_agent_roster.csv', '1.40 MB', 'General Intelligence and Security Service roster'),
        ('mivd_operations_2026.pdf', '88.60 MB', 'Military Intelligence operations summary'),
        ('ridderzaal_visitor_logs.csv', '11.80 MB', 'Ridderzaal visitor records'),
        ('krijgsmacht_deployment_plan_2027.pdf', '64.40 MB', 'Armed Forces deployment plan'),
        ('politie_watchlist_2026.csv', '28.60 MB', 'National Police watchlist'),
        ('belastingdienst_export.sql', '742.80 MB', 'Tax and customs database export'),
    ],
    'tr': [
        ('mit_agent_roster.csv', '2.60 MB', 'National Intelligence Organization roster'),
        ('tsk_deployment_plan_2027.pdf', '92.40 MB', 'Turkish Armed Forces deployment plan'),
        ('cumhurbaskanligi_visitor_logs.csv', '18.60 MB', 'Presidential complex visitor records'),
        ('emniyet_watchlist_2026.csv', '41.20 MB', 'General Directorate of Security watchlist'),
        ('gelir_idaresi_export.sql', '864.20 MB', 'Revenue administration database export'),
        ('sahil_guvenlik_operations.pdf', '54.80 MB', 'Coast Guard operations summary'),
    ],
    'pl': [
        ('aw_agent_roster.csv', '1.70 MB', 'Internal Security Agency officer roster'),
        ('skw_operations_2026.pdf', '74.60 MB', 'Military Counterintelligence operations'),
        ('wojsko_polskie_deployment_2027.pdf', '86.20 MB', 'Polish Armed Forces deployment plan'),
        ('belweder_visitor_logs.csv', '12.40 MB', 'Presidential palace visitor records'),
        ('policja_watchlist_2026.csv', '34.80 MB', 'National Police watchlist export'),
        ('skarbowka_tax_export.sql', '598.60 MB', 'Tax administration database export'),
    ],
    'za': [
        ('sass_agent_roster.csv', '2.10 MB', 'State Security Agency officer roster'),
        ('npa_operations_2026.pdf', '84.20 MB', 'National Prosecuting Authority operations'),
        ('sandf_deployment_plan_2027.pdf', '72.80 MB', 'Defence Force deployment plan'),
        ('union_buildings_visitor_logs.csv', '15.40 MB', 'Union Buildings visitor records'),
        ('saps_watchlist_2026.csv', '38.60 MB', 'Police Service watchlist export'),
        ('sars_tax_export.sql', '684.40 MB', 'Revenue Service database export'),
    ],
    'sg': [
        ('isd_agent_roster.csv', '0.90 MB', 'Internal Security Department roster'),
        ('saf_deployment_plan_2027.pdf', '48.60 MB', 'Armed Forces deployment plan'),
        ('istana_visitor_logs.csv', '6.80 MB', 'Istana visitor records'),
        ('spf_watchlist_2026.csv', '18.40 MB', 'Police Force watchlist'),
        ('iras_tax_export.sql', '412.60 MB', 'Inland Revenue database export'),
        ('mas_reserves_2027.xlsx', '22.80 MB', 'Monetary Authority reserve report'),
    ],
    'ch': [
        ('ndb_agent_roster.csv', '1.20 MB', 'Federal Intelligence Service roster'),
        ('fedpol_operations_2026.pdf', '68.40 MB', 'Federal Police operations summary'),
        ('schweizer_armee_deployment_2027.pdf', '58.60 MB', 'Swiss Armed Forces deployment plan'),
        ('bundeshaus_visitor_logs.csv', '9.80 MB', 'Federal Palace visitor records'),
        ('kantonspolizei_watchlist_2026.csv', '21.60 MB', 'Cantonal police watchlist'),
        ('estv_tax_export.sql', '486.20 MB', 'Federal Tax Administration export'),
    ],
    'se': [
        ('sapo_agent_roster.csv', '1.40 MB', 'Security Service officer roster'),
        ('must_operations_2026.pdf', '76.80 MB', 'Military Intelligence operations summary'),
        ('forsvarsmakten_deployment_2027.pdf', '64.20 MB', 'Armed Forces deployment plan'),
        ('regeringskansliet_visitor_logs.csv', '10.60 MB', 'Government Offices visitor records'),
        ('polisen_watchlist_2026.csv', '27.40 MB', 'Police Authority watchlist'),
        ('skatteverket_export.sql', '512.80 MB', 'Tax Agency database export'),
    ],
    'no': [
        ('pst_agent_roster.csv', '1.30 MB', 'Police Security Service roster'),
        ('etjenesten_operations_2026.pdf', '82.40 MB', 'Intelligence Service operations summary'),
        ('forsvaret_deployment_plan_2027.pdf', '58.20 MB', 'Armed Forces deployment plan'),
        ('slottet_visitor_logs.csv', '8.60 MB', 'Royal Palace visitor records'),
        ('politiet_watchlist_2026.csv', '24.80 MB', 'National Police watchlist'),
        ('skatteetaten_export.sql', '468.40 MB', 'Tax Administration database export'),
    ],
    'fi': [
        ('supo_agent_roster.csv', '1.10 MB', 'Security Intelligence Service roster'),
        ('puolustusvoimat_deployment_2027.pdf', '62.40 MB', 'Defence Forces deployment plan'),
        ('presidentinlinna_visitor_logs.csv', '7.40 MB', 'Presidential Palace visitor records'),
        ('poliisi_watchlist_2026.csv', '19.60 MB', 'Police watchlist export'),
        ('verohallinto_export.sql', '384.20 MB', 'Tax Administration database export'),
        ('rajavartiolaitos_operations.pdf', '46.80 MB', 'Border Guard operations summary'),
    ],
    'at': [
        ('dsk_agent_roster.csv', '1.30 MB', 'Directorate of State Security roster'),
        ('heeres_deployment_2027.pdf', '54.80 MB', 'Federal Army deployment plan'),
        ('hofburg_visitor_logs.csv', '9.20 MB', 'Hofburg Palace visitor records'),
        ('bmi_watchlist_2026.csv', '22.40 MB', 'Ministry of Interior watchlist'),
        ('finanzamt_export.sql', '442.60 MB', 'Tax office database export'),
        ('cobra_operations_2026.pdf', '48.20 MB', 'Special forces operations summary'),
    ],
    'be': [
        ('vsse_agent_roster.csv', '1.20 MB', 'State Security Service roster'),
        ('defensie_deployment_2027.pdf', '52.40 MB', 'Defence deployment plan'),
        ('koningshuis_visitor_logs.csv', '7.80 MB', 'Royal Palace visitor records'),
        ('federale_politie_watchlist_2026.csv', '26.40 MB', 'Federal Police watchlist'),
        ('fod_financien_export.sql', '418.60 MB', 'Finance department database export'),
        ('ade_operations_2026.pdf', '42.80 MB', 'Special units operations summary'),
    ],
    'mx': [
        ('cisen_agent_roster.csv', '2.20 MB', 'National Intelligence Centre roster'),
        ('sedena_deployment_2027.pdf', '84.60 MB', 'National Defence deployment plan'),
        ('guardia_nacional_watchlist_2026.csv', '46.80 MB', 'National Guard watchlist'),
        ('palacio_nacional_visitor_logs.csv', '16.40 MB', 'National Palace visitor records'),
        ('sat_tax_export.sql', '842.20 MB', 'Tax administration database export'),
        ('fgr_investigations_2026.sql', '1.06 GB', 'Attorney General investigation database'),
    ],
    'ar': [
        ('csi_agent_roster.csv', '2.00 MB', 'Federal Intelligence Agency roster'),
        ('ejercito_deployment_2027.pdf', '72.80 MB', 'Army deployment plan'),
        ('casa_rosada_visitor_logs.csv', '14.60 MB', 'Casa Rosada visitor records'),
        ('policia_federal_watchlist_2026.csv', '38.20 MB', 'Federal Police watchlist'),
        ('afip_tax_export.sql', '712.40 MB', 'Tax agency database export'),
        ('armada_positions_2026.csv', '18.60 MB', 'Navy fleet positions'),
    ],
    'dk': [
        ('pet_agent_roster.csv', '1.10 MB', 'Security and Intelligence Service roster'),
        ('fe_operations_2026.pdf', '64.20 MB', 'Defence Intelligence operations summary'),
        ('forsvaret_deployment_2027.pdf', '54.60 MB', 'Danish Defence deployment plan'),
        ('christiansborg_visitor_logs.csv', '8.40 MB', 'Christiansborg visitor records'),
        ('politi_watchlist_2026.csv', '21.80 MB', 'Danish National Police watchlist'),
        ('skat_export.sql', '432.60 MB', 'Tax authority database export'),
    ],
    'gr': [
        ('eyp_agent_roster.csv', '1.60 MB', 'National Intelligence Service roster'),
        ('gen_deployment_2027.pdf', '68.40 MB', 'Hellenic Army deployment plan'),
        ('maximou_visitor_logs.csv', '9.80 MB', 'Maximos Mansion visitor records'),
        ('elliniki_astynomia_watchlist_2026.csv', '27.60 MB', 'Hellenic Police watchlist'),
        ('aade_tax_export.sql', '586.20 MB', 'Tax authority database export'),
        ('limes_operations_2026.pdf', '44.80 MB', 'Border surveillance operations summary'),
    ],
    'pt': [
        ('sis_agent_roster.csv', '1.20 MB', 'Information Service officer roster'),
        ('exercito_deployment_2027.pdf', '56.80 MB', 'Army deployment plan'),
        ('belem_visitor_logs.csv', '8.60 MB', 'Belem Palace visitor records'),
        ('psp_watchlist_2026.csv', '22.60 MB', 'Public Security Police watchlist'),
        ('autoridade_tributaria_export.sql', '462.40 MB', 'Tax authority database export'),
        ('pj_investigations_2026.sql', '684.20 MB', 'Judicial Police investigation database'),
    ],
    'ro': [
        ('sri_agent_roster.csv', '1.80 MB', 'Romanian Intelligence Service roster'),
        ('sie_operations_2026.pdf', '74.60 MB', 'Foreign Intelligence operations summary'),
        ('armata_deployment_2027.pdf', '68.20 MB', 'Army deployment plan'),
        ('cotroceni_visitor_logs.csv', '11.40 MB', 'Cotroceni Palace visitor records'),
        ('politia_watchlist_2026.csv', '31.80 MB', 'Romanian Police watchlist'),
        ('mfinante_export.sql', '564.60 MB', 'Ministry of Finance database export'),
    ],
    'cz': [
        ('bis_agent_roster.csv', '1.30 MB', 'Security Information Service roster'),
        ('vu_operations_2026.pdf', '66.40 MB', 'Military Intelligence operations summary'),
        ('armada_deployment_2027.pdf', '58.60 MB', 'Army of Czechia deployment plan'),
        ('prazsky_hrad_visitor_logs.csv', '9.60 MB', 'Prague Castle visitor records'),
        ('policie_watchlist_2026.csv', '23.40 MB', 'Police of Czechia watchlist'),
        ('financni_sprava_export.sql', '486.80 MB', 'Tax administration database export'),
    ],
    'id': [
        ('bin_agent_roster.csv', '2.40 MB', 'State Intelligence Agency roster'),
        ('tni_deployment_2027.pdf', '88.60 MB', 'National Armed Forces deployment plan'),
        ('istana_visitor_logs.csv', '14.20 MB', 'State Palace visitor records'),
        ('polri_watchlist_2026.csv', '48.60 MB', 'National Police watchlist'),
        ('djp_tax_export.sql', '912.40 MB', 'Tax office database export'),
        ('bssn_operations_2026.pdf', '52.80 MB', 'Cyber agency operations summary'),
    ],
    'ng': [
        ('dss_agent_roster.csv', '1.90 MB', 'State Services officer roster'),
        ('nia_operations_2026.pdf', '64.80 MB', 'National Intelligence Agency operations'),
        ('army_deployment_2027.pdf', '68.40 MB', 'Nigerian Army deployment plan'),
        ('asorock_visitor_logs.csv', '12.60 MB', 'Presidential villa visitor records'),
        ('npf_watchlist_2026.csv', '42.20 MB', 'Nigeria Police Force watchlist'),
        ('firs_tax_export.sql', '684.60 MB', 'Revenue Service database export'),
    ],
    'ke': [
        ('nis_agent_roster.csv', '1.60 MB', 'National Intelligence Service roster'),
        ('kdf_deployment_2027.pdf', '58.40 MB', 'Defence Forces deployment plan'),
        ('statehouse_visitor_logs.csv', '9.80 MB', 'State House visitor records'),
        ('police_watchlist_2026.csv', '29.60 MB', 'National Police Service watchlist'),
        ('kra_tax_export.sql', '512.40 MB', 'Revenue Authority database export'),
        ('atc_intercepts_2026.log', '1.24 GB', 'Communications intercept log'),
    ],
    'sa': [
        ('gip_agent_roster.csv', '1.40 MB', 'General Intelligence Presidency roster'),
        ('rsaf_deployment_2027.pdf', '82.60 MB', 'Royal Saudi Air Force deployment plan'),
        ('royal_court_visitor_logs.csv', '10.20 MB', 'Royal Court visitor records'),
        ('security_watchlist_2026.csv', '34.80 MB', 'State security watchlist'),
        ('zatca_tax_export.sql', '642.40 MB', 'Tax and customs database export'),
        ('nca_operations_2026.pdf', '48.60 MB', 'Cybersecurity authority operations summary'),
    ],
    'ae': [
        ('ssa_agent_roster.csv', '1.10 MB', 'State Security officer roster'),
        ('uaeaf_deployment_2027.pdf', '54.20 MB', 'Air Force deployment plan'),
        ('presidential_palace_visitor_logs.csv', '8.40 MB', 'Presidential Palace visitor records'),
        ('police_watchlist_2026.csv', '24.60 MB', 'Police watchlist export'),
        ('fca_tax_export.sql', '386.80 MB', 'Federal Tax Authority database export'),
        ('cyber_operations_2026.pdf', '42.40 MB', 'National cybersecurity operations summary'),
    ],
    'pk': [
        ('isi_agent_roster.csv', '2.20 MB', 'Inter-Services Intelligence roster'),
        ('pak_army_deployment_2027.pdf', '86.40 MB', 'Pakistan Army deployment plan'),
        ('pm_house_visitor_logs.csv', '12.80 MB', 'Prime Minister House visitor records'),
        ('police_watchlist_2026.csv', '38.60 MB', 'Police watchlist export'),
        ('fbr_tax_export.sql', '724.20 MB', 'Revenue database export'),
        ('navy_positions_2026.csv', '16.40 MB', 'Naval fleet positions'),
    ],
    'vn': [
        ('mps_agent_roster.csv', '2.00 MB', 'Public Security officer roster'),
        ('vpa_deployment_2027.pdf', '76.80 MB', 'People Armed Forces deployment plan'),
        ('presidential_palace_visitor_logs.csv', '11.60 MB', 'Presidential Palace visitor records'),
        ('police_watchlist_2026.csv', '36.40 MB', 'Police watchlist export'),
        ('tax_export.sql', '612.60 MB', 'Tax authority database export'),
        ('coast_guard_positions_2026.csv', '18.20 MB', 'Coast Guard vessel positions'),
    ],
    'nz': [
        ('nzsis_agent_roster.csv', '0.90 MB', 'Security Intelligence Service roster'),
        ('gcsb_operations_2026.pdf', '58.40 MB', 'Communications Security Bureau operations'),
        ('nzdf_deployment_2027.pdf', '46.80 MB', 'Defence Force deployment plan'),
        ('beehive_visitor_logs.csv', '7.20 MB', 'Beehive visitor records'),
        ('police_watchlist_2026.csv', '19.40 MB', 'New Zealand Police watchlist'),
        ('ird_tax_export.sql', '342.60 MB', 'Inland Revenue database export'),
    ],
    'ie': [
        ('g2_agent_roster.csv', '1.00 MB', 'Military Intelligence officer roster'),
        ('defence_forces_deployment_2027.pdf', '38.60 MB', 'Defence Forces deployment plan'),
        ('garda_watchlist_2026.csv', '22.40 MB', 'Garda Siochana watchlist'),
        ('dail_visitor_logs.csv', '6.80 MB', 'Leinster House visitor records'),
        ('revenue_tax_export.sql', '364.20 MB', 'Revenue Commissioners database export'),
        ('dfa_cables_2026.zip', '118.60 MB', 'Department of Foreign Affairs cable archive'),
    ],
    'default': [
        ('defence_deployment_plan_2027.pdf', '68.40 MB', 'Defence deployment plan'),
        ('intelligence_agent_roster.csv', '2.30 MB', 'Intelligence service personnel roster'),
        ('president_visitor_logs.csv', '16.80 MB', 'Presidential office visitor records'),
        ('police_watchlist_2026.csv', '29.40 MB', 'National police watchlist'),
        ('tax_database_export.sql.gz', '1.48 GB', 'National tax database export'),
        ('national_id_export.sql.gz', '2.06 GB', 'National identity registry export'),
        ('cabinet_minutes_2026.pdf', '84.20 MB', 'Cabinet meeting minutes, restricted'),
    ],
}

STATE = {
    'ip': DEFAULT_TARGET_IP,
    'host': DEFAULT_TARGET_HOST,
    'pwned': False,
    'wiped': False,
    'loot': None,
    'cred': None,
    'last_scan': None,
    'mode': None,
    'sessions': [],
    'history': [],
    'downloaded': [],
    'sess_seq': 0,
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


TUN_IP = '10.8.0.14'
WG_IP = '10.66.0.14'
PROXY_CHAIN = [
    {'ip': '185.244.25.61', 'cc': 'NL', 'city': 'Amsterdam', 'asn': 'AS9009 M247 Europe', 'rdns': 'edge-ams1.m247.net'},
    {'ip': '91.132.137.42', 'cc': 'DE', 'city': 'Frankfurt', 'asn': 'AS24940 Hetzner Online', 'rdns': 'static.42.137.132.91.clients.your-server.de'},
    {'ip': '138.199.21.17', 'cc': 'FR', 'city': 'Paris', 'asn': 'AS16276 OVH SAS', 'rdns': 'vps-21-17.ovh.net'},
    {'ip': '194.26.135.88', 'cc': 'SE', 'city': 'Stockholm', 'asn': 'AS51396 Pfcloud UG', 'rdns': 'host-88-135-26-194.pfcloud.net'},
]
MAC_VENDORS = [
    ('00:0C:29', 'VMware, Inc.'),
    ('00:50:56', 'VMware, Inc.'),
    ('00:1A:A1', 'Cisco Systems, Inc'),
    ('00:0C:41', 'Cisco-Linksys, LLC'),
    ('3C:97:0E', 'Intel Corporate'),
    ('A4:BB:6D', 'Intel Corporate'),
    ('00:14:22', 'Dell Inc.'),
    ('00:1F:29', 'Hewlett Packard'),
]
APT_PKGS = {
    'nmap': ('7.95+dfsg-1', '1,902 kB'),
    'hydra': ('9.5-2', '142 kB'),
    'sqlmap': ('1.9.2-1', '9,842 kB'),
    'metasploit-framework': ('6.4.57-0kali1', '412 MB'),
    'proxychains4': ('4.17-1', '38 kB'),
    'tor': ('0.4.8.13-1', '3,214 kB'),
    'gobuster': ('3.6-0kali1', '4,728 kB'),
    'nikto': ('2.5.0-0kali1', '428 kB'),
    'ffuf': ('2.1.0-0kali2', '3,816 kB'),
    'whatweb': ('0.5.5-0kali1', '1,984 kB'),
    'john': ('1.9.0+jumbo-1', '18.4 MB'),
    'hashcat': ('6.2.6-1', '24.8 MB'),
    'masscan': ('1.3.2-1', '512 kB'),
    'tcpdump': ('4.99.4-3', '486 kB'),
    'traceroute': ('2.1.1-1', '64 kB'),
    'netcat-traditional': ('1.10-48', '74 kB'),
    'dnsutils': ('9.18.28-1', '362 kB'),
    'nuclei': ('3.3.5-0kali1', '21.4 MB'),
    'exploitdb': ('2026122400', '42.1 MB'),
    'seclists': ('2026.3-0kali1', '88.4 MB'),
    'wireshark-common': ('4.2.2-1', '486 kB'),
    'curl': ('8.5.0-2', '448 kB'),
    'git': ('2.43.0-1', '8,420 kB'),
    'python3-pip': ('24.0+dfsg-1', '1,486 kB'),
}
APT_DEFAULT = ['nmap', 'hydra', 'sqlmap', 'metasploit-framework', 'proxychains4', 'tor', 'gobuster', 'ffuf', 'whatweb', 'nikto', 'john', 'hashcat']


def now_time_ms():
    t = time.time()
    return time.strftime('%H:%M:%S', time.localtime(t)) + f'.{int((t % 1) * 1000):03d}'


def day_key():
    return time.strftime('%Y%m%d')


def rand_chars(rng, chars, n):
    return ''.join(chars[int(rng.random() * len(chars))] for _ in range(n))


def bcrypt_hash(rng):
    return '$2y$10$' + rand_chars(rng, './ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789', 53)


def argon_hash(rng):
    b64 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
    return '$argon2id$v=19$m=65536,t=3,p=4$' + rand_chars(rng, b64, 22) + '$' + rand_chars(rng, b64, 43)


def rand_mac(rng):
    prefix, vendor = MAC_VENDORS[int(rng.random() * len(MAC_VENDORS))]
    tail = ':'.join(f'{int(rng.random() * 256):02X}' for _ in range(3))
    return f'{prefix}:{tail} ({vendor})'


def tz_offset():
    off = -time.timezone if not time.localtime().tm_isdst else -time.altzone
    sign = '+' if off >= 0 else '-'
    off = abs(off)
    return f'{sign}{off // 3600:02d}{(off % 3600) // 60:02d}'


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


def type_at(prompt, cmd, human=False):
    sys.stdout.write(prompt)
    sys.stdout.flush()

    def type_chars(text):
        for ch in text:
            sys.stdout.write(ch)
            sys.stdout.flush()
            wait(0.016 + random.random() * 0.05 + (0.03 if ch == ' ' else 0))
            if random.random() < 0.035:
                wait(0.16 + random.random() * 0.24)

    sp = cmd.find(' ')
    word = cmd if sp == -1 else cmd[:sp]
    if human and len(word) >= 4 and random.random() < 0.42:
        typo = word[:2] + word[3] + word[2] + word[4:]
        type_chars(typo)
        wait(0.24 + random.random() * 0.32)
        for _ in range(len(word) - 2):
            sys.stdout.write('\b \b')
            sys.stdout.flush()
            wait(0.055 + random.random() * 0.065)
        wait(0.12 + random.random() * 0.16)
        type_chars(cmd[2:])
    else:
        type_chars(cmd)
    sys.stdout.write('\n')
    sys.stdout.flush()
    wait(0.16 + random.random() * 0.16)


def scripted(cmd):
    print(kali_first(), flush=True)
    type_at(kali_sign(), cmd, human=True)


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
    seq = [i / steps for i in range(1, steps)] + [0.98] * 9 + [1.0]
    size_mb = total * 1.048576
    for idx, p in enumerate(seq):
        if p < 0.98:
            el = max(0.1, (p / 0.98) * seconds * 0.8)
            rate = size_mb * p / el
            eta = max(1, int(seconds - el))
            suffix = f' {rate:.1f} MB/s  ETA 0:{eta:02d}'
        elif p < 1.0:
            rate = 0.2 + random.random() * 0.3
            suffix = f' {rate:.1f} MB/s  stalled, retrying chunk {19470 + idx}...'
        else:
            suffix = ' 12.8 MB/s  ETA 0:00'
        text = f'{blue("[*]")} Downloaded {total * p:.2f} MiB of {label} ({p * 100:.1f}%)' + suffix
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
    STATE['cred'] = None
    STATE['last_scan'] = None
    STATE['sessions'] = []
    STATE['mode'] = None
    print(green('[+]') + f' target updated: {ip}  ({host})')

def cmd_recon():
    ip = STATE['ip']
    host = STATE['host']
    print(dim('[proxychains] config file found: /etc/proxychains4.conf'))
    wait(0.14 + random.random() * 0.16)
    print(dim('[proxychains] preloading /usr/lib/x86_64-linux-gnu/libproxychains.so.4'))
    print(dim('[proxychains] DLL init: proxychains-ng 4.17'))
    wait(0.24 + random.random() * 0.26)
    print(dim(f'[proxychains] Strict chain  ...  127.0.0.1:9050  ...  {PROXY_CHAIN[0]["ip"]}:443  ...  OK'))
    wait(0.48 + random.random() * 0.52)
    print(blue('[*]') + f' egress: tun0 {TUN_IP}/24  wg0 {WG_IP}/32  eth0 {LOCAL_IP}/24')
    wait(0.16 + random.random() * 0.14)
    print(blue('[*]') + f' route: {TUN_IP} -> ' + ' -> '.join(f'{h["ip"]} ({h["cc"]})' for h in PROXY_CHAIN) + f' -> {ip}')
    wait(0.62 + random.random() * 0.7)
    scripted(f'proxychains4 -q nmap -sS -sV -O -p- --min-rate 1500 {ip}')
    wait(0.38 + random.random() * 0.42)
    scan_host(ip, host)

def cmd_install(rest):
    raw = rest.split()
    if raw and raw[0].lower() in ('install', 'add'):
        raw = raw[1:]
    wanted = [w.lower() for w in raw if not w.startswith('-')]
    list_ = wanted or APT_DEFAULT
    pkgs = []
    missing = []
    for name in list_:
        if name in APT_PKGS:
            if name not in pkgs:
                pkgs.append(name)
        else:
            missing.append(name)
    scripted('sudo apt-get install -y ' + ' '.join(list_))
    print('Reading package lists... Done')
    wait(0.22 + random.random() * 0.26)
    print('Building dependency tree... Done')
    print('Reading state information... Done')
    wait(0.18 + random.random() * 0.22)
    for name in missing:
        print(red(f'E: Unable to locate package {name}'))
        matches = difflib.get_close_matches(name, list(APT_PKGS.keys()), n=1, cutoff=0.6)
        if not matches:
            for cand in APT_PKGS:
                if sorted(cand) == sorted(name):
                    matches = [cand]
                    break
        if matches:
            print(dim(f'[!] did you mean: {matches[0]} ?'))
        wait(0.12 + random.random() * 0.12)
    if not pkgs:
        return
    print('The following NEW packages will be installed:')
    print('  ' + ' '.join(pkgs))
    total_kb = 0.0
    for p in pkgs:
        size = APT_PKGS[p][1]
        val = float(size.split()[0].replace(',', ''))
        total_kb += val * 1024 if 'MB' in size else val
    total_str = f'{total_kb / 1024:.1f} MB' if total_kb > 1024 else f'{round(total_kb)} kB'
    print(f'0 upgraded, {len(pkgs)} newly installed, 0 to remove and 412 not upgraded.')
    print(f'Need to get {total_str} of archives.')
    print(f'After this operation, {total_kb / 1024 * 3.1:.0f} MB of additional disk space will be used.')
    wait(0.42 + random.random() * 0.42)
    for n, p in enumerate(pkgs, 1):
        ver, size = APT_PKGS[p]
        print(f'Get:{n} http://kali.download/kali kali-rolling/main amd64 {p} amd64 {ver} [{size}]')
        wait(0.14 + random.random() * 0.3)
        if p == 'metasploit-framework':
            print(yellow('[!]') + f' Warning: {p} is large, download may stall at 98%')
            wait(0.52 + random.random() * 0.4)
    secs = max(4, round(len(pkgs) * 1.7))
    print(f'Fetched {total_str} in {secs}s ({total_kb / 1024 / secs:.1f} MB/s)')
    wait(0.36 + random.random() * 0.32)
    print('Reading changelogs... Done')
    print('(Reading database ... 393412 files and directories currently installed.)')
    wait(0.36 + random.random() * 0.38)
    for p in pkgs:
        ver = APT_PKGS[p][0]
        print(f'Selecting previously unselected package {p}.')
        wait(0.09 + random.random() * 0.12)
        print(f'Preparing to unpack .../{p}_{ver}_amd64.deb ...')
        wait(0.09 + random.random() * 0.14)
        print(f'Unpacking {p} ({ver}) ...')
        wait(0.18 + random.random() * 0.26)
        print(f'Setting up {p} ({ver}) ...')
        wait(0.16 + random.random() * 0.26)
        if p == 'nmap':
            print(dim('update-alternatives: using /usr/bin/ncat to provide /usr/bin/nc (nc) in auto mode'))
        if p == 'metasploit-framework':
            print(dim('update-alternatives: using /usr/bin/msfconsole to provide /usr/bin/msfconsole (msfconsole) in auto mode'))
    print('Processing triggers for man-db (2.12.0-1) ...')
    wait(0.26 + random.random() * 0.28)
    print('Processing triggers for kali-menu (2026.3.1) ...')
    wait(0.22 + random.random() * 0.24)
    print(green('[+]') + f' installed: {", ".join(pkgs)}')
    print(dim('note: this is a simulation, no packages were installed'))
    print()


def cmd_breach():
    ip = STATE['ip']
    host = STATE['host']
    rng = random.Random(hash_str('breach:' + ip + ':' + day_key()))
    b1 = bcrypt_hash(rng)
    b2 = bcrypt_hash(rng)
    a1 = argon_hash(rng)
    tok1 = rand_chars(rng, '0123456789abcdef', 64)
    tok2 = rand_chars(rng, '0123456789abcdef', 64)
    sess_port = 48000 + int(rng.random() * 10000)
    prof = host_profile(ip)

    def ascii_table(headers, rows):
        widths = [max(len(str(h)), *(len(str(r[i])) for r in rows)) for i, h in enumerate(headers)]
        sep = '+' + '+'.join('-' * (w + 2) for w in widths) + '+'
        fmt = lambda r: '| ' + ' | '.join(str(c).ljust(widths[i]) for i, c in enumerate(r)) + ' |'
        return [sep, fmt(headers), sep] + [fmt(r) for r in rows] + [sep]

    scripted(f'proxychains4 -q sqlmap -u "http://{ip}/login.php" --data "user=admin&pass=test" --dbs --batch --level=3 --risk=2')
    print()
    print(cyan('        ___'))
    print(cyan('       __H__'))
    print(cyan(' ___ ___[)]_____ ___ ___  {1.9.2#stable}'))
    print(cyan("|_ -| . [,]     | .'| . |"))
    print(cyan('|___|_  ["]_|_|_|__,|  _|'))
    print(cyan('      |_|V...       |_|   https://sqlmap.org'))
    wait(0.26 + random.random() * 0.3)
    print(dim('[!] legal disclaimer: Usage of sqlmap for attacking targets without prior mutual consent is illegal.'))
    wait(0.24 + random.random() * 0.26)
    print(green('[*]') + f' starting @ {now_time()} /{date_slash()}/')
    wait(0.38 + random.random() * 0.42)

    def slog(level, text, ms=0.15):
        if level == 'INFO':
            tag = green('INFO')
        elif level == 'WARNING':
            tag = yellow('WARNING')
        else:
            tag = red('CRITICAL')
        print(f'[{now_time_ms()}] [{tag}] {text}')
        wait(ms + random.random() * 0.19)

    slog('INFO', 'testing connection to the target URL')
    slog('INFO', "testing if POST parameter 'user' is dynamic")
    slog('WARNING', "POST parameter 'user' does not appear to be dynamic", 0.22)
    print(yellow('[!]') + ' connection timed out, retrying in 2s ...')
    wait(1.7 + random.random() * 0.6)
    slog('INFO', "POST parameter 'user' appears to be 'MySQL >= 5.0.12 AND time-based blind' injectable", 0.3)
    slog('INFO', "testing if POST parameter 'pass' is dynamic")
    slog('INFO', "POST parameter 'pass' appears to be 'MySQL >= 5.0.12 AND time-based blind' injectable", 0.28)
    slog('INFO', 'checking if the injection point on POST parameter is a false positive')
    print(yellow('[!]') + ' Warning: rate limit detected by WAF (HTTP 429), backing off 2s')
    wait(1.5 + random.random() * 0.5)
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
    wait(0.36 + random.random() * 0.38)
    slog('INFO', 'the back-end DBMS is MySQL', 0.17)
    print(f'web server operating system: Linux {prof["os_name"]} ({prof["codename"]})')
    print(f'web application technology: {prof["web_short"]}, {prof["php"].replace("PHP/", "PHP ")}')
    print(f'back-end DBMS: {prof["dbms"]}')
    wait(0.24 + random.random() * 0.28)
    slog('INFO', 'fetching database names', 0.3)
    print('available databases [5]:')
    for db in ['information_schema', 'mysql', 'performance_schema', 'sys']:
        print(green('[*]') + f' {db}')
    print(green('[*]') + ' ' + bold('nexus_prod'))
    wait(0.42 + random.random() * 0.42)
    slog('INFO', "fetching tables for database 'nexus_prod'", 0.26)
    print('Database: nexus_prod')
    print('[7 tables]')
    for name in ['api_tokens', 'orders', 'payments', 'sessions', 'users', 'audit_log', 'schema_migrations']:
        print(f'| {name:<17} |')
    wait(0.42 + random.random() * 0.42)
    slog('INFO', "fetching columns for table 'users' in database 'nexus_prod'", 0.26)
    print('Database: nexus_prod')
    print('Table: users')
    print('[3 entries]')
    for line_ in ascii_table(['id', 'username', 'password_hash', 'role'], [
        (1, 'admin', b1, 'administrator'),
        (7, 'deploy', a1, 'operator'),
        (12, 'backup', b2, 'service'),
    ]):
        print(line_)
        wait(0.07 + random.random() * 0.09)
    wait(0.48 + random.random() * 0.46)
    slog('INFO', "fetching columns for table 'sessions' in database 'nexus_prod'", 0.24)
    print('Database: nexus_prod')
    print('Table: sessions')
    print('[2 entries]')
    for line_ in ascii_table(['id', 'user_id', 'session_token', 'ip_addr', 'expires_at'], [
        (4181, 1, tok1, '10.10.14.88', '2027-01-07 09:14:22'),
        (4196, 7, tok2, '10.10.14.31', '2027-01-07 11:02:47'),
    ]):
        print(line_)
        wait(0.07 + random.random() * 0.09)
    wait(0.46 + random.random() * 0.42)
    slog('INFO', "fetching columns for table 'orders' in database 'nexus_prod'", 0.24)
    print('Database: nexus_prod')
    print('Table: orders')
    print('[4 entries]')
    for line_ in ascii_table(['order_id', 'user_id', 'item', 'total_usd', 'status', 'created_at'], [
        ('ORD-88214', 1, 'Nexus Pro Annual', '1188.00', 'paid', '2026-12-19 14:22:08'),
        ('ORD-88219', 7, 'Nexus API Tier 3', '540.00', 'paid', '2026-12-20 08:41:55'),
        ('ORD-88226', 12, 'Nexus Backup Addon', '96.00', 'pending', '2026-12-22 17:03:19'),
        ('ORD-88231', 1, 'Nexus Pro Monthly', '99.00', 'refunded', '2026-12-23 21:16:40'),
    ]):
        print(line_)
        wait(0.07 + random.random() * 0.09)
    wait(0.52 + random.random() * 0.48)
    slog('WARNING', 'unable to flush output buffer, retrying in 2s', 1.8)
    slog('INFO', f"fetched data logged to text files under '/root/.local/share/sqlmap/output/{ip}'", 0.26)
    print()
    print(green('[*]') + f' ending @ {now_time()} /{date_slash()}/')
    print()
    wait(0.68 + random.random() * 0.52)

    scripted(f'hydra -V -l admin -P /usr/share/wordlists/rockyou.txt -t 4 -o /root/.hydra/ssh.log ssh://{ip}')
    print(cyan('Hydra v9.5 (c) 2023 by van Hauser/THC & David Maciejak - Please do not use in military or secret service organizations, or for illegal purposes (this is non-binding, these *** ignore laws and ethics anyway).'))
    print()
    wait(0.26 + random.random() * 0.32)
    print(f'Hydra (https://github.com/vanhauser-thc/thc-hydra) starting at {now_date()}:{now_time()[6:]}')
    print(yellow('[WARNING] Restorefile (you have 10 seconds to abort... (use option -I to skip waiting)) from a previous session found, to prevent overwriting, ./hydra.restore'))
    wait(1.3 + random.random() * 0.7)
    print('[DATA] max 4 tasks per 1 server, overall 4 tasks, 14344399 login tries (l:1/p:14344399), ~3586100 tries per task')
    print(f'[DATA] attacking ssh://{ip}:22/')
    wait(0.52 + random.random() * 0.48)
    attempts = ['123456', 'password', 'admin123', 'qwerty', 'letmein', 'nexus2025', 'Welcome1', 'admin@123']
    n = 0
    for pw in attempts:
        n += 8 + int(rng.random() * 35)
        print(dim(f'[ATTEMPT] target {ip} - login: "admin" - pass: "{pw}" - {n} of 14344399'))
        wait(0.16 + random.random() * 0.26)
        if pw == 'qwerty':
            print(yellow('[STATUS] 124.00 tries/min, 124 tries in 00:01h, 14344275 to do in 1927:08h, 4 active'))
            wait(0.62 + random.random() * 0.52)
        if pw == 'letmein':
            print(red(f'[ERROR] could not connect to {ip}:22 - Connection refused, retrying in 2s'))
            wait(1.7 + random.random() * 0.6)
    print(yellow('[STATUS] 612.00 tries/min, 612 tries in 00:02h, 14343787 to do in 390:37h, 4 active'))
    wait(0.82 + random.random() * 0.72)
    print(green('[22][ssh]') + f' host: {ip}   login: ' + bold('admin') + '   password: ' + bold('N3xus@2026!'))
    wait(0.62 + random.random() * 0.52)
    print(green('1 of 1 target successfully completed, 1 valid password found'))
    STATE['cred'] = {'user': 'admin', 'password': 'N3xus@2026!'}
    print(f'Hydra (https://github.com/vanhauser-thc/thc-hydra) finished at {now_date()}')
    print('[INFO] session log saved to /root/.hydra/ssh.log')
    print()
    wait(0.72 + random.random() * 0.56)

    scripted('msfconsole -q')
    print(cyan('       =[ metasploit v6.4.57-dev                          ]'))
    print(cyan('+ -- --=[ 2503 exploits - 1289 auxiliary - 432 post       ]'))
    print(cyan('+ -- --=[ 1461 payloads - 47 encoders - 11 nops           ]'))
    print(cyan('+ -- --=[ 9 evasion                                       ]'))
    print()
    wait(0.52 + random.random() * 0.48)
    msf = cyan('msf6 >') + ' '
    sf = cyan('msf6 exploit(linux/http/nexus_upload_rce) >') + ' '
    print(msf + 'use exploit/linux/http/nexus_upload_rce')
    wait(0.32 + random.random() * 0.26)
    print(blue('[*]') + ' No payload configured, defaulting to cmd/unix/python/meterpreter/reverse_tcp')
    wait(0.22 + random.random() * 0.24)
    print(sf + f'set RHOSTS {ip}')
    print(f'RHOSTS => {ip}')
    wait(0.18 + random.random() * 0.18)
    print(sf + 'set RPORT 8080')
    print('RPORT => 8080')
    wait(0.18 + random.random() * 0.18)
    print(sf + f'set LHOST {TUN_IP}')
    print(f'LHOST => {TUN_IP}')
    wait(0.18 + random.random() * 0.18)
    print(sf + 'set LPORT 4444')
    print('LPORT => 4444')
    wait(0.24 + random.random() * 0.22)
    print(sf + 'check')
    print()
    wait(0.78 + random.random() * 0.68)
    print(blue('[*]') + f' {ip}:8080 - checking target ...')
    wait(0.92 + random.random() * 0.82)
    print(green('[+]') + ' The target appears to be vulnerable. Nexus Upload 4.2.1 detected.')
    wait(0.46 + random.random() * 0.42)
    print(sf + 'exploit')
    wait(0.28 + random.random() * 0.22)
    print(yellow('[!]') + ' Warning: LHOST is a VPN address (tun0), handler will bind on 10.8.0.14')
    wait(0.34 + random.random() * 0.26)
    print(blue('[*]') + f' Started reverse TCP handler on {TUN_IP}:4444')
    wait(0.42 + random.random() * 0.32)
    print(blue('[*]') + ' Running automatic check ("set AutoCheck false" to disable)')
    wait(0.48 + random.random() * 0.42)
    print(green('[+]') + ' The target is vulnerable.')
    print(blue('[*]') + ' Uploading payload to /uploads/tmp_8f3a2c.jsp ...')
    wait(0.68 + random.random() * 0.52)
    print(yellow('[!]') + f' connection timed out on {ip}:8080, retrying in 2s ...')
    wait(1.7 + random.random() * 0.7)
    print(blue('[*]') + ' Triggering payload...')
    wait(0.54 + random.random() * 0.44)
    print(blue('[*]') + f' Sending stage (24772 bytes) to {ip}')
    wait(0.82 + random.random() * 0.54)
    print(blue('[*]') + f' Meterpreter session 1 opened ({TUN_IP}:4444 -> {ip}:{sess_port}) at {now_date()}:{now_time()[6:]} {tz_offset()}')
    STATE['pwned'] = True
    print()
    wait(0.42 + random.random() * 0.32)

    mp = red('meterpreter >') + ' '
    type_at(mp, 'getuid')
    print('Server username: www-data')
    wait(0.32 + random.random() * 0.26)
    type_at(mp, 'getsystem')
    print('...got system via technique 1 (Named Pipe Impersonation (In Memory/Admin)).')
    wait(0.36 + random.random() * 0.28)
    type_at(mp, 'getuid')
    print('Server username: root')
    wait(0.28 + random.random() * 0.22)
    type_at(mp, 'sysinfo')
    print(f'Computer        : {host}')
    print(f'OS              : {prof["os_name"]} (Linux {prof["kernel"]})')
    print('Architecture    : x64')
    print('Language        : en_US')
    print('Domain          : WORKGROUP')
    print('Logged On Users : 3')
    print('Meterpreter     : python/linux')
    wait(0.36 + random.random() * 0.3)
    type_at(mp, 'hashdump')
    print('admin:$6$tK9xQ2mR$Yb8xQ2vN5cJ7wK1pD4sA6fG9hM3zC0eR7uT2iO5pL8kF1nX:1000:1000:admin:/home/admin:/bin/bash')
    print('deploy:$6$pW4mR7vT$9cK2xL5nQ8wJ3fH6dA1sG4zB7vC0eM9uR2tY5iP8oN1kD:1001:1001:deploy:/home/deploy:/bin/bash')
    print('backup:$6$zL2cV8nB$3fH6dA1sG4zB7vC0eM9uR2tY5iP8oN1kD4wJ7fH6dA1sG:1002:1002:backup:/home/backup:/usr/sbin/nologin')
    wait(0.52 + random.random() * 0.42)
    type_at(mp, 'download /srv/backup/nexus_prod_2026.sql.gz /root/loot/')
    print(blue('[*]') + ' Downloading: /srv/backup/nexus_prod_2026.sql.gz -> /root/loot/nexus_prod_2026.sql.gz')
    download_progress(LOOT_MIB, 4.6, '1.20 GiB')
    wait(0.2)
    print(green('[+]') + ' download   : /srv/backup/nexus_prod_2026.sql.gz -> /root/loot/nexus_prod_2026.sql.gz')
    print()
    wait(0.36 + random.random() * 0.3)

    type_at(mp, 'shell')
    print('Process 48213 created.')
    print('Channel 1 created.')
    wait(0.52 + random.random() * 0.36)
    print()
    print_banner()
    print(green('[+]') + f' root shell established on {host} ({ip})')
    print(green('[+]') + ' 1.20 GiB exfiltrated to /root/loot/nexus_prod_2026.sql.gz')
    print()
    wait(0.68 + random.random() * 0.42)

    sh = green(f'root@{host}') + ':' + blue('~') + red('#') + ' '
    type_at(sh, 'id')
    print('uid=0(root) gid=0(root) groups=0(root)')
    wait(0.38 + random.random() * 0.3)
    type_at(sh, 'exit')
    wait(0.24 + random.random() * 0.2)
    type_at(mp, 'exit')
    print(blue('[*]') + ' Shutting down session 1 ...')
    wait(0.38 + random.random() * 0.26)
    print(blue('[*]') + f' {ip} - Meterpreter session 1 closed.  Reason: User exit')
    wait(0.3 + random.random() * 0.24)
    print(sf + 'exit')
    wait(0.32 + random.random() * 0.26)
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
    print(green('[+]') + ' /root/loot                     removed' + (f' ({len(STATE["loot"]["items"])} files)' if STATE['loot'] else ' (1.20 GiB)'))
    STATE['loot'] = None
    wait(0.2)
    print(yellow('[!]') + ' journald rotated /var/log/syslog during overwrite, retrying in 2s ...')
    wait(1.5 + random.random() * 0.5)
    print(green('[+]') + ' shell history                  cleared')
    STATE['history'].clear()
    STATE['downloaded'] = []
    wait(0.22)
    print(bold('[blackout]') + f' 13 artifacts erased, 74.9 MB overwritten, 0 errors, {now_time()}')
    STATE['wiped'] = True
    print()
    wait(0.35)


def cmd_demo():
    cmd_recon()
    wait(2.4 + random.random() * 1.6)
    cmd_breach()
    wait(2.4 + random.random() * 1.6)
    cmd_wipe()

def cmd_status():
    print(cyan('opstat 2.0') + ' - operation summary')
    wait(0.18)
    print(f'  target    {STATE["ip"]}  ({STATE["host"]})')
    last = STATE.get('last_scan')
    if last and last.get('ip') == STATE['ip']:
        if not last.get('up'):
            svc = dim('unreachable (host seems down)')
        elif last.get('ports'):
            svc = ', '.join(p[0].split('/')[0] for p in last['ports'])
        else:
            svc = dim('none')
    elif not is_private_ip(STATE['ip']):
        svc = dim('unreachable')
    else:
        svc = dim('none (run recon)')
    print(f'  services  {svc}')
    print(f'  tunnel    tun0 {TUN_IP} (wg0 {WG_IP}) -> {len(PROXY_CHAIN)} proxy hops (' + '/'.join(h['cc'] for h in PROXY_CHAIN) + ')')
    if STATE['pwned']:
        vec = 'sqlhammer -> keyhydra -> shellforge'
    elif last and last.get('ports'):
        vec = 'ghostrecon (recon only)'
    else:
        vec = dim('none')
    print(f'  vector    {vec}')
    sess = active_session()
    if sess:
        if sess.get('type') == 'meterpreter':
            stext = f'meterpreter {sess["id"]} - {sess.get("lhost", TUN_IP)}:{sess.get("lport", "4444")} -> {sess["ip"]}:{sess["port"]}'
        else:
            stext = f'ssh {sess.get("info", "admin@" + STATE["host"])}'
    else:
        stext = dim('none')
    print(f'  session   {stext}')
    access = green('root (uid=0)') if STATE['pwned'] else dim('none')
    if STATE['loot'] and STATE['loot'].get('items'):
        loot = f'/root/loot/{len(STATE["loot"]["items"])} files ({STATE["loot"]["domain"]})'
    elif STATE['pwned']:
        loot = '/root/loot/nexus_prod_2026.sql.gz   1.20 GiB'
    else:
        loot = dim('none')
    if STATE.get('downloaded'):
        loot = loot + f'  +{len(STATE["downloaded"])} downloaded'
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

def lookup_site(domain):
    parts = domain.split('.')
    for i in range(len(parts) - 1):
        name = '.'.join(parts[i:])
        entry = SITE_CATALOG.get(ALIASES.get(name, name))
        if entry:
            return {'cat': entry[0], 'brand': entry[1], 'title': entry[2], 'files': entry[3]}
    known = None
    for i in range(len(parts) - 1):
        name = '.'.join(parts[i:])
        if name in GOV_BRANDS:
            known = GOV_BRANDS[name]
            break
    if known:
        region = known[2] if len(known) > 2 else 'us'
        return {'cat': 'gov', 'brand': known[0], 'title': known[1], 'files': GOV_FILES.get(region, GOV_FILES['default'])}
    zone_region = None
    for zone, region in GOV_ZONES:
        if domain.endswith(zone):
            zone_region = region
            break
    if zone_region:
        label = parts[0]
        brand = label[:1].upper() + label[1:]
        title = f'{brand} | Official Government Portal'
        return {'cat': 'gov', 'brand': brand, 'title': title, 'files': GOV_FILES.get(zone_region, GOV_FILES['default'])}
    return None


def gov_body(name, subject, org):
    return '\n'.join([
        'TOP SECRET // NOFORN',
        f'{org} // GOVERNMENT ARCHIVE',
        '',
        f'DOCUMENT: {name}',
        f'SUBJECT: {subject}',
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
    ])


DISTROS = [
    {'name': 'Ubuntu 22.04', 'codename': 'jammy', 'kernel': '5.15.0-91-generic', 'running': 'Linux 4.X|5.X', 'cpe': 'cpe:/o:linux:linux_kernel:4 cpe:/o:linux:linux_kernel:5', 'details': 'Linux 4.15 - 5.15', 'service': 'OS: Linux; CPE: cpe:/o:linux:linux_kernel', 'ssh': 'OpenSSH 8.9p1 Ubuntu 3ubuntu0.6 (Ubuntu Linux; protocol 2.0)', 'ssh_ver': '8.9p1'},
    {'name': 'Ubuntu 20.04', 'codename': 'focal', 'kernel': '5.4.0-176-generic', 'running': 'Linux 4.X|5.X', 'cpe': 'cpe:/o:linux:linux_kernel:5', 'details': 'Linux 5.4.0 - 5.15.0', 'service': 'OS: Linux; CPE: cpe:/o:linux:linux_kernel', 'ssh': 'OpenSSH 8.2p1 Ubuntu 4ubuntu0.11 (Ubuntu Linux; protocol 2.0)', 'ssh_ver': '8.2p1'},
    {'name': 'Ubuntu 24.04', 'codename': 'noble', 'kernel': '6.8.0-45-generic', 'running': 'Linux 6.X', 'cpe': 'cpe:/o:linux:linux_kernel:6', 'details': 'Linux 6.8.0 - 6.11.0', 'service': 'OS: Linux; CPE: cpe:/o:linux:linux_kernel', 'ssh': 'OpenSSH 9.6p1 Ubuntu 3ubuntu13.5 (Ubuntu Linux; protocol 2.0)', 'ssh_ver': '9.6p1'},
    {'name': 'Debian 12', 'codename': 'bookworm', 'kernel': '6.1.0-25-amd64', 'running': 'Linux 5.X|6.X', 'cpe': 'cpe:/o:linux:linux_kernel:6', 'details': 'Linux 6.1.0 - 6.12.0', 'service': 'OS: Linux; CPE: cpe:/o:linux:linux_kernel', 'ssh': 'OpenSSH 9.2p1 Debian 2+deb12u3 (protocol 2.0)', 'ssh_ver': '9.2p1'},
    {'name': 'Debian 11', 'codename': 'bullseye', 'kernel': '5.10.0-32-amd64', 'running': 'Linux 4.X|5.X', 'cpe': 'cpe:/o:linux:linux_kernel:5', 'details': 'Linux 5.10.0 - 5.15.0', 'service': 'OS: Linux; CPE: cpe:/o:linux:linux_kernel', 'ssh': 'OpenSSH 8.4p1 Debian 5+deb11u3 (protocol 2.0)', 'ssh_ver': '8.4p1'},
    {'name': 'Rocky Linux 9.4', 'codename': 'Blue Onyx', 'kernel': '5.14.0-427.13.1.el9_4.x86_64', 'running': 'Linux 5.X', 'cpe': 'cpe:/o:rocky:rocky_linux:9', 'details': 'Linux 5.14.0 - 5.14.0', 'service': 'OS: Linux; CPE: cpe:/o:rocky:rocky_linux:9', 'ssh': 'OpenSSH 8.7 (protocol 2.0)', 'ssh_ver': '8.7'},
]
WEB_SERVERS = [
    {'nmap': 'nginx 1.18.0 (Ubuntu)', 'http': 'nginx/1.18.0 (Ubuntu)', 'short': 'nginx 1.18.0', 'php': 'PHP/8.1.2', 'php_ver': '8.1.2'},
    {'nmap': 'nginx 1.24.0 (Ubuntu)', 'http': 'nginx/1.24.0 (Ubuntu)', 'short': 'nginx 1.24.0', 'php': 'PHP/8.2.13', 'php_ver': '8.2.13'},
    {'nmap': 'Apache/2.4.52 (Ubuntu)', 'http': 'Apache/2.4.52 (Ubuntu)', 'short': 'Apache 2.4.52', 'php': 'PHP/8.1.2', 'php_ver': '8.1.2'},
    {'nmap': 'Apache/2.4.58 (Ubuntu)', 'http': 'Apache/2.4.58 (Ubuntu)', 'short': 'Apache 2.4.58', 'php': 'PHP/8.3.2', 'php_ver': '8.3.2'},
]
MYSQL_VARIANTS = [
    {'banner': 'MySQL 8.0.35', 'ver': '8.0.35', 'dbms': 'MySQL >= 8.0.35'},
    {'banner': 'MariaDB 10.11.6', 'ver': '10.11.6', 'dbms': 'MariaDB >= 10.11.6'},
]
SERVICE_POOL = [
    ('25/tcp', 'smtp', 'Postfix smtpd'),
    ('8080/tcp', 'http-proxy', 'Squid 5.7'),
    ('5432/tcp', 'postgresql', 'PostgreSQL 15.4'),
    ('6379/tcp', 'redis', 'Redis 7.0.15'),
    ('27017/tcp', 'mongodb', 'MongoDB 6.0.12'),
    ('21/tcp', 'ftp', 'vsftpd 3.0.5'),
    ('53/tcp', 'domain', 'ISC BIND 9.18.24'),
    ('143/tcp', 'imap', 'Dovecot imapd'),
    ('993/tcp', 'imaps', 'Dovecot imapd (SSL)'),
    ('5900/tcp', 'vnc', 'VNC (protocol 3.8)'),
    ('9200/tcp', 'http', 'Elasticsearch 8.12.2 REST API'),
    ('11211/tcp', 'memcache', 'Memcached 1.6.18'),
]
PORT_SERVICES = {
    21: 'ftp', 22: 'ssh', 25: 'smtp', 53: 'domain', 80: 'http', 143: 'imap', 443: 'https',
    993: 'imaps', 3306: 'mysql', 5432: 'postgresql', 5900: 'vnc', 6379: 'redis', 8080: 'http-proxy',
    8443: 'https', 9200: 'http', 11211: 'memcache', 27017: 'mongodb',
}


def is_private_ip(ip):
    try:
        p = [int(x) for x in ip.split('.')]
    except Exception:
        return False
    if len(p) != 4 or any(x < 0 or x > 255 for x in p):
        return False
    if p[0] == 10:
        return True
    if p[0] == 172 and 16 <= p[1] <= 31:
        return True
    if p[0] == 192 and p[1] == 168:
        return True
    return False


def port_num(label):
    return int(label.split('/')[0])


def host_profile(ip):
    if ip == DEFAULT_TARGET_IP:
        d = DISTROS[0]
        w = WEB_SERVERS[0]
        m = MYSQL_VARIANTS[0]
        return {
            'ip': ip, 'private': True, 'os_name': d['name'], 'codename': d['codename'], 'kernel': d['kernel'],
            'running': d['running'], 'cpe': d['cpe'], 'details': d['details'], 'service': d['service'],
            'ssh': d['ssh'], 'ssh_ver': d['ssh_ver'], 'web_nmap': w['nmap'], 'web_http': w['http'],
            'web_short': w['short'], 'php': w['php'], 'php_ver': w['php_ver'], 'mysql_banner': m['banner'],
            'mysql_ver': m['ver'], 'dbms': m['dbms'],
            'ports': [
                ('22/tcp', 'ssh', d['ssh']),
                ('25/tcp', 'smtp', 'Postfix smtpd'),
                ('80/tcp', 'http', w['nmap']),
                ('443/tcp', 'ssl/http', w['nmap']),
                ('3306/tcp', 'mysql', m['banner']),
                ('8080/tcp', 'http-proxy', 'Squid 5.7'),
            ],
        }
    if not is_private_ip(ip):
        return {'ip': ip, 'private': False, 'ports': []}
    rng = random.Random(hash_str('host:' + ip))
    d = DISTROS[int(rng.random() * len(DISTROS))]
    w = WEB_SERVERS[int(rng.random() * len(WEB_SERVERS))]
    m = MYSQL_VARIANTS[int(rng.random() * len(MYSQL_VARIANTS))]
    choice = [[80, 443], [80, 443], [80], [443], [80, 443, 8080], [443, 8443], [80, 443, 8443]][int(rng.random() * 7)]
    rows = {'22': ('22/tcp', 'ssh', d['ssh'])}
    for p in choice:
        if p == 443:
            rows['443'] = ('443/tcp', 'ssl/http', w['nmap'])
        elif p == 8443:
            rows['8443'] = ('8443/tcp', 'ssl/http', w['nmap'])
        else:
            rows[str(p)] = (f'{p}/tcp', 'http', w['nmap'])
    used = {int(k) for k in rows}
    pool = [row for row in SERVICE_POOL if port_num(row[0]) not in used] + [('3306/tcp', 'mysql', m['banner'])]
    pool = [row for row in pool if port_num(row[0]) not in used]
    k = 4 + int(rng.random() * 4)
    for _ in range(min(k, len(pool))):
        row = pool.pop(int(rng.random() * len(pool)))
        rows[str(port_num(row[0]))] = row
    ports = [rows[key] for key in sorted(rows, key=lambda x: int(x))]
    return {
        'ip': ip, 'private': True, 'os_name': d['name'], 'codename': d['codename'], 'kernel': d['kernel'],
        'running': d['running'], 'cpe': d['cpe'], 'details': d['details'], 'service': d['service'],
        'ssh': d['ssh'], 'ssh_ver': d['ssh_ver'], 'web_nmap': w['nmap'], 'web_http': w['http'],
        'web_short': w['short'], 'php': w['php'], 'php_ver': w['php_ver'], 'mysql_banner': m['banner'],
        'mysql_ver': m['ver'], 'dbms': m['dbms'], 'ports': ports,
    }


def traceroute_lines(ip, host):
    return [
        ' 1  _gateway (10.8.0.1)  0.842 ms  0.791 ms  0.770 ms',
        ' 2  edge-ams1.m247.net (185.244.25.1) [Amsterdam, NL - AS9009 M247]  12.41 ms  12.38 ms  12.44 ms',
        f' 3  {PROXY_CHAIN[1]["rdns"]} ({PROXY_CHAIN[1]["ip"]}) [{PROXY_CHAIN[1]["city"]}, {PROXY_CHAIN[1]["cc"]} - {PROXY_CHAIN[1]["asn"]}]  18.27 ms  18.31 ms  18.22 ms',
        f' 4  {PROXY_CHAIN[2]["rdns"]} ({PROXY_CHAIN[2]["ip"]}) [{PROXY_CHAIN[2]["city"]}, {PROXY_CHAIN[2]["cc"]} - {PROXY_CHAIN[2]["asn"]}]  24.86 ms  24.71 ms  24.90 ms',
        f' 5  {PROXY_CHAIN[3]["rdns"]} ({PROXY_CHAIN[3]["ip"]}) [{PROXY_CHAIN[3]["city"]}, {PROXY_CHAIN[3]["cc"]} - {PROXY_CHAIN[3]["asn"]}]  27.42 ms  27.38 ms  27.51 ms',
        ' 6  * * *',
        f' 7  {host} ({ip})  41.22 ms  41.08 ms  40.97 ms',
    ]


def print_nmap_usage():
    print('Nmap 7.95 ( https://nmap.org )')
    print('Usage: nmap [Scan Type(s)] [Options] {target specification}')
    print('TARGET SPECIFICATION:')
    print('  Can pass hostnames, IP addresses, networks, etc.')
    print('SCAN TECHNIQUES:')
    print('  -sS/sT/sA/sW/sM: TCP SYN/Connect()/ACK/Window/Maimon scans')
    print('  -sV: Probe open ports to determine service/version info')
    print('  -sC: equivalent to --script=default')
    print('PORT SPECIFICATION AND SCAN ORDER:')
    print('  -p <port ranges>: Only scan specified ports')
    print('  -F: Fast mode - Scan fewer ports than the default scan')
    print('TIMING AND PERFORMANCE:')
    print('  -T<0-5>: Set timing template (higher is faster)')
    print('  --min-rate <number>: Send packets no slower than <number> per second')
    print('OUTPUT:')
    print('  -oN/-oX <file>: Output scan in normal/XML format')
    print('MISC:')
    print('  -Pn: Treat all hosts as online -- skip host discovery')
    print('  -O: Enable OS detection')
    print('  -A: Enable OS detection, version detection, script scanning, and traceroute')
    print('  -v: Increase verbosity level')


def parse_port_spec(spec):
    ports = set()
    for part in spec.split(','):
        part = part.strip()
        if not part:
            continue
        if '-' in part:
            a, b = part.split('-', 1)
            if not a.isdigit() or not b.isdigit():
                raise ValueError(spec)
            a = int(a)
            b = int(b)
            if a < 1 or b > 65535 or a > b:
                raise ValueError(spec)
            ports.update(range(a, b + 1))
        else:
            if not part.isdigit():
                raise ValueError(spec)
            v = int(part)
            if v < 1 or v > 65535:
                raise ValueError(spec)
            ports.add(v)
    return ports


def scan_host(ip, host, port_filter=None, pn=False, speed=1.0):
    prof = host_profile(ip)
    rng = random.Random(hash_str('recon:' + ip + ':' + day_key()))
    lat = f'{0.028 + rng.random() * 0.05:.3f}'
    mac = rand_mac(rng)
    scan_secs = f'{31 + rng.random() * 19:.2f}'

    def w(t):
        wait(t * speed)

    print(f'Starting Nmap 7.95 ( https://nmap.org ) at {now_date()} {tz_name()}')
    w(0.5 + random.random() * 0.6)
    print(blue('[ * ]') + f' 8.31% done; ETC: {now_time()} (0:00:24 remaining)')
    w(0.7 + random.random() * 0.9)
    if not prof['private']:
        if pn:
            w(0.62 + random.random() * 0.8)
            print(blue('[ * ]') + f' 47.62% done; ETC: {now_time()} (0:00:13 remaining)')
            w(0.42)
            print(blue('[ * ]') + ' 96.15% done; ETC: 0:00:02 (0:00:01 remaining)')
            w(0.78 + random.random() * 0.9)
            print(f'Completed SYN Stealth Scan at {now_time()}, {scan_secs}s elapsed (65535 total ports)')
            print(f'Initiating Service scan at {now_time()}')
            w(0.4)
            print()
            print(f'Nmap scan report for {ip}')
            print('Host is up.')
            print(f'All 1000 scanned ports on {ip} are in ignored states.')
            print('Not shown: 1000 filtered tcp ports (no-response)')
            print()
            print('Nmap done: 1 IP address (1 host up) scanned in 3.12 seconds')
        else:
            w(0.62 + random.random() * 0.8)
            print(blue('[ * ]') + ' 96.15% done; ETC: 0:00:02 (0:00:01 remaining)')
            w(0.78 + random.random() * 0.9)
            print(f'Completed SYN Stealth Scan at {now_time()}, {scan_secs}s elapsed (65535 total ports)')
            w(0.24 + random.random() * 0.32)
            print()
            print(white('Note: Host seems down. If it is really up, but blocking our ping probes, try -Pn'))
            print()
            print('Nmap done: 1 IP address (0 hosts up) scanned in 3.12 seconds')
        print()
        w(0.3)
        if ip == STATE['ip']:
            STATE['last_scan'] = {'ip': ip, 'host': host, 'ports': [], 'up': pn}
        return
    all_ports = prof['ports']
    sel = list(all_ports) if port_filter is None else [p for p in all_ports if port_num(p[0]) in port_filter]
    open_nums = {port_num(p[0]) for p in all_ports}
    closed_noise = next((x for x in (25, 3389, 8081, 8443) if x not in open_nums), 9999)
    w(0.3)
    for label, svc, ver in sel:
        print(blue('[*]') + f' Discovered open port {label} on {ip}')
        w(0.16 + random.random() * 0.3)
    print(blue('[ * ]') + f' 47.62% done; ETC: {now_time()} (0:00:13 remaining)')
    w(0.3)
    print(yellow('[!]') + f' connection to {ip}:{closed_noise} timed out, retrying in 2s ...')
    w(1.65 + random.random() * 0.9)
    w(0.42)
    print(blue('[ * ]') + ' 96.15% done; ETC: 0:00:02 (0:00:01 remaining)')
    w(0.78 + random.random() * 0.9)
    print(f'Completed SYN Stealth Scan at {now_time()}, {scan_secs}s elapsed (65535 total ports)')
    w(0.24 + random.random() * 0.32)
    print(f'Initiating Service scan at {now_time()}')
    w(0.9 + random.random() * 0.8)
    print()
    print(f'Nmap scan report for {host} ({ip})')
    print(f'Host is up ({lat}s latency).')
    w(0.18 + random.random() * 0.22)
    print(f'Not shown: {65535 - len(sel)} filtered tcp ports (no-response)')
    print(white('PORT      STATE SERVICE     VERSION'))
    for label, svc, ver in sel:
        print(f'{label:<10}{"open":<6}{svc:<12}{ver}')
        w(0.18 + random.random() * 0.42)
        if label == '443/tcp':
            w(0.42 + random.random() * 0.6)
            print(yellow('[!]') + f' Warning: {ip}:443 returned incomplete header, retrying in 2s')
            w(1.3 + random.random() * 0.7)
    w(0.36 + random.random() * 0.48)
    print(f'MAC Address: {mac}')
    w(0.22 + random.random() * 0.26)
    print('Device type: general purpose')
    print(f'Running: {prof["running"]}')
    print(f'OS CPE: {prof["cpe"]}')
    w(0.16 + random.random() * 0.22)
    print(f'OS details: {prof["details"]}')
    print('Network Distance: 5 hops')
    print(f'Service Info: {prof["service"]}')
    w(0.42 + random.random() * 0.48)
    print(yellow('[!]') + ' OSScan results may be unreliable because we could not find at least 1 open and 1 closed port')
    w(0.32 + random.random() * 0.3)
    print('Service detection performed. Please report any incorrect results at https://nmap.org/submit/ .')
    print()
    w(0.52 + random.random() * 0.7)
    for h in traceroute_lines(ip, host):
        print(dim(h))
        w(0.13 + random.random() * 0.32)
    w(0.48 + random.random() * 0.62)
    print(f'Nmap done: 1 IP address (1 host up) scanned in {scan_secs} seconds')
    print()
    w(0.38 + random.random() * 0.3)
    if ip == STATE['ip']:
        STATE['last_scan'] = {'ip': ip, 'host': host, 'ports': [(p[0], p[1]) for p in all_ports], 'up': True}


def cmd_nmap(rest):
    try:
        toks = shlex.split(rest)
    except ValueError:
        print(red('[!]') + ' nmap: error: invalid arguments')
        return
    port_filter = None
    pn = False
    speed = 1.0
    target = None
    i = 0
    while i < len(toks):
        t = toks[i]
        if t in ('-h', '--help'):
            print_nmap_usage()
            return
        if not t.startswith('-') or t == '-':
            if target is None:
                target = t
            i += 1
            continue
        if t.startswith('-T') and len(t) == 3 and t[2].isdigit():
            speed = {0: 2.0, 1: 1.5, 2: 1.2, 3: 1.0, 4: 0.6, 5: 0.35}.get(int(t[2]), 1.0)
            i += 1
            continue
        if t == '-p' or t.startswith('-p'):
            if t == '-p':
                if i + 1 >= len(toks):
                    print(red('[!]') + ' nmap: option -p requires an argument')
                    return
                spec = toks[i + 1]
                i += 2
            else:
                spec = t[2:]
                i += 1
            if spec == '-':
                port_filter = None
            else:
                try:
                    port_filter = parse_port_spec(spec)
                except ValueError:
                    print(red('[!]') + f' nmap: invalid port specification: {spec}')
                    return
            continue
        if t in ('-oN', '-oX', '-oG', '-oA', '--min-rate', '--max-retries', '--host-timeout', '-e', '-S', '-g', '-iL'):
            if i + 1 >= len(toks):
                print(red('[!]') + f' nmap: option {t} requires an argument')
                return
            i += 2
            continue
        if t in ('-sV', '-sC', '-sS', '-sT', '-sA', '-sW', '-sM', '-sn', '-A', '-O', '-v', '-vv', '-n', '-q', '-F', '-Pn', '-open', '--open', '-4', '-6', '-Pn'):
            if t == '-Pn':
                pn = True
            i += 1
            continue
        print(red(f'nmap: unrecognized option \'{t}\''))
        print("See the output of 'nmap -h' for more information.")
        return
    if not target:
        print_nmap_usage()
        return
    ip = None
    host = None
    if IPV4_RE.match(target):
        ip = target
        host = STATE['host'] if target == STATE['ip'] else auto_host(target)
    elif target.lower() in (STATE['host'].lower(), 'localhost'):
        ip = STATE['ip']
        host = STATE['host']
    else:
        print(f'Failed to resolve "{target}".')
        print('WARNING: No targets were specified, so 0 hosts scanned.')
        print('Nmap done: 0 IP addresses (0 hosts up) scanned in 0.03 seconds')
        return
    scan_host(ip, host, port_filter=port_filter, pn=pn, speed=speed)


def site_profile(domain):
    site = lookup_site(domain)
    if not site:
        return None
    rng = random.Random(hash_str(domain))

    def ri(a, b):
        return a + int(rng.random() * (b - a + 1))

    def rp(arr):
        return arr[int(rng.random() * len(arr))]

    brand_raw = re.sub(r'[-_]+', ' ', domain.split('.')[0]).strip()
    slug = re.sub(r'[^a-z0-9]', '', brand_raw) or 'site'
    ip = f'{rp([104, 172, 45, 91, 185, 138, 151, 193, 213, 77])}.{ri(8, 250)}.{ri(1, 254)}.{ri(2, 253)}'
    ipv6 = f'2606:4700:{ri(1000, 4999):x}::{ri(4096, 65535):x}:{ri(4096, 65535):x}'
    ns1 = rp(['ns1.cloud-dns.net', 'dns1.registrar-servers.com', 'ns1.digitalocean.com', 'ns1.hostinger.com', 'ns1.reg.ru'])
    ns2 = re.sub(r'^(ns1|dns1)', lambda m: m.group(0).replace('1', '2'), ns1)
    if site['cat'] == 'gov':
        registrar = 'Cybersecurity and Infrastructure Security Agency'
    else:
        registrar = rp(['NameCheap, Inc.', 'Cloudflare, Inc.', 'GoDaddy.com, LLC', 'REG.RU LLC', 'Hostinger operations, UAB', 'Tucows Domains Inc.'])
    year = ri(1988, 2004) if site['cat'] == 'gov' else ri(2013, 2023)
    month = f'{ri(1, 12):02d}'
    day = f'{ri(1, 28):02d}'
    exp_year = time.localtime().tm_year + ri(1, 4)
    if site['cat'] == 'gov':
        server_pool = ['nginx/1.24.0', 'Apache/2.4.58 (Ubuntu)', 'nginx/1.26.1', 'Apache/2.4.52 (Ubuntu)']
        powered_pool = ['Drupal 10', 'ASP.NET', 'Java/17', 'PHP/8.2.13']
    else:
        server_pool = ['nginx/1.24.0', 'nginx/1.26.1', 'Apache/2.4.58 (Ubuntu)', 'openresty/1.25.3.1', 'Apache/2.4.52 (Ubuntu)', 'nginx/1.22.1']
        if site['cat'] == 'games':
            powered_pool = ['PHP/8.2.13', 'Next.js', 'Node.js/20.11', 'Ruby 3.3']
        elif site['cat'] == 'movies':
            powered_pool = ['PHP/8.1.27', 'Ruby on Rails 7.1', 'Node.js/20.11', 'Django/4.2.9']
        else:
            powered_pool = ['PHP/8.2.13', 'PHP/8.1.27', 'PHP/8.3.2', 'Express', 'Django/4.2.9', 'ASP.NET']
    server = rp(server_pool)
    powered = rp(powered_pool)
    jq = rp(['3.6.4', '3.7.1', '1.12.4', '2.2.4'])
    return {'domain': domain, 'cat': site['cat'], 'brand': site['brand'], 'title': site['title'], 'files': site['files'], 'slug': slug, 'ip': ip, 'ipv6': ipv6, 'ns1': ns1, 'ns2': ns2, 'registrar': registrar, 'year': year, 'month': month, 'day': day, 'exp_year': exp_year, 'server': server, 'powered': powered, 'jq': jq}


def site_txt(domain, cat):
    spf = f'v=spf1 include:_spf.{domain} ~all'
    dmarc = ('v=DMARC1; p=reject; rua=mailto:dmarc@' + domain) if cat == 'gov' else ('v=DMARC1; p=quarantine; rua=mailto:dmarc@' + domain)
    return spf, dmarc


def site_extra(domain, cat):
    r = random.Random(hash_str('tls:' + domain))
    if cat == 'gov':
        issuer = 'C = US, O = DigiCert Inc, CN = DigiCert Global G2 TLS RSA SHA256 2020 CA1'
    else:
        issuer = "C = US, O = Let's Encrypt, CN = R11"
    not_after_ts = time.time() + (14 + int(r.random() * 66)) * 86400
    not_before_ts = not_after_ts - 90 * 86400
    ciphers = ['TLS_AES_256_GCM_SHA384', 'TLS_CHACHA20_POLY1305_SHA256', 'TLS_AES_128_GCM_SHA256']
    return {
        'subject': f'CN = *.{domain}',
        'issuer': issuer,
        'not_before': time.strftime('%b %d %H:%M:%S %Y GMT', time.gmtime(not_before_ts)),
        'not_after': time.strftime('%b %d %H:%M:%S %Y GMT', time.gmtime(not_after_ts)),
        'cipher': ciphers[int(r.random() * len(ciphers))],
        'cookie': 'PHPSESSID=' + rand_chars(r, '0123456789abcdef', 26) + '; path=/; HttpOnly; SameSite=Lax',
        'hsts': 'max-age=31536000; includeSubDomains; preload',
        'xfo': 'DENY' if cat == 'gov' else 'SAMEORIGIN',
    }


def rfc_date():
    return time.strftime('%a, %d %b %Y %H:%M:%S GMT', time.gmtime())


def resolve_token(token):
    token = (token or '').strip()
    if not token:
        return None
    if IPV4_RE.match(token):
        host = STATE['host'] if token == STATE['ip'] else auto_host(token)
        return {'kind': 'ip', 'ip': token, 'name': host, 'host': host, 'site': None}
    if token.lower() == STATE['host'].lower():
        return {'kind': 'ip', 'ip': STATE['ip'], 'name': STATE['host'], 'host': STATE['host'], 'site': None}
    d = parse_domain(token)
    if not d:
        return None
    prof = site_profile(d)
    if prof:
        return {'kind': 'site', 'ip': prof['ip'], 'name': d, 'host': d, 'site': prof}
    return {'kind': 'unknown', 'name': d, 'ip': None, 'host': None, 'site': None}


def cmd_whois(rest):
    if not rest.strip():
        print('Usage: whois [-h] [-p PORT] OBJECT')
        return
    token = rest.split()[-1]
    if token.startswith('-'):
        print('Usage: whois [-h] [-p PORT] OBJECT')
        return
    prof = site_profile(parse_domain(token) or '')
    if not prof:
        d = parse_domain(token) or token
        print(f'No match for "{d.upper()}".')
        return
    print(f'   Domain Name: {prof["domain"].upper()}')
    print(f'   Registry Domain ID: {2000000000 + hash_str(prof["domain"]) % 900000000}_DOMAIN_COM-VRSN')
    print(f'   Registrar WHOIS Server: whois.{prof["registrar"].split(",")[0].lower().replace(" ", "")}.com')
    print(f'   Registrar: {prof["registrar"]}')
    print(f'   Updated Date: {prof["exp_year"] - 1}-{prof["month"]}-{prof["day"]}T04:12:37Z')
    print(f'   Creation Date: {prof["year"]}-{prof["month"]}-{prof["day"]}T00:00:00Z')
    print(f'   Registry Expiry Date: {prof["exp_year"]}-{prof["month"]}-{prof["day"]}T00:00:00Z')
    print('   Domain Status: clientDeleteProhibited https://icann.org/epp#clientDeleteProhibited')
    print('   Domain Status: clientTransferProhibited https://icann.org/epp#clientTransferProhibited')
    print(f'   Name Server: {prof["ns1"].upper()}')
    print(f'   Name Server: {prof["ns2"].upper()}')
    print('   DNSSEC: unsigned')
    print(f'>>> Last update of whois database: {time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())} <<<')


def dig_records(res, rtype):
    name = res['name']
    if rtype == 'A':
        return [f'{name}.{" " * max(1, 24 - len(name))}300     IN      A       {res["ip"]}']
    if rtype == 'AAAA':
        site = res['site']
        v6 = site['ipv6'] if site else f'2606:4700:4700::{hash_str(name) % 65000 + 100:x}'
        return [f'{name}.{" " * max(1, 24 - len(name))}300     IN      AAAA    {v6}']
    if rtype == 'NS':
        if res['site']:
            return [f'{name}.{" " * max(1, 24 - len(name))}86400   IN      NS      {res["site"]["ns1"]}.', f'{name}.{" " * max(1, 24 - len(name))}86400   IN      NS      {res["site"]["ns2"]}.']
        return [f'{name}.{" " * max(1, 24 - len(name))}300     IN      NS      ns1.{name}.', f'{name}.{" " * max(1, 24 - len(name))}300     IN      NS      ns2.{name}.']
    if rtype == 'MX':
        return [f'{name}.{" " * max(1, 24 - len(name))}300     IN      MX      10 mail.{name}.']
    if rtype == 'TXT':
        if res['site']:
            spf, dmarc = site_txt(res['site']['domain'], res['site']['cat'])
        else:
            spf, dmarc = site_txt(name, 'other')
        return [f'{name}.{" " * max(1, 24 - len(name))}300     IN      TXT     "{spf}"', f'{name}.{" " * max(1, 24 - len(name))}300     IN      TXT     "{dmarc}"']
    if rtype == 'ANY':
        out = dig_records(res, 'A') + dig_records(res, 'NS') + dig_records(res, 'MX') + dig_records(res, 'TXT')
        return out
    return dig_records(res, 'A')


def cmd_dig(rest, nslookup=False):
    toks = [t for t in rest.split() if not t.startswith('+') and not t.startswith('@')]
    rtypes = ('A', 'AAAA', 'MX', 'NS', 'TXT', 'CNAME', 'SOA', 'ANY')
    rtype = 'A'
    token = None
    for t in toks:
        if t.upper() in rtypes and len(toks) > 1:
            rtype = t.upper()
        elif token is None:
            token = t
    if token is None:
        if nslookup:
            print('Usage: nslookup [-opt ...] host [server]')
        else:
            print('Usage:  dig [@global-server] [domain] [q-type] [q-class] {q-opt}')
        return
    res = resolve_token(token)
    if res is None:
        res = {'kind': 'unknown', 'name': token.lower().rstrip('.'), 'ip': None, 'host': None, 'site': None}
    if nslookup:
        print('Server:\t\t10.8.0.1')
        print('Address:\t10.8.0.1#53')
        print()
        if res['kind'] == 'unknown':
            print(f"** server can't find {res['name']}: NXDOMAIN")
            return
        print('Non-authoritative answer:')
        if rtype == 'TXT':
            for line_ in dig_records(res, 'TXT'):
                val = line_.split('"')[1]
                print(f'{res["name"]}\ttext = "{val}"')
        elif rtype == 'MX':
            print(f'{res["name"]}\tmail exchanger = 10 mail.{res["name"]}.')
        elif rtype == 'NS':
            for i, line_ in enumerate(dig_records(res, 'NS')):
                print(f'{res["name"]}\tnameserver = {line_.split()[-1]}')
        else:
            print(f'Name:\t{res["name"]}')
            print(f'Address: {res["ip"]}')
        return
    print(f'; <<>> DiG 9.18.24-1-Debian <<>> {token} {rtype}')
    print(';; global options: +cmd')
    if res['kind'] == 'unknown':
        print(';; Got answer:')
        print(f';; ->>HEADER<<- opcode: QUERY, status: NXDOMAIN, id: {10000 + hash_str(token) % 50000}')
        print(';; flags: qr rd ra; QUERY: 1, ANSWER: 0, AUTHORITY: 1, ADDITIONAL: 0')
        print()
        print(';; QUESTION SECTION:')
        print(f';{res["name"]}.{" " * max(1, 30 - len(res["name"]))}IN      {rtype}')
        print()
        print(';; AUTHORITY SECTION:')
        tld = res['name'].split('.')[-1]
        print(f'{tld}.{" " * max(1, 20 - len(tld))}86400   IN      SOA     a.root-servers.net. nstld.verisign-grs.com. 2026122400 1800 900 604800 86400')
        print()
        print(';; Query time: 28 msec')
        print(';; SERVER: 10.8.0.1#53(10.8.0.1) (UDP)')
        print(f';; WHEN: {login_stamp()}')
        print(';; MSG SIZE  rcvd: 108')
        return
    ans = dig_records(res, rtype)
    print(';; Got answer:')
    print(f';; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: {10000 + hash_str(token) % 50000}')
    print(f';; flags: qr rd ra; QUERY: 1, ANSWER: {len(ans)}, AUTHORITY: 0, ADDITIONAL: 0')
    print()
    print(';; QUESTION SECTION:')
    print(f';{res["name"]}.{" " * max(1, 30 - len(res["name"]))}IN      {rtype}')
    print()
    print(';; ANSWER SECTION:')
    for line_ in ans:
        print(line_)
    print()
    print(f';; Query time: {8 + hash_str(token) % 40} msec')
    print(';; SERVER: 10.8.0.1#53(10.8.0.1) (UDP)')
    print(f';; WHEN: {login_stamp()}')
    print(';; MSG SIZE  rcvd: ' + str(120 + 28 * len(ans)))


def curl_headers(res):
    if res['kind'] == 'site':
        site = res['site']
        extra = site_extra(site['domain'], site['cat'])
        return [
            'HTTP/2 200',
            f'date: {rfc_date()}',
            'content-type: text/html; charset=utf-8',
            f'server: {site["server"]}',
            f'x-powered-by: {site["powered"]}',
            f'strict-transport-security: {extra["hsts"]}',
            f'x-frame-options: {extra["xfo"]}',
            f'set-cookie: {extra["cookie"]}',
        ]
    prof = host_profile(res['ip'])
    if not prof['private']:
        return None
    cookie = 'PHPSESSID=' + rand_chars(random.Random(hash_str('cookie:' + res['ip'] + ':' + day_key())), '0123456789abcdef', 26) + '; path=/; HttpOnly'
    return [
        'HTTP/1.1 200 OK',
        f'Date: {rfc_date()}',
        f'Server: {prof["web_http"]}',
        'Content-Type: text/html; charset=UTF-8',
        'Connection: keep-alive',
        f'X-Powered-By: {prof["php"]}',
        f'Set-Cookie: {cookie}',
    ]


def cmd_curl(rest):
    try:
        toks = shlex.split(rest)
    except ValueError:
        print(red('[!]') + ' curl: (3) URL rejected: Malformed input')
        return
    head_only = False
    silent = False
    inc_headers = False
    url = None
    i = 0
    while i < len(toks):
        t = toks[i]
        if t in ('-I', '--head'):
            head_only = True
            i += 1
            continue
        if t in ('-s', '--silent', '-sS', '--show-error', '-L', '--location', '-k', '--insecure', '-S', '-4', '-6', '--compressed', '-f', '--fail', '-v', '--verbose'):
            if t in ('-s', '--silent', '-sS'):
                silent = True
            i += 1
            continue
        if t in ('-i', '--include'):
            inc_headers = True
            i += 1
            continue
        if t in ('-o', '--output', '-H', '--header', '-A', '--user-agent', '--max-time', '-m', '-X', '--request', '--data', '-d', '--connect-timeout', '--resolve', '-u', '--user'):
            if i + 1 >= len(toks):
                print(red('[!]') + f' curl: option {t}: requires parameter')
                return
            if t in ('-o', '--output'):
                silent = True
            i += 2
            continue
        if t.startswith('-'):
            print(red(f'curl: option {t}: is unknown'))
            print("curl: try 'curl --help' or 'curl --manual' for more information")
            return
        if url is None:
            url = t
        i += 1
    if not url:
        print(red('curl: no URL specified!'))
        print("curl: try 'curl --help' or 'curl --manual' for more information")
        return
    raw = re.sub(r'^[a-zA-Z][a-zA-Z0-9+.-]*://', '', url)
    host = raw.split('/')[0].split('?')[0]
    host = re.sub(r':\d+$', '', host)
    scheme = url.split('://')[0].lower() if '://' in url else 'http'
    res = resolve_token(host)
    if res is None or res['kind'] == 'unknown':
        dne = res['name'] if res else host
        print(red(f'curl: (6) Could not resolve host: {dne}'))
        return
    if res['kind'] == 'ip' and not is_private_ip(res['ip']):
        port = 443 if scheme == 'https' else 80
        print(red(f'curl: (7) Failed to connect to {res["ip"]} port {port} after 30012 ms: Connection timed out'))
        return
    hdrs = curl_headers(res)
    if not hdrs:
        port = 443 if scheme == 'https' else 80
        print(red(f'curl: (7) Failed to connect to {res["ip"]} port {port}: Connection refused'))
        return
    wait(0.18 + random.random() * 0.2)
    if head_only:
        for h in hdrs:
            print(h)
        print()
        return
    if res['kind'] == 'site':
        title = res['site']['title']
        body = [
            '<!DOCTYPE html>',
            '<html lang="en">',
            '<head>',
            '<meta charset="utf-8">',
            '<meta name="viewport" content="width=device-width, initial-scale=1">',
            f'<title>{title}</title>',
            '</head>',
            '<body>',
            '<div id="app">',
            f'<h1>{title}</h1>',
            '</div>',
            '</body>',
            '</html>',
        ]
    else:
        body = [
            '<!DOCTYPE html>',
            '<html lang="en">',
            '<head>',
            '<meta charset="utf-8">',
            '<title>Nexus Corp - Internal Portal</title>',
            '</head>',
            '<body>',
            '<div class="login">',
            '<h1>Nexus Corp</h1>',
            '<form method="post" action="/login.php">',
            '<input type="text" name="user" placeholder="Username">',
            '<input type="password" name="pass" placeholder="Password">',
            '<button type="submit">Sign in</button>',
            '</form>',
            '</div>',
            '</body>',
            '</html>',
        ]
    if inc_headers:
        for h in hdrs:
            print(h)
        print()
    for bl in body:
        print(bl)
        wait(0.012)


def cmd_ping(rest):
    toks = rest.split()
    count = 4
    host = None
    i = 0
    while i < len(toks):
        t = toks[i]
        if t == '-c' and i + 1 < len(toks):
            try:
                count = max(1, int(toks[i + 1]))
            except ValueError:
                count = 4
            i += 2
            continue
        if t.startswith('-c') and t[2:].isdigit():
            count = max(1, int(t[2:]))
            i += 1
            continue
        if t in ('-W', '-i', '-I', '-w', '-s', '-t', '-M') and i + 1 < len(toks):
            i += 2
            continue
        if t in ('-4', '-6', '-n', '-q', '-D', '-O', '-f', '-a'):
            i += 1
            continue
        if t.startswith('-'):
            print(red(f'ping: invalid option -- \'{t[1:]}\''))
            print('Usage: ping [options] <destination>')
            return
        if host is None:
            host = t
        i += 1
    if not host:
        print('ping: usage error: Destination address required')
        return
    res = resolve_token(host)
    if res is None or res['kind'] == 'unknown':
        print(red(f'ping: {host}: Name or service not known'))
        return
    ip = res['ip']
    wait(0.2)
    print(f'PING {host} ({ip}) 56(84) bytes of data.')
    if res['kind'] == 'site' or (res['kind'] == 'ip' and ip == STATE['ip']):
        er = random.Random(hash_str('ping:' + ip + ':' + day_key()))
        if res['kind'] == 'ip':
            base = 0.03 + er.random() * 0.05
            ttl = 63
        else:
            base = 8 + er.random() * 35
            ttl = 54 + int(er.random() * 6)
        for n in range(1, count + 1):
            ms = base + er.random() * (0.4 if res['kind'] == 'ip' else 3.2)
            print(f'64 bytes from {ip}: icmp_seq={n} ttl={ttl} time={ms:.1f} ms')
            wait(0.55 + random.random() * 0.25)
        print()
        print(f'--- {host} ping statistics ---')
        print(f'{count} packets transmitted, {count} received, 0% packet loss, time {count * 1002}ms')
        rtt_min = base
        rtt_avg = base + 0.12
        rtt_max = base + 0.31
        print(f'rtt min/avg/max/mdev = {rtt_min:.3f}/{rtt_avg:.3f}/{rtt_max:.3f}/{(rtt_max - rtt_min) / 2:.3f} ms')
        return
    if res['kind'] == 'ip' and not is_private_ip(ip):
        er = random.Random(hash_str('ping:' + ip + ':' + day_key()))
        base = 9 + er.random() * 18
        for n in range(1, count + 1):
            print(f'64 bytes from {ip}: icmp_seq={n} ttl=116 time={base + er.random() * 1.8:.1f} ms')
            wait(0.55 + random.random() * 0.25)
        print()
        print(f'--- {host} ping statistics ---')
        print(f'{count} packets transmitted, {count} received, 0% packet loss, time {count * 1003}ms')
        print(f'rtt min/avg/max/mdev = {base:.3f}/{(base + 0.7):.3f}/{(base + 1.5):.3f}/0.412 ms')
        return
    for _ in range(count):
        wait(0.55)
    print()
    print(f'--- {host} ping statistics ---')
    print(f'{count} packets transmitted, 0 received, 100% packet loss, time {count * 1005}ms')


def cmd_traceroute(rest):
    toks = [t for t in rest.split() if not t.startswith('-')]
    if not toks:
        print('Usage: traceroute [-46dFITUnreAV] [-f first_ttl] [-g gate,...] host [packetlen]')
        return
    host = toks[0]
    res = resolve_token(host)
    if res is None or res['kind'] == 'unknown':
        print(red(f'traceroute: unknown host {host}'))
        return
    ip = res['ip']
    print(f'traceroute to {host} ({ip}), 30 hops max, 60 byte packets')
    wait(0.3)
    for h in traceroute_lines(ip, host if res['kind'] == 'site' else res['host']):
        print(dim(h))
        wait(0.13 + random.random() * 0.3)


def cmd_nc(rest):
    toks = rest.split()
    flags = ''
    host = None
    port = None
    i = 0
    while i < len(toks):
        t = toks[i]
        if t.startswith('-') and len(t) > 1 and not t[1:].isdigit():
            if t in ('-w', '-s', '-p', '-i', '-q', '-e', '-c', '-X'):
                i += 2
                continue
            flags += t[1:]
            i += 1
            continue
        if host is None:
            host = t
        elif port is None:
            port = t
        i += 1
    if not host or not port:
        print('usage: nc [-46CDdFhklNnrStUuvZz] [-I length] [-i interval] [-M ttl] [-m minttl] [-O length] [-P proxy_username] [-p source_port] [-q seconds] [-s source] [-T keyword] [-V rtable] [-W recvlimit] [-w timeout] [-X proxy_protocol] [-x proxy_address[:port]] [destination] [port]')
        return
    try:
        pnum = int(port)
    except ValueError:
        print(f'nc: port number invalid: {port}')
        return
    res = resolve_token(host)
    if res is None or res['kind'] == 'unknown':
        print(red(f'nc: getaddrinfo: Name or service not known'))
        return
    ip = res['ip']
    prof = host_profile(ip)
    open_ports = {port_num(p[0]): p[1] for p in prof['ports']} if prof['private'] else None
    if res['kind'] == 'site':
        open_ports = {80: 'http', 443: 'https'}
    verbose = 'v' in flags
    ok = False
    if open_ports is not None and pnum in open_ports:
        ok = True
    if ok:
        if verbose or 'z' not in flags:
            svc = open_ports[pnum]
            print(green(f'Connection to {ip} {pnum} port [tcp/{svc}] succeeded!'))
        return
    print(red(f'nc: connect to {ip} port {pnum} (tcp) failed: Connection refused'))


def cmd_whatweb(rest):
    toks = [t for t in rest.split() if not t.startswith('-')]
    if not toks:
        print(' [!] usage: whatweb [options] <URLs>')
        return
    raw = toks[-1]
    host = re.sub(r':\d+$', '', re.sub(r'^[a-zA-Z][a-zA-Z0-9+.-]*://', '', raw).split('/')[0])
    res = resolve_token(host)
    if res is None or res['kind'] == 'unknown':
        print(red(f'[!] unable to resolve {host}'))
        return
    if res['kind'] == 'site':
        prof = res['site']
        country = 'United States[US]' if prof['cat'] == 'gov' else 'United States[US]'
        print(f'http://{prof["domain"]} [200 OK] Country[{country}], HTML5, HTTPServer[{prof["server"]}], IP[{prof["ip"]}], JavaScript[jQuery], {prof["powered"].split("/")[0]}[{prof["powered"].split("/")[-1]}], Title[{prof["title"]}]')
        return
    prof = host_profile(res['ip'])
    if not prof['private']:
        print(red(f'[!] unable to resolve {host}'))
        return
    print(f'http://{res["ip"]} [200 OK] Country[Reserved][ZZ], HTML5, HTTPServer[{prof["web_http"]}], IP[{res["ip"]}], Title[Nexus Corp - Internal Portal], {prof["php"].split("/")[0]}[{prof["php_ver"]}]')


def cmd_history(rest):
    if rest.strip() == '-c':
        STATE['history'].clear()
        return
    for n, h in enumerate(STATE['history'][-100:], 1):
        print(f'{n:>4}  {h}')


def cmd_ls(rest):
    if 'l' in rest:
        print('total 28')
        print('drwxr-xr-x  2 root root 4096 Dec 24 20:41 Desktop')
        print('drwxr-xr-x  2 root root 4096 Dec 24 20:41 Documents')
        print('drwxr-xr-x  3 root root 4096 Dec 24 21:02 Downloads')
        print('drwxr-xr-x  2 root root 4096 Dec 24 21:18 loot')
        print('-rw-r--r--  1 root root  312 Dec 24 20:52 notes.txt')
        print('drwxr-xr-x  4 root root 4096 Dec 24 20:39 tools')
        return
    print('Desktop  Documents  Downloads  loot  notes.txt  tools')


def cmd_cat(rest):
    name = rest.strip().split()[0] if rest.strip() else ''
    if not name:
        print('cat: missing operand')
        return
    if name in ('notes.txt', '/root/notes.txt'):
        print(f'target: {STATE["host"]} ({STATE["ip"]})')
        print(f'web:    http://{STATE["ip"]}/login.php  (POST: user, pass)')
        print(f'ssh:    admin@{STATE["ip"]}:22')
        print('db:     nexus_prod @ mysql 8.0.35')
        print('owner:  Nexus Corp IT  (netops@nexus-corp.local)')
        return
    if name == '/etc/hosts':
        print('127.0.0.1       localhost')
        print('127.0.1.1       kali')
        print()
        print('::1             localhost ip6-localhost ip6-loopback')
        print('ff02::1         ip6-allnodes')
        print('ff02::2         ip6-allrouters')
        print()
        print('10.10.14.5      kali')
        print(f'{STATE["ip"]:<15} {STATE["host"]}')
        return
    if name == '/etc/hostname':
        print('kali')
        return
    if name == '/etc/os-release':
        print('PRETTY_NAME="Kali GNU/Linux Rolling"')
        print('NAME="Kali GNU/Linux"')
        print('VERSION_ID="2026.1"')
        print('VERSION="2026.1"')
        print('VERSION_CODENAME=kali-rolling')
        print('ID=kali')
        return
    if name == '/etc/passwd':
        print('root:x:0:0:root:/root:/usr/bin/zsh')
        print('daemon:x:1:1:daemon:/usr/sbin:/usr/sbin/nologin')
        print('www-data:x:33:33:www-data:/var/www:/usr/sbin/nologin')
        print('kali:x:1000:1000:kali:/home/kali:/usr/bin/zsh')
        return
    print(f'cat: {name}: No such file or directory')


def auth_log_line(idx):
    r = random.Random(hash_str('auth:' + day_key() + ':' + str(idx)))
    host = STATE['host']
    ip = STATE['ip']
    pool = [
        f'sshd[{1800 + idx}]: Failed password for invalid user admin from 10.10.14.5 port {41000 + idx * 37} ssh2',
        f'sshd[{1800 + idx}]: Failed password for root from 185.220.101.{14 + idx % 200} port {52000 + idx * 13} ssh2',
        f'sshd[{1900 + idx}]: Received disconnect from 10.10.14.5 port 51842:11: Bye Bye',
        f'CRON[{2200 + idx}]: pam_unix(cron:session): session opened for user root(uid=0) by (uid=0)',
        f'sudo: kali : TTY=pts/0 ; PWD=/home/kali ; USER=root ; COMMAND=/usr/bin/apt update',
        f'fail2ban.actions[{900 + idx}]: NOTICE [sshd] Ban 185.220.101.{14 + idx % 200}',
        f'kernel: [{12200 + idx}.{idx}0] TCP: request_sock_TCP: Possible SYN flooding on port 443. Sending cookies.',
        f'sshd[{1950 + idx}]: Accepted publickey for deploy from 10.10.14.31 port {44000 + idx} ssh2: ED25519 SHA256:8Kx{idx}qV2mR7',
        f'sshd[{1960 + idx}]: pam_unix(sshd:session): session opened for user deploy(uid=1001) by (uid=0)',
        f'sshd[{1700 + idx}]: Connection from 10.10.14.5 port {39000 + idx * 7} on {ip} port 22 rdomain ""',
    ]
    return f'{time.strftime("%b %d %H:%M:%S")} kali ' + pool[int(r.random() * len(pool))]


def cmd_tail(rest):
    toks = rest.split()
    follow = False
    lines_n = 10
    fname = None
    i = 0
    while i < len(toks):
        t = toks[i]
        if t in ('-f', '-F'):
            follow = True
            i += 1
            continue
        if t == '-n' and i + 1 < len(toks):
            try:
                lines_n = max(1, int(toks[i + 1]))
            except ValueError:
                lines_n = 10
            i += 2
            continue
        if t.startswith('-n') and t[2:].lstrip('-').isdigit():
            lines_n = max(1, int(t[2:].lstrip('-')))
            i += 1
            continue
        if t == '-c' and i + 1 < len(toks):
            i += 2
            continue
        if t.startswith('-') and len(t) > 1:
            i += 1
            continue
        if fname is None:
            fname = t
        i += 1
    if fname is None:
        print('tail: missing file operand')
        print("Try 'tail --help' for more information.")
        return
    if fname not in ('/var/log/auth.log', '/var/log/syslog', '/var/log/kern.log'):
        print(f"tail: cannot open '{fname}' for reading: No such file or directory")
        return
    STATE['_log_idx'] = STATE.get('_log_idx', 100)
    for _ in range(min(lines_n, 4) if follow else lines_n):
        STATE['_log_idx'] += 1
        print(auth_log_line(STATE['_log_idx']))
    if not follow:
        return
    stream = TTY and os.environ.get('NULLPOINT_FAST') != '1'
    limit = 99999 if stream else 6
    for _ in range(limit):
        STATE['_log_idx'] += 1
        print(auth_log_line(STATE['_log_idx']), flush=True)
        wait(0.7 + random.random() * 1.7)


def cmd_arp(rest):
    prof = host_profile(STATE['ip'])
    rng = random.Random(hash_str('recon:' + STATE['ip'] + ':' + day_key()))
    rng.random()
    target_mac = rand_mac(rng).split(' ')[0]
    if '-a' in rest or rest.strip() == '':
        print('_gateway (10.8.0.1) at 00:50:56:9a:1c:2f [ether] on eth0')
        if prof['private']:
            print(f'{STATE["host"]} ({STATE["ip"]}) at {target_mac} [ether] on eth0')
        return
    print('Address                  HWtype  HWaddress           Flags Mask            Iface')
    print('10.8.0.1                 ether   00:50:56:9a:1c:2f   C                     eth0')
    if prof['private']:
        print(f'{STATE["ip"]:<24} ether   {target_mac}   C                     eth0')


def cmd_ip(rest):
    sub = rest.strip().lower()
    if sub in ('a', 'addr', 'address', 'a show') or sub.startswith('a '):
        print('1: lo: <LOOPBACK,UP,LOWER_UP> mtu 65536 qdisc noqueue state UNKNOWN group default qlen 1000')
        print('    link/loopback 00:00:00:00:00:00 brd 00:00:00:00:00:00')
        print('    inet 127.0.0.1/8 scope host lo')
        print('       valid_lft forever preferred_lft forever')
        print('2: eth0: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500 qdisc fq_codel state UP group default qlen 1000')
        print('    link/ether 08:00:27:4b:d6:1f brd ff:ff:ff:ff:ff:ff')
        print(f'    inet {LOCAL_IP}/24 brd 10.10.14.255 scope global dynamic noprefixroute eth0')
        print('       valid_lft 84523sec preferred_lft 84523sec')
        print('3: tun0: <POINTOPOINT,MULTICAST,NOARP,UP,LOWER_UP> mtu 1500 qdisc fq_codel state UNKNOWN group default qlen 500')
        print('    link/none')
        print(f'    inet {TUN_IP}/24 scope global tun0')
        print('       valid_lft forever preferred_lft forever')
        print('4: wg0: <POINTOPOINT,NOARP,UP,LOWER_UP> mtu 1420 qdisc noqueue state UNKNOWN group default qlen 1000')
        print('    link/none')
        print(f'    inet {WG_IP}/32 scope global wg0')
        print('       valid_lft forever preferred_lft forever')
        return
    if sub in ('r', 'ro', 'route'):
        print('default via 10.8.0.1 dev tun0 proto static metric 50')
        print('10.8.0.0/24 dev tun0 proto kernel scope link src 10.8.0.14 metric 50')
        print('10.10.14.0/24 dev eth0 proto kernel scope link src 10.10.14.5 metric 100')
        print('10.66.0.0/24 dev wg0 proto kernel scope link src 10.66.0.14 metric 0')
        return
    if sub in ('n', 'neigh', 'neighbor'):
        cmd_arp('')
        return
    print(f'Object "{rest.strip()}" is unknown, try "ip help".')


def cmd_route(rest):
    print('Kernel IP routing table')
    print('Destination     Gateway         Genmask         Flags Metric Ref    Use Iface')
    print('0.0.0.0         10.8.0.1        0.0.0.0         UG    50     0        0 tun0')
    print('10.8.0.0        0.0.0.0         255.255.255.0   U     50     0        0 tun0')
    print('10.10.14.0      0.0.0.0         255.255.255.0   U     100    0        0 eth0')
    print('10.66.0.0       0.0.0.0         255.255.255.0   U     0      0        0 wg0')


def active_session():
    sess = STATE.get('sessions') or []
    if sess:
        return sess[-1]
    mode = STATE.get('mode')
    if mode and mode.get('type') == 'ssh':
        return {'id': 'ssh', 'ip': mode['ip'], 'port': 22, 'type': 'shell', 'info': f'ssh {mode["user"]}@{mode["host"]}', 'root': mode.get('root', False)}
    return None


def cmd_ss(rest):
    raw = ''.join(t[1:] for t in rest.split() if t.startswith('-'))
    show_listen = ('a' in raw) or ('l' in raw)
    show_estab = ('a' in raw) or ('l' not in raw)
    print('Netid State  Recv-Q Send-Q Local Address:Port   Peer Address:Port   Process')
    if show_listen:
        print('tcp   LISTEN 0      128          0.0.0.0:22           0.0.0.0:*         users:(("sshd",pid=812,fd=3))')
        print('tcp   LISTEN 0      128             [::]:22              [::]:*         users:(("sshd",pid=812,fd=4))')
        print('tcp   LISTEN 0      4096       127.0.0.1:9050         0.0.0.0:*         users:(("tor",pid=1104,fd=6))')
    if show_estab:
        print('tcp   ESTAB  0      0       10.8.0.14:42716    185.244.25.61:443    users:(("proxychains4",pid=2418,fd=4))')
        s = active_session()
        if s:
            if s.get('type') == 'meterpreter':
                print(f'tcp   LISTEN 0      64            {TUN_IP}:4444          0.0.0.0:*         users:(("python3",pid=48210,fd=5))')
                print(f'tcp   ESTAB  0      0         {TUN_IP}:4444   {s["ip"]}:{s["port"]}    users:(("python3",pid=48210,fd=6))')
            else:
                print(f'tcp   ESTAB  0      0        {TUN_IP}:50122   {s["ip"]}:22       users:(("ssh",pid=5312,fd=3))')


def ascii_table(headers, rows):
    widths = [max(len(str(h)), *(len(str(r[i])) for r in rows)) for i, h in enumerate(headers)]
    sep = '+' + '+'.join('-' * (w + 2) for w in widths) + '+'
    fmt = lambda r: '| ' + ' | '.join(str(c).ljust(widths[i]) for i, c in enumerate(r)) + ' |'
    return [sep, fmt(headers), sep] + [fmt(r) for r in rows] + [sep]


def breach_data(ip):
    rng = random.Random(hash_str('breach:' + ip + ':' + day_key()))
    b1 = bcrypt_hash(rng)
    b2 = bcrypt_hash(rng)
    a1 = argon_hash(rng)
    tok1 = rand_chars(rng, '0123456789abcdef', 64)
    tok2 = rand_chars(rng, '0123456789abcdef', 64)
    sess_port = 48000 + int(rng.random() * 10000)
    return {'b1': b1, 'b2': b2, 'a1': a1, 'tok1': tok1, 'tok2': tok2, 'sess_port': sess_port}


def sqlmap_banner():
    print()
    print(cyan('        ___'))
    print(cyan('       __H__'))
    print(cyan(' ___ ___[)]_____ ___ ___  {1.9.2#stable}'))
    print(cyan("|_ -| . [,]     | .'| . |"))
    print(cyan('|___|_  ["]_|_|_|__,|  _|'))
    print(cyan('      |_|V...       |_|   https://sqlmap.org'))
    wait(0.26 + random.random() * 0.3)
    print(dim('[!] legal disclaimer: Usage of sqlmap for attacking targets without prior mutual consent is illegal.'))
    wait(0.24 + random.random() * 0.26)
    print(green('[*]') + f' starting @ {now_time()} /{date_slash()}/')
    wait(0.38 + random.random() * 0.42)


def sqlmap_log(level, text, ms=0.15):
    if level == 'INFO':
        tag = green('INFO')
    elif level == 'WARNING':
        tag = yellow('WARNING')
    else:
        tag = red('CRITICAL')
    print(f'[{now_time_ms()}] [{tag}] {text}')
    wait(ms + random.random() * 0.19)


SQLMAP_USAGE = 'Usage: python sqlmap.py [options]'


def cmd_sqlmap(rest):
    try:
        toks = shlex.split(rest)
    except ValueError:
        print(red('[!]') + ' sqlmap: error: invalid arguments')
        return
    url = None
    data = None
    dbs = False
    dump = False
    tables = False
    i = 0
    value_opts = ('-u', '--url', '--data', '--cookie', '--level', '--risk', '--threads', '--tamper', '--dbms', '--technique', '--time-sec', '--output-dir', '-D', '-T', '-C', '--answers', '-v', '--proxy', '--user-agent', '--referer', '--headers', '--os', '--os-cmd', '-r', '--forms')
    flag_opts = ('--batch', '--random-agent', '--dbs', '--dump', '--dump-all', '--tables', '--columns', '--banner', '--current-db', '--current-user', '--users', '--passwords', '--flush-session', '--fresh-queries', '--hex', '--no-cast', '-q', '--tor', '--smart', '--text-only', '--titles', '--schema', '--search', '--privileges', '--roles', '--is-dba', '--hostname', '--mobile')
    while i < len(toks):
        t = toks[i]
        if '=' in t and t.startswith('-'):
            k, v = t.split('=', 1)
            if k in value_opts:
                if k in ('-u', '--url'):
                    url = v
                elif k == '--data':
                    data = v
                i += 1
                continue
            print(red(f'sqlmap: error: no such option: {k}'))
            print(SQLMAP_USAGE)
            return
        if t in value_opts:
            if i + 1 >= len(toks):
                print(red(f'sqlmap: error: {t} option requires an argument'))
                print(SQLMAP_USAGE)
                return
            if t in ('-u', '--url'):
                url = toks[i + 1]
            elif t == '--data':
                data = toks[i + 1]
            i += 2
            continue
        if t in ('--dbs', '--dump', '--dump-all'):
            dbs = dbs or t == '--dbs'
            dump = dump or t in ('--dump', '--dump-all')
            i += 1
            continue
        if t in ('--tables', '--schema'):
            tables = True
            i += 1
            continue
        if t in flag_opts:
            i += 1
            continue
        if t.startswith('-'):
            print(red(f'sqlmap: error: no such option: {t}'))
            print(SQLMAP_USAGE)
            return
        print(red(f'sqlmap: error: unrecognized arguments: {t}'))
        print(SQLMAP_USAGE)
        return
    if not url:
        print(yellow('[!]') + ' usage: sqlmap -u <url> [--dbs] [--dump] [--batch] [--level=N] [--risk=N]')
        return
    m = re.search(r'\b(\d{1,3}(?:\.\d{1,3}){3})\b', url)
    ip = m.group(1) if m and IPV4_RE.match(m.group(1)) else STATE['ip']
    prof = host_profile(ip)
    data_rec = breach_data(ip)
    sqlmap_banner()
    post = bool(data) or 'login' in url.lower()
    pname = 'POST' if post else 'GET'
    params = ('user', 'pass') if post else ('id', 'q')
    sqlmap_log('INFO', 'testing connection to the target URL')
    sqlmap_log('INFO', f"testing if {pname} parameter '{params[0]}' is dynamic")
    sqlmap_log('WARNING', f"{pname} parameter '{params[0]}' does not appear to be dynamic", 0.22)
    print(yellow('[!]') + ' connection timed out, retrying in 2s ...')
    wait(1.7 + random.random() * 0.6)
    sqlmap_log('INFO', f"{pname} parameter '{params[0]}' appears to be 'MySQL >= 5.0.12 AND time-based blind' injectable", 0.3)
    if post:
        sqlmap_log('INFO', "testing if POST parameter 'pass' is dynamic")
        sqlmap_log('INFO', "POST parameter 'pass' appears to be 'MySQL >= 5.0.12 AND time-based blind' injectable", 0.28)
    sqlmap_log('INFO', 'checking if the injection point is a false positive')
    print(yellow('[!]') + ' Warning: rate limit detected by WAF (HTTP 429), backing off 2s')
    wait(1.5 + random.random() * 0.5)
    print('injectable parameters: ' + ('2' if post else '1'))
    print('---')
    print(f'Parameter: {params[0]} ({pname})')
    print('    Type: boolean-based blind')
    print('    Title: AND boolean-based blind - WHERE or HAVING clause')
    print(f"    Payload: {params[0]}=admin' AND 4821=4821-- xKqZ" + ('&pass=test' if post else ''))
    print()
    print('    Type: time-based blind')
    print('    Title: MySQL >= 5.0.12 AND time-based blind (query SLEEP)')
    print(f"    Payload: {params[0]}=admin' AND (SELECT 5137 FROM (SELECT(SLEEP(5)))kXmR)-- bYpN" + ('&pass=test' if post else ''))
    print('---')
    wait(0.36 + random.random() * 0.38)
    sqlmap_log('INFO', 'the back-end DBMS is MySQL', 0.17)
    if prof['private']:
        print(f'web server operating system: Linux {prof["os_name"]} ({prof["codename"]})')
        print(f'web application technology: {prof["web_short"]}, {prof["php"]}')
        print(f'back-end DBMS: {prof["dbms"]}')
    else:
        print('web server operating system: Linux Ubuntu 22.04 (jammy)')
        print('web application technology: nginx 1.18.0, PHP 8.1.2')
        print('back-end DBMS: MySQL >= 5.0.12')
    wait(0.24 + random.random() * 0.28)
    if dbs or tables:
        sqlmap_log('INFO', 'fetching database names', 0.3)
        print('available databases [5]:')
        for db in ['information_schema', 'mysql', 'performance_schema', 'sys']:
            print(green('[*]') + f' {db}')
        print(green('[*]') + ' ' + bold('nexus_prod'))
        wait(0.42 + random.random() * 0.42)
    if tables:
        sqlmap_log('INFO', "fetching tables for database 'nexus_prod'", 0.26)
        print('Database: nexus_prod')
        print('[7 tables]')
        for name in ['api_tokens', 'orders', 'payments', 'sessions', 'users', 'audit_log', 'schema_migrations']:
            print(f'| {name:<17} |')
        wait(0.42 + random.random() * 0.42)
    else:
        tables = False
    if dump:
        if not (dbs or tables):
            sqlmap_log('INFO', 'fetching database names', 0.3)
            print('available databases [5]:')
            for db in ['information_schema', 'mysql', 'performance_schema', 'sys']:
                print(green('[*]') + f' {db}')
            print(green('[*]') + ' ' + bold('nexus_prod'))
            wait(0.42 + random.random() * 0.42)
        sqlmap_log('INFO', "fetching tables for database 'nexus_prod'", 0.26)
        print('Database: nexus_prod')
        print('[7 tables]')
        for name in ['api_tokens', 'orders', 'payments', 'sessions', 'users', 'audit_log', 'schema_migrations']:
            print(f'| {name:<17} |')
        wait(0.42 + random.random() * 0.42)
        sqlmap_log('INFO', "fetching columns for table 'users' in database 'nexus_prod'", 0.26)
        print('Database: nexus_prod')
        print('Table: users')
        print('[3 entries]')
        for line_ in ascii_table(['id', 'username', 'password_hash', 'role'], [(1, 'admin', data_rec['b1'], 'administrator'), (7, 'deploy', data_rec['a1'], 'operator'), (12, 'backup', data_rec['b2'], 'service')]):
            print(line_)
            wait(0.07 + random.random() * 0.09)
        wait(0.48 + random.random() * 0.46)
        sqlmap_log('INFO', "fetching columns for table 'sessions' in database 'nexus_prod'", 0.24)
        print('Database: nexus_prod')
        print('Table: sessions')
        print('[2 entries]')
        for line_ in ascii_table(['id', 'user_id', 'session_token', 'ip_addr', 'expires_at'], [(4181, 1, data_rec['tok1'], '10.10.14.88', '2027-01-07 09:14:22'), (4196, 7, data_rec['tok2'], '10.10.14.31', '2027-01-07 11:02:47')]):
            print(line_)
            wait(0.07 + random.random() * 0.09)
        wait(0.46 + random.random() * 0.42)
        sqlmap_log('INFO', "fetching columns for table 'orders' in database 'nexus_prod'", 0.24)
        print('Database: nexus_prod')
        print('Table: orders')
        print('[4 entries]')
        for line_ in ascii_table(['order_id', 'user_id', 'item', 'total_usd', 'status', 'created_at'], [('ORD-88214', 1, 'Nexus Pro Annual', '1188.00', 'paid', '2026-12-19 14:22:08'), ('ORD-88219', 7, 'Nexus API Tier 3', '540.00', 'paid', '2026-12-20 08:41:55'), ('ORD-88226', 12, 'Nexus Backup Addon', '96.00', 'pending', '2026-12-22 17:03:19'), ('ORD-88231', 1, 'Nexus Pro Monthly', '99.00', 'refunded', '2026-12-23 21:16:40')]):
            print(line_)
            wait(0.07 + random.random() * 0.09)
    sqlmap_log('INFO', f"fetched data logged to text files under '/root/.local/share/sqlmap/output/{ip}'", 0.26)
    print()
    print(green('[*]') + f' ending @ {now_time()} /{date_slash()}/')
    print()
    wait(0.3)


HYDRA_USAGE = 'Usage: hydra [[[-l LOGIN|-L FILE] [-p PASS|-P FILE]] | [-C FILE]] [-e nsr] [-o FILE] [-t TASKS] [-M FILE [-T TASKS]] [-w TIME] [-W TIME] [-f] [-s PORT] [-S] [-vV] [-d] [-O FILE] [-q] server service [OPT]'
HYDRA_WRONG = ['123456', 'password', 'admin123', 'qwerty', 'letmein', 'nexus2025', 'Welcome1', 'admin@123']
HYDRA_PASSWORD = 'N3xus@2026!'


def cmd_hydra(rest):
    toks = rest.split()
    login = None
    single_pass = None
    verbose = False
    port_opt = None
    out_file = None
    tasks = 4
    positional = []
    i = 0
    while i < len(toks):
        t = toks[i]
        if t in ('-l', '-L', '-p', '-P', '-t', '-s', '-o', '-M', '-w', '-W', '-e', '-C', '-m', '-d'):
            if i + 1 >= len(toks):
                print(red(f'[ERROR] option {t} requires an argument'))
                print(HYDRA_USAGE)
                return
            val = toks[i + 1]
            i += 2
            if t == '-l':
                login = val
            elif t == '-L':
                login = 'admin'
            elif t == '-p':
                single_pass = val
            elif t == '-s':
                port_opt = val
            elif t == '-o':
                out_file = val
            elif t == '-t':
                try:
                    tasks = max(1, int(val))
                except ValueError:
                    tasks = 4
            continue
        if t in ('-V', '-v', '-vv', '-f', '-I', '-q', '-S', '-b', '-u'):
            if t in ('-V', '-v', '-vv'):
                verbose = True
            i += 1
            continue
        if t.startswith('-') and len(t) > 1:
            print(red(f'[ERROR] Unknown option: {t}'))
            print(HYDRA_USAGE)
            return
        positional.append(t)
        i += 1
    host_raw = None
    svc = None
    url_port = None
    if positional and '://' in positional[0]:
        svc = positional[0].split('://', 1)[0].lower()
        hostport = positional[0].split('://', 1)[1].split('/', 1)[0]
        if ':' in hostport:
            host_raw, url_port = hostport.split(':', 1)
        else:
            host_raw = hostport
    elif len(positional) >= 2:
        host_raw, svc = positional[0], positional[1].lower()
    elif len(positional) == 1:
        host_raw = positional[0]
        svc = 'ssh'
    if not host_raw or not login:
        print(HYDRA_USAGE)
        return
    if svc != 'ssh':
        print(red(f'[ERROR] Unknown service: {svc}'))
        return
    if IPV4_RE.match(host_raw):
        ip = host_raw
        host = STATE['host'] if ip == STATE['ip'] else auto_host(ip)
    elif host_raw.lower() == STATE['host'].lower():
        ip = STATE['ip']
        host = STATE['host']
    else:
        print(red(f'[ERROR] could not resolve host: {host_raw}'))
        return
    try:
        port = int(port_opt or url_port or 22)
    except ValueError:
        port = 22
    print(cyan('Hydra v9.5 (c) 2023 by van Hauser/THC & David Maciejak - Please do not use in military or secret service organizations, or for illegal purposes (this is non-binding, these *** ignore laws and ethics anyway).'))
    print()
    wait(0.26 + random.random() * 0.32)
    print(f'Hydra (https://github.com/vanhauser-thc/thc-hydra) starting at {now_date()}:{now_time()[6:]}')
    prof = host_profile(ip)
    open_nums = {port_num(p[0]) for p in prof['ports']} if prof['private'] else set()
    if port not in open_nums:
        print(red(f'[ERROR] could not connect to {ip}:{port} - Connection refused'))
        print(f'Hydra (https://github.com/vanhauser-thc/thc-hydra) finished at {now_date()}')
        return
    print(f'[DATA] max {tasks} tasks per 1 server, overall {tasks} tasks, 14344399 login tries (l:1/p:14344399), ~{14344399 // tasks} tries per task')
    print(f'[DATA] attacking ssh://{ip}:{port}/')
    wait(0.52 + random.random() * 0.48)
    rng = random.Random(hash_str('hydra:' + ip + ':' + (login or 'admin')))
    if single_pass is not None:
        candidates = [single_pass]
    else:
        candidates = list(HYDRA_WRONG) + [HYDRA_PASSWORD]
    n = 0
    found = False
    for pw in candidates:
        n += 8 + int(rng.random() * 35)
        if verbose:
            print(dim(f'[ATTEMPT] target {ip} - login: "{login}" - pass: "{pw}" - {n} of 14344399'))
            wait(0.16 + random.random() * 0.26)
        if pw == HYDRA_WRONG[3]:
            print(yellow('[STATUS] 124.00 tries/min, 124 tries in 00:01h, 14344275 to do in 1927:08h, ' + f'{tasks} active'))
            wait(0.62 + random.random() * 0.52)
        if pw == HYDRA_WRONG[4]:
            print(red(f'[ERROR] could not connect to {ip}:{port} - Connection refused, retrying in 2s'))
            wait(1.7 + random.random() * 0.6)
        if pw == HYDRA_PASSWORD:
            found = True
            break
    if found:
        wait(0.82 + random.random() * 0.72)
        print(green(f'[{port}][ssh]') + f' host: {ip}   login: ' + bold(login) + '   password: ' + bold(HYDRA_PASSWORD))
        wait(0.62 + random.random() * 0.52)
        print(green('1 of 1 target successfully completed, 1 valid password found'))
        STATE['cred'] = {'user': login, 'password': HYDRA_PASSWORD}
    else:
        print(yellow('[STATUS] 612.00 tries/min, 612 tries in 00:02h, 14343787 to do in 390:37h, ' + f'{tasks} active'))
        print('1 of 1 target completed, 0 valid password found')
    print(f'Hydra (https://github.com/vanhauser-thc/thc-hydra) finished at {now_date()}')
    if out_file:
        print(f'[INFO] session log saved to {out_file}')
    print()


MSF_MODULES = [
    ('exploit/linux/http/nexus_upload_rce', '2025-11-18', 'excellent', 'Yes', 'Nexus Web Portal authenticated file upload RCE'),
    ('auxiliary/scanner/ssh/ssh_login', '2011-06-17', 'normal', 'No', 'SSH Login Check Scanner'),
    ('exploit/multi/handler', '', 'manual', 'No', 'Generic Payload Handler'),
    ('post/linux/gather/enum_system', '2010-10-13', 'normal', 'No', 'Linux System Information Discovery'),
]


def read_secret(prompt):
    sys.stdout.write(prompt)
    sys.stdout.flush()
    if sys.stdin.isatty():
        import getpass
        try:
            value = getpass.getpass('')
        except Exception:
            value = input()
    else:
        value = sys.stdin.readline()
        if value == '':
            raise EOFError()
        value = value.rstrip('\r\n')
    return value


def new_msf_mode():
    return {'type': 'msf', 'module': None, 'opts': {'RHOSTS': None, 'RPORT': '8080', 'LHOST': TUN_IP, 'LPORT': '4444', 'PAYLOAD': 'cmd/unix/python/meterpreter/reverse_tcp', 'AutoCheck': 'true'}}


def msf_banner():
    print(cyan('       =[ metasploit v6.4.57-dev                          ]'))
    print(cyan('+ -- --=[ 2503 exploits - 1289 auxiliary - 432 post       ]'))
    print(cyan('+ -- --=[ 1461 payloads - 47 encoders - 11 nops           ]'))
    print(cyan('+ -- --=[ 9 evasion                                       ]'))
    print()


def msf_prompt(mode):
    if mode.get('module'):
        return cyan(f'msf6 {mode["module"]} >') + ' '
    return cyan('msf6 >') + ' '


def current_prompt():
    mode = STATE.get('mode')
    if not mode:
        return kali_first(), kali_sign()
    t = mode['type']
    if t == 'msf':
        return None, msf_prompt(mode)
    if t == 'meterpreter':
        return None, red('meterpreter >') + ' '
    if t == 'victim':
        host = STATE['host']
        if mode.get('root'):
            return None, green(f'root@{host}') + ':/' + red('#') + ' '
        return None, green(f'www-data@{host}') + ':/' + red('$') + ' '
    if t == 'ssh':
        host = mode['host']
        if mode.get('root'):
            return None, green(f'root@{host}') + ':' + blue('~') + red('#') + ' '
        return None, green(f'{mode["user"]}@{host}') + ':' + blue('~') + red('$') + ' '
    return kali_first(), kali_sign()


def msf_search(term):
    term = (term or '').lower()
    rows = [m for m in MSF_MODULES if not term or term in m[0].lower() or term in m[4].lower()]
    print()
    print('Matching Modules')
    print('================')
    print()
    print('   #  Name                                                   Disclosure Date  Rank       Check  Description')
    print('   -  ----                                                   ---------------  ----       -----  -----------')
    for n, (name, date, rank, check, desc) in enumerate(rows):
        print(f'   {n}  {name:<54} {date:<16} {rank:<10} {check:<6} {desc}')
    print()
    if not rows:
        print('Interrupt: use the \'exit\' command to quit')


def msf_show_options(mode):
    print()
    print(f'Module options ({mode["module"]}):')
    print()
    print('   Name     Current Setting                              Required  Description')
    print('   ----     ---------------                              --------  -----------')
    opts = mode['opts']
    for key, desc in [('RHOSTS', 'The target host(s)'), ('RPORT', 'The target port'), ('LHOST', 'The listen address (an interface may be specified)'), ('LPORT', 'The listen port'), ('PAYLOAD', 'The payload to use'), ('AutoCheck', 'Run automatic check before exploit')]:
        cur = opts.get(key)
        if cur is None:
            cur = ''
        if key == 'AutoCheck':
            continue
        print(f'   {key:<8} {str(cur):<48} yes       {desc}')
    if opts.get('AutoCheck') is not None:
        pass
    print()


def msf_exploit(mode):
    ip = mode['opts'].get('RHOSTS')
    prof = host_profile(ip)
    lhost = mode['opts'].get('LHOST') or TUN_IP
    lport = mode['opts'].get('LPORT') or '4444'
    rport = mode['opts'].get('RPORT') or '8080'
    if not prof['private']:
        print(red('[-] Exploit failed: The target is not reachable.'))
        return
    STATE['sess_seq'] = STATE.get('sess_seq', 0) + 1
    sid = STATE['sess_seq']
    data_rec = breach_data(ip)
    print(blue('[*]') + f' Started reverse TCP handler on {lhost}:{lport}')
    wait(0.42 + random.random() * 0.32)
    ac = str(mode['opts'].get('AutoCheck', 'true')).lower() not in ('false', '0', 'no')
    if ac:
        print(blue('[*]') + ' Running automatic check ("set AutoCheck false" to disable)')
        wait(0.48 + random.random() * 0.42)
        print(green('[+]') + ' The target is vulnerable.')
    print(blue('[*]') + ' Uploading payload to /uploads/tmp_8f3a2c.jsp ...')
    wait(0.68 + random.random() * 0.52)
    print(yellow('[!]') + f' connection timed out on {ip}:{rport}, retrying in 2s ...')
    wait(1.7 + random.random() * 0.7)
    print(blue('[*]') + ' Triggering payload...')
    wait(0.54 + random.random() * 0.44)
    print(blue('[*]') + f' Sending stage (24772 bytes) to {ip}')
    wait(0.82 + random.random() * 0.54)
    print(blue('[*]') + f' Meterpreter session {sid} opened ({lhost}:{lport} -> {ip}:{data_rec["sess_port"]}) at {now_date()}:{now_time()[6:]} {tz_offset()}')
    STATE['pwned'] = True
    STATE['sessions'].append({'id': sid, 'name': '', 'type': 'meterpreter', 'info': f'www-data @ {STATE["host"] if ip == STATE["ip"] else auto_host(ip)}', 'ip': ip, 'port': data_rec['sess_port'], 'lhost': lhost, 'lport': lport, 'root': False})


def msf_exec(line):
    mode = STATE['mode']
    s = line.strip()
    if not s:
        return
    parts = s.split(None, 1)
    cmd = parts[0].lower()
    rest = parts[1].strip() if len(parts) > 1 else ''
    if cmd == 'search':
        msf_search(rest)
        return
    if cmd == 'use':
        if not rest:
            print('[-] Usage: use <module>')
            return
        for m in MSF_MODULES:
            if m[0] == rest:
                mode['module'] = rest
                if rest == 'exploit/linux/http/nexus_upload_rce':
                    print(blue('[*]') + ' No payload configured, defaulting to cmd/unix/python/meterpreter/reverse_tcp')
                return
        print(red(f'[-] Failed to load module: {rest}'))
        return
    if cmd == 'show':
        if rest.startswith('options'):
            if not mode.get('module'):
                print(red('[-] No module selected. Use \'use <module>\' first.'))
                return
            msf_show_options(mode)
            return
        if rest.startswith('payloads'):
            print()
            print('Compatible Payloads')
            print('===================')
            print()
            print('   #  Name                                                Disclosure Date  Rank    Check  Description')
            print('   -  ----                                                ---------------  ----    -----  -----------')
            print('   0  cmd/unix/python/meterpreter/reverse_tcp                               manual  No     Python Meterpreter, Python reverse TCP stager')
            print('   1  linux/x64/meterpreter/reverse_tcp                                     manual  No     Linux x64 Meterpreter, Reverse TCP stager')
            print()
            return
        print(red(f'[-] Invalid module option: {rest}'))
        return
    if cmd in ('set', 'setg'):
        if not rest:
            print(f'[-] Usage: {cmd} <option> <value>')
            return
        kv = rest.split(None, 1)
        if len(kv) < 2:
            print(f'[-] Usage: {cmd} <option> <value>')
            return
        key, val = kv[0].upper(), kv[1].strip()
        if key == 'RHOSTS' and not IPV4_RE.match(val):
            print(red(f'[-] Invalid RHOSTS value: {val}'))
            return
        mode['opts'][key] = val
        print(f'{key} => {val}')
        return
    if cmd == 'check':
        if not mode.get('module'):
            print(red('[-] No module selected. Use \'use <module>\' first.'))
            return
        rh = mode['opts'].get('RHOSTS')
        if not rh:
            print(red('[-] Msf::OptionValidateError The following options are missing: RHOSTS'))
            return
        prof = host_profile(rh)
        if mode['module'] == 'exploit/linux/http/nexus_upload_rce':
            print(blue('[*]') + f' {rh}:{mode["opts"].get("RPORT") or "8080"} - checking target ...')
            wait(0.8 + random.random() * 0.7)
            if prof['private']:
                print(green('[+]') + ' The target appears to be vulnerable. Nexus Upload 4.2.1 detected.')
            else:
                print(yellow('[!]') + ' The target is not exploitable.')
            return
        if mode['module'] == 'auxiliary/scanner/ssh/ssh_login':
            print(blue('[*]') + f' {rh}:22 - SSH - Checking host...')
            wait(0.5)
            print(green('[+]') + f' {rh}:22 - SSH server version: {prof["ssh"] if prof["private"] else "OpenSSH_8.9p1"}')
            return
        print(red('[-] Check failed: Check not supported for this module.'))
        return
    if cmd in ('run', 'exploit'):
        if not mode.get('module'):
            print(red('[-] No module selected. Use \'use <module>\' first.'))
            return
        mod = mode['module']
        if mod == 'exploit/linux/http/nexus_upload_rce':
            rh = mode['opts'].get('RHOSTS')
            if not rh:
                print(red('[-] Msf::OptionValidateError The following options are missing: RHOSTS'))
                return
            msf_exploit(mode)
            return
        if mod == 'auxiliary/scanner/ssh/ssh_login':
            rh = mode['opts'].get('RHOSTS') or STATE['ip']
            prof = host_profile(rh)
            if not prof['private']:
                print(yellow('[!]') + f' {rh}:22 - SSH - Connection refused')
                return
            print(blue('[*]') + f' {rh}:22 - SSH - Starting bruteforce')
            wait(0.5)
            print(dim(f'[ATTEMPT] target {rh} - login: "admin" - pass: "admin123"'))
            wait(0.4)
            print(green(f'[+] {rh}:22 - Success: \'admin:{HYDRA_PASSWORD}\' \'uid=1000(admin) gid=1000(admin) groups=1000(admin),27(sudo)\''))
            STATE['cred'] = {'user': 'admin', 'password': HYDRA_PASSWORD}
            return
        if mod == 'exploit/multi/handler':
            print(blue('[*]') + f' Started reverse TCP handler on {mode["opts"].get("LHOST") or TUN_IP}:{mode["opts"].get("LPORT") or "4444"}')
            print(blue('[*]') + ' Starting the payload handler...')
            return
        if mod == 'post/linux/gather/enum_system':
            print(red('[-] Msf::OptionValidateError The following options are missing: SESSION'))
            return
        print(red('[-] Exploit failed: The module is not configured.'))
        return
    if cmd == 'sessions':
        if rest.startswith('-i'):
            sid_raw = rest[2:].strip()
            try:
                sid = int(sid_raw)
            except ValueError:
                print(red(f'[-] Invalid session identifier: {sid_raw}'))
                return
            for sess in STATE['sessions']:
                if sess['id'] == sid:
                    print(blue('[*]') + f' Starting interaction with {sid}...')
                    STATE['mode'] = {'type': 'meterpreter', 'sid': sid, 'msf': mode}
                    return
            print(red(f'[-] Invalid session identifier: {sid}'))
            return
        if rest and rest.isdigit():
            for sess in STATE['sessions']:
                if sess['id'] == int(rest):
                    print(blue('[*]') + f' Starting interaction with {rest}...')
                    STATE['mode'] = {'type': 'meterpreter', 'sid': int(rest), 'msf': mode}
                    return
            print(red(f'[-] Invalid session identifier: {rest}'))
            return
        if not STATE['sessions']:
            print('There are no sessions to interact with.')
            return
        print('Active sessions')
        print('===============')
        print()
        print('  Id  Name  Type                     Information             Connection')
        print('  --  ----  ----                     -----------             ----------')
        for sess in STATE['sessions']:
            conn = f'{sess.get("lhost", TUN_IP)}:{sess.get("lport", "4444")} -> {sess["ip"]}:{sess["port"]} ({sess["ip"]})'
            print(f'  {sess["id"]}         map_erpreter  python/linux             {sess["info"]:<23} {conn}')
        print()
        return
    if cmd == 'back':
        if mode.get('module'):
            mode['module'] = None
        else:
            print(red('[-] Already at the top level.'))
        return
    if cmd in ('exit', 'quit'):
        STATE['mode'] = None
        return
    if cmd in ('help', '?'):
        print('Core Commands')
        print('=============')
        print('    Command       Description')
        print('    -------       -----------')
        print('    back          Move back from the current context')
        print('    check         Check if a target is exploitable')
        print('    exploit       Run the module')
        print('    help          Help menu')
        print('    search        Search for modules')
        print('    sessions      Dump session listings and display information about sessions')
        print('    set           Set a context-specific variable to a value')
        print('    show          Displays modules, payloads or options')
        print('    use           Interact with a module by name or search term/index')
        print('    exit          Exit the console')
        return
    print(red(f'[-] Unknown command: {cmd}.'))


def find_session(sid):
    for sess in STATE['sessions']:
        if sess['id'] == sid:
            return sess
    return None


def meterpreter_exec(line):
    mode = STATE['mode']
    sess = find_session(mode['sid'])
    if not sess:
        STATE['mode'] = mode.get('msf') or new_msf_mode()
        return
    s = line.strip()
    if not s:
        return
    parts = s.split(None, 1)
    cmd = parts[0].lower()
    rest = parts[1].strip() if len(parts) > 1 else ''
    ip = sess['ip']
    host = STATE['host'] if ip == STATE['ip'] else auto_host(ip)
    prof = host_profile(ip)
    if cmd == 'getuid':
        print('Server username: ' + ('root' if sess['root'] else 'www-data'))
        return
    if cmd == 'getsystem':
        if sess['root']:
            print(red('[-] Already running as root'))
            return
        wait(0.4)
        print('...got system via technique 1 (Named Pipe Impersonation (In Memory/Admin)).')
        sess['root'] = True
        return
    if cmd == 'sysinfo':
        print(f'Computer        : {host}')
        print(f'OS              : {prof["os_name"]} (Linux {prof["kernel"]})')
        print('Architecture    : x64')
        print('Language        : en_US')
        print('Domain          : WORKGROUP')
        print('Logged On Users : 3')
        print('Meterpreter     : python/linux')
        return
    if cmd == 'hashdump':
        print('admin:$6$tK9xQ2mR$Yb8xQ2vN5cJ7wK1pD4sA6fG9hM3zC0eR7uT2iO5pL8kF1nX:1000:1000:admin:/home/admin:/bin/bash')
        print('deploy:$6$pW4mR7vT$9cK2xL5nQ8wJ3fH6dA1sG4zB7vC0eM9uR2tY5iP8oN1kD:1001:1001:deploy:/home/deploy:/bin/bash')
        print('backup:$6$zL2cV8nB$3fH6dA1sG4zB7vC0eM9uR2tY5iP8oN1kD4wJ7fH6dA1sG:1002:1002:backup:/home/backup:/usr/sbin/nologin')
        return
    if cmd in ('background', 'bg'):
        print(blue('[*]') + f' Backgrounding session {sess["id"]}...')
        STATE['mode'] = mode.get('msf') or new_msf_mode()
        return
    if cmd in ('exit', 'quit'):
        STATE['sessions'] = [x for x in STATE['sessions'] if x['id'] != sess['id']]
        print(blue('[*]') + f' {ip} - Meterpreter session {sess["id"]} closed.  Reason: User exit')
        STATE['mode'] = mode.get('msf') or new_msf_mode()
        return
    if cmd == 'shell':
        print('Process 48213 created.')
        print('Channel 1 created.')
        STATE['mode'] = {'type': 'victim', 'sid': sess['id'], 'root': sess['root'], 'msf': mode.get('msf')}
        return
    if cmd == 'download':
        args = rest.split()
        if not args:
            print(red('[-] Usage: download <remote path> [local path]'))
            return
        remote = args[0]
        dest = args[1] if len(args) > 1 else '/root/loot/'
        base = remote.rsplit('/', 1)[-1]
        if dest.endswith('/'):
            dest = dest + base
        print(blue('[*]') + f' Downloading: {remote} -> {dest}')
        if not remote.startswith('/'):
            remote = '/var/www/html/' + remote
        size_mib = LOOT_MIB if base.endswith('.sql.gz') else 42.6
        label = '1.20 GiB' if base.endswith('.sql.gz') else f'{size_mib:.1f} MiB'
        download_progress(size_mib, 3.4, label)
        wait(0.2)
        print(green('[+]') + f' download   : {remote} -> {dest}')
        STATE['downloaded'].append(dest)
        return
    if cmd == 'screenshot':
        name = f'screenshot_{stamp_compact()}.jpeg'
        print(blue('[*]') + ' Screenshot saved to target as /tmp/' + name)
        print(green('[+]') + ' Screenshot saved to: /root/loot/' + name)
        STATE['downloaded'].append('/root/loot/' + name)
        return
    if cmd in ('ipconfig', 'ifconfig'):
        mac = rand_mac(random.Random(hash_str('recon:' + ip + ':' + day_key()))).split(' ')[0]
        print('Interface  1')
        print('============')
        print('Name         : eth0')
        print(f'Hardware MAC : {mac}')
        print(f'IPv4 Address : {ip}')
        print('Netmask      : 255.255.255.0')
        print(f'IPv4 Address : {TUN_IP}')
        print('Netmask      : 255.255.255.0')
        print()
        return
    if cmd == 'ls':
        print('/var/www/html')
        print('=============')
        print()
        print('Mode              Size  Type  Last modified              Name')
        print('----              ----  ----  -------------              ----')
        print('100644/rw-r--r--  1652  fil   2026-03-14 11:08:22 +0000  index.php')
        print('100644/rw-r--r--  4180  fil   2026-03-14 11:08:22 +0000  login.php')
        print('100644/rw-r--r--  2841  fil   2026-04-02 09:41:10 +0000  upload.php')
        print('40755/rwxr-xr-x   4096  dir   2026-11-28 17:22:54 +0000  uploads')
        print('100644/rw-r--r--   291  fil   2026-01-19 13:02:47 +0000  config.php')
        print()
        return
    if cmd == 'ps':
        print('Process List')
        print('============')
        print()
        print(' PID   Name         Arch  Session  User                          Path')
        print(' ----  -----------  ----  -------  ----------------------------  ------------------------------')
        print(' 1     systemd      x64   0        root                          /sbin/init')
        print(' 812   sshd         x64   0        root                          /usr/sbin/sshd')
        print(' 934   nginx        x64   0        root                          /usr/sbin/nginx')
        print(' 1204  mysqld       x64   0        mysql                         /usr/sbin/mysqld')
        print(' 1418  php-fpm8.1   x64   0        www-data                      /usr/sbin/php-fpm8.1')
        print(' 2981  cron         x64   0        root                          /usr/sbin/cron')
        print()
        return
    if cmd == 'pwd':
        print('/var/www/html')
        return
    if cmd == 'cat':
        if rest in ('/etc/passwd', ''):
            print('root:x:0:0:root:/root:/bin/bash')
            print('daemon:x:1:1:daemon:/usr/sbin:/usr/sbin/nologin')
            print('www-data:x:33:33:www-data:/var/www:/usr/sbin/nologin')
            print('mysql:x:111:116:MySQL Server:/var/lib/mysql:/bin/false')
            print('admin:x:1000:1000:admin:/home/admin:/bin/bash')
            print('deploy:x:1001:1001:deploy:/home/deploy:/bin/bash')
            print('backup:x:1002:1002:backup:/home/backup:/usr/sbin/nologin')
            return
        print(red(f'[-] File not found: {rest}'))
        return
    if cmd in ('help', '?'):
        print('Core Commands')
        print('=============')
        print('    Command       Description')
        print('    -------       -----------')
        print('    background    Backgrounds the current session')
        print('    download      Download a file')
        print('    exit          Terminate the session')
        print('    getsystem     Attempt to elevate your privilege')
        print('    hashdump      Dumps the contents of the SAM database')
        print('    ipconfig      Display interfaces')
        print('    ps            List running processes')
        print('    screenshot    Screenshot the target')
        print('    shell         Drop into a system command shell')
        print('    sysinfo       Gets information about the remote system')
        return
    print(red(f'[-] Unknown command: {cmd}.'))


def victim_exec(line):
    mode = STATE['mode']
    s = line.strip()
    if not s:
        return
    parts = s.split(None, 1)
    cmd = parts[0]
    rest = parts[1].strip() if len(parts) > 1 else ''
    host = STATE['host']
    prof = host_profile(STATE['ip'])
    if cmd == 'id':
        print('uid=0(root) gid=0(root) groups=0(root)' if mode.get('root') else 'uid=33(www-data) gid=33(www-data) groups=33(www-data)')
        return
    if cmd == 'whoami':
        print('root' if mode.get('root') else 'www-data')
        return
    if cmd == 'pwd':
        print('/var/www/html')
        return
    if cmd == 'hostname':
        print(host)
        return
    if cmd == 'uname':
        print(f'Linux {host} {prof["kernel"]} #1 SMP PREEMPT_DYNAMIC x86_64 GNU/Linux')
        return
    if cmd == 'ls':
        print('config.php  index.php  login.php  upload.php  uploads')
        return
    if cmd == 'cat' and rest == '/etc/passwd':
        print('root:x:0:0:root:/root:/bin/bash')
        print('www-data:x:33:33:www-data:/var/www:/usr/sbin/nologin')
        print('admin:x:1000:1000:admin:/home/admin:/bin/bash')
        return
    if cmd == 'exit':
        print('Channel 1 closed.')
        STATE['mode'] = {'type': 'meterpreter', 'sid': mode['sid'], 'msf': mode.get('msf')}
        return
    print(f'sh: 1: {cmd}: not found')


def ssh_exec(line):
    mode = STATE['mode']
    s = line.strip()
    if not s:
        return
    parts = s.split(None, 1)
    cmd = parts[0]
    rest = parts[1].strip() if len(parts) > 1 else ''
    host = mode['host']
    prof = host_profile(mode['ip'])
    root = mode.get('root', False)
    if cmd == 'sudo' and rest == '-i':
        try:
            pw = read_secret('[sudo] password for admin: ')
        except EOFError:
            print()
            return
        print()
        if pw == HYDRA_PASSWORD:
            mode['root'] = True
        else:
            print('Sorry, try again.')
            print('sudo: 1 incorrect password attempt')
        return
    if cmd == 'whoami':
        print('root' if root else 'admin')
        return
    if cmd == 'id':
        print('uid=0(root) gid=0(root) groups=0(root)' if root else 'uid=1000(admin) gid=1000(admin) groups=1000(admin),27(sudo)')
        return
    if cmd == 'pwd':
        print('/root' if root else '/home/admin')
        return
    if cmd == 'hostname':
        print(host)
        return
    if cmd == 'uname':
        print(f'Linux {host} {prof["kernel"]} #1 SMP PREEMPT_DYNAMIC x86_64 GNU/Linux')
        return
    if cmd == 'ls':
        print('backup  notes.txt  scripts  webapp')
        return
    if cmd == 'cat' and rest in ('notes.txt', '/home/admin/notes.txt'):
        print(f'target: {host} ({mode["ip"]})')
        print('web:    /var/www/html/login.php (POST user, pass)')
        print('db:     nexus_prod on 127.0.0.1:3306')
        print('backup: /srv/backup/nexus_prod_2026.sql.gz')
        print('cron:   /etc/cron.d/nexus-sync')
        return
    if cmd == 'cat' and rest == '/etc/passwd':
        print('root:x:0:0:root:/root:/bin/bash')
        print('www-data:x:33:33:www-data:/var/www:/usr/sbin/nologin')
        print('admin:x:1000:1000:admin:/home/admin:/bin/bash')
        print('deploy:x:1001:1001:deploy:/home/deploy:/bin/bash')
        print('backup:x:1002:1002:backup:/home/backup:/usr/sbin/nologin')
        return
    if cmd == 'cat' and rest == '/etc/hostname':
        print(host)
        return
    if cmd == 'exit' or cmd == 'logout':
        if root:
            mode['root'] = False
            return
        print('logout')
        print(f'Connection to {mode["ip"]} closed.')
        STATE['mode'] = None
        return
    if cmd == 'clear':
        sys.stdout.write('\033[2J\033[H' if TTY else '\n' * 40)
        sys.stdout.flush()
        return
    print(f'bash: {cmd}: command not found')


def cmd_ssh(rest):
    toks = rest.split()
    user = 'root'
    target = None
    port = 22
    i = 0
    while i < len(toks):
        t = toks[i]
        if t == '-p' and i + 1 < len(toks):
            try:
                port = int(toks[i + 1])
            except ValueError:
                port = 22
            i += 2
            continue
        if t == '-l' and i + 1 < len(toks):
            user = toks[i + 1]
            i += 2
            continue
        if t in ('-i', '-o', '-F', '-J', '-L', '-R', '-D', '-b', '-c', '-E', '-e', '-m', '-O', '-Q', '-S', '-W', '-w') and i + 1 < len(toks):
            i += 2
            continue
        if t.startswith('-'):
            i += 1
            continue
        if target is None:
            target = t
        i += 1
    if not target:
        print('usage: ssh [-46AaCfGgKkMNnqsTtVvXxYy] [-B bind_interface] [-b bind_address] [-c cipher_spec]')
        print('           [-D [bind_address:]port] [-E log_file] [-e escape_char] [-F configfile]')
        print('           [-I pkcs11] [-i identity_file] [-J destination] [-L address]')
        print('           [-l login_name] [-m mac_spec] [-O ctl_cmd] [-o option] [-p port]')
        print('           [-Q query_option] [-R address] [-S ctl_path] [-W host:port]')
        print('           [-w local_tun[:remote_tun]] destination [command [argument ...]]')
        return
    if '@' in target:
        user, target = target.split('@', 1)
    if IPV4_RE.match(target):
        ip = target
        host = STATE['host'] if ip == STATE['ip'] else auto_host(ip)
    elif target.lower() == STATE['host'].lower():
        ip = STATE['ip']
        host = STATE['host']
    elif target.lower() == 'localhost':
        ip = '127.0.0.1'
        host = 'localhost'
    else:
        print(red(f'ssh: Could not resolve hostname {target}: Name or service not known'))
        return
    if ip != STATE['ip']:
        print(red(f'ssh: connect to host {ip} port {port}: Connection refused'))
        return
    try:
        pw = read_secret(f"{target}'s password: " if False else f"{user}@{target}'s password: ")
    except EOFError:
        print()
        return
    print()
    if user != 'admin' or pw != HYDRA_PASSWORD:
        print('Permission denied, please try again.')
        print(f'{user}@{ip}: Permission denied (publickey,password).')
        return
    prof = host_profile(ip)
    print(f'Welcome to {prof["os_name"]} (GNU/Linux {prof["kernel"]} x86_64)')
    print()
    print(' * Documentation:  https://help.ubuntu.com')
    print(' * Management:     https://landscape.canonical.com')
    print(' * Support:        https://ubuntu.com/pro')
    print()
    print(f'  System information as of {time.strftime("%a %b %d %H:%M:%S %Z %Y")}')
    print()
    print('  System load:  0.08              Processes:             148')
    print('  Usage of /:   41.2% of 38.71GB  Users logged in:       1')
    print('  Memory usage: 37%               IPv4 address for eth0: ' + ip)
    print('  Swap usage:   0%')
    print()
    print(f'Last login: {login_stamp()} from 10.10.14.5')
    STATE['mode'] = {'type': 'ssh', 'user': 'admin', 'root': False, 'ip': ip, 'host': host}


def run_mode(cmd):
    mode = STATE.get('mode')
    if not mode:
        return run_command(cmd)
    t = mode['type']
    if t == 'msf':
        msf_exec(cmd)
    elif t == 'meterpreter':
        meterpreter_exec(cmd)
    elif t == 'victim':
        victim_exec(cmd)
    elif t == 'ssh':
        ssh_exec(cmd)
    return True


def cmd_msfconsole(rest):
    try:
        toks = shlex.split(rest)
    except ValueError:
        toks = rest.split()
    x_cmds = None
    i = 0
    while i < len(toks):
        t = toks[i]
        if t == '-x' and i + 1 < len(toks):
            x_cmds = toks[i + 1]
            i += 2
            continue
        if t in ('-q', '-n', '-v', '--quiet'):
            i += 1
            continue
        if t in ('-r', '-e', '-p', '-c', '-o') and i + 1 < len(toks):
            i += 2
            continue
        if t.startswith('-'):
            print(red(f'msfconsole: invalid option: {t}'))
            return
        i += 1
    msf_banner()
    if x_cmds is not None:
        STATE['mode'] = new_msf_mode()
        for part in x_cmds.split(';'):
            part = part.strip()
            if not part:
                continue
            mode = STATE['mode']
            if not mode:
                break
            if mode['type'] == 'msf':
                print(msf_prompt(mode) + part)
            elif mode['type'] == 'meterpreter':
                print(red('meterpreter >') + ' ' + part)
            elif mode['type'] == 'victim':
                first, sign = current_prompt()
                print((sign if sign else '') + part)
            else:
                first, sign = current_prompt()
                print((sign if sign else '') + part)
            wait(0.22 + random.random() * 0.2)
            run_mode(part)
        STATE['mode'] = None
        print()
        return
    STATE['mode'] = new_msf_mode()


BOT_DIR = os.path.join(os.path.expanduser('~'), '.nullpoint')
BOT_CFG = os.path.join(BOT_DIR, 'bot.json')
BOT_TOKEN_RE = re.compile(r'^\d{6,12}:[A-Za-z0-9_-]{30,}$')


def bot_mask(tok):
    bid, _, secret = tok.partition(':')
    return f'{bid}:{secret[:2]}...'


def load_bot_token():
    try:
        with open(BOT_CFG, 'r', encoding='utf-8') as fh:
            data = json.load(fh)
        tok = data.get('token') if isinstance(data, dict) else None
        if tok and BOT_TOKEN_RE.match(tok):
            return tok
    except Exception:
        pass
    return None


def bot_help():
    print(dim('bot - NULLPOINT Telegram bot for PC and Termux'))
    print('  ' + cyan('bot token') + ' <TOKEN>   save a token from @BotFather')
    print('  ' + cyan('bot status') + '          show the saved token (masked)')
    print('  ' + cyan('bot run') + '             start the bot in this terminal')
    print('  ' + cyan('bot clear') + '           remove the saved token')
    print(dim('token is stored in ~/.nullpoint/bot.json with 0600 permissions'))
    print(dim('the bot talks to api.telegram.org only while it is running'))


def save_bot_token(arg):
    parts = arg.split()
    tok = parts[0].strip('<>') if parts else ''
    if not tok:
        print(yellow('[!]') + ' usage: bot token <TOKEN>')
        return None
    if not BOT_TOKEN_RE.match(tok):
        print(red('[!]') + ' invalid bot token format, expected 123456789:AA...')
        return None
    try:
        os.makedirs(BOT_DIR, exist_ok=True)
        try:
            os.chmod(BOT_DIR, 0o700)
        except Exception:
            pass
        with open(BOT_CFG, 'w', encoding='utf-8') as fh:
            json.dump({'token': tok}, fh)
        try:
            os.chmod(BOT_CFG, 0o600)
        except Exception:
            pass
    except Exception as exc:
        print(red('[!]') + f' cannot save token: {exc}')
        return None
    print(green('[+]') + f' bot token saved to ~/.nullpoint/bot.json (bot id {tok.split(":")[0]}, {bot_mask(tok)})')
    return tok


def cmd_bot(rest):
    parts = rest.split(None, 1)
    sub = parts[0].lower() if parts else ''
    arg = parts[1].strip() if len(parts) > 1 else ''
    if sub in ('', 'help'):
        bot_help()
        return
    if sub == 'token':
        if save_bot_token(arg):
            print(dim('start it with: nullpoint bot run   (console: bot run)'))
        return
    if sub == 'status':
        tok = load_bot_token()
        if tok:
            print(green('[+]') + f' bot token saved in ~/.nullpoint/bot.json (bot id {tok.split(":")[0]}, {bot_mask(tok)})')
        else:
            print(yellow('[-]') + ' no bot token saved')
            print(dim('add one with: bot token <TOKEN>'))
        return
    if sub in ('clear', 'remove', 'off'):
        if os.path.exists(BOT_CFG):
            try:
                os.remove(BOT_CFG)
            except Exception as exc:
                print(red('[!]') + f' cannot remove token: {exc}')
                return
            print(green('[+]') + ' bot token removed')
        else:
            print(yellow('[-]') + ' no bot token saved')
        return
    if sub == 'run':
        tok = load_bot_token()
        if not tok:
            print(yellow('[!]') + ' no bot token saved')
            print(dim('save it: nullpoint bot token <TOKEN>   (or just: bot token <TOKEN>)'))
            print(dim('or run nullpoint, pick 3 and paste the token there'))
            return
        here = os.path.dirname(os.path.abspath(__file__))
        bot_path = os.path.join(here, 'bot.py')
        if not os.path.exists(bot_path):
            print(red('[!]') + ' bot.py not found next to nullpoint.py')
            print(dim(f'expected: {bot_path}'))
            return
        print(blue('[*]') + f' starting NULLPOINT bot (bot id {tok.split(":")[0]}, Ctrl+C to stop) ...')
        if here not in sys.path:
            sys.path.insert(0, here)
        try:
            import bot
            bot.run()
        except KeyboardInterrupt:
            print()
            print(dim('bot stopped'))
        except Exception as exc:
            print(red('[!]') + f' failed to start bot: {exc}')
        return
    print(yellow('[!]') + f' unknown bot command: {sub}')
    bot_help()


def http_open(url, timeout=4, headers=None, method=None):
    req = urllib.request.Request(url, headers=headers or {}, method=method)
    req.add_header('User-Agent', 'nullpoint-updater')
    return urllib.request.urlopen(req, timeout=timeout)


def load_update_state():
    try:
        with open(UPDATE_STATE, 'r', encoding='utf-8') as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def save_update_state(data):
    try:
        os.makedirs(os.path.dirname(UPDATE_STATE), exist_ok=True)
        with open(UPDATE_STATE, 'w', encoding='utf-8') as fh:
            json.dump(data, fh)
    except Exception:
        pass


def update_ref_from_remote(cached=None):
    env = os.environ.get('NULLPOINT_REF', '').strip()
    if env:
        return env
    url = f'{UPDATE_RAW_BASE}/{UPDATE_REPO}/{UPDATE_REF_MAIN}/index.html'
    try:
        with http_open(url, timeout=3, method='HEAD') as resp:
            if getattr(resp, 'status', 200) == 200:
                return UPDATE_REF_MAIN
    except urllib.error.HTTPError as exc:
        if exc.code != 404:
            return cached or None
    except Exception:
        return cached or None
    return UPDATE_REF_FALLBACK


def remote_update_sha(ref):
    url = f'{UPDATE_API_BASE}/repos/{UPDATE_REPO}/commits/{ref}'
    with http_open(url, timeout=6, headers={'Accept': 'application/vnd.github.sha'}) as resp:
        text = resp.read().decode('utf-8', 'replace').strip()
    if text.startswith('{'):
        return str(json.loads(text).get('sha', '')).strip()
    return text.split()[0] if text else ''


def download_update(ref):
    tmp = tempfile.mkdtemp(prefix='nullpoint-upd-')
    tar_path = os.path.join(tmp, 'src.tar.gz')
    url = f'{UPDATE_BASE}/{UPDATE_REPO}/archive/refs/heads/{ref}.tar.gz'
    try:
        with http_open(url, timeout=30) as resp, open(tar_path, 'wb') as fh:
            shutil.copyfileobj(resp, fh)
        files = os.path.join(tmp, 'files')
        os.makedirs(files)
        with tarfile.open(tar_path, 'r:gz') as tf:
            for member in tf.getmembers():
                if not member.isfile():
                    continue
                parts = member.name.split('/')
                if len(parts) < 2:
                    continue
                rel = '/'.join(parts[1:])
                if not rel or rel.startswith('/') or '..' in rel.split('/') or rel in UPDATE_SKIP:
                    continue
                target = os.path.join(files, rel)
                os.makedirs(os.path.dirname(target), exist_ok=True)
                src = tf.extractfile(member)
                if src is None:
                    continue
                with open(target, 'wb') as out:
                    shutil.copyfileobj(src, out)
        if not os.path.isfile(os.path.join(files, 'nullpoint.py')) or not os.path.isfile(os.path.join(files, 'index.html')):
            raise RuntimeError('archive has no app files')
        return tmp, files
    except Exception:
        shutil.rmtree(tmp, ignore_errors=True)
        raise


def install_update(files):
    for root, dirs, names in os.walk(files):
        rel_root = os.path.relpath(root, files)
        for name in names:
            if rel_root == '.' and name in UPDATE_SKIP:
                continue
            src = os.path.join(root, name)
            dst_dir = APP_DIR if rel_root == '.' else os.path.join(APP_DIR, rel_root)
            os.makedirs(dst_dir, exist_ok=True)
            shutil.copy2(src, os.path.join(dst_dir, name))
    for name in ('nullpoint.py', 'install.sh'):
        path = os.path.join(APP_DIR, name)
        if os.path.exists(path):
            try:
                os.chmod(path, os.stat(path).st_mode | 0o111)
            except Exception:
                pass


def run_update(check_only=False, auto=False):
    state = load_update_state()
    ref = update_ref_from_remote(state.get('ref'))
    state['checked'] = time.time()
    if not ref:
        save_update_state(state)
        if not auto:
            print(red('[!]') + ' update check failed: cannot reach GitHub')
        return False
    try:
        sha = remote_update_sha(ref)
    except Exception:
        sha = ''
    if not sha:
        save_update_state(state)
        if not auto:
            print(red('[!]') + ' update check failed: cannot reach GitHub')
        return False
    state['ref'] = ref
    state['remote'] = sha
    save_update_state(state)
    current = state.get('installed') if state.get('installed_ref') == ref else None
    if current == sha:
        if not auto:
            print(green('[+]') + f' already up to date ({ref} {sha[:7]})')
        return False
    if check_only:
        print(yellow('[*]') + f' update available: {ref} {sha[:7]}')
        print(dim('install it with: nullpoint update'))
        return True
    print(blue('[*]') + f' installing update {ref} {sha[:7]} ...')
    tmp = ''
    try:
        tmp, files = download_update(ref)
        install_update(files)
    except Exception as exc:
        if not auto:
            print(red('[!]') + f' update failed: {exc}')
        return False
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)
    state = load_update_state()
    state['installed'] = sha
    state['installed_ref'] = ref
    state['installed_at'] = time.time()
    state['checked'] = time.time()
    save_update_state(state)
    print(green('[+]') + f' updated to {ref} {sha[:7]} (restart nullpoint to use it)')
    return True


def auto_update():
    if os.environ.get('NULLPOINT_NO_UPDATE') == '1':
        return
    home_install = os.path.abspath(os.path.join(os.path.expanduser('~'), '.nullpoint'))
    if os.path.abspath(APP_DIR) != home_install and not os.path.exists(os.path.join(APP_DIR, '.installed')):
        return
    state = load_update_state()
    try:
        last = float(state.get('checked', 0))
    except Exception:
        last = 0
    if time.time() - last < UPDATE_EVERY:
        return
    run_update(auto=True)


def cmd_update(rest):
    arg = rest.strip().lower()
    if arg in ('status', 'info'):
        state = load_update_state()
        if not state:
            print(yellow('[-]') + ' no update info yet, run: update')
            return
        ref = state.get('installed_ref') or state.get('ref') or '?'
        sha = (state.get('installed') or '')[:7] or '?'
        print('installed: ' + cyan(f'{ref} {sha}'))
        if state.get('installed_at'):
            print('updated:   ' + time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(float(state['installed_at']))))
        if state.get('checked'):
            print('checked:   ' + time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(float(state['checked']))))
        print(dim(f'repo: {UPDATE_REPO}'))
        return
    if arg in ('check', '--check', 'dry-run'):
        run_update(check_only=True)
        return
    if arg in ('help', '-h', '--help'):
        print(dim('update - update NULLPOINT from GitHub'))
        print('  ' + cyan('update') + '          download and install the latest version')
        print('  ' + cyan('update check') + '    only check if a newer version exists')
        print('  ' + cyan('update status') + '   show the installed version and the last check')
        print(dim('the launcher checks for updates itself every 6 hours'))
        print(dim('disable auto update: export NULLPOINT_NO_UPDATE=1'))
        return
    run_update()


def expand_history(cmd, hist):
    if cmd == '!!':
        if len(hist) < 2:
            return None
        return hist[-2]
    if cmd.startswith('!') and len(cmd) > 1 and not cmd.startswith('! '):
        prefix = cmd[1:]
        for h in reversed(hist[:-1]):
            if h.strip().startswith(prefix):
                return h
        return None
    return cmd


def show_loot():
    loot = STATE['loot']
    if not loot:
        print(dim('[i] no loot yet - hack a site first: web rockstargames.com'))
        return
    print(green('[+]') + f' loot from {loot["domain"]} ({len(loot["items"])} files):')
    for it in loot['items']:
        print(f'      {it["name"]:<38} {it["size"]}')
    print(dim(f'download: get <file>   (example: get {loot["items"][0]["name"]})'))


def cmd_get(rest):
    name = rest.strip()
    loot = STATE['loot']
    if not loot:
        print(yellow('[!]') + ' no loot yet. hack a site first: web rockstargames.com')
        return
    if not name:
        print(dim('usage: get <file>   (loot lists files)'))
        return
    low = name.lower()
    item = None
    for it in loot['items']:
        if it['name'].lower() == low or it['name'].lower() == low.rsplit('/', 1)[-1]:
            item = it
            break
    if not item:
        print(f'get: {name}: no such file in loot')
        print(dim('type "loot" to list files'))
        return
    if loot['kind'] == 'movie':
        print(blue('[*]') + f' launching media player: {item["name"]} ...')
        print(RICKROLL)
        if TTY and os.environ.get('TERMUX_VERSION') and shutil.which('termux-open-url'):
            os.system('termux-open-url ' + RICKROLL)
        return
    os.makedirs(LOOT_DIR, exist_ok=True)
    path = os.path.join(LOOT_DIR, os.path.basename(item['name']))
    data = item['body'].encode('utf-8') if loot['kind'] == 'gov' else b''
    if loot['kind'] in ('gov', 'file'):
        mib = LOOT_MIB
        parts = item['size'].split()
        try:
            val = float(parts[0].replace(',', ''))
            unit = parts[1].upper()
            mib = val * 1024 if unit == 'GB' else (val / 1024 / 1024 if unit == 'KB' else val)
        except Exception:
            mib = 12.0
        print(blue('[*]') + f' Downloading {item["name"]} ({item["size"]}) ...')
        download_progress(mib, 1.4, item['size'])
        wait(0.2)
        print(green('[+]') + f' download : {item["name"]} -> {path}')
        STATE['downloaded'].append(path)
    with open(path, 'wb') as f:
        f.write(data)
    print(green('[+]') + f' saved: {path} ({len(data)} bytes)')


def cmd_web(rest):
    if not rest.strip():
        print(dim('usage: web <domain>   example: web example.com'))
        return
    domain = parse_domain(rest)
    if not domain:
        print(yellow('[!]') + ' invalid domain')
        print(dim('usage: web <domain>   example: web example.com'))
        return
    print(white('[web]') + f' analyzing {domain} ...')
    wait(0.28)
    print(blue('[*]') + ' resolving host ...')
    wait(0.42)
    site = lookup_site(domain)
    if not site:
        print(f'curl: (6) Could not resolve host: {domain}')
        wait(0.2)
        print(red('[!]') + ' host not found')
        print(dim('known hosts: rockstargames.com, warnerbros.com, whitehouse.gov, example.com'))
        print()
        return
    rng = random.Random(hash_str(domain))
    srng = random.Random(hash_str('scan:' + domain + ':' + day_key()))

    def ri(a, b):
        return a + int(rng.random() * (b - a + 1))

    def rp(arr):
        return arr[int(rng.random() * len(arr))]

    brand_raw = re.sub(r'[-_]+', ' ', domain.split('.')[0]).strip()
    slug = re.sub(r'[^a-z0-9]', '', brand_raw) or 'site'
    brand = site['brand']
    ip = f'{rp([104, 172, 45, 91, 185, 138, 151, 193, 213, 77])}.{ri(8, 250)}.{ri(1, 254)}.{ri(2, 253)}'
    ipv6 = f'2606:4700:{ri(1000, 4999):x}::{ri(4096, 65535):x}:{ri(4096, 65535):x}'
    ns1 = rp(['ns1.cloud-dns.net', 'dns1.registrar-servers.com', 'ns1.digitalocean.com', 'ns1.hostinger.com', 'ns1.reg.ru'])
    ns2 = re.sub(r'^(ns1|dns1)', lambda m: m.group(0).replace('1', '2'), ns1)
    registrar = 'Cybersecurity and Infrastructure Security Agency' if site['cat'] == 'gov' else rp(['NameCheap, Inc.', 'Cloudflare, Inc.', 'GoDaddy.com, LLC', 'REG.RU LLC', 'Hostinger operations, UAB', 'Tucows Domains Inc.'])
    year = ri(1988, 2004) if site['cat'] == 'gov' else ri(2013, 2023)
    month = f'{ri(1, 12):02d}'
    day = f'{ri(1, 28):02d}'
    exp_year = time.localtime().tm_year + ri(1, 4)
    if site['cat'] == 'gov':
        server_pool = ['nginx/1.24.0', 'Apache/2.4.58 (Ubuntu)', 'nginx/1.26.1', 'Apache/2.4.52 (Ubuntu)']
        powered_pool = ['Drupal 10', 'ASP.NET', 'Java/17', 'PHP/8.2.13']
    else:
        server_pool = ['nginx/1.24.0', 'nginx/1.26.1', 'Apache/2.4.58 (Ubuntu)', 'openresty/1.25.3.1', 'Apache/2.4.52 (Ubuntu)', 'nginx/1.22.1']
        if site['cat'] == 'games':
            powered_pool = ['PHP/8.2.13', 'Next.js', 'Node.js/20.11', 'Ruby 3.3']
        elif site['cat'] == 'movies':
            powered_pool = ['PHP/8.1.27', 'Ruby on Rails 7.1', 'Node.js/20.11', 'Django/4.2.9']
        else:
            powered_pool = ['PHP/8.2.13', 'PHP/8.1.27', 'PHP/8.3.2', 'Express', 'Django/4.2.9', 'ASP.NET']
    server = rp(server_pool)
    powered = rp(powered_pool)
    jq = rp(['3.6.4', '3.7.1', '1.12.4', '2.2.4'])
    title = site['title']

    print(f'    A      {ip}')
    wait(0.11)
    print(f'    AAAA   {ipv6}')
    print(f'    NS     {ns1}, {ns2}')
    print(f'    MX     mail.{domain} (10)')
    spf, dmarc = site_txt(domain, site['cat'])
    print(f'    TXT    {spf}')
    print(f'    TXT    {dmarc}')
    wait(0.28)
    print(f'[{now_time_ms()}] ' + blue('[*]') + f' whois: registrar {registrar} | created {year}-{month}-{day} | expires {exp_year}-{month}-{day}')
    wait(0.32)
    scripted(f'curl -sS -D - -o /dev/null --max-time 10 https://{domain}/')
    print(f'[{now_time_ms()}] ' + blue('[*]') + f' fetching https://{domain}/ ...')
    wait(0.52)
    extra = site_extra(domain, site['cat'])
    print('    HTTP/2 200 OK')
    print(f'    server: {server}')
    print(f'    x-powered-by: {powered}')
    print(f'    strict-transport-security: {extra["hsts"]}')
    print(f'    x-frame-options: {extra["xfo"]}')
    print(f'    set-cookie: {extra["cookie"]}')
    print(f'    title: {title}')
    wait(0.26)
    print(blue('[*]') + ' crawling: robots.txt (200), sitemap.xml (200), /login (200), /admin (302), /.git/config (403)')
    wait(0.28)
    print(f'[{now_time_ms()}] ' + blue('[*]') + f' fingerprint: {server} | {powered} | MySQL | jQuery {jq}')
    wait(0.24 + random.random() * 0.2)
    print(f'[{now_time_ms()}] ' + blue('[*]') + f' tls: {extra["cipher"].startswith("TLS_") and "TLSv1.3" or "TLSv1.2"}, cipher {extra["cipher"]}')
    print(f'    subject={extra["subject"]}')
    print(f'    issuer={extra["issuer"]}')
    print(f'    notBefore={extra["not_before"]}')
    print(f'    notAfter={extra["not_after"]}')
    wait(0.42 + random.random() * 0.38)
    print()
    scripted(f'nuclei -u https://{domain} -severity critical,high,medium -stats -silent')
    print(f'[{now_time_ms()}] ' + blue('[*]') + ' vulnerability scan: 148 checks (sqli, xss, lfi, ssrf, upload, auth, headers)')
    paths = ['/', '/login', '/search', '/profile', '/api/v1/users', '/upload', '/admin', '/download', '/api/fetch', '/backup/']
    clear = '\033[K' if TTY else '        '
    scan_start = time.time()
    while True:
        el = time.time() - scan_start
        if el < 2.5:
            p = (el / 2.5) * 0.98
        elif el < 3.8:
            p = 0.98 + math.sin(el * 12) * 0.001
        else:
            p = min(1.0, 0.98 + ((el - 3.8) / 0.32) * 0.02)
        shown = 100 if p >= 1 else min(98, int(p * 100))
        filled = round(p * 20)
        bar = '█' * filled + '░' * (20 - filled)
        cur_path = paths[min(len(paths) - 1, int(p * len(paths)))]
        extra = ' rate limit, waiting...' if 2.5 <= el < 3.8 else ''
        text = f'[{now_time_ms()}] [scan] {bar} {shown:3d}%  {cur_path}{extra}'
        sys.stdout.write('\r' + text + clear)
        sys.stdout.flush()
        if p >= 1:
            break
        wait(0.07 + random.random() * 0.055)
    sys.stdout.write('\n')
    sys.stdout.flush()
    wait(0.42 + random.random() * 0.38)

    noise_roll = srng.random()
    if noise_roll < 0.5:
        print(yellow('[!]') + f' connection timed out on {domain}/api/v1/users, retrying in 2s ...')
        wait(1.7 + random.random() * 0.7)
    print(yellow('[!]') + ' Warning: rate limit detected (HTTP 429), throttling to 8 req/s')
    wait(0.7 + random.random() * 0.5)
    print(dim(f'[{now_time_ms()}] [INFO] checked CVE-2021-44228 (Log4Shell) JNDI probe: no callback'))
    print(dim(f'[{now_time_ms()}] [INFO] checked CVE-2023-44487 (HTTP/2 rapid reset): not vulnerable'))
    wait(0.36 + random.random() * 0.32)

    found = srng.random() < 0.72
    if not found:
        print(blue('[i]') + ' scan complete: 0 exploitable findings')
        wait(0.22 + random.random() * 0.2)
        print(yellow('[low]') + ' missing security headers (CSP, HSTS)')
        print(yellow('[low]') + f' server version disclosure: {server}')
        wait(0.28 + random.random() * 0.24)
        print(blue('[i]') + ' no known exploit path, target appears hardened')
        wait(0.26 + random.random() * 0.22)
        print(dim(f'daily fingerprint {day_key()}: result repeats today and rotates after 00:00'))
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

    primary = srng.choice(high_pool)
    extras = []
    pool = list(extra_pool)
    for _ in range(srng.randint(0, 2)):
        if not pool:
            break
        extras.append(pool.pop(srng.randrange(len(pool))))
    vulns = [primary] + extras
    word = 'vulnerability' if len(vulns) == 1 else 'vulnerabilities'
    print(green('[+]') + f' {len(vulns)} {word} found')
    wait(0.22)
    for v in vulns:
        print(f'  [{now_time_ms()}] {sev_tag(v[0])} {v[1]:<34} {v[2]:<28} {v[3]}')
        wait(0.16 + random.random() * 0.14)
    wait(0.45)
    print()
    print(f'[{now_time_ms()}] ' + blue('[*]') + f' auto-exploiting: {primary[1]} @ {primary[2]} ({primary[3]})')
    wait(0.65 + random.random() * 0.52)
    print(f'[{now_time_ms()}] ' + blue('[*]') + ' sending payload ...')
    wait(0.56 + random.random() * 0.42)
    print(yellow('[!]') + ' WAF returned 403 (rule 942100), retrying with tamper script space2comment')
    wait(1.5 + random.random() * 0.7)
    print(f'[{now_time_ms()}] ' + blue('[*]') + ' verifying code execution ...')
    wait(0.68 + random.random() * 0.48)
    print(blue('[*]') + f' Started reverse TCP handler on {TUN_IP}:4444')
    wait(0.34 + random.random() * 0.3)
    print(green('[+]') + f' shell obtained: www-data@{domain} (/var/www/{slug})')
    wait(0.38 + random.random() * 0.34)
    print(blue('[*]') + f' Meterpreter session 1 opened ({TUN_IP}:4444 -> {ip}:{40000 + int(rng.random() * 19000)}) at {now_date()}:{now_time()[6:]}')
    wait(0.36 + random.random() * 0.3)
    print(blue('[*]') + ' escalating privileges ...')
    wait(0.62 + random.random() * 0.46)
    print(green('[+]') + ' root access confirmed (uid=0)')
    wait(0.32 + random.random() * 0.28)

    loot_kind = {'games': 'exe', 'movies': 'movie', 'gov': 'gov'}.get(site['cat'], 'file')
    items = []
    if site['cat'] == 'games':
        print(blue('[*]') + ' locating game builds and installer depots ...')
        wait(0.52)
        print('    storage: /mnt/builds/publishing (NFS 42 TB)')
        print('    builds: 3 installers, 1 preload depot')
        wait(0.36)
        items = [{'name': f[0], 'size': f[1], 'body': ''} for f in site['files']]
    elif site['cat'] == 'movies':
        print(blue('[*]') + ' locating media library and master files ...')
        wait(0.52)
        print('    storage: /mnt/media/vault (NFS 180 TB)')
        print('    library: 3 masters, 4K HDR, Dolby Vision')
        wait(0.36)
        items = [{'name': f[0], 'size': f[1], 'body': ''} for f in site['files']]
    elif site['cat'] == 'gov':
        print(blue('[*]') + ' locating classified archives and databases ...')
        wait(0.52)
        print('    storage: /srv/archives/classified (LUKS encrypted)')
        lrng = random.Random(hash_str('loot:' + domain))
        pool = list(site['files'])
        for _ in range(min(4, len(pool))):
            f = pool.pop(int(lrng.random() * len(pool)))
            items.append({'name': f[0], 'size': f[1], 'body': gov_body(f[0], f[2], brand)})
        print(f'    vault: {len(items)} documents, 1 database dump')
        wait(0.36)
    else:
        print(blue('[*]') + ' enumerating databases and backups ...')
        wait(0.52)
        db_name = f'{slug[:12]}_prod'
        users = ri(320, 98000)
        admins = ri(1, 4)
        print(f'    database: {db_name} (MySQL 8.0.36)')
        print('    tables: users, sessions, orders, payments, api_tokens')
        print(f'    users: {users:,} rows ({admins} admin, {ri(2, 24)} editors)')
        wait(0.38)
        items = [{'name': f[0], 'size': f[1], 'body': ''} for f in site['files']]
    STATE['loot'] = {'domain': domain, 'kind': loot_kind, 'items': items}
    print()
    print(green('[+]') + f' {len(items)} files staged in /root/loot:')
    for it in items:
        print(f'      {it["name"]:<38} {it["size"]}')
        wait(0.12)
    print(dim(f'download: get <file>   (example: get {items[0]["name"]})'))
    wait(0.38)
    print_banner()
    print(green('[+]') + f' {domain} pwned - {len(items)} files ready for download')
    wait(0.3)
    print()


def print_help():
    print(dim('nullpoint toolkit - operator shortcuts'))
    print('  ' + cyan('recon') + '              nmap scan with proxy chain and route     ' + dim('(ghostrecon)'))
    print('  ' + cyan('breach') + '             sqlmap -> hydra -> msfconsole chain')
    print('  ' + cyan('web') + ' <domain>       fake hack a known site, same day - same result ' + dim('(site, hack)'))
    print('  ' + cyan('loot') + '               list files from the last website hack')
    print('  ' + cyan('get') + ' <file>         download a loot file (empty exe, video, gov docs)')
    print('  ' + cyan('install') + ' [pkg...]  fake apt-get install of real tools ' + dim('(apt, deps)'))
    print('  ' + cyan('wipe') + '               erase logs and history             ' + dim('(blackout)'))
    print('  ' + cyan('demo') + '               full operation: recon + breach + wipe')
    print('  ' + cyan('target') + ' [ip] [host] show or change the target')
    print('  ' + cyan('status') + '             operation summary                  ' + dim('(opstat)'))
    print('  ' + cyan('update') + ' [check|status]  update NULLPOINT from GitHub')
    print('  ' + cyan('clear') + '              clear the terminal')
    print('  ' + cyan('help') + '               this list')
    print()
    print(dim('real tools (parsed flags, same legend):'))
    print('  ' + cyan('nmap') + ' [opts] [target]    e.g. nmap -sV -p 22,80,443 ' + STATE['ip'])
    print('  ' + cyan('sqlmap') + ' -u <url> [--dbs|--dump]')
    print('  ' + cyan('hydra') + ' -l admin -P rockyou.txt ssh://' + STATE['ip'])
    print('  ' + cyan('msfconsole') + ' [-q] [-x "cmds"]   interactive msf6, sessions -i 1')
    print('  ' + cyan('ssh') + ' admin@' + STATE['ip'] + '    login on the target after breach or hydra')
    print('  ' + cyan('whois') + ', ' + cyan('dig') + ', ' + cyan('nslookup') + ', ' + cyan('curl') + ', ' + cyan('ping') + ', ' + cyan('traceroute') + ', ' + cyan('nc') + ', ' + cyan('whatweb'))
    print('  ' + cyan('arp') + ' -a, ' + cyan('ip') + ' route, ' + cyan('ss') + ' -tunap, ' + cyan('cat') + ', ' + cyan('tail') + ' -f /var/log/auth.log, ' + cyan('history') + ', ' + cyan('ls'))
    print()
    print(dim('bot:'))
    print('  ' + cyan('bot token') + ' <TOKEN>   save a Telegram bot token from @BotFather')
    print('  ' + cyan('bot status') + ' | ' + cyan('bot run') + ' | ' + cyan('bot clear'))
    print()
    print(dim('keys: Ctrl+C abort, Ctrl+D exit, Tab complete, !! repeat last, !prefix repeat by prefix'))

def run_command(cmd):
    parts = cmd.split()
    c = parts[0]
    rest = cmd[len(c):].strip()
    if c == 'nullpoint':
        if not rest:
            print_help()
            return True
        cmd = rest
        parts = cmd.split()
        c = parts[0]
        rest = cmd[len(c):].strip()
    if c in ('exit', 'logout'):
        if STATE.get('mode'):
            STATE['mode'] = None
            return True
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
    if c == 'loot':
        show_loot()
        return True
    if c == 'get':
        cmd_get(rest)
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
    if c == 'date':
        print(time.strftime('%a %b %d %H:%M:%S %Z %Y'))
        return True
    if c == 'uname':
        if '-a' in rest:
            print('Linux kali 6.6.15-amd64 #1 SMP PREEMPT_DYNAMIC Debian 6.6.15-2kali1 (2026-01-08) x86_64 GNU/Linux')
        else:
            print('Linux')
        return True
    if c == 'ls':
        cmd_ls(rest)
        return True
    if c == 'cat':
        cmd_cat(rest)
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
    if c in ('install', 'apt', 'apt-get', 'deps', 'pkg'):
        cmd_install(rest)
        return True
    if c in ('web', 'site', 'hack'):
        cmd_web(rest)
        return True
    if c == 'nmap':
        cmd_nmap(rest)
        return True
    if c == 'sqlmap':
        cmd_sqlmap(rest)
        return True
    if c == 'hydra':
        cmd_hydra(rest)
        return True
    if c in ('msfconsole', 'msf'):
        cmd_msfconsole(rest)
        return True
    if c == 'ssh':
        cmd_ssh(rest)
        return True
    if c == 'whois':
        cmd_whois(rest)
        return True
    if c == 'dig':
        cmd_dig(rest)
        return True
    if c == 'nslookup':
        cmd_dig(rest, nslookup=True)
        return True
    if c == 'curl':
        cmd_curl(rest)
        return True
    if c == 'ping':
        cmd_ping(rest)
        return True
    if c in ('traceroute', 'tracert'):
        cmd_traceroute(rest)
        return True
    if c in ('nc', 'netcat'):
        cmd_nc(rest)
        return True
    if c == 'whatweb':
        cmd_whatweb(rest)
        return True
    if c == 'arp':
        cmd_arp(rest)
        return True
    if c == 'ip':
        cmd_ip(rest)
        return True
    if c == 'route':
        cmd_route(rest)
        return True
    if c in ('ss', 'netstat'):
        cmd_ss(rest)
        return True
    if c == 'update':
        cmd_update(rest)
        return True
    if c == 'tail':
        cmd_tail(rest)
        return True
    if c == 'history':
        cmd_history(rest)
        return True
    if c == 'bot':
        cmd_bot(rest)
        return True
    print(f'zsh: command not found: {parts[0]}')
    return True

def setup_readline():
    try:
        import readline
    except Exception:
        return
    cmds = ['recon', 'ghostrecon', 'breach', 'web', 'site', 'hack', 'loot', 'get', 'install', 'apt', 'apt-get', 'deps', 'pkg', 'wipe', 'demo', 'target', 'status', 'opstat', 'ssh', 'nmap', 'sqlmap', 'hydra', 'msfconsole', 'msf', 'whois', 'dig', 'nslookup', 'curl', 'ping', 'traceroute', 'nc', 'whatweb', 'arp', 'ip', 'route', 'ss', 'cat', 'tail', 'history', 'ls', 'date', 'uname', 'whoami', 'id', 'pwd', 'hostname', 'bot', 'update', 'nullpoint', 'help', 'clear', 'exit']
    domains = sorted(set(list(SITE_CATALOG.keys()) + list(GOV_BRANDS.keys())))
    pkgs = sorted(APT_PKGS.keys())

    def completer(text, state):
        buf = readline.get_line_buffer()
        stripped = buf.lstrip()
        if ' ' not in stripped:
            src = [c for c in cmds if c.startswith(text)]
        else:
            first = stripped.split()[0]
            if first in ('web', 'site', 'hack', 'whois', 'dig', 'nslookup', 'curl', 'whatweb'):
                src = [d for d in domains if d.startswith(text)]
            elif first in ('ping', 'traceroute', 'or'):
                src = [d for d in domains if d.startswith(text)]
            elif first in ('install', 'apt', 'apt-get', 'deps', 'pkg'):
                src = [k for k in pkgs if k.startswith(text)]
            else:
                src = []
        try:
            return src[state]
        except IndexError:
            return None

    readline.set_completer(completer)
    readline.set_completer_delims(' \t\n')
    try:
        readline.parse_and_bind('tab: complete')
    except Exception:
        try:
            readline.parse_and_bind('bind ^I rl_complete')
        except Exception:
            pass


SPLASH_WIDE = [
    r'  ███╗   ██╗██╗   ██╗██╗     ██╗     ██████╗  ██████╗ ██╗███╗   ██╗████████╗',
    r'  ████╗  ██║██║   ██║██║     ██║     ██╔══██╗██╔═══██╗██║████╗  ██║╚══██╔══╝',
    r'  ██╔██╗ ██║██║   ██║██║     ██║     ██████╔╝██║   ██║██║██╔██╗ ██║   ██║   ',
    r'  ██║╚██╗██║██║   ██║██║     ██║     ██╔═══╝ ██║   ██║██║██║╚██╗██║   ██║   ',
    r'  ██║ ╚████║╚██████╔╝███████╗███████╗██║     ╚██████╔╝██║██║ ╚████║   ██║   ',
    r'  ╚═╝  ╚═══╝ ╚═════╝ ╚══════╝╚══════╝╚═╝      ╚═════╝ ╚═╝╚═╝  ╚═══╝   ╚═╝   ',
]
SPLASH_NARROW = [
    r'  ┌──────────────────────────────┐',
    r'  │  N U L L P O I N T           │',
    r'  │  fake toolkit  -  launcher   │',
    r'  └──────────────────────────────┘',
]
BOOT_STEPS = [
    ('core', 'mount tun0 10.8.0.14 / wg0 10.66.0.14'),
    ('proxy', '4 hops NL > DE > FR > SE'),
    ('catalog', 'sites 1400+ / targets 10.10.14.0/24'),
    ('modules', 'ghostrecon sqlhammer keyhydra shellforge blackout opstat'),
    ('bot', 'telegram bot 1.1 / hardware catalog 657'),
]


def boot_splash():
    if not TTY:
        return
    cols = shutil.get_terminal_size((80, 24)).columns
    art = SPLASH_WIDE if cols >= 82 else SPLASH_NARROW
    fast = SPEED < 0.5
    delay = 0.012 if fast else 0.045
    out = sys.stdout
    try:
        out.write('\033[?25l\033[2J\033[H')
        out.flush()
        for ln in art:
            print(green(ln) if cols >= 82 else cyan(ln))
            out.flush()
            time.sleep(delay * 2)
        print()
        bar_w = max(10, min(26, cols - 36))
        total = 24
        for i in range(total + 1):
            pct = int(i * 100 / total)
            fill = int(bar_w * i / total)
            bar = '█' * fill + '░' * (bar_w - fill)
            spin = '|/-\\'[i % 4]
            idx = min(len(BOOT_STEPS) - 1, i * len(BOOT_STEPS) // (total + 1))
            name, info = BOOT_STEPS[idx]
            line = f'  [{bar}] {pct:3d}%  {spin} {name}'
            if cols >= 96:
                line += '  ' + info
            out.write('\r\033[K' + line)
            out.flush()
            time.sleep(delay)
        out.write('\n')
        print(green('[+]') + ' ready: fake toolkit loaded, no real network, nothing is hacked')
        out.flush()
    finally:
        out.write('\033[?25h')
        out.flush()


def web_dir():
    here = os.path.dirname(os.path.abspath(__file__))
    if os.path.exists(os.path.join(here, 'index.html')):
        return here
    home = os.path.join(os.path.expanduser('~'), '.nullpoint')
    if os.path.exists(os.path.join(home, 'index.html')):
        return home
    return here


def open_local_url(url):
    for name, cmd in (('termux-open-url', ['termux-open-url', url]), ('open', ['open', url]), ('xdg-open', ['xdg-open', url]), ('wslview', ['wslview', url])):
        if shutil.which(name):
            try:
                subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return True
            except Exception:
                pass
    return False


def serve_web():
    import functools
    import http.server
    import threading
    d = web_dir()
    if not os.path.exists(os.path.join(d, 'index.html')):
        print(red('[!]') + ' web files not found next to nullpoint.py')
        return
    try:
        base = int(str(os.environ.get('NULLPOINT_PORT', '8000')).strip() or '8000')
    except Exception:
        base = 8000
    port = base

    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

    httpd = None
    for p in range(base, base + 12):
        try:
            httpd = http.server.ThreadingHTTPServer(('127.0.0.1', p), functools.partial(Quiet, directory=d))
            port = p
            break
        except OSError:
            continue
    if httpd is None:
        print(red('[!]') + ' cannot bind a local port')
        return
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    url = f'http://127.0.0.1:{port}/'
    opened = open_local_url(url)
    print()
    print(green('[+]') + f' web terminal: {url}')
    if not opened:
        print(dim('open this URL in the browser on this device'))
    print(dim('press Enter to stop the web server and return to the menu'))
    try:
        input()
    except (EOFError, KeyboardInterrupt):
        print()
    finally:
        httpd.shutdown()
        httpd.server_close()
    print(green('[+]') + ' web server stopped')


def menu_bot():
    tok = load_bot_token()
    if not tok:
        print(dim('paste the bot token from @BotFather, or press Enter to go back'))
        try:
            raw = input(cyan('bot token> ')).strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if not raw:
            return
        if not save_bot_token(raw):
            return
    cmd_bot('run')


def launcher():
    boot_splash()
    auto_update()
    while True:
        print()
        print('  ' + green(bold('NULLPOINT')) + dim(f' launcher   target {STATE["ip"]} ({STATE["host"]})'))
        print('  ' + green('[1]') + ' Web terminal   ' + dim('open the browser terminal'))
        print('  ' + green('[2]') + ' Console        ' + dim('fake hacking shell, all commands'))
        print('  ' + green('[3]') + ' Telegram bot   ' + dim('blueprints, AI prompt, supercomputer builder'))
        print('  ' + green('[4]') + ' Help           ' + dim('commands and hotkeys'))
        print('  ' + green('[5]') + ' Update         ' + dim('download the latest version from GitHub'))
        print('  ' + green('[0]') + ' Exit')
        print()
        try:
            ans = input(cyan('nullpoint> ')).strip().lower()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if ans in ('1', 'web', 'w'):
            serve_web()
        elif ans in ('2', 'console', 'cli', 'shell', 'c'):
            print()
            main_loop()
            print(dim('back to launcher'))
        elif ans in ('3', 'bot', 'b'):
            menu_bot()
        elif ans in ('4', 'help', 'h', '?'):
            print_help()
        elif ans in ('5', 'update', 'u'):
            cmd_update('')
        elif ans in ('0', 'q', 'exit', 'quit'):
            print(dim('bye'))
            return
        else:
            print(red('[-]') + ' choose 1, 2, 3, 4, 5 or 0')


def main_loop():
    setup_readline()
    while True:
        first, sign = current_prompt()
        if first is not None:
            print(first)
        try:
            raw = input(sign)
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
        STATE['history'].append(cmd)
        try:
            if not STATE.get('mode'):
                expanded = expand_history(cmd, STATE['history'])
                if expanded is None:
                    print(red(f'zsh: event not found: {cmd}'))
                    continue
                if expanded != cmd:
                    first2, sign2 = current_prompt()
                    if first2 is not None:
                        print(first2)
                    print(sign2 + expanded)
                    cmd = expanded
                keep = run_command(cmd)
            else:
                keep = run_mode(cmd)
        except KeyboardInterrupt:
            sys.stdout.write('\n^C\n')
            sys.stdout.flush()
            continue
        except EOFError:
            print()
            continue
        if not keep:
            return

def main():
    args = sys.argv[1:]
    if '-h' in args or '--help' in args:
        print('NULLPOINT - fake hacking toolkit (simulation only)')
        print('usage: nullpoint [--help] [--version] [--console]')
        print('no arguments: loading animation and launcher (web terminal, console, bot, help, update)')
        print('--console: start the console shell directly, without the launcher')
        print('commands: help, target, recon, breach, web <domain>, loot, get <file>, install [pkg...], wipe, demo, status, bot [token|status|run|clear], update [check|status], clear, exit')
        print('tools: nmap, sqlmap, hydra, msfconsole, ssh, whois, dig, nslookup, curl, ping, traceroute, nc, whatweb, arp, ip, route, ss, cat, tail, history')
        return
    if '--version' in args:
        print('nullpoint 1.7')
        return
    if '--console' in args:
        main_loop()
        return
    if args:
        run_command(' '.join(args))
        return
    if TTY:
        launcher()
        return
    main_loop()

if __name__ == '__main__':
    main()
