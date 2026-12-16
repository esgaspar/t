import { Component, inject, input } from '@angular/core';
import { Territorio } from '../../dados/regras';
import { ZoomService } from '../../dados/zoom.service';
import { Icone } from '../icone/icone';

/**
 * Imagem do cartão em tamanho da página; tocar amplia.
 *   <app-previa-mapa [territorio]="t" />
 */
@Component({
  selector: 'app-previa-mapa',
  imports: [Icone],
  templateUrl: './previa-mapa.html',
  styleUrl: './previa-mapa.css',
})
export class PreviaMapa {
  readonly territorio = input.required<Territorio>();

  private readonly zoom = inject(ZoomService);

  ampliar(evento: Event): void {
    evento.preventDefault();
    const t = this.territorio();
    this.zoom.abrir(t.imagem, t.titulo);
  }
}
