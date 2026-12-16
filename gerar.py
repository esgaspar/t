#!/usr/bin/env python3
"""Gera o site dos territórios a partir de destinos.csv e dos modelos em modelos/.

Uso:
    python gerar.py
        Gera, para cada território:
          <território>/index.html  redireciona direto ao Maps (endereço dos QR codes)
          <território>/mapa.html   página com Maps, PDF e imagem
          <território>/mini.jpg    miniatura do mapa (precisa do Pillow)
        e também index.html (lista) e 404.html.

    python gerar.py importar <pasta_dos_pdfs> <pasta_das_imagens> [pdf_com_todos]
        Copia Territorio_NN_*.pdf/.png (e Territorio_Isolado.*) para
        <território>/mapa.pdf e <território>/mapa.png (e o PDF com todos para
        todos.pdf), e depois gera o site.

Depois: git add . && git commit -m "atualiza" && git push

Onde mexer:
    textos e HTML ......... modelos/*.html
    cores e layout ........ assets/estilo.css
    comportamento ......... assets/app.js
    ícones ................ assets/icones.svg
    territórios ........... destinos.csv
"""
import csv
import glob
import hashlib
import html
import os
import re
import shutil
import sys
import unicodedata

BASE = os.path.dirname(os.path.abspath(__file__))
MODELOS = os.path.join(BASE, "modelos")

# Mapa com todos os territórios (código depois de "mid=" no link do My Maps).
MAPA_GERAL_MID = "12X7I7bTLB3yP6oun1oHEYMmM9xlSnLE"

# PDF com todos os cartões, na raiz do site.
PDF_GERAL = "todos.pdf"
PDF_GERAL_DOWNLOAD = "Cartoes_Territorio_S-12-T_todos.pdf"

# Endereço do site no GitHub Pages (usado pela página 404, que vale para qualquer caminho).
RAIZ_SITE = "/t/"

# Miniaturas: recorte da área do mapa no cartão (imagem de 1725x2272).
RECORTE = (122, 206, 1604, 828)
MINI = (312, 216)  # 3x o tamanho exibido (104x72)
VERSAO_MINI = 4    # aumente para forçar refazer as miniaturas


# ---------------------------------------------------------------------------
# Modelos
#
#   {{campo}}                    valor (já escapado)
#   {{campo}} sozinho na linha   bloco de várias linhas, indentado como a linha
#   {{icone:nome}}               ícone de assets/icones.svg ({{icone:nome:classes}} p/ classes extras)
#   {{#campo}} ... {{/campo}}    trecho só incluído se o campo for verdadeiro
# ---------------------------------------------------------------------------

_cache_modelos = {}


def modelo(nome):
    if nome not in _cache_modelos:
        with open(os.path.join(MODELOS, nome), encoding="utf-8") as f:
            _cache_modelos[nome] = f.read()
    return _cache_modelos[nome]


def icone(nome, classes, raiz):
    cls = "i " + classes if classes else "i"
    return f'<svg class="{cls}" aria-hidden="true"><use href="{raiz}assets/icones.svg#{nome}"/></svg>'


def preencher(texto, dados):
    # Trechos condicionais (marcadores sozinhos na linha).
    secao = re.compile(r"^[ \t]*\{\{#(\w+)\}\}[ \t]*\n(.*?)^[ \t]*\{\{/\1\}\}[ \t]*\n", re.M | re.S)
    while secao.search(texto):
        texto = secao.sub(lambda m: m.group(2) if dados.get(m.group(1)) else "", texto)

    # Ícones.
    texto = re.sub(r"\{\{icone:([\w-]+)(?::([\w -]+))?\}\}",
                   lambda m: icone(m.group(1), m.group(2), dados.get("raiz", "")), texto)

    # Blocos: campo sozinho na linha recebe a indentação da linha; vazio some.
    def bloco(m):
        recuo, valor = m.group(1), str(dados[m.group(2)]).strip("\n")
        if not valor:
            return ""
        return "\n".join(recuo + linha if linha else "" for linha in valor.split("\n")) + "\n"
    texto = re.sub(r"^([ \t]*)\{\{(\w+)\}\}[ \t]*\n", bloco, texto, flags=re.M)

    # Valores no meio da linha.
    return re.sub(r"\{\{(\w+)\}\}", lambda m: str(dados[m.group(1)]), texto)


def versao(caminho):
    """Hash curto do arquivo, para o navegador baixar de novo quando ele mudar."""
    with open(os.path.join(BASE, caminho), "rb") as f:
        return hashlib.sha1(f.read()).hexdigest()[:8]


