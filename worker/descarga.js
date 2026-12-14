// Entrega de los productos solo a quien ha pagado.
// Stripe redirige tras el pago a /descarga?session_id={CHECKOUT_SESSION_ID}.
// Se comprueba la sesión con la API de Stripe (clave secreta en STRIPE_SECRET_KEY).
// Cada Payment Link lleva metadata.producto (kit, plantillas, pack), que Stripe copia
// a la sesión; sin ese dato la compra es la plantilla de gestión (enlace original).

const TIPOS = {
  xlsx: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
  docx: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
  pdf: 'application/pdf'
};

// Archivos que se pueden descargar: nombre público → descripción.
export const ARCHIVOS = {
  'plantilla-gestion-alquileres.xlsx': 'Plantilla de gestión de alquileres (Excel)',
  'analizador-de-pisos.xlsx': 'Analizador de pisos (Excel)',
  'guia-primer-piso-para-alquilar.pdf': 'Guía «Tu primer piso para alquilar» (PDF)',
  '1-contrato-arrendamiento-vivienda.docx': 'Contrato de arrendamiento de vivienda (Word)',
  '2-inventario-estado-vivienda.docx': 'Inventario y estado de la vivienda (Word)',
  '3-recibo-alquiler.docx': 'Recibo de alquiler (Word)',
  '4-control-ingresos-gastos.xlsx': 'Control de ingresos y gastos (Excel)'
};

const KIT = ['analizador-de-pisos.xlsx', 'guia-primer-piso-para-alquilar.pdf'];
const PLANTILLAS = ['1-contrato-arrendamiento-vivienda.docx', '2-inventario-estado-vivienda.docx', '3-recibo-alquiler.docx', '4-control-ingresos-gastos.xlsx'];

// Qué incluye cada producto.
export const PRODUCTOS = {
  gestion: { nombre: 'la plantilla de gestión de alquileres', archivos: ['plantilla-gestion-alquileres.xlsx'] },
  kit: { nombre: 'el Kit del inversor', archivos: KIT },
  plantillas: { nombre: 'las Plantillas para caseros', archivos: PLANTILLAS },
  pack: { nombre: 'el pack completo', archivos: [...KIT, ...PLANTILLAS] }
};

// Devuelve { estado: 'ok' | motivo del rechazo, producto } (nunca incluye la clave).
export async function comprobar(id, key, fetchFn = fetch) {
  if (!key) return { estado: 'sin-clave' };
  if (!/^cs_(test|live)_[A-Za-z0-9]{10,200}$/.test(id || '')) return { estado: 'id-invalido' };
  const r = await fetchFn('https://api.stripe.com/v1/checkout/sessions/' + id, {
    headers: { Authorization: 'Bearer ' + key }
  });
  if (!r.ok) return { estado: 'stripe-' + r.status };
  const s = await r.json();
  const pagada = s.status === 'complete' && (s.payment_status === 'paid' || s.payment_status === 'no_payment_required');
  if (!pagada) return { estado: 'no-pagado' };
  const p = (s.metadata && s.metadata.producto) || 'gestion';
  if (!PRODUCTOS[p]) return { estado: 'producto-desconocido' };
  return { estado: 'ok', producto: p };
}

export async function pagado(id, key, fetchFn = fetch) {
  return (await comprobar(id, key, fetchFn)).estado === 'ok';
}

const pagina = (titulo, cuerpo, estado = 200) => new Response(`<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>${titulo}</title>
<style>body{margin:0;font:17px/1.55 Arial,sans-serif;background:#fff;color:#141414;display:grid;place-items:center;min-height:100vh;padding:24px;box-sizing:border-box}
main{max-width:520px}h1{font-size:34px;line-height:1.1;margin:0 0 12px}a.b{display:inline-block;background:#ff5a1f;color:#1a0c05;font-weight:700;text-decoration:none;padding:14px 22px;border-radius:999px;margin:6px 0}p{color:#444}
ul.d{list-style:none;padding:0;margin:12px 0}ul.d li{margin:0 0 4px}
@media(prefers-color-scheme:dark){body{background:#121110;color:#f2efe9}p{color:#bbb}}</style></head><body><main>${cuerpo}</main></body></html>`,
  { status: estado, headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store' } });

const AYUDA = {
  gestion: '<p>Funciona en Excel, Google Sheets y LibreOffice. Empieza por la pestaña «Cómo usar».</p>',
  kit: '<p>Empieza por la guía: cada capítulo te dice qué apuntar en el Analizador.</p>',
  plantillas: '<p>Rellena los campos entre corchetes y revisa la normativa de tu comunidad autónoma antes de firmar.</p>',
  pack: '<p>Empieza por la guía del Kit. Las plantillas te sirven cuando ya tengas inquilino.</p>'
};

// archivos: { nombre público: contenido }
export function crear(archivos) {
  return {
    async fetch(req, env) {
      const url = new URL(req.url);
      const id = url.searchParams.get('session_id') || '';
      if (url.pathname === '/descarga' || url.pathname === '/descarga/') {
        const r = await comprobar(id, env.STRIPE_SECRET_KEY);
        if (r.estado !== 'ok') return pagina('Pago no encontrado',
          `<h1>No encontramos tu pago</h1><p>Si acabas de pagar, vuelve a abrir el enlace del correo de confirmación de Stripe o escríbenos y te enviamos tu compra.</p><p><a href="/">Volver a la calculadora</a></p><p style="font-size:12px;color:#999">Código: ${r.estado}</p>`, 403);
        const prod = PRODUCTOS[r.producto];
        const sid = encodeURIComponent(id);
        const enlaces = prod.archivos.map(n => `<li><a class="b" href="/descarga/${n}?session_id=${sid}">Descargar: ${ARCHIVOS[n]}</a></li>`).join('');
        return pagina('Gracias por tu compra',
          `<h1>Gracias por tu compra</h1><p>Ya puedes descargar ${prod.nombre}. Guarda esta página: el enlace sigue funcionando si necesitas volver a descargarlo.</p>
<ul class="d">${enlaces}</ul>${AYUDA[r.producto]}<p><a href="/">Volver a la calculadora</a></p>`);
      }
      const m = url.pathname.match(/^\/descarga\/([a-z0-9-]+\.(xlsx|docx|pdf))$/);
      if (m && ARCHIVOS[m[1]] && archivos[m[1]]) {
        const r = await comprobar(id, env.STRIPE_SECRET_KEY);
        if (r.estado !== 'ok') return new Response('Pago no verificado (' + r.estado + ')', { status: 403 });
        if (!PRODUCTOS[r.producto].archivos.includes(m[1])) return new Response('Este archivo no está incluido en tu compra.', { status: 403 });
        return new Response(archivos[m[1]], { headers: { 'content-type': TIPOS[m[2]], 'content-disposition': `attachment; filename="${m[1]}"`, 'cache-control': 'private, no-store' } });
      }
      return env.ASSETS.fetch(req);
    }
  };
}
