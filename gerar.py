#!/usr/bin/env python3
"""Gera as páginas dos territórios a partir de destinos.csv.

Uso:
  python gerar.py
      Gera <território>/index.html (redireciona ao Maps, usado pelo QR code),
      <território>/mapa.html (página com Maps, PDF e imagem) e a lista index.html.

  python gerar.py importar <pasta_dos_pdfs> <pasta_das_imagens>
      Copia Territorio_NN_*.pdf/.png (e Territorio_Isolado.*) para
      <território>/mapa.pdf e <território>/mapa.png, e depois gera as páginas.

Depois: git add . && git commit -m "atualiza" && git push
"""
import csv, glob, html, os, re, shutil, sys

base = os.path.dirname(os.path.abspath(__file__))

CSS = ("body{font-family:system-ui,sans-serif;margin:0;color:#222;background:#f4f5f7}"
       "a{color:#1a4fb4}")

REDIRECT = """<!doctype html>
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

PAGINA = """<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<title>{titulo}</title>
<style>
""" + CSS.replace("{", "{{").replace("}", "}}") + """
.w{{max-width:720px;margin:0 auto;padding:16px}}
.voltar{{display:inline-block;margin-bottom:12px;text-decoration:none}}
h1{{margin:0;font-size:1.5rem}}
.num{{color:#666;font-size:.95rem;margin:2px 0 16px}}
.bt{{display:block;text-align:center;text-decoration:none;font-weight:600;padding:14px;border-radius:10px;border:1px solid #c9d3e6;background:#fff;color:#1a4fb4}}
.bt.pri{{background:#1a4fb4;color:#fff;border-color:#1a4fb4;margin-bottom:16px}}
.grupo{{background:#fff;border-radius:12px;padding:12px;margin-bottom:12px;border:1px solid #e1e4ea}}
.grupo h2{{font-size:1rem;margin:0 0 10px}}
.par{{display:grid;grid-template-columns:1fr 1fr;gap:8px}}
.previa{{display:block;margin-top:16px}}
.previa img{{width:100%;height:auto;border-radius:8px;border:1px solid #e1e4ea;background:#fff}}
</style>
</head><body><div class="w">
<a class="voltar" href="../">&larr; Territórios</a>
<h1>{nome}</h1>
<p class="num">{numero}</p>
<a class="bt pri" href="{url}" target="_blank" rel="noopener">Abrir no Google Maps</a>
{grupos}
{previa}
</div></body></html>
"""

GRUPO = """<div class="grupo"><h2>{rotulo}</h2><div class="par">
<a class="bt" href="{arquivo}" target="_blank" rel="noopener">Ver</a>
<a class="bt" href="{arquivo}" download="{nome_download}">Baixar</a>
</div></div>"""

LISTA = ('<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">'
         '<meta name="viewport" content="width=device-width,initial-scale=1">'
         '<meta name="robots" content="noindex"><title>Territórios</title><style>' + CSS +
         '.w{max-width:720px;margin:0 auto;padding:16px}h1{font-size:1.5rem}'
         'ul{list-style:none;padding:0;margin:0}'
         'li{display:flex;gap:12px;align-items:center;background:#fff;border:1px solid #e1e4ea;'
         'border-radius:10px;padding:8px;margin:8px 0}'
         '.mini{flex:0 0 132px;line-height:0}'
         '.mini img{width:132px;height:55px;object-fit:cover;border-radius:6px;border:1px solid #e1e4ea}'
         '.info{flex:1;min-width:0}'
         '.nome{display:block;text-decoration:none;color:#222;font-weight:600;margin-bottom:6px;'
         'white-space:nowrap;overflow:hidden;text-overflow:ellipsis}'
         '.nome b{color:#1a4fb4;margin-right:4px}'
         '.acoes{display:flex;gap:6px;flex-wrap:wrap}'
         '.acoes a{font-size:.85rem;text-decoration:none;padding:5px 9px;border-radius:6px;'
         'border:1px solid #c9d3e6;color:#1a4fb4;background:#fff}'
         '#zoom{position:fixed;inset:0;background:rgba(0,0,0,.85);display:none;overflow:auto;z-index:9;'
         'padding:48px 8px 16px;box-sizing:border-box}'
         '#zoom.on{display:block}'
         '#zoom img{display:block;width:100%;max-width:900px;height:auto;margin:0 auto;background:#fff;border-radius:6px}'
         '#zoom button{position:fixed;top:8px;right:8px;font-size:1.6rem;line-height:1;width:40px;height:40px;'
         'border:0;border-radius:50%;background:#fff;color:#222;cursor:pointer}'
         '</style></head><body><div class="w"><h1>Territórios</h1><ul>{itens}</ul></div>'
         '<div id="zoom" role="dialog" aria-label="Mapa"><button type="button" aria-label="Fechar">&times;</button>'
         '<img alt=""></div>'
         '<script>'
         'var z=document.getElementById("zoom"),zi=z.querySelector("img");'
         'function fechar(){z.classList.remove("on");zi.removeAttribute("src");'
         'if(location.hash=="#mapa")history.back()}'
         'document.querySelectorAll("a.mini").forEach(function(a){a.addEventListener("click",function(e){'
         'e.preventDefault();zi.src=a.getAttribute("href");zi.alt=a.title;z.classList.add("on");z.scrollTop=0;'
         'history.pushState(null,"","#mapa")})});'
         'z.addEventListener("click",fechar);'
         'addEventListener("popstate",function(){z.classList.remove("on");zi.removeAttribute("src")});'
         'addEventListener("keydown",function(e){if(e.key=="Escape"&&z.classList.contains("on"))fechar()});'
         '</script></body></html>\n')

ITEM = ('<li><a class="mini" href="{slug}/mapa.png" target="_blank" rel="noopener" title="Mapa {titulo}">'
        '<img src="{slug}/mini.jpg" alt="Ver mapa {titulo}" width="132" height="55" loading="lazy"></a>'
        '<div class="info"><a class="nome" href="{slug}/mapa.html">{rotulo} &rsaquo;</a>'
        '<div class="acoes">'
        '<a href="{slug}/mapa.pdf" download="{dl}.pdf">&darr; PDF</a>'
        '<a href="{slug}/mapa.png" download="{dl}.png">&darr; Imagem</a>'
        '</div></div></li>')

# Recorte da área do mapa no cartão (imagem 1725x2272).
RECORTE = (122, 206, 1604, 828)


def gerar_mini(pasta):
    """Cria mini.jpg (só o mapa, pequeno) a partir de mapa.png. Precisa do Pillow."""
    png, mini = os.path.join(pasta, "mapa.png"), os.path.join(pasta, "mini.jpg")
    if os.path.exists(mini) and os.path.getmtime(mini) >= os.path.getmtime(png):
        return True
    try:
        from PIL import Image
    except ImportError:
        print("aviso: instale o Pillow (pip install pillow) para gerar as miniaturas")
        return os.path.exists(mini)
    im = Image.open(png).convert("RGB")
    sx, sy = im.width / 1725, im.height / 2272
    l, t, r, b = RECORTE
    im = im.crop((round(l * sx), round(t * sy), round(r * sx), round(b * sy)))
    im.thumbnail((396, 396))
    im.save(mini, quality=80, optimize=True)
    return True


def ler_destinos():
    with open(os.path.join(base, "destinos.csv"), encoding="utf-8") as f:
        return [{k: v.strip() for k, v in l.items()} for l in csv.DictReader(f, delimiter=";")]


def slug_do_arquivo(caminho):
    nome = os.path.basename(caminho)
    if re.match(r"Territorio_Isolado\.", nome, re.I):
        return "isolado"
    m = re.match(r"Territorio_(\d+)_", nome, re.I)
    return str(int(m.group(1))) if m else None


def importar(pasta_pdf, pasta_img):
    validos = {l["territorio"] for l in ler_destinos()}
    for pasta, ext in ((pasta_pdf, "pdf"), (pasta_img, "png")):
        n = 0
        for arq in sorted(glob.glob(os.path.join(pasta, "*." + ext))):
            slug = slug_do_arquivo(arq)
            if slug not in validos:
                print("ignorado:", os.path.basename(arq))
                continue
            os.makedirs(os.path.join(base, slug), exist_ok=True)
            shutil.copyfile(arq, os.path.join(base, slug, "mapa." + ext))
            n += 1
        print(n, ext.upper(), "importados")


def nome_arquivo(slug, nome):
    """Nome sugerido no download, sem acentos: Territorio_04_Sao_Lucas_2."""
    import unicodedata
    limpo = unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode()
    limpo = re.sub(r"[^A-Za-z0-9]+", "_", limpo).strip("_")
    return "Territorio_Isolado" if slug == "isolado" else f"Territorio_{int(slug):02d}_{limpo}"


def gerar():
    itens = []
    for l in ler_destinos():
        slug, nome, mid = l["territorio"], l["nome"], l["mid_do_my_maps"]
        url = "https://www.google.com/maps/d/viewer?mid=" + mid
        titulo = nome if slug == "isolado" else f"{slug} - {nome}"
        pasta = os.path.join(base, slug)
        os.makedirs(pasta, exist_ok=True)
        with open(os.path.join(pasta, "index.html"), "w", encoding="utf-8", newline="\n") as f:
            f.write(REDIRECT.format(titulo=html.escape(titulo), url=html.escape(url), url_js='"' + url + '"'))

        dl = nome_arquivo(slug, nome)
        grupos, previa = [], ""
        if os.path.exists(os.path.join(pasta, "mapa.pdf")):
            grupos.append(GRUPO.format(rotulo="PDF", arquivo="mapa.pdf", nome_download=dl + ".pdf"))
        if os.path.exists(os.path.join(pasta, "mapa.png")):
            grupos.append(GRUPO.format(rotulo="Imagem", arquivo="mapa.png", nome_download=dl + ".png"))
            previa = (f'<a class="previa" href="mapa.png" target="_blank" rel="noopener">'
                      f'<img src="mapa.png" alt="Mapa do território {html.escape(titulo)}" loading="lazy"></a>')
        with open(os.path.join(pasta, "mapa.html"), "w", encoding="utf-8", newline="\n") as f:
            f.write(PAGINA.format(
                titulo=html.escape(titulo), nome=html.escape(nome),
                numero="Sem número" if slug == "isolado" else f"Território {slug}",
                url=html.escape(url), grupos="\n".join(grupos), previa=previa))

        rotulo = f"<b>{slug}</b>{html.escape(nome)}" if slug != "isolado" else html.escape(nome)
        if os.path.exists(os.path.join(pasta, "mapa.png")) and os.path.exists(os.path.join(pasta, "mapa.pdf")):
            gerar_mini(pasta)
            itens.append(ITEM.format(slug=slug, rotulo=rotulo, dl=dl, titulo=html.escape(titulo)))
        else:
            itens.append(f'<li><div class="info"><a class="nome" href="{slug}/mapa.html">{rotulo} &rsaquo;</a></div></li>')

    with open(os.path.join(base, "index.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(LISTA.replace("{itens}", "".join(itens)))
    print(len(itens), "territórios gerados")


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "importar":
        if len(sys.argv) != 4:
            sys.exit("uso: python gerar.py importar <pasta_dos_pdfs> <pasta_das_imagens>")
        importar(sys.argv[2], sys.argv[3])
    gerar()
