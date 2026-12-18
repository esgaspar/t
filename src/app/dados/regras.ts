/*
 * Regras dos territórios, sem Angular.
 * Usadas pelo app e também pelo script de build (scripts/pos-build.ts),
 * por isso só usam TypeScript "apagável" (sem enum, sem namespace).
 */

/** Formato do arquivo public/territorios.json. */
export interface ConfigSite {
  titulo: string;
  /**
   * Opcional: senha da lista, guardada como código (hash). Gere com: npm run senha -- <senha>
   * Sem este campo a lista fica aberta. Os links /t/<id>/ e as páginas dos territórios nunca pedem senha.
   */
  senha?: string;
  mapaGeral?: MapaGeralConfig;
  territorios: TerritorioConfig[];
}

export interface MapaGeralConfig {
  /** Link do Google My Maps com todos os territórios. */
  maps: string;
  /** PDF com todos os cartões (caminho dentro de public/). */
  pdf?: string;
  /** Nome sugerido ao baixar o PDF (sem extensão). */
  nomeDoArquivo?: string;
}

export interface TerritorioConfig {
  /** Usado no endereço do QR code: /t/<id>/. Ex.: "4" ou "isolado". Não mude depois de impresso. */
  id: string;
  nome: string;
  /** Link do Google My Maps, em qualquer formato que tenha "mid=". */
  maps: string;
  /** Opcional: caminho do PDF, se não for mapas/<id>/mapa.pdf. */
  pdf?: string;
  /** Opcional: caminho da imagem, se não for mapas/<id>/mapa.png. */
  imagem?: string;
}

/** Território pronto para exibir. */
export interface Territorio {
  id: string;
  nome: string;
  /** Número para exibir ("" quando o id não é número, como "isolado"). */
  numero: string;
  /** "4 - São Lucas 2" ou "Isolado". */
  titulo: string;
  urlMaps: string;
  pdf: string;
  imagem: string;
  miniatura: string;
  /** Nome sugerido ao baixar (sem extensão): Territorio_04_Sao_Lucas_2. */
  nomeDoArquivo: string;
  /** Texto usado na busca: sem acento e em minúsculas. */
  textoBusca: string;
}

export interface MapaGeral {
  urlMaps: string;
  pdf: string;
  nomeDoArquivo: string;
}

export function semAcento(texto: string): string {
  return texto.normalize('NFD').replace(/[̀-ͯ]/g, '');
}

/** Converte qualquer link do My Maps (edit, viewer, compartilhar) no link de visualização. */
export function urlDoMaps(link: string): string {
  const mid = /[?&]mid=([\w-]+)/.exec(link)?.[1];
  return mid ? `https://www.google.com/maps/d/viewer?mid=${mid}` : link;
}

/** Pasta padrão dos arquivos do território, dentro de public/. */
export function pastaDoTerritorio(id: string): string {
  return `mapas/${id}/`;
}

export function prepararTerritorio(config: TerritorioConfig): Territorio {
  const numero = /^\d+$/.test(config.id) ? config.id : '';
  const pasta = pastaDoTerritorio(config.id);
  const nomeLimpo = semAcento(config.nome).replace(/[^A-Za-z0-9]+/g, '_').replace(/^_|_$/g, '');

  return {
    id: config.id,
    nome: config.nome,
    numero,
    titulo: numero ? `${numero} - ${config.nome}` : config.nome,
    urlMaps: urlDoMaps(config.maps),
    pdf: config.pdf ?? pasta + 'mapa.pdf',
    imagem: config.imagem ?? pasta + 'mapa.png',
    miniatura: pasta + 'mini.jpg',
    nomeDoArquivo: numero ? `Territorio_${numero.padStart(2, '0')}_${nomeLimpo}` : `Territorio_${nomeLimpo}`,
    textoBusca: semAcento(`${config.id} ${config.nome}`).toLowerCase(),
  };
}

export function prepararMapaGeral(config: MapaGeralConfig): MapaGeral {
  return {
    urlMaps: urlDoMaps(config.maps),
    pdf: config.pdf ?? '',
    nomeDoArquivo: config.nomeDoArquivo ?? 'Territorios',
  };
}

/** Endereço curto do território (o mesmo do QR code): https://.../t/4/ */
export function linkCurto(t: Territorio, base: string): string {
  return new URL(`${t.id}/`, base).href;
}

/** "Território 4 - São Lucas 2" ou "Território Isolado". */
export function nomeCompleto(t: Territorio): string {
  return t.numero ? `Território ${t.numero} - ${t.nome}` : `Território ${t.nome}`;
}

/** Legenda enviada junto com a imagem ou o PDF: número, nome e link. */
export function legendaDoTerritorio(t: Territorio, base: string): string {
  return `${nomeCompleto(t)}\n${linkCurto(t, base)}`;
}

/** Busca por número (começo do número) ou por nome (sem acento). */
export function filtrarTerritorios(lista: Territorio[], termo: string): Territorio[] {
  const busca = semAcento(termo).toLowerCase().trim();
  if (!busca) return lista;
  if (/^\d+$/.test(busca)) return lista.filter((t) => t.numero.startsWith(busca));
  return lista.filter((t) => t.textoBusca.includes(busca));
}

/** Código (SHA-256) da senha, como fica em "senha" no territorios.json. */
export async function codigoDaSenha(senha: string): Promise<string> {
  const bytes = new TextEncoder().encode(`territorios:${senha.trim()}`);
  const hash = await crypto.subtle.digest('SHA-256', bytes);
  return [...new Uint8Array(hash)].map((b) => b.toString(16).padStart(2, '0')).join('');
}
