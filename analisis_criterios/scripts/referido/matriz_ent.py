"""Matriz completa con datos del ENT, barra por barra: Actual, Referido, Ref + trafo troncal (TT), Ref + misma
subestación (MS) y Ref + todos los trafos en 0, con X y |Z|, con datos actuales y corregidos (los tramos que difieren, al valor sugerido de la
validación). Se agrega a datos/resultados_por_barra.csv."""
exec(open('dos_por_dos.py').read().split("todos = list(bloques)")[0])
todos = list(bloques)
CSV = '/home/user/Minimo-Camino-Electrico---Balance-de-Potencia/analisis_criterios/datos/resultados_por_barra.csv'
R = pd.read_csv(CSV, index_col='barra')
# universo de barras y columnas base desde datos/criterios_ev.pkl (lo arma base/actualizar_base.py con el Balance vigente)
_E = pd.read_pickle(CSV.replace('resultados_por_barra.csv', 'criterios_ev.pkl')).set_index('barra')
R = R.reindex(_E.index); R.index.name = 'barra'
R['subsistema'] = _E.subsistema; R['PN2604'] = _E.PN2604; R['MW iny+ret'] = _E.MW_abs_h05
casos = {'Actual': (False, None, 'X'), 'Referido X': (True, None, 'X'), 'Referido |Z|': (True, None, 'Z'),
         'Ref+TT X': (True, m3, 'X'), 'Ref+TT |Z|': (True, m3, 'Z'), 'Ref+Sub X': (True, m1, 'X'), 'Ref+Sub |Z|': (True, m1, 'Z'),
         'Ref+Todos X': (True, oper['tipo'] == 'T', 'X'), 'Ref+Todos |Z|': (True, oper['tipo'] == 'T', 'Z')}
for nom, (rf, an, modo) in casos.items():
    a0 = est_f(rf, an, modo, []); a1 = est_f(rf, an, modo, todos)
    col0, col1 = f'ENT {nom}', f'ENT corregido {nom}'
    if col0 in R.columns:   # verificación contra lo guardado
        com = R.index.intersection(a0.index); print(f'{col0:22s} reproduce lo guardado en {int((R.loc[com, col0] == a0.reindex(com)).sum())} de {R.loc[com, col0].notna().sum()}')
    if col1 in R.columns:
        com = R.index.intersection(a1.index); print(f'{col1:22s} reproduce lo guardado en {int((R.loc[com, col1] == a1.reindex(com)).sum())} de {R.loc[com, col1].notna().sum()}')
    R[col0] = a0.reindex(R.index); R[col1] = a1.reindex(R.index)
orden = ['subsistema', 'PN2604', 'MW iny+ret'] + [f'ENT {n}' for n in casos] + [f'ENT corregido {n}' for n in casos] + [c for c in R.columns if c.startswith('PF ')] + ['Ubicación en PF (cómo)']
R = R[[c for c in orden if c in R.columns]]
R.to_csv(CSV, encoding='utf-8-sig'); print(R.shape); print(list(R.columns))
