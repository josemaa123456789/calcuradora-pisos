// Entrega de la plantilla solo a quien ha pagado.
// Stripe redirige tras el pago a /descarga?session_id={CHECKOUT_SESSION_ID}.
// Se comprueba la sesión con la API de Stripe (clave secreta en STRIPE_SECRET_KEY).
const NOMBRE = 'plantilla-gestion-alquileres.xlsx';
const XLSX = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet';

export async function pagado(id, key, fetchFn = fetch) {
  return (await comprobar(id, key, fetchFn)) === 'ok';
}

// Devuelve 'ok' o el motivo del rechazo (nunca incluye la clave).
export async function comprobar(id, key, fetchFn = fetch) {
  if (!key) return 'sin-clave';
  if (!/^cs_(test|live)_[A-Za-z0-9]{10,200}$/.test(id || '')) return 'id-invalido';
  const r = await fetchFn('https://api.stripe.com/v1/checkout/sessions/' + id, {
    headers: { Authorization: 'Bearer ' + key }
  });
  if (!r.ok) return 'stripe-' + r.status;
  const s = await r.json();
  return s.status === 'complete' && (s.payment_status === 'paid' || s.payment_status === 'no_payment_required') ? 'ok' : 'no-pagado';
}

const pagina = (titulo, cuerpo, estado = 200) => new Response(`<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>${titulo}</title>
<style>body{margin:0;font:17px/1.55 Arial,sans-serif;background:#fff;color:#141414;display:grid;place-items:center;min-height:100vh;padding:24px;box-sizing:border-box}
main{max-width:520px}h1{font-size:34px;line-height:1.1;margin:0 0 12px}a.b{display:inline-block;background:#ff5a1f;color:#1a0c05;font-weight:700;text-decoration:none;padding:14px 22px;border-radius:999px;margin:10px 0}p{color:#444}
@media(prefers-color-scheme:dark){body{background:#121110;color:#f2efe9}p{color:#bbb}}</style></head><body><main>${cuerpo}</main></body></html>`,
  { status: estado, headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store' } });

export function crear(archivo) {
  return {
    async fetch(req, env) {
      const url = new URL(req.url);
      const id = url.searchParams.get('session_id') || '';
      if (url.pathname === '/descarga' || url.pathname === '/descarga/') {
        const motivo = await comprobar(id, env.STRIPE_SECRET_KEY);
        if (motivo !== 'ok') return pagina('Pago no encontrado',
          `<h1>No encontramos tu pago</h1><p>Si acabas de pagar, vuelve a abrir el enlace del correo de confirmación de Stripe o escríbenos y te enviamos la plantilla.</p><p><a href="/">Volver a la calculadora</a></p><p style="font-size:12px;color:#999">Código: ${motivo}</p>`, 403);
        return pagina('Gracias por tu compra',
          `<h1>Gracias por tu compra</h1><p>Tu plantilla está lista. Guarda esta página: el enlace sigue funcionando si necesitas volver a descargarla.</p>
<a class="b" href="/descarga/${NOMBRE}?session_id=${encodeURIComponent(id)}">Descargar la plantilla</a>
<p>Funciona en Excel, Google Sheets y LibreOffice. Empieza por la pestaña «Cómo usar».</p><p><a href="/">Volver a la calculadora</a></p>`);
      }
      if (url.pathname === '/descarga/' + NOMBRE) {
        const motivo = await comprobar(id, env.STRIPE_SECRET_KEY);
        if (motivo !== 'ok') return new Response('Pago no verificado (' + motivo + ')', { status: 403 });
        return new Response(archivo, { headers: { 'content-type': XLSX, 'content-disposition': `attachment; filename="${NOMBRE}"`, 'cache-control': 'private, no-store' } });
      }
      return env.ASSETS.fetch(req);
    }
  };
}
