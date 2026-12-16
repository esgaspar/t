import { Component, effect, inject } from '@angular/core';
import { Title } from '@angular/platform-browser';
import { Botao } from '../../componentes/botao/botao';
import { Cabecalho } from '../../componentes/cabecalho/cabecalho';
import { CampoBusca } from '../../componentes/campo-busca/campo-busca';
import { ItemTerritorio } from '../../componentes/item-territorio/item-territorio';
import { Mensagem } from '../../componentes/mensagem/mensagem';
import { ConfigService } from '../../dados/config.service';

/** Página inicial: mapa geral, busca e lista de todos os territórios. */
@Component({
  selector: 'app-lista-page',
  imports: [Botao, Cabecalho, CampoBusca, ItemTerritorio, Mensagem],
  templateUrl: './lista.html',
  styleUrl: './lista.css',
})
export class ListaPage {
  protected readonly config = inject(ConfigService);

  constructor() {
    const titulo = inject(Title);
    effect(() => titulo.setTitle(this.config.titulo()));
  }
}
