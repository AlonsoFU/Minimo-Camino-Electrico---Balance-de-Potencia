exec(open('minimo_pf.py').read().split("\nif __name__ == '__main__'")[0])
import re
a0 = correr('X', 'MS'); a2 = correr('X', 'MS', radio=200)
geo = {}
for b in a0.index:
    op = [(km(src(b), t), t) for t in TRON if sub_tr[t] == E.subsistema[b]]; op = [o for o in op if o[0] == o[0]]
    geo[b] = min(op)[1] if op else None
f = lambda n: (re.sub(r'\.Elm\w+', '', n.split('\\')[-2]) + ' / ' + re.sub(r'\.Elm\w+', '', n.split('\\')[-1])) if isinstance(n, str) else str(n)
casos = [b for b in a0.index if km(src(b), a0[b]) - km(src(b), geo[b]) > 100]
G = grafo('X')
for b in casos:
    t = a0[b]; nb = nodo[b]; nt = nodo[t]
    st = sub_nodo(nt); cero = {i for i, ns in toca_tr.items() if nt in ns} | ({i for i, ss in subs_tr.items() if st in ss} if st else set())
    Gt = grafo('X', frozenset(cero))
    try: path = nx.shortest_path(Gt, nt, nb, weight='w'); d = nx.shortest_path_length(Gt, nt, nb, weight='w')
    except Exception: path, d = [], float('nan')
    tg = geo[b]; ntg = nodo.get(tg)
    try: dg = nx.shortest_path_length(G, ntg, nb, weight='w')
    except Exception: dg = float('nan')
    print(f'\n== {b} | ubicada en PF: {f(nb)} | cómo: {UB.como.get(b)}')
    print(f'   PF: {t} ({km(src(b), t):.0f} km, {d:.1f} Ω) | radio 200: {a2.get(b)} | ENT: {ENT["Ref+Sub (X)"].get(b)} | PN2604: {PN.get(b)} | más cercana: {tg} ({km(src(b), tg):.0f} km, {dg:.1f} Ω sin anular)')
    print('   camino:', ' → '.join(f(n) for n in path[:3]), '…', ' → '.join(f(n) for n in path[-4:]), f'({len(path)} nodos)')
