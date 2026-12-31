/* CUMPLIFIX, S.C. — menús desplegables: cerrar al salir y abrir el servicio al que apunta una liga */
(function () {
  var nav = document.querySelector(".nav");
  if (!nav) return;
  var grupos = [].slice.call(nav.querySelectorAll(".nav-g"));
  var cerrar = function (menos) { grupos.forEach(function (g) { if (g !== menos) g.open = false; }); };
  // Navegadores sin <details name>: uno abierto a la vez
  grupos.forEach(function (g) { g.addEventListener("toggle", function () { if (g.open) cerrar(g); }); });
  document.addEventListener("click", function (ev) {
    var a = ev.target.closest && ev.target.closest("a[href]");
    if (a && nav.contains(a)) cerrar();
    else if (!(ev.target.closest && ev.target.closest(".nav-g"))) cerrar();
    if (a) abrirServicio(a.hash);
  }, true);
  document.addEventListener("keydown", function (ev) {
    if (ev.key !== "Escape") return;
    var g = grupos.filter(function (x) { return x.open; })[0];
    if (g) { ev.stopImmediatePropagation(); g.open = false; g.querySelector("summary").focus(); }
  }, true);
  nav.addEventListener("focusout", function (ev) {
    if (ev.relatedTarget && !nav.contains(ev.relatedTarget)) cerrar();
  });

  // /#svc-…: el servicio puede estar dentro de un grupo plegado
  function abrirServicio(hash) {
    if (!/^#svc-[\w-]+$/.test(hash || "")) return null;
    var el = document.getElementById(hash.slice(1)), d = el && el.closest("details");
    if (d) d.open = true;
    return el;
  }
  abrirServicio(location.hash);
  // Al llegar desde otra página a una sección de la portada, la animación del inicio cambia el alto después
  // de cargar: se vuelve a colocar la sección hasta que queda quieta (o la persona se mueve sola)
  var destino = nav.hasAttribute("data-nav") && location.hash.length > 1 && document.getElementById(location.hash.slice(1));
  if (destino) {
    var seguir = true, quietas = 0, parar = function () { seguir = false; };
    ["wheel", "touchstart", "keydown", "pointerdown"].forEach(function (n) { addEventListener(n, parar, { once: true, passive: true }); });
    var margen = nav.offsetHeight + 16, vueltas = 0;
    var colocar = function () {
      if (!seguir || ++vueltas > 14) return;
      var y = destino.getBoundingClientRect().top;
      if (Math.abs(y - margen) > 24) { quietas = 0; scrollTo({ top: scrollY + y - margen, behavior: "instant" }); }
      else if (++quietas > 3) return;
      setTimeout(colocar, 200);
    };
    addEventListener("load", function () { setTimeout(colocar, 100); });
  }
})();
