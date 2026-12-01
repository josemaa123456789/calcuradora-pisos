import datetime as dt, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule, CellIsRule
from openpyxl.chart import BarChart, Reference
F="Arial"; OR="FF5A1F"
H=Font(name=F,bold=True,color="FFFFFF"); HF=PatternFill("solid",fgColor="141414")
INP=Font(name=F,color="0000FF"); YEL=PatternFill("solid",fgColor="FFF6CC"); N=Font(name=F); B=Font(name=F,bold=True)
thin=Border(bottom=Side(style="thin",color="DDDDDD"))
EUR='#,##0 €;-#,##0 €;-'; PCT='0.0%;-0.0%;-'; DATE='dd/mm/yyyy'
wb=Workbook()
def head(ws,row,cols,widths):
    for i,(c,w) in enumerate(zip(cols,widths),1):
        x=ws.cell(row,i,c); x.font=H; x.fill=HF; x.alignment=Alignment(wrap_text=True,vertical="center")
        ws.column_dimensions[x.column_letter].width=w
    ws.row_dimensions[row].height=32; ws.freeze_panes=ws.cell(row+1,1)
def title(ws,t,sub):
    ws["A1"]=t; ws["A1"].font=Font(name=F,bold=True,size=16)
    ws["A2"]=sub; ws["A2"].font=Font(name=F,italic=True,color="666666")
NP=10
# --- Cómo usar
ws=wb.active; ws.title="Cómo usar"
title(ws,"Plantilla de gestión de alquileres","Rellena solo las celdas con fondo amarillo y texto azul. Lo demás se calcula solo.")
txt=["1. Inmuebles: un piso por fila (hasta 10). Precio, gastos de compra, cuota de hipoteca, inquilino, renta y fechas del contrato.",
"2. Cobros: escribe el año en la celda B3 y apunta lo cobrado cada mes. Deja en blanco los meses sin cobro.",
"3. Gastos: una fila por gasto, con el código del piso (P1, P2…) y la categoría del desplegable. No apuntes aquí la cuota de la hipoteca: ya está en Inmuebles.",
"4. Resumen: ingresos, gastos, rentabilidad neta, cashflow, ocupación y días hasta el fin de cada contrato.",
"","Las filas P1 y P2 llevan datos de ejemplo para que veas el formato. Bórralos y pon los tuyos.",
"Rentabilidad neta = (cobrado − gastos) ÷ inversión total. Cashflow = cobrado − gastos − cuotas de hipoteca del año.",
"No incluye el IRPF del alquiler. Herramienta orientativa: no es asesoramiento fiscal ni financiero.",
"","Leyenda:"]
for i,t in enumerate(txt,4): ws.cell(i,1,t).font=N
ws.cell(14,1,"Dato que rellenas tú").font=INP; ws.cell(14,1).fill=YEL
ws.cell(15,1,"Fórmula: no tocar").font=N
ws.column_dimensions["A"].width=120
# --- Inmuebles
im=wb.create_sheet("Inmuebles")
title(im,"Inmuebles","Una fila por piso. El código (columna A) es el que usarás en Gastos.")
cols=["Código","Dirección","Precio de compra","Impuestos y gastos de compra","Reforma y muebles","Inversión total","Préstamo pendiente","Cuota hipoteca mensual","Inquilino","Renta mensual","Fianza","Inicio contrato","Fin contrato"]
head(im,4,cols,[9,28,15,15,15,15,15,15,22,13,12,14,14])
ex=[["Calle Mayor 12, 3ºB",150000,14500,11000,104000,498,"Lucía Romero",850,850,dt.date(2025,9,1),dt.date(2030,8,31)],
    ["Av. del Puerto 4, 1ºA",95000,9400,2500,0,0,"Daniel Ortega",550,550,dt.date(2026,2,1),dt.date(2027,1,31)]]
