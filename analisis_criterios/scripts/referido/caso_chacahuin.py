"""Caso real para la presentación: Chacahuín (Linares), donde los métodos dan tres troncales distintas.
Ω de cada tramo agregado del dibujo y distancia desde Chacahuín 13 kV a Candelaria, Ancoa e Itahue con el ENT en los
5 métodos (cada tramo es la suma de las aristas del grafo de ese método, con los paralelos ya equivalentes).
Escribe datos/caso_chacahuin.json, que lee presentacion_decision/generar_laminas.py. Correr desde scripts/referido."""
import json

exec(open('con_r.py').read().split("ESC = {")[0])
REPO = '/home/user/Minimo-Camino-Electrico---Balance-de-Potencia'
DAT = f'{REPO}/analisis_criterios/datos'
BARRA = 'CHACAHUIN_____013'
TR = {'Candelaria': 'CANDELARIA____220', 'Ancoa': 'ANCOA_________220', 'Itahue': 'ITAHUE________220'}
MET = {'Actual': (False, None), 'Referido': (True, None), 'Ref+TT': (True, m3), 'Ref+Sub': (True, m1), 'Ref+Todos': (True, T)}
SEG = {   # tramo del dibujo → nodos en orden (se suman las aristas entre ellos)
    'src': ['CHACAHUIN_____013', 'CHACAHUIN_____066'],
    'norte66': ['CHACAHUIN_____066', 'LINARES_______066', 'LIN.NORTE_____066', 'V.ALEGRE______066', 'S.JAVIER______066',
                'LAPALMA_______066', 'RUIL1_________066', 'TALCA2________066', 'TALCA1________066', 'PANGUILEMO____066',
                'S.RAFAEL______066', 'ITAHUE________066'],
    'itahue_sf66': ['ITAHUE________066', 'MOLINA________066', 'CURICO________066', 'RAUQUEN_______066', 'TENO__________066',
                    'QUINTA________066', 'CHIMBARONGO___066', 'S.FERNANDO____066'],
    'sf_cand': ['S.FERNANDO____066', 'S.FERNANDO____154', 'TINGUIRIRICA__154', 'TINGUIRIRICA__220', 'PTENEGRO______220',
                'CANDELARIA____220'],
    'it_66_154': ['ITAHUE________066', 'ITAHUE________154'],
    'it_154_220': ['ITAHUE________154', 'ITAHUE________220'],
    'sur66': ['CHACAHUIN_____066', 'LINARES_______066', 'LONGAVI_______066', 'RETIRO________066', 'PARRAL________066'],
    'parral_tr': ['PARRAL________066', 'PARRAL________154'],
    'parral_lin154': ['PARRAL________154', 'LINARES_______154'],
    'lin_maule154': ['LINARES_______154', 'Y.BUENAS______154', 'MAULE_________154'],
    'linares_tr': ['CHACAHUIN_____066', 'LINARES_______066', 'LINARES_______154'],
    'maule_tr': ['MAULE_________154', 'MAULE_________220'],
    'maule_itahue154': ['MAULE_________154', 'ITAHUE________154'],
    'maule_itahue220': ['MAULE_________220', 'STA_ISABEL____220', 'ITAHUE________220'],
    'maule_ancoa220': ['MAULE_________220', 'STA_ISABEL____220', 'ANCOA_________220'],
}
cand = [t for t in PN if sub_t.get(t) == R0.loc[BARRA, 'sub']]
out_m = {}
for m, (rf, an) in MET.items():
    G = grafo_z(esc(rf, an), 'X')
    d, p = nx.single_source_dijkstra(G, R0.loc[BARRA, 'nodo'], weight='w')
    gana = min((d[t], t) for t in cand if t in d)[1]
    seg = {k: round(sum(G[a][b]['w'] for a, b in zip(n, n[1:])), 3) for k, n in SEG.items()}
    # el camino ganador recorre solo tramos del dibujo
    pares = {frozenset(e) for n in SEG.values() for e in zip(n, n[1:])}
    assert all(frozenset(e) in pares for e in zip(p[gana], p[gana][1:])), m
    usa = {frozenset(e) for e in zip(p[gana], p[gana][1:])}
    ruta = [k for k, n in SEG.items() if all(frozenset(e) in usa for e in zip(n, n[1:]))]
    out_m[m] = {'d': {k: round(d[t], 2) for k, t in TR.items()}, 'gana': gana, 'tramos': seg, 'ruta': ruta}
R = pd.read_csv(f'{DAT}/resultados_por_barra.csv', index_col='barra', encoding='utf-8-sig')
E = pd.read_pickle(f'{DAT}/criterios_ev.pkl'); precio = dict(zip(E.PN2604, E.precio_PN2604))
out = {'barra': BARRA, 'mw': round(float(R.loc[BARRA, 'MW iny+ret']), 3), 'vigente': R.loc[BARRA, 'PN2604'],
       'metodos': out_m, 'precio': {k: precio.get(t) for k, t in TR.items()}}
json.dump(out, open(f'{DAT}/caso_chacahuin.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in out.items() if k != 'metodos'}, ensure_ascii=False),
      {m: (v['gana'], v['d']) for m, v in out_m.items()})
