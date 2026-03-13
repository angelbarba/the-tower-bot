# -*- coding: utf-8 -*-
import warnings
warnings.filterwarnings('ignore')
import threading
import msvcrt
from android_device import AndroidDevice
from time import sleep
import math
from datetime import datetime
import csv
import os
import re
import numpy as np
from PIL import Image
import easyocr
import pytesseract

pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

_reader = None
def get_reader():
    global _reader
    if _reader is None:
        _reader = easyocr.Reader(['en'], gpu=False, verbose=False)
    return _reader

device = AndroidDevice('emulator-5554')
app_package = 'com.TechTreeGames.TheTower'

TAB_ATTACK  = (90,  1245)
TAB_DEFENSE = (270, 1245)
TAB_UTILITY = (450, 1245)

BUTTONS = [(300,940),(600,940),(300,1075),(600,1075)]

PRICE_REGIONS = [
    (170, 920, 350, 970),
    (500, 920, 695, 970),
    (170, 1055, 350, 1110),
    (500, 1055, 695, 1110),
]

BG_REGIONS = [
    (180, 932, 220, 942),
    (510, 932, 550, 942),
    (180, 1067, 220, 1077),
    (510, 1067, 550, 1077),
]

WALLET_REGION = (0, 20, 260, 70)

RECLAMAR = (95, 590)
RETRY = (198, 978)
NUEVA_VENTAJA = (362, 41)
VENTAJA_OP1 = (360, 248)
VENTAJA_OP2 = (360, 388)
VENTAJA_CERRAR = (624, 103)

LOG_FILE = 'ventajas_log.csv'
FIX_VERSION = 'v16'

cx, cy, orb_r = 360, 330, 150
ORBITA = [(int(cx + orb_r * math.cos(math.radians(a))), int(cy + orb_r * math.sin(math.radians(a)))) for a in range(0, 360, 45)]

ventajas_total = 0
ciclo = 0
pausado = False

def leer_teclado():
    global pausado
    while True:
        if msvcrt.kbhit():
            key = msvcrt.getch().decode('utf-8', errors='ignore').lower()
            if key == 'p':
                pausado = not pausado
                print('[{}] Bot {}'.format(datetime.now().strftime('%H:%M:%S'), 'PAUSADO' if pausado else 'REANUDADO'))
        sleep(0.1)

threading.Thread(target=leer_teclado, daemon=True).start()

OCR_FIXES = [
    (r'6n', 'on'), (r'6s', 'os'), (r'6on', 'on'),
    (r'fy ', ''), (r'yy ', ''), (r'ror ', ''), (r'fo\) ', ''), (r'fe\) ', ''), (r'vim \)\) ', ''),
    (r'dafho', 'dano'), (r'dajfio', 'dano'), (r'dafo\b', 'dano'), (r'dafio', 'dano'),
    (r'yes la torre', 'la torre'), (r'de yh, salud', 'de salud'), (r'de sy, salud', 'de salud'),
    (r'h% ty, ', ''), (r'\bv4 ', ''), (r'ee 4 oy, ', ''), (r'\bs g ', ''), (r'lay, ', ''),
    (r'\bis las muertes', 'las muertes'), (r'a hy distancia', 'a distancia'), (r'a hp distancia', 'a distancia'),
    (r'\bqg ', ''), (r'hy\. ', ''), (r'\biy ', ''), (r'a x1/', 'x1,'), (r'\bdario\b', 'dano'),
    (r'\bvs\s*$', ''), (r'f- pero', 'pero'), (r'= =', ''), (r'\(a\)', ''), (r'\(c\)', ''),
    (r'\(%\)', '%'), (r'rae\) ', ''), (r'fate ', ''), (r'\b9 ie 700 \(ate', ''),
    (r'my ', ''), (r'\bc\) ', ''), (r'\bq ', ''), (r'\bes ', ''), (r'x1/(\d+)', r'x1,\1'),
    (r'\s+', ' '),
]

BAD_KEYWORDS = [
    'empuje -70', 'fuerza de empuje', 'velocidad de jefe', 'salud de jefe -70',
    'muertes enemigas no dan dinero', 'muertes enemigas no dan',
    'regeneracion de salud de la torre y robavida tienen un -90',
    'robavida tienen un -90', 'salud maxima de torre = -60', 'salud maxima.*-60',
    'velocidad de los enemigos -40', 'velocidad de enemigos -40',
    'distancia reducido, pero dano de enemigos a distancia x3',
    'jefes tienen x8 de salud', 'kill don',
]

GOOD_KEYWORDS = [
    'oleadas requeridas', '% oleadas requeridas', 'velocidad de juego', 'todos los bonus de monedas',
    'bonus de monedas', 'salud maxima', 'defensa absoluta', 'porcentaje de defensa',
    'regeneracion de salud', 'torre dorada', 'mejora gratuita', 'probabilidad de mejora',
    'dano de los enemigos -50', 'enemigos -50,0', 'interes x1,5', 'inters x1,5',
]

