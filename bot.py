#!/usr/bin/env python3
import os
import re
import sys
import json
import time
import html
import shutil
import hashlib
import argparse
import tempfile
import urllib.request
import urllib.error

VERSION = 'nullpoint bot 1.0'
API_BASE = 'https://api.telegram.org/bot'
PER_PAGE = 8
PER_MODEL_LIMIT = 64
MAX_TEXT = 4000
CAT_ORDER = ['consumer', 'datacenter', 'aichips', 'amdintel']
CAT_ICON = {'consumer': '🖥', 'datacenter': '🏢', 'aichips': '⚡', 'amdintel': '🔴'}
TOKEN_RE = re.compile(r'^\d{5,15}:[A-Za-z0-9_-]{20,}$')

NO_TOKEN = (
    '[bot] no token found.\n'
    '1. Create a bot with @BotFather in Telegram and copy the token.\n'
    '2. Save it: python3 nullpoint.py bot token 123456789:AA...\n'
    '   or run: python3 bot.py --token 123456789:AA...\n'
    '   or set NULLPOINT_BOT_TOKEN.\n'
    'The token is stored in ~/.nullpoint/bot.json and is never printed.\n'
)


def esc(s):
    return html.escape(str(s), quote=False)


def clip(text, limit=MAX_TEXT):
    text = str(text)
    if len(text) <= limit:
        return text
    return text[:limit - 3] + '...'


def fmt_mem(gb):
    if gb <= 0:
        return '0'
    if gb >= 1000:
        return f'{gb / 1000:.2f} TB'
    if gb >= 100:
        return f'{gb:.0f} GB'
    if gb >= 1:
        return f'{gb:.1f} GB'.replace('.0 GB', ' GB')
    return f'{gb * 1000:.0f} MB'


def fmt_bw(tbs):
    if tbs <= 0:
        return ''
    if tbs >= 1000:
        return f'{tbs / 1000:.2f} PB/s'
    if tbs >= 1:
        return f'{tbs:.2f} TB/s'
    return f'{tbs * 1000:.0f} GB/s'


def fmt_power(w):
    if w >= 1e6:
        return f'{w / 1e6:.2f} MW'
    if w >= 1000:
        return f'{w / 1000:.2f} kW'
    return f'{w:.0f} W'


def fmt_price(usd):
    if usd >= 1e6:
        return f'${usd / 1e6:.2f}M'
    return f'${usd:,.0f}'


def fmt_compute(tf):
    if tf <= 0:
        return ''
    if tf >= 1e6:
        return f'{tf / 1e6:.2f} EFLOPS'
    if tf >= 1000:
        return f'{tf / 1000:.2f} PFLOPS'
    if tf >= 1:
        return f'{tf:.2f} TFLOPS'
    return f'{tf * 1000:.2f} GFLOPS'


T = {
    'ru': {
        'choose': 'Choose your language / Выберите язык',
        'btn_ru': 'Русский',
        'btn_en': 'English',
        'btn_create': '🛠 Создать',
        'btn_rig': '🖥 Суперкомпьютер',
        'btn_status': '📊 Статус',
        'btn_lang': '🌐 Язык / Language',
        'btn_help': 'ℹ️ Помощь',
        'btn_menu': '🏠 Меню',
        'btn_prompt': '📋 Промпт для ИИ',
        'btn_prompt_again': '📋 Промпт ещё раз',
        'btn_spec': '📐 Структура',
        'btn_sub': '➖ Убрать последний',
        'btn_clear': '🗑 Сбросить',
        'cat_consumer': 'Потребительские',
        'cat_datacenter': 'Дата-центр',
        'cat_aichips': 'ИИ-чипы',
        'cat_amdintel': 'AMD и Intel',
        'rig_title': 'Удалённый суперкомпьютер',
        'rig_build': 'Сборка',
        'rig_conn': 'Подключение',
        'rig_parts': 'Состав',
        'rig_totals': 'Итого',
        'rig_empty_word': 'пусто',
        'rig_empty': 'Пока ничего не добавлено. Выбери модель в каталоге ниже: каждое нажатие добавляет +1 экземпляр.',
        'rig_catalog': 'Каталог: {cat}, стр. {page}/{pages}',
        'rig_foot': 'Демо-сборка, не реальная заявка. Цены и характеристики приблизительные.',
        'rig_more': '... и ещё {n} позиций',
        'tot_cnt': 'ускорителей',
        'tot_mem': 'память',
        'tot_bw': 'пропускная способность',
        'tot_power': 'мощность',
        'tot_price': 'цена (оценка)',
        'tot_tf': 'вычисления (оценка)',
        'limit': 'Лимит 64 на модель',
        'cleared': 'Сборка сброшена',
        'empty_build': 'Сборка уже пуста',
        'removed': '{name} убран',
        'add': '+1 {name} (x{n})',
        'sub': '-1 {name} (x{n})',
        'status_title': 'Статус',
        'status_lang': 'Язык: русский',
        'status_build': 'Сборка',
        'status_empty': 'пусто',
        'status_created': 'Создано инструкций',
        'status_ver': 'Версия: nullpoint bot 1.0',
        'status_rig': '{cnt} ускорителей, {mem}, {code}',
        'unknown': 'Не понял команду: <code>{text}</code>. Нажми /help или выбери раздел в меню.',
        'prompt_head': '<b>Промпт для ИИ</b>\nСкопируй текст ниже в ИИ-ассистента и замени плейсхолдеры в квадратных скобках.',
        'prompt_tail': '\nЗамени [TOOL_NAME], [THEME] и [REAL_TOOL] на свои значения.',
        'welcome': (
            '<b>NULLPOINT bot</b> - консоль разработчика.\n'
            'Здесь можно собрать новый фейковый инструмент для NULLPOINT с помощью ИИ и выдуманный удалённый суперкомпьютер.\n\n'
            'Команды:\n'
            '/create - структура библиотеки и промпт для ИИ\n'
            '/rig - конструктор суперкомпьютера\n'
            '/status - состояние\n'
            '/lang - язык\n'
            '/help - помощь\n\n'
            'Кнопки ниже открывают те же разделы.'
        ),
        'help': (
            '<b>Команды</b>\n'
            '/start - приветствие и меню\n'
            '/create - как устроена библиотека NULLPOINT и промпт для ИИ\n'
            '/rig - собрать удалённый суперкомпьютер из реальных GPU и ИИ-чипов\n'
            '/status - язык, текущая сборка, счётчик\n'
            '/lang - сменить язык\n'
            '/help - эта справка\n\n'
            '<b>Кнопки</b>\n'
            '🛠 Создать - два сообщения: структура библиотеки и готовый промпт\n'
            '🖥 Суперкомпьютер - вкладки каталога, +1 по нажатию на модель, снять последнюю или сбросить\n'
            '📊 Статус - краткая сводка\n'
            '🌐 Язык / Language - русский или английский\n\n'
            'Бот ничего не покупает и не подключается к серверам. Сборки, цены и характеристики - выдуманные.'
        ),
    },
    'en': {
        'choose': 'Choose your language / Выберите язык',
        'btn_ru': 'Русский',
        'btn_en': 'English',
        'btn_create': '🛠 Create',
        'btn_rig': '🖥 Supercomputer',
        'btn_status': '📊 Status',
        'btn_lang': '🌐 Language',
        'btn_help': 'ℹ️ Help',
        'btn_menu': '🏠 Menu',
        'btn_prompt': '📋 AI prompt',
        'btn_prompt_again': '📋 Prompt again',
        'btn_spec': '📐 Blueprint',
        'btn_sub': '➖ Remove last',
        'btn_clear': '🗑 Reset',
        'cat_consumer': 'Consumer',
        'cat_datacenter': 'Datacenter',
        'cat_aichips': 'AI chips',
        'cat_amdintel': 'AMD and Intel',
        'rig_title': 'Remote supercomputer',
        'rig_build': 'Build',
        'rig_conn': 'Connection',
        'rig_parts': 'Parts',
        'rig_totals': 'Totals',
        'rig_empty_word': 'empty',
        'rig_empty': 'Nothing added yet. Pick a model in the catalog below: each tap adds +1 unit.',
        'rig_catalog': 'Catalog: {cat}, page {page}/{pages}',
        'rig_foot': 'Demo build, not a real quote. Prices and specs are approximate.',
        'rig_more': '... and {n} more items',
        'tot_cnt': 'accelerators',
        'tot_mem': 'memory',
        'tot_bw': 'memory bandwidth',
        'tot_power': 'power',
        'tot_price': 'price (est.)',
        'tot_tf': 'compute (est.)',
        'limit': 'Limit is 64 per model',
        'cleared': 'Build cleared',
        'empty_build': 'Build is already empty',
        'removed': '{name} removed',
        'add': '+1 {name} (x{n})',
        'sub': '-1 {name} (x{n})',
        'status_title': 'Status',
        'status_lang': 'Language: English',
        'status_build': 'Build',
        'status_empty': 'empty',
        'status_created': 'Blueprints created',
        'status_ver': 'Version: nullpoint bot 1.0',
        'status_rig': '{cnt} accelerators, {mem}, {code}',
        'unknown': 'Unknown command: <code>{text}</code>. Send /help or pick a section in the menu.',
        'prompt_head': '<b>AI prompt</b>\nCopy the text below into an AI assistant and replace the placeholders in square brackets.',
        'prompt_tail': '\nReplace [TOOL_NAME], [THEME] and [REAL_TOOL] with your values.',
        'welcome': (
            '<b>NULLPOINT bot</b> - developer console.\n'
            'Use it to blueprint a new fake NULLPOINT tool with AI and to build a fictional remote supercomputer.\n\n'
            'Commands:\n'
            '/create - library blueprint and an AI prompt\n'
            '/rig - supercomputer builder\n'
            '/status - current state\n'
            '/lang - language\n'
            '/help - help\n\n'
            'The buttons below open the same sections.'
        ),
        'help': (
            '<b>Commands</b>\n'
            '/start - welcome and menu\n'
            '/create - how a NULLPOINT library looks and an AI prompt\n'
            '/rig - build a remote supercomputer from real GPUs and AI chips\n'
            '/status - language, current build, counter\n'
            '/lang - change language\n'
            '/help - this help\n\n'
            '<b>Buttons</b>\n'
            '🛠 Create - two messages: library blueprint and a ready prompt\n'
            '🖥 Supercomputer - catalog tabs, +1 per model tap, remove last or reset\n'
            '📊 Status - short summary\n'
            '🌐 Language - Russian or English\n\n'
            'The bot buys nothing and connects to no servers. Builds, prices and specs are fictional.'
        ),
    },
}