for k in range(NP):
    r=5+k; im.cell(r,1,f"P{k+1}").font=B
    for c in [2,3,4,5,7,8,9,10,11,12,13]:
        x=im.cell(r,c); x.font=INP; x.fill=YEL
    if k<2:
        d=ex[k]
        for c,v in zip([2,3,4,5,7,8,9,10,11,12,13],d): im.cell(r,c,v)
    im.cell(r,6,f'=IF(C{r}="","",C{r}+D{r}+E{r})').font=N
    for c in [3,4,5,6,7,8,10,11]: im.cell(r,c).number_format=EUR
    for c in [12,13]: im.cell(r,c).number_format=DATE
# --- Cobros
co=wb.create_sheet("Cobros")
title(co,"Cobros del año","Lo que has cobrado de verdad cada mes. En blanco si ese mes no cobraste.")
co["A3"]="Año"; co["A3"].font=B; co["B3"]=2026; co["B3"].font=INP; co["B3"].fill=YEL
M=["Ene","Feb","Mar","Abr","May","Jun","Jul","Ago","Sep","Oct","Nov","Dic"]
head(co,4,["Código","Dirección"]+M+["Total","Meses cobrados"],[9,28]+[10]*12+[13,11])
for k in range(NP):
    r=5+k; ir=5+k
    co.cell(r,1,f"=Inmuebles!A{ir}").font=Font(name=F,color="008000",bold=True)
    co.cell(r,2,f'=IF(Inmuebles!B{ir}="","",Inmuebles!B{ir})').font=Font(name=F,color="008000")
    for m in range(12):
        x=co.cell(r,3+m); x.font=INP; x.fill=YEL; x.number_format=EUR
        if k==0: x.value=850
        if k==1: x.value=None if m==0 else 550
    co.cell(r,15,f"=SUM(C{r}:N{r})").number_format=EUR
    co.cell(r,16,f'=COUNTIF(C{r}:N{r},">0")')
tr=5+NP
co.cell(tr,1,"Total").font=B
for c in range(3,16):
    L=co.cell(4,c).column_letter; x=co.cell(tr,c,f"=SUM({L}5:{L}{tr-1})"); x.font=B; x.number_format=EUR
# --- Gastos
ga=wb.create_sheet("Gastos")
title(ga,"Registro de gastos","Una fila por gasto. Sin la cuota de la hipoteca.")
head(ga,4,["Fecha","Código piso","Categoría","Concepto","Importe","¿Deducible?"],[13,12,20,40,13,12])
cats=["Comunidad","IBI","Seguro hogar","Seguro impago","Reparación","Mantenimiento","Suministros","Gestión / agencia","Tasa de basuras","Abogado / gestoría","Otros"]
lst=wb.create_sheet("Listas"); 
for i,c in enumerate(cats,1): lst.cell(i,1,c)
for i in range(NP): lst.cell(i+1,2,f"P{i+1}")
for i,c in enumerate(["Sí","No"],1): lst.cell(i,3,c)
lst.sheet_state="hidden"
NG=300
dv1=DataValidation(type="list",formula1=f"=Listas!$B$1:$B${NP}",allow_blank=True)
dv2=DataValidation(type="list",formula1=f"=Listas!$A$1:$A${len(cats)}",allow_blank=True)
dv3=DataValidation(type="list",formula1="=Listas!$C$1:$C$2",allow_blank=True)
for d in (dv1,dv2,dv3): ga.add_data_validation(d)
dv1.add(f"B5:B{4+NG}"); dv2.add(f"C5:C{4+NG}"); dv3.add(f"F5:F{4+NG}")
gex=[(dt.date(2026,1,5),"P1","Comunidad","Cuota trimestral",180,"Sí"),(dt.date(2026,3,10),"P1","Seguro impago","Póliza anual",408,"Sí"),
(dt.date(2026,6,2),"P2","IBI","Recibo IBI 2026",230,"Sí"),(dt.date(2026,7,18),"P1","Reparación","Cambio de termo",390,"Sí"),
(dt.date(2026,9,1),"P2","Seguro hogar","Renovación",155,"Sí")]
for k in range(NG):
    r=5+k
    for c in range(1,7):
        x=ga.cell(r,c); x.font=INP; x.fill=YEL
    ga.cell(r,1).number_format=DATE; ga.cell(r,5).number_format=EUR
    if k<len(gex):
        for c,v in enumerate(gex[k],1): ga.cell(r,c,v)
