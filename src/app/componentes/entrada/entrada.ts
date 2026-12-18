import { Component, inject, input, signal } from '@angular/core';
import { AcessoService } from '../../dados/acesso.service';
import { Botao } from '../botao/botao';

/**
 * Tela de senha da lista.
 *   <app-entrada [titulo]="config.titulo()" />
 */
@Component({
  selector: 'app-entrada',
  imports: [Botao],
  templateUrl: './entrada.html',
  styleUrl: './entrada.css',
})
export class Entrada {
  private readonly acesso = inject(AcessoService);

  readonly titulo = input('Territórios');

  protected readonly errou = signal(false);
  protected readonly verificando = signal(false);

  protected async enviar(evento: SubmitEvent): Promise<void> {
    evento.preventDefault();
    const form = evento.target as HTMLFormElement;
    const campo = form.elements.namedItem('senha') as HTMLInputElement;
    if (!campo.value.trim()) {
      campo.focus();
      return;
    }

    this.verificando.set(true);
    const certo = await this.acesso.entrar(campo.value);
    this.verificando.set(false);

    if (!certo) {
      this.errou.set(true);
      campo.select();
    }
  }
}