def G(gid, cat, vendor, name, short, year, vram, mem, bw, tdp, price, tflops, note=''):
    return {
        'id': gid, 'cat': cat, 'vendor': vendor, 'name': name, 'short': short,
        'year': year, 'vram': vram, 'mem': mem, 'bw': bw, 'tdp': tdp,
        'price': price, 'tflops': tflops, 'note': note,
    }


GPU_CATALOG = [
    G('gf256', 'consumer', 'NVIDIA', 'NVIDIA GeForce 256', 'GeForce 256', 1999, 0.032, 'SDR', 0.0027, 10, 299, 0.00005, 'first GeForce'),
    G('g8800gtx', 'consumer', 'NVIDIA', 'NVIDIA GeForce 8800 GTX', '8800 GTX', 2006, 0.768, 'GDDR3', 0.086, 155, 599, 0.518, 'G80'),
    G('gtx480', 'consumer', 'NVIDIA', 'NVIDIA GeForce GTX 480', 'GTX 480', 2010, 1.5, 'GDDR5', 0.177, 250, 499, 1.35, 'Fermi'),
    G('gtx580', 'consumer', 'NVIDIA', 'NVIDIA GeForce GTX 580', 'GTX 580', 2010, 1.5, 'GDDR5', 0.192, 244, 499, 1.58, 'Fermi refresh'),
    G('gtx680', 'consumer', 'NVIDIA', 'NVIDIA GeForce GTX 680', 'GTX 680', 2012, 2, 'GDDR5', 0.192, 195, 499, 3.09, 'Kepler'),
    G('gtx780ti', 'consumer', 'NVIDIA', 'NVIDIA GeForce GTX 780 Ti', 'GTX 780 Ti', 2013, 3, 'GDDR5', 0.336, 250, 699, 5.35, 'Kepler'),
    G('gtx980ti', 'consumer', 'NVIDIA', 'NVIDIA GeForce GTX 980 Ti', 'GTX 980 Ti', 2015, 6, 'GDDR5', 0.337, 250, 649, 6.06, 'Maxwell'),
    G('gtx1080ti', 'consumer', 'NVIDIA', 'NVIDIA GeForce GTX 1080 Ti', 'GTX 1080 Ti', 2017, 11, 'GDDR5X', 0.484, 250, 699, 11.34, 'Pascal'),
    G('rtx2080ti', 'consumer', 'NVIDIA', 'NVIDIA GeForce RTX 2080 Ti', 'RTX 2080 Ti', 2018, 11, 'GDDR6', 0.616, 250, 999, 13.45, 'Turing'),
    G('rtx3090', 'consumer', 'NVIDIA', 'NVIDIA GeForce RTX 3090', 'RTX 3090', 2020, 24, 'GDDR6X', 0.936, 350, 1499, 35.6, 'Ampere'),
    G('rtx4090', 'consumer', 'NVIDIA', 'NVIDIA GeForce RTX 4090', 'RTX 4090', 2022, 24, 'GDDR6X', 1.008, 450, 1599, 82.6, 'Ada Lovelace'),
    G('rtx5090', 'consumer', 'NVIDIA', 'NVIDIA GeForce RTX 5090', 'RTX 5090', 2025, 32, 'GDDR7', 1.79, 575, 1999, 104.8, 'Blackwell'),
    G('rtxpro6000', 'consumer', 'NVIDIA', 'NVIDIA RTX PRO 6000 Blackwell', 'RTX PRO 6000', 2025, 96, 'GDDR7', 1.79, 600, 8500, 125.7, 'workstation'),
    G('rtxa6000', 'consumer', 'NVIDIA', 'NVIDIA RTX A6000', 'RTX A6000', 2020, 48, 'GDDR6', 0.768, 300, 4650, 38.7, 'Ampere workstation'),
    G('rtx6000ada', 'consumer', 'NVIDIA', 'NVIDIA RTX 6000 Ada', 'RTX 6000 Ada', 2022, 48, 'GDDR6', 0.96, 300, 6800, 91.1, 'Ada workstation'),
    G('dgxspark', 'consumer', 'NVIDIA', 'NVIDIA DGX Spark (GB10)', 'DGX Spark', 2025, 128, 'LPDDR5X', 0.273, 240, 3999, 31, 'desktop AI, unified memory'),
    G('v100', 'datacenter', 'NVIDIA', 'NVIDIA Tesla V100 SXM2', 'V100 SXM2', 2017, 32, 'HBM2', 0.9, 300, 10000, 125, 'Volta'),
    G('a100', 'datacenter', 'NVIDIA', 'NVIDIA A100 SXM 80GB', 'A100 SXM', 2020, 80, 'HBM2e', 2.04, 400, 15000, 312, 'Ampere'),
    G('h100', 'datacenter', 'NVIDIA', 'NVIDIA H100 SXM', 'H100 SXM', 2022, 80, 'HBM3', 3.35, 700, 30000, 989, 'Hopper'),
    G('h200', 'datacenter', 'NVIDIA', 'NVIDIA H200 SXM', 'H200 SXM', 2024, 141, 'HBM3e', 4.8, 700, 35000, 989, 'Hopper, more memory'),
    G('b200', 'datacenter', 'NVIDIA', 'NVIDIA B200 HGX', 'B200 HGX', 2024, 180, 'HBM3e', 8.0, 1000, 40000, 2250, 'Blackwell'),
    G('b300', 'datacenter', 'NVIDIA', 'NVIDIA B300 HGX', 'B300 HGX', 2025, 288, 'HBM3e', 8.0, 1100, 45000, 2250, 'Blackwell Ultra'),
    G('gb300', 'datacenter', 'NVIDIA', 'NVIDIA GB300 (per GPU)', 'GB300', 2025, 288, 'HBM3e', 8.0, 1400, 50000, 2500, 'Grace Blackwell Ultra'),
    G('rubin', 'datacenter', 'NVIDIA', 'NVIDIA Rubin (Vera Rubin VR200)', 'Rubin VR200', 2026, 288, 'HBM4', 19.2, 1800, 60000, 4000, 'NVLink 6, TDP est.'),
    G('rubincpx', 'datacenter', 'NVIDIA', 'NVIDIA Rubin CPX', 'Rubin CPX', 2026, 128, 'GDDR7', 2.0, 600, 12000, 3750, 'inference, NVFP4 30 PFLOPS, est.'),
    G('hd5870', 'amdintel', 'AMD', 'AMD Radeon HD 5870', 'HD 5870', 2009, 1, 'GDDR5', 0.154, 188, 379, 2.72, 'Evergreen'),
    G('r9290x', 'amdintel', 'AMD', 'AMD Radeon R9 290X', 'R9 290X', 2013, 4, 'GDDR5', 0.32, 250, 549, 5.63, 'Hawaii'),
    G('rx580', 'amdintel', 'AMD', 'AMD Radeon RX 580', 'RX 580', 2017, 8, 'GDDR5', 0.256, 185, 229, 6.17, 'Polaris'),
    G('rx6900xt', 'amdintel', 'AMD', 'AMD Radeon RX 6900 XT', 'RX 6900 XT', 2020, 16, 'GDDR6', 0.512, 300, 999, 23.04, 'RDNA 2'),
    G('rx7900xtx', 'amdintel', 'AMD', 'AMD Radeon RX 7900 XTX', 'RX 7900 XTX', 2022, 24, 'GDDR6', 0.96, 355, 999, 61.4, 'RDNA 3'),
    G('rx9070xt', 'amdintel', 'AMD', 'AMD Radeon RX 9070 XT', 'RX 9070 XT', 2025, 16, 'GDDR6', 0.645, 304, 599, 48.7, 'RDNA 4'),
    G('mi100', 'amdintel', 'AMD', 'AMD Instinct MI100', 'MI100', 2020, 32, 'HBM2', 1.23, 300, 10000, 184.6, 'CDNA'),
    G('mi250x', 'amdintel', 'AMD', 'AMD Instinct MI250X', 'MI250X', 2021, 128, 'HBM2e', 3.2, 560, 15000, 383, 'CDNA 2, dual-die'),
    G('mi300x', 'amdintel', 'AMD', 'AMD Instinct MI300X', 'MI300X', 2023, 192, 'HBM3', 5.3, 750, 20000, 1307, 'CDNA 3'),
    G('mi325x', 'amdintel', 'AMD', 'AMD Instinct MI325X', 'MI325X', 2024, 256, 'HBM3e', 6.0, 1000, 25000, 1307, 'CDNA 3, more memory'),
    G('mi355x', 'amdintel', 'AMD', 'AMD Instinct MI355X', 'MI355X', 2025, 288, 'HBM3e', 8.0, 1400, 30000, 2517, 'CDNA 4'),
    G('mi455x', 'amdintel', 'AMD', 'AMD Instinct MI455X', 'MI455X', 2026, 432, 'HBM4', 23.3, 1400, 40000, 5033, 'CDNA 5, TDP est.'),
    G('gaudi3', 'amdintel', 'Intel', 'Intel Gaudi 3', 'Gaudi 3', 2025, 128, 'HBM2e', 3.7, 900, 16000, 900, 'BF16, dual-die'),
    G('arcb580', 'amdintel', 'Intel', 'Intel Arc B580', 'Arc B580', 2024, 12, 'GDDR6', 0.456, 190, 249, 13.6, 'Battlemage, consumer'),
    G('tpuironwood', 'aichips', 'Google', 'Google TPU v7 Ironwood', 'TPU v7 Ironwood', 2025, 192, 'HBM3e', 7.37, 700, 30000, 2307, 'inference-first, FP8 4614 TFLOPS'),
    G('tpu8i', 'aichips', 'Google', 'Google TPU 8i', 'TPU 8i', 2026, 288, 'HBM', 8.6, 1000, 40000, 2525, 'FP4 10.1 PFLOPS, est.'),
    G('trainium3', 'aichips', 'AWS', 'AWS Trainium3', 'Trainium3', 2025, 144, 'HBM3e', 4.9, 700, 20000, 671, 'cloud only, BF16'),
    G('inferentia2', 'aichips', 'AWS', 'AWS Inferentia2', 'Inferentia2', 2023, 32, 'HBM', 0.82, 150, 5000, 190, 'inference'),
    G('wse3', 'aichips', 'Cerebras', 'Cerebras WSE-3', 'WSE-3', 2024, 44, 'SRAM', 21000, 23000, 2000000, 125000, 'wafer-scale, 900k cores'),
    G('wse3t', 'aichips', 'Cerebras', 'Cerebras WSE-3T (CS-4)', 'WSE-3T', 2026, 44, 'SRAM', 43200, 23000, 3000000, 250000, 'wafer-scale, inference-first'),
    G('sn40l', 'aichips', 'SambaNova', 'SambaNova SN40L', 'SN40L', 2024, 64, 'HBM2e', 0, 600, 15000, 640, 'RDU, 520 MB SRAM + DDR5'),
    G('sn50', 'aichips', 'SambaNova', 'SambaNova SN50', 'SN50', 2026, 64, 'HBM2e', 0, 600, 25000, 1600, 'RDU, 432 MB SRAM + 512 GB DDR5'),
    G('groqchip', 'aichips', 'Groq', 'GroqChip (LPU)', 'GroqChip', 2024, 0.23, 'SRAM', 80, 300, 20000, 188, 'deterministic, no HBM'),
    G('groq3', 'aichips', 'NVIDIA', 'NVIDIA Groq 3 LPU', 'Groq 3 LPU', 2026, 0.5, 'SRAM', 150, 500, 40000, 600, 'LPX rack, inference'),
    G('blackhole', 'aichips', 'Tenstorrent', 'Tenstorrent Blackhole', 'Blackhole', 2025, 32, 'GDDR6', 0.512, 300, 1500, 332, 'RISC-V, Tensix'),
    G('maia300', 'aichips', 'Microsoft', 'Microsoft Maia 300', 'Maia 300', 2026, 0, 'HBM4', 0, 1000, 35000, 3450, 'capacity not public, FP4 13.8 POPS'),
]

