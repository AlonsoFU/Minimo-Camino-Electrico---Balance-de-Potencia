"""Mínimo camino eléctrico con la red de PowerFactory: Dijkstra desde cada troncal (mismo subsistema, desempate
alfabético), con X o |Z| referidas a 220 kV, en cuatro variantes: Referido, Ref + trafo troncal (TT), Ref + misma
subestación (MS) y Ref + todos los trafos en 0 (TO). Compara contra PN2604 y contra el mismo método con los datos del ENT."""
import math, collections, networkx as nx
exec(open('red_pf.py').read().split("if __name__")[0])
H = pd.read_pickle('homolog2.pkl').set_index('barra')
E = pd.read_pickle(DATOS / 'criterios_ev.pkl').set_index('barra')
# resultados del ENT por barra: los escribe referido/matriz_ent.py en datos/resultados_por_barra.csv (misma base de barras)
ENT = pd.read_csv(DATOS / 'resultados_por_barra.csv', index_col='barra', encoding='utf-8-sig').rename(columns={
    'ENT Actual': 'Hoy (módulo)', 'ENT Referido X': 'Referido (X)', 'ENT Referido |Z|': 'Referido (|Z|)',
    'ENT Ref+Sub X': 'Ref+Sub (X)', 'ENT Ref+Sub |Z|': 'Ref+Sub (|Z|)'})
precio = dict(zip(E.PN2604, E.precio_PN2604))
# MW por barra del Balance vigente (hoja 05, Cons + Perd), solo filas vigentes en el mes del balance: inyección (Gx) +
# retiro (Bfact) en valor absoluto, sin Tx
from config import balance_mes
_b, FIJACION, MES_BALANCE = balance_mes()
MW = _b[_b.tipo != 'Tx'].assign(mw=lambda d: d.mw.abs()).groupby('barra').mw.sum().to_dict()
TRON = sorted(set(E.PN2604)); sub_tr = {t: E.subsistema.get(t, 'S1') for t in TRON}
# zonas (barras Zonas y bloques): la troncal debe estar en la misma zona que la barra
_Z = pd.read_excel(INSUMOS / 'barras Zonas y bloques 1.xlsm', sheet_name='Zonas en BD').iloc[:, :3]
_Z.columns = ['Barra', 'kv', 'zona']; _Z = _Z.dropna(); _zd = {(str(b).strip(), int(k)): z for b, k, z in zip(_Z.Barra, _Z.kv, _Z.zona)}
def zona(b):
    m_ = __import__('re').match(r'^(.*?)_*(\d{3})$', b)
    return _zd.get((m_.group(1).rstrip('_'), int(m_.group(2)))) if m_ else None
zona_tr = {t: zona(t) for t in TRON}
UB = pd.read_pickle('ubicacion_final.pkl').set_index('barra')
nodo = {b: n for b, n in UB.nodo.items() if isinstance(n, (str, tuple))}   # ubicación final (topología + nombre acotado)
# tramos con identidad de trafo y subestación
TRAMOS['id'] = TRAMOS.clase + '|' + TRAMOS.nombre
_grupo = collections.defaultdict(collections.Counter)
for k in BAR.k:
    s = sub_de.get(k)
    if s: _grupo[raiz(k)][s] += 1
def sub_nodo(n):
    """sitio del nodo eléctrico: el que más se repite entre las barras que lo forman"""
    c = _grupo.get(n); return c.most_common(1)[0][0] if c else None
subs_tr = collections.defaultdict(set)
for r in TRAMOS[TRAMOS.clase != 'linea'].itertuples():
    for n in (r.na, r.nb):
        s = sub_nodo(n)
        if s: subs_tr[r.id].add(s)
toca_tr = collections.defaultdict(set)
for r in TRAMOS[TRAMOS.clase != 'linea'].itertuples():
    for n in (r.na, r.nb):
        toca_tr[r.id].add(n)
def grafo(modo, cero=frozenset()):
    """aristas agregadas por par de nodos: paralelos 1/Xeq (X) o en complejo (|Z|)"""
    acc = collections.defaultdict(complex)
    for r in TRAMOS.itertuples():
        if modo == 'A': x, rr = r.X_ohm_propio, 0.0          # método actual: Ω de cada tramo sin referir (trafos al lado de alta)
        else: x, rr = (0.0, 0.0) if r.id in cero else (r.X220, r.R220 if modo == 'Z' else 0.0)
        z = complex(rr, x); k = (r.na, r.nb) if r.na < r.nb else (r.nb, r.na)
        acc[k] = complex(math.inf) if acc[k] == complex(math.inf) else acc[k]
        acc[k] += (1 / z) if abs(z) > 1e-12 else complex(math.inf)
    G = nx.Graph()
    for (a, b), y in acc.items(): G.add_edge(a, b, w=0.0 if math.isinf(y.real) else (abs(1 / y) if modo == 'Z' else (1 / y).imag))
    return G
