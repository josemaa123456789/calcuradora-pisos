// Utilidades compartidas por todas las calculadoras.
window.CP = (function () {
  // Enlace de pago de Stripe de la plantilla (no es secreto).
  const COMPRA = 'https://buy.stripe.com/9B6aEZeb4c475My1i85Ne00';
  const $ = id => document.getElementById(id);
  // Acepta "150000", "150.000", "3,5", "3.5", "150.000,50".
  const num = id => {
    let s = String($(id).value).trim().replace(/[\s€%]/g, '');
    if (s.includes(',')) s = s.replace(/\./g, '').replace(',', '.');
    else if (/^\d{1,3}(\.\d{3})+$/.test(s)) s = s.replace(/\./g, '');
    const n = parseFloat(s);
    return isFinite(n) ? n : NaN;
  };
  const eur = (v, d = 0) => (v < 0 ? '−' : '') + Math.abs(v).toLocaleString('es-ES', { minimumFractionDigits: d, maximumFractionDigits: d }) + ' €';
  const pct = (v, d = 1) => isFinite(v) ? v.toLocaleString('es-ES', { minimumFractionDigits: d, maximumFractionDigits: d }) + ' %' : '–';
  const show = v => String(v).replace('.', ',');
  // Cuota de un préstamo francés.
  const cuota = (L, tinAnual, meses) => {
    if (!(L > 0) || !(meses > 0)) return 0;
    const r = tinAnual / 1200;
    return r > 0 ? L * r / (1 - Math.pow(1 + r, -meses)) : L / meses;
  };
  // Lee y valida los campos; marca los que fallan. Devuelve null si hay error.
  const leer = (ids, errId, extra) => {
    const v = {}, bad = [];
    ids.forEach(k => { v[k] = num(k); if (!(v[k] >= 0)) bad.push(k); });
    const msg = bad.length ? 'Revisa los campos marcados: deben ser números positivos.' : (extra ? extra(v) : '');
    ids.forEach(k => $(k).parentNode.classList.toggle('bad', bad.includes(k)));
    if ($(errId)) $(errId).textContent = msg || '';
    return msg ? null : v;
  };
  const iniciar = (ids, calc, presets) => {
    const go = () => { try { calc(); } catch (e) { console.error(e); } };
    const set = p => { ids.forEach(k => { if (k in p) $(k).value = show(p[k]); }); go(); };
    $('f').addEventListener('input', go);
    $('f').addEventListener('change', go);
    $('f').addEventListener('submit', e => e.preventDefault());
    document.querySelectorAll('[data-p]').forEach(b => b.addEventListener('click', () => set(presets[+b.dataset.p])));
    set(presets[0]);
  };
  const barra = (barId, legId, segs, total, totLabel) => {
    $(barId).innerHTML = segs.map(s => `<i style="width:${total > 0 ? Math.max(0, s[1]) / total * 100 : 0}%;background:${s[2]}" title="${s[0]}"></i>`).join('');
    $(legId).innerHTML = segs.map(s => `<div><em style="background:${s[2]}"></em><span>${s[0]}</span><span>${eur(s[1])}</span></div>`).join('') +
      (totLabel ? `<div class="tot"><em></em><span>${totLabel}</span><span>${eur(total)}</span></div>` : '');
  };
  document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('a.buy').forEach(a => { a.href = COMPRA; });
    const nav = document.querySelector('.nav'), cur = nav && nav.querySelector('[aria-current]');
    if (cur && nav.scrollWidth > nav.clientWidth) nav.scrollLeft = cur.offsetLeft - (nav.clientWidth - cur.offsetWidth) / 2;
  });
  return { $, num, eur, pct, cuota, leer, iniciar, barra };
})();
