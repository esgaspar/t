#!/usr/bin/env python3
"""Gera as páginas dos territórios a partir de destinos.csv.

Uso:
  python gerar.py
      Gera <território>/index.html (redireciona ao Maps, usado pelo QR code),
      <território>/mapa.html (página com Maps, PDF e imagem), <território>/mini.jpg
      (miniatura) e a lista index.html.

  python gerar.py importar <pasta_dos_pdfs> <pasta_das_imagens>
      Copia Territorio_NN_*.pdf/.png (e Territorio_Isolado.*) para
      <território>/mapa.pdf e <território>/mapa.png, e depois gera as páginas.

Depois: git add . && git commit -m "atualiza" && git push
"""
import csv, glob, html, os, re, shutil, sys, unicodedata

base = os.path.dirname(os.path.abspath(__file__))


def preencher(tpl, **campos):
    """Troca @campo@ pelo valor (assim o CSS/JS não precisa escapar chaves)."""
    for k, v in campos.items():
        tpl = tpl.replace("@" + k + "@", v)
    return tpl


# Ícones (traço, 24x24), no estilo Lucide.
def icone(corpo, tam=20):
    return (f'<svg width="{tam}" height="{tam}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{corpo}</svg>')

I_PIN = '<path d="M20 10c0 5-5.5 10.2-7.4 11.8a1 1 0 0 1-1.2 0C9.5 20.2 4 15 4 10a8 8 0 0 1 16 0"/><circle cx="12" cy="10" r="3"/>'
I_DOC = ('<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/>'
         '<path d="M16 13H8"/><path d="M16 17H8"/><path d="M10 9H8"/>')
I_BAIXAR_PDF = ('<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/>'
                '<path d="M12 18v-6"/><path d="m9 15 3 3 3-3"/>')
I_BAIXAR_IMG = ('<path d="M21 12V5a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h7"/><circle cx="9" cy="9" r="2"/>'
                '<path d="m3 17 5-5 5 5"/><path d="M18 14v8"/><path d="m15 19 3 3 3-3"/>')
I_VOLTAR = '<path d="m15 18-6-6 6-6"/>'
I_AMPLIAR = '<path d="M15 3h6v6"/><path d="M9 21H3v-6"/><path d="m21 3-7 7"/><path d="m3 21 7-7"/>'
I_FECHAR = '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>'

CSS = """
*{box-sizing:border-box}
body{font-family:system-ui,-apple-system,sans-serif;margin:0;color:#1f2328;background:#f6f7f9}
a{color:inherit;text-decoration:none}
.w{max-width:720px;margin:0 auto;padding:20px 16px 32px}
h1{font-size:1.35rem;font-weight:650;margin:0}
.sub{color:#6b7280;font-size:.9rem;margin:2px 0 0}
svg{display:block;flex:none}
#zoom{position:fixed;inset:0;background:rgba(15,17,21,.9);display:none;overflow:auto;z-index:9;padding:56px 8px 16px}
#zoom.on{display:block}
#zoom img{display:block;width:100%;max-width:900px;height:auto;margin:0 auto;background:#fff;border-radius:6px}
#zoom button{position:fixed;top:10px;right:10px;width:40px;height:40px;border:0;border-radius:50%;
 background:#fff;color:#1f2328;cursor:pointer;display:flex;align-items:center;justify-content:center}
"""

ZOOM = ('<div id="zoom" role="dialog" aria-label="Mapa"><button type="button" aria-label="Fechar">'
        + icone(I_FECHAR) + '</button><img alt=""></div>'
        '<script>'
        'var z=document.getElementById("zoom"),zi=z.querySelector("img");'
        'function fechar(){z.classList.remove("on");zi.removeAttribute("src");'
        'if(location.hash=="#mapa")history.back()}'
        'document.querySelectorAll("a.zoom").forEach(function(a){a.addEventListener("click",function(e){'
        'e.preventDefault();zi.src=a.getAttribute("href");zi.alt=a.title;z.classList.add("on");z.scrollTop=0;'
        'history.pushState(null,"","#mapa")})});'
        'z.addEventListener("click",fechar);'
        'addEventListener("popstate",function(){z.classList.remove("on");zi.removeAttribute("src")});'
        'addEventListener("keydown",function(e){if(e.key=="Escape"&&z.classList.contains("on"))fechar()});'
        '</script>')

