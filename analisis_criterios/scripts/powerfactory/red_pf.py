"""Arma la red de PowerFactory (exportación DPL) como grafo: nodos = barras eléctricas (acoplamientos cerrados
fusionados), tramos = líneas y trafos en servicio con X referida a 220 kV (y R, para |Z|)."""
import pandas as pd, numpy as np, os, glob, math
exec(open('config.py').read())
def leer(clave):
    f = sorted(glob.glob(str(EXPORT_DIR / f'*{clave}.csv')), key=os.path.getmtime)[-1]   # el más reciente
    d = pd.read_csv(f, sep=';', dtype=str, keep_default_na=False, encoding='utf-8', encoding_errors='replace')
    return d.apply(lambda s: s.str.strip())
num = lambda s: pd.to_numeric(s.str.replace(',', '.', regex=False), errors='coerce')
BAR, LIN, TR2, ACO = leer('barras'), leer('lineas'), leer('trafos2'), leer('acoplamientos')
try: TR3 = leer('trafos3')
except IndexError: TR3 = None
BAR['kv'] = num(BAR.kv)
TIENE_RUTA = 'ruta' in BAR.columns and (BAR.ruta != '').all()
def clave(c, b, r=''):
    """identificador único de una barra: su ruta completa si la exportación la trae; si no, (carpeta, barra)"""
    return r if (TIENE_RUTA and r) else (c, b)
BAR['k'] = [clave(c, b, r) for c, b, r in zip(BAR.carpeta, BAR.barra, BAR.ruta if 'ruta' in BAR.columns else [''] * len(BAR))]
def col(d, c): return d[c] if c in d.columns else pd.Series([''] * len(d), index=d.index)
# --- unión de barras por acoplamientos cerrados
padre = {}
def raiz(x):
    padre.setdefault(x, x)
    while padre[x] != x: padre[x] = padre[padre[x]]; x = padre[x]
    return x
def unir(a, b):
    ra, rb = raiz(a), raiz(b)
    if ra != rb: padre[max(ra, rb)] = min(ra, rb)
for k in BAR.k: raiz(k)
ac = ACO[(ACO.cerrado == '1') & (ACO.fuera_de_servicio == '0') & (ACO.barra_a != '') & (ACO.barra_b != '')]
for ca_, ba_, ra_, cb_, bb_, rb_ in zip(ac.carpeta_a, ac.barra_a, col(ac, 'ruta_a'), ac.carpeta_b, ac.barra_b, col(ac, 'ruta_b')): unir(clave(ca_, ba_, ra_), clave(cb_, bb_, rb_))
kv_de = dict(zip(BAR.k, BAR.kv)); carpeta_de = dict(zip(BAR.k, BAR.carpeta)); nombre_de = dict(zip(BAR.k, BAR.barra))
import re as _re
def _sitio(ruta, s):
    """instalación de la barra: el ElmSite de su ruta si existe (agrupa las subestaciones de cada tensión); si no, su ElmSubstat"""
    # se devuelve la ruta hasta el sitio: hay sitios con el mismo nombre en distintas partes ("Single Busbar")
    m = _re.search(r'^(.*?\.ElmSite)\\', ruta or '')
    if m: return m.group(1)
    m = _re.search(r'^(.*?\.ElmSubstat)\\', ruta or '')
    return m.group(1) if m else (s or None)
sub_de = {k: _sitio(r, s) for k, r, s in zip(BAR.k, BAR.ruta if 'ruta' in BAR.columns else [''] * len(BAR), BAR.subestacion)}
# --- tramos
tr = []
L = LIN[(LIN.fuera_de_servicio == '0') & (LIN.barra_a != '') & (LIN.barra_b != '')].copy()
for c in ['kv', 'largo_km', 'circuitos_paralelo', 'R1_ohm', 'X1_ohm']: L[c] = num(L[c])
L['ka'] = [clave(*x) for x in zip(L.carpeta_a, L.barra_a, col(L, 'ruta_a'))]; L['kb'] = [clave(*x) for x in zip(L.carpeta_b, L.barra_b, col(L, 'ruta_b'))]
for r in L.itertuples():
    n = r.circuitos_paralelo if r.circuitos_paralelo and r.circuitos_paralelo > 0 else 1
    k = r.kv if r.kv and r.kv > 0 else kv_de.get(r.ka)
    f = (220 / k) ** 2
    tr.append(('linea', r.linea, r.ka, r.kb, r.X1_ohm / n * f, r.R1_ohm / n * f, r.X1_ohm / n, k))