GPU_BY_ID = {g['id']: g for g in GPU_CATALOG}


SPEC_RU = (
    '<b>Как должна выглядеть библиотека NULLPOINT</b>\n\n'
    'Новый инструмент добавляется в два файла и ведёт себя одинаково:\n'
    '• <code>app.js</code> - веб-терминал: <code>runCommand</code>, <code>KNOWN_CMDS</code>, <code>printHelp</code>\n'
    '• <code>nullpoint.py</code> - консоль: <code>run_command</code>, help, <code>print_help</code>\n\n'
    '<b>1. Каркас</b>\n'
    '• имя команды и 1-2 алиаса (например, <code>ghostrecon</code>, алиас <code>recon</code>);\n'
    '• обработчик с контекстом: <code>ctx.wait()</code> в JS и <code>wait()</code> в Python;\n'
    '• сид: <code>mulberry32(hashStr(\'name:\' + цель + \':\' + dayKey()))</code> в JS и <code>random.Random(hash_str(\'name:\' + цель + \':\' + day_key()))</code> в Python. Один день - один результат;\n'
    '• регистрация: диспетчер, <code>KNOWN_CMDS</code>, help, таблица README (RU и EN) и короткий раздел.\n\n'
    '<b>2. Данные, если нужна новая «база»</b>\n'
    '• таблицы и словари рядом с <code>SITE_CATALOG</code>, <code>GOV_FILES</code>, <code>APT_PKGS</code>;\n'
    '• запись: ключ, 2-5 полей, только выдуманные значения;\n'
    '• доступ через один helper, чтобы новые записи подхватывались без правок логики.\n\n'
    '<b>3. Вывод</b>\n'
    '• формат реального инструмента (nmap, sqlmap, hydra, msfconsole, curl, dig, apt-get), только латиница;\n'
    '• тайминги 0.02-3 с, рваный вывод, шум, retry-строки, прогресс залипает на 98%;\n'
    '• на неверные аргументы и флаги - правдоподобная ошибка, без Traceback.\n\n'
    '<b>4. Запреты</b>\n'
    '• никаких реальных сетевых запросов, файлов и чужих данных: только выдуманные IP, домены, логины, хеши;\n'
    '• без 999.999.999.999 и 1.2.3.4;\n'
    '• без комментариев в коде, вместо длинного тире - дефис;\n'
    '• русский текст только в README и help, не в выводе утилиты.\n\n'
    '<b>5. Чек-лист</b>\n'
    '• команда есть в JS и Python, help и README обновлены;\n'
    '• повтор в тот же день даёт тот же результат;\n'
    '• Ctrl+C прерывает вывод;\n'
    '• тестовые команды и результат записаны в отчёт.'
)