def clean_text(text):
    text = text.encode('ascii', 'ignore').decode('ascii')
    text = re.sub(r'[|{}@\[\]\\*]', '', text)
    for pattern, replacement in OCR_FIXES:
        text = re.sub(pattern, replacement, text)
    return text.strip().lower()

def is_bad(text):
    return any(re.search(k, text) for k in BAD_KEYWORDS)

def is_good(text):
    return any(k in text for k in GOOD_KEYWORDS)

def clean_price_ocr(raw):
    raw = raw.strip()
    raw = re.sub(r'[|_\-\}\]\)]', '', raw)
    raw = re.sub(r'^[Mm][.\s]?[kK]$', 'Max', raw.strip())
    raw = re.sub(r'^[Mm][aA][xX]', 'Max', raw.strip())
    raw = re.sub(r'^[S5\$]\s+', '', raw)
    raw = re.sub(r'^[^0-9MmKk]*', '', raw)
    return raw.strip()

def parse_price(text):
    if not text:
        return None
    text = clean_price_ocr(text).upper()
    if not text or 'MAX' in text:
        return None
    text = re.sub(r'[^0-9KMkm,.]', '', text)
    text = text.replace(',', '.')
    if not text:
        return None
    try:
        if 'M' in text:
            return float(text.replace('M', '')) * 1_000_000
        elif 'K' in text:
            return float(text.replace('K', '')) * 1_000
        else:
            return float(text)
    except:
        return None

def get_price_ocr(cap, region):
    crop = cap.crop(region)
    w, h = crop.size
    crop = crop.resize((w*4, h*4), Image.LANCZOS)
    arr = np.array(crop)
    results = get_reader().readtext(arr, allowlist='0123456789.,KkMm$ ', detail=0)
    return results[0] if results else ''

def get_wallet(cap):
    region = cap.crop(WALLET_REGION)
    w, h = region.size
    region = region.resize((w*4, h*4), Image.LANCZOS)
    arr = np.array(region)
    results = get_reader().readtext(arr, allowlist='0123456789.,KkMm$ ', detail=0)
    raw = results[0] if results else ''
    return parse_price(raw)

def calc_clicks(cap):
    arr = np.array(cap)
    prices = []
    for region, bg in zip(PRICE_REGIONS, BG_REGIONS):
        active = is_active_btn(arr, bg)
        if not active:
            continue
        raw = get_price_ocr(cap, region)
        price = parse_price(raw)
        if price:
            prices.append(price)

    if not prices:
        return 1

    wallet = get_wallet(cap)
    if not wallet:
        return 1

    menor = min(prices)
    cant = len(prices)
    clicks = min(10, max(1, int(wallet / menor / cant)))

    print('[{}] Billetera={:.0f} | Menor={:.0f} | Mejoras={} | Clicks={}'.format(
        datetime.now().strftime('%H:%M:%S'), wallet, menor, cant, clicks))

    return clicks

def is_active_btn(arr, bg):
    zone = arr[bg[1]:bg[3], bg[0]:bg[2]]
    if zone.size == 0:
        return False
    r_mean = zone[:,:,0].mean()
    b_mean = zone[:,:,2].mean()
    return b_mean > r_mean + 20

def is_game_over(cap):
    return False

def tap_upgrades_sorted(cap, tab_name, clicks=1):
    arr = np.array(cap)
    prices = []
    for btn, region, bg in zip(BUTTONS, PRICE_REGIONS, BG_REGIONS):
        active = is_active_btn(arr, bg)
        if not active:
            prices.append((None, btn, 'Max'))
            continue
        raw = get_price_ocr(cap, region)
        price = parse_price(raw)
        cleaned = clean_price_ocr(raw) if raw else '?'
        prices.append((price, btn, cleaned))

    available = sorted([(p,b,r) for p,b,r in prices if p is not None], key=lambda x: x[0])
    maxed = [(p,b,r) for p,b,r in prices if p is None]
    order = available + maxed

    for p, btn, raw in order:
        for _ in range(clicks):
            device.tap_xy(*btn)
            sleep(0.05)

def tap_orbita():
    for x, y in ORBITA:
        device.tap_xy(x, y)

def get_color_name(pixel):
    r, g, b = pixel[0], pixel[1], pixel[2]
    if g > r and g > b and g > 20:
        return 'verde'
    elif b > r and b > g and b > 30:
        return 'azul'
    else:
        return 'otro'

def is_nueva_ventaja(cap):
    region = cap.crop((150, 20, 570, 65))
    text = pytesseract.image_to_string(region, config='--psm 7').strip().lower()
    return 'ventaja' in text or 'nueva' in text

