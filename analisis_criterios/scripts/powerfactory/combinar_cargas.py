"""Agrega la ubicación por cargas o generadores del Base_Potencia (asociación de facturación, no siempre física): se usa cuando la
tensión del nodo calza con la de la barra y no había ubicación previa, o la previa era solo por nombre y el nodo de las
cargas queda a 6 saltos o menos. La topología y las troncales no se reemplazan; si coinciden, queda como confirmada."""
exec(open('homolog_funcs.py').read())
exec(open('red_pf.py').read().split("if __name__")[0])
import networkx as nx
UC = pd.read_pickle('ubicacion_cargas_gen.pkl'); UB = pd.read_pickle('ubicacion_sin_cargas.pkl').set_index('barra')
GP = nx.Graph(); GP.add_edges_from(zip(TRAMOS.na, TRAMOS.nb))
grupo_kv = {}
for k in BAR.k: grupo_kv.setdefault(raiz(k), []).append(kv_de.get(k))
def kv_nodo(n):
    v = [x for x in grupo_kv.get(n, []) if x == x]; return max(set(v), key=v.count) if v else None
n_c, n_r = 0, 0
for b, r in UC.iterrows():
    if b not in UB.index: continue
    _, k = obj_forma(b); kvn = kv_nodo(r.nodo_cargas)
    if kvn is None or kv_pen(k, kvn) is None: continue
    prev = UB.nodo.get(b)
    if not isinstance(prev, (str, tuple)):
        UB.loc[b, 'nodo'] = r.nodo_cargas; UB.loc[b, 'como'] = 'cargas o generadores del Base_Potencia (sin ubicación previa)'; n_c += 1; continue
    if prev == r.nodo_cargas:
        UB.loc[b, 'como'] = UB.como[b] + ' + confirmada por cargas o generadores'; continue
    try: d = nx.shortest_path_length(GP, prev, r.nodo_cargas)
    except Exception: d = 99
    if d <= 6 and UB.como[b].startswith('nombre'): UB.loc[b, 'nodo'] = r.nodo_cargas; UB.loc[b, 'como'] = f'cargas o generadores del Base_Potencia (antes {UB.como[b].split(" (")[0]}, a {d} saltos)'; n_r += 1
UB.reset_index().to_pickle('ubicacion_final.pkl')
print('nuevas por cargas:', n_c, '| reemplazadas por cargas:', n_r, '| confirmadas:', int(UB.como.str.contains('confirmada').sum()), '| con nodo:', int(UB.nodo.notna().sum()), 'de', len(UB))
