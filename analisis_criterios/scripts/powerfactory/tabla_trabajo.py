"""Tabla de trabajo contra PN2604, desde datos/resultados_por_barra.csv: una fila por método, magnitud (X o |Z|) y fuente;
el ENT va en dos bloques: datos actuales y datos corregidos. Solo barras con resultado en las tres fuentes."""
exec(open('minimo_pf.py').read().split("\nif __name__ == '__main__'")[0])
R = pd.read_csv(DATOS / 'resultados_por_barra.csv', index_col='barra', encoding='utf-8-sig')
metodos = [('Actual, sin referir', 'X', 'Actual'), ('Referido', 'X', 'Referido X'), ('Referido', '|Z|', 'Referido |Z|'),
           ('Ref + trafo troncal', 'X', 'Ref+TT X'), ('Ref + trafo troncal', '|Z|', 'Ref+TT |Z|'),
           ('Ref + subestación', 'X', 'Ref+Sub X'), ('Ref + subestación', '|Z|', 'Ref+Sub |Z|')]
cols = [c for *_, m in metodos for c in (f'ENT {m}', f'ENT corregido {m}', f'PF {m}') if c in R.columns]
comun = R[cols].dropna().index
H = {'dist': 'Barras con troncal distinta a PN2604', 'cam': 'Barras que cambian de troncal respecto al ENT con datos actuales',
     'mm': 'MM$/mes movidos (Σ |Δ precio| × MW, sin signo)', 'cl': 'Distintas: troncal más cerca / más lejos que la de PN2604 (±5 km)',
     'k100': 'Barras a >100 km de su troncal', 'd50': 'Distintas: troncal ≥50 km más cerca / más lejos que la de PN2604'}
def fila(nom, mag, fuente, x, cam='—'):
    c50 = x['Δ 50–100 km más cerca'] + x['Δ >100 km más cerca']; l50 = x['Δ 50–100 km más lejos'] + x['Δ >100 km más lejos']
    return {'Fuente de datos': fuente, 'Método': nom, 'Magnitud': mag, H['dist']: x['distintas a PN2604'], H['cam']: cam, H['mm']: x['MM$/mes'],
            H['cl']: f"{x['más cerca']}/{x['más lejos']}", H['d50']: f'{c50}/{l50}', H['k100']: x['>100 km']}
rows = [fila('PN2604 (vigente)', '—', '—', metr(PN, solo=comun))]
for c in [H['dist'], H['mm'], H['cl'], H['d50']]: rows[0][c] = '—'
for fuente, pre in [('ENT, datos actuales', 'ENT'), ('ENT, datos corregidos', 'ENT corregido'), ('PowerFactory', 'PF')]:
    for nom, mag, m in metodos:
        cam = int((R[f'ENT {m}'][comun] != R[f'ENT corregido {m}'][comun]).sum()) if pre == 'ENT corregido' else '—'
        rows.append(fila(nom, mag, fuente, metr(R[f'{pre} {m}'], solo=comun), cam))
rows[0]['Fuente de datos'], rows[0]['Método'] = 'PN2604 (vigente)', '—'
T = pd.DataFrame(rows); T.attrs['n'] = len(comun)
pd.set_option('display.width', 300, 'display.max_colwidth', 24); print('barras comunes:', len(comun)); print(T.to_string(index=False)); T.to_pickle('tabla_trabajo.pkl')
