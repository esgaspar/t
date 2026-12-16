#!/usr/bin/env python3
"""Gera uma pasta com index.html de redirecionamento para cada linha de destinos.csv.
Uso: python gerar.py   (depois: git add . && git commit -m "atualiza" && git push)"""
import csv, html, os
TPL = """<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<title>{titulo}</title>
<meta http-equiv="refresh" content="0; url={url}">
<link rel="canonical" href="{url}">
<script>location.replace({url_js});</script>
<style>body{{font-family:system-ui,sans-serif;margin:40px 16px;text-align:center;color:#222;background:#fff}}a{{color:#1a4fb4}}</style>
</head><body>
<p>Abrindo o mapa do território <b>{titulo}</b>…</p>
<p><a href="{url}">Toque aqui se não abrir sozinho</a></p>
</body></html>
"""
base = os.path.dirname(os.path.abspath(__file__))
linhas = list(csv.DictReader(open(os.path.join(base, "destinos.csv"), encoding="utf-8"), delimiter=";"))
itens = []
for l in linhas:
    slug, nome, mid = l["territorio"].strip(), l["nome"].strip(), l["mid_do_my_maps"].strip()
    url = "https://www.google.com/maps/d/viewer?mid=" + mid
    titulo = nome if slug == "isolado" else f"{slug} - {nome}"
    os.makedirs(os.path.join(base, slug), exist_ok=True)
    with open(os.path.join(base, slug, "index.html"), "w", encoding="utf-8") as f:
        f.write(TPL.format(titulo=html.escape(titulo), url=html.escape(url), url_js='"' + url + '"'))
    itens.append(f'<li><a href="{slug}/">{html.escape(titulo)}</a></li>')
with open(os.path.join(base, "index.html"), "w", encoding="utf-8") as f:
    f.write('<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Territórios</title><style>body{font-family:system-ui,sans-serif;margin:24px 16px;color:#222;background:#fff}a{color:#1a4fb4}li{margin:6px 0}</style></head><body><h1>Territórios</h1><ul>' + "".join(itens) + '</ul></body></html>\n')
print(len(itens), "redirecionamentos gerados")
