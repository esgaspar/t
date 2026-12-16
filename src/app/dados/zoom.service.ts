import { Injectable, signal } from '@angular/core';

export interface MapaAmpliado {
  imagem: string;
  titulo: string;
}

/**
 * Mapa ampliado por cima da página.
 * Abrir cria uma entrada no histórico, para o "voltar" do celular fechar o mapa
 * em vez de sair da página.
 */
@Injectable({ providedIn: 'root' })
export class ZoomService {
  readonly aberto = signal<MapaAmpliado | null>(null);

  constructor() {
    window.addEventListener('popstate', () => this.aberto.set(null));
  }

  abrir(imagem: string, titulo: string): void {
    this.aberto.set({ imagem, titulo });
    history.pushState({ ...history.state, zoom: true }, '');
  }

  fechar(): void {
    if (history.state?.zoom) history.back(); // o popstate fecha
    else this.aberto.set(null);
  }
}
