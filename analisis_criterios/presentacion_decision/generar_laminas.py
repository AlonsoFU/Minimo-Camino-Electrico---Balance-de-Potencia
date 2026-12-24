"""Genera las láminas con cifras de la presentación de decisión, todas desde los datos vigentes (nada escrito a mano):
datos/resultados_por_barra.csv, el Balance (hojas 03 y 05), márgenes, pf_vs_ent, efecto_por_empresa y la lista ≥50 km.
Correr DESPUÉS de scripts/recalcular_todo.sh.   Uso: python3 generar_laminas.py <carpeta project/slides del deck>
Las opciones se comparan con X; las filas se ordenan de menor a mayor plata movida respecto de PN2604.
Con RESUMIDA=1 genera la versión resumida (menos columnas; generación/retiros y empresas pasan a complementario)."""
import os
import re
import math
import sys
import warnings
from pathlib import Path

import pandas as pd

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts' / 'powerfactory'))
from config import BALANCE_XLSM, DATOS, INSUMOS, balance_mes   # noqa: E402

warnings.filterwarnings('ignore')
SAL = Path(sys.argv[1]) if len(sys.argv) > 1 else AQUI / 'slides'
SAL.mkdir(parents=True, exist_ok=True)
RES = os.environ.get('RESUMIDA') == '1'
COMPL = {'lados', 'ap-empresas-met', 'ap-empresas', 'precios'}   # en la resumida van al material complementario
bf, FIJ, MES = balance_mes()   # hoja 05: filas vigentes en el mes del balance; fijación de ese mes (hoja 01)
REC = 'PF Ref+Sub X'          # opción recomendada
HOY = 'ENT Actual'            # cálculo actual con el ENT
NOM = {'PF Actual': ('PowerFactory', 'Actual, sin referir'), 'PF Referido X': ('PowerFactory', 'Referido'),
       'PF Ref+Todos X': ('PowerFactory', 'Ref + todos los trafos'), 'PF Ref+Sub X': ('PowerFactory', 'Ref + subestación troncal'),
       'ENT Actual': ('ENT actual', 'Actual, sin referir'), 'ENT Referido X': ('ENT actual', 'Referido'),
       'ENT Ref+Todos X': ('ENT actual', 'Ref + todos los trafos'), 'ENT Ref+Sub X': ('ENT actual', 'Ref + subestación troncal'),
       'ENT corregido Actual': ('ENT corregido', 'Actual, sin referir'), 'ENT corregido Referido X': ('ENT corregido', 'Referido'),
       'ENT corregido Ref+Todos X': ('ENT corregido', 'Ref + todos los trafos'), 'ENT corregido Ref+Sub X': ('ENT corregido', 'Ref + subestación troncal')}

# ------------------------------------------------------------------ datos
R = pd.read_csv(DATOS / 'resultados_por_barra.csv', index_col='barra', encoding='utf-8-sig')
EV = pd.read_pickle(DATOS / 'criterios_ev.pkl').set_index('barra')
cols_fuente = [c for c in R.columns if c.startswith(('ENT ', 'PF '))]
comun = R[cols_fuente].dropna().index
N, NTOT = len(comun), len(R)
p3 = pd.read_excel(BALANCE_XLSM, sheet_name='03. PRECIOS DE NUDO', header=None, usecols='B:D').iloc[4:]
p3.columns = ['f', 't', 'precio']
precio = p3[p3.f == FIJ].set_index('t').precio.astype(float).to_dict()
bf = bf[bf.tipo != 'Tx']
iny_t = bf[bf.mw > 0].groupby('barra').mw.sum(); ret_t = -bf[bf.mw < 0].groupby('barra').mw.sum()
MWTOT = float(iny_t.sum() + ret_t.sum())
iny = iny_t.reindex(comun).fillna(0); ret = ret_t.reindex(comun).fillna(0); mw = iny + ret
PN = R.PN2604; pv = PN[comun].map(precio)
COB, COB_I, COB_R = 100 * mw.sum() / MWTOT, 100 * iny.sum() / iny_t.sum(), 100 * ret.sum() / ret_t.sum()   # % de los MW del Balance en las barras comparadas
TOT = float((pv * mw).sum() / 1000); TOT_I = float((pv * iny).sum() / 1000); TOT_R = float((pv * ret).sum() / 1000)
cdf = pd.read_excel(INSUMOS / 'conversor_coordenadas_Nodos.xlsx', sheet_name=0, header=None)
cdf.columns = cdf.iloc[3].values; cdf = cdf.iloc[4:]
coord = {r['BarraFacturación']: (float(r['Latitud']), float(r['Longitud'])) for _, r in cdf[['BarraFacturación', 'Latitud', 'Longitud']].dropna().iterrows()}


def km(a, b):
    if a not in coord or b not in coord:
        return math.nan
    la1, lo1 = map(math.radians, coord[a]); la2, lo2 = map(math.radians, coord[b])
    return 2 * 6371 * math.asin(math.sqrt(math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2))


def src(b):
    s = EV.sustituta.get(b)
    return b if b in coord else (s if isinstance(s, str) and s and s != 'SIN_MATCH' else b)


def medir(col):
    a = R[col][comun]; d = a.map(precio) - pv; rel = 100 * d / pv
    dt, di, dr = d * mw / 1000, d * iny / 1000, d * ret / 1000
    ch = comun[(a != PN[comun]).values]
    dk = pd.Series({b: km(src(b), a[b]) - km(src(b), PN[b]) for b in ch}, dtype=float)
    k100 = sum(1 for b in comun if km(src(b), a[b]) > 100)
    lej50 = dk[dk.abs() > 50].index
    return {'col': col, 'distintas': len(ch), 'dist_mw': int((mw[ch] > 0).sum()), 'baja': dt[dt < 0].sum(), 'sube': dt[dt > 0].sum(), 'abs': dt.abs().sum(),
            'iny-': di[di < 0].sum(), 'iny+': di[di > 0].sum(), 'iny': di.sum(), 'ret-': dr[dr < 0].sum(), 'ret+': dr[dr > 0].sum(), 'ret': dr.sum(),
            'n_baja': int((d < 0).sum()), 'n_sube': int((d > 0).sum()), 'prom_baja': rel[d < 0].mean(), 'prom_sube': rel[d > 0].mean(),
            'prom_total': 100 * d.mean() / pv.mean(), 'n5': int((rel.abs() > 5).sum()),
            'cerca': int((dk < 0).sum()), 'lejos': int((dk > 0).sum()), 'igual': int(len(ch) - (dk < 0).sum() - (dk > 0).sum()), 'c50': int((dk < -50).sum()), 'l50': int((dk > 50).sum()), 'k100': k100,
            'plata50': dt.abs().reindex(lej50).sum()}


M = pd.DataFrame([medir(c) for c in NOM]).set_index('col').sort_values('abs')
ORDEN = list(M.index)
K100_PN = sum(1 for b in comun if km(src(b), PN[b]) > 100)

# ------------------------------------------------------------------ formato
es = lambda x, d=0: f'{x:,.{d}f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
sg = lambda x, d=0: ('+' if round(x, d) > 0 else ('−' if round(x, d) < 0 else '')) + es(abs(x), d)
miles = lambda x: es(round(x, -2))
pc = lambda x, d=0: es(x, d) + ' %'


def clases(col):
    return ('c-tf', 'c-nf', ' rec') if col == REC else ('c-t', 'c-n', '')


def escala(maximo, ancho, texto=60):
    return (ancho - texto - 10) / maximo if maximo else 0


def barra_izq(v, esc, txt=None, cb='bb', cn='nb'):
    return f'<div class="z-b"><p class="{cn}">{txt or sg(v)}</p><div class="{cb}" style="width:{max(2, round(abs(v) * esc))}px"></div></div>'


def barra_der(v, esc, txt=None, cb='bs', cn='ns'):
    return f'<div class="z-s"><div class="{cb}" style="width:{max(2, round(abs(v) * esc))}px"></div><p class="{cn}">{txt or sg(v)}</p></div>'


def escribe(nombre, html):
    html = html.replace(' · ', ' / ')   # separador entre cifras de una misma celda: slash
    # encabezado + unidad: dos <p> propios (el editor de láminas no respeta el tamaño de un <span>)
    html = re.sub(r'<p class="([^"]+)">((?:(?!</p>).)*?)<br><span style="[^"]*">([^<]*)</span></p>',
                  r'<div class="\1 hx"><p>\2</p><p class="u">\3</p></div>', html)
    html = re.sub(r'<span style="[^"]*">([^<]*)</span>', r'\1', html)
    if RES and nombre in COMPL and 'class="eyebrow"' not in html:
        html = re.sub(r'<section ([^>]*)>\n', r'<section class="compl" \1>\n<p class="eyebrow">MATERIAL COMPLEMENTARIO</p>\n', html, count=1)
    (SAL / f'{nombre}.html').write_text(html, encoding='utf-8'); print('→', nombre)


BAL = 'Balance de Potencia 2610 def (octubre 2026)'
rec, hoy = M.loc[REC], M.loc[HOY]

def con_signo(v):
    return ('+' if v > 0 else '−' if v < 0 else '') + es(abs(v))


# ------------------------------------------------------------------ lámina: plata
eb, esu = escala(-M.baja.min(), 300, 105), escala(M.sube.max(), 380, 70); e1 = min(eb, esu)
filas = [f'<div class="fila tot">\n<p class="c-tf">Total comparado</p><p class="c-tf">{es(N)} barras</p><div class="z-b"></div><div class="z-s"></div><p></p><p class="c-nf">{miles(TOT)}</p><p class="c-nf">100 %</p>\n</div>']
for c in ORDEN:
    r = M.loc[c]; ct, cn, rc = clases(c)
    filas.append(f'<div class="fila{rc}">\n<p class="{ct}">{NOM[c][0]}</p><p class="{ct}">{NOM[c][1]}</p>\n{barra_izq(r.baja, e1)}\n{barra_der(r.sube, e1)}\n'
                 f'<p class="{cn}">{con_signo(r.baja + r.sube)}</p><p class="{cn}">{es(r["abs"])}</p><p class="{cn}">{pc(100 * r["abs"] / TOT, 2)}</p>\n</div>')
