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
import random
import tempfile
import urllib.request
import urllib.error

VERSION = 'nullpoint bot 1.1'
API_BASE = 'https://api.telegram.org/bot'
PER_PAGE = 8
PER_MODEL_LIMIT = 64
MAX_TEXT = 4000
CAT_ORDER = ['consumer', 'datacenter', 'amdintel', 'aichips', 'noname', 'cpus', 'boards', 'ram', 'storage', 'infra']
CAT_ICON = {
    'consumer': '🖥', 'datacenter': '🏢', 'amdintel': '🔴', 'aichips': '⚡', 'noname': '👻',
    'cpus': '🧠', 'boards': '🧩', 'ram': '📏', 'storage': '💾', 'infra': '🔌',
}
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


def fmt_storage(tb):
    if tb >= 1000:
        return f'{tb / 1000:.2f} PB'
    if tb >= 1:
        return f'{tb:.2f} TB'
    return f'{tb * 1000:.0f} GB'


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
        'btn_random': '🎲 Случайная сборка',
        'cat_consumer': 'Потребительские',
        'cat_datacenter': 'Дата-центр',
        'cat_aichips': 'ИИ-чипы',
        'cat_amdintel': 'AMD и Intel',
        'cat_noname': 'Ноунеймы и ретро',
        'cat_cpus': 'Процессоры',
        'cat_boards': 'Материнские платы',
        'cat_ram': 'Оперативная память',
        'cat_storage': 'Диски и накопители',
        'cat_infra': 'Питание, холод, сеть',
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
        'tot_cnt': 'всего железа',
        'tot_acc': 'ускорителей и GPU',
        'tot_cpu': 'процессоров',
        'tot_board': 'плат',
        'tot_ram': 'модулей памяти',
        'tot_mem': 'память',
        'tot_bw': 'пропускная способность',
        'tot_storage': 'накопители',
        'tot_psu': 'БП (мощность)',
        'tot_cool': 'охлаждение (отвод)',
        'tot_net': 'сеть',
        'tot_power': 'мощность',
        'tot_price': 'цена (оценка)',
        'tot_tf': 'вычисления (оценка)',
        'rig_checks': 'Проверка сборки',
        'chk_socket_ok': 'сокет {cpu} совпадает с платой',
        'chk_socket_bad': 'сокет не совпадает: CPU {cpu}, плата {board}',
        'chk_ram_ok': 'память {kind} подходит к плате',
        'chk_ram_bad': 'память не подходит: модули {ram}, плата {board}',
        'chk_psu_none': 'БП не выбран, нагрузка {need}',
        'chk_psu_bad': 'БП не хватает: нагрузка {need}, БП {have}',
        'chk_psu_ok': 'БП хватает: нагрузка {need}, БП {have}',
        'chk_cool_none': 'охлаждение не выбрано, греет на {need}',
        'chk_cool_bad': 'охлаждения мало: греет на {need}, отводит {have}',
        'chk_cool_ok': 'охлаждение справляется: {need} из {have}',
        'random_done': '🎲 Случайная сборка готова',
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
        'status_ver': 'Версия: nullpoint bot 1.1',
        'status_rig': '{cnt} ед. железа, {mem}, {code}',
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
            '/rig - собрать суперкомпьютер: GPU, CPU, платы, память, диски, питание, сеть\n'
            '/status - язык, текущая сборка, счётчик\n'
            '/lang - сменить язык\n'
            '/help - эта справка\n\n'
            '<b>Кнопки</b>\n'
            '🛠 Создать - два сообщения: структура библиотеки и готовый промпт\n'
            '🖥 Суперкомпьютер - 10 вкладок каталога, +1 по нажатию на модель, 🎲 случайная сборка, снять последнюю или сбросить\n'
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
        'btn_random': '🎲 Random build',
        'cat_consumer': 'Consumer',
        'cat_datacenter': 'Datacenter',
        'cat_aichips': 'AI chips',
        'cat_amdintel': 'AMD and Intel',
        'cat_noname': 'No-names and retro',
        'cat_cpus': 'CPUs',
        'cat_boards': 'Motherboards',
        'cat_ram': 'RAM',
        'cat_storage': 'Storage',
        'cat_infra': 'Power, cooling, network',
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
        'tot_cnt': 'parts total',
        'tot_acc': 'accelerators and GPUs',
        'tot_cpu': 'CPUs',
        'tot_board': 'motherboards',
        'tot_ram': 'RAM modules',
        'tot_mem': 'memory',
        'tot_bw': 'memory bandwidth',
        'tot_storage': 'storage',
        'tot_psu': 'PSU capacity',
        'tot_cool': 'cooling capacity',
        'tot_net': 'network',
        'tot_power': 'power',
        'tot_price': 'price (est.)',
        'tot_tf': 'compute (est.)',
        'rig_checks': 'Build checks',
        'chk_socket_ok': 'socket {cpu} matches the board',
        'chk_socket_bad': 'socket mismatch: CPU {cpu}, board {board}',
        'chk_ram_ok': 'RAM {kind} fits the board',
        'chk_ram_bad': 'RAM mismatch: modules {ram}, board {board}',
        'chk_psu_none': 'no PSU selected, load is {need}',
        'chk_psu_bad': 'PSU is too weak: load {need}, PSU {have}',
        'chk_psu_ok': 'PSU is enough: load {need}, PSU {have}',
        'chk_cool_none': 'no cooling selected, heat is {need}',
        'chk_cool_bad': 'cooling is too weak: heat {need}, removal {have}',
        'chk_cool_ok': 'cooling is enough: {need} of {have}',
        'random_done': '🎲 Random build is ready',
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
        'status_ver': 'Version: nullpoint bot 1.1',
        'status_rig': '{cnt} parts, {mem}, {code}',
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
            '/rig - build a supercomputer: GPUs, CPUs, boards, RAM, storage, power, network\n'
            '/status - language, current build, counter\n'
            '/lang - change language\n'
            '/help - this help\n\n'
            '<b>Buttons</b>\n'
            '🛠 Create - two messages: library blueprint and a ready prompt\n'
            '🖥 Supercomputer - 10 catalog tabs, +1 per model tap, 🎲 random build, remove last or reset\n'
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
        'kind': 'gpu', 'spec': '',
    }


def K(gid, cat, vendor, name, short, year, spec, price, tdp=0, kind='ram', vram=0, bw=0, tf=0, note='', **extra):
    item = {
        'id': gid, 'cat': cat, 'vendor': vendor, 'name': name, 'short': short,
        'year': year, 'vram': vram, 'mem': '', 'bw': bw, 'tdp': tdp,
        'price': price, 'tflops': tf, 'note': note, 'kind': kind, 'spec': spec,
    }
    item.update(extra)
    return item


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