SPEC_EN = (
    '<b>How a NULLPOINT library should look</b>\n\n'
    'A new tool is added in two files and behaves the same in both:\n'
    '• <code>app.js</code> - web terminal: <code>runCommand</code>, <code>KNOWN_CMDS</code>, <code>printHelp</code>\n'
    '• <code>nullpoint.py</code> - console: <code>run_command</code>, help, <code>print_help</code>\n\n'
    '<b>1. Skeleton</b>\n'
    '• command name and 1-2 aliases (for example <code>ghostrecon</code>, alias <code>recon</code>);\n'
    '• handler with a context: <code>ctx.wait()</code> in JS and <code>wait()</code> in Python;\n'
    '• seed: <code>mulberry32(hashStr(\'name:\' + target + \':\' + dayKey()))</code> in JS and <code>random.Random(hash_str(\'name:\' + target + \':\' + day_key()))</code> in Python. Same day - same result;\n'
    '• registration: dispatcher, <code>KNOWN_CMDS</code>, help, README table (RU and EN) and a short section.\n\n'
    '<b>2. Data, if you add a new "database"</b>\n'
    '• tables and dicts next to <code>SITE_CATALOG</code>, <code>GOV_FILES</code>, <code>APT_PKGS</code>;\n'
    '• record: key, 2-5 fields, fictional values only;\n'
    '• access through one helper so new records work without logic changes.\n\n'
    '<b>3. Output</b>\n'
    '• real tool format (nmap, sqlmap, hydra, msfconsole, curl, dig, apt-get), English only;\n'
    '• timings 0.02-3 s, bursty lines, noise, retry lines, progress sticks at 98%;\n'
    '• bad arguments and unknown flags give a realistic error, never a traceback.\n\n'
    '<b>4. Limits</b>\n'
    '• no real network requests, files or third-party data: fictional IPs, domains, logins, hashes only;\n'
    '• no 999.999.999.999 or 1.2.3.4;\n'
    '• no comments in code, use a hyphen instead of a long dash;\n'
    '• Russian text only in README and help, never in tool output.\n\n'
    '<b>5. Checklist</b>\n'
    '• the command exists in JS and Python, help and README are updated;\n'
    '• a repeat on the same day gives the same result;\n'
    '• Ctrl+C aborts the output;\n'
    '• test commands and results are listed in the report.'
)

PROMPT_RU = '''Ты - разработчик фейкового хакерского тулкита NULLPOINT (файлы app.js, nullpoint.py, README.md). Ничего не взламывай и не делай сетевых запросов.

Задача: добавить новый фейковый инструмент "[TOOL_NAME]" в стиле реального "[REAL_TOOL]" на тему "[THEME]".

Требования:
1. Реализуй команду в app.js (веб-терминал) и в nullpoint.py (консоль) с одинаковым поведением. Имя команды и 1-2 алиаса.
2. Зарегистрируй команду в runCommand/run_command, KNOWN_CMDS, printHelp/print_help.
3. Вывод - в формате "[REAL_TOOL]", только на английском, с таймингами через ctx.wait()/wait() (0.02-3 с), рваным выводом, шумом, retry-строками и прогрессом, который залипает на 98%.
4. Результат детерминирован по цели и дню: mulberry32(hashStr('...:' + ip + ':' + dayKey())) в JS, random.Random(hash_str('...:' + ip + ':' + day_key())) в Python.
5. Все данные выдуманные. Никаких реальных сетевых запросов, файлов, токенов и персональных данных. Никаких 999.999.999.999 и 1.2.3.4.
6. На неверные аргументы и флаги - правдоподобная ошибка. Без комментариев в коде, вместо длинного тире - дефис.
7. Если нужны новые данные, добавь таблицу рядом с SITE_CATALOG/GOV_FILES и один helper доступа.
8. Обнови README.md (русский и английский): таблица команд и короткий раздел.

Формат ответа:
- полный код функций для app.js и nullpoint.py (или готовый diff);
- строки для help и README (RU и EN);
- 5 тестовых команд для проверки;
- критерии приёмки: повтор даёт тот же результат, Ctrl+C прерывает вывод, реальных запросов нет.'''

PROMPT_EN = '''You are a developer of NULLPOINT, a fake hacking toolkit (files app.js, nullpoint.py, README.md). Do not attack anything and make no network requests.

Task: add a new fake tool "[TOOL_NAME]" styled after the real "[REAL_TOOL]" with the theme "[THEME]".

Requirements:
1. Implement the command in app.js (web terminal) and nullpoint.py (console) with identical behavior. Command name plus 1-2 aliases.
2. Register it in runCommand/run_command, KNOWN_CMDS, printHelp/print_help.
3. Output must copy the format of "[REAL_TOOL]", English only, with timings via ctx.wait()/wait() (0.02-3 s), bursty lines, noise, retry lines and a progress bar that sticks at 98%.
4. Result is deterministic per target and day: mulberry32(hashStr('...:' + ip + ':' + dayKey())) in JS, random.Random(hash_str('...:' + ip + ':' + day_key())) in Python.
5. All data is fictional. No real network requests, files, tokens or personal data. No 999.999.999.999 or 1.2.3.4.
6. Handle bad arguments and unknown flags with realistic errors. No comments in code, use "-" instead of a long dash.
7. If you add data, add a table next to SITE_CATALOG/GOV_FILES and a single access helper.
8. Update README.md (Russian and English): command table and a short section.

Response format:
- full functions for app.js and nullpoint.py (or a ready diff);
- help lines and README rows (RU and EN);
- 5 test commands;
- acceptance criteria: repeat gives the same result, Ctrl+C aborts, no real requests.'''


def data_dir():
    return os.path.join(os.path.expanduser('~'), '.nullpoint')


def ensure_dir():
    d = data_dir()
    os.makedirs(d, mode=0o700, exist_ok=True)
    return d


def token_ok(token):
    return bool(TOKEN_RE.match(str(token or '').strip()))


def resolve_token(explicit=None):
    if explicit and str(explicit).strip():
        return str(explicit).strip()
    env = os.environ.get('NULLPOINT_BOT_TOKEN', '').strip()
    if env:
        return env
    path = os.path.join(data_dir(), 'bot.json')
    try:
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        tok = str(data.get('token', '')).strip()
        if tok:
            return tok
    except Exception:
        pass
    return ''


def load_state():
    path = os.path.join(data_dir(), 'bot_state.json')
    try:
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        if isinstance(data, dict) and isinstance(data.get('users'), dict):
            return data
    except Exception:
        pass
    return {'users': {}}


def save_state(state):
    d = ensure_dir()
    path = os.path.join(d, 'bot_state.json')
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(state, f, ensure_ascii=False, separators=(',', ':'))
    os.replace(tmp, path)


def get_user(state, uid):
    users = state.setdefault('users', {})
    key = str(uid)
    user = users.get(key)
    if not isinstance(user, dict):
        user = {}
    if user.get('lang') not in ('ru', 'en'):
        user['lang'] = None
    if not isinstance(user.get('build'), dict):
        user['build'] = {}
    try:
        user['created'] = int(user.get('created', 0))
    except Exception:
        user['created'] = 0
    if user.get('cat') not in CAT_ORDER:
        user['cat'] = 'consumer'
    try:
        user['page'] = int(user.get('page', 0))
    except Exception:
        user['page'] = 0
    users[key] = user
    return user


class Api:
    def __init__(self, token):
        self.token = token

    def call(self, method, params=None):
        url = API_BASE + self.token + '/' + method
        body = json.dumps(params or {}).encode('utf-8')
        req = urllib.request.Request(url, data=body, method='POST', headers={'Content-Type': 'application/json'})
        poll = 0
        try:
            poll = int((params or {}).get('timeout', 0) or 0)
        except Exception:
            poll = 0
        try:
            with urllib.request.urlopen(req, timeout=45 if poll >= 20 else 20) as resp:
                raw = resp.read().decode('utf-8', 'replace')
                data = json.loads(raw)
                return data if isinstance(data, dict) else {'ok': False, 'description': 'bad response'}
        except urllib.error.HTTPError as exc:
            try:
                raw = exc.read().decode('utf-8', 'replace')
                data = json.loads(raw)
                if isinstance(data, dict):
                    return data
            except Exception:
                pass
            return {'ok': False, 'description': f'HTTP {exc.code}'}
        except Exception as exc:
            return {'ok': False, 'description': str(exc).replace(self.token, '<token>')}


