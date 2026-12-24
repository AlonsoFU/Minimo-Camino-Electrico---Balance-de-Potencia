"""PowerFactory: Referido con todos los trafos en 0 Ω (X). Escribe pf_todos.csv en la carpeta de trabajo de correr_todo.sh
(controla que Ref+Sub X reproduzca datos/resultados_por_barra.csv). Lo usa presentacion_decision/lamina_prueba.py."""
exec(open('minimo_pf.py').read().split("\nif __name__ == '__main__'")[0])
R = pd.read_csv(DATOS / 'resultados_por_barra.csv', index_col='barra', encoding='utf-8-sig')
todos_t = frozenset(TRAMOS[TRAMOS.clase != 'linea'].id)
print('trafos en red PF', len(todos_t))
G = grafo('X', todos_t); res = {}
dist = {t: nx.single_source_dijkstra_path_length(G, nodo[t], weight='w') for t in TRON if nodo.get(t) in G}
for b in E.index:
    nb = nodo.get(b)
    if nb is None: continue
    op = [(round(d[nb], 9), t) for t, d in dist.items() if sub_tr[t] == E.subsistema[b] and nb in d]
    if op: res[b] = min(op)[1]
s = pd.Series(res, name='PF Ref+Todos X')
chk = correr('X', 'MS').reindex(R.index)
print('control Ref+Sub X igual al CSV:', int((chk.fillna('') == R['PF Ref+Sub X'].fillna('')).sum()), 'de', len(R))
s.to_csv('pf_todos.csv', encoding='utf-8-sig')