T = TR2[(TR2.fuera_de_servicio == '0') & (TR2.barra_at != '') & (TR2.barra_bt != '')].copy()
for c in ['mva', 'kv_at', 'uk_pct', 'pcu_kw', 'unidades_paralelo']: T[c] = num(T[c])
sin_dato_tr2 = 0
T['ka'] = [clave(*x) for x in zip(T.carpeta_at, T.barra_at, col(T, 'ruta_at'))]; T['kb'] = [clave(*x) for x in zip(T.carpeta_bt, T.barra_bt, col(T, 'ruta_bt'))]
for r in T.itertuples():
    n = r.unidades_paralelo if r.unidades_paralelo and r.unidades_paralelo > 0 else 1
    if not (r.mva > 0 and r.uk_pct > 0): sin_dato_tr2 += 1; continue
    ur = (r.pcu_kw or 0) / (r.mva * 1000) * 100; ux = np.sqrt(max(r.uk_pct ** 2 - ur ** 2, 0))
    base = 220 ** 2 / r.mva / 100                       # Ω por % referido a 220 kV
    tr.append(('trafo2', r.trafo, r.ka, r.kb, ux * base / n, ur * base / n, ux / 100 * r.kv_at ** 2 / r.mva / n, r.kv_at))
if TR3 is not None:
    for c in ['mva_at', 'mva_mt', 'mva_bt', 'uk_at_mt_pct', 'uk_mt_bt_pct', 'uk_bt_at_pct', 'pcu_at_mt_kw', 'pcu_mt_bt_kw', 'pcu_bt_at_kw', 'unidades_paralelo', 'kv_at', 'kv_mt', 'kv_bt']: TR3[c] = num(TR3[c])
    T3 = TR3[(TR3.fuera_de_servicio == '0')].copy()
    for lado in ('at', 'mt', 'bt'): T3['k' + lado] = [clave(*x) for x in zip(T3['carpeta_' + lado], T3['barra_' + lado], col(T3, 'ruta_' + lado))]
    for r in T3.itertuples():
        n = r.unidades_paralelo if r.unidades_paralelo and r.unidades_paralelo > 0 else 1
        # cada par de devanados como un tramo con su impedancia de cortocircuito (triángulo): uk y pérdidas del par,
        # sobre la potencia del par (la menor de las dos), llevadas a 100 MVA. Evita las ramas negativas de la estrella.
        s = {'at': r.mva_at, 'mt': r.mva_mt, 'bt': r.mva_bt}
        if not all(v and v > 0 for v in s.values()): continue
        cb = {'at': r.kat, 'mt': r.kmt, 'bt': r.kbt}
        for (i, j), uk, pcu in [(('at', 'mt'), r.uk_at_mt_pct, r.pcu_at_mt_kw), (('mt', 'bt'), r.uk_mt_bt_pct, r.pcu_mt_bt_kw), (('bt', 'at'), r.uk_bt_at_pct, r.pcu_bt_at_kw)]:
            if not (getattr(r, 'barra_' + i) and getattr(r, 'barra_' + j) and uk and uk > 0): continue
            sb = min(s[i], s[j]); ur = (pcu or 0) / (sb * 1000) * 100; ux = math.sqrt(max(uk ** 2 - ur ** 2, 0))
            base = 220 ** 2 / sb / 100
            kvh = max(getattr(r, 'kv_' + i) or 0, getattr(r, 'kv_' + j) or 0)      # Ω propios, referidos al lado de alta del par
            tr.append(('trafo3', r.trafo, cb[i], cb[j], ux * base / n, ur * base / n, ux / 100 * kvh ** 2 / sb / n, kvh))
TRAMOS = pd.DataFrame(tr, columns=['clase', 'nombre', 'a', 'b', 'X220', 'R220', 'X_ohm_propio', 'kv'])
TRAMOS['na'] = TRAMOS.a.map(raiz); TRAMOS['nb'] = TRAMOS.b.map(raiz)
TRAMOS = TRAMOS[TRAMOS.na != TRAMOS.nb]
if __name__ == '__main__':
    import networkx as nx
    print({k: len(v) for k, v in [('barras', BAR), ('lineas', LIN), ('trafos2', TR2), ('acoplamientos', ACO)]}, 'trafos3:', None if TR3 is None else len(TR3))
    print('acoplamientos cerrados en servicio:', len(ac), '| nodos eléctricos:', len({raiz(x) for x in padre}), '| tramos:', TRAMOS.clase.value_counts().to_dict(), '| trafos2 sin dato:', sin_dato_tr2)
    print('líneas con extremo sin barra:', ((LIN.barra_a == '') | (LIN.barra_b == '')).sum())
    G = nx.Graph(); G.add_edges_from(zip(TRAMOS.na, TRAMOS.nb))
    cc = sorted(nx.connected_components(G), key=len, reverse=True); print('componentes:', len(cc), [len(c) for c in cc[:6]])
    print(TRAMOS[TRAMOS.clase == 'trafo2'].X220.describe().round(2).to_dict())
    print(TRAMOS[TRAMOS.nombre.str.contains('Teno|TENO|Itahue|ITAHUE|Linares|LINARES', regex=True)][['clase', 'nombre', 'X220', 'X_ohm_propio', 'kv']].head(12).to_string())
