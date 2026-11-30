"""Arma la red de PowerFactory (exportación DPL) como grafo: nodos = barras eléctricas (acoplamientos cerrados
fusionados), tramos = líneas y trafos en servicio con X referida a 220 kV (y R, para |Z|)."""
import pandas as pd, numpy as np, os, glob
U = '/root/.claude/uploads/aef6561c-d05e-5d6f-b069-1de59162b42e/'
def leer(clave):
    f = sorted(glob.glob(U + f'*-{clave}.csv'), key=os.path.getmtime)[-1]
    d = pd.read_csv(f, sep=';', dtype=str, keep_default_na=False, encoding='utf-8', encoding_errors='replace')
    return d.apply(lambda s: s.str.strip())
num = lambda s: pd.to_numeric(s.str.replace(',', '.', regex=False), errors='coerce')
BAR, LIN, TR2, ACO = leer('barras'), leer('lineas'), leer('trafos2'), leer('acoplamientos')
try: TR3 = leer('trafos3')
except IndexError: TR3 = None
BAR['kv'] = num(BAR.kv)
# --- unión de barras por acoplamientos cerrados
padre = {}
def raiz(x):
    padre.setdefault(x, x)
    while padre[x] != x: padre[x] = padre[padre[x]]; x = padre[x]
    return x
def unir(a, b):
    ra, rb = raiz(a), raiz(b)
    if ra != rb: padre[max(ra, rb)] = min(ra, rb)
for r in BAR.itertuples(): raiz((r.carpeta, r.barra))
ac = ACO[(ACO.cerrado == '1') & (ACO.fuera_de_servicio == '0') & (ACO.barra_a != '') & (ACO.barra_b != '')]
for r in ac.itertuples(): unir((r.carpeta_a, r.barra_a), (r.carpeta_b, r.barra_b))
kv_de = {(c, b): k for c, b, k in zip(BAR.carpeta, BAR.barra, BAR.kv)}
sub_de = {(c, b): (s or c) for c, b, s in zip(BAR.carpeta, BAR.barra, BAR.subestacion)}
# --- tramos
tr = []
L = LIN[(LIN.fuera_de_servicio == '0') & (LIN.barra_a != '') & (LIN.barra_b != '')].copy()
for c in ['kv', 'largo_km', 'circuitos_paralelo', 'R1_ohm', 'X1_ohm']: L[c] = num(L[c])
for r in L.itertuples():
    n = r.circuitos_paralelo if r.circuitos_paralelo and r.circuitos_paralelo > 0 else 1
    k = r.kv if r.kv and r.kv > 0 else kv_de.get((r.carpeta_a, r.barra_a))
    f = (220 / k) ** 2
    tr.append(('linea', r.linea, (r.carpeta_a, r.barra_a), (r.carpeta_b, r.barra_b), r.X1_ohm / n * f, r.R1_ohm / n * f, r.X1_ohm / n, k))
T = TR2[(TR2.fuera_de_servicio == '0') & (TR2.barra_at != '') & (TR2.barra_bt != '')].copy()
for c in ['mva', 'kv_at', 'uk_pct', 'pcu_kw', 'unidades_paralelo']: T[c] = num(T[c])
sin_dato_tr2 = 0
for r in T.itertuples():
    n = r.unidades_paralelo if r.unidades_paralelo and r.unidades_paralelo > 0 else 1
    if not (r.mva > 0 and r.uk_pct > 0): sin_dato_tr2 += 1; continue
    ur = (r.pcu_kw or 0) / (r.mva * 1000) * 100; ux = np.sqrt(max(r.uk_pct ** 2 - ur ** 2, 0))
    base = 220 ** 2 / r.mva / 100                       # Ω por % referido a 220 kV
    tr.append(('trafo2', r.trafo, (r.carpeta_at, r.barra_at), (r.carpeta_bt, r.barra_bt), ux * base / n, ur * base / n, ux / 100 * r.kv_at ** 2 / r.mva / n, r.kv_at))
if TR3 is not None:
    for c in ['mva_at', 'mva_mt', 'mva_bt', 'uk_at_mt_pct', 'uk_mt_bt_pct', 'uk_bt_at_pct', 'pcu_at_mt_kw', 'pcu_mt_bt_kw', 'pcu_bt_at_kw', 'unidades_paralelo', 'kv_at']: TR3[c] = num(TR3[c])
    for r in TR3[(TR3.fuera_de_servicio == '0')].itertuples():
        n = r.unidades_paralelo if r.unidades_paralelo and r.unidades_paralelo > 0 else 1
        # uk de cada par referida a una base común (100 MVA): uk_ij * 100 / min(S_i, S_j) (convención habitual)
        s = {'at': r.mva_at, 'mt': r.mva_mt, 'bt': r.mva_bt}
        if not all(v and v > 0 for v in s.values()): continue
        x = {('at', 'mt'): r.uk_at_mt_pct * 100 / min(s['at'], s['mt']), ('mt', 'bt'): r.uk_mt_bt_pct * 100 / min(s['mt'], s['bt']), ('bt', 'at'): r.uk_bt_at_pct * 100 / min(s['bt'], s['at'])}
        xa = (x[('at', 'mt')] + x[('bt', 'at')] - x[('mt', 'bt')]) / 2; xm = (x[('at', 'mt')] + x[('mt', 'bt')] - x[('bt', 'at')]) / 2; xb = (x[('mt', 'bt')] + x[('bt', 'at')] - x[('at', 'mt')]) / 2
        centro = ('_estrella_', r.trafo + '|' + r.carpeta); base = 220 ** 2 / 100 / 100
        for lado, xx, cb in [('at', xa, (r.carpeta_at, r.barra_at)), ('mt', xm, (r.carpeta_mt, r.barra_mt)), ('bt', xb, (r.carpeta_bt, r.barra_bt))]:
            if cb[1]: tr.append(('trafo3', r.trafo, centro, cb, max(xx, 0) * base / n, 0.0, np.nan, r.kv_at))
TRAMOS = pd.DataFrame(tr, columns=['clase', 'nombre', 'a', 'b', 'X220', 'R220', 'X_ohm_propio', 'kv'])
TRAMOS['na'] = TRAMOS.a.map(lambda x: raiz(x) if x[0] != '_estrella_' else x); TRAMOS['nb'] = TRAMOS.b.map(lambda x: raiz(x) if x[0] != '_estrella_' else x)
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
