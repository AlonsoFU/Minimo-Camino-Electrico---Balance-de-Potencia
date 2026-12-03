"""Sensibilidad al estado de los interruptores del caso de estudio de PowerFactory (Ref + subestación, X).
La red exportada respeta los interruptores abiertos del caso; el ENT, en cambio, trata todo tramo operativo como cerrado.
Dos pruebas, contra el resultado vigente de datos/resultados_por_barra.csv:
  islas  = se cierra un interruptor abierto por cada instalación que queda aislada (no crea mallas nuevas);
  todos  = se cierran todos los interruptores abiertos en servicio (cota extrema: crea mallas que no existen).
No cambia ningún resultado vigente: escribe datos/sensibilidad_interruptores_pf.csv (barras que cambian en cada prueba).
Se corre en la carpeta de trabajo, después de correr_todo.sh:  python3 sensibilidad_interruptores.py"""
import os
import shutil
import subprocess
import sys
import warnings

import pandas as pd

warnings.filterwarnings('ignore')
PRUEBA = sys.argv[1] if len(sys.argv) > 1 else None
ANCLA = "kv_de = dict(zip(BAR.k, BAR.kv))"
ABIERTOS = "ac = ACO[(ACO.cerrado == '1') & (ACO.fuera_de_servicio == '0')"

if PRUEBA is None:   # orquesta: una subcarpeta por prueba, con la red parchada
    filas = []
    for p in ('islas', 'todos'):
        d = f'_sens_{p}'
        shutil.rmtree(d, ignore_errors=True); os.mkdir(d)
        for f in [x for x in os.listdir('.') if x.endswith('.py')] + ['ubicacion_final.pkl', 'homolog2.pkl']:
            shutil.copy(f, d)
        subprocess.run([sys.executable, 'sensibilidad_interruptores.py', p], cwd=d, check=True)
        filas.append(pd.read_pickle(f'{d}/cambios.pkl'))
    exec(open('config.py').read())
    T = pd.concat(filas); T.to_csv(DATOS / 'sensibilidad_interruptores_pf.csv', index=False, encoding='utf-8-sig')
    print('→', DATOS / 'sensibilidad_interruptores_pf.csv', len(T))
    sys.exit()

red = open('red_pf.py').read()
assert ANCLA in red and ABIERTOS in red
if PRUEBA == 'todos':
    red = red.replace(ABIERTOS, "ac = ACO[(ACO.fuera_de_servicio == '0')")
else:   # islas: primero se calcula qué interruptores reconectan una isla a la red principal
    exec(red.split("if __name__")[0])
    import networkx as nx
    G0 = nx.Graph(); G0.add_edges_from(zip(TRAMOS.na, TRAMOS.nb))
    uf = {}
    def f(x):
        uf.setdefault(x, x)
        while uf[x] != x: uf[x] = uf[uf[x]]; x = uf[x]
        return x
    for a, b in G0.edges: uf[f(a)] = f(b)
    ppal = next(iter(max(nx.connected_components(G0), key=len)))
    ab = ACO[(ACO.cerrado == '0') & (ACO.fuera_de_servicio == '0') & (ACO.barra_a != '') & (ACO.barra_b != '')]
    pares = [(clave(r.carpeta_a, r.barra_a, r.ruta_a), clave(r.carpeta_b, r.barra_b, r.ruta_b)) for r in ab.itertuples()]
    cerrar, cambio = [], True
    while cambio:
        cambio = False
        for a, b in pares:
            ra, rb = f(raiz(a)), f(raiz(b))
            if ra != rb and f(ppal) in (ra, rb):
                uf[ra] = rb; cerrar.append((a, b)); cambio = True
    pd.to_pickle(cerrar, 'cerrar_extra.pkl')
    print('islas: interruptores que se cierran', len(cerrar), 'de', len(pares))
    red = red.replace(ANCLA, "for _a, _b in pd.read_pickle('cerrar_extra.pkl'): unir(_a, _b)\n" + ANCLA)
open('red_pf.py', 'w').write(red)
exec(open('minimo_pf.py').read().split("\nif __name__ == '__main__'")[0])
nodo = {b: raiz(n) for b, n in nodo.items()}   # los nodos guardados se llevan a su nodo eléctrico en la red parchada
nuevo = correr('X', 'MS')
R = pd.read_csv(DATOS / 'resultados_por_barra.csv', index_col='barra', encoding='utf-8-sig')
viejo, ent = R['PF Ref+Sub X'], R['ENT Ref+Sub X']
dif = lambda a, b: abs(precio.get(a, 0) - precio.get(b, 0))
ch = [b for b in viejo.dropna().index.intersection(nuevo.index) if viejo[b] != nuevo[b]]
C = pd.DataFrame({'prueba': PRUEBA, 'barra': ch, 'PN2604': PN[ch].values, 'PowerFactory (caso de estudio)': viejo[ch].values,
                  'PowerFactory (interruptores cerrados)': nuevo[ch].values, 'ENT actual': ent.reindex(ch).values,
                  'MW iny+ret': [round(MW.get(b, 0), 1) for b in ch],
                  'MM$/mes': [round(dif(viejo[b], nuevo[b]) * MW.get(b, 0) / 1000, 2) for b in ch]}).sort_values('MM$/mes', ascending=False)
C.to_pickle('cambios.pkl')
def tot(a):
    a = a.dropna(); return round(sum(dif(a[b], PN[b]) * MW.get(b, 0) for b in a.index if a[b] != PN[b]) / 1000), int((a != PN[a.index]).sum())
print(f'{PRUEBA}: barras con resultado {len(nuevo)} (antes {int(viejo.notna().sum())}) | cambian de troncal {len(ch)} | MM$/mes {C["MM$/mes"].sum():.0f}')
print('   contra PN2604 (MM$/mes, barras): caso de estudio', tot(viejo), '| con interruptores cerrados', tot(nuevo.reindex(viejo.dropna().index)))
print('   de las que cambian: quedan igual a PN2604', int((C.iloc[:, 4] == C.PN2604).sum()), '(antes', int((C.iloc[:, 3] == C.PN2604).sum()), ') | igual al ENT',
      int((C.iloc[:, 4] == C['ENT actual']).sum()), '(antes', int((C.iloc[:, 3] == C['ENT actual']).sum()), ')')
