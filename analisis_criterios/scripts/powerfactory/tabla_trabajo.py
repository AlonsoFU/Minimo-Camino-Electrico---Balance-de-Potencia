"""Tabla de trabajo contra PN2604, desde datos/resultados_por_barra.csv: una fila por método, magnitud (X o |Z|) y fuente;
para el ENT, "a → b" = datos actuales → datos corregidos. Solo barras con resultado en las tres fuentes."""
exec(open('minimo_pf.py').read().split("\nif __name__ == '__main__'")[0])
R = pd.read_csv(DATOS / 'resultados_por_barra.csv', index_col='barra', encoding='utf-8-sig')
metodos = [('Actual, sin referir', 'X', 'Actual'), ('Referido', 'X', 'Referido X'), ('Referido', '|Z|', 'Referido |Z|'),
           ('Ref + trafo troncal', 'X', 'Ref+TT X'), ('Ref + trafo troncal', '|Z|', 'Ref+TT |Z|'),
           ('Ref + subestación', 'X', 'Ref+Sub X'), ('Ref + subestación', '|Z|', 'Ref+Sub |Z|')]
cols = [c for *_, m in metodos for c in (f'ENT {m}', f'ENT corregido {m}', f'PF {m}') if c in R.columns]
comun = R[cols].dropna().index
H = {'dist': 'Barras con troncal distinta a PN2604', 'cam': 'Barras que cambian de troncal al corregir el ENT',
     'mm': 'MM$/mes movidos (Σ |Δ precio| × MW, sin signo)', 'cl': 'Distintas: troncal más cerca / más lejos que la de PN2604 (±5 km)',
     'k100': 'Barras a >100 km de su troncal', 'd50': 'Distintas: troncal ≥50 km más cerca / más lejos que la de PN2604'}
def txt(x, k): return f"{x[k[0]]}/{x[k[1]]}" if isinstance(k, tuple) else f'{x[k]}'
def fila(nom, mag, datos, a, b=None, cam='—'):
    f = lambda x: x and {**x, 'c50': x['Δ 50–100 km más cerca'] + x['Δ >100 km más cerca'], 'l50': x['Δ 50–100 km más lejos'] + x['Δ >100 km más lejos']}
    a, b = f(a), f(b)
    v = lambda k: txt(a, k) if b is None else f'{txt(a, k)} → {txt(b, k)}'
    return {'Método': nom, 'Magnitud': mag, 'Datos': datos, H['dist']: v('distintas a PN2604'), H['cam']: cam, H['mm']: v('MM$/mes'),
            H['cl']: v(('más cerca', 'más lejos')), H['d50']: v(('c50', 'l50')), H['k100']: v('>100 km')}
rows = [fila('PN2604 (vigente)', '—', '—', metr(PN, solo=comun))]
for c in [H['dist'], H['mm'], H['cl'], H['d50']]: rows[0][c] = '—'
for nom, mag, m in metodos:
    a0, a1 = R[f'ENT {m}'], R[f'ENT corregido {m}']
    rows.append(fila(nom, mag, 'ENT actual → corregido', metr(a0, solo=comun), metr(a1, solo=comun), int((a0[comun] != a1[comun]).sum())))
for nom, mag, m in metodos:
    rows.append(fila(nom, mag, 'PowerFactory', metr(R[f'PF {m}'], solo=comun)))
T = pd.DataFrame(rows); T.attrs['n'] = len(comun)
pd.set_option('display.width', 300, 'display.max_colwidth', 24); print('barras comunes:', len(comun)); print(T.to_string(index=False)); T.to_pickle('tabla_trabajo.pkl')