def log_ventaja(op1_color, op1_text, op2_color, op2_text, elegida, motivo):
    with open(LOG_FILE, 'a', newline='', encoding='utf-8') as f:
        csv.writer(f).writerow([datetime.now().strftime('%Y-%m-%d %H:%M:%S'), op1_color, op1_text, op2_color, op2_text, elegida, motivo, FIX_VERSION])

def handle_ventaja(cap):
    global ventajas_total
    p1 = cap.getpixel(VENTAJA_OP1)
    p2 = cap.getpixel(VENTAJA_OP2)
    color1 = get_color_name(p1)
    color2 = get_color_name(p2)
    raw1 = pytesseract.image_to_string(cap.crop((80,190,650,310)), config='--psm 6').strip().replace('\n',' ')
    raw2 = pytesseract.image_to_string(cap.crop((80,330,650,450)), config='--psm 6').strip().replace('\n',' ')
    text1 = clean_text(raw1)
    text2 = clean_text(raw2)
    bad1, bad2 = is_bad(text1), is_bad(text2)
    good1, good2 = is_good(text1), is_good(text2)
    if color1 == 'verde':
        elegida, motivo = 1, 'verde'
    elif color2 == 'verde':
        elegida, motivo = 2, 'verde'
    elif bad1 and not bad2:
        elegida, motivo = 2, 'evitar_mala_op1'
    elif bad2 and not bad1:
        elegida, motivo = 1, 'evitar_mala_op2'
    elif good1 and not good2:
        elegida, motivo = 1, 'buena_op1'
    elif good2 and not good1:
        elegida, motivo = 2, 'buena_op2'
    elif 'velocidad' in text2 and 'velocidad' not in text1:
        elegida, motivo = 2, 'velocidad'
    else:
        elegida, motivo = 1, 'default'
    ventajas_total += 1
    print('[{}] VENTAJA #{} -> Op{} [{}] | Op1: {} | Op2: {}'.format(
        datetime.now().strftime('%H:%M:%S'), ventajas_total, elegida, motivo, text1[:35], text2[:35]))
    device.tap_xy(*(VENTAJA_OP1 if elegida == 1 else VENTAJA_OP2))
    log_ventaja(color1, text1, color2, text2, elegida, motivo)
    sleep(0.5)
    device.tap_xy(*VENTAJA_CERRAR)
    sleep(0.5)

if not os.path.exists(LOG_FILE):
    with open(LOG_FILE, 'w', newline='', encoding='utf-8') as f:
        csv.writer(f).writerow(['timestamp','opcion1_color','opcion1_texto','opcion2_color','opcion2_texto','elegida','motivo','fix_version'])

print('='*50)
print(' The Tower Bot [{}] iniciado'.format(FIX_VERSION))
print(' P = pausar/reanudar | Ctrl+C = salir')
print(' {}'.format(datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
print('='*50)

while True:
    if pausado:
        sleep(0.5)
        continue

    try:
        package = device.get_top_activity_package()
        if package != app_package:
            print('[!] App no detectada, esperando...')
            sleep(3)
            continue

        cap = device.capture()
        if cap is None:
            sleep(1)
            continue

        if is_game_over(cap):
            ciclo = 0
            print('[{}] Game Over - nueva partida'.format(datetime.now().strftime('%H:%M:%S')))
            device.tap_xy(*RETRY)
            sleep(4)
            continue

        if is_nueva_ventaja(cap):
            device.tap_xy(*NUEVA_VENTAJA)
            sleep(0.8)
            cap2 = device.capture()
            if cap2:
                handle_ventaja(cap2)

        device.tap_xy(*RECLAMAR)

        # Ataque: ya abierto por defecto
        cap = device.capture()
        if cap:
            clicks = calc_clicks(cap)
            tap_upgrades_sorted(cap, 'ataque', clicks)

        # Defensa
        if not is_game_over(device.capture()):
            device.tap_xy(*TAB_DEFENSE)
            sleep(0.5)
            cap = device.capture()
        if cap:
            clicks = calc_clicks(cap)
            tap_upgrades_sorted(cap, 'defensa', clicks)

        # Utilidad
        if not is_game_over(device.capture()):
            device.tap_xy(*TAB_UTILITY)
            sleep(0.5)
            cap = device.capture()
        if cap:
            clicks = calc_clicks(cap)
            tap_upgrades_sorted(cap, 'utilidad', clicks)

        # Volver a ataque para el proximo ciclo
        device.tap_xy(*TAB_ATTACK)
        sleep(0.3)

        tap_orbita()
        ciclo += 1
        sleep(3)

    except KeyboardInterrupt:
        print('\n[!] Bot detenido')
        break
    except Exception as e:
        print('[ERR] {}'.format(e))
        sleep(2)