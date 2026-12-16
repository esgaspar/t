# Territórios – links curtos

Site: https://esgaspar.github.io/t/

## O que cada endereço faz

- `/t/<número>/` (ex.: `/t/4/`) e `/t/isolado/`: abre direto o mapa no Google My Maps.
  São os endereços impressos nos QR codes dos cartões S-12-T. **Não mudar.**
- `/t/`: lista dos territórios, pensada para celular:
  - na barra de título: **Maps** (mapa com todos), **Ver PDF** e baixar o PDF com todos os cartões
  - busca por número ou nome (sem precisar de acento)
  - miniatura do mapa: tocar abre o cartão grande (fecha no X ou no "voltar")
  - botões Maps, PDF e Imagem; tocar no resto da linha abre a página do território
- `/t/<número>/mapa.html`: página do território com Maps, ver/baixar PDF, baixar imagem e prévia.

## Estrutura

```
destinos.csv          territórios: número; nome; código do My Maps
gerar.py              gera o site a partir dos modelos (só lógica)
modelos/              HTML de cada tipo de página
  base.html             esqueleto comum (<head>, CSS, JS)
  lista.html            página inicial
  item.html             uma linha da lista
  territorio.html       página do território
  zoom.html             mapa ampliado
  redirecionar.html     página dos QR codes
  404.html              página não encontrada
assets/
  estilo.css            todo o CSS (cores no topo, em :root)
  app.js                todo o JS (redirecionamento, busca, mapa ampliado)
  icones.svg            todos os ícones
todos.pdf             PDF com todos os cartões
<número>/             mapa.pdf e mapa.png + gerados: index.html, mapa.html, mini.jpg
index.html, 404.html  gerados
```

Os arquivos `index.html`, `404.html`, `<número>/index.html`, `<número>/mapa.html` e `mini.jpg`
são **gerados**: edite os modelos e rode `python gerar.py`.

Marcadores nos modelos:

| Marcador | Significado |
|---|---|
| `{{campo}}` | valor |
| `{{campo}}` sozinho na linha | bloco de várias linhas, com a indentação da linha |
| `{{icone:nome}}` / `{{icone:nome:classe}}` | ícone de `assets/icones.svg` |
| `{{#campo}} … {{/campo}}` | trecho incluído só se o campo existir |

A identidade visual segue a do jw.org: fonte Noto Sans, azul `#4a6da7`, fundo `#f1f1f1`, cantos de 4 px.
Para mudar as cores, altere as variáveis no início de `assets/estilo.css`.

A formatação (2 espaços; 4 no Python; fim de linha LF) está em `.editorconfig` e `.gitattributes`.

## Trocar o destino de um território

1. Edite `destinos.csv` (coluna `mid_do_my_maps` = o código depois de `mid=` no link do mapa).
2. Rode `python gerar.py`.
3. `git add . && git commit -m "atualiza destinos" && git push`.

Os cartões impressos continuam funcionando, porque o endereço curto não muda.

## Mapa geral

O link do mapa com todos os territórios fica em `MAPA_GERAL_MID`, no começo do `gerar.py`.

## Atualizar os PDFs e imagens

Os arquivos precisam se chamar `Territorio_NN_<nome>.pdf` / `.png` (ou `Territorio_Isolado.*`).
O terceiro caminho (opcional) é o PDF com todos os cartões.

```
python gerar.py importar <pasta_dos_pdfs> <pasta_das_imagens> [pdf_com_todos]
git add . && git commit -m "atualiza mapas" && git push
```

As miniaturas precisam do Pillow: `pip install pillow`.
