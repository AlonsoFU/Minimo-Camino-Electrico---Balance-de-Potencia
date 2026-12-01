"""Margen de la asignación con PowerFactory (Ref + subestación, X): para cada barra, las dos troncales más cercanas, su
distancia eléctrica y cuánto más lejos queda la troncal de PN2604 que la elegida. Margen chico = casi empate: un cambio
menor en un dato puede cambiar la troncal. Escribe datos/margen_pf.csv y deja las distancias en dist_pf_ms.pkl."""
exec(open('minimo_pf.py').read().split("\nif __name__ == '__main__'")[0])
dist = {}
for t in TRON:
    nt = nodo.get(t)
    if nt is None:
        continue
    st = sub_nodo(nt); tt = {i for i, ns in toca_tr.items() if nt in ns}
    cero = tt if st is None else tt | {i for i, ss in subs_tr.items() if st in ss}
    G = grafo('X', frozenset(cero))
    if nt in G:
        dist[t] = nx.single_source_dijkstra_path_length(G, nt, weight='w')
pd.to_pickle(dist, 'dist_pf_ms.pkl')
filas = {}
for b in E.index:
    nb = nodo.get(b)
    if nb is None:
        continue
    op = sorted((round(d[nb], 9), t) for t, d in dist.items() if sub_tr[t] == E.subsistema[b] and nb in d)
    if not op:
        continue
    f = {'troncal 1': op[0][1], 'distancia 1': op[0][0], 'troncal 2': op[1][1] if len(op) > 1 else None,
         'distancia 2': op[1][0] if len(op) > 1 else None}
    dpn = dict((t, d) for d, t in op).get(PN.get(b))
    f['distancia a la troncal PN2604'] = dpn
    filas[b] = f
M = pd.DataFrame.from_dict(filas, orient='index'); M.index.name = 'barra'
d1 = M['distancia 1'].where(M['distancia 1'] > 0)
M['margen %'] = (100 * (M['distancia 2'] / d1 - 1)).round(2)
M['PN2604 queda a +%'] = (100 * (M['distancia a la troncal PN2604'] / d1 - 1)).round(2)
M.to_csv(DATOS / 'margen_pf.csv', encoding='utf-8-sig')
R = pd.read_csv(DATOS / 'resultados_por_barra.csv', index_col='barra', encoding='utf-8-sig')
com = M.index.intersection(R['PF Ref+Sub X'].dropna().index)
print('reproduce lo guardado en', int((M.loc[com, 'troncal 1'] == R.loc[com, 'PF Ref+Sub X']).sum()), 'de', len(com))
for u in (2, 5, 10):
    print(f'casi empate (margen < {u} %): {int((M["margen %"] < u).sum())} barras de {len(M)}')
