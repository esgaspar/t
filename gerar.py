#!/usr/bin/env python3
"""Gera as páginas dos territórios a partir de destinos.csv.

Uso:
  python gerar.py
      Gera <território>/index.html (redireciona ao Maps, usado pelo QR code),
      <território>/mapa.html (página com Maps, PDF e imagem), <território>/mini.jpg
      (miniatura) e a lista index.html.

  python gerar.py importar <pasta_dos_pdfs> <pasta_das_imagens> [pdf_com_todos]
      Copia Territorio_NN_*.pdf/.png (e Territorio_Isolado.*) para
      <território>/mapa.pdf e <território>/mapa.png (e o PDF com todos para todos.pdf),
      e depois gera as páginas.

Depois: git add . && git commit -m "atualiza" && git push
"""
import csv, glob, html, os, re, shutil, sys, unicodedata

base = os.path.dirname(os.path.abspath(__file__))

# Mapa com todos os territórios (código depois de "mid=" no link do My Maps).
MAPA_GERAL_MID = "12X7I7bTLB3yP6oun1oHEYMmM9xlSnLE"
# PDF com todos os cartões, na raiz do site.
PDF_GERAL = "todos.pdf"
PDF_GERAL_DOWNLOAD = "Cartoes_Territorio_S-12-T_todos.pdf"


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
I_SETA = '<path d="m9 18 6-6-6-6"/>'
I_AMPLIAR = '<path d="M15 3h6v6"/><path d="M9 21H3v-6"/><path d="m21 3-7 7"/><path d="m3 21 7-7"/>'
I_FECHAR = '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>'

CSS = """
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
body{font-family:system-ui,-apple-system,sans-serif;margin:0;color:#1f2328;background:#f6f7f9;
 -webkit-text-size-adjust:100%}
a{color:inherit;text-decoration:none}
.w{max-width:720px;margin:0 auto;padding:20px max(16px,env(safe-area-inset-right)) 32px max(16px,env(safe-area-inset-left))}
h1{font-size:1.35rem;font-weight:650;margin:0}
.sub{color:#6b7280;font-size:.9rem;margin:2px 0 0}
svg{display:block;flex:none}
#zoom{position:fixed;inset:0;background:#0f1115;display:none;overflow:auto;z-index:9;
 padding:calc(60px + env(safe-area-inset-top)) 8px calc(16px + env(safe-area-inset-bottom));overscroll-behavior:contain}
#zoom.on{display:block}
#zoom img{display:block;width:100%;max-width:900px;height:auto;margin:0 auto;background:#fff;border-radius:6px}
#zoom .barra{position:fixed;left:0;right:0;top:0;display:flex;align-items:center;gap:8px;
 padding:calc(8px + env(safe-area-inset-top)) 8px 8px 16px;background:rgba(15,17,21,.92);color:#fff}
#zoom .barra span{flex:1;min-width:0;font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#zoom button{flex:none;width:44px;height:44px;border:0;border-radius:50%;background:#fff;color:#1f2328;
 cursor:pointer;display:flex;align-items:center;justify-content:center}
"""

# Mapa ampliado: fecha só pelo X, pelo "voltar" do celular ou Esc (tocar na imagem não fecha,
# para não atrapalhar o zoom com os dedos).
ZOOM = ('<div id="zoom" role="dialog" aria-modal="true" aria-label="Mapa">'
        '<div class="barra"><span></span><button type="button" aria-label="Fechar">'
        + icone(I_FECHAR, 22) + '</button></div><img alt=""></div>'
        '<script>'
        'var z=document.getElementById("zoom"),zi=z.querySelector("img"),zt=z.querySelector(".barra span");'
        'function some(){z.classList.remove("on");zi.removeAttribute("src");document.body.style.overflow=""}'
        'function fechar(){if(location.hash=="#mapa")history.back();else some()}'
        'document.querySelectorAll("a.zoom").forEach(function(a){a.addEventListener("click",function(e){'
        'e.preventDefault();zi.src=a.getAttribute("href");zi.alt=zt.textContent=a.dataset.nome||"";'
        'z.classList.add("on");z.scrollTop=0;document.body.style.overflow="hidden";'
        'history.pushState(null,"","#mapa")})});'
        'z.querySelector("button").addEventListener("click",fechar);'
        'addEventListener("popstate",some);'
        'addEventListener("keydown",function(e){if(e.key=="Escape"&&z.classList.contains("on"))fechar()});'
        '</script>')

