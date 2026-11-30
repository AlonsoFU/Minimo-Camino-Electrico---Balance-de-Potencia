"""Tabla de trabajo contra PN2604 (formato original), desde datos/resultados_por_barra.csv: una fila por método y fuente;
para el ENT, datos actuales → corregidos. Solo barras con resultado en las tres fuentes. También guarda la matriz."""
exec(open('minimo_pf.py').read().split("\nif __name__ == '__main__'")[0])
R = pd.read_csv(DATOS / 'resultados_por_barra.csv', index_col='barra')
metodos = [('Actual, sin referir', 'Actual'), ('Referido, X', 'Referido X'), ('Referido, R', 'Referido R'), ('Ref + trafo troncal, X', 'Ref+TT X'),
           ('Ref + trafo troncal, R', 'Ref+TT R'), ('Ref + subestación, X', 'Ref+Sub X'), ('Ref + subestación, R', 'Ref+Sub R')]
cols = [c for _, m in metodos for c in (f'ENT {m}', f'ENT corregido {m}', f'PF {m}') if c in R.columns]
comun = R[cols].dropna().index
def par(a, b, k): return f'{a[k]}' if b is None else f'{a[k]} → {b[k]}'
def par2(a, b, k1, k2): return f'{a[k1]}/{a[k2]}' if b is None else f'{a[k1]}/{a[k2]} → {b[k1]}/{b[k2]}'
def fila(nom, datos, a, b=None, cam='—'):
    d50 = lambda x: {**x, 'c50': x['Δ 50–100 km más cerca'], 'l50': x['Δ 50–100 km más lejos'], 'c100': x['Δ >100 km más cerca'], 'l100': x['Δ >100 km más lejos']}
    a = d50(a); b = d50(b) if b else None
    return {'Método': nom, 'Datos': datos, 'Distintas a PN2604': par(a, b, 'distintas a PN2604'), 'Cambian al corregir (mismo método)': cam, 'MM$/mes': par(a, b, 'MM$/mes'),
            'Más cerca / más lejos': par2(a, b, 'más cerca', 'más lejos'), '>100 km': par(a, b, '>100 km'),
            'Δ 50–100 km cerca / lejos': par2(a, b, 'c50', 'l50'), 'Δ >100 km cerca / lejos': par2(a, b, 'c100', 'l100')}
rows = [fila('PN2604', '—', metr(PN, solo=comun))]
for nom, m in metodos:
    a0, a1 = R[f'ENT {m}'], R[f'ENT corregido {m}']
    rows.append(fila(nom, 'ENT actual → corregido', metr(a0, solo=comun), metr(a1, solo=comun), int((a0[comun] != a1[comun]).sum())))
for nom, m in metodos:
    rows.append(fila(nom, 'PowerFactory', metr(R[f'PF {m}'], solo=comun)))
T = pd.DataFrame(rows); T.attrs['n'] = len(comun)
pd.set_option('display.width', 260, 'display.max_colwidth', 30); print('barras comunes:', len(comun)); print(T.to_string(index=False)); T.to_pickle('tabla_trabajo.pkl')
