import { Component, computed, effect, inject, input } from '@angular/core';
import { Title } from '@angular/platform-browser';
import { RouterLink } from '@angular/router';
import { Botao } from '../../componentes/botao/botao';
import { Cabecalho } from '../../componentes/cabecalho/cabecalho';
import { Icone } from '../../componentes/icone/icone';
import { Mensagem } from '../../componentes/mensagem/mensagem';
import { PreviaMapa } from '../../componentes/previa-mapa/previa-mapa';
import { CompartilharService } from '../../dados/compartilhar.service';
import { ConfigService } from '../../dados/config.service';

/** Página de um território: /t/<id>/mapa */
@Component({
  selector: 'app-territorio-page',
  imports: [RouterLink, Botao, Cabecalho, Icone, Mensagem, PreviaMapa],
  templateUrl: './territorio.html',
  styleUrl: './territorio.css',
})
export class TerritorioPage {
  /** Vem da rota (:id). */
  readonly id = input.required<string>();

  protected readonly config = inject(ConfigService);
  protected readonly compartilhar = inject(CompartilharService);
  protected readonly territorio = computed(() => this.config.territorio(this.id()));

  constructor() {
    const titulo = inject(Title);
    effect(() => titulo.setTitle(this.territorio()?.titulo ?? this.config.titulo()));
  }
}