if RES:   # misma tabla que la completa (con % del total); cambian las notas
    escribe('plata', f'''<section id="plata" data-transition="fade">
<h2>Impacto económico: cuánto mueve cada opción</h2>
<div class="chart">
<div class="grp-p">
<div></div><p class="g-pn">MM$/mes = MW × cambio de precio de nudo</p><div></div>
</div>
<div class="cab">
<p class="c-h">Datos</p><p class="c-h">Método</p><p class="c-hb">← Baja el precio<br><span style="font-size:18px; font-weight:400; color:#6B7488">MM$</span></p><p class="c-hs">Sube el precio →<br><span style="font-size:18px; font-weight:400; color:#6B7488">MM$</span></p><p class="c-hn">Suma<br><span style="font-size:18px; font-weight:400; color:#6B7488">con signo, MM$</span></p><p class="c-hn">Total abs.<br><span style="font-size:18px; font-weight:400; color:#6B7488">sin signo, MM$</span></p><p class="c-hn">% del total<br><span style="font-size:18px; font-weight:400; color:#6B7488">comparado</span></p>
</div>
{chr(10).join(filas)}
</div>
<div class="pie-chart">
<p class="nota">Total abs. = generación + retiros. Total comparado = MW × precio vigente. MW de octubre 2026; {es(N)} de {es(NTOT)} barras, {pc(COB)} de los MW.</p>
</div>
<aside>Cada fila es una combinación de datos y método. Azul a la izquierda: plata de barras cuyo precio baja. Naranjo a la derecha: plata de barras cuyo precio sube. Suma: con signo; Total abs.: sin signo. La fila Total comparado es la potencia valorizada de las barras comparadas (inyección más retiro a precio vigente), unos {es(TOT / 1000)} mil millones al mes; la última columna es el total abs. como porcentaje de ella: el cálculo actual con el ENT mueve {es(hoy["abs"])} millones ({pc(100 * hoy["abs"] / TOT, 2)}) y la opción recomendada {es(rec["abs"])} ({pc(100 * rec["abs"] / TOT, 2)}). Se comparan {es(N)} de las {es(NTOT)} barras del Balance, con {pc(COB)} de los MW. La separación entre generación y retiros y el efecto por empresa están en el material complementario.</aside>
</section>
''')
else:
  escribe('plata', f'''<section id="plata" data-transition="fade">
<h2>Impacto económico: cuánto mueve cada opción</h2>
<div class="chart">
<div class="grp-p">
<div></div><p class="g-pn">MM$/mes = MW × cambio de precio de nudo</p><div></div>
</div>
<div class="cab">
<p class="c-h">Datos</p><p class="c-h">Método</p><p class="c-hb">← Baja el precio<br><span style="font-size:18px; font-weight:400; color:#6B7488">MM$</span></p><p class="c-hs">Sube el precio →<br><span style="font-size:18px; font-weight:400; color:#6B7488">MM$</span></p><p class="c-hn">Suma<br><span style="font-size:18px; font-weight:400; color:#6B7488">con signo, MM$</span></p><p class="c-hn">Total abs.<br><span style="font-size:18px; font-weight:400; color:#6B7488">sin signo, MM$</span></p><p class="c-hn">% del total<br><span style="font-size:18px; font-weight:400; color:#6B7488">comparado</span></p>
</div>
{chr(10).join(filas)}
</div>
<div class="pie-chart">
<p class="nota">Total abs. = generación + retiros. Total comparado = MW × precio vigente. MW de octubre 2026; {es(N)} de {es(NTOT)} barras, {pc(COB)} de los MW.</p>
</div>
<aside>Cada fila es una combinación de datos y método. Azul a la izquierda: plata de barras cuyo precio baja. Naranjo a la derecha: plata de barras cuyo precio sube. Total es la suma sin signo, y al lado va qué porcentaje es de la potencia valorizada de las barras comparadas (inyección más retiro a precio vigente, unos {es(TOT / 1000)} mil millones al mes). Se comparan {es(N)} de las {es(NTOT)} barras del Balance, que tienen {pc(COB)} de los MW. El cálculo actual con el ENT mueve {es(hoy["abs"])} millones al mes, {pc(100 * hoy["abs"] / TOT, 2)} de la plata. La opción recomendada mueve {es(rec["abs"])}, {pc(100 * rec["abs"] / TOT, 2)}. La separación entre generación y retiros va en la lámina siguiente. Con |Z| (R y X) los resultados son parecidos en la mayoría de las opciones y peores con PowerFactory; el detalle está en el Excel.</aside>
</section>
''')

# ------------------------------------------------------------------ complementario: impacto económico con R y X
# Mismo gráfico que «plata», con los métodos referidos medidos con |Z| (R y X); el actual no tiene versión con R.
_zc = [c.replace(' X', ' |Z|') if c.endswith(' X') else c for c in NOM]
MZ = pd.DataFrame([medir(c) for c in _zc]).set_index('col').sort_values('abs')
NOMZ = {c.replace(' X', ' |Z|') if c.endswith(' X') else c: v for c, v in NOM.items()}
RECZ = REC.replace(' X', ' |Z|')
ez1 = min(escala(-MZ.baja.min(), 300, 105), escala(MZ.sube.max(), 380, 70))
_fz = [f'<div class="fila tot">\n<p class="c-tf">Total comparado</p><p class="c-tf">{es(N)} barras</p><div class="z-b"></div><div class="z-s"></div><p></p><p class="c-nf">{miles(TOT)}</p><p class="c-nf">100 %</p>\n</div>']
for c in MZ.index:
    r = MZ.loc[c]; ct, cn, rc = ('c-tf', 'c-nf', ' rec') if c == RECZ else ('c-t', 'c-n', '')
    _fz.append(f'<div class="fila{rc}">\n<p class="{ct}">{NOMZ[c][0]}</p><p class="{ct}">{NOMZ[c][1]}</p>\n{barra_izq(r.baja, ez1)}\n{barra_der(r.sube, ez1)}\n'
               f'<p class="{cn}">{con_signo(r.baja + r.sube)}</p><p class="{cn}">{es(r["abs"])}</p><p class="{cn}">{pc(100 * r["abs"] / TOT, 2)}</p>\n</div>')
rz_ = MZ.loc[RECZ]
escribe('ap-rx', f'''<section id="ap-rx" data-transition="fade">
<p class="eyebrow">MATERIAL COMPLEMENTARIO</p>
<h2>Impacto económico con R y X: cuánto mueve cada opción</h2>
<div class="chart">
<div class="cab">
<p class="c-h">Datos</p><p class="c-h">Método</p><p class="c-hb">← Baja el precio<br><span style="font-size:18px; font-weight:400; color:#6B7488">MM$</span></p><p class="c-hs">Sube el precio →<br><span style="font-size:18px; font-weight:400; color:#6B7488">MM$</span></p><p class="c-hn">Suma<br><span style="font-size:18px; font-weight:400; color:#6B7488">con signo, MM$</span></p><p class="c-hn">Total abs.<br><span style="font-size:18px; font-weight:400; color:#6B7488">sin signo, MM$</span></p><p class="c-hn">% del total<br><span style="font-size:18px; font-weight:400; color:#6B7488">comparado</span></p>
</div>
{chr(10).join(_fz)}
</div>
<div class="pie-chart">
<p class="nota">Métodos referidos con R y X (|Z|, paralelos en complejo); el actual, solo X. MM$/mes = MW × cambio de precio de nudo.</p>
</div>
<aside>La misma lámina de impacto económico, pero midiendo la distancia con la impedancia completa (R y X) en vez de solo la reactancia X. El método actual usa solo X, por eso sus filas no cambian. Con Ref + subestación troncal sobre PowerFactory se mueven {es(rz_["abs"])} millones al mes ({es(rz_.distintas)} barras), contra {es(rec["abs"])} con solo X. El orden de las opciones casi no cambia. Históricamente se ha usado X, y la presentación mantiene ese criterio.</aside>
</section>
''')

# ------------------------------------------------------------------ lámina: generación y retiros (sin signos: la dirección va en palabras; a la derecha = sube el precio)
N_I, N_R = int((iny > 0).sum()), int((ret > 0).sum())
def cambian(col, w):   # barras con inyección (o retiro) cuya troncal cambia respecto de PN2604
    return int(((w > 0) & (R[col][comun] != PN[comun])).sum())



def neto(v):   # con signo y color (sin barra: la lámina no cabe en el editor con 24 barras más)
    return f'<p class="c-nf {"az" if v < 0 else "na" if v > 0 else ""}">{con_signo(v)}</p>'


filas = [f'<div class="fila-l tot">\n<p class="c-tf">Total comparado</p><p class="c-tf">{es(N)} barras</p><p class="c-nf">{es(N_I)}</p><p class="c-nf">{miles(TOT_I)}</p><p></p><p></p><p class="c-nf">{es(N_R)}</p><p class="c-nf">{miles(TOT_R)}</p>\n</div>']
for c in ORDEN:
    r = M.loc[c]; ct, cn, rc = clases(c)
    filas.append(f'<div class="fila-l{rc}">\n<p class="{ct}">{NOM[c][0]}</p><p class="{ct}">{NOM[c][1]}</p>'
                 f'<p class="{cn}">{es(cambian(c, iny))}</p><p class="{cn}">{es(r["iny+"] - r["iny-"])}</p><p class="c-n">{es(-r["iny-"])} / {es(r["iny+"])}</p>{neto(r["iny"])}'
                 f'<p class="{cn}">{es(cambian(c, ret))}</p><p class="{cn}">{es(r["ret+"] - r["ret-"])}</p><p class="c-n">{es(-r["ret-"])} / {es(r["ret+"])}</p>{neto(r["ret"])}{neto(r["iny"] + r["ret"])}\n</div>')
