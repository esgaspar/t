import { provideHttpClient, withFetch } from '@angular/common/http';
import { ApplicationConfig, provideBrowserGlobalErrorListeners } from '@angular/core';
import { provideRouter, withComponentInputBinding, withInMemoryScrolling } from '@angular/router';
import { rotas } from './app.routes';

// Sem zone.js (padrão do Angular): a tela se atualiza pelos signals.
export const appConfig: ApplicationConfig = {
  providers: [
    provideBrowserGlobalErrorListeners(),
    provideHttpClient(withFetch()),
    provideRouter(
      rotas,
      withComponentInputBinding(), // parâmetros da rota viram input() do componente
      withInMemoryScrolling({ scrollPositionRestoration: 'enabled' }), // voltar à lista mantém a rolagem
    ),
  ],
};
