import { Component, effect, inject } from '@angular/core';
import { CompartilharService } from '../../dados/compartilhar.service';
import { Icone } from '../icone/icone';

/**
 * Menu que sobe do rodapé para escolher o que compartilhar (imagem ou PDF).
 * Fica no app.html (um só para o site todo); abre por CompartilharService.abrir(territorio).
 * Fecha pelo fundo, por Cancelar, pelo "voltar" do celular ou Esc.
 */
@Component({
  selector: 'app-menu-compartilhar',
  imports: [Icone],
  templateUrl: './menu-compartilhar.html',
  styleUrl: './menu-compartilhar.css',
  host: {
    '(document:keydown.escape)': 'servico.territorio() && servico.fechar()',
  },
})
export class MenuCompartilhar {
  protected readonly servico = inject(CompartilharService);

  constructor() {
    // Trava a rolagem da página enquanto o menu está aberto.
    effect(() => {
      document.body.style.overflow = this.servico.territorio() ? 'hidden' : '';
    });
  }
}