def pagina(conteudo, titulo, raiz, cabeca_extra="", atributos_body="", fontes=True):
    return preencher(modelo("base.html"), {
        "titulo": titulo,
        "raiz": raiz,
        "cabeca_extra": cabeca_extra,
        "atributos_body": atributos_body,
        "fontes": fontes,
        "conteudo": conteudo,
        "v_css": versao("assets/estilo.css"),
        "v_js": versao("assets/app.js"),
    })


def escrever(caminho, texto):
    with open(caminho, "w", encoding="utf-8", newline="\n") as f:
        f.write(texto)


# ---------------------------------------------------------------------------
# Dados
# ---------------------------------------------------------------------------

def ler_destinos():
    with open(os.path.join(BASE, "destinos.csv"), encoding="utf-8") as f:
        return [{k: v.strip() for k, v in linha.items()} for linha in csv.DictReader(f, delimiter=";")]


def sem_acento(texto):
    return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()


def nome_arquivo(slug, nome):
    """Nome sugerido no download: Territorio_04_Sao_Lucas_2."""
    if slug == "isolado":
        return "Territorio_Isolado"
    limpo = re.sub(r"[^A-Za-z0-9]+", "_", sem_acento(nome)).strip("_")
    return f"Territorio_{int(slug):02d}_{limpo}"


def url_maps(mid):
    return "https://www.google.com/maps/d/viewer?mid=" + mid


# ---------------------------------------------------------------------------
# Importação dos PDFs e imagens
# ---------------------------------------------------------------------------

def slug_do_arquivo(caminho):
    nome = os.path.basename(caminho)
    if re.match(r"Territorio_Isolado\.", nome, re.I):
        return "isolado"
    m = re.match(r"Territorio_(\d+)_", nome, re.I)
    return str(int(m.group(1))) if m else None


def importar(pasta_pdf, pasta_img, pdf_com_todos=None):
    validos = {linha["territorio"] for linha in ler_destinos()}
    for pasta, ext in ((pasta_pdf, "pdf"), (pasta_img, "png")):
        n = 0
        for arq in sorted(glob.glob(os.path.join(pasta, "*." + ext))):
            slug = slug_do_arquivo(arq)
            if slug not in validos:
                print("ignorado:", os.path.basename(arq))
                continue
            os.makedirs(os.path.join(BASE, slug), exist_ok=True)
            shutil.copyfile(arq, os.path.join(BASE, slug, "mapa." + ext))
            n += 1
        print(n, ext.upper(), "importados")
    if pdf_com_todos:
        shutil.copyfile(pdf_com_todos, os.path.join(BASE, PDF_GERAL))
        print("PDF com todos importado")


# ---------------------------------------------------------------------------
# Miniaturas
# ---------------------------------------------------------------------------

def gerar_mini(pasta):
    """Cria mini.jpg a partir de mapa.png, centrada no contorno vermelho do território."""
    png, mini = os.path.join(pasta, "mapa.png"), os.path.join(pasta, "mini.jpg")
    try:
        from PIL import Image
    except ImportError:
        print("aviso: instale o Pillow (pip install pillow) para gerar as miniaturas")
        return

    marca = f"mini v{VERSAO_MINI}".encode()
    if os.path.exists(mini) and os.path.getmtime(mini) >= os.path.getmtime(png):
        with Image.open(mini) as atual:
            if atual.info.get("comment") == marca:
                return

    im = Image.open(png).convert("RGB")
    sx, sy = im.width / 1725, im.height / 2272
    esq, topo, dir_, base = RECORTE
    mapa = im.crop((round(esq * sx), round(topo * sy), round(dir_ * sx), round(base * sy)))
    W, H = mapa.size

    # Caixa do contorno vermelho.
    r, g, b = mapa.split()
    nada = Image.new("L", mapa.size)
    vermelho = Image.eval(r, lambda v: 255 if v > 170 else 0)
    vermelho = Image.composite(vermelho, nada, Image.eval(g, lambda v: 255 if v < 110 else 0))
    vermelho = Image.composite(vermelho, nada, Image.eval(b, lambda v: 255 if v < 110 else 0))
    caixa = vermelho.getbbox() or (0, 0, W, H)

    # Recorte com folga, na proporção da miniatura.
    cx, cy = (caixa[0] + caixa[2]) / 2, (caixa[1] + caixa[3]) / 2
    prop = MINI[0] / MINI[1]
    w = max((caixa[2] - caixa[0]) * 1.15, (caixa[3] - caixa[1]) * 1.15 * prop, W * 0.35)
    w = min(w, W)
    h = w / prop
    x0 = min(max(cx - w / 2, 0), W - w)
    if h > H:
        # Território largo: completa em cima e embaixo com a cor mais comum do mapa.
        cor = max(mapa.resize((120, 50)).getcolors(6000))[1]
        fundo = Image.new("RGB", (round(w), round(h)), cor)
        fundo.paste(mapa.crop((round(x0), 0, round(x0 + w), H)), (0, round((h - H) / 2)))
        mapa = fundo
    else:
        y0 = min(max(cy - h / 2, 0), H - h)
        mapa = mapa.crop((round(x0), round(y0), round(x0 + w), round(y0 + h)))

    mapa.resize(MINI, Image.LANCZOS).save(mini, quality=82, optimize=True, comment=marca)


