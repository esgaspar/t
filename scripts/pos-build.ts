/*
 * Roda depois do "ng build" (npm run build). Com o Node 24, roda TypeScript direto.
 *
 * Gera dentro de dist/territorios/browser/:
 *   <id>/index.html        página do QR code: vai direto ao Google Maps (sem carregar o Angular)
 *   <id>/mapa/index.html   cópia do app, para /t/<id>/mapa abrir direto (status 200)
 *   <id>/mapa.html         endereço antigo: leva para /t/<id>/mapa
 *   404.html               cópia do app (endereços desconhecidos)
 * e avisa se faltar PDF ou imagem de algum território.
 */
import { copyFileSync, existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { type ConfigSite, prepararTerritorio } from '../src/app/dados/regras.ts';

const SAIDA = 'dist/territorios/browser';

const indexHtml = readFileSync(join(SAIDA, 'index.html'), 'utf8');
const base = /<base href="([^"]*)"/.exec(indexHtml)?.[1] ?? '/';
const config: ConfigSite = JSON.parse(readFileSync(join(SAIDA, 'territorios.json'), 'utf8'));

function escapar(texto: string): string {
  return texto.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c] ?? c);
}

function paginaDeRedirecionamento(titulo: string, destino: string, texto: string): string {
  const t = escapar(titulo);
  const d = escapar(destino);
  return `<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="noindex">
  <title>${t}</title>
  <meta name="destino" content="${d}">
  <meta http-equiv="refresh" content="0; url=${d}">
  <link rel="canonical" href="${d}">
  <script src="${base}redirecionar.js"></script>
</head>
<body>
  <p>${escapar(texto)} <a href="${d}">Toque aqui se não abrir sozinho</a>.</p>
</body>
</html>
`;
}

function escrever(caminho: string, conteudo: string): void {
  mkdirSync(join(caminho, '..'), { recursive: true });
  writeFileSync(caminho, conteudo, 'utf8');
}

let faltando = 0;

for (const item of config.territorios) {
  const t = prepararTerritorio(item);
  const pasta = join(SAIDA, t.id);

  escrever(join(pasta, 'index.html'),
    paginaDeRedirecionamento(t.titulo, t.urlMaps, `Abrindo o mapa do território ${t.titulo}…`));

  mkdirSync(join(pasta, 'mapa'), { recursive: true });
  copyFileSync(join(SAIDA, 'index.html'), join(pasta, 'mapa', 'index.html'));

  escrever(join(pasta, 'mapa.html'),
    paginaDeRedirecionamento(t.titulo, `${base}${t.id}/mapa`, 'Abrindo a página do território…'));

  for (const arquivo of [t.pdf, t.imagem]) {
    if (!existsSync(join(SAIDA, arquivo))) {
      console.warn(`aviso: território ${t.id}: arquivo não encontrado: public/${arquivo}`);
      faltando++;
    }
  }
}

copyFileSync(join(SAIDA, 'index.html'), join(SAIDA, '404.html'));

console.log(`${config.territorios.length} territórios: páginas dos QR codes geradas (base ${base}).`);
if (faltando) console.warn(`${faltando} arquivo(s) faltando.`);