CABECA = """<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="robots" content="noindex">
<meta name="theme-color" content="#f6f7f9">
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
.w{padding-top:0}
.topo{position:sticky;top:0;z-index:2;background:#f6f7f9;padding:calc(16px + env(safe-area-inset-top)) 0 12px}
.cab{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:10px}
.cab h1{flex:1;min-width:0}
.geral{display:flex;gap:6px}
.geral .bx{background:#fff;border:1px solid #e5e7eb}
.geral .bx.maps{background:#1a4fb4;border-color:#1a4fb4;color:#fff}
.geral .bx.so{width:36px;padding:0;justify-content:center}
.busca{position:relative}
.busca svg{position:absolute;left:12px;top:50%;transform:translateY(-50%);color:#9aa1ab;pointer-events:none}
.busca input{width:100%;height:46px;padding:0 12px 0 40px;font:inherit;font-size:16px;color:inherit;
 background:#fff;border:1px solid #e5e7eb;border-radius:12px;outline:none;-webkit-appearance:none;appearance:none}
.busca input:focus{border-color:#1a4fb4;box-shadow:0 0 0 3px rgba(26,79,180,.12)}
ul{list-style:none;padding:0;margin:0;background:#fff;border:1px solid #e5e7eb;border-radius:12px;overflow:hidden}
li{position:relative;display:flex;align-items:flex-start;gap:12px;padding:12px 40px 12px 12px;cursor:pointer}
li:active{background:#f8f9fb}
.nome::after{content:"";position:absolute;inset:0}
.mini,.ic a{position:relative;z-index:1}
.seta{position:absolute;right:12px;top:50%;transform:translateY(-50%);color:#c0c5cc;pointer-events:none}
li+li{border-top:1px solid #eef0f3}
li[hidden]{display:none}
.mini{flex:none;line-height:0;border-radius:8px}
.mini img{width:104px;height:72px;object-fit:cover;border-radius:8px;border:1px solid #e5e7eb;background:#eef0f3}
.corpo{flex:1;min-width:0}
.nome{display:flex;gap:8px;align-items:baseline;font-weight:600;line-height:1.3;padding:2px 0 8px}
.nome b{flex:none;color:#9aa1ab;font-weight:500;font-variant-numeric:tabular-nums;min-width:1.3em}
.ic{display:flex;gap:6px;flex-wrap:wrap}
.bx{display:inline-flex;align-items:center;gap:5px;height:36px;padding:0 10px;border-radius:9px;
 background:#f1f3f6;color:#374151;font-size:.8rem;font-weight:600}
.bx:active{background:#e3e7ec}
.bx.maps{background:#e8effb;color:#1a4fb4}
.bx.maps:active{background:#d6e2f7}
.vazio{display:none;text-align:center;color:#6b7280;padding:28px 0}
@media (max-width:400px){
 .w{padding-left:max(12px,env(safe-area-inset-left));padding-right:max(12px,env(safe-area-inset-right))}
 li{gap:10px;padding:10px}
 .seta{display:none}
 .mini img{width:80px;height:58px}
 .ic{gap:5px}
 .bx{padding:0 7px;gap:3px;font-size:.78rem}
}
"""

I_BUSCA = '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>'

