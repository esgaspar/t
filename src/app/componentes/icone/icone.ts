import { Component, input } from '@angular/core';

/**
 * Ícone de public/icones.svg.
 * Uso: <app-icone nome="pin" />  ou  <app-icone nome="seta" [tamanho]="18" />
 */
@Component({
  selector: 'app-icone',
  templateUrl: './icone.html',
  styleUrl: './icone.css',
  host: {
    'aria-hidden': 'true',
    '[style.--tamanho]': 'tamanho() + "px"',
  },
})
export class Icone {
  /** Id do símbolo em public/icones.svg (pin, documento, baixar-pdf, baixar-imagem, busca…). */
  readonly nome = input.required<string>();
  readonly tamanho = input(20);
}