class FakeApi:
    def __init__(self):
        self.calls = []
        self.history = []
        self._mid = 1000

    def call(self, method, params=None):
        params = dict(params or {})
        if method == 'answerCallbackQuery':
            params.pop('callback_query_id', None)
        self.calls.append((method, params))
        self.history.append((method, dict(params)))
        if method == 'sendMessage':
            self._mid += 1
            return {'ok': True, 'result': {'message_id': self._mid, 'chat': {'id': params.get('chat_id')}}}
        if method == 'editMessageText':
            return {'ok': True, 'result': {'message_id': params.get('message_id')}}
        if method == 'getMe':
            return {'ok': True, 'result': {'username': 'nullpoint_test_bot'}}
        return {'ok': True, 'result': True}

    def reset(self):
        self.calls = []

    def texts(self):
        return [p.get('text', '') for m, p in self.calls if m in ('sendMessage', 'editMessageText')]

    def last_text(self):
        t = self.texts()
        return t[-1] if t else ''

    def last_kb(self):
        for m, p in reversed(self.calls):
            if m in ('sendMessage', 'editMessageText'):
                rm = p.get('reply_markup') or {}
                return rm.get('inline_keyboard') or []
        return []

    def last_answer(self):
        for m, p in reversed(self.calls):
            if m == 'answerCallbackQuery':
                return p
        return {}


def kb(rows):
    return {'inline_keyboard': rows}


def btn(text, data):
    return {'text': text, 'callback_data': data}


def send(api, cid, text, rows=None):
    params = {'chat_id': cid, 'text': clip(text), 'parse_mode': 'HTML', 'disable_web_page_preview': True}
    if rows is not None:
        params['reply_markup'] = kb(rows)
    res = api.call('sendMessage', params)
    mid = None
    if isinstance(res, dict) and res.get('ok'):
        result = res.get('result')
        if isinstance(result, dict):
            mid = result.get('message_id')
    return mid


def edit_or_send(api, cid, mid, text, rows=None):
    if mid:
        params = {'chat_id': cid, 'message_id': mid, 'text': clip(text), 'parse_mode': 'HTML', 'disable_web_page_preview': True}
        if rows is not None:
            params['reply_markup'] = kb(rows)
        res = api.call('editMessageText', params)
        if isinstance(res, dict) and res.get('ok'):
            return mid
        desc = str((res or {}).get('description', '')).lower()
        if 'not modified' in desc:
            return mid
    return send(api, cid, text, rows)


def main_kb(lang):
    t = T[lang]
    return [
        [btn(t['btn_create'], 'menu:create'), btn(t['btn_rig'], 'menu:rig')],
        [btn(t['btn_status'], 'menu:status'), btn(t['btn_lang'], 'menu:lang')],
        [btn(t['btn_help'], 'menu:help')],
    ]


def lang_kb():
    return [[btn('Русский', 'lang:ru'), btn('English', 'lang:en')]]


def nav_kb(lang):
    return [[btn(T[lang]['btn_menu'], 'menu:home')]]


def prompt_kb(lang):
    t = T[lang]
    return [
        [btn(t['btn_prompt_again'], 'create:prompt'), btn(t['btn_spec'], 'create:spec')],
        [btn(t['btn_menu'], 'menu:home')],
    ]


def spec_kb(lang):
    t = T[lang]
    return [
        [btn(t['btn_prompt'], 'create:prompt'), btn(t['btn_menu'], 'menu:home')],
    ]


