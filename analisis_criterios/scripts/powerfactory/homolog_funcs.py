import re, unicodedata, difflib, collections
import pandas as pd
def sin_tildes(s): return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')
RUIDO = r'\b(S/E|SE|SUBESTACION|CENTRAL|C\.T\.|CT|PLANTA|SECCIONADORA|MT|BT|AT|KV|BP\d*|BB\d*|BARRA|BARRAS|TERMINAL|N°\s*\d+|NO\s*\d+|C\d|SECCION)\b'
def norm_pf(s):
    s = sin_tildes(s).upper().replace('_', ' ')
    s = re.sub(r'\(\d+\)', ' ', s); s = re.sub(r'\d+([.,]\d+)?\s*KV', ' ', s); s = re.sub(RUIDO, ' ', s)
    s = re.sub(r"[^A-Z0-9. ]", ' ', s); s = re.sub(r'\b\d+([.,]\d+)?\b', ' ', s)
    return ' '.join(s.split())
def formas_pf(n):
    """compacto completo, con iniciales para todas las palabras menos la última, y solo palabras largas"""
    w = n.replace('.', ' ').split()
    if not w: return set()
    f = {''.join(w)}
    if len(w) > 1:
        f.add(''.join(x[0] for x in w[:-1]) + w[-1]); f.add(w[0][0] + ''.join(w[1:]))
        f.add(''.join(x for x in w if x not in ('LOS', 'LAS', 'LA', 'EL', 'DE', 'DEL', 'SAN', 'SANTA', 'NUEVA', 'NUEVO', 'ALTO', 'TAP')))
    return {x for x in f if x}
def obj_forma(b):
    m = re.match(r'^(.*?)_*(\d{3})$', b)
    base, kv = (m.group(1), int(m.group(2))) if m else (re.sub(r'_+\d*_?[A-Z]?$', '', b), None)
    base = sin_tildes(base).upper().replace('_', ' ').strip()
    return base.replace('.', '').replace(' ', ''), kv
KV = {13: (13.0, 13.2, 13.8, 12.5, 13.5), 12: (12.0, 12.5), 66: (66.0, 69.0), 23: (23.0, 22.0, 24.0), 15: (15.0, 14.8), 110: (110.0,), 220: (220.0,), 154: (154.0,), 500: (500.0,),
      44: (44.0,), 33: (33.0, 34.5), 100: (100.0,), 4: (4.16,), 2: (2.4,)}
def kv_ok(k, v): return True if k is None else any(abs(v - x) < 0.05 for x in KV.get(k, (float(k),)))
MT = (12, 13, 15, 20, 23)
def kv_pen(k, v):
    if kv_ok(k, v): return 0.0
    if k in MT and 11.5 <= v <= 24.5: return 0.05          # media tensión con otro valor nominal
    return None
