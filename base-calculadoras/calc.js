// Calculadoras Claras: lógica de todas las calculadoras.
// Datos fiscales revisados en diciembre de 2026. Los marcados con "verificar" difieren entre fuentes.
(function(){
const $=id=>document.getElementById(id);
const num=id=>{const v=parseFloat(String($(id).value).replace(',','.'));return isNaN(v)?0:v};
const eur=(v,d=0)=>v.toLocaleString('es-ES',{style:'currency',currency:'EUR',useGrouping:'always',minimumFractionDigits:d,maximumFractionDigits:d});
const pct=v=>v.toLocaleString('es-ES',{useGrouping:'always',maximumFractionDigits:2})+' %';
const out=(rows,big)=>{const o=$('out');o.innerHTML=(big?`<div class="big"><span>${big[0]}</span><strong>${big[1]}</strong></div>`:'')+'<dl>'+rows.map(r=>`<div${r[2]?' class="tot"':''}><dt>${r[0]}</dt><dd>${r[1]}</dd></div>`).join('')+'</dl>'};
// Escala por tramos: [[hasta, tipo%],...] último hasta = Infinity
const escala=(v,t)=>{let prev=0,c=0;for(const [h,r] of t){if(v>prev){c+=(Math.min(v,h)-prev)*r/100}prev=h}return c};

// ITP vivienda usada por CCAA (tipo general, persona física). [tramos, nota]
const ITP={
 "Andalucía":[[[Infinity,7]],"7 % general; 3,5 % o 6 % en casos concretos"],
 "Aragón":[[[400000,8],[450000,8.5],[500000,9],[750000,9.5],[Infinity,10]],"Escala progresiva 8 a 10 %"],
 "Asturias":[[[300000,8],[500000,9],[Infinity,10]],"Escala progresiva 8 a 10 %"],
 "Baleares":[[[400000,8],[600000,9],[1000000,10],[2000000,12],[Infinity,13]],"Escala progresiva 8 a 13 %"],
 "Canarias":[[[Infinity,6.5]],"6,5 %"],
 "Cantabria":[[[Infinity,9]],"9 % (verificar: alguna fuente indica 10 %)"],
 "Castilla-La Mancha":[[[Infinity,9]],"9 %"],
 "Castilla y León":[[[250000,8],[Infinity,10]],"8 % hasta 250.000 €, 10 % el exceso"],
 "Cataluña":[[[1000000,10],[Infinity,11]],"10 % (11 % por encima de 1 M €; 20 % grandes tenedores)"],
 "Comunidad Valenciana":[[[1000000,9],[Infinity,11]],"9 % desde el 1 de junio de 2026 (antes 10 %)"],
 "Extremadura":[[[360000,8],[600000,10],[Infinity,11]],"Escala progresiva 8 a 11 %"],
 "Galicia":[[[Infinity,8]],"8 % (verificar)"],
 "La Rioja":[[[Infinity,7]],"7 %"],
 "Madrid":[[[Infinity,6]],"6 %"],
 "Murcia":[[[Infinity,7.75]],"7,75 % (verificar: alguna fuente indica 8 %)"],
 "Navarra":[[[Infinity,6]],"6 %"],
 "País Vasco":[[[Infinity,4]],"4 % en vivienda"],
 "Ceuta":[[[Infinity,3]],"6 % con bonificación del 50 %"],
 "Melilla":[[[Infinity,3]],"6 % con bonificación del 50 %"]
};
// AJD en obra nueva (verificar cada comunidad antes de publicar)
const AJD={"Andalucía":1.2,"Aragón":1.5,"Asturias":1.2,"Baleares":1.2,"Canarias":0.75,"Cantabria":1.5,"Castilla-La Mancha":1.25,"Castilla y León":1.5,"Cataluña":1.5,"Comunidad Valenciana":1.5,"Extremadura":1.5,"Galicia":1.5,"La Rioja":1,"Madrid":0.75,"Murcia":1.5,"Navarra":0.5,"País Vasco":0.5,"Ceuta":0.5,"Melilla":0.5};
const fillCCAA=id=>{const s=$(id);if(!s)return;s.innerHTML=Object.keys(ITP).map(k=>`<option${k==='Madrid'?' selected':''}>${k}</option>`).join('')};
// En Canarias (IGIC), Ceuta y Melilla (IPSI) no hay IVA y sus tipos no están aquí: solo se calcula el AJD y se avisa.
const SIN_IVA={"Canarias":"IGIC","Ceuta":"IPSI","Melilla":"IPSI"};
const impuestoCompra=(cc,precio,nueva)=>nueva&&SIN_IVA[cc]?{n:`AJD ${pct(AJD[cc])}`,v:precio*AJD[cc]/100,falta:SIN_IVA[cc],
  rows:[[`${SIN_IVA[cc]}: pregunta tu tipo`,"No incluido"],[`AJD (${pct(AJD[cc])})`,eur(precio*AJD[cc]/100)]]}
 :nueva?{n:`IVA 10 % + AJD ${pct(AJD[cc])}`,v:precio*0.10+precio*AJD[cc]/100,
  rows:[["IVA (10 %)",eur(precio*0.10)],[`AJD (${pct(AJD[cc])})`,eur(precio*AJD[cc]/100)]]}
 :{n:ITP[cc][1],v:escala(precio,ITP[cc][0]),rows:[[`ITP · ${ITP[cc][1]}`,eur(escala(precio,ITP[cc][0]))]]};

const C={
hipoteca(){
 const P=num('precio')-num('ahorro'),i=num('interes')/100/12,n=num('anos')*12;
 if(P<=0||n<=0){out([["Revisa los datos","El importe y el plazo deben ser mayores que cero"]]);return}
 const c=i?P*i/(1-Math.pow(1+i,-n)):P/n,tot=c*n,ing=num('ingresos');
 const rows=[["Importe del préstamo",eur(P)],["Total de intereses",eur(tot-P)],["Total pagado al banco",eur(tot)],
  ["Financiación sobre el precio",pct(P/num('precio')*100)]];
 if(ing>0)rows.push(["Cuota sobre tus ingresos netos",pct(c/ing*100)+(c/ing>0.35?' · por encima del 35 % que suelen aceptar los bancos':'')]);
 out(rows,["Cuota mensual",eur(c,2)]);
 // tabla anual
 let s=P,h='<table><thead><tr><th>Año</th><th>Intereses</th><th>Capital</th><th>Pendiente</th></tr></thead><tbody>';
 for(let y=1;y<=n/12;y++){let ii=0,cc=0;for(let m=0;m<12;m++){const x=s*i;ii+=x;cc+=c-x;s-=c-x}
  if(y<=5||y%5===0||y===n/12)h+=`<tr><td>${y}</td><td>${eur(ii)}</td><td>${eur(cc)}</td><td>${eur(Math.max(s,0))}</td></tr>`}
 $('tabla').innerHTML=h+'</tbody></table>';
},
itp(){
 const cc=$('ccaa').value,p=num('precio'),nueva=$('tipo').value==='nueva',r=impuestoCompra(cc,p,nueva);
 out([...r.rows,["Tipo efectivo",pct(r.v/p*100)]],[r.falta?`AJD a pagar, sin el ${r.falta}`:nueva?"IVA + AJD a pagar":"ITP a pagar",eur(r.v)]);
},
gastos(){
 const cc=$('ccaa').value,p=num('precio'),nueva=$('tipo').value==='nueva',hip=$('hipoteca').checked,r=impuestoCompra(cc,p,nueva);
 const notaria=Math.min(Math.max(p*0.003,600),1500),registro=Math.min(Math.max(p*0.0015,400),900),tasacion=hip?350:0;
 const tot=r.v+notaria+registro+tasacion;
 out([...r.rows,["Notaría (estimado)",eur(notaria)],["Registro de la Propiedad (estimado)",eur(registro)],
  ["Tasación (con hipoteca)",eur(tasacion)],
  ["Total gastos",eur(tot),1],["Gastos sobre el precio",pct(tot/p*100)],["Dinero necesario con hipoteca al 80 %",eur(p*0.2+tot),1]],[r.falta?`Gastos de compra, sin el ${r.falta}`:"Gastos de compra",eur(tot)]);
},
plusvalia(){
 // Coeficientes máximos del método objetivo (art. 107.4 TRLRHL), vigentes desde el 1/12/2026 (Real Decreto-ley 29/2026, art. 10; BOE-A-2026-20823).
 // El primero es para menos de un año y se prorratea por meses completos; el último, para 20 años o más.
 const K=[0.17,0.16,0.16,0.17,0.17,0.19,0.21,0.23,0.24,0.25,0.22,0.18,0.14,0.12,0.11,0.11,0.11,0.11,0.13,0.20,0.30];
 const a=Math.min(Math.floor(num('anos')),20),vc=num('vcsuelo'),tipo=num('tipom')/100,comp=num('compra'),vent=num('venta');
 if(vent<=comp){out([["Precio de venta menor o igual al de compra","No hay incremento de valor: no se paga plusvalía (puedes acreditarlo ante el ayuntamiento)"]],["Plusvalía a pagar",eur(0)]);return}
 const meses=Math.floor(num('anos')*12+1e-6);const coef=(num('coef')||K[a])*(a<1?meses/12:1);const obj=vc*coef*tipo;
 const pSuelo=num('vctotal')?vc/num('vctotal'):0,real=(vent-comp)*pSuelo*tipo;
 const best=pSuelo?Math.min(obj,real):obj;
 out([["Método objetivo (catastral × coeficiente)",eur(obj)+` · coef. ${coef.toLocaleString('es-ES',{maximumFractionDigits:4})}`],
  ["Método real (ganancia × % suelo)",pSuelo?eur(real)+` · suelo ${pct(pSuelo*100)}`:"Indica el valor catastral total"],
  ["Se aplica el más favorable",pSuelo?(obj<=real?"Objetivo":"Real"):"Objetivo"]],["Plusvalía a pagar",eur(best)]);
 if(!num('coef'))$('coef').placeholder=String(K[a]).replace('.',',');
},
sueldo(){
 const b=num('bruto'),pagas=+$('pagas').value,maxBase=5101.20*12; // base máxima cotización 2026 aprox.
 const ss=Math.min(b,maxBase)*0.065; // 4,70 CC + 1,55 desempleo + 0,10 FP + 0,15 MEI
 const rn=b-ss-2000; let red=0;
 if(rn<=14852)red=7302;else if(rn<=17673.52)red=7302-1.75*(rn-14852);else if(rn<=19747.5)red=2364.34-1.14*(rn-17673.52);
 const base=Math.max(rn-red,0),hijos=num('hijos'),minimo=5550+(hijos>0?2400:0)+(hijos>1?2700:0)+(hijos>2?4000*(hijos-2):0);
 const T=[[12450,19],[20200,24],[35200,30],[60000,37],[300000,45],[Infinity,47]]; // estatal + autonómica media orientativa
 let irpf=Math.max(escala(base,T)-escala(Math.min(minimo,base),T),0);
 if(b<=16576)irpf=0; // salario exento de retención aprox. (SMI 2026)
 const neto=b-ss-irpf;
 out([["Cotización a la Seguridad Social (6,5 %)",eur(ss)],["IRPF estimado",eur(irpf)+` · ${pct(irpf/b*100)}`],
  ["Neto anual",eur(neto),1],[`Neto por paga (${pagas} pagas)`,eur(neto/pagas)]],["Neto al mes",eur(neto/12)+(pagas===14?' prorrateado':'')]);
},
autonomos(){
 // Tabla 2025 de bases mínimas (los 3 tramos bajos se mantienen en 2026). Tipo 2026: 31,5 % (incluye MEI 0,9 %).
 const R=[[670,653.59],[900,718.95],[1166.70,849.67],[1300,950.98],[1500,960.78],[1700,960.78],[1850,1143.79],[2030,1209.15],
  [2330,1274.51],[2760,1356.21],[3190,1437.91],[3620,1519.61],[4050,1601.31],[6000,1732.03],[Infinity,1928.10]];
 const ing=num('ingresos'),gas=num('gastosm');let rn=ing-gas;rn-= rn>0?rn*0.07:0;
 const i=R.findIndex(r=>rn<=r[0]),base=R[i][1],cuota=base*0.315,plana=$('plana').checked;
 out([["Rendimiento neto computable (tras 7 % de gastos genéricos)",eur(rn,2)],[`Tramo ${i+1} de 15`,i<3?'Tabla reducida':'Tabla general'],
  ["Base mínima de cotización",eur(base,2)],["Cuota anual",eur((plana?80:cuota)*12)]],["Cuota mensual",plana?eur(80)+' tarifa plana':eur(cuota,2)]);
},
finiquito(){
 const anual=num('salario'),dia=anual/365,vac=num('vacaciones'),dext=num('diasextra'),pagas=+$('pagas').value,mes=num('diasmes');
 const ant=num('antig'),tipo=$('tipo').value;
 const salMes=anual/(pagas)*(mes/30);
 const extra=pagas===14?(anual/14)*2*dext/365:0;
 const vacs=dia*vac;
 const dIndem={improcedente:33,objetivo:20,temporal:12,voluntaria:0}[tipo],tope={improcedente:24,objetivo:12,temporal:99,voluntaria:0}[tipo];
 const indem=Math.min(dia*dIndem*ant,(anual/12)*tope);
 const tot=salMes+extra+vacs+indem;
 out([["Salario de los días trabajados este mes",eur(salMes,2)],["Parte proporcional de pagas extra",eur(extra,2)],
  ["Vacaciones no disfrutadas",eur(vacs,2)],["Indemnización",dIndem?eur(indem,2)+` · ${dIndem} días por año`:"No corresponde"],
  ["Total bruto",eur(tot,2),1]],["Finiquito bruto",eur(tot)]);
}
};
const k=document.body.dataset.calc;fillCCAA('ccaa');
if(C[k]){const run=()=>{try{C[k]()}catch(e){out([["Error",String(e.message)]])}};
 document.querySelectorAll('input,select').forEach(e=>e.addEventListener('input',run));run();}
})();
