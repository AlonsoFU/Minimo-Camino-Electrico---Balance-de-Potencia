"""Caso real para la presentación: Puerto Varas cambia de troncal con cada método.
Distancia (Ω) desde Puerto Varas a Rahue, P. Montt y Melipulli con el ENT en los 4 métodos, la X de los tramos del dibujo
(ENT, CNE, Infotécnica, valor sugerido), qué pasa con el método actual si el trafo de Rahue toma el valor de CNE, la suma
sin referir de ese trafo en PowerFactory y la troncal de cada combinación (datos/resultados_por_barra.csv).
Escribe datos/caso_puerto_varas.json, que lee presentacion_decision/generar_laminas.py. Correr desde scripts/referido."""
import json
import os

exec(open('con_r.py').read().split("ESC = {")[0])
REPO = '/home/user/Minimo-Camino-Electrico---Balance-de-Potencia'
DAT = f'{REPO}/analisis_criterios/datos'
BARRA, NODO = 'P.VARAS_______013', 'P.VARAS_______066'   # la de 13 kV tiene los MW; cuelga de la de 66 kV por un trafo de ~0 Ω
TR = {'Rahue': 'RAHUE_________220', 'P. Montt': 'P.MONTT_______220', 'Melipulli': 'MELIPULLI_____220'}
MET = {'Actual': (False, None), 'Referido': (True, None), 'Ref+TT': (True, m3), 'Ref+Sub': (True, m1), 'Ref+Todos': (True, T)}
TRAFO_RAHUE = 'RAHUE_________220->PILAUCO_______066'
TRAMOS = {   # tramos del dibujo: nombre en la lámina → nombre en el ENT (paralelos: X equivalente)
    'rahue_pilauco': ['RAHUE_________220->PILAUCO_______066'],
    'llanq_trafo': ['LLANQUIHUE____220->LLANQUIHUE____066'],
    'melip_trafo': ['MELIPULLI_____220->MELIPULLI_____066'],
    'llanq_pvaras': ['LLANQUIHUE____066->P.VARAS_______066'],
    'pvaras_sangra': ['SANGRA________066->P.VARAS_______066'],
    'sangra_melip': ['MELIPULLI_____066->SANGRA________066'],
    'llanq_pmontt': ['LLANQUIHUE____220>P.MONTT_______220'],
    'pmontt_melip': ['P.MONTT_______220->MELIPULLI_____220'],
    'osorno_66': ['LLANQUIHUE____066->FRUTILLAR_____066', 'PURRANQUE_____066->FRUTILLAR_____066',
                  ('R.NEGRO_______066->PURRANQUE_____066_1de2', 'R.NEGRO_______066->PURRANQUE_____066_2de2'),
                  ('B.BLANCO______066->R.NEGRO_______066_1de2', 'B.BLANCO______066->R.NEGRO_______066_2de2'),
                  'B.BLANCO______066->PILAUCO_______066'],
    'rahue_llanq_220': [('RAHUE_________220->S.FRUTILLAR.N_220_1de2', 'RAHUE_________220->S.FRUTILLAR.N_220_2de2'),
                        'S.FRUTILLAR.N_220->NVA_P.MONTT___220', 'NVA_P.MONTT___220->LLANQUIHUE____220'],
}
X = oper.groupby('Nombre').X.first()
def xs(serie):   # serie de tramos; una tupla son paralelos
    return float(sum(1 / sum(1 / X[n] for n in t) if isinstance(t, tuple) else X[t] for t in serie))
nodo = R0.loc[BARRA, 'nodo']   # P. Varas 13 kV: a ~0 Ω de la de 66 kV (NODO)
cand = [t for t in PN if sub_t.get(t) == R0.loc[BARRA, 'sub']]
def distancias(o, rf, an):
    G = grafo_z(esc(rf, an).assign(X=o.X * (ref if rf else 1)) if o is not None else esc(rf, an), 'X')
    d = nx.single_source_dijkstra_path_length(G, nodo, weight='w')
    gana = min((d[t], t) for t in cand if t in d)[1]
    return {k: round(d[t], 2) for k, t in TR.items()}, gana
dist = {}
for m, (rf, an) in MET.items():
    dd, g = distancias(None, rf, an); dist[m] = {'d': dd, 'gana': g}
V = pd.read_excel(f'{REPO}/revision/output/homologacion_clasificada.xlsx').set_index('nombre_ENT')
x_cne = float(V.loc[TRAFO_RAHUE, 'X_CNE'])
o = oper.copy(); o.loc[o.Nombre == TRAFO_RAHUE, 'X'] = x_cne
d_cne, gana_cne = distancias(o, False, None)
fuentes = {}
for k, serie in TRAMOS.items():
    if len(serie) == 1 and isinstance(serie[0], str) and serie[0] in V.index:
        r = V.loc[serie[0]]
        fuentes[k] = {c: (None if pd.isna(r[c]) else round(float(r[c]), 3)) for c in ['X_ENT', 'X_CNE', 'X_Infotec', 'valor_sugerido']}
        fuentes[k]['clase'] = r.clasificacion_validacion
    fuentes.setdefault(k, {})['X_ENT_eq'] = round(xs(serie), 3)
# PowerFactory: X sin referir del trafo de Rahue (tres devanados; el método actual suma los Ω de cada lado tal como vienen)
aqui = os.getcwd(); os.chdir('../powerfactory')
_pf = {}
exec(open('red_pf.py').read().split("\nif __name__ == '__main__'")[0], _pf)
os.chdir(aqui)
T_ = _pf['TRAMOS']; pil = T_[T_.nombre.str.startswith('Pilauco 220/66')]
pf_rahue = float(pil.X_ohm_propio.nsmallest(2).sum())   # lado de 220 + lado de 66 (el tercero es el terciario)
R = pd.read_csv(f'{DAT}/resultados_por_barra.csv', index_col='barra', encoding='utf-8-sig')
COL = {'Actual': 'Actual', 'Referido': 'Referido X', 'Ref+TT': 'Ref+TT X', 'Ref+Sub': 'Ref+Sub X', 'Ref+Todos': 'Ref+Todos X'}
grilla = {f: {m: R.loc[BARRA, f'{p} {c}'] for m, c in COL.items()} for f, p in
          [('ENT actual', 'ENT'), ('ENT corregido', 'ENT corregido'), ('PowerFactory', 'PF')]}
E = pd.read_pickle(f'{DAT}/criterios_ev.pkl'); precio = dict(zip(E.PN2604, E.precio_PN2604))
out = {'barra': BARRA, 'mw': round(float(R.loc[BARRA, 'MW iny+ret']), 3), 'vigente': R.loc[BARRA, 'PN2604'],
       'distancias': dist, 'tramos': fuentes, 'gana_actual_con_cne_en_trafo_rahue': gana_cne, 'd_actual_con_cne_en_trafo_rahue': d_cne, 'x_cne_trafo_rahue': x_cne,
       'pf_trafo_rahue_sin_referir': round(pf_rahue, 2), 'grilla': grilla,
       'precio': {k: precio[t] for k, t in TR.items()}}
json.dump(out, open(f'{DAT}/caso_puerto_varas.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