LISTA = (CABECA + '<div class="w"><div class="topo"><div class="cab"><h1>Territórios</h1>@geral@</div>'
         '<label class="busca">' + icone(I_BUSCA, 18) +
         '<input id="q" type="search" placeholder="Buscar número ou nome" autocomplete="off" '
         'enterkeyhint="search" aria-label="Buscar território"></label></div>'
         '<ul id="lista">@itens@</ul><p class="vazio" id="vazio">Nenhum território encontrado.</p></div>'
         '<script>'
         'var q=document.getElementById("q"),li=[].slice.call(document.querySelectorAll("#lista li")),'
         'vz=document.getElementById("vazio");'
         'function n(s){return s.normalize("NFD").replace(/[\\u0300-\\u036f]/g,"").toLowerCase().trim()}'
         'q.addEventListener("input",function(){var t=n(q.value),d=/^\\d+$/.test(t),k=0;'
         'li.forEach(function(e){var ok=!t||(d?e.dataset.n.indexOf(t)==0:e.dataset.b.indexOf(t)>=0);'
         'e.hidden=!ok;if(ok)k++});vz.style.display=k?"none":"block";'
         'document.getElementById("lista").style.display=k?"":"none"});'
         '</script>@zoom@</body></html>\n')

ITEM = ('<li data-n="@slug@" data-b="@busca@">'
        '<a class="mini zoom" href="@slug@/mapa.png" data-nome="@titulo@" aria-label="Ver mapa @titulo@">'
        '<img src="@slug@/mini.jpg" alt="" width="104" height="72" loading="lazy"></a>'
        '<div class="corpo"><a class="nome" href="@slug@/mapa.html">@rotulo@</a>'
        '<div class="ic">'
        '<a class="bx maps" href="@url@" target="_blank" rel="noopener">' + icone(I_PIN, 17) + 'Maps</a>'
        '<a class="bx" href="@slug@/mapa.pdf" download="@dl@.pdf" aria-label="Baixar PDF">'
        + icone(I_BAIXAR_PDF, 17) + 'PDF</a>'
        '<a class="bx" href="@slug@/mapa.png" download="@dl@.png" aria-label="Baixar imagem">'
        + icone(I_BAIXAR_IMG, 17) + 'Imagem</a>'
        '</div></div>' + icone(I_SETA, 18).replace('<svg ', '<svg class="seta" ') + '</li>')

