#!/usr/bin/env python3
"""Gera public/mapas/<id>/mini.jpg a partir de mapa.png, para cada território de public/territorios.json.

A miniatura é recortada da área do mapa no cartão S-12-T e centrada no contorno
vermelho do território. Só refaz quando a imagem muda.

Uso: python scripts/miniaturas.py      (precisa do Pillow: pip install pillow)
"""
import json
import os
import sys

try:
    from PIL import Image
except ImportError:
    sys.exit("Instale o Pillow: pip install pillow")

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public")

# Área do mapa no cartão (imagem de 1725x2272).
RECORTE = (122, 206, 1604, 828)
# 3x o tamanho exibido na lista (104x72).
TAMANHO = (312, 216)
# Aumente para forçar refazer todas as miniaturas.
VERSAO = 4


def caixa_do_contorno_vermelho(mapa):
    r, g, b = mapa.split()
    nada = Image.new("L", mapa.size)
    vermelho = Image.eval(r, lambda v: 255 if v > 170 else 0)
    vermelho = Image.composite(vermelho, nada, Image.eval(g, lambda v: 255 if v < 110 else 0))
    vermelho = Image.composite(vermelho, nada, Image.eval(b, lambda v: 255 if v < 110 else 0))
    return vermelho.getbbox() or (0, 0, *mapa.size)


def gerar(png, mini):
    im = Image.open(png).convert("RGB")
    sx, sy = im.width / 1725, im.height / 2272
    esq, topo, dir_, base = RECORTE
    mapa = im.crop((round(esq * sx), round(topo * sy), round(dir_ * sx), round(base * sy)))
    W, H = mapa.size

    caixa = caixa_do_contorno_vermelho(mapa)
    cx, cy = (caixa[0] + caixa[2]) / 2, (caixa[1] + caixa[3]) / 2
    proporcao = TAMANHO[0] / TAMANHO[1]

    # Largura com folga em volta do território, na proporção da miniatura.
    w = max((caixa[2] - caixa[0]) * 1.15, (caixa[3] - caixa[1]) * 1.15 * proporcao, W * 0.35)
    w = min(w, W)
    h = w / proporcao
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

    mapa.resize(TAMANHO, Image.LANCZOS).save(mini, quality=82, optimize=True, comment=f"mini v{VERSAO}".encode())


def atualizada(png, mini):
    if not os.path.exists(mini) or os.path.getmtime(mini) < os.path.getmtime(png):
        return False
    with Image.open(mini) as atual:
        return atual.info.get("comment") == f"mini v{VERSAO}".encode()


def main():
    with open(os.path.join(RAIZ, "territorios.json"), encoding="utf-8") as f:
        territorios = json.load(f)["territorios"]

    feitas = 0
    for t in territorios:
        pasta = os.path.join(RAIZ, "mapas", t["id"])
        png = os.path.join(RAIZ, t.get("imagem") or os.path.join("mapas", t["id"], "mapa.png"))
        mini = os.path.join(pasta, "mini.jpg")
        if not os.path.exists(png):
            print(f"aviso: território {t['id']}: sem imagem ({os.path.relpath(png, RAIZ)})")
            continue
        if not atualizada(png, mini):
            os.makedirs(pasta, exist_ok=True)
            gerar(png, mini)
            feitas += 1

    print(f"{feitas} miniatura(s) gerada(s), {len(territorios)} território(s).")


if __name__ == "__main__":
    main()
