"""Sensibilidad del ENT corregido a la confianza de los 48 tramos imprescindibles (datos/listado_tramos.xlsx, hoja Tramos):
corregir todo (lo de la presentación) contra no corregir los tramos de confianza baja (y también media+baja), con los
4 métodos en X. Métricas iguales a las de la presentación: barras con troncal distinta a PN2604 y MM$/mes sin signo,
sobre las barras comparadas. Escribe datos/sens_confianza.csv. Correr desde scripts/referido."""
exec(open('dos_por_dos.py').read().split("todos = list(bloques)")[0])
DAT = '/home/user/Minimo-Camino-Electrico---Balance-de-Potencia/analisis_criterios/datos/'
T = pd.read_excel(DAT + 'listado_tramos.xlsx', sheet_name='Tramos', header=1)
def bloques_de(codigos):   # bloques que contienen alguno de esos tramos (los paralelos llevan sufijo _1de2, _2de2)
    cod = set(codigos)
    return {b for b, idx in bloques.items() for i in idx
            if oper.loc[i, 'Nombre'] in cod or str(oper.loc[i, 'Nombre']).rsplit('_', 1)[0] in cod}
baja = bloques_de(T.loc[T.Confianza == 'Baja', 'Código ENT']); media = bloques_de(T.loc[T.Confianza == 'Media', 'Código ENT'])
print('bloques baja', len(baja), 'media', len(media))
R = pd.read_csv(DAT + 'resultados_por_barra.csv', index_col='barra', encoding='utf-8-sig')
comun = R[[c for c in R.columns if c.startswith(('ENT ', 'PF '))]].dropna().index
E = pd.read_pickle(DAT + 'criterios_ev.pkl').set_index('barra')
precio = dict(zip(E.PN2604, E.precio_PN2604)); mw = E.MW_abs_h05.reindex(comun).fillna(0); PN = R.PN2604[comun]
def metr2(a):
    a = a.reindex(comun); d = (a.map(precio) - PN.map(precio)) * mw / 1000
    return int((a != PN).sum()), round(float(d.abs().sum()))
todos = list(bloques)
casos = {'Actual, sin referir': (False, None), 'Referido': (True, None), 'Ref + trafo': (True, m3), 'Ref + subestación': (True, m1)}
filas = []
for nom, (rf, an) in casos.items():
    for lab, apl in [('ENT actual', []), ('ENT corregido (todo)', todos), ('sin corregir las de confianza baja', [b for b in todos if b not in baja]),
                     ('sin corregir baja ni media', [b for b in todos if b not in baja | media])]:
        n, mm = metr2(est_f(rf, an, 'X', apl)); filas.append({'Método': nom, 'Datos': lab, 'Barras distintas a PN2604': n, 'MM$/mes': mm})
S = pd.DataFrame(filas); S.to_csv(DAT + 'sens_confianza.csv', index=False, encoding='utf-8-sig'); print(S.to_string(index=False))
