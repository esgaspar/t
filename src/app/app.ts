import { Component } from '@angular/core';
import { RouterOutlet } from '@angular/router';
import { ZoomMapa } from './componentes/zoom-mapa/zoom-mapa';

@Component({
  selector: 'app-root',
  imports: [RouterOutlet, ZoomMapa],
  templateUrl: './app.html',
})
export class App {}