if RES:
    filas = [f'<div class="fila-l2 tot">\n<p class="c-tf">Total comparado</p><p class="c-tf">{es(N)} barras</p>\n</div>']
    for c in ORDEN:
        r = M.loc[c]; ct, cn, rc = clases(c)
        filas.append(f'<div class="fila-l2{rc}">\n<p class="{ct}">{NOM[c][0]}</p><p class="{ct}">{NOM[c][1]}</p>{neto(r["iny"])}{neto(r["ret"])}{neto(r["iny"] + r["ret"])}\n</div>')
    escribe('lados', f"""<section id="lados" data-transition="fade">
<h2>Impacto económico: generación y retiros</h2>
<div class="chart">
<div class="grp-l2">
<div></div><p class="g-pn">Generación: lo que recibe</p><p class="g-pn">Retiros: lo que pagan</p><p class="g-tr">Gen. + retiros</p>
</div>
<div class="cab-l2">
<p class="c-h">Datos</p><p class="c-h">Método</p><p class="c-hd">Neto<br><span style="font-size:18px; font-weight:400; color:#6B7488">con signo, MM$</span></p><p class="c-hd">Neto<br><span style="font-size:18px; font-weight:400; color:#6B7488">con signo, MM$</span></p><p class="c-hd">Neto<br><span style="font-size:18px; font-weight:400; color:#6B7488">con signo, MM$</span></p>
</div>
{chr(10).join(filas)}
</div>
<div class="pie-chart">
<p class="nota">MM$/mes. Neto = más − menos; naranjo: el precio sube, azul: baja.</p>
</div>
<aside>La plata de la lámina de impacto económico, separada por lado. Si el precio de nudo de una barra sube, la generación de esa barra recibe más y los retiros pagan más; si baja, al revés. Generación + retiros = la suma con signo de esa lámina. Con la opción recomendada la generación {"recibe" if rec["iny"] > 0 else "deja de recibir"} {es(abs(rec["iny"]))} millones {"más" if rec["iny"] > 0 else ""} y los retiros pagan {es(abs(rec["ret"]))} millones {"menos" if rec["ret"] < 0 else "más"}. Con el cálculo actual y el ENT la generación {"recibe" if hoy["iny"] > 0 else "deja de recibir"} {es(abs(hoy["iny"]))} millones {"más" if hoy["iny"] > 0 else ""} y los retiros pagan {es(abs(hoy["ret"]))} millones {"menos" if hoy["ret"] < 0 else "más"}. Los netos de los dos lados no se compensan porque se valoriza la misma potencia a otro precio; no es un balance cerrado. {BAL}.</aside>
</section>
""")
else:
  escribe('lados', f"""<section id="lados" data-transition="fade">
<h2>Impacto económico: generación y retiros</h2>
<div class="chart">
<div class="grp-l">
<div></div><p class="g-pn">Generación: lo que recibe</p><p class="g-pn">Retiros: lo que pagan</p><p class="g-tr">Gen. + retiros</p>
</div>
<div class="cab-l">
<p class="c-h">Datos</p><p class="c-h">Método</p><p class="c-hd">Barras<br><span style="font-size:18px; font-weight:400; color:#6B7488">n°</span></p><p class="c-hd">Total abs.<br><span style="font-size:18px; font-weight:400; color:#6B7488">MM$</span></p><p class="c-hd">Menos / más<br><span style="font-size:18px; font-weight:400; color:#6B7488">MM$</span></p><p class="c-hd">Neto<br><span style="font-size:18px; font-weight:400; color:#6B7488">con signo, MM$</span></p><p class="c-hd">Barras<br><span style="font-size:18px; font-weight:400; color:#6B7488">n°</span></p><p class="c-hd">Total abs.<br><span style="font-size:18px; font-weight:400; color:#6B7488">MM$</span></p><p class="c-hd">Menos / más<br><span style="font-size:18px; font-weight:400; color:#6B7488">MM$</span></p><p class="c-hd">Neto<br><span style="font-size:18px; font-weight:400; color:#6B7488">con signo, MM$</span></p><p class="c-hd">Neto<br><span style="font-size:18px; font-weight:400; color:#6B7488">con signo, MM$</span></p>
</div>
{chr(10).join(filas)}
</div>
<div class="pie-chart">
<p class="nota">MM$/mes. Barras: n° con inyección o retiro que cambian de troncal. Total abs. = menos + más, sin signo. Neto = más − menos.</p>
</div>
<aside>Misma plata de la lámina anterior, separada por lado. Las cifras son montos en millones de pesos al mes, sin signo salvo el neto: la dirección la dice el encabezado. Si el precio de nudo de una barra sube, la generación de esa barra recibe más plata y los retiros de esa barra pagan más. Si baja, al revés. El neto de cada lado va con signo: naranja si el precio sube, azul si baja. Generación + retiros = el total abs. de la lámina anterior, y la suma de los dos netos es la suma con signo de la lámina anterior. Con la opción recomendada la generación {"recibe" if rec["iny"] > 0 else "deja de recibir"} {es(abs(rec["iny"]))} millones {"más" if rec["iny"] > 0 else ""} y los retiros pagan {es(abs(rec["ret"]))} millones {"menos" if rec["ret"] < 0 else "más"}. Con el cálculo actual y el ENT la generación {"recibe" if hoy["iny"] > 0 else "deja de recibir"} {es(abs(hoy["iny"]))} millones {"más" if hoy["iny"] > 0 else ""} y los retiros pagan {es(abs(hoy["ret"]))} millones {"menos" if hoy["ret"] < 0 else "más"}. Referencia: la generación de las barras comparadas a precio vigente son unos {es(TOT_I / 1000)} mil millones al mes y los retiros unos {es(TOT_R / 1000)} mil millones; las barras comparadas cubren {pc(COB_I)} de la generación del Balance y {pc(COB_R)} de los retiros, por eso la generación aparece más chica. Los netos de los dos lados no se compensan porque se valoriza la misma potencia a otro precio; no es un balance cerrado. {BAL}.</aside>
</section>
""")

# ------------------------------------------------------------------ lámina: precios
e3 = min(escala(M.n_baja.max(), 270, 50), escala(M.n_sube.max(), 230, 50))
filas = [f'<div class="fila-pr tot">\n<p class="c-tf">Total comparado</p><p class="c-tf">{es(N)} barras</p><div class="z-b"></div><div class="z-s"></div><p class="c-nf">{es(N)} · 100 %</p>\n</div>']
for c in ORDEN:
    r = M.loc[c]; ct, cn, rc = clases(c); t = r.n_baja + r.n_sube
    filas.append(f'<div class="fila-pr{rc}">\n<p class="{ct}">{NOM[c][0]}</p><p class="{ct}">{NOM[c][1]}</p>\n{barra_izq(r.n_baja, e3, es(r.n_baja))}\n{barra_der(r.n_sube, e3, es(r.n_sube))}\n'
                 f'<p class="{cn}">{es(t)} · {pc(100 * t / N)}</p><p class="c-k">{sg(r.prom_baja, 1)} % / {sg(r.prom_sube, 1)} %</p><p class="c-k">{sg(r.prom_total, 2)} %</p><p class="c-k">{es(r.n5)} · {pc(100 * r.n5 / N)}</p>\n</div>')
escribe('precios', f'''<section id="precios" data-transition="fade">
<h2>Precio de nudo: cuántas barras cambian</h2>
<div class="chart">
<div class="grp-pr">
<div></div><p class="g-pn">Barras cuyo precio de nudo cambia</p><p class="g-tr">Tamaño del cambio</p>
</div>
<div class="cab-pr">
<p class="c-h">Datos</p><p class="c-h">Método</p><p class="c-hb">← Baja<br><span style="font-size:18px; font-weight:400; color:#6B7488">barras</span></p><p class="c-hs">Sube →<br><span style="font-size:18px; font-weight:400; color:#6B7488">barras</span></p><p class="c-hn">Cambian<br><span style="font-size:18px; font-weight:400; color:#6B7488">barras / %</span></p><p class="c-hk">Prom. baja / sube<br><span style="font-size:18px; font-weight:400; color:#6B7488">% del precio vigente</span></p><p class="c-hk">Neto<br><span style="font-size:18px; font-weight:400; color:#6B7488">% promedio</span></p><p class="c-hk">Más de 5 %<br><span style="font-size:18px; font-weight:400; color:#6B7488">barras / %</span></p>
</div>
{chr(10).join(filas)}
</div>
<div class="pie-chart">
<p class="nota">Prom. baja / sube: % sobre el precio vigente, solo barras que cambian. Neto: sobre todas las barras.</p>
</div>
<aside>Esta lámina mira solo precios, sin multiplicar por MW. Barras azules: cuántas barras quedan con un precio de nudo más bajo que el vigente. Naranjas: cuántas con uno más alto. A la derecha, de qué tamaño es el cambio: promedio de las que bajan y de las que suben, y el cambio del precio promedio de todas las barras. La última columna cuenta las barras cuyo precio cambia más de 5 %: con la opción recomendada son {es(rec.n5)}; con el método actual y el ENT, {es(hoy.n5)}.</aside>
</section>
''')

# ------------------------------------------------------------------ lámina: barras y distancia
e5 = min(escala(M.cerca.max(), 160, 50), escala(M.lejos.max(), 310, 75))
N_MW = int((mw > 0).sum())
k = lambda v: f'<p class="c-k">{es(v)} · {pc(100 * v / N)}</p>'   # sin barra: la lámina no cabe en el editor
filas = [f'<div class="fila-d tot">\n<p class="c-tf">Total comparado</p><p class="c-tf">{es(N)} barras</p><div></div><div></div><div></div><p class="c-nf c-dn">{es(N)} · 100 % · {es(N_MW)}</p><p class="c-k"></p>\n</div>',
         f'<div class="fila-d">\n<p class="c-t">Vigente</p><p class="c-t">—</p>\n<div class="z-b"></div>\n<div class="z-s"></div>\n<p class="c-m">—</p>\n<p class="c-n c-dn">—</p>\n{k(K100_PN)}\n</div>']
for c in ORDEN:
    r = M.loc[c]; ct, cn, rc = clases(c)
    filas.append(f'<div class="fila-d{rc}">\n<p class="{ct}">{NOM[c][0]}</p><p class="{ct}">{NOM[c][1]}</p>\n{barra_izq(r.cerca, e5, es(r.cerca))}\n{barra_der(r.lejos, e5, es(r.lejos))}\n'
                 f'<p class="c-m">{es(r.c50)} / {es(r.l50)}</p>\n<p class="{cn} c-dn">{es(r.distintas)} · {pc(100 * r.distintas / N)} · {es(r.dist_mw)}</p>\n{k(r.k100)}\n</div>')
