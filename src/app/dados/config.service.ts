import { httpResource } from '@angular/common/http';
import { Injectable, computed, signal } from '@angular/core';
import { ConfigSite, filtrarTerritorios, prepararMapaGeral, prepararTerritorio } from './regras';

/** Lê public/territorios.json e entrega os dados prontos para as páginas. */
@Injectable({ providedIn: 'root' })
export class ConfigService {
  private readonly arquivo = httpResource<ConfigSite>(() => 'territorios.json');

  readonly carregando = this.arquivo.isLoading;
  readonly erro = computed(() => this.arquivo.error() !== undefined);

  readonly titulo = computed(() => this.arquivo.value()?.titulo ?? 'Territórios');

  /** Código da senha da lista; null = sem senha; undefined = arquivo ainda não carregou. */
  readonly senha = computed(() => (this.arquivo.hasValue() ? (this.arquivo.value().senha ?? null) : undefined));

  readonly mapaGeral = computed(() => {
    const config = this.arquivo.value()?.mapaGeral;
    return config ? prepararMapaGeral(config) : null;
  });

  readonly territorios = computed(() => (this.arquivo.value()?.territorios ?? []).map(prepararTerritorio));

  /** Texto da busca da lista (fica guardado ao abrir um território e voltar). */
  readonly busca = signal('');

  readonly territoriosFiltrados = computed(() => filtrarTerritorios(this.territorios(), this.busca()));

  territorio(id: string) {
    return this.territorios().find((t) => t.id === id);
  }
}