GPU_CATALOG += [
    G('gf2gts', 'consumer', 'NVIDIA', 'NVIDIA GeForce2 GTS', 'GeForce2 GTS', 2000, 0.032, 'DDR', 0.0053, 15, 299, 0.0008, 'NV15'),
    G('gf3ti500', 'consumer', 'NVIDIA', 'NVIDIA GeForce3 Ti 500', 'GeForce3 Ti 500', 2001, 0.064, 'DDR', 0.008, 20, 349, 0.0038, 'NV20'),
    G('gf4ti4600', 'consumer', 'NVIDIA', 'NVIDIA GeForce4 Ti 4600', 'GeForce4 Ti 4600', 2002, 0.128, 'DDR', 0.0104, 25, 399, 0.005, 'NV25'),
    G('fx5800ultra', 'consumer', 'NVIDIA', 'NVIDIA GeForce FX 5800 Ultra', 'FX 5800 Ultra', 2003, 0.128, 'GDDR2', 0.0128, 73, 499, 0.008, 'NV30, Dustbuster fan'),
    G('g6800ultra', 'consumer', 'NVIDIA', 'NVIDIA GeForce 6800 Ultra', '6800 Ultra', 2004, 0.256, 'GDDR3', 0.0352, 110, 499, 0.013, 'NV40'),
    G('g7800gtx', 'consumer', 'NVIDIA', 'NVIDIA GeForce 7800 GTX', '7800 GTX', 2005, 0.256, 'GDDR3', 0.0544, 86, 599, 0.033, 'G70'),
    G('g8800gt', 'consumer', 'NVIDIA', 'NVIDIA GeForce 8800 GT', '8800 GT', 2007, 0.5, 'GDDR3', 0.0576, 105, 249, 0.067, 'G92'),
    G('gtx280', 'consumer', 'NVIDIA', 'NVIDIA GeForce GTX 280', 'GTX 280', 2008, 1, 'GDDR3', 0.1416, 236, 649, 0.186, 'GT200'),
    G('gtx295', 'consumer', 'NVIDIA', 'NVIDIA GeForce GTX 295', 'GTX 295', 2009, 1.792, 'GDDR3', 0.2238, 289, 499, 0.357, 'dual GPU'),
    G('gtx460', 'consumer', 'NVIDIA', 'NVIDIA GeForce GTX 460 1GB', 'GTX 460', 2010, 1, 'GDDR5', 0.1152, 160, 199, 0.181, 'GF104'),
    G('gtx560ti', 'consumer', 'NVIDIA', 'NVIDIA GeForce GTX 560 Ti', 'GTX 560 Ti', 2011, 1, 'GDDR5', 0.128, 170, 249, 0.253, 'GF114'),
    G('gtx590', 'consumer', 'NVIDIA', 'NVIDIA GeForce GTX 590', 'GTX 590', 2011, 3, 'GDDR5', 0.327, 365, 699, 0.498, 'dual GPU'),
    G('gtx660ti', 'consumer', 'NVIDIA', 'NVIDIA GeForce GTX 660 Ti', 'GTX 660 Ti', 2012, 2, 'GDDR5', 0.144, 150, 299, 0.492, 'Kepler'),
    G('gtx690', 'consumer', 'NVIDIA', 'NVIDIA GeForce GTX 690', 'GTX 690', 2012, 4, 'GDDR5', 0.384, 300, 999, 1.124, 'dual GK104'),
    G('gtx760', 'consumer', 'NVIDIA', 'NVIDIA GeForce GTX 760', 'GTX 760', 2013, 2, 'GDDR5', 0.192, 170, 249, 0.45, 'Kepler'),
    G('gtx750ti', 'consumer', 'NVIDIA', 'NVIDIA GeForce GTX 750 Ti', 'GTX 750 Ti', 2014, 2, 'GDDR5', 0.0864, 60, 149, 0.278, 'Maxwell'),
    G('gtx970', 'consumer', 'NVIDIA', 'NVIDIA GeForce GTX 970', 'GTX 970', 2014, 4, 'GDDR5', 0.224, 145, 329, 0.698, 'Maxwell'),
    G('gtx980', 'consumer', 'NVIDIA', 'NVIDIA GeForce GTX 980', 'GTX 980', 2014, 4, 'GDDR5', 0.224, 165, 549, 0.922, 'Maxwell'),
    G('gtx960', 'consumer', 'NVIDIA', 'NVIDIA GeForce GTX 960', 'GTX 960', 2015, 2, 'GDDR5', 0.112, 120, 199, 0.492, 'Maxwell'),
    G('gtx1050ti', 'consumer', 'NVIDIA', 'NVIDIA GeForce GTX 1050 Ti', 'GTX 1050 Ti', 2016, 4, 'GDDR5', 0.112, 75, 139, 0.4, 'Pascal'),
    G('gtx1060', 'consumer', 'NVIDIA', 'NVIDIA GeForce GTX 1060 6GB', 'GTX 1060', 2016, 6, 'GDDR5', 0.192, 120, 249, 0.77, 'Pascal, mining favorite'),
    G('gtx1070', 'consumer', 'NVIDIA', 'NVIDIA GeForce GTX 1070', 'GTX 1070', 2016, 8, 'GDDR5', 0.256, 150, 379, 1.29, 'Pascal'),
    G('gtx1650', 'consumer', 'NVIDIA', 'NVIDIA GeForce GTX 1650', 'GTX 1650', 2019, 4, 'GDDR5', 0.128, 75, 149, 0.596, 'Turing'),
    G('gtx1660s', 'consumer', 'NVIDIA', 'NVIDIA GeForce GTX 1660 Super', 'GTX 1660 Super', 2019, 6, 'GDDR6', 0.336, 125, 229, 1.006, 'Turing'),
    G('rtx2060', 'consumer', 'NVIDIA', 'NVIDIA GeForce RTX 2060', 'RTX 2060', 2019, 6, 'GDDR6', 0.336, 160, 349, 1.29, 'Turing'),
    G('rtx2070s', 'consumer', 'NVIDIA', 'NVIDIA GeForce RTX 2070 Super', 'RTX 2070 Super', 2019, 8, 'GDDR6', 0.448, 215, 499, 1.81, 'Turing'),
    G('rtx2080', 'consumer', 'NVIDIA', 'NVIDIA GeForce RTX 2080', 'RTX 2080', 2018, 8, 'GDDR6', 0.448, 215, 699, 2.02, 'Turing'),
    G('rtx3060', 'consumer', 'NVIDIA', 'NVIDIA GeForce RTX 3060 12GB', 'RTX 3060 12GB', 2021, 12, 'GDDR6', 0.36, 170, 329, 2.55, 'Ampere'),
    G('rtx3060ti', 'consumer', 'NVIDIA', 'NVIDIA GeForce RTX 3060 Ti', 'RTX 3060 Ti', 2020, 8, 'GDDR6', 0.448, 200, 399, 3.24, 'Ampere'),
    G('rtx3070', 'consumer', 'NVIDIA', 'NVIDIA GeForce RTX 3070', 'RTX 3070', 2020, 8, 'GDDR6', 0.448, 220, 499, 4.06, 'Ampere'),
    G('rtx3080', 'consumer', 'NVIDIA', 'NVIDIA GeForce RTX 3080 10GB', 'RTX 3080', 2020, 10, 'GDDR6X', 0.76, 320, 699, 5.95, 'Ampere'),
    G('rtx3090ti', 'consumer', 'NVIDIA', 'NVIDIA GeForce RTX 3090 Ti', 'RTX 3090 Ti', 2022, 24, 'GDDR6X', 1.008, 450, 1999, 8.0, 'Ampere'),
    G('rtx4060', 'consumer', 'NVIDIA', 'NVIDIA GeForce RTX 4060', 'RTX 4060', 2023, 8, 'GDDR6', 0.272, 115, 299, 3.02, 'Ada Lovelace'),
    G('rtx4060ti', 'consumer', 'NVIDIA', 'NVIDIA GeForce RTX 4060 Ti 16GB', 'RTX 4060 Ti 16GB', 2023, 16, 'GDDR6', 0.288, 165, 499, 4.42, 'Ada Lovelace'),
    G('rtx4070', 'consumer', 'NVIDIA', 'NVIDIA GeForce RTX 4070', 'RTX 4070', 2023, 12, 'GDDR6X', 0.504, 200, 599, 5.82, 'Ada Lovelace'),
    G('rtx4070s', 'consumer', 'NVIDIA', 'NVIDIA GeForce RTX 4070 Super', 'RTX 4070 Super', 2024, 12, 'GDDR6X', 0.504, 220, 599, 7.1, 'Ada Lovelace'),
    G('rtx4080', 'consumer', 'NVIDIA', 'NVIDIA GeForce RTX 4080', 'RTX 4080', 2022, 16, 'GDDR6X', 0.717, 320, 1199, 9.74, 'Ada Lovelace'),
    G('rtx4080s', 'consumer', 'NVIDIA', 'NVIDIA GeForce RTX 4080 Super', 'RTX 4080 Super', 2024, 16, 'GDDR6X', 0.736, 320, 999, 10.44, 'Ada Lovelace'),
    G('rtx5060', 'consumer', 'NVIDIA', 'NVIDIA GeForce RTX 5060', 'RTX 5060', 2025, 8, 'GDDR7', 0.448, 145, 299, 3.84, 'Blackwell'),
    G('rtx5060ti', 'consumer', 'NVIDIA', 'NVIDIA GeForce RTX 5060 Ti 16GB', 'RTX 5060 Ti 16GB', 2025, 16, 'GDDR7', 0.448, 180, 429, 4.74, 'Blackwell'),
    G('rtx5070', 'consumer', 'NVIDIA', 'NVIDIA GeForce RTX 5070', 'RTX 5070', 2025, 12, 'GDDR7', 0.672, 250, 549, 6.18, 'Blackwell'),
    G('rtx5070ti', 'consumer', 'NVIDIA', 'NVIDIA GeForce RTX 5070 Ti', 'RTX 5070 Ti', 2025, 16, 'GDDR7', 0.896, 300, 749, 8.78, 'Blackwell'),
    G('rtx5080', 'consumer', 'NVIDIA', 'NVIDIA GeForce RTX 5080', 'RTX 5080', 2025, 16, 'GDDR7', 0.96, 360, 999, 11.26, 'Blackwell'),
    G('rtx5090d', 'consumer', 'NVIDIA', 'NVIDIA GeForce RTX 5090D', 'RTX 5090D', 2025, 32, 'GDDR7', 1.79, 575, 1649, 88.0, 'China market'),
    G('titanv', 'consumer', 'NVIDIA', 'NVIDIA Titan V', 'Titan V', 2017, 12, 'HBM2', 0.6528, 250, 2999, 2.72, 'Volta, collectors item'),
    G('titanrtx', 'consumer', 'NVIDIA', 'NVIDIA Titan RTX', 'Titan RTX', 2018, 24, 'GDDR6', 0.672, 280, 2499, 3.26, 'Turing'),
    G('quadrortx8000', 'consumer', 'NVIDIA', 'NVIDIA Quadro RTX 8000', 'Quadro RTX 8000', 2018, 48, 'GDDR6', 0.672, 260, 9999, 3.26, 'Turing workstation'),
    G('quadrop6000', 'consumer', 'NVIDIA', 'NVIDIA Quadro P6000', 'Quadro P6000', 2016, 24, 'GDDR5X', 0.432, 250, 4999, 1.89, 'Pascal workstation'),
    G('rtxa4000', 'consumer', 'NVIDIA', 'NVIDIA RTX A4000', 'RTX A4000', 2021, 16, 'GDDR6', 0.448, 140, 1000, 3.84, 'Ampere workstation'),
    G('rtxa5000', 'consumer', 'NVIDIA', 'NVIDIA RTX A5000', 'RTX A5000', 2021, 24, 'GDDR6', 0.768, 230, 2500, 5.56, 'Ampere workstation'),
    G('rtxpro5000', 'consumer', 'NVIDIA', 'NVIDIA RTX PRO 5000 Blackwell', 'RTX PRO 5000', 2025, 48, 'GDDR7', 1.34, 300, 4500, 60.0, 'Blackwell workstation, est.'),
    G('rtxpro4000', 'consumer', 'NVIDIA', 'NVIDIA RTX PRO 4000 Blackwell', 'RTX PRO 4000', 2025, 24, 'GDDR7', 0.672, 200, 2500, 30.0, 'Blackwell workstation, est.'),
]
GPU_CATALOG += [
    G('k10', 'datacenter', 'NVIDIA', 'NVIDIA Tesla K10', 'Tesla K10', 2012, 8, 'GDDR5', 0.32, 225, 2999, 4.58, 'Kepler, dual GPU'),
    G('k20x', 'datacenter', 'NVIDIA', 'NVIDIA Tesla K20X', 'Tesla K20X', 2013, 6, 'GDDR5', 0.25, 235, 2999, 3.95, 'Kepler'),
    G('k40', 'datacenter', 'NVIDIA', 'NVIDIA Tesla K40', 'Tesla K40', 2013, 12, 'GDDR5', 0.288, 235, 4999, 4.29, 'Kepler'),
    G('k80', 'datacenter', 'NVIDIA', 'NVIDIA Tesla K80', 'Tesla K80', 2014, 24, 'GDDR5', 0.48, 300, 4999, 8.74, 'dual GK210'),
    G('m40', 'datacenter', 'NVIDIA', 'NVIDIA Tesla M40', 'Tesla M40', 2015, 24, 'GDDR5', 0.288, 250, 3999, 6.8, 'Maxwell'),
    G('p4', 'datacenter', 'NVIDIA', 'NVIDIA Tesla P4', 'Tesla P4', 2016, 8, 'GDDR5', 0.192, 75, 1999, 5.5, 'Pascal, low profile'),
    G('p40', 'datacenter', 'NVIDIA', 'NVIDIA Tesla P40', 'Tesla P40', 2016, 24, 'GDDR5', 0.346, 250, 4999, 12, 'Pascal, INT8'),
    G('p100', 'datacenter', 'NVIDIA', 'NVIDIA Tesla P100 PCIe', 'Tesla P100', 2016, 16, 'HBM2', 0.732, 250, 7999, 18.7, 'Pascal, FP16'),
    G('t4', 'datacenter', 'NVIDIA', 'NVIDIA Tesla T4', 'Tesla T4', 2018, 16, 'GDDR6', 0.32, 70, 2199, 8.1, 'Turing, inference'),
    G('v100pcie', 'datacenter', 'NVIDIA', 'NVIDIA Tesla V100 PCIe 32GB', 'V100 PCIe', 2018, 32, 'HBM2', 0.9, 250, 9999, 112, 'Volta'),
    G('a10', 'datacenter', 'NVIDIA', 'NVIDIA A10', 'A10', 2021, 24, 'GDDR6', 0.6, 150, 3499, 31.2, 'Ampere, inference'),
    G('a16', 'datacenter', 'NVIDIA', 'NVIDIA A16', 'A16', 2021, 64, 'GDDR6', 0.4, 250, 4999, 35.2, 'Ampere, 4 dies'),
    G('a30', 'datacenter', 'NVIDIA', 'NVIDIA A30', 'A30', 2021, 24, 'HBM2', 0.933, 165, 4999, 24, 'Ampere'),
    G('a40', 'datacenter', 'NVIDIA', 'NVIDIA A40', 'A40', 2020, 48, 'GDDR6', 0.696, 300, 4999, 37.4, 'Ampere'),
    G('a100pcie', 'datacenter', 'NVIDIA', 'NVIDIA A100 PCIe 80GB', 'A100 PCIe', 2021, 80, 'HBM2e', 1.935, 300, 14999, 312, 'Ampere'),
    G('a10040', 'datacenter', 'NVIDIA', 'NVIDIA A100 SXM 40GB', 'A100 40GB', 2020, 40, 'HBM2', 1.555, 400, 9999, 312, 'Ampere'),
    G('a800', 'datacenter', 'NVIDIA', 'NVIDIA A800 80GB', 'A800', 2022, 80, 'HBM2e', 1.94, 400, 11999, 312, 'China market'),
    G('h800', 'datacenter', 'NVIDIA', 'NVIDIA H800 SXM', 'H800', 2023, 80, 'HBM3', 3.35, 700, 29999, 989, 'China market'),
    G('h100pcie', 'datacenter', 'NVIDIA', 'NVIDIA H100 PCIe 80GB', 'H100 PCIe', 2022, 80, 'HBM2e', 2.0, 350, 24999, 756, 'Hopper'),
    G('h200nvl', 'datacenter', 'NVIDIA', 'NVIDIA H200 NVL', 'H200 NVL', 2024, 141, 'HBM3e', 4.8, 600, 34999, 989, 'Hopper, PCIe form'),
    G('gb200', 'datacenter', 'NVIDIA', 'NVIDIA GB200 (per GPU)', 'GB200', 2024, 192, 'HBM3e', 8.0, 1200, 42000, 2250, 'Grace Blackwell'),
    G('b100', 'datacenter', 'NVIDIA', 'NVIDIA B100 (est.)', 'B100', 2024, 192, 'HBM3e', 8.0, 1000, 39999, 2000, 'Blackwell, est.'),
    G('l4', 'datacenter', 'NVIDIA', 'NVIDIA L4', 'L4', 2023, 24, 'GDDR6', 0.3, 72, 2499, 30.3, 'Ada, inference'),
    G('l40', 'datacenter', 'NVIDIA', 'NVIDIA L40', 'L40', 2022, 48, 'GDDR6', 0.864, 300, 6999, 90.5, 'Ada'),
    G('l40s', 'datacenter', 'NVIDIA', 'NVIDIA L40S', 'L40S', 2023, 48, 'GDDR6', 0.864, 350, 7999, 91.6, 'Ada, no NVLink'),
    G('rubinultra', 'datacenter', 'NVIDIA', 'NVIDIA Rubin Ultra (est.)', 'Rubin Ultra', 2027, 1024, 'HBM4', 32, 3600, 90000, 15000, '4 reticle, est.'),
    G('dgxh100', 'datacenter', 'NVIDIA', 'NVIDIA DGX H100 (8x H100)', 'DGX H100', 2022, 640, 'HBM3', 26.8, 10200, 299999, 7912, 'whole node, 8 GPUs'),
    G('dgxb200', 'datacenter', 'NVIDIA', 'NVIDIA DGX B200 (8x B200)', 'DGX B200', 2024, 1440, 'HBM3e', 64, 14300, 499999, 18000, 'whole node, 8 GPUs'),
    G('gb200nvl72', 'datacenter', 'NVIDIA', 'NVIDIA GB200 NVL72 (rack)', 'GB200 NVL72', 2024, 13824, 'HBM3e', 576, 120000, 3000000, 162000, 'rack, 72 GPUs'),
]
GPU_CATALOG += [
    G('hd3870', 'amdintel', 'AMD', 'AMD Radeon HD 3870', 'HD 3870', 2007, 0.512, 'GDDR4', 0.072, 106, 219, 0.5, 'RV670'),
    G('hd4870', 'amdintel', 'AMD', 'AMD Radeon HD 4870', 'HD 4870', 2008, 0.512, 'GDDR5', 0.115, 150, 299, 1.2, 'RV770'),
    G('hd6970', 'amdintel', 'AMD', 'AMD Radeon HD 6970', 'HD 6970', 2010, 2, 'GDDR5', 0.176, 250, 369, 2.7, 'Cayman'),
    G('hd7970', 'amdintel', 'AMD', 'AMD Radeon HD 7970', 'HD 7970', 2012, 3, 'GDDR5', 0.264, 250, 549, 3.79, 'Tahiti'),
    G('r9390', 'amdintel', 'AMD', 'AMD Radeon R9 390', 'R9 390', 2015, 8, 'GDDR5', 0.384, 275, 329, 5.12, 'Grenada'),
    G('furyx', 'amdintel', 'AMD', 'AMD Radeon R9 Fury X', 'R9 Fury X', 2015, 4, 'HBM', 0.512, 275, 649, 8.6, 'Fiji, first HBM'),
    G('veg64', 'amdintel', 'AMD', 'AMD Radeon RX Vega 64', 'RX Vega 64', 2017, 8, 'HBM2', 0.484, 295, 499, 12.7, 'Vega'),
    G('radeonvii', 'amdintel', 'AMD', 'AMD Radeon VII', 'Radeon VII', 2019, 16, 'HBM2', 1.0, 300, 699, 13.8, 'Vega 20, 7nm'),
    G('rx570', 'amdintel', 'AMD', 'AMD Radeon RX 570', 'RX 570', 2017, 8, 'GDDR5', 0.256, 150, 229, 5.1, 'Polaris, mining favorite'),
    G('rx590', 'amdintel', 'AMD', 'AMD Radeon RX 590', 'RX 590', 2018, 8, 'GDDR5', 0.256, 225, 279, 7.1, 'Polaris refresh'),
    G('rx5500xt', 'amdintel', 'AMD', 'AMD Radeon RX 5500 XT 8GB', 'RX 5500 XT', 2019, 8, 'GDDR6', 0.224, 130, 199, 5.2, 'RDNA'),
    G('rx5600xt', 'amdintel', 'AMD', 'AMD Radeon RX 5600 XT', 'RX 5600 XT', 2020, 6, 'GDDR6', 0.288, 150, 279, 7.2, 'RDNA'),
    G('rx5700xt', 'amdintel', 'AMD', 'AMD Radeon RX 5700 XT', 'RX 5700 XT', 2019, 8, 'GDDR6', 0.448, 225, 399, 9.75, 'RDNA'),
    G('rx6600', 'amdintel', 'AMD', 'AMD Radeon RX 6600', 'RX 6600', 2021, 8, 'GDDR6', 0.224, 132, 329, 8.93, 'RDNA 2'),
    G('rx6700xt', 'amdintel', 'AMD', 'AMD Radeon RX 6700 XT', 'RX 6700 XT', 2021, 12, 'GDDR6', 0.384, 230, 479, 13.2, 'RDNA 2'),
    G('rx6800xt', 'amdintel', 'AMD', 'AMD Radeon RX 6800 XT', 'RX 6800 XT', 2020, 16, 'GDDR6', 0.512, 300, 649, 20.7, 'RDNA 2'),
    G('rx6950xt', 'amdintel', 'AMD', 'AMD Radeon RX 6950 XT', 'RX 6950 XT', 2022, 16, 'GDDR6', 0.576, 335, 1099, 23.7, 'RDNA 2'),
    G('rx7600', 'amdintel', 'AMD', 'AMD Radeon RX 7600', 'RX 7600', 2023, 8, 'GDDR6', 0.288, 165, 269, 21.75, 'RDNA 3'),
    G('rx7700xt', 'amdintel', 'AMD', 'AMD Radeon RX 7700 XT', 'RX 7700 XT', 2023, 12, 'GDDR6', 0.432, 245, 449, 35.2, 'RDNA 3'),
    G('rx7800xt', 'amdintel', 'AMD', 'AMD Radeon RX 7800 XT', 'RX 7800 XT', 2023, 16, 'GDDR6', 0.624, 263, 499, 37.3, 'RDNA 3'),
    G('rx9060xt', 'amdintel', 'AMD', 'AMD Radeon RX 9060 XT 16GB', 'RX 9060 XT', 2025, 16, 'GDDR6', 0.322, 160, 349, 26.0, 'RDNA 4'),
    G('rx9070', 'amdintel', 'AMD', 'AMD Radeon RX 9070', 'RX 9070', 2025, 16, 'GDDR6', 0.645, 220, 549, 48.0, 'RDNA 4'),
    G('rx9070gre', 'amdintel', 'AMD', 'AMD Radeon RX 9070 GRE', 'RX 9070 GRE', 2025, 12, 'GDDR6', 0.432, 220, 449, 38.0, 'China market'),
    G('w5700', 'amdintel', 'AMD', 'AMD Radeon Pro W5700', 'Radeon Pro W5700', 2019, 8, 'GDDR6', 0.448, 205, 799, 9.75, 'RDNA workstation'),
    G('w6800', 'amdintel', 'AMD', 'AMD Radeon Pro W6800', 'Radeon Pro W6800', 2021, 32, 'GDDR6', 0.512, 250, 2249, 17.8, 'RDNA 2 workstation'),
    G('w7900', 'amdintel', 'AMD', 'AMD Radeon Pro W7900', 'Radeon Pro W7900', 2023, 48, 'GDDR6', 0.864, 295, 3499, 61.3, 'RDNA 3 workstation'),
    G('mi6', 'amdintel', 'AMD', 'AMD Instinct MI6', 'MI6', 2016, 16, 'GDDR5', 0.224, 150, 1499, 5.7, 'Polaris, FP32'),
    G('mi8', 'amdintel', 'AMD', 'AMD Instinct MI8', 'MI8', 2017, 16, 'HBM2', 0.41, 175, 2499, 8.4, 'Fiji'),
    G('mi25', 'amdintel', 'AMD', 'AMD Instinct MI25', 'MI25', 2017, 16, 'HBM2', 0.484, 300, 2999, 12.3, 'Vega'),
    G('mi50', 'amdintel', 'AMD', 'AMD Instinct MI50 32GB', 'MI50', 2018, 32, 'HBM2', 1.02, 300, 3999, 13.4, 'Vega 20'),
    G('mi60', 'amdintel', 'AMD', 'AMD Instinct MI60', 'MI60', 2018, 32, 'HBM2', 1.02, 300, 4999, 14.7, 'Vega 20, 7nm'),
    G('mi210', 'amdintel', 'AMD', 'AMD Instinct MI210', 'MI210', 2021, 64, 'HBM2e', 1.6, 300, 7999, 181, 'CDNA 2'),
    G('mi300a', 'amdintel', 'AMD', 'AMD Instinct MI300A', 'MI300A', 2023, 128, 'HBM3', 5.3, 550, 14999, 980, 'APU, 24 Zen 4 cores'),
    G('mi350x', 'amdintel', 'AMD', 'AMD Instinct MI350X', 'MI350X', 2025, 288, 'HBM3e', 8.0, 1000, 24999, 2400, 'CDNA 4, air cooled'),
    G('mi400', 'amdintel', 'AMD', 'AMD Instinct MI400 (est.)', 'MI400', 2026, 432, 'HBM4', 19.6, 1300, 39999, 20000, 'CDNA 6, Helios, est.'),
    G('i740', 'amdintel', 'Intel', 'Intel i740', 'Intel i740', 1998, 0.008, 'SDR', 0.0006, 8, 99, 0.00015, 'first Intel GPU'),
    G('arca310', 'amdintel', 'Intel', 'Intel Arc A310', 'Arc A310', 2022, 4, 'GDDR6', 0.096, 75, 110, 3.1, 'Alchemist'),
    G('arca380', 'amdintel', 'Intel', 'Intel Arc A380', 'Arc A380', 2022, 6, 'GDDR6', 0.192, 75, 139, 6.7, 'Alchemist'),
    G('arca750', 'amdintel', 'Intel', 'Intel Arc A750', 'Arc A750', 2022, 8, 'GDDR6', 0.512, 225, 249, 17.2, 'Alchemist'),
    G('arca770', 'amdintel', 'Intel', 'Intel Arc A770 16GB', 'Arc A770', 2022, 16, 'GDDR6', 0.56, 225, 349, 19.6, 'Alchemist'),
    G('arcproa60', 'amdintel', 'Intel', 'Intel Arc Pro A60', 'Arc Pro A60', 2023, 12, 'GDDR6', 0.384, 130, 199, 6.6, 'workstation'),
    G('arcb570', 'amdintel', 'Intel', 'Intel Arc B570', 'Arc B570', 2025, 10, 'GDDR6', 0.38, 150, 219, 11.6, 'Battlemage'),
    G('arcprob60', 'amdintel', 'Intel', 'Intel Arc Pro B60 24GB', 'Arc Pro B60', 2025, 24, 'GDDR6', 0.456, 200, 599, 15.5, 'Battlemage workstation, est.'),
    G('arcprob50', 'amdintel', 'Intel', 'Intel Arc Pro B50 16GB', 'Arc Pro B50', 2025, 16, 'GDDR6', 0.224, 70, 299, 8.9, 'Battlemage workstation'),
    G('flex170', 'amdintel', 'Intel', 'Intel Data Center GPU Flex 170', 'Flex 170', 2022, 16, 'GDDR6', 0.512, 150, 1499, 19.6, 'Xe-HPG'),
    G('max1100', 'amdintel', 'Intel', 'Intel Data Center GPU Max 1100', 'Max 1100', 2023, 48, 'HBM2e', 1.228, 300, 2999, 29.6, 'Ponte Vecchio'),
    G('max1550', 'amdintel', 'Intel', 'Intel Data Center GPU Max 1550', 'Max 1550', 2023, 128, 'HBM2e', 3.276, 600, 11999, 59, 'Ponte Vecchio, 2 stacks'),
    G('gaudi2', 'amdintel', 'Intel', 'Intel Gaudi 2', 'Gaudi 2', 2022, 96, 'HBM2e', 2.45, 600, 11999, 432, 'BF16'),
    G('habanagoya', 'amdintel', 'Intel', 'Habana Goya HL-1000', 'Habana Goya', 2019, 16, 'HBM2', 0.77, 200, 2499, 100, 'inference'),
    G('habanagaudi1', 'amdintel', 'Intel', 'Habana Gaudi HL-2000', 'Habana Gaudi', 2019, 32, 'HBM2', 1.0, 350, 2999, 130, 'training, first gen'),
]
GPU_CATALOG += [
    G('tpuv1', 'aichips', 'Google', 'Google TPU v1', 'TPU v1', 2015, 8, 'DDR3', 0.034, 75, 999, 92, 'INT8, PCIe card'),
    G('tpuv2', 'aichips', 'Google', 'Google TPU v2', 'TPU v2', 2017, 8, 'HBM', 0.6, 90, 4999, 45, 'cloud only, BF16'),
    G('tpuv3', 'aichips', 'Google', 'Google TPU v3', 'TPU v3', 2018, 32, 'HBM', 0.9, 123, 7999, 123, 'liquid cooled'),
    G('tpuv4', 'aichips', 'Google', 'Google TPU v4', 'TPU v4', 2021, 32, 'HBM2', 1.2, 275, 5999, 275, 'optical interconnect'),
    G('tpuv5e', 'aichips', 'Google', 'Google TPU v5e', 'TPU v5e', 2023, 16, 'HBM2e', 0.819, 200, 3499, 197, 'cost efficient'),
    G('tpuv5p', 'aichips', 'Google', 'Google TPU v5p', 'TPU v5p', 2023, 95, 'HBM2e', 2.765, 600, 11999, 459, 'training pod'),
    G('tpuv6e', 'aichips', 'Google', 'Google TPU v6e Trillium', 'TPU v6e Trillium', 2024, 32, 'HBM', 1.64, 400, 7999, 918, 'efficiency'),
    G('coral', 'aichips', 'Google', 'Google Coral Edge TPU', 'Coral Edge TPU', 2019, 0.008, 'SRAM', 0.004, 2, 25, 4, 'USB stick, INT8'),
    G('inf1', 'aichips', 'AWS', 'AWS Inferentia', 'Inferentia', 2019, 8, 'DDR4', 0.02, 75, 999, 64, 'first gen inference, INT8'),
    G('trn1', 'aichips', 'AWS', 'AWS Trainium', 'Trainium', 2022, 32, 'HBM2', 0.82, 190, 5999, 190, 'training'),
    G('trn2', 'aichips', 'AWS', 'AWS Trainium2', 'Trainium2', 2024, 96, 'HBM3', 2.9, 600, 14999, 1300, 'cloud only, BF16'),
    G('wse1', 'aichips', 'Cerebras', 'Cerebras WSE-1', 'WSE-1', 2019, 16, 'SRAM', 9000, 15000, 1999999, 100000, 'wafer-scale, 400k cores'),
    G('wse2', 'aichips', 'Cerebras', 'Cerebras WSE-2', 'WSE-2', 2021, 40, 'SRAM', 20000, 23000, 2499999, 150000, 'wafer-scale, 850k cores'),
    G('sn10', 'aichips', 'SambaNova', 'SambaNova SN10 RDU', 'SN10', 2021, 32, 'HBM2', 0.6, 300, 7999, 320, 'RDU'),
    G('sn20', 'aichips', 'SambaNova', 'SambaNova SN20 RDU', 'SN20', 2022, 32, 'HBM2e', 0.8, 400, 9999, 400, 'RDU'),
    G('sn30', 'aichips', 'SambaNova', 'SambaNova SN30 RDU', 'SN30', 2023, 64, 'HBM2e', 1.2, 500, 11999, 480, 'RDU, 520 MB SRAM'),
    G('gipu1', 'aichips', 'Graphcore', 'Graphcore Colossus MK1 IPU', 'Colossus MK1', 2018, 16, 'DDR4', 0.3, 120, 2499, 121, 'IPU, bulk sync'),
    G('gipu2', 'aichips', 'Graphcore', 'Graphcore Colossus MK2 IPU', 'Colossus MK2', 2022, 0.9, 'SRAM', 45, 300, 1499, 125, '887 MB on-chip SRAM, est.'),
    G('bow2000', 'aichips', 'Graphcore', 'Graphcore Bow-2000', 'Bow-2000', 2022, 1.8, 'SRAM', 90, 600, 4999, 250, '4x MK2, 1.8 GB SRAM'),
    G('grayskull75', 'aichips', 'Tenstorrent', 'Tenstorrent Grayskull e75', 'Grayskull e75', 2023, 8, 'GDDR6', 0.192, 75, 499, 25, 'RISC-V, Tensix'),
    G('grayskull150', 'aichips', 'Tenstorrent', 'Tenstorrent Grayskull e150', 'Grayskull e150', 2023, 8, 'GDDR6', 0.192, 150, 799, 50, 'RISC-V, Tensix'),
    G('wormhole150', 'aichips', 'Tenstorrent', 'Tenstorrent Wormhole n150', 'Wormhole n150', 2024, 12, 'GDDR6', 0.288, 160, 999, 80, 'Ethernet scale-out'),
    G('wormhole300', 'aichips', 'Tenstorrent', 'Tenstorrent Wormhole n300', 'Wormhole n300', 2024, 24, 'GDDR6', 0.576, 300, 1999, 160, 'dual Tensix die'),
    G('maia100', 'aichips', 'Microsoft', 'Microsoft Maia 100', 'Maia 100', 2023, 64, 'HBM2e', 1.6, 700, 9999, 800, 'Azure, liquid cooled'),
    G('maia200', 'aichips', 'Microsoft', 'Microsoft Maia 200', 'Maia 200', 2025, 216, 'HBM3e', 7.0, 1000, 24999, 3500, 'Azure, est.'),
]
GPU_CATALOG += [
    G('ascend310', 'aichips', 'Huawei', 'Huawei Ascend 310', 'Ascend 310', 2018, 8, 'LPDDR4', 0.06, 8, 299, 8, 'edge inference, INT8'),
    G('ascend310p', 'aichips', 'Huawei', 'Huawei Ascend 310P', 'Ascend 310P', 2021, 16, 'LPDDR4X', 0.2, 60, 799, 70, 'edge and inference'),
    G('ascend910a', 'aichips', 'Huawei', 'Huawei Ascend 910A', 'Ascend 910A', 2019, 32, 'HBM2', 1.2, 310, 3999, 256, 'Da Vinci, FP16'),
    G('ascend910b', 'aichips', 'Huawei', 'Huawei Ascend 910B', 'Ascend 910B', 2023, 64, 'HBM2e', 1.6, 400, 11999, 400, 'main China training card'),
    G('ascend910c', 'aichips', 'Huawei', 'Huawei Ascend 910C', 'Ascend 910C', 2025, 128, 'HBM', 3.2, 700, 24999, 800, 'dual die, FP16'),
    G('ascend950pr', 'aichips', 'Huawei', 'Huawei Ascend 950PR', 'Ascend 950PR', 2026, 112, 'HiBL 1.0', 1.4, 600, 14999, 1000, 'own HBM, FP4, inference'),
    G('ascend950dt', 'aichips', 'Huawei', 'Huawei Ascend 950DT', 'Ascend 950DT', 2026, 144, 'HBM', 4.0, 1000, 19999, 547, 'own HBM, training'),
    G('ppu810e', 'aichips', 'Alibaba', 'Alibaba T-Head PPU 810E', 'PPU 810E', 2024, 96, 'HBM2e', 2.765, 400, 7999, 400, 'Zhenwu PPU, FP16'),
    G('ppum890', 'aichips', 'Alibaba', 'Alibaba T-Head PPU M890', 'PPU M890', 2026, 144, 'HBM', 2.0, 700, 19999, 1200, 'Zhenwu PPU, est.'),
    G('ppuv900', 'aichips', 'Alibaba', 'Alibaba T-Head PPU V900', 'PPU V900', 2026, 216, 'HBM', 4.0, 1000, 29999, 3600, 'announced, shipping 2027, est.'),
    G('kunlun1', 'aichips', 'Baidu', 'Baidu Kunlun 1', 'Kunlun 1', 2020, 16, 'HBM', 0.512, 150, 2999, 256, 'INT8'),
    G('kunlun2', 'aichips', 'Baidu', 'Baidu Kunlun 2', 'Kunlun 2', 2021, 32, 'HBM', 0.8, 200, 4999, 256, 'INT8'),
    G('kunlunp800', 'aichips', 'Baidu', 'Baidu Kunlun P800', 'Kunlun P800', 2025, 96, 'HBM', 2.4, 400, 9999, 345, 'XPU, FP16'),
    G('mlu270', 'aichips', 'Cambricon', 'Cambricon MLU270', 'MLU270', 2019, 16, 'HBM', 0.3, 150, 1999, 128, 'INT8'),
    G('mlu370', 'aichips', 'Cambricon', 'Cambricon MLU370-X8', 'MLU370-X8', 2022, 24, 'LPDDR5', 0.6, 250, 4999, 256, 'dual die, training'),
    G('mlu590', 'aichips', 'Cambricon', 'Cambricon Siyuan 590', 'SiYuan 590', 2024, 96, 'HBM2e', 2.0, 450, 14999, 314, 'MLU590, FP16'),
    G('mlu690', 'aichips', 'Cambricon', 'Cambricon Siyuan 690 (est.)', 'SiYuan 690', 2026, 144, 'HBM3e', 3.2, 700, 24999, 1000, 'next gen, est.'),
    G('br100', 'aichips', 'Biren', 'Biren BR100', 'BR100', 2022, 64, 'HBM2e', 1.6, 550, 14999, 1024, 'chiplet, FP16'),
    G('br104', 'aichips', 'Biren', 'Biren BR104', 'BR104', 2023, 32, 'HBM2e', 0.819, 350, 7999, 512, 'cut-down BR100'),
    G('bili106m', 'aichips', 'Biren', 'Biren Bili 106M', 'Bili 106M', 2024, 32, 'HBM2e', 0.819, 400, 11999, 512, 'OAM module'),
    G('br166', 'aichips', 'Biren', 'Biren BR166 (est.)', 'BR166', 2026, 144, 'HBM3e', 3.6, 800, 24999, 2000, 'next gen chiplet, est.'),
    G('mxc500', 'aichips', 'MetaX', 'MetaX MXC500', 'MXC500', 2024, 64, 'HBM2e', 1.6, 350, 8999, 400, 'GPGPU, CUDA-like'),
    G('mxc600', 'aichips', 'MetaX', 'MetaX C600', 'C600', 2025, 144, 'HBM3e', 3.6, 1000, 19999, 500, 'FP16 dense 500, FP8 1000'),
    G('tg100', 'aichips', 'Iluvatar', 'Iluvatar CoreX Tiangai 100', 'Tiangai 100', 2021, 32, 'HBM2', 0.6, 250, 4999, 147, 'training'),
    G('zk100', 'aichips', 'Iluvatar', 'Iluvatar CoreX Zhikai 100', 'Zhikai 100', 2022, 32, 'HBM2e', 0.6, 150, 2999, 147, 'inference'),
    G('mtts4000', 'aichips', 'Moore Threads', 'Moore Threads MTT S4000', 'MTT S4000', 2024, 48, 'GDDR6', 0.768, 450, 5999, 100, 'MUSA, FP16 100'),
    G('mtts5000', 'aichips', 'Moore Threads', 'Moore Threads MTT S5000', 'MTT S5000', 2025, 80, 'HBM', 1.6, 550, 19999, 1000, 'KUAE clusters, FP8 1000'),
    G('t20', 'aichips', 'Enflame', 'Enflame YunSui T20', 'YunSui T20', 2022, 32, 'HBM2e', 0.6, 300, 4999, 256, 'training'),
    G('t30', 'aichips', 'Enflame', 'Enflame YunSui T30', 'YunSui T30', 2023, 48, 'HBM2e', 0.8, 350, 7999, 512, 'training'),
    G('warboy', 'aichips', 'FuriosaAI', 'FuriosaAI Warboy', 'Warboy', 2021, 32, 'HBM2', 0.8, 180, 2999, 64, 'inference'),
    G('rngd', 'aichips', 'FuriosaAI', 'FuriosaAI RNGD', 'RNGD', 2024, 48, 'HBM3', 1.5, 300, 4999, 512, 'LLM inference'),
    G('atom', 'aichips', 'Rebellions', 'Rebellions ATOM', 'ATOM', 2022, 16, 'LPDDR5', 0.1, 60, 1499, 30, 'inference'),
    G('rebel', 'aichips', 'Rebellions', 'Rebellions REBEL', 'REBEL', 2024, 128, 'HBM3e', 3.2, 500, 11999, 1000, 'LLM inference'),
    G('corsair', 'aichips', 'd-Matrix', 'd-Matrix Corsair', 'Corsair', 2024, 8, 'LPDDR5', 0.1, 75, 1499, 100, 'SRAM-based, digital in-memory'),
    G('speedai240', 'aichips', 'Untether AI', 'Untether AI speedAI 240', 'speedAI 240', 2023, 32, 'LPDDR5', 0.4, 100, 2999, 240, 'at-memory compute'),
    G('envise', 'aichips', 'Lightmatter', 'Lightmatter Envise', 'Envise', 2021, 64, 'HBM2e', 1.0, 300, 11999, 300, 'photonic interconnect'),
    G('sohu', 'aichips', 'Etched', 'Etched Sohu', 'Sohu', 2026, 144, 'HBM3e', 3.2, 1000, 19999, 2000, 'transformer-only ASIC, est.'),
    G('d1', 'aichips', 'Tesla', 'Tesla Dojo D1', 'Dojo D1', 2021, 0.36, 'SRAM', 10, 500, 2999, 362, 'training tile, 362 MB SRAM'),
    G('d2', 'aichips', 'Tesla', 'Tesla Dojo D2 (est.)', 'Dojo D2', 2026, 1, 'SRAM', 30, 800, 5999, 1000, 'next gen, est.'),
    G('northpole', 'aichips', 'IBM', 'IBM NorthPole', 'NorthPole', 2023, 0.25, 'SRAM', 0.2, 100, 2999, 800, 'brain-inspired, INT8'),
    G('cloudai100', 'aichips', 'Qualcomm', 'Qualcomm Cloud AI 100', 'Cloud AI 100', 2020, 16, 'LPDDR4X', 0.13, 75, 999, 400, 'INT8'),
    G('cloudai100u', 'aichips', 'Qualcomm', 'Qualcomm Cloud AI 100 Ultra', 'Cloud AI 100 Ultra', 2023, 64, 'LPDDR4X', 0.13, 75, 2999, 870, 'INT8'),
    G('hailo8', 'aichips', 'Hailo', 'Hailo-8', 'Hailo-8', 2021, 0.008, 'SRAM', 0.01, 2.5, 200, 26, 'edge, no DRAM'),
    G('hailo8l', 'aichips', 'Hailo', 'Hailo-8L', 'Hailo-8L', 2023, 0.004, 'SRAM', 0.005, 2, 100, 13, 'edge'),
    G('hailo15h', 'aichips', 'Hailo', 'Hailo-15H', 'Hailo-15H', 2023, 0.008, 'SRAM', 0.01, 5, 150, 15, 'edge vision SoC'),
    G('hailo10h', 'aichips', 'Hailo', 'Hailo-10H', 'Hailo-10H', 2025, 0.016, 'SRAM', 0.02, 5, 150, 40, 'edge LLM'),
    G('hanguang800', 'aichips', 'Alibaba', 'Alibaba Hanguang 800', 'Hanguang 800', 2019, 16, 'HBM2', 0.5, 200, 2999, 785, 'INT8 NPU'),
    G('hygonbw1000', 'aichips', 'Hygon', 'Hygon BW1000 DCU', 'BW1000', 2025, 64, 'HBM2e', 1.6, 300, 4999, 480, 'GPGPU, FP16'),
    G('hygonk100', 'aichips', 'Hygon', 'Hygon DCU K100', 'DCU K100', 2025, 64, 'HBM2e', 0.896, 350, 5999, 192, 'ShenSuan 3'),
]
GPU_CATALOG += [
    G('voodoo1', 'noname', '3dfx', '3dfx Voodoo Graphics', 'Voodoo 1', 1996, 0.004, 'EDO', 0.0004, 5, 299, 0.00005, 'first 3D accelerator'),
    G('voodoo2', 'noname', '3dfx', '3dfx Voodoo2', 'Voodoo 2', 1998, 0.012, 'EDO', 0.0008, 6, 299, 0.0001, 'SLI pioneer'),
    G('voodoo3', 'noname', '3dfx', '3dfx Voodoo3 3000', 'Voodoo 3', 1999, 0.016, 'SDR', 0.0029, 15, 179, 0.00037, '2D and 3D'),
    G('voodoo4', 'noname', '3dfx', '3dfx Voodoo4 4500', 'Voodoo 4', 2000, 0.032, 'SDR', 0.0027, 15, 149, 0.0007, 'last 3dfx cards'),
    G('voodoo5', 'noname', '3dfx', '3dfx Voodoo5 5500', 'Voodoo 5', 2000, 0.064, 'SDR', 0.0053, 30, 299, 0.0014, 'dual VSA-100'),
    G('g400', 'noname', 'Matrox', 'Matrox Millennium G400 MAX', 'Matrox G400', 1999, 0.032, 'SDR', 0.0027, 10, 249, 0.0004, 'great 2D'),
    G('parhelia', 'noname', 'Matrox', 'Matrox Parhelia 512', 'Parhelia 512', 2002, 0.128, 'DDR', 0.02, 25, 399, 0.0013, 'triple display'),
    G('savage3d', 'noname', 'S3', 'S3 Savage 3D', 'Savage 3D', 1998, 0.008, 'SDR', 0.001, 5, 99, 0.0001, 'S3 Graphics'),
    G('savage2000', 'noname', 'S3', 'S3 Savage 2000', 'Savage 2000', 1999, 0.064, 'DDR', 0.004, 15, 199, 0.0005, 'Diamond Viper II'),
    G('rage128', 'noname', 'ATI', 'ATI Rage 128 Pro', 'Rage 128 Pro', 1999, 0.032, 'SDR', 0.0029, 10, 199, 0.0004, 'pre Radeon'),
    G('ragefury', 'noname', 'ATI', 'ATI Rage Fury MAXX', 'Rage Fury MAXX', 1999, 0.064, 'SDR', 0.0058, 20, 299, 0.0008, 'dual chip'),
    G('blade3d', 'noname', 'Trident', 'Trident Blade 3D', 'Blade 3D', 1999, 0.008, 'SDR', 0.0008, 5, 49, 0.00007, 'budget OEM'),
    G('tnt2', 'noname', 'NVIDIA', 'NVIDIA Riva TNT2 Ultra', 'Riva TNT2', 1999, 0.032, 'SDR', 0.0029, 12, 199, 0.0004, 'pre GeForce'),
    G('verite2100', 'noname', 'Rendition', 'Rendition Verite V2100', 'Verite V2100', 1997, 0.004, 'EDO', 0.0005, 6, 149, 0.00005, 'Quake chip'),
    G('kyro2', 'noname', 'PowerVR', 'PowerVR Kyro II', 'Kyro II', 2001, 0.064, 'SDR', 0.0029, 12, 129, 0.0004, 'tile based'),
    G('volari', 'noname', 'XGI', 'XGI Volari V8 Duo', 'Volari V8 Duo', 2003, 0.256, 'DDR', 0.0128, 30, 199, 0.001, 'dual GPU, rare'),
    G('sis315', 'noname', 'SiS', 'SiS 315', 'SiS 315', 2001, 0.064, 'SDR', 0.0027, 10, 79, 0.0003, 'cheap OEM'),
    G('mtts80', 'noname', 'Moore Threads', 'Moore Threads MTT S80', 'MTT S80', 2022, 16, 'GDDR6', 0.448, 150, 299, 14.4, 'first China gaming GPU'),
    G('mtts3000', 'noname', 'Moore Threads', 'Moore Threads MTT S3000', 'MTT S3000', 2023, 32, 'GDDR6', 0.448, 250, 799, 18, 'cloud desktop'),
    G('lisuan7g106', 'noname', 'Lisuan', 'Lisuan 7G106', 'Lisuan 7G106', 2025, 12, 'GDDR6', 0.408, 225, 349, 24, 'TrueGPU, FP32'),
    G('jm9', 'noname', 'Jingjia Micro', 'Jingjia Micro JM9 series', 'JM9', 2021, 8, 'GDDR5', 0.128, 120, 299, 2.5, 'china embedded GPU'),
    G('glenflygt10c0', 'noname', 'Glenfly', 'Glenfly Arise GT10C0', 'Glenfly GT10C0', 2022, 4, 'GDDR5', 0.064, 50, 119, 1.2, 'office card'),
    G('fantasy1', 'noname', 'Innosilicon', 'Innosilicon Fantasy 1', 'Fantasy 1', 2022, 16, 'GDDR6', 0.448, 200, 499, 24, 'cloud gaming, est.'),
    G('nn1050ti', 'noname', 'No-name', 'No-name GTX 1050 Ti 4GB', 'No-name GTX 1050 Ti', 2021, 4, 'GDDR5', 0.112, 75, 65, 2.0, 'AliExpress refurb'),
    G('nn1060', 'noname', 'No-name', 'No-name GTX 1060 6GB', 'No-name GTX 1060', 2021, 6, 'GDDR5', 0.192, 120, 95, 3.85, 'refurb, no box'),
    G('nn1660s', 'noname', 'No-name', 'No-name GTX 1660 Super 6GB', 'No-name GTX 1660S', 2022, 6, 'GDDR6', 0.336, 125, 130, 5.03, 'refurb'),
    G('nn2060', 'noname', 'No-name', 'No-name RTX 2060 6GB', 'No-name RTX 2060', 2022, 6, 'GDDR6', 0.336, 160, 180, 6.45, 'refurb'),
    G('nn3060', 'noname', 'No-name', 'No-name RTX 3060 12GB', 'No-name RTX 3060', 2023, 12, 'GDDR6', 0.36, 170, 220, 12.7, 'reballed die'),
    G('nn3070', 'noname', 'No-name', 'No-name RTX 3070 8GB', 'No-name RTX 3070', 2023, 8, 'GDDR6', 0.448, 220, 210, 20.3, 'mining pull'),
    G('nn3080', 'noname', 'No-name', 'No-name RTX 3080 10GB', 'No-name RTX 3080', 2024, 10, 'GDDR6X', 0.76, 320, 330, 29.8, 'refurb'),
    G('nn4090', 'noname', 'No-name', 'No-name RTX 4090 24GB', 'No-name RTX 4090', 2024, 24, 'GDDR6X', 1.008, 450, 1399, 82.6, 'China refurb'),
    G('nn5090d', 'noname', 'No-name', 'No-name RTX 5090D 32GB', 'No-name RTX 5090D', 2025, 32, 'GDDR7', 1.79, 575, 1599, 88, 'China market'),
    G('nnrx580', 'noname', 'No-name', 'No-name RX 580 2048SP 8GB', 'No-name RX 580', 2020, 8, 'GDDR5', 0.256, 185, 70, 5.1, 'China market'),
    G('nnrx590', 'noname', 'No-name', 'No-name RX 590 GME 8GB', 'No-name RX 590 GME', 2020, 8, 'GDDR5', 0.256, 225, 85, 7.1, 'mining chip reuse'),
    G('nnrx6600m', 'noname', 'No-name', 'No-name RX 6600M 8GB desktop card', 'No-name RX 6600M', 2022, 8, 'GDDR6', 0.224, 100, 90, 8.93, 'laptop GPU on a card'),
    G('nngt730', 'noname', 'No-name', 'No-name GT 730 4GB DDR3', 'No-name GT 730', 2015, 4, 'DDR3', 0.0107, 25, 25, 0.4, 'display adapter'),
    G('nnr7240', 'noname', 'No-name', 'No-name R7 240 4GB DDR3', 'No-name R7 240', 2015, 4, 'DDR3', 0.0288, 30, 22, 0.6, 'AliExpress special'),
    G('p106', 'noname', 'NVIDIA', 'NVIDIA P106-100 6GB', 'P106-100', 2017, 6, 'GDDR5', 0.192, 120, 35, 4.4, 'mining card, no video out'),
    G('p104', 'noname', 'NVIDIA', 'NVIDIA P104-100 8GB', 'P104-100', 2017, 8, 'GDDR5', 0.32, 180, 45, 6.6, 'mining card'),
    G('cmp30hx', 'noname', 'NVIDIA', 'NVIDIA CMP 30HX 6GB', 'CMP 30HX', 2021, 6, 'GDDR6', 0.336, 125, 90, 5.0, 'mining only'),
    G('cmp50hx', 'noname', 'NVIDIA', 'NVIDIA CMP 50HX 10GB', 'CMP 50HX', 2021, 10, 'GDDR6', 0.448, 250, 150, 11.0, 'mining only'),
    G('cmp70hx', 'noname', 'NVIDIA', 'NVIDIA CMP 70HX 12GB', 'CMP 70HX', 2021, 12, 'GDDR6', 0.448, 250, 220, 15.0, 'mining only'),
    G('cmp90hx', 'noname', 'NVIDIA', 'NVIDIA CMP 90HX 10GB', 'CMP 90HX', 2021, 10, 'GDDR6X', 0.76, 320, 300, 25.0, 'mining only'),
    G('cmp170hx', 'noname', 'NVIDIA', 'NVIDIA CMP 170HX 8GB', 'CMP 170HX', 2021, 8, 'HBM2e', 1.4, 250, 499, 12.0, 'mining only, HBM'),
    G('cmp220hx', 'noname', 'NVIDIA', 'NVIDIA CMP 220HX 16GB', 'CMP 220HX', 2022, 16, 'GDDR6', 0.672, 350, 599, 64.0, 'rare mining card, est.'),
    G('bc250', 'noname', 'AMD', 'AMD BC-250 mining APU card', 'BC-250', 2021, 16, 'GDDR6', 0.576, 220, 119, 12.3, '6 Zen 2 cores, shared memory'),
    G('nnh100', 'noname', 'No-name', 'No-name H100 80GB PCIe (reflowed)', 'No-name H100', 2024, 80, 'HBM3', 2.0, 350, 7999, 756, 'no warranty'),
    G('nnv100', 'noname', 'No-name', 'No-name V100 16GB (refurb)', 'No-name V100', 2022, 16, 'HBM2', 0.9, 250, 1199, 112, 'server pull'),
    G('nnp40', 'noname', 'No-name', 'No-name Tesla P40 24GB (pull)', 'No-name P40', 2021, 24, 'GDDR5', 0.346, 250, 249, 12, 'server pull'),
    G('nna100', 'noname', 'No-name', 'No-name A100 40GB (refurb)', 'No-name A100', 2023, 40, 'HBM2', 1.555, 400, 2999, 312, 'refurb'),
    G('nn4090mod', 'noname', 'No-name', 'No-name RTX 4090 48GB blower mod', 'RTX 4090 48GB mod', 2024, 48, 'GDDR6X', 1.008, 500, 2199, 82.6, 'memory mod for AI'),
    G('nnrx58016', 'noname', 'No-name', 'No-name RX 580 16GB mod', 'RX 580 16GB mod', 2024, 16, 'GDDR5', 0.256, 250, 119, 6.17, 'VRAM doubled in a garage'),
    G('nn3090sticker', 'noname', 'No-name', 'No-name RTX 3090 8GB (sticker says 24GB)', 'No-name RTX 3090', 2023, 8, 'GDDR6', 0.448, 220, 149, 10, 'fake sticker, real 8 GB'),
    G('nnunknown', 'noname', 'No-name', 'Unknown Shenzhen GPU', 'Unknown Shenzhen GPU', 2021, 4, 'GDDR5', 0.1, 60, 40, 1.2, 'no drivers, no name'),
    G('nnaix', 'noname', 'No-name', 'No-name AI accelerator card 32GB', 'No-name AI card 32GB', 2024, 32, 'GDDR6', 0.512, 250, 599, 256, 'INT8, no CUDA'),
]
GPU_CATALOG += [
    K('nnddr4', 'noname', 'No-name', 'No-name DDR4 16GB 3200', 'No-name DDR4 16GB', 2022, '16 GB DDR4-3200 CL22, 288 pin', 22, tdp=3, kind='ram', vram=16, bw=0.0256, ram_type='DDR4'),
    K('nnddr5', 'noname', 'No-name', 'No-name DDR5 32GB 4800', 'No-name DDR5 32GB', 2023, '32 GB DDR5-4800, no heatsink', 45, tdp=4, kind='ram', vram=32, bw=0.0384, ram_type='DDR5'),
    K('nnddr3', 'noname', 'No-name', 'No-name DDR3 8GB 1600', 'No-name DDR3 8GB', 2016, '8 GB DDR3-1600, 240 pin', 8, tdp=2.5, kind='ram', vram=8, bw=0.0128, ram_type='DDR3'),
    K('nnx99', 'noname', 'No-name', 'No-name X99 dual board', 'No-name X99 dual', 2019, 'LGA2011-3, 2x CPU, 8x DDR4, 4x PCIe 3.0', 90, tdp=40, kind='board', socket='LGA2011-3', ram_type='DDR4', server=True, dual=True),
    K('nnb450', 'noname', 'No-name', 'No-name B450M board', 'No-name B450M', 2020, 'AM4, 2x DDR4, 1x PCIe 3.0 x16, 1x M.2', 45, tdp=30, kind='board', socket='AM4', ram_type='DDR4'),
    K('nnh61', 'noname', 'No-name', 'No-name H61 board', 'No-name H61', 2015, 'LGA1155, 2x DDR3, 1x PCIe 2.0 x16', 25, tdp=25, kind='board', socket='LGA1155', ram_type='DDR3'),
    K('nnmining', 'noname', 'No-name', 'No-name 12-GPU mining board', 'No-name mining board', 2021, 'LGA1151, 1x CPU, 1x DDR4, 12x PCIe x1 risers', 80, tdp=30, kind='board', socket='LGA1151', ram_type='DDR4', note='mining'),
    K('nnpsu2000', 'noname', 'No-name', 'No-name 2000W PSU', 'No-name 2000W PSU', 2022, 'ATX, label 2000 W, real 600 W, no 80+', 45, tdp=0, kind='psu', psu_w=600, note='label lies'),
    K('nnpsu1200', 'noname', 'No-name', 'No-name 1200W PSU', 'No-name 1200W PSU', 2022, 'ATX, real 900 W, 80+ Bronze sticker', 70, tdp=0, kind='psu', psu_w=900),
    K('nnnvme1tb', 'noname', 'No-name', 'No-name 1TB NVMe', 'No-name 1TB NVMe', 2023, '1 TB PCIe 3.0, no DRAM, 1800 MB/s', 40, tdp=6, kind='storage', storage_tb=1),
    K('nnsata4tb', 'noname', 'No-name', 'No-name 4TB SATA SSD', 'No-name 4TB SATA', 2023, '4 TB SATA, 550 MB/s, QLC', 120, tdp=5, kind='storage', storage_tb=4),
    K('nnfake16tb', 'noname', 'No-name', 'No-name 16TB SSD (fake)', 'No-name 16TB fake', 2024, '16 TB SATA, fake capacity, 98% bad blocks', 60, tdp=5, kind='storage', storage_tb=16, note='scam'),
    K('nnsram', 'noname', 'No-name', 'Unknown white-label GPU', 'White-label GPU', 2022, '4 GB GDDR6, no brand, no support', 60, tdp=75, kind='gpu', vram=4, bw=0.128, tf=2.5),
]
GPU_CATALOG += [
    K('i4004', 'cpus', 'Intel', 'Intel 4004', 'Intel 4004', 1971, 'DIP-16, 4-bit, 740 kHz, 2300 transistors', 60, tdp=0.1, kind='cpu', tf=0.00006, socket='DIP-16'),
    K('i8008', 'cpus', 'Intel', 'Intel 8008', 'Intel 8008', 1972, 'DIP-18, 8-bit, 800 kHz, 3500 transistors', 120, tdp=0.2, kind='cpu', tf=0.00008, socket='DIP-18'),
    K('i8086', 'cpus', 'Intel', 'Intel 8086', 'Intel 8086', 1978, 'DIP-40, 16-bit, 5-10 MHz, 29k transistors', 360, tdp=2, kind='cpu', tf=0.0003, socket='DIP-40'),
    K('i8088', 'cpus', 'Intel', 'Intel 8088', 'Intel 8088', 1979, 'DIP-40, 8-bit bus, 4.77-8 MHz', 200, tdp=1.5, kind='cpu', tf=0.0002, socket='DIP-40'),
    K('i80286', 'cpus', 'Intel', 'Intel 80286', 'Intel 80286', 1982, 'PGA-68, 16-bit, 6-12 MHz, 134k transistors', 400, tdp=3, kind='cpu', tf=0.0006, socket='PGA-68'),
    K('i386dx', 'cpus', 'Intel', 'Intel 386DX', 'Intel 386DX', 1985, 'PGA-132, 32-bit, 16-33 MHz, 275k transistors', 500, tdp=4, kind='cpu', tf=0.002, socket='PGA-132'),
    K('i486dx', 'cpus', 'Intel', 'Intel 486DX', 'Intel 486DX', 1989, 'PGA-168, 25-50 MHz, 1.2M transistors', 600, tdp=5, kind='cpu', tf=0.005, socket='PGA-168'),
    K('pentium60', 'cpus', 'Intel', 'Intel Pentium 60', 'Pentium 60', 1993, 'Socket 4, 60-66 MHz, 3.1M transistors', 700, tdp=15, kind='cpu', tf=0.01, socket='Socket 4'),
    K('pentiummmx', 'cpus', 'Intel', 'Intel Pentium MMX 233', 'Pentium MMX', 1997, 'Socket 7, 166-233 MHz, MMX', 300, tdp=17, kind='cpu', tf=0.02, socket='Socket 7'),
    K('pentiumpro', 'cpus', 'Intel', 'Intel Pentium Pro', 'Pentium Pro', 1995, 'Socket 8, 150-200 MHz, 256 KB L2', 900, tdp=35, kind='cpu', tf=0.05, socket='Socket 8'),
    K('pentium2', 'cpus', 'Intel', 'Intel Pentium II', 'Pentium II', 1997, 'Slot 1, 233-450 MHz, 512 KB L2', 500, tdp=40, kind='cpu', tf=0.1, socket='Slot 1'),
    K('pentium3', 'cpus', 'Intel', 'Intel Pentium III', 'Pentium III', 1999, 'Socket 370, 500-1000 MHz, 256 KB L2', 250, tdp=35, kind='cpu', tf=0.3, socket='Socket 370'),
    K('pentium4', 'cpus', 'Intel', 'Intel Pentium 4', 'Pentium 4', 2002, 'Socket 478, 1C/2T, 2.4-3.4 GHz, 512 KB', 200, tdp=82, kind='cpu', tf=0.5, socket='Socket 478'),
    K('pentiumd', 'cpus', 'Intel', 'Intel Pentium D 840', 'Pentium D', 2005, 'LGA775, 2C/2T, 3.2 GHz, 2x 1 MB L2', 500, tdp=130, kind='cpu', tf=0.6, socket='LGA775'),
    K('e6600', 'cpus', 'Intel', 'Intel Core 2 Duo E6600', 'Core 2 Duo E6600', 2006, 'LGA775, 2C/2T, 2.4 GHz, 4 MB', 300, tdp=65, kind='cpu', tf=0.6, socket='LGA775'),
    K('q6600', 'cpus', 'Intel', 'Intel Core 2 Quad Q6600', 'Core 2 Quad Q6600', 2007, 'LGA775, 4C/4T, 2.4 GHz, 8 MB', 400, tdp=105, kind='cpu', tf=1.2, socket='LGA775'),
    K('qx9770', 'cpus', 'Intel', 'Intel Core 2 Extreme QX9770', 'Core 2 Extreme QX9770', 2008, 'LGA775, 4C/4T, 3.2 GHz, 12 MB', 1400, tdp=136, kind='cpu', tf=1.6, socket='LGA775'),
    K('i7_920', 'cpus', 'Intel', 'Intel Core i7-920', 'Core i7-920', 2008, 'LGA1366, 4C/8T, 2.67 GHz, 8 MB', 284, tdp=130, kind='cpu', tf=1.4, socket='LGA1366'),
    K('i7_2600k', 'cpus', 'Intel', 'Intel Core i7-2600K', 'Core i7-2600K', 2011, 'LGA1155, 4C/8T, 3.4-3.8 GHz, 8 MB', 317, tdp=95, kind='cpu', tf=1.4, socket='LGA1155'),
    K('i7_3770k', 'cpus', 'Intel', 'Intel Core i7-3770K', 'Core i7-3770K', 2012, 'LGA1155, 4C/8T, 3.5-3.9 GHz, 8 MB', 342, tdp=77, kind='cpu', tf=1.5, socket='LGA1155'),
    K('i7_4770k', 'cpus', 'Intel', 'Intel Core i7-4770K', 'Core i7-4770K', 2013, 'LGA1150, 4C/8T, 3.5-3.9 GHz, 8 MB', 339, tdp=84, kind='cpu', tf=1.6, socket='LGA1150'),
    K('i7_4790k', 'cpus', 'Intel', 'Intel Core i7-4790K', 'Core i7-4790K', 2014, 'LGA1150, 4C/8T, 4.0-4.4 GHz, 8 MB', 339, tdp=88, kind='cpu', tf=1.7, socket='LGA1150'),
    K('i7_6700k', 'cpus', 'Intel', 'Intel Core i7-6700K', 'Core i7-6700K', 2015, 'LGA1151, 4C/8T, 4.0-4.2 GHz, 8 MB', 339, tdp=91, kind='cpu', tf=1.7, socket='LGA1151'),
    K('i7_7700k', 'cpus', 'Intel', 'Intel Core i7-7700K', 'Core i7-7700K', 2017, 'LGA1151, 4C/8T, 4.2-4.5 GHz, 8 MB', 339, tdp=91, kind='cpu', tf=1.8, socket='LGA1151'),
    K('i7_8700k', 'cpus', 'Intel', 'Intel Core i7-8700K', 'Core i7-8700K', 2017, 'LGA1151, 6C/12T, 3.7-4.7 GHz, 12 MB', 359, tdp=95, kind='cpu', tf=2.5, socket='LGA1151'),
    K('i9_9900k', 'cpus', 'Intel', 'Intel Core i9-9900K', 'Core i9-9900K', 2018, 'LGA1151, 8C/16T, 3.6-5.0 GHz, 16 MB', 488, tdp=95, kind='cpu', tf=3.0, socket='LGA1151'),
    K('i9_10900k', 'cpus', 'Intel', 'Intel Core i9-10900K', 'Core i9-10900K', 2020, 'LGA1200, 10C/20T, 3.7-5.3 GHz, 20 MB', 488, tdp=125, kind='cpu', tf=3.5, socket='LGA1200'),
    K('i9_11900k', 'cpus', 'Intel', 'Intel Core i9-11900K', 'Core i9-11900K', 2021, 'LGA1200, 8C/16T, 3.5-5.3 GHz, 16 MB', 539, tdp=125, kind='cpu', tf=3.2, socket='LGA1200'),
    K('i9_12900k', 'cpus', 'Intel', 'Intel Core i9-12900K', 'Core i9-12900K', 2021, 'LGA1700, 16C/24T, 3.2-5.2 GHz, 30 MB', 589, tdp=125, kind='cpu', tf=4.5, socket='LGA1700'),
    K('i9_13900k', 'cpus', 'Intel', 'Intel Core i9-13900K', 'Core i9-13900K', 2022, 'LGA1700, 24C/32T, 3.0-5.8 GHz, 36 MB', 589, tdp=125, kind='cpu', tf=6.0, socket='LGA1700'),
    K('i9_14900k', 'cpus', 'Intel', 'Intel Core i9-14900K', 'Core i9-14900K', 2023, 'LGA1700, 24C/32T, 3.2-6.0 GHz, 36 MB', 589, tdp=125, kind='cpu', tf=6.2, socket='LGA1700'),
    K('ultra9_285k', 'cpus', 'Intel', 'Intel Core Ultra 9 285K', 'Core Ultra 9 285K', 2024, 'LGA1851, 24C/24T, 3.7-5.7 GHz, 36 MB', 589, tdp=125, kind='cpu', tf=5.5, socket='LGA1851'),
    K('ultra7_265k', 'cpus', 'Intel', 'Intel Core Ultra 7 265K', 'Core Ultra 7 265K', 2024, 'LGA1851, 20C/20T, 3.9-5.5 GHz, 30 MB', 394, tdp=125, kind='cpu', tf=4.5, socket='LGA1851'),
    K('ultra5_250kp', 'cpus', 'Intel', 'Intel Core Ultra 5 250K Plus', 'Core Ultra 5 250K Plus', 2026, 'LGA1851, 18C/18T, 4.2-5.2 GHz, 125 W', 299, tdp=125, kind='cpu', tf=3.8, socket='LGA1851'),
    K('ultra9_275hx', 'cpus', 'Intel', 'Intel Core Ultra 9 275HX', 'Core Ultra 9 275HX', 2025, 'BGA, 24C/24T mobile, 5.4 GHz', 599, tdp=125, kind='cpu', tf=5.2, socket='BGA'),
    K('ultra9_290hxp', 'cpus', 'Intel', 'Intel Core Ultra 9 290HX Plus', 'Core Ultra 9 290HX Plus', 2026, 'BGA, 24C/24T mobile, 5.5 GHz', 649, tdp=125, kind='cpu', tf=5.4, socket='BGA'),
    K('xeon_e5_2699v3', 'cpus', 'Intel', 'Intel Xeon E5-2699 v3', 'Xeon E5-2699 v3', 2014, 'LGA2011-3, 18C/36T, 2.3 GHz, 45 MB', 4100, tdp=145, kind='cpu', tf=2.6, socket='LGA2011-3'),
    K('xeon_e5_2699v4', 'cpus', 'Intel', 'Intel Xeon E5-2699 v4', 'Xeon E5-2699 v4', 2016, 'LGA2011-3, 22C/44T, 2.2 GHz, 55 MB', 4400, tdp=145, kind='cpu', tf=3.2, socket='LGA2011-3'),
    K('xeon_e7_8890v4', 'cpus', 'Intel', 'Intel Xeon E7-8890 v4', 'Xeon E7-8890 v4', 2016, 'LGA2011, 24C/48T, 2.2 GHz, 60 MB', 7174, tdp=165, kind='cpu', tf=3.4, socket='LGA2011'),
    K('xeon_phi_7290', 'cpus', 'Intel', 'Intel Xeon Phi 7290', 'Xeon Phi 7290', 2016, 'LGA3647, 72C, 1.5 GHz, 16 GB MCDRAM', 6250, tdp=245, kind='cpu', tf=6.4, socket='LGA3647'),
    K('xeon_6258r', 'cpus', 'Intel', 'Intel Xeon Gold 6258R', 'Xeon Gold 6258R', 2020, 'LGA3647, 28C/56T, 2.7 GHz, 38.5 MB', 3950, tdp=205, kind='cpu', tf=4.2, socket='LGA3647'),
    K('xeon_8180', 'cpus', 'Intel', 'Intel Xeon Platinum 8180', 'Xeon Platinum 8180', 2017, 'LGA3647, 28C/56T, 2.5 GHz, 38.5 MB', 10009, tdp=205, kind='cpu', tf=4.0, socket='LGA3647'),
    K('xeon_8380', 'cpus', 'Intel', 'Intel Xeon Platinum 8380', 'Xeon Platinum 8380', 2021, 'LGA4189, 40C/80T, 2.3 GHz, 60 MB', 8099, tdp=270, kind='cpu', tf=5.0, socket='LGA4189'),
    K('xeon_8490h', 'cpus', 'Intel', 'Intel Xeon Platinum 8490H', 'Xeon Platinum 8490H', 2023, 'LGA4677, 60C/120T, 1.9 GHz, 112.5 MB', 11500, tdp=350, kind='cpu', tf=6.0, socket='LGA4677'),
    K('xeon_8592p', 'cpus', 'Intel', 'Intel Xeon Platinum 8592+', 'Xeon Platinum 8592+', 2023, 'LGA4677, 64C/128T, 2.0 GHz, 336 MB', 11680, tdp=350, kind='cpu', tf=6.5, socket='LGA4677'),
    K('xeon_6980p', 'cpus', 'Intel', 'Intel Xeon 6980P', 'Xeon 6980P', 2024, 'LGA7529, 128C/256T, 2.0 GHz, 504 MB', 12460, tdp=500, kind='cpu', tf=8.0, socket='LGA7529'),
    K('xeon_6787p', 'cpus', 'Intel', 'Intel Xeon 6787P', 'Xeon 6787P', 2025, 'LGA4710, 86C/172T, 2.0 GHz, 336 MB', 9500, tdp=350, kind='cpu', tf=7.0, socket='LGA4710'),
    K('xeon_6767p', 'cpus', 'Intel', 'Intel Xeon 6767P', 'Xeon 6767P', 2025, 'LGA4710, 64C/128T, 2.4 GHz, 336 MB', 7500, tdp=350, kind='cpu', tf=6.0, socket='LGA4710'),
    K('xeon_6740e', 'cpus', 'Intel', 'Intel Xeon 6740E', 'Xeon 6740E', 2024, 'LGA4710, 96C E-core, 2.4 GHz, 96 MB', 5000, tdp=250, kind='cpu', tf=4.0, socket='LGA4710'),
    K('xeon_6900e', 'cpus', 'Intel', 'Intel Xeon 6900E', 'Xeon 6900E', 2024, 'LGA7529, 144C E-core, 2.2 GHz, 108 MB', 8000, tdp=500, kind='cpu', tf=6.0, socket='LGA7529'),
    K('xeon_698x', 'cpus', 'Intel', 'Intel Xeon 698X', 'Xeon 698X', 2026, 'LGA4710, 96C/192T, 2.4 GHz, 480 MB', 14000, tdp=450, kind='cpu', tf=8.0, socket='LGA4710'),
    K('xeon_6990ep', 'cpus', 'Intel', 'Intel Xeon 6+ 6990E+', 'Xeon 6990E+', 2026, 'LGA7529, 288C E-core, 2.0 GHz, 288 MB', 12000, tdp=500, kind='cpu', tf=8.5, socket='LGA7529'),
    K('itanium_9760', 'cpus', 'Intel', 'Intel Itanium 9760', 'Itanium 9760', 2017, 'LGA1248, 8C/16T, 2.6 GHz, 32 MB', 3800, tdp=170, kind='cpu', tf=0.8, socket='LGA1248'),
    K('am386dx40', 'cpus', 'AMD', 'AMD Am386DX-40', 'Am386DX-40', 1991, 'PGA-132, 32-bit, 40 MHz', 200, tdp=4, kind='cpu', tf=0.003, socket='PGA-132'),
    K('am486dx4', 'cpus', 'AMD', 'AMD Am486DX4-120', 'Am486DX4-120', 1994, 'PGA-168, 120 MHz, 16 KB L1', 300, tdp=5, kind='cpu', tf=0.007, socket='PGA-168'),
    K('k6_2', 'cpus', 'AMD', 'AMD K6-2 550', 'K6-2 550', 1999, 'Socket 7, 1C, 550 MHz, 3DNow!', 150, tdp=30, kind='cpu', tf=0.05, socket='Socket 7'),
    K('k6_iii', 'cpus', 'AMD', 'AMD K6-III 450', 'K6-III 450', 1999, 'Socket 7, 1C, 450 MHz, 256 KB L2', 200, tdp=40, kind='cpu', tf=0.06, socket='Socket 7'),
    K('athlon_xp', 'cpus', 'AMD', 'AMD Athlon XP 3200+', 'Athlon XP 3200+', 2003, 'Socket A, 1C, 2.2 GHz, 512 KB', 450, tdp=60, kind='cpu', tf=0.1, socket='Socket A'),
    K('athlon64_x2', 'cpus', 'AMD', 'AMD Athlon 64 X2 3800+', 'Athlon 64 X2 3800+', 2005, 'Socket 939, 2C/2T, 2.0 GHz, 512 KB', 350, tdp=89, kind='cpu', tf=0.3, socket='Socket 939'),
    K('phenom_ii_x6', 'cpus', 'AMD', 'AMD Phenom II X6 1100T', 'Phenom II X6 1100T', 2010, 'AM3, 6C/6T, 3.3 GHz, 9 MB', 239, tdp=125, kind='cpu', tf=1.0, socket='AM3'),
    K('fx_8350', 'cpus', 'AMD', 'AMD FX-8350', 'FX-8350', 2012, 'AM3+, 8C/8T, 4.0-4.2 GHz, 8 MB', 199, tdp=125, kind='cpu', tf=1.4, socket='AM3+'),
    K('ryzen_1800x', 'cpus', 'AMD', 'AMD Ryzen 7 1800X', 'Ryzen 7 1800X', 2017, 'AM4, 8C/16T, 3.6-4.0 GHz, 20 MB', 499, tdp=95, kind='cpu', tf=1.5, socket='AM4'),
    K('ryzen_2700x', 'cpus', 'AMD', 'AMD Ryzen 7 2700X', 'Ryzen 7 2700X', 2018, 'AM4, 8C/16T, 3.7-4.3 GHz, 20 MB', 329, tdp=105, kind='cpu', tf=1.8, socket='AM4'),
    K('ryzen_3700x', 'cpus', 'AMD', 'AMD Ryzen 7 3700X', 'Ryzen 7 3700X', 2019, 'AM4, 8C/16T, 3.6-4.4 GHz, 36 MB', 329, tdp=65, kind='cpu', tf=2.3, socket='AM4'),
    K('ryzen_3950x', 'cpus', 'AMD', 'AMD Ryzen 9 3950X', 'Ryzen 9 3950X', 2019, 'AM4, 16C/32T, 3.5-4.7 GHz, 72 MB', 749, tdp=105, kind='cpu', tf=4.0, socket='AM4'),
    K('ryzen_5800x', 'cpus', 'AMD', 'AMD Ryzen 7 5800X', 'Ryzen 7 5800X', 2020, 'AM4, 8C/16T, 3.8-4.7 GHz, 36 MB', 449, tdp=105, kind='cpu', tf=2.6, socket='AM4'),
    K('ryzen_5800x3d', 'cpus', 'AMD', 'AMD Ryzen 7 5800X3D', 'Ryzen 7 5800X3D', 2022, 'AM4, 8C/16T, 3.4-4.5 GHz, 100 MB', 449, tdp=105, kind='cpu', tf=2.6, socket='AM4', note='3D V-Cache'),
    K('ryzen_5950x', 'cpus', 'AMD', 'AMD Ryzen 9 5950X', 'Ryzen 9 5950X', 2020, 'AM4, 16C/32T, 3.4-4.9 GHz, 72 MB', 799, tdp=105, kind='cpu', tf=4.2, socket='AM4'),
    K('ryzen_7600x', 'cpus', 'AMD', 'AMD Ryzen 5 7600X', 'Ryzen 5 7600X', 2022, 'AM5, 6C/12T, 4.7-5.3 GHz, 38 MB', 299, tdp=105, kind='cpu', tf=2.3, socket='AM5'),
    K('ryzen_7800x3d', 'cpus', 'AMD', 'AMD Ryzen 7 7800X3D', 'Ryzen 7 7800X3D', 2023, 'AM5, 8C/16T, 4.2-5.0 GHz, 104 MB', 449, tdp=120, kind='cpu', tf=2.8, socket='AM5', note='3D V-Cache'),
    K('ryzen_7950x', 'cpus', 'AMD', 'AMD Ryzen 9 7950X', 'Ryzen 9 7950X', 2022, 'AM5, 16C/32T, 4.5-5.7 GHz, 80 MB', 699, tdp=170, kind='cpu', tf=4.5, socket='AM5'),
    K('ryzen_7950x3d', 'cpus', 'AMD', 'AMD Ryzen 9 7950X3D', 'Ryzen 9 7950X3D', 2023, 'AM5, 16C/32T, 4.2-5.7 GHz, 144 MB', 699, tdp=120, kind='cpu', tf=4.5, socket='AM5', note='3D V-Cache'),
    K('ryzen_9600x', 'cpus', 'AMD', 'AMD Ryzen 5 9600X', 'Ryzen 5 9600X', 2024, 'AM5, 6C/12T, 3.9-5.4 GHz, 38 MB', 279, tdp=65, kind='cpu', tf=2.4, socket='AM5'),
    K('ryzen_9800x3d', 'cpus', 'AMD', 'AMD Ryzen 7 9800X3D', 'Ryzen 7 9800X3D', 2024, 'AM5, 8C/16T, 4.7-5.2 GHz, 104 MB', 479, tdp=120, kind='cpu', tf=3.0, socket='AM5', note='3D V-Cache'),
    K('ryzen_9850x3d', 'cpus', 'AMD', 'AMD Ryzen 7 9850X3D', 'Ryzen 7 9850X3D', 2026, 'AM5, 8C/16T, 5.6 GHz boost, 104 MB', 499, tdp=120, kind='cpu', tf=3.1, socket='AM5', note='CES 2026'),
    K('ryzen_9950x', 'cpus', 'AMD', 'AMD Ryzen 9 9950X', 'Ryzen 9 9950X', 2024, 'AM5, 16C/32T, 4.3-5.7 GHz, 80 MB', 649, tdp=170, kind='cpu', tf=4.6, socket='AM5'),
    K('ryzen_9950x3d', 'cpus', 'AMD', 'AMD Ryzen 9 9950X3D', 'Ryzen 9 9950X3D', 2025, 'AM5, 16C/32T, 4.3-5.7 GHz, 144 MB', 699, tdp=170, kind='cpu', tf=4.6, socket='AM5', note='3D V-Cache'),
    K('ryzen_9950x3d2', 'cpus', 'AMD', 'AMD Ryzen 9 9950X3D2 Dual Edition', 'Ryzen 9 9950X3D2', 2026, 'AM5, 16C/32T, dual 3D V-Cache, 208 MB, 200 W', 899, tdp=200, kind='cpu', tf=5.0, socket='AM5', note='2026 Dual Edition'),
    K('ryzen_ai_max_395', 'cpus', 'AMD', 'AMD Ryzen AI Max+ 395', 'Ryzen AI Max+ 395', 2025, 'BGA, 16C/32T, 5.1 GHz, 40 CU iGPU, 120 W', 799, tdp=120, kind='cpu', tf=5.2, socket='BGA', note='Strix Halo'),
    K('epyc_7551', 'cpus', 'AMD', 'AMD EPYC 7551', 'EPYC 7551', 2017, 'SP3, 32C/64T, 2.0 GHz, 64 MB', 3400, tdp=180, kind='cpu', tf=5.0, socket='SP3'),
    K('epyc_7742', 'cpus', 'AMD', 'AMD EPYC 7742', 'EPYC 7742', 2019, 'SP3, 64C/128T, 2.25 GHz, 256 MB', 6950, tdp=225, kind='cpu', tf=7.0, socket='SP3'),
    K('epyc_7763', 'cpus', 'AMD', 'AMD EPYC 7763', 'EPYC 7763', 2021, 'SP3, 64C/128T, 2.45 GHz, 256 MB', 7890, tdp=280, kind='cpu', tf=7.5, socket='SP3'),
    K('epyc_9654', 'cpus', 'AMD', 'AMD EPYC 9654', 'EPYC 9654', 2022, 'SP5, 96C/192T, 2.4 GHz, 384 MB', 11805, tdp=360, kind='cpu', tf=9.0, socket='SP5'),
    K('epyc_9754', 'cpus', 'AMD', 'AMD EPYC 9754', 'EPYC 9754', 2023, 'SP5, 128C/256T, 2.25 GHz, 384 MB', 11900, tdp=360, kind='cpu', tf=10.0, socket='SP5'),
    K('epyc_9965', 'cpus', 'AMD', 'AMD EPYC 9965', 'EPYC 9965', 2024, 'SP5, 192C/384T, 2.6 GHz, 384 MB', 14813, tdp=500, kind='cpu', tf=12.0, socket='SP5', note='Turin dense'),
    K('epyc_9996', 'cpus', 'AMD', 'AMD EPYC 9996', 'EPYC 9996', 2026, 'SP7, 256C/512T, 2.55 GHz, 1024 MB', 14904, tdp=600, kind='cpu', tf=16.0, socket='SP7', note='Zen 6, 2026'),
    K('epyc_9966', 'cpus', 'AMD', 'AMD EPYC 9966', 'EPYC 9966', 2026, 'SP7, 192C/384T, 2.9 GHz, 768 MB', 14079, tdp=600, kind='cpu', tf=14.0, socket='SP7', note='Zen 6, 2026'),
    K('epyc_4585px', 'cpus', 'AMD', 'AMD EPYC 4585PX', 'EPYC 4585PX', 2024, 'AM5, 16C/32T, 4.3-5.7 GHz, 128 MB', 999, tdp=170, kind='cpu', tf=4.5, socket='AM5', note='EPYC 4004'),
    K('epyc_8534p', 'cpus', 'AMD', 'AMD EPYC 8534P', 'EPYC 8534P', 2023, 'SP6, 64C/128T, 2.3 GHz, 128 MB', 4900, tdp=225, kind='cpu', tf=5.0, socket='SP6', note='Siena'),
    K('tr_1950x', 'cpus', 'AMD', 'AMD Ryzen Threadripper 1950X', 'Threadripper 1950X', 2017, 'TR4, 16C/32T, 3.4-4.0 GHz, 32 MB', 999, tdp=180, kind='cpu', tf=4.0, socket='TR4'),
    K('tr_2990wx', 'cpus', 'AMD', 'AMD Ryzen Threadripper 2990WX', 'Threadripper 2990WX', 2018, 'TR4, 32C/64T, 3.0-4.2 GHz, 64 MB', 1799, tdp=250, kind='cpu', tf=6.0, socket='TR4'),
    K('tr_3970x', 'cpus', 'AMD', 'AMD Ryzen Threadripper 3970X', 'Threadripper 3970X', 2019, 'sTRX4, 32C/64T, 3.7-4.5 GHz, 128 MB', 1999, tdp=280, kind='cpu', tf=6.5, socket='sTRX4'),
    K('tr_3990x', 'cpus', 'AMD', 'AMD Ryzen Threadripper 3990X', 'Threadripper 3990X', 2020, 'sTRX4, 64C/128T, 2.9-4.3 GHz, 256 MB', 3990, tdp=280, kind='cpu', tf=8.0, socket='sTRX4'),
    K('tr_7960x', 'cpus', 'AMD', 'AMD Ryzen Threadripper 7960X', 'Threadripper 7960X', 2023, 'sTR5, 24C/48T, 4.2-5.3 GHz, 128 MB', 1499, tdp=350, kind='cpu', tf=5.0, socket='sTR5'),
    K('tr_7980x', 'cpus', 'AMD', 'AMD Ryzen Threadripper 7980X', 'Threadripper 7980X', 2023, 'sTR5, 64C/128T, 3.2-5.1 GHz, 256 MB', 4999, tdp=350, kind='cpu', tf=7.5, socket='sTR5'),
    K('tr_9970x', 'cpus', 'AMD', 'AMD Ryzen Threadripper 9970X', 'Threadripper 9970X', 2025, 'sTR5, 32C/64T, 4.0-5.4 GHz, 128 MB', 2499, tdp=350, kind='cpu', tf=6.0, socket='sTR5'),
    K('tr_9995wx', 'cpus', 'AMD', 'AMD Ryzen Threadripper PRO 9995WX', 'Threadripper PRO 9995WX', 2025, 'sTR5, 96C/192T, 2.6-5.1 GHz, 384 MB', 9999, tdp=350, kind='cpu', tf=9.0, socket='sTR5'),
    K('tr_5995wx', 'cpus', 'AMD', 'AMD Ryzen Threadripper PRO 5995WX', 'Threadripper PRO 5995WX', 2022, 'sWRX8, 64C/128T, 2.7-4.5 GHz, 256 MB', 6500, tdp=280, kind='cpu', tf=7.5, socket='sWRX8'),
    K('tr_3995wx', 'cpus', 'AMD', 'AMD Ryzen Threadripper PRO 3995WX', 'Threadripper PRO 3995WX', 2020, 'sWRX8, 64C/128T, 2.7-4.2 GHz, 256 MB', 5490, tdp=280, kind='cpu', tf=7.0, socket='sWRX8'),
]
GPU_CATALOG += [
    K('apple_m1', 'cpus', 'Apple', 'Apple M1', 'Apple M1', 2020, 'BGA, 8C, 3.2 GHz, 16 GB unified memory', 699, tdp=20, kind='cpu', tf=2.6, socket='BGA'),
    K('apple_m1_ultra', 'cpus', 'Apple', 'Apple M1 Ultra', 'Apple M1 Ultra', 2022, 'BGA, 20C, 3.2 GHz, 128 GB unified', 3999, tdp=60, kind='cpu', tf=6.8, socket='BGA'),
    K('apple_m2_ultra', 'cpus', 'Apple', 'Apple M2 Ultra', 'Apple M2 Ultra', 2023, 'BGA, 24C, 3.5 GHz, 192 GB unified', 3999, tdp=75, kind='cpu', tf=8.0, socket='BGA'),
    K('apple_m3_ultra', 'cpus', 'Apple', 'Apple M3 Ultra', 'Apple M3 Ultra', 2025, 'BGA, 32C, 4.0 GHz, 512 GB unified', 5599, tdp=90, kind='cpu', tf=11.0, socket='BGA'),
    K('apple_m4_max', 'cpus', 'Apple', 'Apple M4 Max', 'Apple M4 Max', 2024, 'BGA, 16C, 4.5 GHz, 128 GB unified', 3999, tdp=70, kind='cpu', tf=8.5, socket='BGA'),
    K('apple_m5', 'cpus', 'Apple', 'Apple M5', 'Apple M5', 2025, 'BGA, 10C, 4.6 GHz, unified memory', 899, tdp=25, kind='cpu', tf=3.2, socket='BGA'),
    K('apple_m5_max', 'cpus', 'Apple', 'Apple M5 Max', 'Apple M5 Max', 2026, 'BGA, 18C, 4.6 GHz, 192 GB unified', 4499, tdp=80, kind='cpu', tf=10.0, socket='BGA', note='2026, est.'),
    K('sd_x_elite', 'cpus', 'Qualcomm', 'Qualcomm Snapdragon X Elite X1E-84-100', 'Snapdragon X Elite', 2024, 'BGA, 12C, 3.8-4.3 GHz, LPDDR5X, 45 TOPS NPU', 600, tdp=65, kind='cpu', tf=4.0, socket='BGA'),
    K('sd_x2_elite', 'cpus', 'Qualcomm', 'Qualcomm Snapdragon X2 Elite X2E-88-100', 'Snapdragon X2 Elite', 2026, 'BGA, 18C, 4.0-4.6 GHz, LPDDR5X, 80 TOPS NPU', 800, tdp=80, kind='cpu', tf=6.0, socket='BGA'),
    K('sd_x2_ee', 'cpus', 'Qualcomm', 'Qualcomm Snapdragon X2 Elite Extreme X2E-96-100', 'Snapdragon X2 Extreme', 2026, 'BGA, 18C, 4.6 GHz, X2E-96-100 flagship', 1100, tdp=80, kind='cpu', tf=6.5, socket='BGA'),
    K('sd_x2_plus', 'cpus', 'Qualcomm', 'Qualcomm Snapdragon X2 Plus X2P-64-100', 'Snapdragon X2 Plus', 2026, 'BGA, 10C, 4.0 GHz, LPDDR5X', 600, tdp=45, kind='cpu', tf=3.5, socket='BGA'),
    K('ampere_altra', 'cpus', 'Ampere', 'Ampere Altra Q80-30', 'Ampere Altra', 2020, 'BGA, 80C, 3.0 GHz, 8ch DDR4', 6000, tdp=250, kind='cpu', tf=6.0, socket='BGA'),
    K('ampereone', 'cpus', 'Ampere', 'AmpereOne A192-32X', 'AmpereOne 192', 2025, 'BGA, 192C, 3.2 GHz, 12ch DDR5', 10000, tdp=350, kind='cpu', tf=9.0, socket='BGA'),
    K('nvidia_grace', 'cpus', 'NVIDIA', 'NVIDIA Grace', 'NVIDIA Grace', 2023, 'BGA, 72C Neoverse V2, 4.0 GHz, LPDDR5X, 500 GB/s', 8000, tdp=500, kind='cpu', tf=8.0, socket='BGA', note='Grace Blackwell pair'),
    K('graviton2', 'cpus', 'AWS', 'AWS Graviton2', 'Graviton2', 2020, 'BGA, 64C, 2.5 GHz, 8ch DDR4', 5000, tdp=150, kind='cpu', tf=4.0, socket='BGA', note='cloud only'),
    K('graviton3', 'cpus', 'AWS', 'AWS Graviton3', 'Graviton3', 2022, 'BGA, 64C, 2.6 GHz, 8ch DDR5', 6000, tdp=180, kind='cpu', tf=5.0, socket='BGA', note='cloud only'),
    K('graviton4', 'cpus', 'AWS', 'AWS Graviton4', 'Graviton4', 2024, 'BGA, 96C, 2.8 GHz, 12ch DDR5', 8000, tdp=250, kind='cpu', tf=7.0, socket='BGA', note='cloud only'),
    K('fujitsu_a64fx', 'cpus', 'Fujitsu', 'Fujitsu A64FX', 'A64FX', 2020, 'BGA, 48C, 2.2 GHz, HBM2 32 GB, 1024-bit', 10000, tdp=300, kind='cpu', tf=6.0, socket='BGA', note='Fugaku'),
    K('ibm_power9', 'cpus', 'IBM', 'IBM POWER9', 'POWER9', 2017, 'PGA, 22C SMT4, 3.0 GHz, 8ch DDR4', 6000, tdp=250, kind='cpu', tf=8.0, socket='PGA'),
    K('ibm_power10', 'cpus', 'IBM', 'IBM POWER10', 'POWER10', 2021, 'PGA, 16C SMT8, 3.6 GHz, 8ch DDR4, 64 MB L3', 8000, tdp=250, kind='cpu', tf=10.0, socket='PGA'),
    K('ibm_power11', 'cpus', 'IBM', 'IBM POWER11', 'POWER11', 2025, 'PGA, 16C SMT8, 4.0 GHz, DDR5', 10000, tdp=300, kind='cpu', tf=12.0, socket='PGA'),
    K('sparc_t5', 'cpus', 'Oracle', 'Oracle SPARC T5', 'SPARC T5', 2013, 'BGA, 16C/128T, 3.0 GHz', 5000, tdp=240, kind='cpu', tf=4.0, socket='BGA'),
    K('sparc_m7', 'cpus', 'Oracle', 'Oracle SPARC M7', 'SPARC M7', 2015, 'BGA, 8C/64T, 4.1 GHz, 64 MB L3', 12000, tdp=300, kind='cpu', tf=5.0, socket='BGA'),
    K('kunpeng920', 'cpus', 'Huawei', 'HiSilicon Kunpeng 920', 'Kunpeng 920', 2019, 'BGA, 64C/128T, 2.6 GHz, 8ch DDR4', 3000, tdp=180, kind='cpu', tf=5.0, socket='BGA'),
    K('kunpeng930', 'cpus', 'Huawei', 'HiSilicon Kunpeng 930 (est.)', 'Kunpeng 930', 2025, 'BGA, 80C, 3.0 GHz, DDR5', 5000, tdp=250, kind='cpu', tf=7.0, socket='BGA'),
    K('loongson_3a5000', 'cpus', 'Loongson', 'Loongson 3A5000', 'Loongson 3A5000', 2021, 'BGA, 4C, 2.5 GHz, LoongArch', 400, tdp=35, kind='cpu', tf=0.6, socket='BGA'),
    K('loongson_3a6000', 'cpus', 'Loongson', 'Loongson 3A6000', 'Loongson 3A6000', 2023, 'BGA, 4C/8T, 2.5 GHz, LoongArch', 300, tdp=50, kind='cpu', tf=1.0, socket='BGA'),
    K('loongson_3c6000', 'cpus', 'Loongson', 'Loongson 3C6000', 'Loongson 3C6000', 2025, 'BGA, 16C/32T, 2.2 GHz, LoongArch', 1500, tdp=120, kind='cpu', tf=2.0, socket='BGA'),
    K('zhaoxin_kx7000', 'cpus', 'Zhaoxin', 'Zhaoxin KaiXian KX-7000', 'KX-7000', 2024, 'BGA, 8C/8T, 3.6 GHz, x86', 350, tdp=70, kind='cpu', tf=1.2, socket='BGA'),
    K('hygon_7185', 'cpus', 'Hygon', 'Hygon Dhyana 7185', 'Hygon 7185', 2019, 'SP3, 32C/64T, 2.0-2.5 GHz, x86 Dhyana', 3000, tdp=180, kind='cpu', tf=4.5, socket='SP3'),
    K('hygon_7390', 'cpus', 'Hygon', 'Hygon C86 7390 (est.)', 'Hygon 7390', 2025, 'SP5, 64C/128T, 2.7 GHz, x86 C86', 8000, tdp=360, kind='cpu', tf=8.0, socket='SP5'),
    K('phytium_s2500', 'cpus', 'Phytium', 'Phytium Tengyun S2500', 'Phytium S2500', 2021, 'BGA, 64C, 2.2 GHz, ARMv8', 4000, tdp=150, kind='cpu', tf=4.0, socket='BGA'),
    K('sophgo_sg2042', 'cpus', 'Sophgo', 'Sophgo SG2042', 'SG2042', 2023, 'BGA, 64C RISC-V, 2.0 GHz', 3000, tdp=120, kind='cpu', tf=2.0, socket='BGA'),
    K('sifive_p870', 'cpus', 'SiFive', 'SiFive Performance P870', 'SiFive P870', 2024, 'BGA, 8C RISC-V, 3.0 GHz', 600, tdp=50, kind='cpu', tf=1.0, socket='BGA'),
    K('spacemit_k1', 'cpus', 'SpacemiT', 'SpacemiT K1', 'SpacemiT K1', 2024, 'BGA, 8C RISC-V, 1.6 GHz, edge', 80, tdp=10, kind='cpu', tf=0.1, socket='BGA'),
    K('thead_th1520', 'cpus', 'T-Head', 'T-Head TH1520', 'TH1520', 2023, 'BGA, 4C RISC-V, 1.85 GHz, edge', 60, tdp=8, kind='cpu', tf=0.08, socket='BGA'),
    K('via_c7', 'cpus', 'VIA', 'VIA C7', 'VIA C7', 2005, 'Socket 479, 1C, 1.5-2.0 GHz', 100, tdp=25, kind='cpu', tf=0.05, socket='Socket 479'),
    K('via_nano', 'cpus', 'VIA', 'VIA Nano', 'VIA Nano', 2008, 'BGA, 1C, 1.6-2.0 GHz, x86 low power', 200, tdp=25, kind='cpu', tf=0.06, socket='BGA'),
    K('vortex86', 'cpus', 'DM&P', 'DM&P Vortex86DX3', 'Vortex86DX3', 2015, 'BGA, 1C/2T, 1.0 GHz, x86 embedded', 150, tdp=5, kind='cpu', tf=0.02, socket='BGA'),
    K('crusoe', 'cpus', 'Transmeta', 'Transmeta Crusoe TM5800', 'Transmeta Crusoe', 2001, 'BGA, 1C, 1.0 GHz, x86 low power', 200, tdp=6, kind='cpu', tf=0.03, socket='BGA'),
    K('efficeon', 'cpus', 'Transmeta', 'Transmeta Efficeon TM8600', 'Transmeta Efficeon', 2003, 'BGA, 1C, 1.6 GHz, x86 low power', 250, tdp=7, kind='cpu', tf=0.04, socket='BGA'),
    K('cyrix_6x86', 'cpus', 'Cyrix', 'Cyrix 6x86MX', 'Cyrix 6x86MX', 1997, 'Socket 7, 1C, 100-150 MHz', 150, tdp=25, kind='cpu', tf=0.03, socket='Socket 7'),
    K('ibm_cell', 'cpus', 'IBM', 'IBM Cell BE', 'Cell BE', 2006, 'BGA, 9C, 3.2 GHz, PS3 processor', 500, tdp=80, kind='cpu', tf=0.3, socket='BGA'),
    K('nnriscv', 'cpus', 'No-name', 'No-name RISC-V board chip', 'No-name RISC-V', 2024, 'BGA, 4C RISC-V, 1.2 GHz, AliExpress board', 30, tdp=5, kind='cpu', tf=0.05, socket='BGA'),
]
GPU_CATALOG += [
    K('asus_x870e_e', 'boards', 'ASUS', 'ASUS ROG Strix X870E-E Gaming WiFi', 'ROG Strix X870E-E', 2024, 'AM5, ATX, 4x DDR5, 2x PCIe 5.0, 4x M.2, WiFi 7', 499, tdp=60, kind='board', socket='AM5', ram_type='DDR5'),
    K('asus_x870e_hero', 'boards', 'ASUS', 'ASUS ROG Crosshair X870E Hero', 'Crosshair X870E Hero', 2024, 'AM5, ATX, 4x DDR5, 2x PCIe 5.0, 5x M.2, 5G LAN', 699, tdp=65, kind='board', socket='AM5', ram_type='DDR5'),
    K('asus_proart_x870e', 'boards', 'ASUS', 'ASUS ProArt X870E-Creator WiFi', 'ProArt X870E-Creator', 2024, 'AM5, ATX, 4x DDR5, 2x PCIe 5.0, 10G + 2.5G LAN', 499, tdp=60, kind='board', socket='AM5', ram_type='DDR5'),
    K('msi_x870e_godlike', 'boards', 'MSI', 'MSI MEG X870E GODLIKE', 'MEG X870E GODLIKE', 2024, 'AM5, E-ATX, 4x DDR5, 3x PCIe 5.0, 5x M.2, 10G LAN', 1199, tdp=80, kind='board', socket='AM5', ram_type='DDR5'),
    K('giga_x870e_master', 'boards', 'Gigabyte', 'Gigabyte X870E AORUS Master', 'X870E AORUS Master', 2024, 'AM5, ATX, 4x DDR5, 2x PCIe 5.0, 4x M.2', 549, tdp=60, kind='board', socket='AM5', ram_type='DDR5'),
    K('asrock_x870e_taichi', 'boards', 'ASRock', 'ASRock X870E Taichi', 'X870E Taichi', 2024, 'AM5, E-ATX, 4x DDR5, 2x PCIe 5.0, 4x M.2', 499, tdp=60, kind='board', socket='AM5', ram_type='DDR5'),
    K('asus_b650e_f', 'boards', 'ASUS', 'ASUS ROG Strix B650E-F Gaming WiFi', 'ROG Strix B650E-F', 2022, 'AM5, ATX, 4x DDR5, 1x PCIe 5.0, 3x M.2', 299, tdp=50, kind='board', socket='AM5', ram_type='DDR5'),
    K('msi_b650_tomahawk', 'boards', 'MSI', 'MSI MAG B650 Tomahawk WiFi', 'MAG B650 Tomahawk', 2022, 'AM5, ATX, 4x DDR5, 1x PCIe 4.0, 3x M.2', 219, tdp=45, kind='board', socket='AM5', ram_type='DDR5'),
    K('giga_b650_eagle', 'boards', 'Gigabyte', 'Gigabyte B650 Eagle AX', 'B650 Eagle AX', 2022, 'AM5, ATX, 4x DDR5, 1x PCIe 4.0, 2x M.2', 169, tdp=40, kind='board', socket='AM5', ram_type='DDR5'),
    K('asrock_b650m_riptide', 'boards', 'ASRock', 'ASRock B650M PG Riptide', 'B650M PG Riptide', 2022, 'AM5, mATX, 4x DDR5, 1x PCIe 4.0, 2x M.2', 139, tdp=40, kind='board', socket='AM5', ram_type='DDR5'),
    K('nnb650', 'boards', 'No-name', 'No-name B650M board', 'No-name B650M', 2023, 'AM5, mATX, 2x DDR5, 1x PCIe 4.0, 1x M.2', 79, tdp=35, kind='board', socket='AM5', ram_type='DDR5'),
    K('asus_c8_dark', 'boards', 'ASUS', 'ASUS ROG Crosshair VIII Dark Hero', 'Crosshair VIII Dark Hero', 2020, 'AM4, ATX, 4x DDR4, 2x PCIe 4.0, 2x M.2', 399, tdp=55, kind='board', socket='AM4', ram_type='DDR4'),
    K('msi_b550_tomahawk', 'boards', 'MSI', 'MSI MAG B550 Tomahawk', 'MAG B550 Tomahawk', 2020, 'AM4, ATX, 4x DDR4, 1x PCIe 4.0, 2x M.2', 179, tdp=45, kind='board', socket='AM4', ram_type='DDR4'),
    K('giga_b550_elite', 'boards', 'Gigabyte', 'Gigabyte B550 AORUS Elite', 'B550 AORUS Elite', 2020, 'AM4, ATX, 4x DDR4, 1x PCIe 4.0, 2x M.2', 159, tdp=45, kind='board', socket='AM4', ram_type='DDR4'),
    K('colorful_b450m', 'boards', 'Colorful', 'Colorful B450M', 'Colorful B450M', 2019, 'AM4, mATX, 2x DDR4, 1x PCIe 3.0, 1x M.2', 59, tdp=35, kind='board', socket='AM4', ram_type='DDR4'),
    K('asus_a7n8x', 'boards', 'ASUS', 'ASUS A7N8X Deluxe', 'A7N8X Deluxe', 2002, 'Socket A, ATX, 3x DDR, AGP 8x, nForce2', 129, tdp=30, kind='board', socket='Socket A', ram_type='DDR'),
    K('asus_m4a78', 'boards', 'ASUS', 'ASUS M4A78-EM', 'M4A78-EM', 2009, 'AM3, mATX, 4x DDR3, 1x PCIe 2.0, Radeon 3000', 89, tdp=30, kind='board', socket='AM3', ram_type='DDR3'),
    K('giga_790fx', 'boards', 'Gigabyte', 'Gigabyte GA-790FXTA-UD5', 'GA-790FXTA-UD5', 2010, 'AM3, ATX, 4x DDR3, 2x PCIe 2.0, USB 3.0', 179, tdp=35, kind='board', socket='AM3', ram_type='DDR3'),
    K('asus_z890_hero', 'boards', 'ASUS', 'ASUS ROG Maximus Z890 Hero', 'ROG Maximus Z890 Hero', 2024, 'LGA1851, ATX, 4x DDR5, 2x PCIe 5.0, 4x M.2, WiFi 7', 699, tdp=65, kind='board', socket='LGA1851', ram_type='DDR5'),
    K('msi_z890_ace', 'boards', 'MSI', 'MSI MEG Z890 ACE', 'MEG Z890 ACE', 2024, 'LGA1851, ATX, 4x DDR5, 2x PCIe 5.0, 5x M.2, 5G LAN', 699, tdp=65, kind='board', socket='LGA1851', ram_type='DDR5'),
    K('giga_z890_master', 'boards', 'Gigabyte', 'Gigabyte Z890 AORUS Master', 'Z890 AORUS Master', 2024, 'LGA1851, ATX, 4x DDR5, 2x PCIe 5.0, 4x M.2', 499, tdp=60, kind='board', socket='LGA1851', ram_type='DDR5'),
    K('asrock_z890_taichi', 'boards', 'ASRock', 'ASRock Z890 Taichi', 'Z890 Taichi', 2024, 'LGA1851, ATX, 4x DDR5, 2x PCIe 5.0, 5x M.2', 599, tdp=60, kind='board', socket='LGA1851', ram_type='DDR5'),
    K('asus_tuf_z890', 'boards', 'ASUS', 'ASUS TUF Gaming Z890-Plus WiFi', 'TUF Z890-Plus', 2024, 'LGA1851, ATX, 4x DDR5, 1x PCIe 5.0, 3x M.2', 299, tdp=50, kind='board', socket='LGA1851', ram_type='DDR5'),
    K('asus_z790_hero', 'boards', 'ASUS', 'ASUS ROG Maximus Z790 Hero', 'ROG Maximus Z790 Hero', 2022, 'LGA1700, ATX, 4x DDR5, 2x PCIe 5.0, 5x M.2', 629, tdp=65, kind='board', socket='LGA1700', ram_type='DDR5'),
    K('msi_z790_godlike', 'boards', 'MSI', 'MSI MEG Z790 GODLIKE', 'MEG Z790 GODLIKE', 2022, 'LGA1700, E-ATX, 4x DDR5, 1x PCIe 5.0, 7x M.2', 1199, tdp=80, kind='board', socket='LGA1700', ram_type='DDR5'),
    K('giga_z790_elite', 'boards', 'Gigabyte', 'Gigabyte Z790 AORUS Elite AX', 'Z790 AORUS Elite AX', 2022, 'LGA1700, ATX, 4x DDR5, 1x PCIe 5.0, 3x M.2', 249, tdp=50, kind='board', socket='LGA1700', ram_type='DDR5'),
    K('asus_tuf_b760m', 'boards', 'ASUS', 'ASUS TUF Gaming B760M-Plus WiFi', 'TUF B760M-Plus', 2023, 'LGA1700, mATX, 4x DDR5, 1x PCIe 4.0, 3x M.2', 199, tdp=45, kind='board', socket='LGA1700', ram_type='DDR5,DDR4'),
    K('asrock_b760m', 'boards', 'ASRock', 'ASRock B760M Pro RS', 'B760M Pro RS', 2023, 'LGA1700, mATX, 4x DDR5, 1x PCIe 4.0, 2x M.2', 139, tdp=40, kind='board', socket='LGA1700', ram_type='DDR5,DDR4'),
    K('maxsun_b760m', 'boards', 'Maxsun', 'Maxsun MS-Terminator B760M', 'Maxsun B760M Terminator', 2023, 'LGA1700, mATX, 4x DDR5, 1x PCIe 4.0, 2x M.2', 109, tdp=40, kind='board', socket='LGA1700', ram_type='DDR5'),
    K('asus_z590_e', 'boards', 'ASUS', 'ASUS ROG Strix Z590-E Gaming', 'ROG Strix Z590-E', 2021, 'LGA1200, ATX, 4x DDR4, 2x PCIe 4.0, 3x M.2', 379, tdp=55, kind='board', socket='LGA1200', ram_type='DDR4'),
    K('msi_z490_a', 'boards', 'MSI', 'MSI Z490-A PRO', 'Z490-A PRO', 2020, 'LGA1200, ATX, 4x DDR4, 1x PCIe 3.0, 2x M.2', 179, tdp=45, kind='board', socket='LGA1200', ram_type='DDR4'),
    K('asus_z390e', 'boards', 'ASUS', 'ASUS ROG Strix Z390-E Gaming', 'ROG Strix Z390-E', 2018, 'LGA1151, ATX, 4x DDR4, 1x PCIe 3.0, 2x M.2', 239, tdp=50, kind='board', socket='LGA1151', ram_type='DDR4'),
    K('biostar_btc', 'boards', 'Biostar', 'Biostar TB360-BTC D+', 'TB360-BTC D+', 2018, 'LGA1151, ATX, 2x DDR4, 8x PCIe x16 mining slots', 109, tdp=40, kind='board', socket='LGA1151', ram_type='DDR4', note='mining'),
    K('asrock_h510_btc', 'boards', 'ASRock', 'ASRock H510 Pro BTC+', 'H510 Pro BTC+', 2021, 'LGA1200, ATX, 1x DDR4, 6x PCIe x16, 1x x1', 129, tdp=40, kind='board', socket='LGA1200', ram_type='DDR4', note='mining'),
    K('asus_p8z77', 'boards', 'ASUS', 'ASUS P8Z77-V LX', 'P8Z77-V LX', 2012, 'LGA1155, ATX, 4x DDR3, 1x PCIe 3.0, 2x SATA 6G', 129, tdp=35, kind='board', socket='LGA1155', ram_type='DDR3'),
    K('asus_z97a', 'boards', 'ASUS', 'ASUS Z97-A', 'Z97-A', 2014, 'LGA1150, ATX, 4x DDR3, 1x PCIe 3.0, M.2', 139, tdp=35, kind='board', socket='LGA1150', ram_type='DDR3'),
    K('asus_p5q', 'boards', 'ASUS', 'ASUS P5Q Deluxe', 'P5Q Deluxe', 2008, 'LGA775, ATX, 4x DDR2, 2x PCIe 2.0, 16-phase VRM', 199, tdp=40, kind='board', socket='LGA775', ram_type='DDR2'),
    K('giga_ep45', 'boards', 'Gigabyte', 'Gigabyte GA-EP45-UD3P', 'GA-EP45-UD3P', 2008, 'LGA775, ATX, 4x DDR2, 2x PCIe 2.0, DualBIOS', 129, tdp=40, kind='board', socket='LGA775', ram_type='DDR2'),
    K('asus_rampage3', 'boards', 'ASUS', 'ASUS Rampage III Extreme', 'Rampage III Extreme', 2010, 'LGA1366, E-ATX, 6x DDR3, 4x PCIe 2.0, overclocking', 379, tdp=45, kind='board', socket='LGA1366', ram_type='DDR3'),
    K('supermicro_x8dti', 'boards', 'Supermicro', 'Supermicro X8DTi-F', 'X8DTi-F', 2009, 'LGA1366, dual CPU, 12x DDR3 ECC, 2x GbE', 399, tdp=50, kind='board', socket='LGA1366', ram_type='DDR3', server=True, dual=True),
    K('asus_rampage4', 'boards', 'ASUS', 'ASUS Rampage IV Extreme', 'Rampage IV Extreme', 2011, 'LGA2011, E-ATX, 4x DDR3, 4x PCIe 3.0, OC panel', 399, tdp=45, kind='board', socket='LGA2011', ram_type='DDR3'),
    K('huananzhi_x79', 'boards', 'Huananzhi', 'Huananzhi X79', 'Huananzhi X79', 2015, 'LGA2011, ATX, 4x DDR3, 1x PCIe 3.0, M.2', 89, tdp=35, kind='board', socket='LGA2011', ram_type='DDR3'),
    K('asus_rampage5', 'boards', 'ASUS', 'ASUS Rampage V Extreme', 'Rampage V Extreme', 2014, 'LGA2011-3, E-ATX, 8x DDR4, 4x PCIe 3.0, OC socket', 449, tdp=45, kind='board', socket='LGA2011-3', ram_type='DDR4'),
    K('huananzhi_x99f8', 'boards', 'Huananzhi', 'Huananzhi X99-F8', 'Huananzhi X99-F8', 2018, 'LGA2011-3, ATX, 4x DDR4, 1x PCIe 3.0, 2x M.2', 129, tdp=35, kind='board', socket='LGA2011-3', ram_type='DDR4'),
    K('huananzhi_x99tf', 'boards', 'Huananzhi', 'Huananzhi X99-TF', 'Huananzhi X99-TF', 2019, 'LGA2011-3, ATX, 8x DDR4, 1x PCIe 3.0, 3x M.2', 149, tdp=35, kind='board', socket='LGA2011-3', ram_type='DDR4'),
    K('jingsha_x99d8', 'boards', 'Jingsha', 'Jingsha X99-D8', 'Jingsha X99-D8', 2019, 'LGA2011-3, dual CPU, 8x DDR4, 1x PCIe 3.0, 6x SATA', 119, tdp=40, kind='board', socket='LGA2011-3', ram_type='DDR4', server=True, dual=True),
    K('machinist_e5h9', 'boards', 'Machinist', 'Machinist E5-H9', 'Machinist E5-H9', 2019, 'LGA2011-3, ATX, 4x DDR4, 1x PCIe 3.0, 2x M.2', 99, tdp=35, kind='board', socket='LGA2011-3', ram_type='DDR4'),
    K('atermiter_x99', 'boards', 'Atermiter', 'Atermiter X99 Dual', 'Atermiter X99 Dual', 2020, 'LGA2011-3, dual CPU, 8x DDR4, 3x PCIe 3.0', 109, tdp=40, kind='board', socket='LGA2011-3', ram_type='DDR4', server=True, dual=True),
    K('supermicro_x10dri', 'boards', 'Supermicro', 'Supermicro X10DRi', 'X10DRi', 2015, 'LGA2011-3, dual CPU, 16x DDR4 ECC, IPMI, 3x PCIe 3.0', 499, tdp=50, kind='board', socket='LGA2011-3', ram_type='DDR4', server=True, dual=True),
    K('asus_zenith_extreme', 'boards', 'ASUS', 'ASUS ROG Zenith Extreme', 'ROG Zenith Extreme', 2017, 'TR4, E-ATX, 8x DDR4, 4x PCIe 3.0, 10G LAN', 549, tdp=60, kind='board', socket='TR4', ram_type='DDR4'),
    K('asus_zenith2', 'boards', 'ASUS', 'ASUS ROG Zenith II Extreme Alpha', 'ROG Zenith II Extreme Alpha', 2020, 'sTRX4, E-ATX, 8x DDR4, 4x PCIe 4.0, 10G LAN', 849, tdp=65, kind='board', socket='sTRX4', ram_type='DDR4'),
    K('asus_wrx80e', 'boards', 'ASUS', 'ASUS Pro WS WRX80E-SAGE SE WIFI', 'Pro WS WRX80E-SAGE', 2021, 'sWRX8, E-ATX, 8x DDR4, 7x PCIe 4.0, 2x 10G LAN', 999, tdp=70, kind='board', socket='sWRX8', ram_type='DDR4', server=True),
    K('asus_wrx90e', 'boards', 'ASUS', 'ASUS Pro WS WRX90E-SAGE SE', 'Pro WS WRX90E-SAGE', 2023, 'sTR5, E-ATX, 8x DDR5, 7x PCIe 5.0, 4x M.2, 2x 10G', 1299, tdp=80, kind='board', socket='sTR5', ram_type='DDR5', server=True),
    K('asus_trx50_sage', 'boards', 'ASUS', 'ASUS Pro WS TRX50-SAGE WIFI', 'Pro WS TRX50-SAGE', 2023, 'sTR5, ATX, 4x DDR5, 3x PCIe 5.0, 3x M.2', 649, tdp=60, kind='board', socket='sTR5', ram_type='DDR5', server=True),
    K('asrock_trx50', 'boards', 'ASRock', 'ASRock TRX50 WS', 'ASRock TRX50 WS', 2023, 'sTR5, ATX, 4x DDR5, 3x PCIe 5.0, 2x 10G LAN', 599, tdp=60, kind='board', socket='sTR5', ram_type='DDR5', server=True),
    K('giga_trx50_aero', 'boards', 'Gigabyte', 'Gigabyte TRX50 AERO D', 'TRX50 AERO D', 2024, 'sTR5, ATX, 4x DDR5, 2x PCIe 5.0, 2x 10G LAN', 549, tdp=60, kind='board', socket='sTR5', ram_type='DDR5', server=True),
    K('supermicro_h12ssl', 'boards', 'Supermicro', 'Supermicro H12SSL-i', 'H12SSL-i', 2020, 'SP3, ATX, 8x DDR4, 5x PCIe 4.0, IPMI, 2x 10G', 399, tdp=50, kind='board', socket='SP3', ram_type='DDR4', server=True),
    K('supermicro_h12dsi', 'boards', 'Supermicro', 'Supermicro H12DSi-N6', 'H12DSi-N6', 2021, 'SP3, dual CPU, 16x DDR4, 7x PCIe 4.0, IPMI', 699, tdp=55, kind='board', socket='SP3', ram_type='DDR4', server=True, dual=True),
    K('supermicro_h13ssl', 'boards', 'Supermicro', 'Supermicro H13SSL-N', 'H13SSL-N', 2023, 'SP5, ATX, 12x DDR5, 3x PCIe 5.0, IPMI', 599, tdp=55, kind='board', socket='SP5', ram_type='DDR5', server=True),
    K('asrock_genoad8x', 'boards', 'ASRock Rack', 'ASRock Rack GENOAD8X-2T/BCM', 'GENOAD8X-2T', 2023, 'SP5, ATX, 8x DDR5, 4x PCIe 5.0, 2x 10G LAN', 799, tdp=60, kind='board', socket='SP5', ram_type='DDR5', server=True),
    K('giga_mz73', 'boards', 'Gigabyte', 'Gigabyte MZ73-LM0', 'MZ73-LM0', 2024, 'SP5, dual CPU, 24x DDR5, 8x PCIe 5.0, IPMI', 1499, tdp=70, kind='board', socket='SP5', ram_type='DDR5', server=True, dual=True),
    K('asrock_sienad8', 'boards', 'ASRock Rack', 'ASRock Rack SIENAD8-2L2T', 'SIENAD8-2L2T', 2023, 'SP6, ATX, 6x DDR5, 4x PCIe 5.0, 2x 10G LAN', 699, tdp=55, kind='board', socket='SP6', ram_type='DDR5', server=True),
    K('nn_sp7', 'boards', 'No-name', 'No-name SP7 dual board (OEM)', 'No-name SP7 dual', 2026, 'SP7, dual CPU, 24x DDR5, 8x PCIe 5.0, OEM only', 1200, tdp=70, kind='board', socket='SP7', ram_type='DDR5', server=True, dual=True),
    K('intel_s2600wf', 'boards', 'Intel', 'Intel S2600WF', 'Intel S2600WF', 2017, 'LGA3647, dual CPU, 12x DDR4, 4x PCIe 3.0, 2x 10G', 899, tdp=60, kind='board', socket='LGA3647', ram_type='DDR4', server=True, dual=True),
    K('asus_dominus', 'boards', 'ASUS', 'ASUS ROG Dominus Extreme', 'ROG Dominus Extreme', 2018, 'LGA3647, E-ATX, 12x DDR4, 4x PCIe 3.0, 2x 10G', 1799, tdp=80, kind='board', socket='LGA3647', ram_type='DDR4', server=True),
    K('supermicro_x12dpi', 'boards', 'Supermicro', 'Supermicro X12DPi-N6', 'X12DPi-N6', 2021, 'LGA4189, dual CPU, 16x DDR4, 6x PCIe 4.0, IPMI', 1099, tdp=65, kind='board', socket='LGA4189', ram_type='DDR4', server=True, dual=True),
    K('supermicro_x13dei', 'boards', 'Supermicro', 'Supermicro X13DEI-T', 'X13DEI-T', 2023, 'LGA4677, dual CPU, 16x DDR5, 4x PCIe 5.0, 2x 10G', 1199, tdp=65, kind='board', socket='LGA4677', ram_type='DDR5', server=True, dual=True),
    K('intel_birchstream', 'boards', 'Intel', 'Intel Birch Stream-SP CRB', 'Birch Stream-SP', 2024, 'LGA4710, ATX, 8x DDR5, 4x PCIe 5.0, OEM reference', 999, tdp=60, kind='board', socket='LGA4710', ram_type='DDR5', server=True),
    K('intel_birchstream_ap', 'boards', 'Intel', 'Intel Birch Stream-AP CRB', 'Birch Stream-AP', 2024, 'LGA7529, E-ATX, 12x DDR5, 6x PCIe 5.0, OEM reference', 1499, tdp=80, kind='board', socket='LGA7529', ram_type='DDR5', server=True),
]
GPU_CATALOG += [
    K('cm_dom_ddr5', 'ram', 'Corsair', 'Corsair Dominator Titanium DDR5-8000 48GB', 'Dominator DDR5-8000', 2024, '48 GB kit (2x24), DDR5-8000 CL38, RGB', 259, tdp=10, kind='ram', vram=48, bw=0.064, ram_type='DDR5'),
    K('cm_vengeance_ddr5_64', 'ram', 'Corsair', 'Corsair Vengeance DDR5-6000 64GB', 'Vengeance DDR5-6000 64GB', 2023, '64 GB kit (2x32), DDR5-6000 CL30', 199, tdp=10, kind='ram', vram=64, bw=0.048, ram_type='DDR5'),
    K('cm_vengeance_ddr5_96', 'ram', 'Corsair', 'Corsair Vengeance DDR5-6000 96GB', 'Vengeance DDR5 96GB', 2023, '96 GB kit (2x48), DDR5-6000 CL30', 299, tdp=12, kind='ram', vram=96, bw=0.048, ram_type='DDR5'),
    K('gskill_z5_8000', 'ram', 'G.Skill', 'G.Skill Trident Z5 RGB DDR5-8000 48GB', 'Trident Z5 RGB 8000', 2024, '48 GB kit (2x24), DDR5-8000 CL38, RGB', 249, tdp=10, kind='ram', vram=48, bw=0.064, ram_type='DDR5'),
    K('gskill_ck_9600', 'ram', 'G.Skill', 'G.Skill Trident Z5 CK DDR5-9600 48GB', 'Trident Z5 CK 9600', 2025, '48 GB kit (2x24), DDR5-9600 CUDIMM CL42', 399, tdp=12, kind='ram', vram=48, bw=0.0768, ram_type='DDR5'),
    K('gskill_ripjaws_s5', 'ram', 'G.Skill', 'G.Skill Ripjaws S5 DDR5-6000 32GB', 'Ripjaws S5 6000', 2022, '32 GB kit (2x16), DDR5-6000 CL30', 109, tdp=8, kind='ram', vram=32, bw=0.048, ram_type='DDR5'),
    K('gskill_ripjaws_m5_128', 'ram', 'G.Skill', 'G.Skill Ripjaws M5 DDR5-6400 128GB', 'Ripjaws M5 128GB', 2025, '128 GB kit (2x64), DDR5-6400 CL42', 499, tdp=14, kind='ram', vram=128, bw=0.0512, ram_type='DDR5'),
    K('kingston_renegade', 'ram', 'Kingston', 'Kingston FURY Renegade DDR5-8000 48GB', 'FURY Renegade 8000', 2024, '48 GB kit (2x24), DDR5-8000 CL38', 269, tdp=10, kind='ram', vram=48, bw=0.064, ram_type='DDR5'),
    K('kingston_beast_ddr5', 'ram', 'Kingston', 'Kingston FURY Beast DDR5-5600 32GB', 'FURY Beast DDR5 32GB', 2022, '32 GB kit (2x16), DDR5-5600 CL36', 99, tdp=8, kind='ram', vram=32, bw=0.0448, ram_type='DDR5'),
    K('crucial_pro_ddr5', 'ram', 'Crucial', 'Crucial Pro DDR5-6400 64GB', 'Crucial Pro 64GB', 2024, '64 GB kit (2x32), DDR5-6400 CL38', 179, tdp=10, kind='ram', vram=64, bw=0.0512, ram_type='DDR5'),
    K('teamgroup_delta', 'ram', 'TeamGroup', 'TeamGroup T-Force Delta RGB DDR5-7600 32GB', 'T-Force Delta 7600', 2023, '32 GB kit (2x16), DDR5-7600 CL36, RGB', 139, tdp=8, kind='ram', vram=32, bw=0.0608, ram_type='DDR5'),
    K('adata_lancer', 'ram', 'ADATA', 'ADATA XPG Lancer DDR5-8000 32GB', 'XPG Lancer 8000', 2024, '32 GB kit (2x16), DDR5-8000 CL38', 149, tdp=8, kind='ram', vram=32, bw=0.064, ram_type='DDR5'),
    K('patriot_viper5', 'ram', 'Patriot', 'Patriot Viper Xtreme 5 DDR5-8000 48GB', 'Viper Xtreme 5', 2024, '48 GB kit (2x24), DDR5-8000 CL38', 229, tdp=10, kind='ram', vram=48, bw=0.064, ram_type='DDR5'),
    K('micron_ddr5_udimm', 'ram', 'Micron', 'Micron DDR5-5600 16GB UDIMM', 'Micron DDR5 16GB', 2022, '16 GB UDIMM, DDR5-5600 CL46, 1.1 V', 45, tdp=5, kind='ram', vram=16, bw=0.0448, ram_type='DDR5'),
    K('samsung_ddr5_udimm', 'ram', 'Samsung', 'Samsung DDR5-5600 32GB UDIMM', 'Samsung DDR5 32GB', 2022, '32 GB UDIMM, DDR5-5600 CL46, 1.1 V', 85, tdp=6, kind='ram', vram=32, bw=0.0448, ram_type='DDR5'),
    K('skhynix_ddr5_udimm', 'ram', 'SK hynix', 'SK hynix DDR5-5600 16GB UDIMM', 'SK hynix DDR5 16GB', 2022, '16 GB UDIMM, DDR5-5600 CL46', 42, tdp=5, kind='ram', vram=16, bw=0.0448, ram_type='DDR5'),
    K('cm_vengeance_ddr4', 'ram', 'Corsair', 'Corsair Vengeance LPX DDR4-3200 32GB', 'Vengeance LPX 32GB', 2019, '32 GB kit (2x16), DDR4-3200 CL16', 65, tdp=8, kind='ram', vram=32, bw=0.0256, ram_type='DDR4'),
    K('kingston_beast_ddr4', 'ram', 'Kingston', 'Kingston FURY Beast DDR4-3600 32GB', 'FURY Beast DDR4 32GB', 2022, '32 GB kit (2x16), DDR4-3600 CL18', 75, tdp=8, kind='ram', vram=32, bw=0.0288, ram_type='DDR4'),
    K('gskill_trident_ddr4', 'ram', 'G.Skill', 'G.Skill Trident Z RGB DDR4-4000 32GB', 'Trident Z RGB DDR4', 2019, '32 GB kit (2x16), DDR4-4000 CL18, RGB', 149, tdp=10, kind='ram', vram=32, bw=0.032, ram_type='DDR4'),
    K('samsung_ddr4_udimm', 'ram', 'Samsung', 'Samsung DDR4-3200 16GB UDIMM', 'Samsung DDR4 16GB', 2020, '16 GB UDIMM, DDR4-3200 CL22', 35, tdp=4, kind='ram', vram=16, bw=0.0256, ram_type='DDR4'),
    K('nnddr4_32', 'ram', 'No-name', 'No-name DDR4 32GB 2666 kit', 'No-name DDR4 32GB', 2023, '32 GB kit (2x16), DDR4-2666 CL19, no brand', 48, tdp=8, kind='ram', vram=32, bw=0.0213, ram_type='DDR4'),
    K('kingston_ddr3', 'ram', 'Kingston', 'Kingston HyperX Savage DDR3-1866 16GB', 'HyperX DDR3-1866', 2014, '16 GB kit (2x8), DDR3-1866 CL9', 60, tdp=8, kind='ram', vram=16, bw=0.0149, ram_type='DDR3'),
    K('nnddr3_16', 'ram', 'No-name', 'No-name DDR3 16GB 1600 kit', 'No-name DDR3 16GB', 2020, '16 GB kit (2x8), DDR3-1600 CL11', 25, tdp=7, kind='ram', vram=16, bw=0.0128, ram_type='DDR3'),
    K('corsair_xms2', 'ram', 'Corsair', 'Corsair XMS2 DDR2-800 4GB', 'Corsair XMS2 4GB', 2006, '4 GB kit (2x2), DDR2-800 CL5', 80, tdp=6, kind='ram', vram=4, bw=0.0064, ram_type='DDR2'),
    K('nnddr2_2', 'ram', 'No-name', 'No-name DDR2 2GB 800', 'No-name DDR2 2GB', 2008, '2 GB DDR2-800 CL6, 240 pin', 10, tdp=4, kind='ram', vram=2, bw=0.0064, ram_type='DDR2'),
    K('micron_ddr1', 'ram', 'Micron', 'Micron DDR-400 1GB', 'Micron DDR-400 1GB', 2004, '1 GB DDR-400 CL3, 184 pin', 40, tdp=4, kind='ram', vram=1, bw=0.0032, ram_type='DDR'),
    K('samsung_rdimm_128', 'ram', 'Samsung', 'Samsung 128GB DDR5-5600 RDIMM', 'Samsung RDIMM 128GB', 2022, '128 GB DDR5-5600 ECC RDIMM, 3DS', 1200, tdp=15, kind='ram', vram=128, bw=0.0448, ram_type='DDR5'),
    K('skhynix_rdimm_256', 'ram', 'SK hynix', 'SK hynix 256GB DDR5-6400 RDIMM', 'SK hynix RDIMM 256GB', 2024, '256 GB DDR5-6400 ECC RDIMM, 3DS', 2600, tdp=18, kind='ram', vram=256, bw=0.0512, ram_type='DDR5'),
    K('micron_rdimm_256', 'ram', 'Micron', 'Micron 256GB DDR5-6400 RDIMM', 'Micron RDIMM 256GB', 2024, '256 GB DDR5-6400 ECC RDIMM, 3DS', 2500, tdp=18, kind='ram', vram=256, bw=0.0512, ram_type='DDR5'),
    K('samsung_ddr4_rdimm', 'ram', 'Samsung', 'Samsung 64GB DDR4-3200 RDIMM', 'Samsung RDIMM 64GB', 2020, '64 GB DDR4-3200 ECC RDIMM', 300, tdp=10, kind='ram', vram=64, bw=0.0256, ram_type='DDR4'),
    K('skhynix_ddr4_lrdimm', 'ram', 'SK hynix', 'SK hynix 128GB DDR4-3200 LRDIMM', 'SK hynix LRDIMM 128GB', 2021, '128 GB DDR4-3200 ECC LRDIMM', 900, tdp=14, kind='ram', vram=128, bw=0.0256, ram_type='DDR4'),
    K('nn_rdimm_64', 'ram', 'No-name', 'No-name 64GB DDR4-3200 RDIMM', 'No-name RDIMM 64GB', 2022, '64 GB DDR4-3200 ECC RDIMM, server pull', 180, tdp=10, kind='ram', vram=64, bw=0.0256, ram_type='DDR4'),
    K('skhynix_mrdimm_128', 'ram', 'SK hynix', 'SK hynix 128GB DDR5 MRDIMM 8800', 'SK hynix MRDIMM 128GB', 2025, '128 GB DDR5 MRDIMM 8800, multiplexed ranks', 3900, tdp=20, kind='ram', vram=128, bw=0.1408, ram_type='DDR5'),
    K('micron_mrdimm_256', 'ram', 'Micron', 'Micron 256GB DDR5 MRDIMM 8800', 'Micron MRDIMM 256GB', 2025, '256 GB DDR5 MRDIMM 8800, multiplexed ranks', 6500, tdp=25, kind='ram', vram=256, bw=0.1408, ram_type='DDR5'),
    K('skhynix_hbm3e_36', 'ram', 'SK hynix', 'SK hynix HBM3E 36GB stack', 'SK hynix HBM3E 36GB', 2024, '36 GB HBM3E stack, 12-high, 1.2 TB/s', 450, tdp=15, kind='ram', vram=36, bw=1.2, ram_type='HBM3E'),
    K('samsung_hbm3e_36', 'ram', 'Samsung', 'Samsung HBM3E 36GB stack', 'Samsung HBM3E 36GB', 2025, '36 GB HBM3E stack, 12-high, 1.2 TB/s', 430, tdp=15, kind='ram', vram=36, bw=1.2, ram_type='HBM3E'),
    K('micron_hbm3e_36', 'ram', 'Micron', 'Micron HBM3E 36GB stack', 'Micron HBM3E 36GB', 2025, '36 GB HBM3E stack, 12-high, 1.2 TB/s', 420, tdp=15, kind='ram', vram=36, bw=1.2, ram_type='HBM3E'),
    K('skhynix_hbm4_48', 'ram', 'SK hynix', 'SK hynix HBM4 48GB stack', 'SK hynix HBM4 48GB', 2026, '48 GB HBM4 stack, 16-high, 2.8 TB/s', 900, tdp=18, kind='ram', vram=48, bw=2.8, ram_type='HBM4'),
    K('samsung_hbm4_36', 'ram', 'Samsung', 'Samsung HBM4 36GB stack', 'Samsung HBM4 36GB', 2026, '36 GB HBM4 stack, 12-high, 3.3 TB/s', 800, tdp=16, kind='ram', vram=36, bw=3.3, ram_type='HBM4'),
    K('skhynix_hbm4e_48', 'ram', 'SK hynix', 'SK hynix HBM4E 48GB stack', 'SK hynix HBM4E 48GB', 2026, '48 GB HBM4E stack, 3.6 TB/s, sampling', 1100, tdp=20, kind='ram', vram=48, bw=3.6, ram_type='HBM4E'),
    K('intel_optane_200', 'ram', 'Intel', 'Intel Optane PMem 200 128GB', 'Optane PMem 200', 2020, '128 GB Optane persistent memory, DDR4 slot', 1600, tdp=15, kind='ram', vram=128, bw=0.0256, ram_type='DDR4'),
    K('intel_optane_300', 'ram', 'Intel', 'Intel Optane PMem 300 256GB', 'Optane PMem 300', 2022, '256 GB Optane persistent memory, DDR5 slot', 3000, tdp=18, kind='ram', vram=256, bw=0.0512, ram_type='DDR5'),
    K('samsung_cxl_256', 'ram', 'Samsung', 'Samsung CXL 2.0 memory expander 256GB', 'Samsung CXL 256GB', 2023, '256 GB CXL 2.0 E3.S, PCIe 5.0 x8', 2200, tdp=15, kind='ram', vram=256, bw=0.064, ram_type='CXL'),
    K('skhynix_socamm2_192', 'ram', 'SK hynix', 'SK hynix SOCAMM2 192GB', 'SK hynix SOCAMM2 192GB', 2026, '192 GB LPDDR5X SOCAMM2, 256-bit', 900, tdp=12, kind='ram', vram=192, bw=0.273, ram_type='LPDDR5X'),
    K('micron_socamm2_256', 'ram', 'Micron', 'Micron SOCAMM2 256GB', 'Micron SOCAMM2 256GB', 2026, '256 GB LPDDR5X SOCAMM2, 256-bit', 1200, tdp=15, kind='ram', vram=256, bw=0.273, ram_type='LPDDR5X'),
]
GPU_CATALOG += [
    K('samsung_990pro', 'storage', 'Samsung', 'Samsung 990 PRO 4TB', 'Samsung 990 PRO 4TB', 2023, '4 TB NVMe PCIe 4.0, 7450 MB/s, 2400 TBW', 299, tdp=8, kind='storage', storage_tb=4),
    K('samsung_9100pro', 'storage', 'Samsung', 'Samsung 9100 PRO 4TB', 'Samsung 9100 PRO 4TB', 2025, '4 TB NVMe PCIe 5.0, 14800 MB/s, 4800 TBW', 499, tdp=10, kind='storage', storage_tb=4),
    K('samsung_pm1743', 'storage', 'Samsung', 'Samsung PM1743 15.36TB', 'Samsung PM1743 15TB', 2022, '15.36 TB NVMe PCIe 5.0 U.2, 13000 MB/s', 3200, tdp=15, kind='storage', storage_tb=15.36),
    K('samsung_pm9a3', 'storage', 'Samsung', 'Samsung PM9A3 7.68TB', 'Samsung PM9A3 7.7TB', 2021, '7.68 TB NVMe PCIe 4.0 U.2, 6900 MB/s', 1100, tdp=12, kind='storage', storage_tb=7.68),
    K('wd_sn850x', 'storage', 'Western Digital', 'WD Black SN850X 4TB', 'WD Black SN850X', 2022, '4 TB NVMe PCIe 4.0, 7300 MB/s, gaming', 299, tdp=8, kind='storage', storage_tb=4),
    K('wd_sn8100', 'storage', 'Western Digital', 'WD Black SN8100 4TB', 'WD Black SN8100', 2025, '4 TB NVMe PCIe 5.0, 14900 MB/s', 499, tdp=10, kind='storage', storage_tb=4),
    K('wd_sn861', 'storage', 'Western Digital', 'WD Ultrastar DC SN861 8TB', 'Ultrastar SN861 8TB', 2024, '8 TB NVMe PCIe 5.0 U.2, 13000 MB/s', 1800, tdp=15, kind='storage', storage_tb=8),
    K('crucial_t705', 'storage', 'Crucial', 'Crucial T705 4TB', 'Crucial T705 4TB', 2024, '4 TB NVMe PCIe 5.0, 14500 MB/s, 2400 TBW', 459, tdp=10, kind='storage', storage_tb=4),
    K('crucial_t710', 'storage', 'Crucial', 'Crucial T710 4TB', 'Crucial T710 4TB', 2025, '4 TB NVMe PCIe 5.0, 14900 MB/s', 529, tdp=10, kind='storage', storage_tb=4),
    K('micron_9550', 'storage', 'Micron', 'Micron 9550 7.68TB', 'Micron 9550 7.7TB', 2025, '7.68 TB NVMe PCIe 5.0 U.2, 14000 MB/s', 1900, tdp=15, kind='storage', storage_tb=7.68),
    K('micron_9400pro', 'storage', 'Micron', 'Micron 9400 PRO 30.72TB', 'Micron 9400 PRO 30TB', 2023, '30.72 TB NVMe PCIe 4.0 U.2, 7000 MB/s', 5500, tdp=20, kind='storage', storage_tb=30.72),
    K('kioxia_cm7', 'storage', 'Kioxia', 'Kioxia CM7-R 15.36TB', 'Kioxia CM7 15TB', 2022, '15.36 TB NVMe PCIe 5.0, 14000 MB/s', 3300, tdp=15, kind='storage', storage_tb=15.36),
    K('kioxia_cd8', 'storage', 'Kioxia', 'Kioxia CD8 7.68TB', 'Kioxia CD8 7.7TB', 2021, '7.68 TB NVMe PCIe 4.0, 7200 MB/s', 1400, tdp=12, kind='storage', storage_tb=7.68),
    K('solidigm_p5336', 'storage', 'Solidigm', 'Solidigm D5-P5336 61.44TB', 'Solidigm P5336 61TB', 2023, '61.44 TB QLC NVMe PCIe 4.0 U.2', 7000, tdp=25, kind='storage', storage_tb=61.44),
    K('solidigm_p5520', 'storage', 'Solidigm', 'Solidigm D7-P5520 15.36TB', 'Solidigm P5520 15TB', 2022, '15.36 TB NVMe PCIe 4.0 U.2, 7000 MB/s', 3000, tdp=15, kind='storage', storage_tb=15.36),
    K('skhynix_p41', 'storage', 'SK hynix', 'SK hynix Platinum P41 2TB', 'SK hynix P41 2TB', 2022, '2 TB NVMe PCIe 4.0, 7000 MB/s', 149, tdp=7, kind='storage', storage_tb=2),
    K('skhynix_pe8110', 'storage', 'SK hynix', 'SK hynix PE8110 16TB', 'SK hynix PE8110 16TB', 2022, '16 TB NVMe PCIe 4.0 E1.S, enterprise', 2800, tdp=15, kind='storage', storage_tb=16),
    K('intel_905p', 'storage', 'Intel', 'Intel Optane SSD 905P 960GB', 'Optane 905P 960GB', 2018, '960 GB NVMe PCIe 3.0, 3D XPoint, 2600 MB/s', 599, tdp=12, kind='storage', storage_tb=0.96),
    K('intel_p5800x', 'storage', 'Intel', 'Intel Optane DC P5800X 3.2TB', 'Optane P5800X 3.2TB', 2021, '3.2 TB NVMe PCIe 4.0, 3D XPoint, 7.4 PBW', 3500, tdp=15, kind='storage', storage_tb=3.2),
    K('seagate_exosm36', 'storage', 'Seagate', 'Seagate Exos M 36TB', 'Seagate Exos M 36TB', 2025, '36 TB HDD SATA, HAMR, 7200 rpm', 699, tdp=10, kind='storage', storage_tb=36),
    K('seagate_exosx24', 'storage', 'Seagate', 'Seagate Exos X24 24TB', 'Seagate Exos X24', 2023, '24 TB HDD SATA, CMR, 7200 rpm', 399, tdp=9, kind='storage', storage_tb=24),
    K('wd_hc590', 'storage', 'Western Digital', 'WD Ultrastar DC HC590 26TB', 'Ultrastar HC590 26TB', 2024, '26 TB HDD SATA, CMR, 7200 rpm', 449, tdp=9, kind='storage', storage_tb=26),
    K('toshiba_mg10', 'storage', 'Toshiba', 'Toshiba MG10 20TB', 'Toshiba MG10 20TB', 2022, '20 TB HDD SATA, CMR, 7200 rpm', 320, tdp=8, kind='storage', storage_tb=20),
    K('toshiba_mg11', 'storage', 'Toshiba', 'Toshiba MG11 24TB', 'Toshiba MG11 24TB', 2024, '24 TB HDD SATA, CMR, 7200 rpm', 420, tdp=9, kind='storage', storage_tb=24),
    K('samsung_870evo', 'storage', 'Samsung', 'Samsung 870 EVO 4TB', 'Samsung 870 EVO 4TB', 2021, '4 TB SATA SSD, 560 MB/s', 249, tdp=5, kind='storage', storage_tb=4),
    K('crucial_mx500', 'storage', 'Crucial', 'Crucial MX500 2TB', 'Crucial MX500 2TB', 2018, '2 TB SATA SSD, 560 MB/s', 119, tdp=4, kind='storage', storage_tb=2),
    K('nn_nvme2tb', 'storage', 'No-name', 'No-name 2TB NVMe', 'No-name 2TB NVMe', 2023, '2 TB NVMe PCIe 3.0, label 3500 MB/s, real 1800', 79, tdp=8, kind='storage', storage_tb=2),
    K('nn_sata512', 'storage', 'No-name', 'No-name 512GB SATA SSD', 'No-name 512GB SSD', 2022, '512 GB SATA SSD, 500 MB/s, QLC', 25, tdp=4, kind='storage', storage_tb=0.512),
    K('nn_hdd4tb', 'storage', 'No-name', 'No-name 4TB HDD', 'No-name 4TB HDD', 2021, '4 TB HDD SATA, 5400 rpm, refurb', 55, tdp=8, kind='storage', storage_tb=4),
    K('nn_hdd16tb', 'storage', 'No-name', 'No-name 16TB HDD (server pull)', 'No-name 16TB HDD', 2023, '16 TB HDD SATA, white label, server pull', 160, tdp=9, kind='storage', storage_tb=16),
    K('nn_ssd8tb', 'storage', 'No-name', 'No-name 8TB SATA SSD', 'No-name 8TB SSD', 2024, '8 TB SATA SSD, QLC, 550 MB/s', 220, tdp=6, kind='storage', storage_tb=8),
    K('ibm_lto9', 'storage', 'IBM', 'IBM LTO-9 tape cartridge 18TB', 'LTO-9 tape 18TB', 2021, '18 TB LTO-9 tape cartridge, 400 MB/s', 120, tdp=0, kind='storage', storage_tb=18),
    K('ibm_lto10', 'storage', 'IBM', 'IBM LTO-10 tape cartridge 30TB', 'LTO-10 tape 30TB', 2025, '30 TB LTO-10 tape cartridge', 180, tdp=0, kind='storage', storage_tb=30),
    K('ibm_ts1170', 'storage', 'IBM', 'IBM TS1170 tape drive', 'IBM TS1170', 2024, 'LTO-9 tape drive, 400 MB/s, 2U', 12000, tdp=30, kind='storage', storage_tb=0),
]
GPU_CATALOG += [
    K('corsair_hx1500i', 'infra', 'Corsair', 'Corsair HX1500i', 'Corsair HX1500i', 2022, 'ATX 3.0, 1500 W, 80+ Platinum, fully modular', 399, tdp=0, kind='psu', psu_w=1500),
    K('corsair_ax1600i', 'infra', 'Corsair', 'Corsair AX1600i', 'Corsair AX1600i', 2018, 'ATX, 1600 W, 80+ Titanium, digital', 599, tdp=0, kind='psu', psu_w=1600),
    K('seasonic_tx1600', 'infra', 'Seasonic', 'Seasonic PRIME TX-1600', 'Seasonic TX-1600', 2024, 'ATX 3.1, 1600 W, 80+ Titanium, 12V-2x6', 699, tdp=0, kind='psu', psu_w=1600),
    K('seasonic_px2200', 'infra', 'Seasonic', 'Seasonic PRIME PX-2200', 'Seasonic PX-2200', 2025, 'ATX 3.1, 2200 W, 80+ Platinum', 999, tdp=0, kind='psu', psu_w=2200),
    K('superflower_1300', 'infra', 'Super Flower', 'Super Flower Leadex VII XG 1300W', 'Leadex VII 1300W', 2023, 'ATX 3.0, 1300 W, 80+ Gold', 259, tdp=0, kind='psu', psu_w=1300),
    K('evga_1600t2', 'infra', 'EVGA', 'EVGA SuperNOVA 1600 T2', 'EVGA 1600 T2', 2018, 'ATX, 1600 W, 80+ Titanium', 599, tdp=0, kind='psu', psu_w=1600),
    K('bequiet_dpp13', 'infra', 'be quiet!', 'be quiet! Dark Power Pro 13 1600W', 'Dark Power Pro 13', 2023, 'ATX 3.0, 1600 W, 80+ Titanium', 549, tdp=0, kind='psu', psu_w=1600),
    K('delta_3000w', 'infra', 'Delta', 'Delta DPS-3000AB-11', 'Delta 3000W', 2022, '2U server PSU, 3000 W, 80+ Titanium, 200-240 V', 899, tdp=0, kind='psu', psu_w=3000),
    K('artesyn_3000w', 'infra', 'Artesyn', 'Artesyn iHP 3000W', 'Artesyn 3000W', 2021, 'rack PSU, 3000 W, 80+ Titanium', 999, tdp=0, kind='psu', psu_w=3000),
    K('hp_dps1600', 'infra', 'HP', 'HP DPS-1600AB server PSU', 'HP DPS-1600AB', 2018, '1U server PSU, 1600 W, 80+ Platinum', 250, tdp=0, kind='psu', psu_w=1600),
    K('nnpsu3000', 'infra', 'No-name', 'No-name 3000W mining PSU', 'No-name 3000W PSU', 2021, 'ATX, 3000 W label, real 1400 W, loud fan', 110, tdp=0, kind='psu', psu_w=1400),
    K('noctua_nhd15g2', 'infra', 'Noctua', 'Noctua NH-D15 G2', 'Noctua NH-D15 G2', 2024, 'dual tower air cooler, 2x 140 mm, 250 W', 150, tdp=6, kind='cool', cool_w=250),
    K('thermalright_pa120', 'infra', 'Thermalright', 'Thermalright Peerless Assassin 120 SE', 'Peerless Assassin 120', 2023, 'dual tower air cooler, 2x 120 mm, 220 W', 38, tdp=4, kind='cool', cool_w=220),
    K('arctic_lf3_420', 'infra', 'Arctic', 'Arctic Liquid Freezer III 420', 'Liquid Freezer III 420', 2024, '420 mm AIO, 350 W', 130, tdp=18, kind='cool', cool_w=350),
    K('corsair_titan360', 'infra', 'Corsair', 'Corsair iCUE LINK TITAN 360 RX RGB', 'TITAN 360 RX', 2024, '360 mm AIO, 300 W', 180, tdp=15, kind='cool', cool_w=300),
    K('ek_custom_loop', 'infra', 'EK', 'EK custom loop 3x480', 'EK custom loop 3x480', 2023, 'custom water loop, 3x 480 mm radiators, 1200 W', 1200, tdp=60, kind='cool', cool_w=1200),
    K('watercool_mora', 'infra', 'Watercool', 'Watercool MO-RA IV 420', 'MO-RA IV 420', 2024, 'external radiator, 4x 200 mm fans, 1000 W', 500, tdp=40, kind='cool', cool_w=1000),
    K('ln2_pot', 'infra', 'Generic', 'Liquid nitrogen pot', 'LN2 pot', 2020, 'CPU LN2 container, 300 W burst, 2 L per minute', 350, tdp=0, kind='cool', cool_w=300, note='extreme overclocking'),
    K('phase_change', 'infra', 'Generic', 'Custom phase change chiller', 'Phase change chiller', 2022, 'single stage compressor, -40 C, 400 W', 1500, tdp=120, kind='cool', cool_w=400),
    K('immersion_tank', 'infra', 'Generic', 'Rack immersion tank 28 kW', 'Immersion tank', 2024, 'immersion tank, 28 kW heat, dielectric fluid', 60000, tdp=200, kind='cool', cool_w=28000),
    K('vertiv_cdu', 'infra', 'Vertiv', 'Vertiv Liebert XDU 80 kW CDU', 'Vertiv XDU 80 kW', 2024, 'direct-to-chip CDU, 80 kW, 2U', 45000, tdp=400, kind='cool', cool_w=80000),
    K('coolit_chx', 'infra', 'CoolIT', 'CoolIT CHx2000 CDU', 'CoolIT CHx2000', 2024, 'in-rack CDU, 2 kW', 9000, tdp=50, kind='cool', cool_w=2000),
    K('crac_35kw', 'infra', 'Generic', 'Data center CRAC unit 35 kW', 'CRAC 35 kW', 2019, 'computer room air conditioner, 35 kW cooling', 30000, tdp=8000, kind='cool', cool_w=35000),
    K('desk_fan', 'infra', 'Generic', 'Desk fan 120 mm', 'Desk fan', 2020, '120 mm desk fan, good luck', 15, tdp=20, kind='cool', cool_w=50, note='not a real cooler'),
    K('open_window', 'infra', 'Generic', 'Open window', 'Open window', 2026, 'free cooling, outside air, depends on weather', 0, tdp=0, kind='cool', cool_w=1000, note='zero budget'),
    K('connectx7', 'infra', 'NVIDIA', 'NVIDIA ConnectX-7 400G', 'ConnectX-7 400G', 2022, '400G InfiniBand / Ethernet NIC, PCIe 5.0 x16', 3500, tdp=30, kind='net', net_gbs=400),
    K('connectx8', 'infra', 'NVIDIA', 'NVIDIA ConnectX-8 SuperNIC 800G', 'ConnectX-8 800G', 2024, '800G Ethernet NIC, PCIe 6.0 x16', 6500, tdp=40, kind='net', net_gbs=800),
    K('quantum2_qm9700', 'infra', 'NVIDIA', 'NVIDIA Quantum-2 QM9700 switch', 'Quantum-2 QM9700', 2022, '64x 400G InfiniBand switch, 1U', 45000, tdp=600, kind='net', net_gbs=25600),
    K('spectrum4_sn5600', 'infra', 'NVIDIA', 'NVIDIA Spectrum-4 SN5600 switch', 'Spectrum-4 SN5600', 2023, '64x 800G Ethernet switch, 1U', 60000, tdp=1200, kind='net', net_gbs=51200),
    K('arista_7800r3', 'infra', 'Arista', 'Arista 7800R3 modular switch', 'Arista 7800R3', 2021, 'up to 576x 100G or 144x 400G', 120000, tdp=6000, kind='net', net_gbs=57600),
    K('intel_e810', 'infra', 'Intel', 'Intel E810-CQDA2 100G NIC', 'Intel E810 100G', 2020, '2x 100G QSFP28, PCIe 4.0 x16', 800, tdp=20, kind='net', net_gbs=200),
    K('cx6dx', 'infra', 'NVIDIA', 'NVIDIA ConnectX-6 Dx 100G', 'ConnectX-6 Dx 100G', 2020, '2x 100G, PCIe 4.0', 900, tdp=20, kind='net', net_gbs=200),
    K('pensando_pollara', 'infra', 'AMD', 'AMD Pensando Pollara 400 AI NIC', 'Pollara 400', 2024, '400G AI NIC, PCIe 5.0', 4000, tdp=30, kind='net', net_gbs=400),
    K('mikrotik_crs520', 'infra', 'MikroTik', 'MikroTik CRS520-4XS-16XQ', 'MikroTik CRS520', 2024, '4x 100G + 16x 25G switch, RouterOS', 2500, tdp=90, kind='net', net_gbs=800),
    K('tp_link_be900', 'infra', 'TP-Link', 'TP-Link Archer BE900 WiFi 7 router', 'Archer BE900', 2024, 'WiFi 7, 1x 10G WAN, 4x 2.5G LAN', 599, tdp=30, kind='net', net_gbs=10),
    K('nn_10g_switch', 'infra', 'No-name', 'No-name 10G SFP+ switch', 'No-name 10G switch', 2022, '8x 10G SFP+, 1x 10G RJ45, unmanaged, loud fan', 120, tdp=40, kind='net', net_gbs=80),
    K('nn_100g_nic', 'infra', 'No-name', 'No-name 100G QSFP28 NIC', 'No-name 100G NIC', 2023, '100G QSFP28, Intel-chip clone', 250, tdp=18, kind='net', net_gbs=100),
    K('apc_rack42', 'infra', 'APC', 'APC NetShelter SX 42U rack', 'APC NetShelter 42U', 2018, '42U rack, 1200 mm deep, 1360 kg load', 2500, tdp=0, kind='rack'),
    K('nn_rack42', 'infra', 'No-name', 'No-name 42U open frame rack', 'No-name 42U rack', 2020, '42U open frame rack, flat pack from China', 250, tdp=0, kind='rack'),
    K('apc_ups15k', 'infra', 'APC', 'APC Smart-UPS RT 15000VA', 'APC Smart-UPS 15kVA', 2020, '15 kVA online UPS, 8 min at full load', 9000, tdp=600, kind='rack'),
    K('eaton_9px20k', 'infra', 'Eaton', 'Eaton 9PX 20 kVA', 'Eaton 9PX 20kVA', 2021, '20 kVA online UPS, Li-ion', 16000, tdp=800, kind='rack'),
    K('pdu_32a', 'infra', 'APC', 'APC Rack PDU 2G 32A metered', 'Rack PDU 32A', 2021, '1U metered PDU, 32 A, 7.4 kW max', 900, tdp=0, kind='rack'),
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
    rows = []
    for i in range(0, len(CAT_ORDER), 2):
        rows.append([btn(CAT_ICON[c] + ' ' + t['cat_' + c], 'rig:cat:' + c) for c in CAT_ORDER[i:i + 2]])
    for g in items[page * PER_PAGE:(page + 1) * PER_PAGE]:
        label = '➕ ' + g['short']
        if g['vram'] > 0:
            label += ' · ' + fmt_mem(g['vram'])
        elif g.get('storage_tb'):
            label += ' · ' + fmt_storage(g['storage_tb'])
        rows.append([btn(label, 'rig:add:' + g['id'])])
    if pages > 1:
        nav = []
        if page > 0:
            nav.append(btn('◀', f'rig:page:{page - 1}'))
        if page < pages - 1:
            nav.append(btn('▶', f'rig:page:{page + 1}'))
        if nav:
            rows.append(nav)
    rows.append([btn(t['btn_random'], 'rig:random')])
    rows.append([btn(t['btn_sub'], 'rig:sub'), btn(t['btn_clear'], 'rig:clear')])
    rows.append([btn(t['btn_menu'], 'menu:home')])
    return rows


def gpu_line(g, cnt):
    if g.get('spec'):
        return esc(f'x{cnt} {g["name"]} - {g["spec"]}')
    if g['vram'] > 0:
        mem = fmt_mem(g['vram']) + ' ' + g['mem']
    else:
        mem = g['mem'] + ' (n/d)'
    parts = [mem]
    bw = fmt_bw(g['bw'])
    if bw:
        parts.append(bw)
    parts.append(f'{g["tdp"]:.0f} W' if g['tdp'] < 10000 else fmt_power(g['tdp']))
    return esc(f'x{cnt} {g["name"]} - ' + ', '.join(parts))


def rig_totals(build):
    entries = []
    tot = {'cnt': 0, 'acc': 0, 'cpu': 0, 'board': 0, 'ram': 0, 'vram': 0.0, 'bw': 0.0, 'tdp': 0.0, 'price': 0.0, 'tf': 0.0, 'storage': 0.0, 'psu': 0.0, 'cool': 0.0, 'net': 0.0}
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
        kind = g.get('kind', 'gpu')
        tot['cnt'] += cnt
        if kind == 'gpu':
            tot['acc'] += cnt
        elif kind == 'cpu':
            tot['cpu'] += cnt
        elif kind == 'board':
            tot['board'] += cnt
        elif kind == 'ram':
            tot['ram'] += cnt
        tot['vram'] += g['vram'] * cnt
        tot['bw'] += g['bw'] * cnt
        tot['tdp'] += g['tdp'] * cnt
        tot['price'] += g['price'] * cnt
        tot['tf'] += g['tflops'] * cnt
        tot['storage'] += g.get('storage_tb', 0) * cnt
        tot['psu'] += g.get('psu_w', 0) * cnt
        tot['cool'] += g.get('cool_w', 0) * cnt
        tot['net'] += g.get('net_gbs', 0) * cnt
    return entries, tot


def random_build(uid):
    rng = random.Random(str(uid) + ':' + str(time.time()))
    items = GPU_CATALOG
    gpu_cats = ('consumer', 'datacenter', 'amdintel', 'aichips', 'noname')
    gpus = [g for g in items if g.get('kind') == 'gpu' and g['cat'] in gpu_cats]
    boards = [g for g in items if g.get('kind') == 'board']
    cpus = [g for g in items if g.get('kind') == 'cpu']
    rams = [g for g in items if g.get('kind') == 'ram']
    disko = [g for g in items if g.get('kind') == 'storage']
    psus = [g for g in items if g.get('kind') == 'psu']
    cools = [g for g in items if g.get('kind') == 'cool']
    nets = [g for g in items if g.get('kind') == 'net']
    build = {}

    def add(gid, n=1):
        if gid:
            build[gid] = min(PER_MODEL_LIMIT, build.get(gid, 0) + n)

    style = rng.choice(['game', 'game', 'ai', 'ai', 'server', 'retro', 'mining'])
    if style == 'game':
        gpu_pool = [g for g in gpus if g['cat'] == 'consumer']
        board_pool = [b for b in boards if not b.get('server') and b.get('socket') in ('AM5', 'LGA1851', 'LGA1700', 'AM4')]
    elif style in ('ai', 'server'):
        gpu_pool = [g for g in gpus if g['cat'] in ('datacenter', 'aichips') and g['tdp'] <= 1800]
        board_pool = [b for b in boards if b.get('server')]
    elif style == 'mining':
        gpu_pool = [g for g in gpus if g['cat'] == 'noname']
        board_pool = [b for b in boards if b.get('server') or 'X99' in b['name'] or 'mining' in b.get('note', '')]
    else:
        gpu_pool = [g for g in gpus if g['cat'] == 'noname' or g['year'] <= 2010]
        board_pool = [b for b in boards if not b.get('server') or b.get('year', 2020) <= 2016]
    if not gpu_pool:
        gpu_pool = gpus
    if not board_pool:
        board_pool = boards
    board = rng.choice(board_pool)
    add(board['id'])
    cpu_pool = [c for c in cpus if c.get('socket') == board.get('socket')] or cpus
    cpu = rng.choice(cpu_pool)
    add(cpu['id'], 2 if board.get('dual') and style in ('ai', 'server') else 1)
    ram_pool = [r for r in rams if r.get('ram_type') in str(board.get('ram_type', '')).split(',')] or rams
    ram = rng.choice(ram_pool)
    if style in ('ai', 'server'):
        add(ram['id'], rng.randint(4, 16))
    else:
        add(ram['id'], rng.randint(1, 4))
    gpu = rng.choice(gpu_pool)
    if style in ('ai', 'server'):
        add(gpu['id'], rng.randint(2, 6))
    elif style == 'mining':
        add(gpu['id'], rng.randint(4, 12))
    else:
        add(gpu['id'], rng.randint(1, 2))
    add(rng.choice(disko)['id'], rng.randint(1, 2))
    if nets and rng.random() < 0.75:
        add(rng.choice(nets)['id'])
    tot = rig_totals(build)[1]
    psu = None
    cool = None
    if psus and tot['tdp'] > 0:
        strong = [p for p in psus if p.get('psu_w', 0) >= tot['tdp']]
        psu = rng.choice(strong) if strong else max(psus, key=lambda p: p.get('psu_w', 0))
        need = max(1, int((tot['tdp'] * 1.1) // max(1, psu.get('psu_w', 1))) + 1)
        add(psu['id'], min(12, need))
    if cools and tot['tdp'] > 0:
        good = [c for c in cools if c.get('cool_w', 0) >= tot['tdp']]
        cool = rng.choice(good) if good else max(cools, key=lambda c: c.get('cool_w', 0))
        need = max(1, int((tot['tdp'] * 1.1) // max(1, cool.get('cool_w', 1))) + 1)
        add(cool['id'], min(12, need))
    for _ in range(40):
        tot = rig_totals(build)[1]
        if psu and tot['psu'] < tot['tdp'] and build.get(psu['id'], 0) < PER_MODEL_LIMIT:
            add(psu['id'], 1)
        if cool and tot['cool'] < tot['tdp'] and build.get(cool['id'], 0) < PER_MODEL_LIMIT:
            add(cool['id'], 1)
    return build


def rig_code(uid, entries):
    key = str(uid) + ':' + ','.join(sorted(f'{g["id"]}x{c}' for g, c in entries))
    return 'NP-RIG-' + hashlib.sha1(key.encode('utf-8')).hexdigest()[:4].upper()


def rig_checks(lang, entries, tot):
    t = T[lang]
    out = []
    socks = sorted({g['socket'] for g, _ in entries if g.get('kind') == 'cpu' and g.get('socket')})
    board_socks = sorted({g['socket'] for g, _ in entries if g.get('kind') == 'board' and g.get('socket')})
    board_ram = set()
    for g, _ in entries:
        if g.get('kind') == 'board':
            for part in str(g.get('ram_type', '')).split(','):
                if part.strip():
                    board_ram.add(part.strip())
    ram_in_build = sorted({g['ram_type'] for g, _ in entries if g.get('kind') == 'ram' and g.get('ram_type')})
    if socks and board_socks:
        if set(socks) & set(board_socks):
            out.append('✅ ' + t['chk_socket_ok'].format(cpu=', '.join(socks), board=', '.join(board_socks)))
        else:
            out.append('⚠️ ' + t['chk_socket_bad'].format(cpu=', '.join(socks), board=', '.join(board_socks)))
    if ram_in_build and board_ram:
        if set(ram_in_build) & board_ram:
            out.append('✅ ' + t['chk_ram_ok'].format(kind=', '.join(sorted(set(ram_in_build) & board_ram))))
        else:
            out.append('⚠️ ' + t['chk_ram_bad'].format(ram=', '.join(ram_in_build), board=', '.join(sorted(board_ram))))
    if tot['tdp'] > 0:
        if tot['psu'] <= 0:
            out.append('⚠️ ' + t['chk_psu_none'].format(need=fmt_power(tot['tdp'])))
        elif tot['tdp'] > tot['psu']:
            out.append('⚠️ ' + t['chk_psu_bad'].format(need=fmt_power(tot['tdp']), have=fmt_power(tot['psu'])))
        else:
            out.append('✅ ' + t['chk_psu_ok'].format(need=fmt_power(tot['tdp']), have=fmt_power(tot['psu'])))
        if tot['cool'] <= 0:
            out.append('⚠️ ' + t['chk_cool_none'].format(need=fmt_power(tot['tdp'])))
        elif tot['cool'] < tot['tdp']:
            out.append('⚠️ ' + t['chk_cool_bad'].format(need=fmt_power(tot['tdp']), have=fmt_power(tot['cool'])))
        else:
            out.append('✅ ' + t['chk_cool_ok'].format(need=fmt_power(tot['tdp']), have=fmt_power(tot['cool'])))
    return out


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
        if tot['acc'] > 0:
            out.append(f'• {t["tot_acc"]}: {tot["acc"]}')
        if tot['cpu'] > 0:
            out.append(f'• {t["tot_cpu"]}: {tot["cpu"]}')
        if tot['board'] > 0:
            out.append(f'• {t["tot_board"]}: {tot["board"]}')
        if tot['ram'] > 0:
            out.append(f'• {t["tot_ram"]}: {tot["ram"]}')
        if tot['vram'] > 0:
            out.append(f'• {t["tot_mem"]}: {fmt_mem(tot["vram"])}')
        if tot['bw'] > 0:
            out.append(f'• {t["tot_bw"]}: {fmt_bw(tot["bw"])}')
        if tot['storage'] > 0:
            out.append(f'• {t["tot_storage"]}: {fmt_storage(tot["storage"])}')
        if tot['psu'] > 0:
            out.append(f'• {t["tot_psu"]}: {fmt_power(tot["psu"])}')
        if tot['cool'] > 0:
            out.append(f'• {t["tot_cool"]}: {fmt_power(tot["cool"])}')
        if tot['net'] > 0:
            out.append(f'• {t["tot_net"]}: {tot["net"]:.0f} Gb/s')
        out.append(f'• {t["tot_power"]}: {fmt_power(tot["tdp"])}')
        out.append(f'• {t["tot_price"]}: {fmt_price(tot["price"])}')
        if tot['tf'] > 0:
            out.append(f'• {t["tot_tf"]}: {fmt_compute(tot["tf"])}')
        checks = rig_checks(lang, entries, tot)
        if checks:
            out.append('')
            out.append(f'<b>{t["rig_checks"]}:</b>')
            out.extend(checks)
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
        elif op == 'random':
            build.clear()
            build.update(random_build(cid))
            toast = t['random_done']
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
        check(len(GPU_CATALOG) >= 650, 'catalog size')
        for cat in CAT_ORDER:
            check(any(g['cat'] == cat for g in GPU_CATALOG), 'cat ' + cat)
        for gid in ('gf256', 'gtx480', 'gtx1080ti', 'rtx5090', 'rtxpro6000', 'v100', 'h100', 'h200', 'b200', 'b300', 'gb300', 'rubin', 'rubincpx', 'mi300x', 'mi355x', 'mi455x', 'gaudi3', 'tpuironwood', 'tpu8i', 'trainium3', 'wse3', 'wse3t', 'sn40l', 'sn50', 'groqchip', 'groq3', 'blackhole', 'maia300'):
            check(gid in GPU_BY_ID, 'gpu ' + gid)
        for gid in ('voodoo1', 'mtts80', 'lisuan7g106', 'p106', 'cmp170hx', 'nn4090mod', 'ascend910c', 'ascend950dt', 'mxc600', 'ppu810e', 'kunlunp800', 'sohu', 'i4004', 'i9_14900k', 'ultra9_285k', 'ryzen_9800x3d', 'ryzen_9950x3d2', 'epyc_9996', 'epyc_9965', 'tr_9995wx', 'apple_m5_max', 'sd_x2_ee', 'ibm_power11', 'loongson_3c6000', 'asus_x870e_e', 'supermicro_h13ssl', 'nn_sp7', 'nnx99', 'intel_birchstream_ap', 'gskill_ck_9600', 'skhynix_rdimm_256', 'skhynix_hbm4_48', 'micron_mrdimm_256', 'corsair_xms2', 'samsung_9100pro', 'solidigm_p5336', 'seagate_exosm36', 'ibm_lto10', 'seasonic_px2200', 'delta_3000w', 'vertiv_cdu', 'connectx8', 'spectrum4_sn5600', 'apc_ups15k'):
            check(gid in GPU_BY_ID, 'hw ' + gid)
        check(len([g for g in GPU_CATALOG if g.get('kind') == 'cpu']) >= 120, 'cpu count')
        check(len([g for g in GPU_CATALOG if g.get('kind') == 'gpu']) >= 300, 'gpu count')
        check(len([g for g in GPU_CATALOG if g.get('kind') == 'board']) >= 60, 'board count')
        check(len([g for g in GPU_CATALOG if g.get('kind') == 'ram']) >= 40, 'ram count')
        cpusocks = {g.get('socket') for g in GPU_CATALOG if g.get('kind') == 'cpu'}
        ramtypes = {g.get('ram_type') for g in GPU_CATALOG if g.get('kind') == 'ram'}
        for g in GPU_CATALOG:
            if g.get('kind') == 'board':
                check(g.get('socket') in cpusocks, 'board socket ' + g['id'])
                check(any(t in ramtypes for t in str(g.get('ram_type', '')).split(',')), 'board ram ' + g['id'])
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
        for k in ('rig:cat:consumer', 'rig:cat:datacenter', 'rig:cat:aichips', 'rig:cat:amdintel', 'rig:cat:noname', 'rig:cat:cpus', 'rig:cat:boards', 'rig:cat:ram', 'rig:cat:storage', 'rig:cat:infra', 'rig:add:gf256', 'rig:sub', 'rig:clear', 'rig:random', 'menu:home', 'rig:page:1'):
            check(k in keys, 'rig kb ' + k)

        def page_of(gid):
            items = [g for g in GPU_CATALOG if g['cat'] == GPU_BY_ID[gid]['cat']]
            idx = [g['id'] for g in items].index(gid)
            return idx // PER_PAGE, (len(items) + PER_PAGE - 1) // PER_PAGE

        api.reset()
        cb('rig:page:1')
        pg, total_pg = page_of('gf256')
        check(f'стр. 2/{total_pg}' in api.last_text() and pg == 0, 'rig page 2')
        for cat, word, sample in (('noname', 'Ноунеймы', 'voodoo1'), ('cpus', 'Процессоры', 'i9_14900k'), ('boards', 'Материнские платы', 'asus_x870e_e'), ('ram', 'Оперативная память', 'cm_dom_ddr5'), ('storage', 'Диски', 'samsung_9100pro'), ('infra', 'Питание', 'seasonic_tx1600')):
            cb('rig:cat:' + cat)
            check(word in api.last_text(), 'cat text ' + cat)
            pg, total_pg = page_of(sample)
            cb(f'rig:page:{pg}')
            check('rig:add:' + sample in flat(api.last_kb()), 'cat add ' + sample)
        api.reset()
        cb('rig:cat:datacenter')
        keys = flat(api.last_kb())
        check('rig:add:h100' in keys or any(k.startswith('rig:add:') for k in keys), 'rig dc kb')
        check('Дата-центр' in api.last_text() and 'стр. 1/' in api.last_text(), 'rig dc text')
        for gid in ('b300', 'b300', 'rubin'):
            pg, total_pg = page_of(gid)
            cb('rig:cat:datacenter')
            cb(f'rig:page:{pg}')
            check('rig:add:' + gid in flat(api.last_kb()), 'dc page ' + gid)
            cb('rig:add:' + gid)
        txt = api.last_text()
        check(state['users']['42']['build'] == {'b300': 2, 'rubin': 1}, 'build counts')
        for s in ('x2 NVIDIA B300 HGX', 'x1 NVIDIA Rubin', '864 GB', '35.20 TB/s', '4.00 kW', '$150,000', '8.50 PFLOPS', 'NP-RIG-', '.nullpoint.internal', 'Проверка сборки', 'БП не выбран', 'охлаждение не выбрано'):
            check(s in txt, 'rig totals ' + s)
        check('+1' in str(api.last_answer().get('text', '')), 'add toast')

        for gid in ('wse3', 'groq3'):
            cb('rig:cat:aichips')
            pg, total_pg = page_of(gid)
            cb(f'rig:page:{pg}')
            check('rig:add:' + gid in flat(api.last_kb()), 'ai page ' + gid)
            cb('rig:add:' + gid)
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

        api.reset()
        state['users']['42']['build'] = {'ryzen_9950x3d': 1, 'asus_x870e_e': 1, 'cm_dom_ddr5': 2, 'rtx5090': 2}
        save_state(state)
        cb('rig:add:samsung_9100pro')
        txt = api.last_text()
        for s in ('x1 AMD Ryzen 9 9950X3D', 'x1 ASUS ROG Strix X870E-E', 'x2 Corsair Dominator Titanium DDR5-8000 48GB', 'x1 Samsung 9100 PRO 4TB', 'сокет AM5 совпадает', 'память DDR5 подходит', '160 GB', '4.00 TB', 'накопители', 'БП не выбран', 'охлаждение не выбрано'):
            check(s in txt, 'pc build ' + s)
        cb('rig:add:seasonic_tx1600')
        check('БП хватает' in api.last_text(), 'psu enough')
        cb('rig:add:vertiv_cdu')
        check('охлаждение справляется' in api.last_text(), 'cooling enough')
        state['users']['42']['build'] = {'i9_14900k': 1, 'asus_x870e_e': 1, 'corsair_xms2': 1}
        cb('rig:clear')
        cb('rig:add:i9_14900k')
        cb('rig:add:asus_x870e_e')
        cb('rig:add:corsair_xms2')
        txt = api.last_text()
        check('сокет не совпадает' in txt and 'LGA1700' in txt and 'AM5' in txt, 'socket mismatch')
        check('память не подходит' in txt and 'DDR2' in txt and 'DDR5' in txt, 'ram mismatch')
        cb('rig:clear')
        cb('rig:random')
        u42 = state['users']['42']
        ents, tt = rig_totals(u42['build'])
        kinds = {g.get('kind') for g, _ in ents}
        for need in ('cpu', 'board', 'ram', 'storage', 'psu', 'cool'):
            check(need in kinds, 'random has ' + need)
        check(all(not c.startswith('⚠️') for c in rig_checks('ru', ents, tt)), 'random checks green')
        check('Случайная сборка' in str(api.last_answer().get('text', '')) and 'Проверка сборки' in api.last_text(), 'random toast')
        cb('rig:clear')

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
