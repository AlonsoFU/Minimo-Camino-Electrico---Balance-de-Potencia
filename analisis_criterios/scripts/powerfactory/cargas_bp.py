"""Ubica las barras de facturación en la red PF usando la asociación oficial del Base_Potencia: cada carga de
PowerFactory (nombre + grid) tiene su barra de facturación (hoja 01). La barra queda en el nodo donde se conectan
sus cargas (el que concentra más cargas)."""
import re, collections
BASE_POT = '/root/.claude/uploads/aef6561c-d05e-5d6f-b069-1de59162b42e/6ccbeafd-Base_Potencia_2610_def.xlsx'   # Base_Potencia del mismo período que el modelo
exec(open('red_pf.py').read().split("if __name__")[0])
CG = leer('cargas')
CG['grid'] = CG.ruta_elemento.str.extract(r'\\([^\\]+)\.ElmNet\\')[0]
CG['nodo'] = [raiz(r) if r else None for r in CG.ruta_barra]
BP = pd.read_excel(BASE_POT, sheet_name='01 INPUT DS RETIROS', header=3)
BP = BP[['Carga DS', 'Grid', 'Barra Fact Asoc']].dropna().astype(str).apply(lambda s: s.str.strip())
m = BP.merge(CG, left_on=['Carga DS', 'Grid'], right_on=['carga', 'grid'], how='left')
print('cargas Base_Potencia:', len(BP), '| encontradas en PF (nombre + grid):', m.nodo.notna().sum())
m2 = m[m.nodo.isna()].drop(columns=CG.columns).merge(CG.drop_duplicates('carga'), left_on='Carga DS', right_on='carga', how='left')   # solo por nombre si el grid no calza
print('  más solo por nombre:', m2.nodo.notna().sum())
mm = pd.concat([m[m.nodo.notna()].assign(via='nombre + grid'), m2[m2.nodo.notna()].assign(via='solo nombre')])
por = mm.groupby('Barra Fact Asoc').nodo.agg(lambda s: collections.Counter(s).most_common())
ub = pd.DataFrame({'nodo_cargas': por.map(lambda l: l[0][0]), 'cargas_en_nodo': por.map(lambda l: l[0][1]), 'cargas_total': por.map(lambda l: sum(n for _, n in l)), 'nodos_distintos': por.map(len)})
ub.to_pickle('ubicacion_cargas.pkl')
print('barras de facturación ubicadas por sus cargas:', len(ub), '| con todas sus cargas en un mismo nodo:', int((ub.nodos_distintos == 1).sum()))
