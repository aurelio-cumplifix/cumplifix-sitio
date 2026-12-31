/* CUMPLIFIX, S.C. — «¿Cuál no coincide?». Sin JavaScript se ven los tres casos ya resueltos. */
(function () {
  "use strict";
  var ev = document.querySelector("[data-ev]");
  if (!ev) return;
  var casos = Array.prototype.slice.call(ev.querySelectorAll(".ev-caso")), actual = 0;
  ev.classList.add("ev-vivo");
  var barra = document.createElement("div");
  barra.className = "ev-barra";
  barra.innerHTML = '<button type="button" class="btn" hidden>Siguiente ejemplo</button><p aria-live="polite"></p>';
  ev.insertBefore(barra, ev.querySelector(".sp-note"));
  var sig = barra.querySelector("button"), aviso = barra.querySelector("p");

  casos.forEach(function (caso, n) {
    caso.querySelector("h3").tabIndex = -1;
    caso.querySelectorAll(".ev-docs > li").forEach(function (li) {
      var b = document.createElement("button");
      b.type = "button";
      while (li.firstChild) b.appendChild(li.firstChild);
      li.appendChild(b);
      b.addEventListener("click", function () { elegir(caso, li); });
    });
    caso.hidden = n > 0;
    caso.querySelector(".ev-resp").hidden = true;
  });
  cuenta();

  function cuenta() { aviso.textContent = "Ejemplo " + (actual + 1) + " de " + casos.length; }

  function elegir(caso, li) {
    if (!li.hasAttribute("data-mal")) {
      li.classList.add("es-no");
      li.querySelector("button").disabled = true;
      aviso.textContent = "Ese sí coincide con los demás. Busca otra vez.";
      return;
    }
    caso.querySelectorAll(".ev-docs button").forEach(function (b) { b.disabled = true; });
    li.classList.add("es-esta");
    caso.querySelector(".ev-resp").hidden = false;
    sig.hidden = false;
    sig.textContent = actual < casos.length - 1 ? "Siguiente ejemplo" : "Volver a empezar";
    aviso.textContent = actual < casos.length - 1 ? "Esa es la que no coincide." : "En un producto real hay decenas de datos por cruzar.";
  }

  sig.addEventListener("click", function () {
    casos[actual].hidden = true;
    actual = (actual + 1) % casos.length;
    var c = casos[actual];
    c.hidden = false;
    c.querySelector(".ev-resp").hidden = true;
    c.querySelectorAll(".ev-docs > li").forEach(function (li) { li.classList.remove("es-no", "es-esta"); li.querySelector("button").disabled = false; });
    sig.hidden = true;
    cuenta();
    c.querySelector("h3").focus({ preventScroll: true });
  });
})();
