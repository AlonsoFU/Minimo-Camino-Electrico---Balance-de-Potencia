"""Lista de trabajo: barras cuya troncal queda a 50 km o más de diferencia (más cerca o más lejos) respecto de PN2604,
con PowerFactory (Ref + misma subestación, X) o con el ENT (Ref + subestación, X). Para revisar una por una."""
exec(open('minimo_pf.py').read().split("\nif __name__ == '__main__'")[0])
import re
pf = correr('X', 'MS'); en = ENT['Ref+Sub (X)']
COORD_MALA = {'S.CODEGUA_____110', 'S.CODEGUA_____066', 'TAPLOMAALTA___220', 'SOLDESIERTO___220', 'LANGELES______044'}
f = lambda n: (re.sub(r'\.Elm\w+', '', n.split('\\')[-2]) + ' / ' + re.sub(r'\.Elm\w+', '', n.split('\\')[-1])) if isinstance(n, str) else ''
rd = lambda x: round(x) if x == x else None   # barras sin coordenadas: sin distancia
rows = []
for b in E.index:
    if not isinstance(PN.get(b), str): continue
    kpn = km(src(b), PN[b]); r = {'Barra': b, 'MW iny+ret': round(MW.get(b, 0), 1), 'PN2604': PN[b], 'km PN2604': rd(kpn)}
    for nom, s in [('PF', pf), ('ENT', en)]:
        t = s.get(b) if isinstance(s.get(b), str) else None
        r[f'Troncal {nom}'] = t; r[f'km {nom}'] = rd(km(src(b), t)) if t else None
        r[f'Δ km {nom}'] = rd(km(src(b), t) - kpn) if t else None
        r[f'MM$/mes {nom} vs PN'] = round((precio.get(t, 0) - precio.get(PN[b], 0)) * MW.get(b, 0) / 1000, 2) if t else None
    dpf, den = r['Δ km PF'], r['Δ km ENT']
    if not ((dpf is not None and abs(dpf) >= 50) or (den is not None and abs(den) >= 50)): continue
    if b in COORD_MALA: mot = 'Coordenada mala de la barra (#309): la distancia no es real'
    elif kpn > 100 and ((r['km PF'] or 999) <= 100 or (r['km ENT'] or 999) <= 100): mot = 'PN2604 la asigna lejos; el método la deja cerca'
    elif r['Troncal PF'] and r['Troncal ENT'] and r['Troncal PF'] == r['Troncal ENT']: mot = 'PF y ENT coinciden entre sí (decisión de la red); revisar contra PN2604'
    else: mot = 'Revisar'
    r['Ubicación en PF'] = f(nodo.get(b)); r['Cómo se ubicó'] = UB.como.get(b, '')
    r['Motivo (preliminar)'] = mot; r['¿Tiene sentido? (Sí/No)'] = ''; r['Comentario'] = ''
    rows.append(r)
L = pd.DataFrame(rows)
# márgenes (margen_pf.py y referido/margen_ent.py): ¿la troncal de PN2604 es un casi empate con la elegida?
MP = pd.read_csv(DATOS / 'margen_pf.csv', index_col='barra', encoding='utf-8-sig')
ME = pd.read_csv(DATOS / 'margen_ent.csv', index_col='barra', encoding='utf-8-sig')
L['PF: PN2604 queda a +% (distancia eléctrica)'] = L.Barra.map(MP['PN2604 queda a +%'])
L['PF: margen con la 2ª troncal %'] = L.Barra.map(MP['margen %'])
L['ENT: margen con la 2ª troncal %'] = L.Barra.map(ME['actual: margen %'])
def afinar(r):
    m = r['Motivo (preliminar)']
    if m.startswith(('Coordenada', 'PN2604 la asigna lejos')):
        return m
    e = r['PF: PN2604 queda a +% (distancia eléctrica)']
    if r['Troncal PF'] == r['PN2604']:
        return 'Solo el ENT difiere de PN2604; PowerFactory coincide con PN2604'
    if e == e and e < 5:
        return f'Casi empate en PowerFactory: la troncal de PN2604 queda solo {e:.1f} % más lejos'
    if e == e and e >= 5:
        return f'{m} (en PowerFactory la troncal de PN2604 queda {e:.0f} % más lejos)'
    return m
L['Motivo (preliminar)'] = L.apply(afinar, axis=1)
cols = [c for c in L.columns if c not in ('¿Tiene sentido? (Sí/No)', 'Comentario')] + ['¿Tiene sentido? (Sí/No)', 'Comentario']
L = L[cols].sort_values(['Motivo (preliminar)', 'MW iny+ret'], ascending=[True, False])
pd.to_pickle(L, 'revisar_50.pkl')
print('barras a revisar (≥50 km de diferencia con PN2604 en PF o ENT):', len(L)); print(L['Motivo (preliminar)'].str.replace(r'[\d,.]+ %', 'x %', regex=True).str[:70].value_counts().to_dict())
print('solo por PF:', int(((L['Δ km PF'].abs() >= 50) & ~(L['Δ km ENT'].abs() >= 50)).sum()), '| solo por ENT:', int((~(L['Δ km PF'].abs() >= 50) & (L['Δ km ENT'].abs() >= 50)).sum()), '| ambos:', int(((L['Δ km PF'].abs() >= 50) & (L['Δ km ENT'].abs() >= 50)).sum()))
