import { Component } from '@angular/core';
import { RouterOutlet } from '@angular/router';
import { MenuCompartilhar } from './componentes/menu-compartilhar/menu-compartilhar';
import { ZoomMapa } from './componentes/zoom-mapa/zoom-mapa';

@Component({
  selector: 'app-root',
  imports: [RouterOutlet, MenuCompartilhar, ZoomMapa],
  templateUrl: './app.html',
})
export class App {}
