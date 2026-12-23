"""Referido + todos los trafos en 0 (y sin referir + todos en 0) con las métricas de la presentación: barras con troncal
distinta a PN2604, MM$/mes sin signo e iguales a PN2604, con ENT actual y corregido, en X. Correr desde scripts/referido."""
exec(open('dos_por_dos.py').read().split("todos = list(bloques)")[0])
DAT = '/home/user/Minimo-Camino-Electrico---Balance-de-Potencia/analisis_criterios/datos/'
R = pd.read_csv(DAT + 'resultados_por_barra.csv', index_col='barra', encoding='utf-8-sig')
comun = R[[c for c in R.columns if c.startswith(('ENT ', 'PF '))]].dropna().index
E = pd.read_pickle(DAT + 'criterios_ev.pkl').set_index('barra')
precio = dict(zip(E.PN2604, E.precio_PN2604)); mw = E.MW_abs_h05.reindex(comun).fillna(0); PN = R.PN2604[comun]
def metr2(a):
    a = a.reindex(comun); d = (a.map(precio) - PN.map(precio)) * mw / 1000
    return int((a != PN).sum()), round(float(d.abs().sum())), int((a == PN).sum())
Tm = oper['tipo'] == 'T'
print('trafos', int(Tm.sum()), int(m3.sum()), int(m1.sum()))
todos = list(bloques)
for nom, (rf, an) in {'Actual': (False, None), 'Referido': (True, None), 'Ref+trafo troncal': (True, m3),
                      'Ref+subestación': (True, m1), 'Ref+todos los trafos': (True, Tm), 'Sin referir+todos los trafos': (False, Tm)}.items():
    for lab, apl in [('ENT actual', []), ('ENT corregido', todos)]:
        print(f'{nom:28s} {lab:14s}', metr2(est_f(rf, an, 'X', apl)))