def rig_kb(lang, user):
    t = T[lang]
    cat = user.get('cat') if user.get('cat') in CAT_ORDER else 'consumer'
    items = [g for g in GPU_CATALOG if g['cat'] == cat]
    pages = max(1, (len(items) + PER_PAGE - 1) // PER_PAGE)
    try:
        page = int(user.get('page', 0))
    except Exception:
        page = 0
    page = min(max(0, page), pages - 1)
    rows = [
        [btn(CAT_ICON['consumer'] + ' ' + t['cat_consumer'], 'rig:cat:consumer'),
         btn(CAT_ICON['datacenter'] + ' ' + t['cat_datacenter'], 'rig:cat:datacenter')],
        [btn(CAT_ICON['aichips'] + ' ' + t['cat_aichips'], 'rig:cat:aichips'),
         btn(CAT_ICON['amdintel'] + ' ' + t['cat_amdintel'], 'rig:cat:amdintel')],
    ]
    for g in items[page * PER_PAGE:(page + 1) * PER_PAGE]:
        label = '➕ ' + g['short']
        if g['vram'] > 0:
            label += ' · ' + fmt_mem(g['vram'])
        rows.append([btn(label, 'rig:add:' + g['id'])])
    if pages > 1:
        nav = []
        if page > 0:
            nav.append(btn('◀', f'rig:page:{page - 1}'))
        if page < pages - 1:
            nav.append(btn('▶', f'rig:page:{page + 1}'))
        if nav:
            rows.append(nav)
    rows.append([btn(t['btn_sub'], 'rig:sub'), btn(t['btn_clear'], 'rig:clear')])
    rows.append([btn(t['btn_menu'], 'menu:home')])
    return rows


def gpu_line(g, cnt):
    if g['vram'] > 0:
        mem = fmt_mem(g['vram']) + ' ' + g['mem']
    else:
        mem = g['mem'] + ' (n/d)'
    parts = [mem]
    bw = fmt_bw(g['bw'])
    if bw:
        parts.append(bw)
    parts.append(f'{g["tdp"]:.0f} W' if g['tdp'] < 10000 else fmt_power(g['tdp']))
    return f'x{cnt} {g["name"]} - ' + ', '.join(parts)


def rig_totals(build):
    entries = []
    tot = {'cnt': 0, 'vram': 0.0, 'bw': 0.0, 'tdp': 0.0, 'price': 0.0, 'tf': 0.0}
    for gid, raw in (build or {}).items():
        g = GPU_BY_ID.get(gid)
        if g is None:
            continue
        try:
            cnt = int(raw)
        except Exception:
            continue
        cnt = max(0, min(PER_MODEL_LIMIT, cnt))
        if not cnt:
            continue
        entries.append((g, cnt))
        tot['cnt'] += cnt
        tot['vram'] += g['vram'] * cnt
        tot['bw'] += g['bw'] * cnt
        tot['tdp'] += g['tdp'] * cnt
        tot['price'] += g['price'] * cnt
        tot['tf'] += g['tflops'] * cnt
    return entries, tot


def rig_code(uid, entries):
    key = str(uid) + ':' + ','.join(sorted(f'{g["id"]}x{c}' for g, c in entries))
    return 'NP-RIG-' + hashlib.sha1(key.encode('utf-8')).hexdigest()[:4].upper()


def rig_text(lang, uid, user):
    t = T[lang]
    entries, tot = rig_totals(user.get('build'))
    cat = user.get('cat') if user.get('cat') in CAT_ORDER else 'consumer'
    items = [g for g in GPU_CATALOG if g['cat'] == cat]
    pages = max(1, (len(items) + PER_PAGE - 1) // PER_PAGE)
    try:
        page = int(user.get('page', 0))
    except Exception:
        page = 0
    page = min(max(0, page), pages - 1)
    out = []
    if not entries:
        out.append(f'<b>🖥 {t["rig_title"]}</b>')
        out.append(f'{t["rig_build"]}: <b>{t["rig_empty_word"]}</b>')
        out.append('')
        out.append(t['rig_empty'])
    else:
        code = rig_code(uid, entries)
        conn = f'ssh operator@rig-{code.split("-")[-1].lower()}.nullpoint.internal -p 2222'
        out.append(f'<b>🖥 {t["rig_title"]}</b>')
        out.append(f'{t["rig_build"]}: <b>{code}</b>')
        out.append(f'{t["rig_conn"]}: <code>{conn}</code>')
        out.append('')
        out.append(f'<b>{t["rig_parts"]}:</b>')
        for i, (g, c) in enumerate(entries):
            if i >= 12:
                out.append('• ' + t['rig_more'].format(n=len(entries) - i))
                break
            out.append('• ' + gpu_line(g, c))
        out.append('')
        out.append(f'<b>{t["rig_totals"]}:</b>')
        out.append(f'• {t["tot_cnt"]}: {tot["cnt"]}')
        if tot['vram'] > 0:
            out.append(f'• {t["tot_mem"]}: {fmt_mem(tot["vram"])}')
        if tot['bw'] > 0:
            out.append(f'• {t["tot_bw"]}: {fmt_bw(tot["bw"])}')
        out.append(f'• {t["tot_power"]}: {fmt_power(tot["tdp"])}')
        out.append(f'• {t["tot_price"]}: {fmt_price(tot["price"])}')
        if tot['tf'] > 0:
            out.append(f'• {t["tot_tf"]}: {fmt_compute(tot["tf"])}')
    out.append('')
    out.append(t['rig_catalog'].format(cat=t['cat_' + cat], page=page + 1, pages=pages))
    out.append(f'<i>{t["rig_foot"]}</i>')
    return '\n'.join(out)


def status_text(lang, uid, user):
    t = T[lang]
    entries, tot = rig_totals(user.get('build'))
    if entries:
        mem = fmt_mem(tot['vram']) if tot['vram'] > 0 else '-'
        build_s = t['status_rig'].format(cnt=tot['cnt'], mem=mem, code=rig_code(uid, entries))
    else:
        build_s = t['status_empty']
    return (
        f'<b>📊 {t["status_title"]}</b>\n'
        f'{t["status_lang"]}\n'
        f'{t["status_build"]}: {build_s}\n'
        f'{t["status_created"]}: {int(user.get("created", 0))}\n'
        f'{t["status_ver"]}'
    )


def show_rig(api, cid, uid, user, mid=None):
    lang = user.get('lang') or 'ru'
    text = rig_text(lang, uid, user)
    rows = rig_kb(lang, user)
    if mid:
        rid = edit_or_send(api, cid, mid, text, rows)
    else:
        rid = send(api, cid, text, rows)
    if rid:
        user['rig_msg'] = rid
    return rid


def send_spec(api, cid, lang):
    text = SPEC_RU if lang == 'ru' else SPEC_EN
    return send(api, cid, text, spec_kb(lang))


def send_prompt(api, cid, lang):
    t = T[lang]
    body = PROMPT_RU if lang == 'ru' else PROMPT_EN
    text = t['prompt_head'] + '\n\n<pre>' + esc(body) + '</pre>' + t['prompt_tail']
    return send(api, cid, text, prompt_kb(lang))


def do_create(api, cid, user, lang, state, save):
    user['created'] = int(user.get('created', 0)) + 1
    save(state)
    send_spec(api, cid, lang)
    send_prompt(api, cid, lang)


WORDS_CREATE = {'создать', 'create', 'новый инструмент', 'new tool', 'инструмент', 'tool'}
WORDS_RIG = {'суперкомпьютер', 'supercomputer', 'rig', 'компьютер', 'сборка', 'build'}
WORDS_MENU = {'меню', 'menu'}
WORDS_STATUS = {'статус', 'status'}
WORDS_HELP = {'помощь', 'help', 'справка'}
WORDS_LANG = {'язык', 'language', 'lang'}


def handle_message(api, msg, state, save=save_state):
    chat = msg.get('chat') or {}
    cid = chat.get('id')
    if cid is None:
        return
    text = str(msg.get('text') or '').strip()
    if not text:
        return
    user = get_user(state, cid)
    lang = user.get('lang') or 'ru'
    t = T[lang]
    cmd = ''
    if text.startswith('/'):
        cmd = text.split()[0].split('@')[0].lower()
    else:
        word = text.lower().strip('!.').strip()
        if word in WORDS_CREATE:
            cmd = '/create'
        elif word in WORDS_RIG:
            cmd = '/rig'
        elif word in WORDS_MENU:
            cmd = '/menu'
        elif word in WORDS_STATUS:
            cmd = '/status'
        elif word in WORDS_HELP:
            cmd = '/help'
        elif word in WORDS_LANG:
            cmd = '/lang'
        else:
            cmd = '/unknown'
    if cmd == '/start':
        if user.get('lang') not in ('ru', 'en'):
            send(api, cid, T['ru']['choose'], lang_kb())
        else:
            send(api, cid, T[lang]['welcome'], main_kb(lang))
        return
    if cmd == '/lang':
        send(api, cid, T['ru']['choose'], lang_kb())
        return
    if cmd == '/menu':
        send(api, cid, t['welcome'], main_kb(lang))
        return
    if cmd == '/create':
        do_create(api, cid, user, lang, state, save)
        return
    if cmd == '/rig':
        if user.get('cat') not in CAT_ORDER:
            user['cat'] = 'consumer'
        save(state)
        show_rig(api, cid, cid, user, None)
        save(state)
        return
    if cmd == '/status':
        send(api, cid, status_text(lang, cid, user), nav_kb(lang))
        return
    if cmd == '/help':
        send(api, cid, t['help'], nav_kb(lang))
        return
    if cmd == '/cancel':
        send(api, cid, t['welcome'], main_kb(lang))
        return
    send(api, cid, t['unknown'].format(text=esc(text[:48])), nav_kb(lang))


def handle_callback(api, cb, state, save=save_state):
    data = str(cb.get('data') or '')
    cb_id = cb.get('id')
    msg = cb.get('message') or {}
    chat = msg.get('chat') or {}
    cid = chat.get('id')
    mid = msg.get('message_id')

    def answer(text=None, alert=False):
        params = {'callback_query_id': cb_id}
        if text is not None:
            params['text'] = str(text)[:200]
            params['show_alert'] = bool(alert)
        api.call('answerCallbackQuery', params)

    if cid is None:
        answer()
        return
    user = get_user(state, cid)
    if data in ('lang:ru', 'lang:en'):
        user['lang'] = data.split(':', 1)[1]
        save(state)
        answer()
        edit_or_send(api, cid, mid, T[user['lang']]['welcome'], main_kb(user['lang']))
        return
    lang = user.get('lang') or 'ru'
    t = T[lang]
    if data == 'menu:create':
        answer()
        do_create(api, cid, user, lang, state, save)
        return
    if data == 'create:prompt':
        answer()
        send_prompt(api, cid, lang)
        return
    if data == 'create:spec':
        answer()
        send_spec(api, cid, lang)
        return
    if data == 'menu:home':
        answer()
        edit_or_send(api, cid, mid, t['welcome'], main_kb(lang))
        return
    if data == 'menu:help':
        answer()
        edit_or_send(api, cid, mid, t['help'], nav_kb(lang))
        return
    if data == 'menu:status':
        answer()
        edit_or_send(api, cid, mid, status_text(lang, cid, user), nav_kb(lang))
        return
    if data == 'menu:lang':
        answer()
        edit_or_send(api, cid, mid, T['ru']['choose'], lang_kb())
        return
    if data == 'menu:rig':
        answer()
        show_rig(api, cid, cid, user, mid)
        save(state)
        return
    parts = data.split(':')
    if parts[0] == 'rig':
        op = parts[1] if len(parts) > 1 else ''
        arg = parts[2] if len(parts) > 2 else ''
        build = user['build']
        toast = None
        alert = False
        if op == 'cat' and arg in CAT_ORDER:
            user['cat'] = arg
            user['page'] = 0
        elif op == 'page' and arg:
            try:
                user['page'] = max(0, int(arg))
            except Exception:
                pass
        elif op == 'add' and arg:
            g = GPU_BY_ID.get(arg)
            if g is None:
                toast = t['unknown'].format(text=esc(arg[:24]))
            else:
                cur = int(build.get(arg, 0))
                if cur >= PER_MODEL_LIMIT:
                    toast = t['limit']
                    alert = True
                else:
                    build[arg] = cur + 1
                    toast = t['add'].format(name=g['short'], n=cur + 1)
        elif op == 'sub':
            last = None
            for key in reversed(list(build.keys())):
                try:
                    if int(build.get(key, 0)) > 0:
                        last = key
                        break
                except Exception:
                    pass
            if last is None:
                toast = t['empty_build']
            else:
                cnt = int(build[last]) - 1
                gname = GPU_BY_ID[last]['short'] if last in GPU_BY_ID else last
                if cnt <= 0:
                    del build[last]
                    toast = t['removed'].format(name=gname)
                else:
                    build[last] = cnt
                    toast = t['sub'].format(name=gname, n=cnt)
        elif op == 'clear':
            build.clear()
            toast = t['cleared']
        save(state)
        answer(toast, alert)
        show_rig(api, cid, cid, user, mid or user.get('rig_msg'))
        save(state)
        return
    answer()


def handle_update(api, update, state, save=save_state):
    if not isinstance(update, dict):
        return
    if isinstance(update.get('callback_query'), dict):
        handle_callback(api, update['callback_query'], state, save)
        return
    msg = update.get('message') or update.get('edited_message')
    if isinstance(msg, dict):
        handle_message(api, msg, state, save)


def run_polling(api, once=False):
    me = api.call('getMe', {})
    desc = str((me or {}).get('description') or '').lower() if isinstance(me, dict) else ''
    if isinstance(me, dict) and me.get('ok'):
        username = (me.get('result') or {}).get('username') or 'bot'
        print(f'[bot] connected: @{username}', file=sys.stderr)
    else:
        print(f'[bot] cannot connect: {desc or "request failed"}', file=sys.stderr)
        if 'unauthorized' in desc or 'not found' in desc:
            return 1
    state = load_state()
    offset = 0
    print('[bot] polling started, press Ctrl+C to stop', file=sys.stderr)
    while True:
        res = api.call('getUpdates', {
            'offset': offset,
            'timeout': 0 if once else 25,
            'allowed_updates': ['message', 'callback_query'],
        })
        if not isinstance(res, dict) or not res.get('ok'):
            desc = str((res or {}).get('description') or 'network error').lower() if isinstance(res, dict) else 'network error'
            if 'conflict' in desc:
                time.sleep(5)
                continue
            if 'unauthorized' in desc or 'not found' in desc:
                print('[bot] token rejected by Telegram', file=sys.stderr)
                return 1
            wait_s = 3.0
            try:
                retry = ((res.get('parameters') or {}).get('retry_after') if isinstance(res, dict) else None)
                if retry:
                    wait_s = min(max(float(retry), 1.0), 60.0)
            except Exception:
                wait_s = 3.0
            time.sleep(wait_s)
            continue
        updates = res.get('result')
        if not isinstance(updates, list):
            updates = []
        for upd in updates:
            if not isinstance(upd, dict):
                continue
            try:
                offset = max(offset, int(upd.get('update_id', 0)) + 1)
            except Exception:
                pass
            try:
                handle_update(api, upd, state, save_state)
            except Exception as exc:
                print(f'[bot] update failed: {type(exc).__name__}: {exc}', file=sys.stderr)
        if once:
            return 0


def main(argv=None):
    parser = argparse.ArgumentParser(prog='bot.py', description='NULLPOINT Telegram bot')
    parser.add_argument('--token', help='Telegram bot token')
    parser.add_argument('--selftest', action='store_true', help='run offline logic checks')
    parser.add_argument('--version', action='store_true', help='print version')
    parser.add_argument('--once', action='store_true', help='handle one batch of updates and exit')
    args = parser.parse_args(argv)
    if args.version:
        print(VERSION)
        return 0
    if args.selftest:
        return selftest()
    token = resolve_token(args.token)
    if not token:
        print(NO_TOKEN, file=sys.stderr)
        return 1
    if not token_ok(token):
        print('[bot] token format looks wrong (expected 123456789:AA...). Get a token from @BotFather.', file=sys.stderr)
        return 1
    api = Api(token)
    try:
        return run_polling(api, once=args.once)
    except KeyboardInterrupt:
        print('\n[bot] stopped', file=sys.stderr)
        return 0


def selftest():
    tmp = tempfile.mkdtemp(prefix='np-bot-')
    old_home = os.environ.get('HOME')
    old_env = os.environ.pop('NULLPOINT_BOT_TOKEN', None)
    os.environ['HOME'] = tmp
    checks = 0

    def check(cond, label):
        nonlocal checks
        if not cond:
            raise AssertionError(label)
        checks += 1

    try:
        ids = [g['id'] for g in GPU_CATALOG]
        check(len(ids) == len(set(ids)), 'unique ids')
        check(len(GPU_CATALOG) >= 45, 'catalog size')
        for cat in CAT_ORDER:
            check(any(g['cat'] == cat for g in GPU_CATALOG), 'cat ' + cat)
        for gid in ('gf256', 'gtx480', 'gtx1080ti', 'rtx5090', 'rtxpro6000', 'v100', 'h100', 'h200', 'b200', 'b300', 'gb300', 'rubin', 'rubincpx', 'mi300x', 'mi355x', 'mi455x', 'gaudi3', 'tpuironwood', 'tpu8i', 'trainium3', 'wse3', 'wse3t', 'sn40l', 'sn50', 'groqchip', 'groq3', 'blackhole', 'maia300'):
            check(gid in GPU_BY_ID, 'gpu ' + gid)
        check(len(SPEC_RU) < MAX_TEXT and len(SPEC_EN) < MAX_TEXT, 'spec length')
        api = FakeApi()
        state = {'users': {}}
        seq = [0]

        def msg(text, cid=42):
            seq[0] += 1
            handle_update(api, {'update_id': seq[0], 'message': {'message_id': seq[0], 'chat': {'id': cid, 'type': 'private'}, 'from': {'id': cid}, 'text': text}}, state, save_state)

        def cb(data, cid=42, mid=500):
            seq[0] += 1
            handle_update(api, {'update_id': seq[0], 'callback_query': {'id': 'cb' + str(seq[0]), 'from': {'id': cid}, 'data': data, 'message': {'message_id': mid, 'chat': {'id': cid, 'type': 'private'}}}}, state, save_state)

        def flat(rows):
            return [str(b.get('callback_data', '')) for row in rows for b in row]

        def labels(rows):
            return ' '.join(str(b.get('text', '')) for row in rows for b in row)

        api.reset()
        msg('/start')
        check(api.calls and api.calls[0][0] == 'sendMessage', 'start sends')
        check('lang:ru' in flat(api.last_kb()) and 'lang:en' in flat(api.last_kb()), 'lang kb')
        check('Выберите язык' in api.last_text(), 'lang text')

        api.reset()
        cb('lang:ru')
        check(api.calls[0][0] == 'answerCallbackQuery', 'lang answer')
        check('/create' in api.last_text() and '/rig' in api.last_text(), 'welcome ru')
        check('menu:create' in flat(api.last_kb()) and 'menu:rig' in flat(api.last_kb()) and 'menu:help' in flat(api.last_kb()), 'main kb')
        u = state['users']['42']
        check(u['lang'] == 'ru', 'lang saved')

        api.reset()
        cb('menu:create')
        check([m for m, _ in api.calls].count('sendMessage') == 2, 'create two messages')
        check('Как должна выглядеть библиотека' in api.texts()[0] and 'runCommand' in api.texts()[0] and 'nullpoint.py' in api.texts()[0], 'spec text')
        check('[TOOL_NAME]' in api.texts()[1] and '<pre>' in api.texts()[1] and 'Промпт' in api.texts()[1], 'prompt text')
        check('create:prompt' in flat(api.last_kb()) and 'create:spec' in flat(api.last_kb()), 'prompt kb')
        check(u['created'] == 1, 'created counter')

        api.reset()
        cb('create:prompt')
        check(len(api.texts()) == 1 and '<pre>' in api.last_text(), 'prompt again')
        api.reset()
        cb('create:spec')
        check(len(api.texts()) == 1 and 'Каркас' in api.last_text(), 'spec again')

        api.reset()
        cb('menu:rig')
        txt = api.last_text()
        keys = flat(api.last_kb())
        check('суперкомпьютер' in txt and 'Пока ничего не добавлено' in txt and 'Демо-сборка' in txt, 'rig empty')
        for k in ('rig:cat:consumer', 'rig:cat:datacenter', 'rig:cat:aichips', 'rig:cat:amdintel', 'rig:add:gf256', 'rig:sub', 'rig:clear', 'menu:home', 'rig:page:1'):
            check(k in keys, 'rig kb ' + k)

        api.reset()
        cb('rig:page:1')
        check('стр. 2/2' in api.last_text() and 'rig:add:rtx5090' in flat(api.last_kb()) and 'rig:add:rtxpro6000' in flat(api.last_kb()), 'rig page 2')
        cb('rig:cat:datacenter')
        keys = flat(api.last_kb())
        check('rig:add:h100' in keys and 'rig:add:b300' in keys and 'rig:add:rubin' in keys and 'rig:page:1' in keys, 'rig dc kb')
        check('Дата-центр' in api.last_text() and 'стр. 1/2' in api.last_text(), 'rig dc text')
        for g in ('rig:add:b300', 'rig:add:b300', 'rig:add:rubin'):
            cb(g)
        txt = api.last_text()
        check(state['users']['42']['build'] == {'b300': 2, 'rubin': 1}, 'build counts')
        for s in ('x2 NVIDIA B300 HGX', 'x1 NVIDIA Rubin', '864 GB', '35.20 TB/s', '4.00 kW', '$150,000', '8.50 PFLOPS', 'NP-RIG-', '.nullpoint.internal'):
            check(s in txt, 'rig totals ' + s)
        check('+1' in str(api.last_answer().get('text', '')), 'add toast')

        api.reset()
        cb('rig:cat:aichips')
        keys = flat(api.last_kb())
        for k in ('rig:add:tpuironwood', 'rig:add:wse3', 'rig:add:sn40l', 'rig:page:1'):
            check(k in keys, 'ai kb ' + k)
        cb('rig:add:wse3')
        cb('rig:page:1')
        keys = flat(api.last_kb())
        for k in ('rig:add:groqchip', 'rig:add:groq3', 'rig:add:blackhole', 'rig:add:maia300'):
            check(k in keys, 'ai page2 ' + k)
        cb('rig:add:groq3')
        txt = api.last_text()
        for s in ('Cerebras WSE-3', '44 GB SRAM', 'Groq 3 LPU', 'PB/s', 'kW', 'PFLOPS'):
            check(s in txt, 'ai totals ' + s)
        check(state['users']['42']['build'].get('groq3') == 1, 'groq3 added')

        api.reset()
        cb('rig:sub')
        check('groq3' not in state['users']['42']['build'], 'sub removes last')
        check('Groq 3 LPU' not in api.last_text() and 'убран' in str(api.last_answer().get('text', '')), 'sub toast')
        cb('rig:sub')
        check('wse3' not in state['users']['42']['build'], 'sub removes wse3')
        check('Cerebras WSE-3' not in api.last_text(), 'sub text')
        api.reset()
        cb('rig:clear')
        check(state['users']['42']['build'] == {}, 'clear build')
        check('Пока ничего не добавлено' in api.last_text(), 'clear text')

        state['users']['42']['build'] = {'rtx5090': 64}
        save_state(state)
        api.reset()
        cb('rig:add:rtx5090')
        check(state['users']['42']['build']['rtx5090'] == 64, 'limit hold')
        check(api.last_answer().get('show_alert') is True and 'Лимит' in str(api.last_answer().get('text', '')), 'limit alert')
        api.reset()
        cb('rig:clear')

        state['users']['42']['build'] = {'rtx5090': 2}
        save_state(state)
        fresh = load_state()
        check(fresh['users']['42']['build'].get('rtx5090') == 2 and fresh['users']['42']['lang'] == 'ru', 'state persisted')

        api.reset()
        cb('menu:help')
        check('/rig' in api.last_text() and 'menu:home' in flat(api.last_kb()), 'menu help')
        cb('menu:status')
        check('Статус' in api.last_text() and 'Язык: русский' in api.last_text() and '2 accelerators' not in api.last_text(), 'menu status')
        cb('menu:lang')
        check('lang:en' in flat(api.last_kb()), 'menu lang')
        cb('menu:zzz')
        check([m for m, _ in api.calls][-1] == 'answerCallbackQuery', 'unknown callback')
        cb('menu:home')
        check('/create' in api.last_text() and 'menu:create' in flat(api.last_kb()), 'menu home')

        api.reset()
        cb('lang:en')
        check('developer console' in api.last_text() and 'Create' in labels(api.last_kb()), 'welcome en')
        cb('menu:rig')
        txt = api.last_text()
        check('Remote supercomputer' in txt and 'x2 NVIDIA GeForce RTX 5090' in txt and 'Demo build' in txt, 'rig en')
        check('Consumer' in labels(api.last_kb()) and 'Remove last' in labels(api.last_kb()), 'rig en kb')
        cb('rig:clear')
        check('Nothing added yet' in api.last_text(), 'empty en')

        api.reset()
        msg('create')
        check(len(api.texts()) == 2 and 'How a NULLPOINT library' in api.texts()[0] and 'AI prompt' in api.texts()[1] and '[TOOL_NAME]' in api.texts()[1], 'create en')
        api.reset()
        msg('/status')
        check('Status' in api.last_text() and 'Language: English' in api.last_text() and 'Blueprints created' in api.last_text(), 'status en')
        api.reset()
        msg('/help')
        check('/rig' in api.last_text() and 'Supercomputer' in api.last_text(), 'help en')
        api.reset()
        msg('/lang')
        check('lang:ru' in flat(api.last_kb()) and 'lang:en' in flat(api.last_kb()), 'lang again')
        api.reset()
        cb('lang:ru')
        msg('/status')
        check('Язык: русский' in api.last_text() and 'Создано инструкций' in api.last_text(), 'status ru')

        api.reset()
        msg('/nope<b>x')
        check(api.calls and api.calls[0][0] == 'sendMessage' and '&lt;b&gt;' in api.last_text() and '<b>x' not in api.last_text(), 'escape unknown')
        msg('привет')
        check('Не понял команду' in api.last_text(), 'word unknown')
        api.reset()
        msg('создать')
        check(len(api.texts()) == 2 and 'Как должна выглядеть библиотека' in api.texts()[0], 'word create')
        api.reset()
        msg('суперкомпьютер')
        check('суперкомпьютер' in api.last_text() and any(k.startswith('rig:add:') for k in flat(api.last_kb())), 'word rig')
        api.reset()
        msg('/start')
        check('/create' in api.last_text() and 'menu:rig' in flat(api.last_kb()), 'start with lang')
        api.reset()
        cb('rig:add:unknownmodel')
        check(api.calls and api.calls[0][0] == 'answerCallbackQuery' and api.texts(), 'unknown model safe')

        texts = []
        for m, p in api.history:
            if m in ('sendMessage', 'editMessageText'):
                txt = str(p.get('text', ''))
                texts.append(txt)
                check(len(txt) <= 4096, 'text limit')
                check('\u2014' not in txt and '\u2013' not in txt, 'no long dash')
                check(p.get('parse_mode') == 'HTML', 'html mode')
                rows = (p.get('reply_markup') or {}).get('inline_keyboard') or []
                for row in rows:
                    for b in row:
                        check(len(str(b.get('callback_data', '')).encode('utf-8')) <= 64, 'callback data')
                        check(bool(b.get('text')), 'button text')
        check(len(texts) > 30, 'enough texts')

        tok = '123456789:AAFakeTokenForSelfTest_1234567890'
        d = ensure_dir()
        with open(os.path.join(d, 'bot.json'), 'w', encoding='utf-8') as f:
            json.dump({'token': tok}, f)
        check(resolve_token(None) == tok, 'token config')
        check(token_ok(tok), 'token format')
        check(not token_ok('bad') and not token_ok('123:short'), 'bad token')
        os.environ['NULLPOINT_BOT_TOKEN'] = '987654321:BBEnvTokenForSelfTest_9876543210'
        check(resolve_token(None).startswith('987654321:'), 'token env')
        check(resolve_token('111111111:CCExplicitTokenForSelfTest_111111') == '111111111:CCExplicitTokenForSelfTest_111111', 'token explicit')
        os.environ.pop('NULLPOINT_BOT_TOKEN', None)
        check(GPU_BY_ID['rtx5090']['vram'] == 32 and GPU_BY_ID['rubin']['vram'] == 288 and GPU_BY_ID['mi455x']['vram'] == 432, 'key specs')
    finally:
        if old_env is not None:
            os.environ['NULLPOINT_BOT_TOKEN'] = old_env
        else:
            os.environ.pop('NULLPOINT_BOT_TOKEN', None)
        if old_home is None:
            os.environ.pop('HOME', None)
        else:
            os.environ['HOME'] = old_home
        shutil.rmtree(tmp, ignore_errors=True)
    print('selftest ok, checks:', checks)
    return 0


def run():
    return main([])


if __name__ == '__main__':
    sys.exit(main())
