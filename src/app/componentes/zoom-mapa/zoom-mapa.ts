import { Component, effect, inject } from '@angular/core';
import { ZoomService } from '../../dados/zoom.service';
import { Icone } from '../icone/icone';

/**
 * Mapa ampliado por cima de tudo (fica no app.html, vale para todas as páginas).
 * Fecha pelo X, pelo "voltar" do celular ou Esc. Tocar na imagem não fecha,
 * para não atrapalhar o zoom com os dedos.
 */
@Component({
  selector: 'app-zoom-mapa',
  imports: [Icone],
  templateUrl: './zoom-mapa.html',
  styleUrl: './zoom-mapa.css',
  host: {
    '(document:keydown.escape)': 'zoom.aberto() && zoom.fechar()',
  },
})
export class ZoomMapa {
  protected readonly zoom = inject(ZoomService);

  constructor() {
    // Trava a rolagem da página enquanto o mapa está aberto.
    effect(() => {
      document.body.style.overflow = this.zoom.aberto() ? 'hidden' : '';
    });
  }
}
