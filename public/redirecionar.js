/*
 * Usado pelas páginas dos QR codes (/t/<id>/), geradas por scripts/pos-build.ts.
 * Vai direto ao Maps sem deixar a página de passagem no histórico.
 * (Se o JavaScript falhar, o <meta http-equiv="refresh"> faz o mesmo.)
 */
(function () {
  var destino = document.querySelector('meta[name="destino"]');
  if (destino) location.replace(destino.content);
})();