CABECA = """<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<title>@titulo@</title>
<style>""" + CSS + "@css@</style>\n</head><body>"

REDIRECT = """<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<title>@titulo@</title>
<meta http-equiv="refresh" content="0; url=@url@">
<link rel="canonical" href="@url@">
<script>location.replace(@url_js@);</script>
<style>body{font-family:system-ui,sans-serif;margin:40px 16px;text-align:center;color:#222;background:#fff}a{color:#1a4fb4}</style>
</head><body>
<p>Abrindo o mapa do território <b>@titulo@</b>…</p>
<p><a href="@url@">Toque aqui se não abrir sozinho</a></p>
</body></html>
"""

CSS_PAGINA = """
.voltar{display:inline-flex;align-items:center;gap:2px;color:#6b7280;font-size:.9rem;margin:0 0 14px -4px}
.acoes{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:18px 0}
.acoes a{display:flex;flex-direction:column;align-items:center;gap:6px;padding:12px 4px;border-radius:12px;
 background:#fff;border:1px solid #e5e7eb;color:#1f2328;font-size:.78rem;text-align:center}
.acoes a:hover{border-color:#c7cdd6}
.acoes a.pri{background:#1a4fb4;border-color:#1a4fb4;color:#fff}
.previa{position:relative;display:block;line-height:0}
.previa img{width:100%;height:auto;border-radius:12px;border:1px solid #e5e7eb;background:#fff}
.previa span{position:absolute;right:10px;top:10px;width:34px;height:34px;border-radius:50%;
 background:rgba(255,255,255,.92);color:#1f2328;display:flex;align-items:center;justify-content:center;
 box-shadow:0 1px 3px rgba(0,0,0,.15)}
"""

PAGINA = (CABECA + """<div class="w">
<a class="voltar" href="../">""" + icone(I_VOLTAR, 18) + """Territórios</a>
<h1>@nome@</h1>
<p class="sub">@numero@</p>
<nav class="acoes">
<a class="pri" href="@url@" target="_blank" rel="noopener">""" + icone(I_PIN) + """Maps</a>
@botoes@
</nav>
@previa@
</div>@zoom@</body></html>
""")

CSS_LISTA = """
h1{margin-bottom:14px}
ul{list-style:none;padding:0;margin:0;background:#fff;border:1px solid #e5e7eb;border-radius:12px;overflow:hidden}
li{display:flex;align-items:center;gap:12px;padding:8px 10px}
li+li{border-top:1px solid #eef0f3}
.mini{flex:none;line-height:0}
.mini img{width:96px;height:40px;object-fit:cover;border-radius:6px;border:1px solid #e5e7eb}
.nome{flex:1;min-width:0;display:flex;align-items:center;gap:6px;font-weight:550;
 white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.nome b{color:#9aa1ab;font-weight:500;font-variant-numeric:tabular-nums;min-width:1.4em}
.nome span{overflow:hidden;text-overflow:ellipsis}
.bx{flex:none;display:flex;align-items:center;justify-content:center;width:38px;height:38px;border-radius:10px;
 color:#4b5563}
.bx:hover{background:#eef3fc;color:#1a4fb4}
.bx.maps{color:#1a4fb4}
.ic{display:flex;gap:2px}
@media (max-width:420px){
 .w{padding:16px 10px 28px}
 li{gap:8px;padding:8px}
 .mini img{width:72px;height:34px}
 .bx{width:34px}
 .ic{gap:0}
}
"""

LISTA = (CABECA + '<div class="w"><h1>Territórios</h1><ul>@itens@</ul></div>@zoom@</body></html>\n')

ITEM = ('<li><a class="mini zoom" href="@slug@/mapa.png" title="Mapa @titulo@">'
        '<img src="@slug@/mini.jpg" alt="Ver mapa @titulo@" width="96" height="40" loading="lazy"></a>'
        '<a class="nome" href="@slug@/mapa.html">@rotulo@</a>'
        '<div class="ic">'
        '<a class="bx maps" href="@url@" target="_blank" rel="noopener" title="Abrir no Maps" aria-label="Abrir no Maps">'
        + icone(I_PIN) + '</a>'
        '<a class="bx" href="@slug@/mapa.pdf" download="@dl@.pdf" title="Baixar PDF" aria-label="Baixar PDF">'
        + icone(I_BAIXAR_PDF) + '</a>'
        '<a class="bx" href="@slug@/mapa.png" download="@dl@.png" title="Baixar imagem" aria-label="Baixar imagem">'
        + icone(I_BAIXAR_IMG) + '</a>'
        '</div></li>')

