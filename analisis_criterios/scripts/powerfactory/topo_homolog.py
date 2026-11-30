"""Ubica las barras del ENT en la red PowerFactory por TOPOLOGÍA: se parte de las troncales y se avanza por las líneas
y trafos del ENT. El otro extremo de cada tramo se busca solo entre los vecinos eléctricos del nodo PF ya ubicado
(misma tensión para líneas; la tensión del otro lado para trafos), y entre esos se elige por nombre. Cada barra
recibe un voto por cada vecino ya ubicado."""
import sys, heapq, collections, difflib
sys.path.insert(0, '/home/user/balance-de-potencia-anual/src')
from minimo_camino.domain.minimo_camino import cargar_barras, cargar_lineas
exec(open('homolog_funcs.py').read())
exec(open('red_pf.py').read().split("if __name__")[0])
ENTX = '/home/user/balance-de-potencia-anual/data/minimo_camino/inputs/2025/pre/Ent2026.xlsx'
bE = cargar_barras(ENTX); lE = cargar_lineas(ENTX)
nomE = dict(zip(bE.N, bE.Barra.astype(str)))
lE = lE[lE['Operativa'] == 1].dropna(subset=['Barra A', 'Barra B'])
def kv_e(b):
    _, k = obj_forma(b); return k
GE = collections.defaultdict(set)
for a, b in zip(lE['Barra A'].astype(int), lE['Barra B'].astype(int)):
    na, nb = nomE.get(a), nomE.get(b)
    if na and nb and na != nb: GE[na].add(nb); GE[nb].add(na)
# --- red PF: vecinos por líneas (saltando nodos de paso) y por trafos
grupo = collections.defaultdict(list)
for k in BAR.k: grupo[raiz(k)].append(k)
kv_n = {n: collections.Counter(round(kv_de[k], 1) for k in ks if kv_de.get(k) == kv_de.get(k)).most_common(1)[0][0] if any(kv_de.get(k) == kv_de.get(k) for k in ks) else None for n, ks in grupo.items()}
adjL, adjT = collections.defaultdict(set), collections.defaultdict(set)
for c, a, b in zip(TRAMOS.clase, TRAMOS.na, TRAMOS.nb):
    (adjL if c == 'linea' else adjT)[a].add(b); (adjL if c == 'linea' else adjT)[b].add(a)
def nombres(n):
    out = set()
    for k in grupo[n]:
        for s in (carpeta_de[k], nombre_de[k]):
            out |= {x for x in formas_pf(norm_pf(s)) if len(x) >= 3}
    st = sub_de.get(n)
    if st: out |= {x for x in formas_pf(norm_pf(st.split('\\')[-1].rsplit('.', 1)[0])) if len(x) >= 3}
    return out
NOM = {n: nombres(n) for n in grupo}
def sim(b, n):
    q, _ = obj_forma(b)
    best = 0.0
    for x in NOM.get(n, ()):
        r = difflib.SequenceMatcher(None, q, x).ratio()
        if len(q) >= 5 and (x.startswith(q) or (q.startswith(x) and len(x) >= 5)): r = max(r, 0.95)
        best = max(best, r)
    return best
def es_paso(n):
    """nodo PF de paso: une solo dos líneas, sin trafos (tramos de una misma línea, estructuras, torres)"""
    return len(adjL[n]) == 2 and not adjT[n]
def vecinos(p, linea=True, prof=3):
    """nodos PF alcanzables desde p: por líneas de la misma tensión (hasta 'prof' saltos; los nodos de paso no
    cuentan como salto), o cruzando un trafo y luego hasta un salto de línea. Devuelve {nodo: saltos}"""
    out = {}
    if linea:
        ini = [(p, 0)]
    else:
        ini = [(q, 1) for q in adjT[p]]
        for q, _ in ini: out[q] = 1
    vis = {p} | {q for q, _ in ini}; cola = collections.deque(ini)
    while cola:
        x, d = cola.popleft()
        for y in adjL[x]:
            if y in vis: continue
            vis.add(y); dy = d + (0 if es_paso(y) else 1)
            if dy > (prof if linea else 2): continue
            out[y] = min(out.get(y, 99), max(dy, 1)); cola.append((y, dy))
    return out
def kv_compat(k, v):
    return v is not None and (kv_pen(k, v) is not None)
# --- anclas: troncales ubicadas por nombre
H = pd.read_pickle('homolog2.pkl').set_index('barra')
E = pd.read_pickle('/home/user/Minimo-Camino-Electrico---Balance-de-Potencia/analisis_criterios/datos/criterios_ev.pkl').set_index('barra')
anclas = {t: H.nodo[t] for t in set(E.PN2604) if t in H.index and H.nodo[t] is not None and t in GE}
asig = dict(anclas); origen = {t: 'ancla (troncal)' for t in anclas}; usados = collections.Counter(asig.values())
votos = collections.defaultdict(collections.Counter); saltos = {}
def proponer(u):
    p = asig[u]
    for v in GE[u]:
        if v in asig: continue
        kv_v = kv_e(v); linea = kv_e(u) == kv_v
        for q, h in vecinos(p, linea).items():
            if kv_compat(kv_v, kv_n.get(q)):
                votos[v][q] += 1; saltos[(v, q)] = min(saltos.get((v, q), 99), h)
cola = list(asig)
for u in cola: proponer(u)
cambio = True
while cambio:
    cambio = False
    # se decide primero la barra con más votos acumulados en su mejor candidato
    pend = [(v, c) for v, c in votos.items() if v not in asig and c]
    if not pend: break
    orden = sorted(pend, key=lambda vc: -max(vc[1].values()))
    for v, c in orden:
        if v in asig: continue
        def puntaje(q, n):
            # nombre, menos 0,06 por salto extra, menos 0,15 si ese nodo PF ya tiene otra barra del ENT
            return sim(v, q) - 0.06 * (saltos.get((v, q), 1) - 1) - (0.15 if usados[q] else 0) + 0.1 * (n - 1)
        cand = sorted(((n, puntaje(q, n), q) for q, n in c.items()), key=lambda t: (-t[1], str(t[2])))
        n_, s_, q_ = cand[0]
        if s_ >= 0.6 or (n_ >= 2 and s_ >= 0.45):
            asig[v] = q_; origen[v] = f'topología ({n_} voto{"s" if n_ > 1 else ""}, nombre {s_:.2f})'; usados[q_] += 1
            proponer(v); cambio = True
R = pd.DataFrame({'barra_ent': list(asig), 'nodo_pf': list(asig.values()), 'origen': [origen[b] for b in asig]})
R['nombre_pf'] = [nombre_de.get(n, '') for n in R.nodo_pf]; R['carpeta_pf'] = [carpeta_de.get(n, '') for n in R.nodo_pf]
R.to_pickle('topo_homolog.pkl')
print('barras del ENT:', len(GE), '| ubicadas por topología:', len(asig) - len(anclas), '+ anclas', len(anclas))
