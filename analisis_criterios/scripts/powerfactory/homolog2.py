"""Ubica cada barra del Balance (y las 50 troncales) en un nodo eléctrico de la red PowerFactory (exportación DPL)."""
exec(open('homolog_funcs.py').read())
exec(open('red_pf.py').read().split("if __name__")[0])
E = pd.read_pickle('/home/user/Minimo-Camino-Electrico---Balance-de-Potencia/analisis_criterios/datos/criterios_ev.pkl')
cand = collections.defaultdict(set)
for f, n, v, k in zip(BAR.carpeta, BAR.barra, BAR.kv, BAR.k):
    if pd.isna(v): continue
    for s in (f, n):
        for x in formas_pf(norm_pf(s)):
            if len(x) >= 3: cand[(x, round(v, 2))].add(k)
idx = collections.defaultdict(list)
def tri(s): return {s[i:i + 3] for i in range(len(s) - 2)} if len(s) > 2 else {s}
for (x, v), refs in cand.items(): idx[v].append((x, tri(x), refs))
grado = collections.Counter(list(TRAMOS.na) + list(TRAMOS.nb))
def buscar(b, tope=0.04):
    q, k = obj_forma(b); tq = tri(q); res = []
    for v, l in idx.items():
        pen = kv_pen(k, v)
        if pen is None: continue
        for x, tx, refs in l:
            j = len(tq & tx) / max(1, len(tq | tx))
            if j < 0.2 and not (len(q) >= 5 and x.startswith(q)): continue
            r = difflib.SequenceMatcher(None, q, x).ratio()
            if len(q) >= 5 and (x.startswith(q) or q.startswith(x) and len(x) >= 5): r = max(r, 0.95)
            res.append((r - pen, refs))
    if not res: return None, 0, 0, ''
    m = max(r for r, _ in res); refs = set()
    for r, rf in res:
        if r >= m - tope: refs |= rf
    # nodo eléctrico: el de la barra principal (el más conectado entre los candidatos) y, a igualdad, el que junta más candidatas
    cnt = collections.Counter(raiz(x) for x in refs)
    nodo = max(cnt, key=lambda n: (grado.get(n, 0), cnt[n]))
    otros = len([n for n in cnt if grado.get(n, 0) > 0 and n != nodo])
    return nodo, round(m, 3), otros, ' | '.join(sorted({carpeta_de[x] for x in refs})[:3])
objetivo = sorted(set(E.barra) | set(E.PN2604))
rows = []
for b in objetivo:
    nodo, sc, otros, subs = buscar(b)
    rows.append({'barra': b, 'nodo': nodo, 'puntaje': sc, 'otros_nodos': otros, 'subestacion_pf': subs, 'conectado': bool(nodo) and grado.get(nodo, 0) > 0})
H = pd.DataFrame(rows)
H['confianza'] = ['Sin candidato' if n is None else ('Alta' if s >= 0.95 else ('Media' if s >= 0.8 else 'Baja')) for n, s in zip(H.nodo, H.puntaje)]
H.to_pickle('homolog2.pkl')
tr = set(E.PN2604)
print(H.confianza.value_counts().to_dict(), '| troncales:', H[H.barra.isin(tr)].confianza.value_counts().to_dict())
print('nodo conectado a la red:', H.conectado.sum(), 'de', len(H), '| troncales conectadas:', H[H.barra.isin(tr)].conectado.sum())
print(H[H.barra.isin(tr) & ~H.conectado][['barra', 'subestacion_pf', 'puntaje']].to_string(index=False))
