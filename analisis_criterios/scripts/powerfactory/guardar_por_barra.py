"""Guarda en el repo la troncal asignada a cada barra en todos los métodos calculados (para no depender de intermedios)."""
import sqlite3
exec(open('minimo_pf.py').read().split("\nif __name__ == '__main__'")[0])
S = pd.read_pickle('minimo_pf.pkl')['S']
c = sqlite3.connect(REGISTRO)
def corregido(base, pid):
    s = base.copy(); ch = pd.read_sql(f'select barra, troncal_nueva from cambios where prueba_id = {pid}', c); s.loc[ch.barra] = ch.troncal_nueva.values; return s
ex = ENT.reindex(E.index)
nom = {'ref': 'Referido', 'TT': 'Ref+TT', 'MS': 'Ref+Sub'}
D = pd.DataFrame({'subsistema': E.subsistema, 'PN2604': PN, 'MW iny+ret': pd.Series(MW).reindex(E.index),
                  'ENT Actual': ex['Hoy (módulo)'], 'ENT Referido X': ex['Referido (X)'], 'ENT Referido R': ex['Referido (|Z|)'],
                  'ENT Ref+Sub X': ex['Ref+Sub (X)'], 'ENT Ref+Sub R': ex['Ref+Sub (|Z|)'],
                  'ENT corregido Ref+Sub X': corregido(ex['Ref+Sub (X)'], 27236), 'ENT corregido Ref+Sub R': corregido(ex['Ref+Sub (|Z|)'], 42458)})
for (modo, regla), s in S.items(): D[f'PF {nom[regla]} {"X" if modo == "X" else "R"}'] = s.reindex(E.index)
D['Ubicación en PF (cómo)'] = UB.como.reindex(E.index)
D.index.name = 'barra'; D.to_csv(DATOS / 'resultados_por_barra.csv', encoding='utf-8-sig')
print(D.shape, list(D.columns))
