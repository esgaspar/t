# Territórios

Site: https://esgaspar.github.io/t/

Angular 22 publicado no GitHub Pages. Tudo sai de **um arquivo de configuração**,
`public/territorios.json`, e dos cartões em `public/mapas/`.
A cada alteração na branch `main`, o GitHub gera e publica o site sozinho (cerca de 2 minutos).

## Criar ou editar um território

Dá para fazer tudo pelo site do GitHub, até no celular:

1. Abra `public/territorios.json` → lápis (editar) e altere ou acrescente um item:

   ```json
   { "id": "31", "nome": "Novo bairro", "maps": "https://www.google.com/maps/d/u/0/edit?mid=XXXX&usp=sharing" }
   ```

   - `id`: aparece no endereço do QR code (`/t/31/`). **Não mude depois de imprimir o cartão.**
   - `maps`: cole o link do Google My Maps do jeito que vier (edit, viewer ou compartilhar).
   - Opcionais: `"pdf"` e `"imagem"`, se os arquivos não estiverem no lugar padrão.
2. Envie os cartões para `public/mapas/<id>/`, com os nomes `mapa.pdf` e `mapa.png`
   (Add file → Upload files).
3. Salve (Commit). Em cerca de 2 minutos o site está atualizado. O andamento aparece na aba **Actions**.

O resto é automático: número, título, nome dos downloads, miniatura, busca, página do território
e a página do QR code.

O mapa com todos os territórios e o PDF com todos os cartões ficam em `mapaGeral`, no mesmo arquivo.

## O que cada endereço faz

| Endereço | O que é |
|---|---|
| `/t/` | lista com busca, mapa geral, PDF com todos e compartilhar em cada território (**pede senha**) |
| `/t/<id>/` | **QR code**: vai direto ao Google Maps (HTML estático, sem carregar o app) |
| `/t/<id>/mapa` | página do território (Maps, PDF, imagem, compartilhar) |
| `/t/<id>/mapa.html` | endereço antigo, leva à página do território |

## Estrutura

```
public/
  territorios.json        ← configuração de tudo
  mapas/<id>/mapa.pdf     ← cartão em PDF
  mapas/<id>/mapa.png     ← cartão em imagem (mini.jpg é gerada)
  mapas/todos.pdf         ← todos os cartões
  icones.svg              ← ícones
  redirecionar.js         ← usado pelas páginas dos QR codes
src/
  styles.css              ← cores (variáveis em :root) e base
  app/
    dados/
      regras.ts           ← regras (links, nomes, busca); usado também no build
      config.service.ts   ← lê o territorios.json
      zoom.service.ts     ← mapa ampliado
      compartilhar.service.ts ← compartilhar imagem/PDF (WhatsApp etc.)
    componentes/          ← peças reutilizáveis (.ts + .html + .css)
      icone/  botao/  cabecalho/  campo-busca/
      item-territorio/  previa-mapa/  zoom-mapa/  menu-compartilhar/  mensagem/  entrada/
    paginas/
      lista/  territorio/  nao-encontrado/
scripts/
  pos-build.ts            ← gera as páginas dos QR codes depois do ng build
  miniaturas.py           ← gera mini.jpg de cada território
  importar.py             ← copia os cartões gerados para public/mapas/
.github/workflows/publicar.yml   ← build e publicação automáticos
```

### Componentes

| Componente | Uso |
|---|---|
| `<app-icone nome="pin" />` | ícone de `public/icones.svg` |
| `<a app-botao icone="pin" variante="maps" formato="linha">` | botão; variantes `suave`, `maps`, `contorno`, `primario`; formatos `linha`, `bloco`; `soIcone` |
| `<app-cabecalho fixo>` | faixa branca do topo |
| `<app-campo-busca [(texto)]="…">` | busca com lupa |
| `<li app-item-territorio [territorio]="t">` | linha da lista |
| `<app-previa-mapa [territorio]="t">` | imagem do cartão que amplia ao tocar |
| `<app-zoom-mapa>` | mapa ampliado (um só, no `app.html`) |
| `<app-menu-compartilhar>` | menu Imagem/PDF (um só, no `app.html`) |
| `<app-mensagem>` | aviso centralizado |
| `<app-entrada>` | tela de senha da lista |

A identidade visual segue a do jw.org: fonte Noto Sans, azul `#4a6da7`, fundo `#f1f1f1`, cantos de 4 px.

## Senha da lista

- Só a lista `/t/` pede senha. Os links `/t/<id>/` e as páginas `/t/<id>/mapa` abrem sem senha.
- A senha fica lembrada no aparelho até tocar em **Sair**, no fim da lista.
- Para trocar: `npm run senha -- <nova senha>` e cole a linha gerada no lugar de `"senha"` em `public/territorios.json`.
  Quem já tinha entrado precisará digitar a senha nova. Para tirar a senha, apague a linha `"senha"`.
- O arquivo guarda só um código da senha, não a senha em si.
- Atenção: é uma trava simples, feita no navegador. O repositório e os arquivos (PDFs, imagens,
  `territorios.json`) continuam públicos para quem souber o endereço direto.

## Compartilhar

- No celular abre a janela de compartilhamento do sistema com o arquivo anexado: escolha o WhatsApp e a conversa.
- Imagem e PDF vão com a legenda "Território 4 - São Lucas 2" e o link curto do território.
- O WhatsApp descarta a legenda de documentos. Por isso o PDF vai com o nome
  "Território 4 - São Lucas 2.pdf" e a legenda é copiada: é só colar em "Adicionar legenda".
- No computador (sem compartilhamento de arquivos), abre o WhatsApp com o texto e o link do arquivo.

## Rodar no computador

Precisa de Node 24 e Python com Pillow (`pip install pillow`).

```
npm install
npm run miniaturas      # gera as mini.jpg
npm start               # http://localhost:4200
npm run build           # gera dist/territorios/browser (igual ao publicado)
```

Para trazer novos cartões gerados em lote:

```
npm run importar -- <pasta_dos_pdfs> <pasta_das_imagens> [pdf_com_todos]
```

Os arquivos precisam se chamar `Territorio_NN_<nome>.pdf` / `.png` (ou `Territorio_Isolado.*`).
