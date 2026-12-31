/* CUMPLIFIX, S.C. — consulta de una fecha. Las fechas inhábiles se leen del calendario de la página: una sola fuente. */
(function () {
  "use strict";
  var f = document.querySelector("[data-di]");
  if (!f) return;
  var campo = f.querySelector("input"), out = f.querySelector("[data-out]"), inh = {};
  document.querySelectorAll(".di-mes .inh").forEach(function (td) { inh[td.dataset.f] = td.title; });
  function dia(s) { return new Date(s + "T12:00:00Z"); }
  function iso(d) { return d.toISOString().slice(0, 10); }
  function finde(d) { return d.getUTCDay() % 6 === 0; }
  function largo(d) { return d.toLocaleDateString("es-MX", { weekday: "long", day: "numeric", month: "long", timeZone: "UTC" }).replace(",", ""); }
  function ver() {
    var s = campo.value;
    if (!/^2027-\d\d-\d\d$/.test(s)) { out.textContent = "Elige una fecha de 2027."; return; }
    var d = dia(s), malo = inh[s] || (finde(d) ? "Fin de semana" : ""), n = dia(s), t = largo(d);
    out.textContent = "";
    var b = document.createElement("b"), r = document.createElement("span");
    b.textContent = t.charAt(0).toUpperCase() + t.slice(1) + (malo ? ": inhábil" : ": hábil");
    if (!malo) r.textContent = "La CONDUSEF trabaja y los plazos corren.";
    else {
      do { n.setUTCDate(n.getUTCDate() + 1); } while (finde(n) || inh[iso(n)]);
      r.textContent = malo + ". " + (n.getUTCFullYear() > 2027 ? "El siguiente hábil ya es de 2028, y ese calendario aún no se publica." : "El siguiente día hábil es el " + largo(n) + ".");
    }
    out.append(b, r);
  }
  campo.addEventListener("change", ver);
  f.addEventListener("submit", function (e) { e.preventDefault(); ver(); });
  f.hidden = false;
  ver();
})();
