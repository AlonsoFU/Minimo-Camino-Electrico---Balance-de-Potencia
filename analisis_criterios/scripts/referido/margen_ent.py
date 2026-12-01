"""Margen de la asignación con el ENT (Ref + subestación, X): para cada barra, las dos troncales más cercanas y su distancia
eléctrica, con datos actuales y corregidos. Sirve para saber si una diferencia contra otra fuente es un casi empate.
Escribe datos/margen_ent.csv."""
import contextlib
import io

with contextlib.redirect_stdout(io.StringIO()):
    exec(open('dos_por_dos.py').read().split("todos = list(bloques)")[0])
todos = list(bloques)
filas = {}
for lab, apl in [('actual', []), ('corregido', todos)]:
    o = esc2(True, m1)
    for b in apl:
        for i in bloques[b]:
            if not m1.loc[i]:
                o.loc[i, 'X'] = xsug[i]; o.loc[i, 'R'] = rs[i] * ref.loc[i]
    G = nx.Graph()
    for (u, v), x in pesos_z(o, 'X').items():
        if x > 0:
            G.add_edge(nm[u], nm[v], w=float(x))
    D = {t: nx.single_source_dijkstra_path_length(G, t, weight='w') for t in TRONC if t in G}
    for b in R0.index:
        c = sorted((round(D[t][nodo[b]], 9), t) for t in cand[b] if t in D and nodo[b] in D[t])[:2]
        if c:
            f = filas.setdefault(b, {})
            f[f'{lab}: troncal 1'], f[f'{lab}: distancia 1'] = c[0][1], c[0][0]
            if len(c) > 1:
                f[f'{lab}: troncal 2'], f[f'{lab}: distancia 2'] = c[1][1], c[1][0]
M = pd.DataFrame.from_dict(filas, orient='index'); M.index.name = 'barra'
for lab in ['actual', 'corregido']:
    M[f'{lab}: margen %'] = (100 * (M[f'{lab}: distancia 2'] / M[f'{lab}: distancia 1'] - 1)).round(2)
CSV = '/home/user/Minimo-Camino-Electrico---Balance-de-Potencia/analisis_criterios/datos/'
R = pd.read_csv(CSV + 'resultados_por_barra.csv', index_col='barra', encoding='utf-8-sig')
for lab, col in [('actual', 'ENT Ref+Sub X'), ('corregido', 'ENT corregido Ref+Sub X')]:
    com = M.index.intersection(R[col].dropna().index)
    print(f'{lab}: reproduce lo guardado en {int((M.loc[com, lab + ": troncal 1"] == R.loc[com, col]).sum())} de {len(com)}')
M.to_csv(CSV + 'margen_ent.csv', encoding='utf-8-sig'); print(M.shape)