# Recorte da área do mapa no cartão (imagem 1725x2272).
RECORTE = (122, 206, 1604, 828)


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
    limpo = unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode()
    limpo = re.sub(r"[^A-Za-z0-9]+", "_", limpo).strip("_")
    return "Territorio_Isolado" if slug == "isolado" else f"Territorio_{int(slug):02d}_{limpo}"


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


def escrever(caminho, texto):
    with open(caminho, "w", encoding="utf-8", newline="\n") as f:
        f.write(texto)


def botao(href, ico, rotulo, extra=""):
    return f'<a href="{href}"{extra}>{icone(ico)}{rotulo}</a>'


def gerar():
    itens = []
    for l in ler_destinos():
        slug, nome, mid = l["territorio"], l["nome"], l["mid_do_my_maps"]
        url = "https://www.google.com/maps/d/viewer?mid=" + mid
        titulo = nome if slug == "isolado" else f"{slug} - {nome}"
        e_titulo = html.escape(titulo)
        pasta = os.path.join(base, slug)
        os.makedirs(pasta, exist_ok=True)
        escrever(os.path.join(pasta, "index.html"),
                 preencher(REDIRECT, titulo=e_titulo, url=html.escape(url), url_js='"' + url + '"'))

        dl = nome_arquivo(slug, nome)
        tem_pdf = os.path.exists(os.path.join(pasta, "mapa.pdf"))
        tem_png = os.path.exists(os.path.join(pasta, "mapa.png"))
        botoes, previa = [], ""
        if tem_pdf:
            botoes.append(botao("mapa.pdf", I_DOC, "Ver PDF", ' target="_blank" rel="noopener"'))
            botoes.append(botao("mapa.pdf", I_BAIXAR_PDF, "Baixar PDF", f' download="{dl}.pdf"'))
        if tem_png:
            botoes.append(botao("mapa.png", I_BAIXAR_IMG, "Baixar imagem", f' download="{dl}.png"'))
            previa = (f'<a class="previa zoom" href="mapa.png" title="Mapa {e_titulo}">'
                      f'<img src="mapa.png" alt="Mapa do território {e_titulo}">'
                      f'<span>{icone(I_AMPLIAR, 16)}</span></a>')
        escrever(os.path.join(pasta, "mapa.html"), preencher(
            PAGINA, titulo=e_titulo, css=CSS_PAGINA, nome=html.escape(nome),
            numero="Sem número" if slug == "isolado" else f"Território {slug}",
            url=html.escape(url), botoes="\n".join(botoes), previa=previa,
            zoom=ZOOM if tem_png else ""))

        rotulo = (f"<b>{slug}</b>" if slug != "isolado" else "<b></b>") + f"<span>{html.escape(nome)}</span>"
        if tem_pdf and tem_png:
            gerar_mini(pasta)
            itens.append(preencher(ITEM, slug=slug, rotulo=rotulo, dl=dl, titulo=e_titulo, url=html.escape(url)))
        else:
            itens.append(f'<li><a class="nome" href="{slug}/mapa.html">{rotulo}</a>'
                         f'<div class="ic"><a class="bx maps" href="{html.escape(url)}" target="_blank" '
                         f'rel="noopener" title="Abrir no Maps" aria-label="Abrir no Maps">{icone(I_PIN)}</a></div></li>')

    escrever(os.path.join(base, "index.html"),
             preencher(LISTA, titulo="Territórios", css=CSS_LISTA, itens="".join(itens), zoom=ZOOM))
    print(len(itens), "territórios gerados")


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "importar":
        if len(sys.argv) != 4:
            sys.exit("uso: python gerar.py importar <pasta_dos_pdfs> <pasta_das_imagens>")
        importar(sys.argv[2], sys.argv[3])
    gerar()
