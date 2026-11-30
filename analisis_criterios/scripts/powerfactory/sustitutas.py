"""Barras que el ENT no tiene y que el módulo ubica en una sustituta: compara la ubicación actual (vía sustituta)
con la que da su propio nombre en PowerFactory. Salida: sustitutas.pkl (lo usa ajuste_sustitutas.py)."""
import pandas as pd
exec(open('red_pf.py').read().split("if __name__")[0])
U = pd.read_pickle('ubicacion_final.pkl').set_index('barra'); H = pd.read_pickle('homolog2.pkl').set_index('barra')
V2 = pd.read_csv(DATOS / 'criterios_v2_por_barra.csv').set_index('barra')
rows = []
for b in V2.index:
    if V2.nodo_ENT[b] == b: continue
    nu, nh = U.nodo.get(b), H.nodo.get(b)
    rows.append({'barra': b, 'sustituta': V2.nodo_ENT[b], 'conf nombre': H.confianza.get(b), 'puntaje': H.puntaje.get(b), 'cambia': isinstance(nh, str) and nh != nu})
R = pd.DataFrame(rows); R.to_pickle('sustitutas.pkl')
print('barras con sustituta:', len(R), '| el nombre propio da otro nodo:', int(R.cambia.sum()), '| con confianza alta:', int((R.cambia & (R['conf nombre'] == 'Alta')).sum()))