if RES:
    filas = [f'<div class="fila-dr tot">\n<p class="c-tf">Total comparado</p><p class="c-tf">{es(N)} barras</p><div></div><div></div><p class="c-k"></p>\n</div>',
             f'<div class="fila-dr">\n<p class="c-t">Vigente</p><p class="c-t">—</p>\n<div class="z-b"></div>\n<div class="z-s"></div>\n{k(K100_PN)}\n</div>']
    for c in ORDEN:
        r = M.loc[c]; ct, cn, rc = clases(c)
        filas.append(f'<div class="fila-dr{rc}">\n<p class="{ct}">{NOM[c][0]}</p><p class="{ct}">{NOM[c][1]}</p>\n{barra_izq(r.cerca, e5, es(r.cerca))}\n{barra_der(r.lejos, e5, es(r.lejos))}\n{k(r.k100)}\n</div>')
    escribe('distancia', f'''<section id="distancia" data-transition="fade">
<h2>Distancia: qué tan lejos queda la troncal</h2>
<div class="chart">
<div class="grp-dr">
<div></div><p class="g-pn">Respecto de lo vigente: barras que cambian</p><p class="g-tr">Respecto de su troncal</p>
</div>
<div class="cab-dr">
<p class="c-h">Datos</p><p class="c-h">Método</p><p class="c-hb">← Más cerca<br><span style="font-size:18px; font-weight:400; color:#6B7488">barras</span></p><p class="c-hs">Más lejos →<br><span style="font-size:18px; font-weight:400; color:#6B7488">barras</span></p><p class="c-hk">A más de 100 km<br><span style="font-size:18px; font-weight:400; color:#6B7488">barras / %</span></p>
</div>
{chr(10).join(filas)}
</div>
<aside>Respecto de lo vigente (PN2604): las barras azules y naranjas son las que quedan con la troncal más cerca o más lejos que hoy; entre las dos suman todas las barras que cambian. A la derecha, una medida aparte: cuántas barras quedan a más de 100 km de la troncal que les toca, sin comparar con nadie; la asignación vigente ya tiene {es(K100_PN)}. El método actual con el ENT cambia {es(hoy.distintas)} barras ({pc(100 * hoy.distintas / N)}) y aleja {es(hoy.lejos)}, {es(hoy.l50)} por más de 50 km. La opción recomendada cambia {es(rec.distintas)} ({pc(100 * rec.distintas / N)}), acerca {es(rec.cerca)} y aleja {es(rec.lejos)}; solo {es(rec.c50)} y {es(rec.l50)} superan los 50 km.</aside>
</section>
''')
else:
  escribe('distancia', f'''<section id="distancia" data-transition="fade">
<h2>Distancia: qué tan lejos queda la troncal</h2>
<div class="chart">
<div class="grp">
<div></div><p class="g-pn">Respecto de lo vigente</p><p class="g-pn">Total vs vigente</p><p class="g-tr">Respecto de su troncal</p>
</div>
<div class="cab-d">
<p class="c-h">Datos</p><p class="c-h">Método</p><p class="c-hb">← Más cerca<br><span style="font-size:18px; font-weight:400; color:#6B7488">barras</span></p><p class="c-hs">Más lejos →<br><span style="font-size:18px; font-weight:400; color:#6B7488">barras</span></p><p class="c-hm">Más de 50 km<br><span style="font-size:18px; font-weight:400; color:#6B7488">cerca / lejos, barras</span></p><p class="c-hn c-dn">Cambian<br><span style="font-size:18px; font-weight:400; color:#6B7488">barras / % / con MW</span></p><p class="c-hk">A más de 100 km<br><span style="font-size:18px; font-weight:400; color:#6B7488">barras / %</span></p>
</div>
{chr(10).join(filas)}
</div>
<aside>Dos bloques. Respecto de lo vigente (PN2604): barras azules y naranjas son las que quedan con la troncal más cerca o más lejos que hoy; entre las dos suman todas las barras que cambian. La columna siguiente dice cuántas lo están por más de 50 km, que son las que hay que revisar una a una. A la derecha, respecto de su troncal: una medida aparte, cuántas barras quedan a más de 100 km de la troncal que les toca, sin comparar con nadie; la asignación vigente ya tiene {es(K100_PN)}. Al lado de los más de 50 km va el total de barras que cambian de troncal, qué porcentaje son de las {es(N)} y cuántas de ellas tienen inyección o retiro: solo esas mueven plata. Con la opción recomendada cambian {es(rec.distintas)} barras y {es(rec.dist_mw)} tienen MW; de las {es(N)} barras, {es(N_MW)} tienen MW. El método actual con el ENT cambia {pc(100 * hoy.distintas / N)} de las barras y aleja {es(hoy.lejos)} ({es(hoy.l50)} por más de 50 km). La opción recomendada cambia {pc(100 * rec.distintas / N)}, acerca {es(rec.cerca)} y aleja {es(rec.lejos)}; solo {es(rec.c50)} y {es(rec.l50)} superan los 50 km.</aside>
</section>
''')

# ------------------------------------------------------------------ láminas de texto con cifras
pfa, ers, erc = M.loc['PF Actual'], M.loc['ENT Ref+Sub X'], M.loc['ENT corregido Ref+Sub X']
n50 = rec.c50 + rec.l50
escribe('problema', f'''<section id="problema" data-transition="fade">
<p class="eyebrow">EL PROBLEMA</p>
<h2>La norma pide “mínima distancia eléctrica”, pero no dice cómo calcularla</h2>
<div class="cita">
<p class="cita-t">“Tanto el precio de nudo de energía como el precio de nudo de potencia aplicables a las inyecciones efectuadas por los medios de generación de pequeña escala a que se refiere el artículo segundo transitorio del decreto Nº 88/2019, del Ministerio de Energía, corresponderán al precio de nudo de la subestación del Sistema de Transmisión Nacional más cercana. A estos efectos, la subestación del Sistema de Transmisión Nacional más cercana corresponderá a la que se encuentre a la <b>mínima distancia eléctrica</b> entre el punto de inyección y la subestación respectiva del Sistema de Transmisión Nacional, determinada por el Coordinador.”</p>
<p class="cita-f">Decretos de precio de nudo, numeral 2.2: Precio de nudo aplicable a las inyecciones de medios de generación de pequeña escala.</p>
</div>
<ul class="lista-p">
<li><b>El método mezcla tensiones:</b> 1 ohm en 110 kV equivale a 4 en 220 kV, y hoy se suman como iguales.</li>
<li><b>Se usa solo la reactancia:</b> históricamente se ha medido con X y no con la impedancia; se mantiene ese criterio.</li>
<li><b>Los datos del ENT tienen diferencias:</b> 727 tramos de la red difieren 15 % o más de CNE o Infotécnica.</li>
<li><b>El resultado ya difiere de lo vigente:</b> {es(hoy.distintas)} de {es(N)} barras quedan en otra troncal y se mueven {es(hoy["abs"])} MM$/mes.</li>
<li><b>Hoy se mantiene la asignación histórica:</b> se conserva la vigente para acotar los cambios en el Balance.</li>
</ul>
<div class="espacio"></div>
<p class="nota">Vigente = asignación PN2604. Todo se compara contra ella, con el {BAL}.</p>
<aside>Tres problemas distintos. Uno: el método suma ohm de distintas tensiones, lo que no tiene base física. Dos: el catastro ENT tiene 668 grupos de tramos cuya reactancia difiere 15 % o más de las otras fuentes. Tres: el cálculo actual no reproduce la asignación vigente: {es(hoy.distintas)} barras distintas y {es(hoy["abs"])} millones al mes que cambian de precio. Por eso hoy se mantiene la asignación histórica, para acotar los cambios en el Balance.</aside>
</section>
''')
_tn = int((R['PF Ref+Sub X'][comun] != R['ENT Ref+Sub X'][comun]).sum())
_met = [('Actual, sin referir', 'Actual'), ('Referido', 'Referido X'), ('Ref + todos los trafos', 'Ref+Todos X'), ('Ref + subestación troncal', 'Ref+Sub X')]
_dat = [('ENT actual', 'ENT '), ('ENT corregido', 'ENT corregido '), ('PowerFactory', 'PF ')]
_mx = ['<p class="mx-h" style="text-align:left">Método</p>' + ''.join(f'<p class="mx-h">{d}</p>' for d, _ in _dat)]
for m, k in _met:
    celdas = ''.join(f'<p class="mx-c">{es(M.loc[pre + k, "abs"])}<span>{es(M.loc[pre + k, "distintas"])} barras{"<i> (hoy)</i>" if pre + k == HOY else ""}</span></p>' for _, pre in _dat)
    _mx.append(f'<p class="mx-m">{m}</p>{celdas}')
escribe('lectura', f'''<section id="lectura" data-transition="fade">
<p class="eyebrow">MATERIAL COMPLEMENTARIO</p>
<h2>Qué mueve más: el método o los datos</h2>
<div class="lx">
<div class="lx-izq">
<p class="mx-t">Total abs. (MM$/mes) y barras que cambian, respecto de lo vigente</p>
<div class="mx">
{chr(10).join(_mx)}
</div>
</div>
<div class="lx-pts">
<p class="punto"><b>Método</b> (ENT): {es(hoy["abs"])} → {es(ers["abs"])}.</p>
<p class="punto"><b>Datos</b> (método actual): ENT {es(hoy["abs"])} / PowerFactory {es(pfa["abs"])}.</p>
<p class="punto"><b>Ref + subestación troncal:</b> ENT {es(ers["abs"])} / PowerFactory {es(rec["abs"])}.</p>
<p class="punto"><b>ENT corregido:</b> {es(ers["abs"])} → {es(erc["abs"])}; lo vigente usó datos antiguos.</p>
</div>
</div>
<aside>La tabla ordena las doce combinaciones de la lámina de impacto económico: filas por método, columnas por fuente de datos. Leerla por fila muestra el efecto de los datos; por columna, el efecto del método. Con el ENT, el método propuesto baja el monto a cerca de la mitad ({es(hoy["abs"])} a {es(ers["abs"])}). Con el método actual, cambiar el ENT por PowerFactory también lo baja ({es(hoy["abs"])} a {es(pfa["abs"])}): los datos pesan tanto como el método. Con Ref + subestación troncal las dos fuentes dan un total parecido ({es(ers["abs"])} y {es(rec["abs"])}), pero asignan distinta troncal a {es(_tn)} barras; el detalle está en el material complementario. Corregir el ENT aleja de PN2604 porque PN2604 se hizo con datos antiguos; no es un error del cálculo.</aside>
</section>
''')
escribe('decision', f'''<section id="decision" class="oscura">
<div class="dec">
<div class="dec-rec">
<p class="eyebrow-o">RECOMENDACIÓN</p>
<h2>Referido + subestación troncal, con X, sobre datos de PowerFactory</h2>
<p class="dec-p">Con el ENT en paralelo durante una marcha blanca.</p>
</div>
<div class="stats-v">
<div class="stat"><p class="stat-n">{es(rec["abs"])}</p><p class="stat-l">MM$/mes movidos con lo recomendado</p></div>
<div class="stat"><p class="stat-m">{es(hoy["abs"])}</p><p class="stat-l">MM$/mes movidos con el cálculo actual</p></div>
</div>
</div>
<div class="espacio"></div>
<p class="plan-b">Si PowerFactory no se aprueba: mismo método con el ENT, corrigiendo solo los tramos imprescindibles.</p>
<aside>Recomendación: referir a 220 kV, tratar toda la subestación troncal como la troncal, usar solo X y tomar la red de PowerFactory, que es el modelo del propio Balance. Razones: tiene base física, da un total parecido con las dos fuentes, no depende de corregir los datos del ENT y es auditable porque el cálculo se hace fuera de PowerFactory. Ojo: con PowerFactory el método actual mueve menos plata ({es(pfa["abs"])} MM$/mes) que el propuesto; se recomienda el propuesto porque el actual suma ohm de distintas tensiones. Plan B: mismo método con el ENT corrigiendo los tramos imprescindibles. Lo que hay que decidir: el método, la fuente de datos, si se usa un radio geográfico como resguardo y si se revisan antes las barras de más plata y las de más de 50 km. Pendiente después de decidir: completar la minuta.</aside>
</section>
''')

