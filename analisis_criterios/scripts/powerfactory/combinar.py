"""Ubicación final de cada barra del Balance en la red PF: 1) topología; 2) si no, el nombre, solo si el nodo queda a
6 saltos o menos de algún vecino ENT ya ubicado; 3) si no hay vecinos ubicados, el nombre con confianza alta."""
exec(open('topo_homolog.py').read().split("R = pd.DataFrame({'barra_ent'")[0])
import networkx as nx
GP = nx.Graph(); GP.add_edges_from(zip(TRAMOS.na, TRAMOS.nb))
# nodo de cada barra en el ENT (ella misma, su sustituta, o ninguno), desde la base vigente (base/actualizar_base.py)
_E = pd.read_pickle(DATOS / 'criterios_ev.pkl').set_index('barra')
V2 = pd.DataFrame({'nodo_ENT': [b if not s else (s if s != 'SIN_MATCH' else None) for b, s in _E.sustituta.items()]}, index=_E.index)
fin, como = {}, {}
for b in sorted(set(V2.index) | set(E.PN2604)):
    ne = V2.nodo_ENT.get(b, b) if b in V2.index else b
    if ne in asig: fin[b] = asig[ne]; como[b] = origen[ne]; continue
    hn = H.nodo.get(b); hc = H.confianza.get(b)
    if not isinstance(hn, tuple) and not isinstance(hn, str): como[b] = 'sin ubicar'; continue
    vec = [asig[v] for v in GE.get(ne, ()) if v in asig]
    if vec:
        ok = any(hn in GP and q in GP and nx.has_path(GP, hn, q) and nx.shortest_path_length(GP, hn, q) <= 6 for q in vec)
        if ok: fin[b] = hn; como[b] = f'nombre, cerca de sus vecinos ({hc})'
        else: como[b] = 'sin ubicar (el nombre cae lejos de sus vecinos)'
    elif hc == 'Alta': fin[b] = hn; como[b] = 'nombre (alta), sin vecinos ubicados'
    else: como[b] = f'sin ubicar (nombre {hc}, sin vecinos ubicados)'
C = pd.DataFrame({'barra': list(como), 'como': list(como.values())}); C['nodo'] = C.barra.map(fin)
C.to_pickle('ubicacion_final.pkl')
print(C.como.str.split(' \\(').str[0].value_counts().to_dict()); print('con nodo:', C.nodo.notna().sum(), 'de', len(C))
