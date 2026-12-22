import gestion from '../producto/plantilla-gestion-alquileres.xlsx';
import analizador from '../producto/kit/analizador-de-pisos.xlsx';
import guia from '../producto/kit/guia-primer-piso-para-alquilar.pdf';
import contrato from '../producto/plantillas/1-contrato-arrendamiento-vivienda.docx';
import inventario from '../producto/plantillas/2-inventario-estado-vivienda.docx';
import recibo from '../producto/plantillas/3-recibo-alquiler.docx';
import control from '../producto/plantillas/4-control-ingresos-gastos.xlsx';
import { crear } from './descarga.js';

const tienda = crear({
  'plantilla-gestion-alquileres.xlsx': gestion,
  'analizador-de-pisos.xlsx': analizador,
  'guia-primer-piso-para-alquilar.pdf': guia,
  '1-contrato-arrendamiento-vivienda.docx': contrato,
  '2-inventario-estado-vivienda.docx': inventario,
  '3-recibo-alquiler.docx': recibo,
  '4-control-ingresos-gastos.xlsx': control
});

// Las descargas las resuelve descarga.js. Lo que no existe en public/ responde con la página 404 de la web.
// No se usa not_found_handling de wrangler: con él, las visitas a /descarga no pasarían por este Worker.
export default {
  async fetch(req, env, ctx) {
    const r = await tienda.fetch(req, env, ctx);
    if (r.status !== 404 || req.method !== 'GET') return r;
    const p = await env.ASSETS.fetch(new Request(new URL('/404', req.url)));
    return p.ok ? new Response(p.body, { status: 404, headers: p.headers }) : r;
  }
};