# ------------------------------------------------------------------ complementario: por empresa
EMP = pd.read_csv(DATOS / 'efecto_por_empresa.csv', index_col='empresa', encoding='utf-8-sig')
pre = 'PowerFactory Ref+Sub X'; ne = EMP[f'{pre}: neto (MM$/mes)']
top = pd.concat([ne.sort_values(ascending=False).head(6), ne.sort_values().head(6).sort_values(ascending=False)])
ee = min(escala(-top.min(), 220, 75), escala(top.max(), 600, 110))
filas = []
for e, v in top.items():
    i, r_ = EMP.loc[e, f'{pre}: por inyección (MM$/mes)'], EMP.loc[e, f'{pre}: por retiro (MM$/mes)']
    de = ('Inyección: recibe ' if abs(i) >= abs(r_) else 'Retiros: pagan ') + (('más' if v > 0 else 'menos') if abs(i) >= abs(r_) else ('menos' if v > 0 else 'más'))
    b = ('<div class="z-b"></div>\n' + barra_der(v, ee, sg(v, 1))) if v > 0 else (barra_izq(v, ee, sg(v, 1)) + '\n<div class="z-s"></div>')
    filas.append(f'<div class="fila-e">\n<p class="c-t">{e}</p>\n{b}\n<p class="c-m">{de}</p>\n</div>')
cu = lambda col: (int((EMP[col] > .5).sum()), int((EMP[col] < -.5).sum()))
poco = int(((ne.abs() <= .5) & (ne != 0)).sum()); nada = int((ne == 0).sum())
_re = pd.read_csv(DATOS / 'efecto_por_empresa_resumen.csv', index_col='opción', encoding='utf-8-sig')
me, em = int(_re.loc[REC].iloc[1]), int(_re.loc[REC].iloc[3]); mh, eh = int(_re.loc[HOY].iloc[1]), int(_re.loc[HOY].iloc[3])
escribe('ap-empresas', f'''<section id="ap-empresas" data-transition="fade">
<h2>Empresas: cambio de ingreso neto con la recomendada</h2>
<div class="kpis-e">
<div class="kpi kb"><div class="kpi-r"><p class="kpi-n">{em}</p><p class="kpi-u">empresas</p></div><p class="kpi-l">bajan: {sg(ne[ne < -.5].sum())} MM$/mes</p></div>
<div class="kpi ks"><div class="kpi-r"><p class="kpi-n">{me}</p><p class="kpi-u">empresas</p></div><p class="kpi-l">suben: {sg(ne[ne > .5].sum())} MM$/mes</p></div>
<div class="kpi"><div class="kpi-r"><p class="kpi-n">{poco}</p><p class="kpi-u">empresas</p></div><p class="kpi-l">cambian menos de 0,5 MM$/mes</p></div>
<div class="kpi"><div class="kpi-r"><p class="kpi-n">{nada}</p><p class="kpi-u">empresas</p></div><p class="kpi-l">no cambian</p></div>
</div>
<div class="chart">
<div class="cab-e">
<p class="c-h">Las 6 que más suben y más bajan<br><span style="font-size:18px; font-weight:400; color:#6B7488">empresa</span></p><p class="c-hb">← Baja<br><span style="font-size:18px; font-weight:400; color:#6B7488">MM$/mes</span></p><p class="c-hs">Sube = paga menos o recibe más →<br><span style="font-size:18px; font-weight:400; color:#6B7488">MM$/mes</span></p><p class="c-hk">Viene de<br><span style="font-size:18px; font-weight:400; color:#6B7488">lado del Balance</span></p>
</div>
{chr(10).join(filas)}
</div>
<div class="pie-chart">
<p class="nota">Estimación: MW × cambio de precio de nudo, sin reliquidación del Balance.</p>
</div>
<aside>Por empresa, usando la hoja 05 del {BAL}: cada inyección y cada retiro se multiplica por el cambio de precio de nudo de su barra. Positivo es que la empresa queda mejor: recibe más por lo que inyecta o paga menos por lo que retira. Es una primera estimación a precio de nudo: el Balance real reliquida, así que los montos finales cambian. Con el cálculo actual y el ENT cambiarían más de 0,5 MM$/mes {mh + eh} empresas: {mh} mejoran y {eh} empeoran. El detalle de todas las empresas está en efecto_por_empresa.csv.</aside>
</section>
''')

# ------------------------------------------------------------------ complementario: empresas por opción
RE = pd.read_csv(DATOS / 'efecto_por_empresa_resumen.csv', index_col='opción', encoding='utf-8-sig')
cm, ce, pm, pe_, cp = 'mejoran (> 0,5 MM$/mes)', 'empeoran (< −0,5 MM$/mes)', 'MM$/mes de las que mejoran', 'MM$/mes de las que empeoran', 'cambian menos de 0,5'
e9 = min(escala(-RE[pe_].min(), 470, 125), escala(RE[pm].max(), 570, 125)); NE = int(RE['empresas'].iloc[0])   # largo de la barra = plata
filas = [f'<div class="fila-em tot">\n<p class="c-tf">Total comparado</p><p class="c-tf">{es(NE)} empresas</p>\n</div>']
for c in ORDEN:
    r = RE.loc[c]; ct, cn, rc = clases(c)
    filas.append(f'<div class="fila-em{rc}">\n<p class="{ct}">{NOM[c][0]}</p><p class="{ct}">{NOM[c][1]}</p>\n{barra_izq(r[pe_], e9, f"{es(r[ce])} · {sg(r[pe_])}")}\n'
                 f'{barra_der(r[pm], e9, f"{es(r[cm])} · {sg(r[pm])}")}\n<p class="{cn}">{es(r[cp])}</p>\n</div>')
rr, rh = RE.loc[REC], RE.loc[HOY]
if RES:
    filas = [f'<div class="fila-e2 tot">\n<p class="c-tf">Total comparado</p><p class="c-tf">{es(NE)} empresas</p>\n</div>']
    for c in ORDEN:
        r = RE.loc[c]; ct, cn, rc = clases(c)
        filas.append(f'<div class="fila-e2{rc}">\n<p class="{ct}">{NOM[c][0]}</p><p class="{ct}">{NOM[c][1]}</p>\n{barra_izq(r[pe_], e9, f"{es(r[ce])} · {sg(r[pe_])}")}\n'
                     f'{barra_der(r[pm], e9, f"{es(r[cm])} · {sg(r[pm])}")}\n</div>')
    escribe('ap-empresas-met', f"""<section id="ap-empresas-met" data-transition="fade">
<h2>Empresas: cambio de ingreso neto con cada opción</h2>
<div class="chart">
<div class="grp-e2">
<div></div><p class="g-tr">Empresas que cambian más de 0,5 MM$/mes</p>
</div>
<div class="cab-e2">
<p class="c-h">Datos</p><p class="c-h">Método</p><p class="c-hb">← Baja<br><span style="font-size:18px; font-weight:400; color:#6B7488">empresas / MM$/mes</span></p><p class="c-hs">Sube →<br><span style="font-size:18px; font-weight:400; color:#6B7488">empresas / MM$/mes</span></p>
</div>
{chr(10).join(filas)}
</div>
<div class="pie-chart">
<p class="nota">Estimación: MW × cambio de precio de nudo, sin reliquidación del Balance.</p>
</div>
<aside>Por cada opción, cuántas empresas quedan mejor y cuántas peor que con la asignación vigente, contando solo las que cambian más de medio millón de pesos al mes. En cada barra van dos cifras: el número de empresas y la plata que suma ese grupo en millones de pesos al mes; el largo de la barra es la plata. Con la opción recomendada mejoran {es(rr[cm])} empresas ({sg(rr[pm])} millones al mes) y empeoran {es(rr[ce])} ({sg(rr[pe_])}). Con el cálculo actual y el ENT mejoran {es(rh[cm])} y empeoran {es(rh[ce])}. {BAL}.</aside>
</section>
""")
else:
  escribe('ap-empresas-met', f"""<section id="ap-empresas-met" data-transition="fade">
<h2>Empresas: cambio de ingreso neto con cada opción</h2>
<div class="chart">
<div class="grp-em">
<div></div><p class="g-pn">Empresas que cambian más de 0,5 MM$/mes</p><p class="g-tr">Resto</p>
</div>
<div class="cab-em">
<p class="c-h">Datos</p><p class="c-h">Método</p><p class="c-hb">← Baja<br><span style="font-size:18px; font-weight:400; color:#6B7488">empresas / MM$/mes</span></p><p class="c-hs">Sube →<br><span style="font-size:18px; font-weight:400; color:#6B7488">empresas / MM$/mes</span></p><p class="c-hn">Menos de 0,5<br><span style="font-size:18px; font-weight:400; color:#6B7488">empresas</span></p>
</div>
{chr(10).join(filas)}
</div>
<div class="pie-chart">
<p class="nota">Estimación: MW × cambio de precio de nudo, sin reliquidación del Balance.</p>
</div>
<aside>Por cada opción, cuántas empresas quedan mejor y cuántas peor que con la asignación vigente, contando solo las que cambian más de medio millón de pesos al mes. En cada barra van dos cifras: el número de empresas y la plata que suma ese grupo en millones de pesos al mes; el largo de la barra es la plata. La última columna son las empresas que cambian menos que eso. Con la opción recomendada mejoran {es(rr[cm])} empresas ({sg(rr[pm])} millones al mes) y empeoran {es(rr[ce])} ({sg(rr[pe_])}). Con el cálculo actual y el ENT mejoran {es(rh[cm])} y empeoran {es(rh[ce])}. Son pocas empresas frente a las barras que cambian porque la mitad de esas barras no tiene inyección ni retiro, y porque muchas empresas cambian montos muy chicos. {BAL}.</aside>
</section>
""")

# ------------------------------------------------------------------ complementario: PowerFactory vs ENT
mwc = mw


def dif(a, b):
    x, y = R[a][comun], R[b][comun]; d = x != y
    return int(d.sum()), float(((x.map(precio) - y.map(precio)).abs() * mwc)[d].sum() / 1000)


