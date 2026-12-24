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
RICKROLL = 'https://www.youtube.com/watch?v=dQw4w9WgXcQ'
LOOT_DIR = os.path.join(os.path.expanduser('~'), 'nullpoint-loot')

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
    'canada.ca': ('Government of Canada', 'Government of Canada', 'default'),
    'rcmp-grc.gc.ca': ('RCMP', 'Royal Canadian Mounted Police', 'default'),
    'csis-scrs.gc.ca': ('CSIS', 'Canadian Security Intelligence Service', 'default'),
    'forces.gc.ca': ('Canadian Armed Forces', 'Canadian Armed Forces', 'default'),
    'cra-arc.gc.ca': ('CRA', 'Canada Revenue Agency', 'default'),
    'asio.gov.au': ('ASIO', 'Australian Security Intelligence Organisation', 'default'),
    'asis.gov.au': ('ASIS', 'Australian Secret Intelligence Service', 'default'),
    'asd.gov.au': ('ASD', 'Australian Signals Directorate', 'default'),
    'afp.gov.au': ('AFP', 'Australian Federal Police', 'default'),
    'defence.gov.au': ('Defence Australia', 'Department of Defence', 'default'),
    'homeaffairs.gov.au': ('Home Affairs', 'Department of Home Affairs', 'default'),
    'csiro.au': ('CSIRO', 'Commonwealth Scientific and Industrial Research Organisation', 'default'),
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
    'gov.pl': ('Gov.pl', 'Government of Poland', 'default'),
    'mswia.gov.pl': ('MSWiA', 'Ministry of the Interior and Administration', 'default'),
    'mon.gov.pl': ('MON', 'Ministry of National Defence', 'default'),
    'abw.gov.pl': ('ABW', 'Internal Security Agency', 'default'),
    'lamoncloa.gob.es': ('La Moncloa', 'Government of Spain', 'default'),
    'defensa.gob.es': ('Defensa', 'Ministry of Defence', 'default'),
    'interior.gob.es': ('Interior', 'Ministry of the Interior', 'default'),
    'exteriores.gob.es': ('Exteriores', 'Ministry of Foreign Affairs', 'default'),
    'governo.it': ('Governo', 'Government of Italy', 'default'),
    'difesa.it': ('Difesa', 'Ministry of Defence', 'default'),
    'interno.gov.it': ('Interno', 'Ministry of the Interior', 'default'),
    'esteri.it': ('Esteri', 'Ministry of Foreign Affairs', 'default'),
    'rijksoverheid.nl': ('Rijksoverheid', 'Government of the Netherlands', 'default'),
    'defensie.nl': ('Defensie', 'Ministry of Defence', 'default'),
    'aivd.nl': ('AIVD', 'General Intelligence and Security Service', 'default'),
    'mivd.nl': ('MIVD', 'Military Intelligence and Security Service', 'default'),
    'politie.nl': ('Politie', 'Netherlands Police', 'default'),
    'turkiye.gov.tr': ('Turkiye.gov.tr', 'Government of Turkey', 'default'),
    'msb.gov.tr': ('MSB', 'Ministry of National Defense', 'default'),
    'mit.gov.tr': ('MIT', 'National Intelligence Organization', 'default'),
    'egm.gov.tr': ('EGM', 'General Directorate of Security', 'default'),
    'mfa.gov.tr': ('MFA', 'Ministry of Foreign Affairs', 'default'),
    'gov.za': ('Gov.za', 'Government of South Africa', 'default'),
    'defence.gov.za': ('Defence', 'Department of Defence', 'default'),
    'saps.gov.za': ('SAPS', 'South African Police Service', 'default'),
    'dirco.gov.za': ('DIRCO', 'Department of International Relations', 'default'),
    'gov.sg': ('Gov.sg', 'Government of Singapore', 'default'),
    'mindef.gov.sg': ('MINDEF', 'Ministry of Defence', 'default'),
    'mha.gov.sg': ('MHA', 'Ministry of Home Affairs', 'default'),
    'police.gov.sg': ('Singapore Police', 'Singapore Police Force', 'default'),
    'admin.ch': ('Admin.ch', 'Swiss Government', 'default'),
    'vbs.admin.ch': ('VBS', 'Federal Department of Defence', 'default'),
    'fedpol.admin.ch': ('Fedpol', 'Federal Office of Police', 'default'),
    'ndb.admin.ch': ('NDB', 'Federal Intelligence Service', 'default'),
    'eda.admin.ch': ('EDA', 'Federal Department of Foreign Affairs', 'default'),
    'regeringen.se': ('Regeringen', 'Government of Sweden', 'default'),
    'forsvarsmakten.se': ('Forsvarsmakten', 'Swedish Armed Forces', 'default'),
    'polisen.se': ('Polisen', 'Swedish Police Authority', 'default'),
    'sakerhetspolisen.se': ('SAPO', 'Swedish Security Service', 'default'),
    'regjeringen.no': ('Regjeringen', 'Government of Norway', 'default'),
    'forsvaret.no': ('Forsvaret', 'Norwegian Armed Forces', 'default'),
    'politiet.no': ('Politiet', 'Norwegian Police', 'default'),
    'pst.no': ('PST', 'Norwegian Police Security Service', 'default'),
    'valtioneuvosto.fi': ('Valtioneuvosto', 'Government of Finland', 'default'),
    'puolustusvoimat.fi': ('Puolustusvoimat', 'Finnish Defence Forces', 'default'),
    'poliisi.fi': ('Poliisi', 'Finnish Police', 'default'),
    'supo.fi': ('SUPO', 'Finnish Security and Intelligence Service', 'default'),
    'gv.at': ('GV.at', 'Austrian Government', 'default'),
    'bmlv.gv.at': ('BMLV', 'Federal Ministry of Defence', 'default'),
    'bmi.gv.at': ('BMI', 'Federal Ministry of the Interior', 'default'),
    'bundeskanzleramt.gv.at': ('BKA', 'Federal Chancellery', 'default'),
    'gob.mx': ('Gob.mx', 'Government of Mexico', 'default'),
    'sedena.gob.mx': ('SEDENA', 'Secretariat of National Defense', 'default'),
    'sre.gob.mx': ('SRE', 'Secretariat of Foreign Affairs', 'default'),
    'argentina.gob.ar': ('Argentina.gob.ar', 'Government of Argentina', 'default'),
    'mindef.gob.ar': ('Mindef', 'Ministry of Defence', 'default'),
    'belgium.be': ('Belgium.be', 'Government of Belgium', 'default'),
    'mil.be': ('Defensie', 'Belgian Armed Forces', 'default'),
    'police.be': ('Police.be', 'Belgian Federal Police', 'default'),
}

