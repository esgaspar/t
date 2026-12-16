import { Component, inject, input } from '@angular/core';
import { RouterLink } from '@angular/router';
import { Territorio } from '../../dados/regras';
import { ZoomService } from '../../dados/zoom.service';
import { Botao } from '../botao/botao';
import { Icone } from '../icone/icone';

/**
 * Uma linha da lista: miniatura (amplia o mapa), nome (abre a página) e botões.
 * Tocar no resto da linha também abre a página do território.
 *   <li app-item-territorio [territorio]="t"></li>
 */
@Component({
  selector: 'li[app-item-territorio]',
  imports: [RouterLink, Botao, Icone],
  templateUrl: './item-territorio.html',
  styleUrl: './item-territorio.css',
})
export class ItemTerritorio {
  readonly territorio = input.required<Territorio>();

  private readonly zoom = inject(ZoomService);

  ampliar(evento: Event): void {
    evento.preventDefault();
    const t = this.territorio();
    this.zoom.abrir(t.imagem, t.titulo);
  }
}