filas = []; DIF = {}
for nom, m in [('Actual, sin referir', 'Actual'), ('Referido', 'Referido X'), ('Ref + todos los trafos', 'Ref+Todos X'), ('Ref + subestación troncal', 'Ref+Sub X')]:
    (n1, p1), (n2, p2) = dif(f'PF {m}', f'ENT {m}'), dif(f'PF {m}', f'ENT corregido {m}'); DIF[m] = (n1, p1, n2, p2)
    ct, cn, rc = ('c-tf', 'c-nf', ' rec') if m == 'Ref+Sub X' else ('c-t', 'c-n', '')
    filas.append(f'<div class="fila-a{rc}">\n<p class="{ct}">{nom}</p><p class="{cn}">{es(n1)} · {es(p1)}</p><p class="{cn}">{es(n2)} · {es(p2)}</p>\n</div>')
CA = pd.read_csv(DATOS / 'pf_vs_ent.csv', index_col='barra', encoding='utf-8-sig')
g = CA.groupby(CA.Causa.str[0]).agg(n=('Causa', 'size'), mm=('MM$/mes PF vs ENT actual', 'sum')); tm = g.mm.sum(); tn = int(g.n.sum())
gv = lambda k_, c_: (g.loc[k_, c_] if k_ in g.index else 0)
ub_n, ub_m = gv('2', 'n') + gv('3', 'n'), gv('2', 'mm') + gv('3', 'mm')
# estado de los interruptores: PowerFactory respeta los abiertos del caso de estudio; el ENT cuenta todo tramo como cerrado
_si = pd.read_csv(DATOS / 'sensibilidad_interruptores_pf.csv', encoding='utf-8-sig'); _si = _si[_si.prueba == 'todos']
SI_N = len(_si); SI_ENT = int((_si['PowerFactory (interruptores cerrados)'] == _si['ENT actual']).sum())
SI_PN0 = int((_si['PowerFactory (caso de estudio)'] == _si.PN2604).sum()); SI_PN1 = int((_si['PowerFactory (interruptores cerrados)'] == _si.PN2604).sum())
escribe('ap-fuentes', f'''<section id="ap-fuentes" data-transition="fade">
<p class="eyebrow">MATERIAL COMPLEMENTARIO</p>
<h2>PowerFactory y ENT cambian un número parecido de barras, pero no las mismas</h2>
<div class="ap">
<div class="ap-izq">
<div class="cab-a">
<p class="c-h">Mismo método, distintos datos</p><p class="c-ha">PowerFactory vs<br>ENT actual<br><span style="font-size:18px; font-weight:400; color:#6B7488">barras / MM$/mes</span></p><p class="c-ha">PowerFactory vs<br>ENT corregido<br><span style="font-size:18px; font-weight:400; color:#6B7488">barras / MM$/mes</span></p>
</div>
{chr(10).join(filas)}
<p class="nota ap-nota">Barras con troncal distinta entre las dos fuentes · MM$/mes (MW × diferencia de precio de nudo). {es(N)} barras, con X.</p>
</div>
<div class="ap-der">
<p class="punto"><b>Por qué difieren las {es(tn)} barras</b> (Ref + subestación troncal)</p>
<p class="punto"><b>{es(gv("1", "n"))} barras · {pc(100 * gv("1", "mm") / tm)} del monto:</b> dato del ENT. Corregido, coincide.</p>
<p class="punto"><b>{es(gv("4", "n"))} barras · {pc(100 * gv("4", "mm") / tm)}:</b> casi empate (menos de 5 % de margen).</p>
<p class="punto"><b>{es(ub_n)} barras · {pc(100 * ub_m / tm)}:</b> ubicación de la barra.</p>
<p class="punto"><b>{es(gv("5", "n"))} barras · {pc(100 * gv("5", "mm") / tm)}:</b> sin explicar. Parte, interruptores abiertos.</p>
</div>
</div>
<aside>Con el mismo método, PowerFactory difiere de PN2604 en {es(rec.distintas)} barras y el ENT actual en {es(ers.distintas)}: un número parecido, pero no son las mismas. Entre sí asignan distinta troncal a {es(tn)} barras. Cerca de {pc(100 * gv("1", "mm") / tm)} de la plata de esa diferencia es dato del ENT: son barras que, al corregir el ENT con los valores validados contra CNE e Infotécnica, quedan igual que con PowerFactory. El ejemplo más grande es el transformador Los Almendros 220/110: el ENT lo tiene con el triple de reactancia; con el valor validado, que coincide con el de PowerFactory, varias barras de Santiago oriente pasan a A.Jahuel. Solo {pc(100 * gv("4", "mm") / tm)} de la plata son casi empates entre las dos troncales en disputa. Queda {pc(100 * gv("5", "mm") / tm)} sin explicar: ahí puede haber diferencias de topología entre las dos redes. Corregir todo el ENT no elimina la diferencia: baja de {es(DIF["Ref+Sub X"][0])} a {es(DIF["Ref+Sub X"][2])} barras y de {es(DIF["Ref+Sub X"][1])} a {es(DIF["Ref+Sub X"][3])} millones al mes, y con el ENT corregido el total respecto de PN2604 sube a {es(erc["abs"])}. Hay además una diferencia de red: PowerFactory respeta los interruptores abiertos del caso de estudio y el ENT trata todo tramo como cerrado. Un interruptor abierto corta un camino, así que la distancia eléctrica a cada troncal cambia y la barra puede quedar con otra troncal. Prueba: si en PowerFactory se cierran todos los interruptores, {es(SI_N)} barras cambian de troncal; {es(SI_ENT)} pasan a la troncal que les da el ENT, y de esas {es(SI_N)} las que coinciden con PN2604 bajan de {es(SI_PN0)} a {es(SI_PN1)}. Ejemplo: San Bernardo 13 queda en C.Chena con los interruptores reales, igual que PN2604, y en A.Jahuel con todo cerrado, igual que el ENT.</aside>
</section>
''')

# ------------------------------------------------------------------ caso real: Puerto Varas (scripts/referido/caso_puerto_varas.py)
# Cuatro dibujos de la misma red: arriba 66 kV, abajo 220 kV; en naranjo el camino más corto de cada método.
import json  # noqa: E402
CP = json.load(open(DATOS / 'caso_puerto_varas.json', encoding='utf-8'))
TRN = {'RAHUE_________220': 'Rahue', 'P.MONTT_______220': 'P. Montt', 'MELIPULLI_____220': 'Melipulli'}
TMP, D_, TV = CP['tramos'], CP['distancias'], TRN[CP['vigente']]
REFK = (220 / 66) ** 2
PX, YT, YB = [80, 243, 406, 569, 732], 92, 212   # columnas (norte → sur) y filas (66 kV arriba, 220 kV abajo)
ARR = [('Pilauco', 0), ('Llanquihue', 1), ('Puerto Varas', 2), ('Sangra', 3), ('Melipulli', 4)]
ABA = {'Rahue': 0, 'Llanquihue 220': 1, 'P. Montt': 3, 'Melipulli': 4}
# tramo: (desde, hasta, tipo) con puntos (columna, fila)
TRAM = {'osorno_66': ((0, 'T'), (1, 'T'), '66'), 'llanq_pvaras': ((1, 'T'), (2, 'T'), '66'), 'pvaras_sangra': ((2, 'T'), (3, 'T'), '66'),
        'sangra_melip': ((3, 'T'), (4, 'T'), '66'), 'rahue_pilauco': ((0, 'T'), (0, 'B'), 'tr'), 'llanq_trafo': ((1, 'T'), (1, 'B'), 'tr'),
        'melip_trafo': ((4, 'T'), (4, 'B'), 'tr'), 'rahue_llanq_220': ((0, 'B'), (1, 'B'), '220'), 'llanq_pmontt': ((1, 'B'), (3, 'B'), '220'),
        'pmontt_melip': ((3, 'B'), (4, 'B'), '220')}
RUTA = {'Rahue': ['llanq_pvaras', 'osorno_66', 'rahue_pilauco'], 'P. Montt': ['llanq_pvaras', 'llanq_trafo', 'llanq_pmontt'],
        'Melipulli': ['pvaras_sangra', 'sangra_melip', 'melip_trafo']}
pt = lambda c: (PX[c[0]], YT if c[1] == 'T' else YB)
v1 = {k: t['X_ENT_eq'] for k, t in TMP.items()}
v2 = {k: x * REFK if TRAM[k][2] == '66' else x for k, x in v1.items()}
v3 = {**v2, 'rahue_pilauco': 0.0, 'melip_trafo': 0.0}
v4 = {k: 0.0 if TRAM[k][2] == 'tr' else x for k, x in v2.items()}   # todos los trafos en 0
PRECIO_Y, PAN_H = 300, 312   # línea del precio de la troncal asignada; alto del dibujo
def precio_svg(x, p):
    return (f'<text x="{x}" y="{PRECIO_Y}" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="20" '
            f'font-weight="600" fill="#1E7A55">${es(p)}/kW-mes</text>')
fx = lambda x: '0' if x == 0 else es(x, 2) if x < 1 else es(x, 1) if x < 100 else es(x)
PAN = [('1 Actual, sin referir', v1, D_['Actual']['d'], TRN[D_['Actual']['gana']]),
       ('2 Referido', v2, D_['Referido']['d'], TRN[D_['Referido']['gana']]),
       ('3 Referido + todos los trafos en 0', v4, D_['Ref+Todos']['d'], TRN[D_['Ref+Todos']['gana']]),
       ('4 Referido + subestación troncal', v3, D_['Ref+Sub']['d'], TRN[D_['Ref+Sub']['gana']])]
