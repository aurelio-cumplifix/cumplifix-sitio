/* Efemérides del Cumplimiento: copiar la liga y el menú de compartir del teléfono */
(function () {
  "use strict";

  // «Compartir» solo aparece donde el navegador tiene menú propio (celulares)
  if (navigator.share) {
    document.querySelectorAll("[data-compartir]").forEach(function (b) { b.hidden = false; });
  }

  function avisar(boton, texto) {
    var etiqueta = boton.querySelector("span");
    if (!etiqueta) return;
    var antes = etiqueta.textContent;
    etiqueta.textContent = texto;
    boton.classList.add("is-hecho");
    setTimeout(function () { etiqueta.textContent = antes; boton.classList.remove("is-hecho"); }, 1800);
  }

  document.addEventListener("click", function (ev) {
    var copiar = ev.target.closest("[data-copiar]");
    if (copiar) {
      var url = copiar.getAttribute("data-copiar");
      if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(url).then(function () { avisar(copiar, "¡Copiada!"); },
          function () { window.prompt("Copia la liga:", url); });
      } else {
        window.prompt("Copia la liga:", url);
      }
      return;
    }
    var compartir = ev.target.closest("[data-compartir]");
    if (compartir && navigator.share) {
      navigator.share({ title: compartir.getAttribute("data-titulo") || document.title, url: compartir.getAttribute("data-compartir") })
        .catch(function () { /* la persona cerró el menú */ });
    }
  });
})();
