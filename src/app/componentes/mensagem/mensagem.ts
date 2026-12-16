import { Component } from '@angular/core';

/**
 * Aviso centralizado (carregando, não encontrado, lista vazia…).
 *   <app-mensagem>Nenhum território encontrado.</app-mensagem>
 */
@Component({
  selector: 'app-mensagem',
  templateUrl: './mensagem.html',
  styleUrl: './mensagem.css',
})
export class Mensagem {}