GOV_ZONES = [
    ('.gov', 'us'),
    ('.mil', 'us'),
    ('.gov.uk', 'uk'),
    ('.gov.au', 'default'),
    ('.gc.ca', 'default'),
    ('.gov.in', 'in'),
    ('.nic.in', 'in'),
    ('.gov.ua', 'ua'),
    ('.gov.pl', 'default'),
    ('.gov.br', 'br'),
    ('.gov.cn', 'cn'),
    ('.gov.il', 'il'),
    ('.go.jp', 'jp'),
    ('.go.kr', 'kr'),
    ('.gouv.fr', 'fr'),
    ('.gob.es', 'default'),
    ('.bund.de', 'de'),
    ('.gov.za', 'default'),
    ('.gov.sg', 'default'),
    ('.gov.tr', 'default'),
    ('.gob.mx', 'default'),
    ('.gob.ar', 'default'),
    ('.gov.ar', 'default'),
    ('.gob.pe', 'default'),
    ('.gob.cl', 'default'),
    ('.admin.ch', 'default'),
    ('.gv.at', 'default'),
    ('.europa.eu', 'int'),
    ('.int', 'int'),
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
    print(green('[+]') + ' /root/loot                     removed' + (f' ({len(STATE["loot"]["items"])} files)' if STATE['loot'] else ' (1.20 GiB)'))
    STATE['loot'] = None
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
    with open(path, 'wb') as f:
        f.write(data)
    print(green('[+]') + f' saved: {path} ({len(data)} bytes)')


def cmd_web(rest):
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
    print('  ' + cyan('recon') + '              network scan of the target         ' + dim('(ghostrecon)'))
    print('  ' + cyan('breach') + '             exploit chain                      ' + dim('(sqlhammer -> keyhydra -> shellforge)'))
    print('  ' + cyan('web') + ' <domain>       fake hack a known site, random result ' + dim('(aliases: site, hack)'))
    print('  ' + cyan('loot') + '               list files from the last website hack')
    print('  ' + cyan('get') + ' <file>         download a loot file (empty exe, video, gov docs)')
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
        print('commands: help, target, recon, breach, web <domain>, loot, get <file>, wipe, demo, status, clear, exit')
        return
    if '--version' in args:
        print('nullpoint 1.2')
        return
    main_loop()


if __name__ == '__main__':
    main()
