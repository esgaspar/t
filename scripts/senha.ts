/*
 * Gera o código da senha da lista para colocar em "senha" no public/territorios.json.
 *   npm run senha -- 123456
 */
import { codigoDaSenha } from '../src/app/dados/regras.ts';

const senha = process.argv[2];
if (!senha) {
  console.error('Uso: npm run senha -- <senha>');
  process.exit(1);
}
console.log(`"senha": "${await codigoDaSenha(senha)}"`);
