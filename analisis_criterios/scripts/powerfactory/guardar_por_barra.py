"""Guarda en datos/resultados_por_barra.csv la troncal que PowerFactory asigna a cada barra en todos los métodos, junto con
el subsistema, la troncal PN2604 y los MW del Balance vigente. Las columnas del ENT las escribe referido/matriz_ent.py."""
exec(open('minimo_pf.py').read().split("\nif __name__ == '__main__'")[0])
S = pd.read_pickle('minimo_pf.pkl')['S']
nom = {'ref': 'Referido', 'TT': 'Ref+TT', 'MS': 'Ref+Sub', 'TO': 'Ref+Todos'}
CSV = DATOS / 'resultados_por_barra.csv'
V = pd.read_csv(CSV, index_col='barra', encoding='utf-8-sig').reindex(E.index); V.index.name = 'barra'
V['subsistema'] = E.subsistema; V['PN2604'] = PN; V['MW iny+ret'] = pd.Series(MW).reindex(V.index).fillna(0).round(3)
for (modo, regla), s in S.items():
    V['PF Actual' if modo == 'A' else f'PF {nom[regla]} {"X" if modo == "X" else "|Z|"}'] = s.reindex(V.index)
V['Ubicación en PF (cómo)'] = UB.como.reindex(V.index)
V.to_csv(CSV, encoding='utf-8-sig')
print(V.shape, 'barras con resultado PF:', int(V['PF Ref+Sub X'].notna().sum()), '| con ENT:', int(V['ENT Ref+Sub X'].notna().sum()))