# Recorte da área do mapa no cartão (imagem 1725x2272).
RECORTE = (122, 206, 1604, 828)
MINI = (312, 216)  # 3x o tamanho exibido (104x72)
VERSAO_MINI = 4    # aumente para forçar refazer as miniaturas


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
    try:
        from PIL import Image
    except ImportError:
        print("aviso: instale o Pillow (pip install pillow) para gerar as miniaturas")
        return os.path.exists(mini)
    marca = f"mini v{VERSAO_MINI}".encode()
    if os.path.exists(mini) and os.path.getmtime(mini) >= os.path.getmtime(png):
        with Image.open(mini) as atual:
            if atual.info.get("comment") == marca:
                return True
    im = Image.open(png).convert("RGB")
    sx, sy = im.width / 1725, im.height / 2272
    l, t, r, b = RECORTE
    mapa = im.crop((round(l * sx), round(t * sy), round(r * sx), round(b * sy)))
    W, H = mapa.size
    # Centraliza no contorno vermelho do território, com folga, na proporção da miniatura.
    rr, gg, bb = mapa.split()
    vermelho = Image.eval(rr, lambda v: 255 if v > 170 else 0)
    vermelho = Image.composite(vermelho, Image.new("L", mapa.size), Image.eval(gg, lambda v: 255 if v < 110 else 0))
    vermelho = Image.composite(vermelho, Image.new("L", mapa.size), Image.eval(bb, lambda v: 255 if v < 110 else 0))
    caixa = vermelho.getbbox() or (0, 0, W, H)
    cx, cy = (caixa[0] + caixa[2]) / 2, (caixa[1] + caixa[3]) / 2
    prop = MINI[0] / MINI[1]
    w = max((caixa[2] - caixa[0]) * 1.15, (caixa[3] - caixa[1]) * 1.15 * prop, W * 0.35)
    w = min(w, W)
    h = w / prop
    x0 = min(max(cx - w / 2, 0), W - w)
    y0 = min(max(cy - h / 2, 0), H - h) if h <= H else (H - h) / 2
    if h > H:  # território largo: completa em cima e embaixo com a cor de fundo do mapa
        cor = max(mapa.resize((120, 50)).getcolors(6000))[1]  # cor mais comum do mapa
        fundo = Image.new("RGB", (round(w), round(h)), cor)
        fundo.paste(mapa.crop((round(x0), 0, round(x0 + w), H)), (0, round(-y0)))
        mapa = fundo
    else:
        mapa = mapa.crop((round(x0), round(y0), round(x0 + w), round(y0 + h)))
    mapa = mapa.resize(MINI, Image.LANCZOS)
    mapa.save(mini, quality=82, optimize=True, comment=marca)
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
            previa = (f'<a class="previa zoom" href="mapa.png" data-nome="{e_titulo}" aria-label="Ampliar mapa">'
                      f'<img src="mapa.png" alt="Mapa do território {e_titulo}">'
                      f'<span>{icone(I_AMPLIAR, 16)}</span></a>')
        escrever(os.path.join(pasta, "mapa.html"), preencher(
            PAGINA, titulo=e_titulo, css=CSS_PAGINA, nome=html.escape(nome),
            numero="Sem número" if slug == "isolado" else f"Território {slug}",
            url=html.escape(url), botoes="\n".join(botoes), previa=previa,
            zoom=ZOOM if tem_png else ""))

        rotulo = (f"<b>{slug}</b>" if slug != "isolado" else "<b></b>") + f"<span>{html.escape(nome)}</span>"
        busca = unicodedata.normalize("NFKD", f"{slug} {nome}").encode("ascii", "ignore").decode().lower()
        if tem_pdf and tem_png:
            gerar_mini(pasta)
            itens.append(preencher(ITEM, slug=slug, rotulo=rotulo, dl=dl, titulo=e_titulo, url=html.escape(url),
                                   busca=html.escape(busca)))
        else:
            itens.append(f'<li data-n="{slug}" data-b="{html.escape(busca)}"><div class="corpo">'
                         f'<a class="nome" href="{slug}/mapa.html">{rotulo}</a>'
                         f'<div class="ic"><a class="bx maps" href="{html.escape(url)}" target="_blank" '
                         f'rel="noopener">{icone(I_PIN, 17)}Maps</a></div></div></li>')

    url_geral = html.escape("https://www.google.com/maps/d/viewer?mid=" + MAPA_GERAL_MID)
    geral = (f'<nav class="geral" aria-label="Todos os territórios">'
             f'<a class="bx maps" href="{url_geral}" target="_blank" rel="noopener" '
             f'aria-label="Mapa com todos os territórios">{icone(I_PIN, 17)}Maps</a>')
    if os.path.exists(os.path.join(base, PDF_GERAL)):
        geral += (f'<a class="bx" href="{PDF_GERAL}" target="_blank" rel="noopener" '
                  f'aria-label="Ver PDF com todos os territórios">{icone(I_DOC, 17)}Ver PDF</a>'
                  f'<a class="bx so" href="{PDF_GERAL}" download="{PDF_GERAL_DOWNLOAD}" '
                  f'aria-label="Baixar PDF com todos os territórios">{icone(I_BAIXAR_PDF, 17)}</a>')
    geral += '</nav>'
    escrever(os.path.join(base, "index.html"),
             preencher(LISTA, titulo="Territórios", css=CSS_LISTA, itens="".join(itens), zoom=ZOOM, geral=geral))
    print(len(itens), "territórios gerados")


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "importar":
        if len(sys.argv) not in (4, 5):
            sys.exit("uso: python gerar.py importar <pasta_dos_pdfs> <pasta_das_imagens> [pdf_com_todos]")
        importar(sys.argv[2], sys.argv[3])
        if len(sys.argv) == 5:
            shutil.copyfile(sys.argv[4], os.path.join(base, PDF_GERAL))
            print("PDF com todos importado")
    gerar()
