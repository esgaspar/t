import { Component, booleanAttribute, input } from '@angular/core';

/**
 * Faixa branca do topo. O conteúdo vem de quem usa.
 *   <app-cabecalho fixo> ... </app-cabecalho>   (fixo = continua visível ao rolar)
 */
@Component({
  selector: 'app-cabecalho',
  templateUrl: './cabecalho.html',
  styleUrl: './cabecalho.css',
  host: {
    '[class.fixo]': 'fixo()',
  },
})
export class Cabecalho {
  readonly fixo = input(false, { transform: booleanAttribute });
}
