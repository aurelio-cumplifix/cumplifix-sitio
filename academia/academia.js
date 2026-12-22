/* Academia CUMPLIFIX, S.C. · Temporada 2 (2027)
   Fechas en hora del centro de México: sesiones pasadas, próxima sesión,
   cuenta regresiva de la preinscripción y filtros del temario. */
(function () {
  'use strict';
  var nodo = document.getElementById('acad-datos');
  if (!nodo) return;
  var D;
  try { D = JSON.parse(nodo.textContent); } catch (e) { return; }
  var MESL = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'];

  // Fecha de hoy (AAAA-MM-DD) en la Ciudad de México. ?f=AAAA-MM-DD sólo para pruebas.
  function hoyMX() {
    var m = /[?&]f=(\d{4}-\d{2}-\d{2})/.exec(location.search);
    if (m) return m[1];
    try { return new Date().toLocaleDateString('en-CA', { timeZone: 'America/Mexico_City' }); }
    catch (e) { var d = new Date(Date.now() - 6 * 3600000); return d.toISOString().slice(0, 10); }
  }
  function dias(a, b) { // días naturales de a a b
    return Math.round((Date.UTC(+b.slice(0, 4), +b.slice(5, 7) - 1, +b.slice(8, 10)) -
      Date.UTC(+a.slice(0, 4), +a.slice(5, 7) - 1, +a.slice(8, 10))) / 86400000);
  }
  function el(tag, txt, cls) { var x = document.createElement(tag); if (txt != null) x.textContent = txt; if (cls) x.className = cls; return x; }

  var hoy = hoyMX();

  // Sesiones pasadas
  var tarjetas = document.querySelectorAll('[data-tem] .ses');
  Array.prototype.forEach.call(tarjetas, function (c) {
    if (c.getAttribute('data-fecha') < hoy) c.classList.add('past');
  });

  // Próxima sesión
  var caja = document.querySelector('[data-next]');
  var prox = null;
  for (var i = 0; i < D.sesiones.length; i++) { if (D.sesiones[i].fecha >= hoy) { prox = D.sesiones[i]; break; } }
  if (caja) {
    caja.textContent = '';
    if (prox) {
      var p = prox.fecha.split('-');
      caja.appendChild(el('p', (prox.fecha === hoy ? 'Hoy · sesión ' : 'Próxima sesión · ') + prox.n + ' de 11', 't'));
      var d = el('p', null, 'd'); d.appendChild(el('b', String(+p[2]))); d.appendChild(el('span', MESL[+p[1] - 1].toUpperCase()));
      caja.appendChild(d);
      caja.appendChild(el('h3', prox.titulo));
      var ul = el('ul'); prox.temas.forEach(function (t) { ul.appendChild(el('li', t)); }); caja.appendChild(ul);
      caja.appendChild(el('p', 'Miércoles de 10:00 a 13:00 h · en línea', 'h'));
    } else {
      caja.appendChild(el('p', 'Temporada 2 concluida', 't'));
      caja.appendChild(el('h3', 'Gracias por acompañarnos. Muy pronto, la Temporada 3.'));
    }
  }

  // Cuenta regresiva de la preinscripción (se oculta después del día límite)
  var cd = document.querySelector('[data-countd]');
  if (cd && hoy <= D.vence) {
    var n = dias(hoy, D.vence);
    cd.querySelector('[data-countd-txt]').textContent =
      n === 0 ? 'hoy es el último día' : (n === 1 ? 'queda 1 día' : 'quedan ' + n + ' días');
    cd.hidden = false;
  }

  // Filtros del temario
  var botones = document.querySelectorAll('.filt button');
  var aviso = document.querySelector('[data-filt-msg]');
  Array.prototype.forEach.call(botones, function (b) {
    b.addEventListener('click', function () {
      Array.prototype.forEach.call(botones, function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      var f = b.getAttribute('data-f'), vis = 0;
      Array.prototype.forEach.call(tarjetas, function (c) {
        var ok = f === 'todas' || c.getAttribute('data-eje') === f;
        c.hidden = !ok; if (ok) vis++;
      });
      if (aviso) aviso.textContent = vis + (vis === 1 ? ' sesión' : ' sesiones') + ' de ' + b.textContent;
    });
  });
})();