def panel(tit, v, d, gana):
    ruta = RUTA[gana]
    seg = lambda ks: ' '.join('M {} {} L {} {}'.format(*pt(TRAM[k][0]), *pt(TRAM[k][1])) for k in ks)
    circ = lambda x, y, r: f'M {x - r} {y} a {r} {r} 0 1 0 {2 * r} 0 a {r} {r} 0 1 0 {-2 * r} 0'
    lin = [k for k in TRAM if TRAM[k][2] != 'tr']; trf = [k for k in TRAM if TRAM[k][2] == 'tr']
    ln = [f'<path d="{seg(lin)}" stroke="#A9B1C2" stroke-width="4" fill="none"/>',
          f'<path d="{seg(trf)}" stroke="#A9B1C2" stroke-width="4" stroke-dasharray="10 8" fill="none"/>']
    rl, rt = [k for k in ruta if TRAM[k][2] != 'tr'], [k for k in ruta if TRAM[k][2] == 'tr']
    if rl: ln.append(f'<path d="{seg(rl)}" stroke="#D9691E" stroke-width="9" stroke-linecap="round" fill="none"/>')
    if rt: ln.append(f'<path d="{seg(rt)}" stroke="#D9691E" stroke-width="9" stroke-dasharray="14 7" fill="none"/>')
    blancos = [(PX[c], YT) for n, c in ARR if n != 'Puerto Varas'] + [(PX[c], YB) for n, c in ABA.items() if n not in TRN.values()]
    ln.append(f'<path d="{" ".join(circ(x, y, 10) for x, y in blancos)}" fill="#FFFDF8" stroke="#4B556B" stroke-width="3"/>')
    ln.append(f'<path d="{" ".join(f"M {PX[c] - 12} {YB - 12} h 24 v 24 h -24 Z" for n, c in ABA.items() if n in TRN.values())}" fill="#16213A"/>')
    ln.append(f'<circle cx="{PX[dict(ARR)["Puerto Varas"]]}" cy="{YT}" r="14" fill="#D9691E" stroke="#16213A" stroke-width="3"/>')
    ln.append(precio_svg(PX[ABA[gana]], CP['precio'][gana]))
    svg = (f'<svg style="position:absolute; left:0; top:0" width="812" height="{PAN_H}" viewBox="0 0 812 {PAN_H}" '
           f'aria-label="camino más corto desde Puerto Varas: {gana}">' + ''.join(ln) + '</svg>\n')
    ps = [f'<p class="pt-t">{tit}</p>']
    ps += [f'<p class="pn{" pv" if n == "Puerto Varas" else ""}" style="left:{PX[c] - 80}px; top:44px">{n}</p>' for n, c in ARR]
    for n, c in ABA.items():
        if n in TRN.values():
            w = ' w' if n == gana else ''
            ps.append(f'<p class="pn tr{w}" style="left:{PX[c] - 80}px; top:228px">{n}</p>')
            ps.append(f'<p class="pdx{w}" style="left:{PX[c] - 80}px; top:254px">{es(d[n], 1)} Ω</p>')
        else:
            ps.append(f'<p class="pn" style="left:{PX[c] - 80}px; top:228px">Llanquihue</p>')
    for k, (a, b, tp) in TRAM.items():
        (x1, y1), (x2, _) = pt(a), pt(b)
        cam = ' c' if abs(v[k] - v1[k]) > 1e-9 else ''
        if tp == 'tr':   # al lado de la línea vertical (el de la última columna, a su izquierda)
            izq = x1 > 650
            ps.append(f'<p class="pe{cam}{" der" if izq else ""}" style="left:{x1 - 100 if izq else x1 + 10}px; top:140px">{fx(v[k])}</p>')
        else:            # 66 kV bajo su línea; 220 kV sobre la suya
            ps.append(f'<p class="pe ce{cam}" style="left:{(x1 + x2) // 2 - 45}px; top:{100 if y1 == YT else 180}px">{fx(v[k])}</p>')
    return f'<div class="pan">\n{svg}' + '\n'.join(ps) + '\n</div>\n'
dprec = CP['precio']['Rahue'] - CP['precio'][TV]
escribe('caso', f'''<section id="caso" data-transition="fade">
<p class="eyebrow">CASO REAL</p>
<h2>Puerto Varas 13 kV: troncal asignada con cada método</h2>
<div class="pans">
{"".join(panel(*p) for p in PAN)}</div>
<p class="nota pan-nota">Ω de cada tramo (ENT). Arriba 66 kV, abajo 220 kV; punteado: trafo. En naranjo, el camino más corto; en verde, el precio de nudo asignado.</p>
<aside>La misma red cuatro veces, una por método: arriba la red de 66 kV de Osorno a Puerto Montt, abajo la de 220 kV, unidas por trafos (punteados). Los números son la reactancia del ENT de cada tramo, en ohm; los resaltados son los que cambia cada método. Con el método actual se suman tal cual: la ruta de 66 kV a Osorno suma poco y Puerto Varas queda en Rahue. Al referir a 220 kV, los ohm de 66 kV se multiplican por {es(REFK, 1)}: esa ruta pasa a más de 200 ohm y gana P. Montt, por el trafo de Llanquihue. Con todos los trafos en cero, el de Llanquihue también deja de contar y gana P. Montt. Con la subestación troncal en cero solo cae el trafo que llega a Melipulli, y gana Melipulli, que es lo vigente. P. Montt y Melipulli tienen el mismo precio de nudo; para la plata solo importa si queda en Rahue: cuesta {es(dprec)} $/kW-mes más, {es(dprec * CP["mw"] / 1000, 1)} MM$/mes para Puerto Varas ({es(CP["mw"])} MW).</aside>
</section>
''')

# ------------------------------------------------------------------ caso real: Chacahuín (scripts/referido/caso_chacahuin.py)
# Mismo dibujo, cuatro niveles: Chacahuín 13 kV arriba; luego 66, 154 y 220 kV. Columna 5: Linares 154 kV (entre Maule y Parral).
CH = json.load(open(DATOS / 'caso_chacahuin.json', encoding='utf-8'))
TRC = {'CANDELARIA____220': 'Candelaria', 'ANCOA_________220': 'Ancoa', 'ITAHUE________220': 'Itahue'}
CY = {'13': 46, '66': 92, '154': 152, '220': 212}   # filas; columnas PX (norte → sur) + Linares
PXC = PX + [round((PX[3] + PX[4]) / 2)]
# tramo: (columna, fila) → (columna, fila), tipo de trazo
CTR = {'src': ((2, '13'), (2, '66'), 'tr'), 'itahue_sf66': ((0, '66'), (1, '66'), 'l'), 'norte66': ((1, '66'), (2, '66'), 'l'),
       'sur66': ((2, '66'), (4, '66'), 'l'), 'sf_cand': ((0, '66'), (0, '220'), 'tr'), 'it_66_154': ((1, '66'), (1, '154'), 'tr'),
       'it_154_220': ((1, '154'), (1, '220'), 'tr'), 'parral_tr': ((4, '66'), (4, '154'), 'tr'),
       'maule_itahue154': ((1, '154'), (3, '154'), 'l'), 'lin_maule154': ((3, '154'), (5, '154'), 'l'),
       'parral_lin154': ((5, '154'), (4, '154'), 'l'), 'linares_tr': ((2, '66'), (5, '154'), 'tr'),
       'maule_tr': ((3, '154'), (3, '220'), 'tr'), 'maule_itahue220': ((1, '220'), (3, '220'), 'l'),
       'maule_ancoa220': ((3, '220'), (4, '220'), 'l')}
# dónde va el valor de cada tramo: (left, top, alineación)
CET = {'src': (416, 64, ''), 'itahue_sf66': (117, 66, ' ce'), 'norte66': (280, 66, ' ce'), 'sur66': (524, 66, ' ce'),
       'sf_cand': (90, 140, ''), 'it_66_154': (253, 110, ''), 'it_154_220': (253, 170, ''), 'parral_tr': (740, 110, ''),
       'maule_itahue154': (361, 126, ' ce'), 'lin_maule154': (565, 156, ' ce'), 'parral_lin154': (646, 156, ' ce'), 'linares_tr': (556, 104, ''), 'maule_tr': (469, 170, ' der'),
       'maule_itahue220': (361, 182, ' ce'), 'maule_ancoa220': (605, 182, ' ce')}
CBL = [(0, '66'), (1, '66'), (2, '66'), (4, '66'), (1, '154'), (3, '154'), (4, '154'), (5, '154'), (3, '220')]   # nodos blancos
CTRONC = {'Candelaria': 0, 'Itahue': 1, 'Ancoa': 4}
CM = CH['metodos']
def panel_ch(tit, m):
    v, v1, d, gana = CM[m]['tramos'], CM['Actual']['tramos'], CM[m]['d'], TRC[CM[m]['gana']]
    pt_ = lambda c: (PXC[c[0]], CY[c[1]])
    seg = lambda ks: ' '.join('M {} {} L {} {}'.format(*pt_(CTR[k][0]), *pt_(CTR[k][1])) for k in ks)
    circ = lambda x, y, r: f'M {x - r} {y} a {r} {r} 0 1 0 {2 * r} 0 a {r} {r} 0 1 0 {-2 * r} 0'
    lin = [k for k in CTR if CTR[k][2] == 'l']; trf = [k for k in CTR if CTR[k][2] == 'tr']
    ln = [f'<path d="{seg(lin)}" stroke="#A9B1C2" stroke-width="4" fill="none"/>',
          f'<path d="{seg(trf)}" stroke="#A9B1C2" stroke-width="4" stroke-dasharray="10 8" fill="none"/>']
    ruta = CM[m]['ruta']
    rl, rt = [k for k in ruta if CTR[k][2] == 'l'], [k for k in ruta if CTR[k][2] == 'tr']
    if rl: ln.append(f'<path d="{seg(rl)}" stroke="#D9691E" stroke-width="9" stroke-linecap="round" fill="none"/>')
    if rt: ln.append(f'<path d="{seg(rt)}" stroke="#D9691E" stroke-width="9" stroke-dasharray="14 7" fill="none"/>')
    ln.append(f'<path d="{" ".join(circ(*pt_(c), 10) for c in CBL)}" fill="#FFFDF8" stroke="#4B556B" stroke-width="3"/>')
    ln.append(f'<path d="{" ".join(f"M {PX[c] - 12} {CY["220"] - 12} h 24 v 24 h -24 Z" for c in CTRONC.values())}" fill="#16213A"/>')
    ln.append(f'<circle cx="{PX[2]}" cy="{CY["13"]}" r="14" fill="#D9691E" stroke="#16213A" stroke-width="3"/>')
    ln.append(precio_svg(PX[CTRONC[gana]], CH['precio'][gana]))
    # Ω de cada tramo como texto del SVG: el visor admite a lo más 24 hijos posicionados por div
    for k, (x, y, al) in CET.items():
        c_ = abs(v[k] - v1[k]) > 1e-9
        xa, anc = {' ce': (x + 45, 'middle'), ' der': (x + 90, 'end')}.get(al, (x, 'start'))
        ln.append(f'<text x="{xa}" y="{y + 19}" text-anchor="{anc}" font-family="Inter, Arial, sans-serif" font-size="20" '
                  f'font-weight="{700 if c_ else 400}" fill="{"#1B2437" if c_ else "#4B556B"}">{fx(v[k])}</text>')
    svg = (f'<svg style="position:absolute; left:0; top:0" width="812" height="{PAN_H}" viewBox="0 0 812 {PAN_H}" '
           f'aria-label="camino más corto desde Chacahuín: {gana}">' + ''.join(ln) + '</svg>\n')
    ps = [f'<p class="pt-t">{tit}</p>', f'<p class="pn pv izq" style="left:{PX[2] + 22}px; top:33px">Chacahuín</p>']
    ps += [f'<p class="pn" style="left:{PX[c] - 80}px; top:44px">{n}</p>' for n, c in [('S. Fernando', 0), ('Itahue', 1), ('Parral', 4)]]
    ps.append(f'<p class="pn" style="left:{PX[3] - 80}px; top:228px">Maule</p>')
    ps.append(f'<p class="pn" style="left:{PXC[5] - 80}px; top:104px">Linares</p>')
    for n, c in CTRONC.items():
        w = ' w' if n == gana else ''
        ps.append(f'<p class="pn tr{w}" style="left:{PX[c] - 80}px; top:228px">{n}</p>')
        ps.append(f'<p class="pdx{w}" style="left:{PX[c] - 80}px; top:254px">{es(d[n], 1)} Ω</p>')
    return f'<div class="pan">\n{svg}' + '\n'.join(ps) + '\n</div>\n'
