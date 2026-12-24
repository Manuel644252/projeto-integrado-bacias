"""Junta os <Bacia>_indicadores.csv de resultados/ numa tabela com uma bacia por linha.

Uso (terminal, na raiz do repositorio):  python scripts/juntar_indicadores.py
Escreve resultados/indicadores_todas.csv (separador ';', UTF-8 com BOM).
"""
import csv, glob, os

AQUI = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(AQUI, "..", "resultados")
ORDEM = ["Monforte", "Amieira", "Nelas", "Cidadelhe", "Albernoa", "Monte_dos_fortes",
         "Vascao", "Ponte_Pomar", "Ponte_Agueda", "Torrao_Alentejo"]


def ler(caminho):
    with open(caminho, encoding="utf-8-sig") as fh:
        return {r[0]: r[1] for r in csv.reader(fh, delimiter=";") if len(r) >= 2}


def chave(nome):
    n = nome.lower()
    for i, o in enumerate(ORDEM):
        if o.lower() == n:
            return (i, nome)
    return (len(ORDEM), nome)


dados = {}
for f in glob.glob(os.path.join(RES, "*_indicadores.csv")):
    d = ler(f)
    nome = d.pop("bacia", os.path.basename(f).replace("_indicadores.csv", ""))
    dados[nome] = d

if not dados:
    raise SystemExit("Nao encontrei nenhum *_indicadores.csv em resultados/")

bacias = sorted(dados, key=chave)
cols = []
for b in bacias:
    for k in dados[b]:
        if k not in cols:
            cols.append(k)

saida = os.path.join(RES, "indicadores_todas.csv")
with open(saida, "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh, delimiter=";")
    w.writerow(["bacia"] + cols)
    for b in bacias:
        w.writerow([b] + [dados[b].get(k, "") for k in cols])
print("%d bacias, %d indicadores -> %s" % (len(bacias), len(cols), saida))
