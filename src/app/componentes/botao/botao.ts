import { Component, booleanAttribute, input } from '@angular/core';
import { Icone } from '../icone/icone';

export type VarianteBotao = 'suave' | 'maps' | 'contorno' | 'primario';
export type FormatoBotao = 'linha' | 'bloco';

/**
 * Botão/link com ícone. Usado em todos os botões do site.
 *
 *   <a app-botao icone="pin" variante="maps" [href]="...">Maps</a>
 *   <a app-botao icone="baixar-pdf" formato="bloco" [href]="...">Baixar PDF</a>
 *   <a app-botao icone="baixar-pdf" soIcone aria-label="Baixar PDF" [href]="..."></a>
 */
@Component({
  selector: 'a[app-botao], button[app-botao]',
  imports: [Icone],
  templateUrl: './botao.html',
  styleUrl: './botao.css',
  host: {
    '[attr.data-variante]': 'variante()',
    '[attr.data-formato]': 'formato()',
    '[class.so-icone]': 'soIcone()',
  },
})
export class Botao {
  readonly icone = input<string>();
  readonly variante = input<VarianteBotao>('suave');
  /** linha: ícone ao lado do texto (pequeno). bloco: ícone em cima do texto (grande). */
  readonly formato = input<FormatoBotao>('linha');
  readonly soIcone = input(false, { transform: booleanAttribute });
}
