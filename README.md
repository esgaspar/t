# Territórios – links curtos

Site: https://esgaspar.github.io/t/

## O que cada endereço faz
- `https://esgaspar.github.io/t/<número>/` (ex.: `/t/4/`) e `/t/isolado/`: abre direto o mapa no Google My Maps. São os endereços impressos nos QR codes dos cartões S-12-T.
- `https://esgaspar.github.io/t/`: lista dos territórios, pensada para celular:
  - na barra de título: **Maps** (mapa com todos os territórios), **Ver PDF** e baixar o PDF com todos os cartões (`todos.pdf`)
  - busca fixa no topo (número ou nome, sem precisar de acento)
  - miniatura centrada no território: tocar abre o cartão grande (fecha no X ou no "voltar")
  - botões Maps, PDF (baixar) e Imagem (baixar)
  - o nome leva à página do território
- `https://esgaspar.github.io/t/<número>/mapa.html`: página do território, com:
  - Abrir no Google Maps
  - PDF do cartão: ver no navegador ou baixar
  - Imagem do cartão: ver no navegador ou baixar
  - Prévia da imagem na própria página

Arquivos de cada pasta: `index.html` (redirecionamento do QR), `mapa.html`, `mapa.pdf`, `mapa.png` e `mini.jpg` (miniatura centrada no contorno vermelho, recortada de `mapa.png` pelo `gerar.py`; precisa do Pillow: `pip install pillow`).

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
