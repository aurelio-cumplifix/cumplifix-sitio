/* CUMPLIFIX, S.C. — «¿Cuánto tiempo tienes?». Sin JavaScript se ven las cuatro situaciones ya resueltas. */
(function () {
  "use strict";
  var pl = document.querySelector("[data-pl]");
  if (!pl) return;
  var casos = Array.prototype.slice.call(pl.querySelectorAll(".pl-caso")), actual = 0;
  pl.classList.add("pl-vivo");
  var barra = document.createElement("div");
  barra.className = "pl-barra";
  barra.innerHTML = '<button type="button" class="btn" hidden></button><p aria-live="polite"></p>';
  pl.insertBefore(barra, pl.querySelector(".sp-note"));
  var sig = barra.querySelector("button"), aviso = barra.querySelector("p");

  casos.forEach(function (caso, n) {
    caso.querySelector("h3").tabIndex = -1;
    caso.querySelectorAll(".pl-plazos > li").forEach(function (li) {
      var b = document.createElement("button");
      b.type = "button";
      b.textContent = li.textContent;
      li.textContent = "";
      li.appendChild(b);
      b.addEventListener("click", function () { elegir(caso, li); });
    });
    caso.hidden = n > 0;
    caso.querySelector(".pl-resp").hidden = true;
  });
  cuenta();

  function cuenta() { aviso.textContent = "Situación " + (actual + 1) + " de " + casos.length; }

  function elegir(caso, li) {
    if (!li.hasAttribute("data-bien")) {
      li.classList.add("es-no");
      li.querySelector("button").disabled = true;
      aviso.textContent = "Ese no es. Prueba con otro.";
      return;
    }
    var ultima = actual === casos.length - 1;
    caso.querySelectorAll(".pl-plazos button").forEach(function (b) { b.disabled = true; });
    li.classList.add("es-esta");
    caso.querySelector(".pl-resp").hidden = false;
    sig.hidden = false;
    sig.textContent = ultima ? "Volver a empezar" : "Siguiente situación";
    aviso.textContent = ultima ? "Eran cuatro. En un año normal corren varios a la vez." : "Correcto.";
  }

  sig.addEventListener("click", function () {
    casos[actual].hidden = true;
    actual = (actual + 1) % casos.length;
    var c = casos[actual];
    c.hidden = false;
    c.querySelector(".pl-resp").hidden = true;
    c.querySelectorAll(".pl-plazos > li").forEach(function (li) { li.classList.remove("es-no", "es-esta"); li.querySelector("button").disabled = false; });
    sig.hidden = true;
    cuenta();
    c.querySelector("h3").focus({ preventScroll: true });
  });
})();
