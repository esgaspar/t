# Territórios – links curtos

Cada território tem um endereço curto que redireciona para o mapa no Google My Maps:

`https://esgaspar.github.io/t/<número>/` (ex.: `https://esgaspar.github.io/t/4/`) e `https://esgaspar.github.io/t/isolado/`.

Esses são os endereços impressos nos QR codes dos cartões S-12-T.

## Trocar o destino de um território
1. Edite `destinos.csv` (coluna `mid_do_my_maps` = o código depois de `mid=` no link do mapa).
2. Rode `python gerar.py`.
3. `git add . && git commit -m "atualiza destinos" && git push`.

Os cartões impressos continuam funcionando, porque o endereço curto não muda.