# ---------------------------------------------------------------------------
# Páginas
# ---------------------------------------------------------------------------

def gerar():
    zoom_raiz = preencher(modelo("zoom.html"), {"raiz": ""})
    zoom_pasta = preencher(modelo("zoom.html"), {"raiz": "../"})
    itens = []

    for linha in ler_destinos():
        slug, nome, mid = linha["territorio"], linha["nome"], linha["mid_do_my_maps"]
        pasta = os.path.join(BASE, slug)
        os.makedirs(pasta, exist_ok=True)

        titulo = nome if slug == "isolado" else f"{slug} - {nome}"
        tem_pdf = os.path.exists(os.path.join(pasta, "mapa.pdf"))
        tem_png = os.path.exists(os.path.join(pasta, "mapa.png"))
        if tem_png:
            gerar_mini(pasta)

        dados = {
            "raiz": "../",
            "slug": slug,
            "nome": html.escape(nome),
            "titulo": html.escape(titulo),
            "numero": "" if slug == "isolado" else slug,
            "url_maps": html.escape(url_maps(mid)),
            "arquivo": nome_arquivo(slug, nome),
            "busca": html.escape(sem_acento(f"{slug} {nome}").lower()),
            "tem_pdf": tem_pdf,
            "tem_png": tem_png,
            "tem_arquivos": tem_pdf and tem_png,
        }

        # Redirecionamento (QR code): sem fontes externas, para abrir o mais rápido possível.
        escrever(os.path.join(pasta, "index.html"), pagina(
            preencher(modelo("redirecionar.html"), dados), dados["titulo"], "../",
            cabeca_extra=(f'<meta http-equiv="refresh" content="0; url={dados["url_maps"]}">\n'
                          f'<link rel="canonical" href="{dados["url_maps"]}">'),
            atributos_body=f' data-destino="{dados["url_maps"]}"',
            fontes=False))

        # Página do território.
        escrever(os.path.join(pasta, "mapa.html"), pagina(
            preencher(modelo("territorio.html"), dict(
                dados, numero="Sem número" if slug == "isolado" else f"Território {slug}", zoom=zoom_pasta)),
            dados["titulo"], "../"))

        # Linha da lista.
        itens.append(preencher(modelo("item.html"), dict(dados, raiz="")))

    # Lista (página inicial).
    tem_pdf_geral = os.path.exists(os.path.join(BASE, PDF_GERAL))
    escrever(os.path.join(BASE, "index.html"), pagina(
        preencher(modelo("lista.html"), {
            "raiz": "",
            "url_geral": html.escape(url_maps(MAPA_GERAL_MID)),
            "pdf_geral": PDF_GERAL if tem_pdf_geral else "",
            "pdf_geral_download": PDF_GERAL_DOWNLOAD,
            "itens": "\n".join(i.rstrip("\n") for i in itens),
            "zoom": zoom_raiz,
        }),
        "Territórios", ""))

    # Página não encontrada (vale para qualquer caminho, por isso usa endereço absoluto).
    escrever(os.path.join(BASE, "404.html"), pagina(
        preencher(modelo("404.html"), {"raiz": RAIZ_SITE}), "Não encontrado", RAIZ_SITE))

    print(len(itens), "territórios gerados")


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "importar":
        if len(sys.argv) not in (4, 5):
            sys.exit("uso: python gerar.py importar <pasta_dos_pdfs> <pasta_das_imagens> [pdf_com_todos]")
        importar(*sys.argv[2:])
    gerar()