def correr(modo, regla, radio=None, usar_zona=False):
    dist = {}
    base = grafo(modo) if regla == 'ref' else (grafo(modo, frozenset(TRAMOS[TRAMOS.clase != 'linea'].id)) if regla == 'TO' else None)
    for t in TRON:
        nt = nodo.get(t)
        if nt is None: continue
        if regla in ('ref', 'TO'): G = base
        else:
            st = sub_nodo(nt)
            tt = {i for i, ns in toca_tr.items() if nt in ns}
            cero = tt if (regla == 'TT' or st is None) else tt | {i for i, ss in subs_tr.items() if st in ss}
            G = grafo(modo, frozenset(cero))
        if nt not in G: continue
        dist[t] = nx.single_source_dijkstra_path_length(G, nt, weight='w')
    res = {}
    for b in E.index:
        nb = nodo.get(b)
        if nb is None: continue
        zb = zona(b) if usar_zona else None
        op = [(round(d[nb], 9), t) for t, d in dist.items() if sub_tr[t] == E.subsistema[b] and nb in d and (zb is None or zona_tr[t] is None or zona_tr[t] == zb)]
        if radio:   # sector geográfico: solo troncales a <= radio km de la barra (si no hay ninguna, se deja libre)
            dentro = [o for o in op if km(src(b), o[1]) <= radio]
            op = dentro or op
        if op: res[b] = min(op)[1]
    return pd.Series(res)
# métricas contra PN2604
cdf = pd.read_excel(INSUMOS / 'conversor_coordenadas_Nodos.xlsx', sheet_name=0, header=None)
cdf.columns = cdf.iloc[3].values; cdf = cdf.iloc[4:]
coord = {r['BarraFacturación']: (float(r['Latitud']), float(r['Longitud'])) for _, r in cdf[['BarraFacturación', 'Latitud', 'Longitud']].dropna().iterrows()}
def km(a, b):
    if a not in coord or b not in coord: return math.nan
    la1, lo1 = map(math.radians, coord[a]); la2, lo2 = map(math.radians, coord[b])
    return 2 * 6371 * math.asin(math.sqrt(math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2))
def src(b): return b if b in coord else (E.sustituta.get(b) or b)
PN = E.PN2604
def metr(a, ref=PN, solo=None):
    a = a.dropna(); comun = a.index.intersection(ref.dropna().index)
    if solo is not None: comun = comun.intersection(solo)
    a = a[comun]; r_ = ref[comun]
    ch = a[a != r_]; mm = sum(abs(precio.get(ch[b], 0) - precio.get(r_[b], 0)) * MW.get(b, 0) for b in ch.index) / 1000
    dk = pd.Series({b: km(src(b), ch[b]) - km(src(b), r_[b]) for b in ch.index}, dtype=float)
    k100 = pd.Series({b: km(src(b), a[b]) for b in a.index}, dtype=float)
    return {'barras con resultado': len(a), 'distintas a PN2604': len(ch), 'MM$/mes': round(mm), 'más cerca': int((dk < 0).sum()), 'más lejos': int((dk > 0).sum()), '>100 km': int((k100 > 100).sum()),
            'Δ 50–100 km más cerca': int(dk.between(-100, -50, inclusive='left').sum()), 'Δ 50–100 km más lejos': int(dk.between(50, 100, inclusive='right').sum()),
            'Δ >100 km más cerca': int((dk < -100).sum()), 'Δ >100 km más lejos': int((dk > 100).sum())}
if __name__ == '__main__':
    out, S = [], {}
    for modo in ['X', 'Z']:
        for regla in ['ref', 'TT', 'MS', 'TO']:
            S[(modo, regla)] = correr(modo, regla)
    S[('A', 'ref')] = correr('A', 'ref')
    comunes = S[('X', 'ref')].dropna().index
    alta = comunes.intersection(UB[UB.como.str.startswith(('topología', 'ancla'))].index)
    nom = {'ref': 'Referido', 'TT': 'Ref + trafo troncal', 'MS': 'Ref + misma subestación', 'TO': 'Ref + todos los trafos'}
    for conj, cn in [(comunes, 'barras con resultado en PF'), (alta, 'solo ubicadas por topología')]:
        for c in ['Hoy (módulo)', 'Referido (X)', 'Referido (|Z|)', 'Ref+Sub (X)', 'Ref+Sub (|Z|)']:
            out.append({'Conjunto': cn, 'Fuente': 'ENT', 'Método': c, **metr(ENT[c].reindex(E.index), solo=conj)})
        for (modo, regla), s in S.items():
            out.append({'Conjunto': cn, 'Fuente': 'PowerFactory', 'Método': 'Actual, sin referir' if modo == 'A' else f'{nom[regla]}, {modo}', **metr(s, solo=conj)})
        out.append({'Conjunto': cn, 'Fuente': 'PN2604', 'Método': 'vigente', **metr(PN, solo=conj)})
    R = pd.DataFrame(out); pd.set_option('display.width', 220); print(R.to_string(index=False))
    pd.to_pickle({'R': R, 'S': S}, 'minimo_pf.pkl')
