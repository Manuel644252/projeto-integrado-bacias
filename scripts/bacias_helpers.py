# -*- coding: utf-8 -*-
"""
Auxiliar para correr o passo 8 (canal principal) e o passo 9 (indicadores)
em qualquer bacia, sem escrever caminhos nem coordenadas.

Pre-requisitos por bacia (nomes das camadas no projeto, qualquer maiusculas):
  <Bacia>_5m_fill, <Bacia>_flowdir, <Bacia>_flowacc, <Bacia>_streams,
  <Bacia>_strahler  e, para o passo 9, <Bacia>_bacia (r.water.outlet).

Uso na consola Python do QGIS (depois de carregar este ficheiro):
  canal("Nelas")        -> passo 8 + imprime as coordenadas para o r.water.outlet
  indic("Nelas")        -> passo 9 (grava <Bacia>_indicadores.csv)
  juntar()              -> junta todos os CSV numa so tabela
"""
import os, csv

# >>> Pasta onde estao canal_principal.py e indicadores.py <<<
BASE = r"C:\Users\manue\OneDrive\Desktop\ESCOLA\ProjetoIntegradoBacias"

# Saidas (ETRS89 / TM06: M = este, P = norte), tabela do professor
COORDS = {
    "Albernoa": (14821, -201544),
    "Amieira": (50657, -151739),
    "Cidadelhe": (86949, 138951),
    "Monforte": (59476, -67861),
    "Monte_dos_fortes": (45149, -258128),
    "Nelas": (26286, 92733),
    "Ponte_Agueda": (-26665, 100285),
    "Ponte_Pomar": (-31259, -120848),
    "Torrao_Alentejo": (-8407, -151969),
    "Vascao": (48984, -238369),
}


def _load(fname):
    ns = {"__name__": fname}
    with open(os.path.join(BASE, fname), encoding="utf-8") as fh:
        exec(compile(fh.read(), fname, "exec"), ns)
    return ns


_canal_mod = _load("canal_principal.py")
_ind_mod = _load("indicadores.py")


def _src(nome, sufixo):
    from qgis.core import QgsProject
    alvo = ("%s_%s" % (nome, sufixo)).lower()
    for lyr in QgsProject.instance().mapLayers().values():
        if lyr.name().lower() == alvo:
            return lyr.source()
    raise RuntimeError("Nao encontro a camada '%s_%s' no projeto." % (nome, sufixo))


def _chave(nome):
    for k in COORDS:
        if k.lower() == nome.lower():
            return k
    raise KeyError("Bacia '%s' nao esta na tabela. Opcoes: %s" % (nome, ", ".join(COORDS)))


def canal(nome, raio=100, min_acc=10000):
    from qgis.utils import iface
    from qgis.core import QgsVectorLayer, QgsProject
    nome = _chave(nome)
    x, y = COORDS[nome]
    fd = _src(nome, "flowdir")
    pasta = os.path.dirname(fd)
    gpkg = os.path.join(pasta, nome + "_canal_principal.gpkg")
    msg, path, pts = _canal_mod["run"](fd, _src(nome, "flowacc"), x, y, gpkg,
                                       dem_path=_src(nome, "5m_fill"),
                                       min_acc=min_acc, snap_radius_m=raio)
    lyr = QgsVectorLayer(gpkg, nome + "_canal_principal", "ogr")
    QgsProject.instance().addMapLayer(lyr)
    sx, sy = pts[0]
    coord = "%.1f,%.1f [EPSG:3763]" % (sx, sy)
    msg += " | r.water.outlet: %s" % coord
    iface.messageBar().pushMessage("Canal " + nome, msg, duration=0)
    print("\n>>> No r.water.outlet usa estas coordenadas da saida: %s" % coord)
    return coord


def indic(nome, lb_mode="dist_max"):
    from qgis.utils import iface
    nome = _chave(nome)
    fd = _src(nome, "flowdir")
    pasta = os.path.dirname(fd)
    res, msg = _ind_mod["run"](
        _src(nome, "bacia"), _src(nome, "5m_fill"), _src(nome, "streams"),
        _src(nome, "strahler"), fd,
        os.path.join(pasta, nome + "_canal_principal.gpkg"),
        os.path.join(pasta, nome + "_indicadores.csv"), nome=nome, lb_mode=lb_mode)
    iface.messageBar().pushMessage("Indicadores " + nome, msg, duration=0)
    return res


def juntar(saida=None):
    """Junta os CSV de todas as bacias numa tabela (indicadores nas linhas)."""
    tabelas, ordem = {}, []
    for nome in COORDS:
        try:
            pasta = os.path.dirname(_src(nome, "flowdir"))
        except RuntimeError:
            continue
        f = os.path.join(pasta, nome + "_indicadores.csv")
        if not os.path.exists(f):
            continue
        with open(f, encoding="utf-8-sig") as fh:
            d = {r[0]: r[1] for r in csv.reader(fh, delimiter=";") if len(r) >= 2 and r[0] != "bacia"}
        tabelas[nome] = d
        for k in d:
            if k not in ordem:
                ordem.append(k)
    if not tabelas:
        raise RuntimeError("Nao encontrei nenhum *_indicadores.csv.")
    saida = saida or os.path.join(BASE, "indicadores_todas.csv")
    with open(saida, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["indicador"] + list(tabelas))
        for k in ordem:
            w.writerow([k] + [tabelas[n].get(k, "") for n in tabelas])
    print("Tabela com %d bacias gravada em %s" % (len(tabelas), saida))
    return saida
