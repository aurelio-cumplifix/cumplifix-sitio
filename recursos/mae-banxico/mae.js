/* CUMPLIFIX, S.C. — días naturales que faltan para el 13 de abril de 2027. Sin guion, la fecha ya está escrita. */
(function () {
  "use strict";
  var s = document.querySelector("[data-faltan]");
  if (!s) return;
  var h = new Date(), n = Math.round((Date.UTC(2027, 3, 13) - Date.UTC(h.getFullYear(), h.getMonth(), h.getDate())) / 864e5);
  if (n > 1) s.textContent = ". Quedan " + n + " días naturales";
  else if (n === 1) s.textContent = ". Queda un día";
  else if (n === 0) s.textContent = ". Es hoy";
  else s.textContent = ". Ese plazo ya venció: si no presentaste, búscanos y revisamos tu caso";
})();
