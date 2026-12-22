/* CUMPLIFIX, S.C. — arranque: tema guardado y red de seguridad de las animaciones */
(function () {
  var d = document.documentElement;
  d.classList.add('js');
  try { var t = localStorage.getItem('cfx-tema'); if (t === 'light' || t === 'dark') d.dataset.theme = t; } catch (e) {}
  setTimeout(function () { d.classList.add('js-ready'); }, 2500);
  // Fecha en la Ciudad de México (UTC-6): mensaje de temporada y año del pie de página
  var hoy = new Date(Date.now() - 6 * 3600000).toISOString().slice(0, 10);
  if (hoy >= '2026-12-22' && hoy <= '2026-12-31') d.dataset.temporada = 'cierre';
  else if (hoy >= '2027-01-01' && hoy <= '2027-01-06') d.dataset.temporada = 'inicio';
  document.addEventListener('DOMContentLoaded', function () {
    var p = document.querySelector('.foot-legal'), n = p && p.firstChild, a = hoy.slice(0, 4);
    if (n && n.nodeType === 3 && a > '2026') n.nodeValue = n.nodeValue.replace(/© \d{4}/, '© ' + a);
  });
})();