CPAN = [('1 Actual, sin referir', 'Actual'), ('2 Referido', 'Referido'), ('3 Referido + todos los trafos en 0', 'Ref+Todos'), ('4 Referido + subestación troncal', 'Ref+Sub')]
assert CM['Ref+Todos']['gana'] != CM['Ref+Sub']['gana']
_pc = CH['precio']
escribe('caso-ch', f'''<section id="caso-ch" data-transition="fade">
<p class="eyebrow">CASO REAL</p>
<h2>Chacahuín 13 kV: troncal asignada con cada método</h2>
<div class="pans">
{"".join(panel_ch(*p) for p in CPAN)}</div>
<p class="nota pan-nota">Ω de cada tramo (ENT). De arriba abajo: 13, 66, 154 y 220 kV; punteado: trafo. En naranjo, el camino más corto; en verde, el precio de nudo asignado.</p>
<aside>La misma red cuatro veces, una por método: Chacahuín en 13 kV, colgando de la red de 66 kV de Linares, que sube a 154 y 220 kV por Itahue (norte), San Fernando, Linares y Parral (sur). Los números son la reactancia del ENT de cada tramo, en ohm; los resaltados son los que cambia cada método. Con el método actual, la ruta larga de 66 kV hasta San Fernando suma poco y Chacahuín queda en Candelaria. Al referir a 220 kV, los ohm de 66 kV se multiplican por {es(REFK, 1)} y el camino más corto sube de tensión en Parral y Maule: gana Ancoa. Con todos los trafos en cero, Chacahuín sube a 154 kV en Linares sin costo y llega a Ancoa por Maule: gana Ancoa. Con la subestación troncal en cero solo caen los trafos de Itahue (66/154 y 154/220 kV): la ruta de 66 kV al norte entra directo y gana Itahue, que es lo vigente. San Fernando–Candelaria incluye trafos y líneas. Precio de nudo: Candelaria {es(_pc["Candelaria"])}, Itahue {es(_pc["Itahue"])} y Ancoa {es(_pc["Ancoa"])} $/kW-mes; Chacahuín tiene {es(CH["mw"])} MW.</aside>
</section>
''')

# ------------------------------------------------------------------ complementario: qué es el ENT corregido
# Grupos y tramos corregidos: scripts/referido/dos_por_dos.py (bloques = tramos DISCREPA de
# revision/output/homologacion_clasificada.xlsx con valor sugerido, paralelos juntos). 116 / 48: LOGICA.md §4.
CORR = [('CNE e Infotécnica coinciden entre sí; el ENT no', 297, 'Promedio CNE + Infotécnica'),
        ('CNE e Infotécnica no coinciden entre sí', 241, 'La más cercana al ENT'),
        ('Solo hay dato confiable de CNE', 102, 'CNE'),
        ('Solo hay dato confiable de Infotécnica', 87, 'Infotécnica')]
_fc = ''.join(f'<div class="fila-c"><p class="c-t">{a}</p><p class="c-n">{es(n)}</p><p class="c-t">{v}</p></div>\n' for a, n, v in CORR)
escribe('ap-corregido', f'''<section id="ap-corregido" data-transition="fade">
<p class="eyebrow">MATERIAL COMPLEMENTARIO</p>
<h2>ENT corregido: los tramos que difieren de CNE o Infotécnica, al valor sugerido</h2>
<div class="chart">
<div class="cab-c">
<p class="c-h">Caso</p><p class="c-hd">Tramos<br><span style="font-size:18px; font-weight:400; color:#6B7488">n°</span></p><p class="c-h">Valor de X que se usa<br><span style="font-size:18px; font-weight:400; color:#6B7488">R: de la misma fuente</span></p>
</div>
{_fc}<div class="fila-c tot"><p class="c-tf">Total: X difiere 15 % o más</p><p class="c-nf">{es(sum(n for _, n, _ in CORR))}</p><p class="c-tf">Los tramos en paralelo van juntos: 668 correcciones</p></div>
</div>
<ul class="lista-c">
<li>Se corrigen todos de una vez, con el valor sugerido de la validación, sin revisar uno por uno.</li>
<li>De las 668 correcciones, 116 cambian la troncal de alguna barra y 48 son imprescindibles: corregir esos 48 da lo mismo que los 116.</li>
</ul>
<aside>El ENT corregido es el mismo catastro ENT con un cambio: los tramos cuya reactancia difiere 15 % o más de CNE o de Infotécnica toman el valor sugerido por la validación previa. Si CNE e Infotécnica coinciden entre sí, se usa su promedio; si no coinciden, la más cercana al ENT; si solo una es confiable, esa. La R se toma de la misma fuente. Los tramos en paralelo se corrigen juntos, por eso se habla de 668 grupos (727 tramos). No hubo revisión manual tramo a tramo: sirve para medir cuánto pesan los datos. De los 668 grupos, 116 cambian la troncal de alguna barra y 48 son imprescindibles.</aside>
</section>
''')

# ------------------------------------------------------------------ complementario: fuera de la comparación y pendientes
fuera = R.index.difference(comun); mwf = (iny_t.add(ret_t, fill_value=0)).reindex(fuera).fillna(0)
sin_pf = int(R.loc[fuera, 'PF Ref+Sub X'].isna().sum()); sin_ent = int(R.loc[fuera, 'ENT Ref+Sub X'].isna().sum())
mayor = mwf.idxmax()
_pff = fuera[R.loc[fuera, REC].notna()]; _a = R.loc[_pff, REC]; _m = (iny_t.add(ret_t, fill_value=0)).reindex(_pff).fillna(0)
PFF_N, PFF_CH = len(_pff), int((_a != PN[_pff]).sum()); PFF_MM = float(((_a.map(precio) - PN[_pff].map(precio)) * _m / 1000).abs().sum())
_ne = R.loc[fuera, 'ENT Ref+Sub X'].isna(); _np = R.loc[fuera, 'PF Ref+Sub X'].isna()
sin_match = int((_ne & (EV.sustituta.reindex(fuera) == 'SIN_MATCH')).sum()); otras = int((~_ne & ~_np).sum())
MPf = pd.read_csv(DATOS / 'margen_pf.csv', index_col='barra', encoding='utf-8-sig')['margen %'].reindex(comun)
MEn = pd.read_csv(DATOS / 'margen_ent.csv', index_col='barra', encoding='utf-8-sig')['actual: margen %'].reindex(comun)
L50 = pd.read_excel(DATOS / 'minimo_camino_powerfactory.xlsx', sheet_name='Revisar ≥50 km')
L50 = L50[L50['Barra'].isin(R.index)]; por_rev = int(L50['Motivo (preliminar)'].astype(str).str.startswith(('Revisar', 'PF y ENT')).sum())
escribe('ap-pendientes', f'''<section id="ap-pendientes">
<p class="eyebrow">MATERIAL COMPLEMENTARIO</p>
<h2>Qué queda fuera de la comparación y qué falta</h2>
<div class="ap">
<div class="ap-col">
<h3>{es(len(fuera))} de {es(NTOT)} barras sin comparar</h3>
<ul class="lista-c">
<li>Se comparan {es(N)}: las con resultado en las tres fuentes.</li>
<li>{es(sin_pf)} sin PowerFactory, {es(sin_ent)} sin ENT ({es(sin_match)} no están en el ENT){"; " + es(otras) + " sin ENT corregido" if otras else ""}.</li>
<li>{es(int((mwf > 0).sum()))} con MW: {es(mwf.sum())} MW ({pc(100 * mwf.sum() / MWTOT, 1)}). Mayor: {mayor.replace("_", " ").split()[0]}, {es(mwf.max())} MW.</li>
<li>Las {es(PFF_N)} con PowerFactory sí se compararon con lo vigente (recomendada): {es(PFF_CH)} cambian, {es(PFF_MM)} MM$/mes.</li>
</ul>
</div>
<div class="ap-col">
<h3>Pendientes</h3>
<ul class="lista-c">
<li>Casi empates (menos de 5 % de margen): {pc(100 * (MPf < 5).mean())} con PowerFactory, {pc(100 * (MEn < 5).mean())} con ENT.</li>
<li>{es(len(L50))} barras a más de 50 km de lo vigente: {es(por_rev)} por revisar.</li>
<li>Interruptores: estado real o red toda cerrada, por decidir.</li>
<li>Efecto por empresa: falta pasarlo por el Balance completo.</li>
<li>Coordenadas con error en algunas barras.</li>
<li>Minuta del cambio de método, por completar.</li>
</ul>
</div>
</div>
<aside>De las {es(NTOT)} barras del {BAL}, {es(len(fuera))} no entran en las tablas porque les falta resultado en alguna fuente. Con PowerFactory las barras existen en el modelo y el problema es ubicarlas (parear el nombre o confirmar la ubicación); con el ENT, la mayoría no está en el catastro ni tiene sustituta. La lista con candidatos está en barras_sin_ubicar_powerfactory.xlsx. Un casi empate es una barra con dos troncales a casi la misma distancia eléctrica, donde un cambio menor en un dato cambia la asignación.</aside>
</section>
''')
assert (M.cerca + M.lejos + M.igual == M.distintas).all()
if M.igual.sum(): print('OJO: barras que cambian de troncal sin diferencia de distancia o sin coordenadas:', M.igual.to_dict())
print(f'barras {N} de {NTOT} | total sistema {TOT:.0f} MM$/mes | recomendada {rec["abs"]:.0f} | hoy {hoy["abs"]:.0f}')
