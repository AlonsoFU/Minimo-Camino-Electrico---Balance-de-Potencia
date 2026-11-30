"""Lista de trabajo: barras cuya troncal queda a 50 km o más de diferencia (más cerca o más lejos) respecto de PN2604,
con PowerFactory (Ref + misma subestación, X) o con el ENT (Ref + subestación, X). Para revisar una por una."""
exec(open('minimo_pf.py').read().split("\nif __name__ == '__main__'")[0])
import re
pf = correr('X', 'MS'); en = ENT['Ref+Sub (X)']
COORD_MALA = {'S.CODEGUA_____110', 'S.CODEGUA_____066', 'TAPLOMAALTA___220', 'SOLDESIERTO___220', 'LANGELES______044'}
f = lambda n: (re.sub(r'\.Elm\w+', '', n.split('\\')[-2]) + ' / ' + re.sub(r'\.Elm\w+', '', n.split('\\')[-1])) if isinstance(n, str) else ''
rows = []
for b in E.index:
    if not isinstance(PN.get(b), str): continue
    kpn = km(src(b), PN[b]); r = {'Barra': b, 'MW iny+ret': round(MW.get(b, 0), 1), 'PN2604': PN[b], 'km PN2604': round(kpn)}
    for nom, s in [('PF', pf), ('ENT', en)]:
        t = s.get(b) if isinstance(s.get(b), str) else None
        r[f'Troncal {nom}'] = t; r[f'km {nom}'] = round(km(src(b), t)) if t else None
        r[f'Δ km {nom}'] = round(km(src(b), t) - kpn) if t else None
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
L = pd.DataFrame(rows).sort_values(['Motivo (preliminar)', 'MW iny+ret'], ascending=[True, False])
pd.to_pickle(L, 'revisar_50.pkl')
print('barras a revisar (≥50 km de diferencia con PN2604 en PF o ENT):', len(L)); print(L['Motivo (preliminar)'].value_counts().to_dict())
print('solo por PF:', int(((L['Δ km PF'].abs() >= 50) & ~(L['Δ km ENT'].abs() >= 50)).sum()), '| solo por ENT:', int((~(L['Δ km PF'].abs() >= 50) & (L['Δ km ENT'].abs() >= 50)).sum()), '| ambos:', int(((L['Δ km PF'].abs() >= 50) & (L['Δ km ENT'].abs() >= 50)).sum()))
