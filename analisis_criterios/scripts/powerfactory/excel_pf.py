import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
D = pd.read_pickle('revision_pf.pkl'); R = D['R']; dif = D['dif'].reset_index().rename(columns={'index': 'Barra'})
leeme = [('Qué es', 'Mínimo camino eléctrico calculado con la red del modelo PowerFactory (BD BPOT_2610_Def, caso Base SEN), comparado contra PN2604 y contra el mismo método con los datos del ENT.'),
         ('Red', 'Exportación DPL: 31.667 barras unidas por 26.894 acoplamientos cerrados (4.879 nodos eléctricos), 1.875 líneas (R1, X1), 1.360 trafos de 2 devanados y 269 de 3 (uk y pérdidas del tipo). Todo referido a 220 kV. Los trafos de 3 devanados entran como tres pares con su impedancia de cortocircuito.'),
         ('Método', 'Igual que con el ENT: Dijkstra hacia las troncales del mismo subsistema, paralelos combinados, desempate alfabético. Variantes: Referido; Ref + trafo troncal (anula los trafos que tocan la barra troncal); Ref + misma subestación (anula los trafos de la instalación troncal, ElmSite). Con X o |Z|.'),
         ('Barras', 'Cada barra del Balance se ubica en la red PF por TOPOLOGÍA: desde las 50 troncales se avanza por las líneas y trafos del ENT, buscando el otro extremo solo entre los vecinos eléctricos del nodo PF ya ubicado, y eligiendo por nombre (1.200 barras). El resto, por nombre, solo si el nodo queda cerca de sus vecinos ya ubicados (o con confianza alta si no tiene vecinos). Después se suman las cargas y los generadores del Base_Potencia 2610 def (cargas: hoja 01; generadores: hoja 02 → clave → barra en la hoja 05 del Balance 2610 def), que ubican 824 barras de facturación: llenan 27 barras sin ubicación (entre ellas la troncal Cautín 220, que en el modelo es S/E Nueva Temuco), reemplazan 5 ubicadas solo por nombre y confirman 528. No reemplazan la topología: la barra de facturación de una carga no siempre es donde está conectada. Quedan 46 barras sin ubicar.'),
         ('Ojo', 'La ubicación de barras puede tener errores puntuales; la hoja "A revisar" lista las barras donde PowerFactory da una troncal a más de 100 km y el ENT no. El conjunto "solo ubicadas por topología" es el más confiable.'),
         ('Comparación', 'Las métricas se calculan sobre las mismas barras para las dos fuentes (las que tienen resultado en PowerFactory, o solo las de homologación alta).')]
X = '/home/user/Minimo-Camino-Electrico---Balance-de-Potencia/analisis_criterios/datos/minimo_camino_powerfactory.xlsx'
with pd.ExcelWriter(X, engine='openpyxl') as w:
    pd.DataFrame(leeme, columns=['Tema', 'Explicación']).to_excel(w, sheet_name='Leeme', index=False)
    R.to_excel(w, sheet_name='Comparación', index=False)
    dif[dif.Sospecha != ''].sort_values('MW iny+ret', ascending=False).to_excel(w, sheet_name='A revisar', index=False)
    dif.to_excel(w, sheet_name='PF vs ENT', index=False)
wb = load_workbook(X); az = PatternFill('solid', fgColor='30849B')
for ws in wb.worksheets:
    for c in ws[1]: c.font = Font(bold=True, color='FFFFFF'); c.fill = az; c.alignment = Alignment(wrap_text=True, vertical='center')
    ws.freeze_panes = 'A2'
    for col in ws.columns: ws.column_dimensions[col[0].column_letter].width = max(10, min(45, max(len(str(v.value or '')) for v in col) + 2))
ws = wb['Leeme']; ws.column_dimensions['B'].width = 150
for r in ws.iter_rows(min_row=2): r[0].font = Font(bold=True); r[1].alignment = Alignment(wrap_text=True, vertical='top')
wb.save(X); print('ok')
