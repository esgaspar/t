#!/usr/bin/env python3
"""Copia os cartões gerados para public/mapas/<id>/.

Uso:
    python scripts/importar.py <pasta_dos_pdfs> <pasta_das_imagens> [pdf_com_todos]

Os arquivos precisam se chamar Territorio_NN_<nome>.pdf / .png (ou Territorio_Isolado.*).
Só copia territórios que existem em public/territorios.json.
O PDF com todos vai para public/mapas/todos.pdf.
"""
import glob
import json
import os
import re
import shutil
import sys

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public")


def id_do_arquivo(caminho):
    nome = os.path.basename(caminho)
    if re.match(r"Territorio_Isolado\.", nome, re.I):
        return "isolado"
    m = re.match(r"Territorio_(\d+)_", nome, re.I)
    return str(int(m.group(1))) if m else None


def main():
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)

    with open(os.path.join(RAIZ, "territorios.json"), encoding="utf-8") as f:
        ids = {t["id"] for t in json.load(f)["territorios"]}

    for pasta, ext in ((sys.argv[1], "pdf"), (sys.argv[2], "png")):
        copiados = 0
        for arquivo in sorted(glob.glob(os.path.join(pasta, "*." + ext))):
            ident = id_do_arquivo(arquivo)
            if ident not in ids:
                print("ignorado:", os.path.basename(arquivo))
                continue
            destino = os.path.join(RAIZ, "mapas", ident)
            os.makedirs(destino, exist_ok=True)
            shutil.copyfile(arquivo, os.path.join(destino, "mapa." + ext))
            copiados += 1
        print(f"{copiados} {ext.upper()} copiado(s)")

    if len(sys.argv) == 4:
        shutil.copyfile(sys.argv[3], os.path.join(RAIZ, "mapas", "todos.pdf"))
        print("PDF com todos copiado")


if __name__ == "__main__":
    main()
