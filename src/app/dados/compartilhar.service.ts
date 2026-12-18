import { Injectable, signal } from '@angular/core';
import { Territorio, legendaDoTerritorio } from './regras';

export type TipoDeArquivo = 'imagem' | 'pdf';
export type EstadoDoArquivo = 'preparando' | 'pronto' | 'erro';

/**
 * Compartilhar o cartão de um território (imagem ou PDF).
 *
 * No celular usa a janela de compartilhamento do sistema com o arquivo anexado
 * (no Android: escolher WhatsApp e a conversa). A imagem vai com legenda: número, nome e link.
 * Onde não dá para compartilhar arquivo (computador), abre o WhatsApp com o texto e o link do arquivo.
 *
 * Os arquivos são baixados assim que o menu abre: o navegador só permite abrir o
 * compartilhamento logo após o toque, então a opção só fica disponível quando o arquivo já está pronto.
 */
@Injectable({ providedIn: 'root' })
export class CompartilharService {
  /** Território com o menu aberto (null = fechado). */
  readonly territorio = signal<Territorio | null>(null);
  readonly estado = signal<Record<TipoDeArquivo, EstadoDoArquivo>>({ imagem: 'preparando', pdf: 'preparando' });

  private readonly arquivos = new Map<string, Blob>();

  constructor() {
    // "Voltar" do celular fecha o menu.
    window.addEventListener('popstate', () => this.territorio.set(null));
  }

  abrir(t: Territorio): void {
    this.territorio.set(t);
    history.pushState({ ...history.state, compartilhar: true }, '');
    this.preparar(t, 'imagem');
    this.preparar(t, 'pdf');
  }

  fechar(): void {
    if (history.state?.compartilhar) history.back(); // o popstate fecha
    else this.territorio.set(null);
  }

  async enviar(tipo: TipoDeArquivo): Promise<void> {
    const t = this.territorio();
    if (!t) return;

    const caminho = this.caminho(t, tipo);
    const legenda = tipo === 'imagem' ? legendaDoTerritorio(t, document.baseURI) : undefined;
    const blob = this.arquivos.get(caminho);

    if (blob) {
      const arquivo = new File([blob], `${t.nomeDoArquivo}.${tipo === 'imagem' ? 'png' : 'pdf'}`, {
        type: tipo === 'imagem' ? 'image/png' : 'application/pdf',
      });
      const dados: ShareData = legenda ? { files: [arquivo], text: legenda } : { files: [arquivo] };

      if (navigator.canShare?.(dados)) {
        try {
          await navigator.share(dados);
          this.fechar();
          return;
        } catch (erro) {
          if ((erro as DOMException).name === 'AbortError') return; // a pessoa desistiu na janela do sistema
          // outros erros: segue para o WhatsApp com link
        }
      }
    }

    // Sem compartilhamento de arquivos (computador) ou arquivo indisponível: WhatsApp com texto e link do arquivo.
    const link = new URL(caminho, document.baseURI).href;
    const texto = `${legendaDoTerritorio(t, document.baseURI)}\n${link}`;
    window.open('https://wa.me/?text=' + encodeURIComponent(texto), '_blank', 'noopener');
    this.fechar();
  }

  private caminho(t: Territorio, tipo: TipoDeArquivo): string {
    return tipo === 'imagem' ? t.imagem : t.pdf;
  }

  private preparar(t: Territorio, tipo: TipoDeArquivo): void {
    const caminho = this.caminho(t, tipo);
    const marcar = (e: EstadoDoArquivo) => this.estado.update((atual) => ({ ...atual, [tipo]: e }));

    if (this.arquivos.has(caminho)) {
      marcar('pronto');
      return;
    }
    marcar('preparando');
    fetch(caminho)
      .then((resposta) => {
        if (!resposta.ok) throw new Error(`HTTP ${resposta.status}`);
        return resposta.blob();
      })
      .then((blob) => {
        this.arquivos.set(caminho, blob);
        if (this.territorio()?.id === t.id) marcar('pronto');
      })
      .catch(() => {
        if (this.territorio()?.id === t.id) marcar('erro'); // ainda dá para enviar o link
      });
  }
}