# --- Resumen
rs=wb.create_sheet("Resumen",1)
rs["A1"]="=\"Resumen \"&Cobros!B3"; rs["A1"].font=Font(name=F,bold=True,size=16)
rs["A2"]="Se calcula solo a partir de Inmuebles, Cobros y Gastos."; rs["A2"].font=Font(name=F,italic=True,color="666666")
head(rs,4,["Código","Dirección","Inversión total","Cobrado","Gastos","Beneficio antes de hipoteca","Rentabilidad neta","Cuotas hipoteca","Cashflow","Ocupación","Días a fin de contrato"],[9,28,15,14,14,16,13,15,14,12,14])
for k in range(NP):
    r=5+k; ir=5+k
    rs.cell(r,1,f"=Inmuebles!A{ir}").font=Font(name=F,color="008000",bold=True)
    rs.cell(r,2,f'=IF(Inmuebles!B{ir}="","",Inmuebles!B{ir})').font=Font(name=F,color="008000")
    rs.cell(r,3,f'=IF(Inmuebles!F{ir}="",0,Inmuebles!F{ir})')
    rs.cell(r,4,f"=Cobros!O{ir}")
    rs.cell(r,5,f'=SUMIFS(Gastos!$E$5:$E${4+NG},Gastos!$B$5:$B${4+NG},A{r},Gastos!$A$5:$A${4+NG},">="&DATE(Cobros!$B$3,1,1),Gastos!$A$5:$A${4+NG},"<="&DATE(Cobros!$B$3,12,31))')
    rs.cell(r,6,f"=D{r}-E{r}")
    rs.cell(r,7,f'=IF(C{r}>0,F{r}/C{r},0)')
    rs.cell(r,8,f'=N(Inmuebles!H{ir})*12')
    rs.cell(r,9,f"=F{r}-H{r}")
    rs.cell(r,10,f'=IF(Inmuebles!B{ir}="",0,Cobros!P{ir}/12)')
    rs.cell(r,11,f'=IF(Inmuebles!M{ir}="","",Inmuebles!M{ir}-TODAY())')
    for c in [3,4,5,6,8,9]: rs.cell(r,c).number_format=EUR
    for c in [7,10]: rs.cell(r,c).number_format=PCT
    rs.cell(r,11).number_format='0;"vencido";-'
    for c in range(3,12): rs.cell(r,c).font=N
tr=5+NP
rs.cell(tr,1,"Total").font=B
for c in [3,4,5,6,8,9]:
    L=rs.cell(4,c).column_letter; x=rs.cell(tr,c,f"=SUM({L}5:{L}{tr-1})"); x.font=B; x.number_format=EUR
rs.cell(tr,7,f"=IF(C{tr}>0,F{tr}/C{tr},0)").number_format=PCT; rs.cell(tr,7).font=B
rs.conditional_formatting.add(f"I5:I{tr}",CellIsRule(operator="lessThan",formula=["0"],font=Font(name=F,color="C8281E",bold=True)))
rs.conditional_formatting.add(f"K5:K{tr-1}",FormulaRule(formula=[f'AND(ISNUMBER(K5),K5<=90)'],fill=PatternFill("solid",fgColor="FFD6C7"),font=Font(name=F,bold=True)))
rs.cell(tr+1,1,"En naranja: contratos que terminan en 90 días o menos.").font=Font(name=F,italic=True,color="666666")
ch=BarChart(); ch.type="col"; ch.title="Cashflow por piso"; ch.y_axis.title="€"; ch.height=7.5; ch.width=18
ch.add_data(Reference(rs,min_col=9,min_row=4,max_row=tr-1),titles_from_data=True)
ch.set_categories(Reference(rs,min_col=1,min_row=5,max_row=tr-1))
ch.legend=None; ch.roundedCorners=False; ch.title.overlay=False; ch.y_axis.title.overlay=False
ch.x_axis.delete=False; ch.y_axis.delete=False
ch.series[0].graphicalProperties.solidFill=OR
rs.add_chart(ch,f"A{tr+3}")
wb.save(sys.argv[1])
