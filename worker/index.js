import gestion from '../producto/plantilla-gestion-alquileres.xlsx';
import analizador from '../producto/kit/analizador-de-pisos.xlsx';
import guia from '../producto/kit/guia-primer-piso-para-alquilar.pdf';
import contrato from '../producto/plantillas/1-contrato-arrendamiento-vivienda.docx';
import inventario from '../producto/plantillas/2-inventario-estado-vivienda.docx';
import recibo from '../producto/plantillas/3-recibo-alquiler.docx';
import control from '../producto/plantillas/4-control-ingresos-gastos.xlsx';
import { crear } from './descarga.js';

export default crear({
  'plantilla-gestion-alquileres.xlsx': gestion,
  'analizador-de-pisos.xlsx': analizador,
  'guia-primer-piso-para-alquilar.pdf': guia,
  '1-contrato-arrendamiento-vivienda.docx': contrato,
  '2-inventario-estado-vivienda.docx': inventario,
  '3-recibo-alquiler.docx': recibo,
  '4-control-ingresos-gastos.xlsx': control
});
