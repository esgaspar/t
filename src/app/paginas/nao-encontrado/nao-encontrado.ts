import { Component } from '@angular/core';
import { RouterLink } from '@angular/router';
import { Mensagem } from '../../componentes/mensagem/mensagem';

/** Qualquer endereço que não existe. */
@Component({
  selector: 'app-nao-encontrado-page',
  imports: [RouterLink, Mensagem],
  templateUrl: './nao-encontrado.html',
})
export class NaoEncontradoPage {}
