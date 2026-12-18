import { Injectable, computed, inject, signal } from '@angular/core';
import { ConfigService } from './config.service';
import { codigoDaSenha } from './regras';

const CHAVE = 'territorios.acesso';

/**
 * Senha da lista. Fica lembrada no aparelho até tocar em "Sair"
 * ou até a senha do territorios.json mudar.
 */
@Injectable({ providedIn: 'root' })
export class AcessoService {
  private readonly config = inject(ConfigService);
  private readonly guardado = signal(lerGuardado());

  readonly liberado = computed(() => {
    const senha = this.config.senha();
    if (senha === undefined) return false; // ainda carregando
    return senha === null || this.guardado() === senha;
  });

  /** Há senha configurada (para mostrar o "Sair"). */
  readonly temSenha = computed(() => !!this.config.senha());

  async entrar(senha: string): Promise<boolean> {
    const codigo = await codigoDaSenha(senha);
    if (codigo !== this.config.senha()) return false;
    try {
      localStorage.setItem(CHAVE, codigo);
    } catch {
      // navegação privada sem armazenamento: vale só nesta visita
    }
    this.guardado.set(codigo);
    return true;
  }

  sair(): void {
    try {
      localStorage.removeItem(CHAVE);
    } catch {}
    this.guardado.set(null);
  }
}

function lerGuardado(): string | null {
  try {
    return localStorage.getItem(CHAVE);
  } catch {
    return null;
  }
}
