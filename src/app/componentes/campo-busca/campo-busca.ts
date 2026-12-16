import { Component, input, model } from '@angular/core';
import { Icone } from '../icone/icone';

/**
 * Campo de busca com lupa.
 *   <app-campo-busca [(texto)]="busca" placeholder="Buscar…" />
 */
@Component({
  selector: 'app-campo-busca',
  imports: [Icone],
  templateUrl: './campo-busca.html',
  styleUrl: './campo-busca.css',
})
export class CampoBusca {
  readonly texto = model('');
  readonly placeholder = input('Buscar');
}
