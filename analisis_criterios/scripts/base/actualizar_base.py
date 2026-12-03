"""Base del análisis desde el Balance vigente: lista de barras y troncal PN2604 (hoja 04), precios (hoja 03), MW (hoja 05),
subsistema (Base_Potencia, hoja 03) y barra sustituta en el ENT (misma lógica del módulo minimo_camino).
Actualiza datos/criterios_ev.pkl: agrega las barras nuevas del Balance y refresca subsistema, sustituta, PN2604, precio y MW
de todas. Todo lo demás (motor ENT, PowerFactory, tablas) parte de este archivo, así que se corre PRIMERO cuando cambia el
Balance. Los archivos se toman de scripts/powerfactory/config.py (variables PF_BALANCE y PF_BASE_POTENCIA)."""
import sys
import warnings
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'powerfactory'))
from config import BALANCE_REPO, BALANCE_XLSM, BASE_POT, DATOS, INSUMOS   # noqa: E402

sys.path.insert(0, str(BALANCE_REPO / 'src/minimo_camino/domain'))
import minimo_camino as mc   # noqa: E402

warnings.filterwarnings('ignore')
FIJACION = 'PN2604'

a4 = pd.read_excel(BALANCE_XLSM, sheet_name='04. ASOCIACIÓN DE BARRAS', header=None, usecols='B:D').iloc[4:]
a4.columns = ['f', 'barra', 'troncal']
pn = a4[a4.f == FIJACION].dropna(subset=['barra']).drop_duplicates('barra').set_index('barra').troncal
p3 = pd.read_excel(BALANCE_XLSM, sheet_name='03. PRECIOS DE NUDO', header=None, usecols='B:D').iloc[4:]
p3.columns = ['f', 't', 'precio']
precio = p3[p3.f == FIJACION].set_index('t').precio.astype(float)
bf = pd.read_excel(BALANCE_XLSM, sheet_name='05. BALANCE FÍSICO', header=None).iloc[6:][[7, 13, 14]]
bf.columns = ['barra', 'mw', 'tipo']; bf['mw'] = pd.to_numeric(bf.mw, errors='coerce').fillna(0); bf = bf[bf.tipo != 'Tx']
mw_net = bf.groupby('barra').mw.sum(); mw_abs = bf.mw.abs().groupby(bf.barra).sum()

# subsistema: Base_Potencia vigente + revisión del módulo (barras del Balance sin Base de Potencia)
base = pd.read_excel(BASE_POT, sheet_name='03 INPUT DS SUBSISTEMAS', usecols='B:C', header=None)
base.columns = base.iloc[3].values; base = base.iloc[4:].reset_index(drop=True)
rev = pd.read_csv(BALANCE_REPO / 'data/minimo_camino/revision/2025/pre/revision_subsistemas.csv')
base = pd.concat([base, rev[['barra_balance_fisico', 'subsistema']].rename(columns={'barra_balance_fisico': 'Barra', 'subsistema': 'Subsistema'})],
                 ignore_index=True).dropna(subset=['Barra']).drop_duplicates('Barra')
sub_b = {b: v for b, v in zip(base.Barra, base.Subsistema) if isinstance(v, str) and v.strip()}   # vacío = sin subsistema
pncp = pd.read_excel(INSUMOS / 'Barras_PNCP.xlsx', sheet_name='barras', usecols='B:E', header=None)
for i in range(10):
    if any('NombrePNCP' in str(v) for v in pncp.iloc[i].values):
        pncp.columns = pncp.iloc[i].values; pncp = pncp.iloc[i + 1:]; break
sub_t = dict(zip(pncp['NombreEnt'].dropna(), pncp.dropna(subset=['NombreEnt'])['Subsistema']))   # subsistema de cada troncal

# sustituta en el ENT para las barras que el ENT no tiene (misma función del módulo + revisión)
barras = mc.cargar_barras(str(next(INSUMOS.glob('Ent*.xlsx')))); ents = set(barras['Barra'].dropna())
sin_ent = [b for b in pn.index if b not in ents]
mapeo = mc.generar_mapeo_sin_ent(sorted(ents), sin_ent)
ref = rev.drop_duplicates('barra_balance_fisico').set_index('barra_balance_fisico')['barra_referencia']
for b in sin_ent:
    if b in ref.index and ref[b] in ents:
        mapeo[b] = (ref[b], 'REVISION_SUBSISTEMAS')

P = DATOS / 'criterios_ev.pkl'
E = pd.read_pickle(P).set_index('barra')
nuevas = [b for b in pn.index if b not in E.index]
E = E.reindex(list(E.index) + nuevas)
ant = E[['subsistema', 'sustituta', 'PN2604']].copy()
for b in E.index:
    nodo = b if b in ents else (mapeo.get(b, (None,))[0] or None)
    # sin Base de Potencia ni revisión: el subsistema de su troncal PN2604 (las troncales candidatas son del mismo subsistema)
    E.loc[b, 'subsistema'] = sub_b.get(b) or sub_t.get(pn.get(b))
    E.loc[b, 'sustituta'] = '' if b in ents else (nodo or 'SIN_MATCH')
    E.loc[b, 'PN2604'] = pn.get(b)
    E.loc[b, 'precio_PN2604'] = precio.get(pn.get(b))
    E.loc[b, 'MW_neto_h05'] = round(mw_net.get(b, 0), 3); E.loc[b, 'MW_abs_h05'] = round(mw_abs.get(b, 0), 3)
for c in ('afectada_287', 'afectada_288'):
    E[c] = E[c].fillna(False).astype(bool)
ya_no = [b for b in E.index if b not in pn.index]
E = E.drop(index=ya_no)
viejas = [b for b in E.index if b not in nuevas]
print(f'Balance: {Path(BALANCE_XLSM).name} | fijación {FIJACION} | barras {len(pn)} | nuevas {len(nuevas)} | ya no están {len(ya_no)}')
print('barras nuevas con MW:', int((E.loc[nuevas, 'MW_abs_h05'] > 0).sum()), '| MW', round(E.loc[nuevas, 'MW_abs_h05'].sum(), 1), 'de', round(mw_abs.sum(), 1))
for c in ['subsistema', 'sustituta', 'PN2604']:
    d = [(b, ant.loc[b, c], E.loc[b, c]) for b in viejas if (ant.loc[b, c] != E.loc[b, c]) and not (pd.isna(ant.loc[b, c]) and pd.isna(E.loc[b, c]))]
    print(f'{c}: cambian {len(d)} barras de las {len(viejas)} anteriores', d[:6])
coh = [b for b in E.index if b in sub_b and sub_t.get(pn.get(b)) is not None]
print('subsistema de la barra = subsistema de su troncal PN2604 en', sum(1 for b in coh if sub_b[b] == sub_t[pn[b]]), 'de', len(coh), '| inferidos así:', sum(1 for b in E.index if b not in sub_b))
print('sin subsistema:', int(E.subsistema.isna().sum()), list(E.index[E.subsistema.isna()])[:10])
print('nuevas: en el ENT', sum(1 for b in nuevas if b in ents), '| con sustituta', sum(1 for b in nuevas if E.loc[b, 'sustituta'] not in ('', 'SIN_MATCH')),
      '| SIN_MATCH', sum(1 for b in nuevas if E.loc[b, 'sustituta'] == 'SIN_MATCH'))
E.reset_index().rename(columns={'index': 'barra'}).to_pickle(P); print('→', P, len(E))
