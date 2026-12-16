import { Routes } from '@angular/router';
import { ListaPage } from './paginas/lista/lista';
import { NaoEncontradoPage } from './paginas/nao-encontrado/nao-encontrado';
import { TerritorioPage } from './paginas/territorio/territorio';

/*
 * /t/                 lista
 * /t/<id>/mapa        página do território
 * /t/<id>/            NÃO é rota do app: é a página estática do QR code (scripts/pos-build.ts)
 */
export const rotas: Routes = [
  { path: '', component: ListaPage },
  { path: ':id/mapa', component: TerritorioPage },
  { path: '**', component: NaoEncontradoPage },
];
