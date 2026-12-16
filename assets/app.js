/* =============================================================
   Territórios – script único de todas as páginas.
   Cada parte só age se a página tiver os elementos dela.
   ============================================================= */
(function () {
  "use strict";

  /* ---------- Redirecionamento (páginas dos QR codes) ---------- */
  var destino = document.body.dataset.destino;
  if (destino) {
    location.replace(destino); // não deixa a página de passagem no histórico
    return;
  }

  /* ---------- Busca na lista ---------- */
  var busca = document.getElementById("busca");
  var lista = document.getElementById("lista");
  var vazio = document.getElementById("vazio");

  function normalizar(texto) {
    return texto.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().trim();
  }

  if (busca && lista) {
    var itens = Array.prototype.slice.call(lista.querySelectorAll(".item"));

    busca.addEventListener("input", function () {
      var termo = normalizar(busca.value);
      var soNumero = /^\d+$/.test(termo);
      var achados = 0;

      itens.forEach(function (item) {
        var ok = !termo ||
          (soNumero ? item.dataset.num.indexOf(termo) === 0
                    : item.dataset.busca.indexOf(termo) >= 0);
        item.hidden = !ok;
        if (ok) achados++;
      });

      lista.style.display = achados ? "" : "none";
      if (vazio) vazio.style.display = achados ? "none" : "block";
    });
  }

  /* ---------- Mapa ampliado ----------
     Abre ao tocar em um link com a classe "zoom".
     Fecha pelo X, pelo "voltar" do celular ou Esc. Tocar na imagem não fecha,
     para não atrapalhar o zoom com os dedos. */
  var tela = document.getElementById("zoom");
  if (!tela) return;

  var imagem = tela.querySelector("img");
  var titulo = tela.querySelector(".zoom-titulo");

  function esconder() {
    tela.classList.remove("aberto");
    imagem.removeAttribute("src");
    document.body.style.overflow = "";
  }

  function fechar() {
    if (location.hash === "#mapa") history.back(); // o popstate chama esconder()
    else esconder();
  }

  document.querySelectorAll("a.zoom").forEach(function (link) {
    link.addEventListener("click", function (e) {
      e.preventDefault();
      imagem.src = link.getAttribute("href");
      imagem.alt = titulo.textContent = link.dataset.nome || "";
      tela.classList.add("aberto");
      tela.scrollTop = 0;
      document.body.style.overflow = "hidden";
      history.pushState(null, "", "#mapa");
    });
  });

  tela.querySelector(".zoom-fechar").addEventListener("click", fechar);
  window.addEventListener("popstate", esconder);
  window.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && tela.classList.contains("aberto")) fechar();
  });
})();
