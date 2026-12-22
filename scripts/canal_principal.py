# -*- coding: utf-8 -*-
"""
Passo 8 - Extracao do canal principal (QGIS, consola Python).

Parte da celula de saida, sobe para montante seguindo sempre a celula vizinha
com MAIOR acumulacao (area contribuinte) que drena para a celula atual, e para
na celula de cabeceira. Grava a linha num GeoPackage e junta-a ao projeto.

Usa os rasters do r.watershed (D8, acumulacao positiva):
  flowdir : 1=NE 2=N 3=NW 4=W 5=SW 6=S 7=SE 8=E (sinal negativo = sai da regiao)
  flowacc : numero de celulas a montante
"""
import math

# Direcao (valor absoluto de flowdir) -> deslocamento (linha, coluna) do destino
DIR_TO_OFFSET = {1: (-1, 1), 2: (-1, 0), 3: (-1, -1), 4: (0, -1),
                 5: (1, -1), 6: (1, 0), 7: (1, 1), 8: (0, 1)}


def trace_upstream(get_dir, get_acc, start, min_acc=1, max_steps=5_000_000):
    """Devolve a lista de celulas (linha, coluna) do canal principal.

    get_dir(r, c) / get_acc(r, c): valores da celula (ou None fora do raster).
    start: (linha, coluna) da saida.
    min_acc: para quando a melhor celula a montante tiver acumulacao < min_acc.
    """
    path = [start]
    r, c = start
    for _ in range(max_steps):
        best = None
        best_acc = -1
        for d, (dr, dc) in DIR_TO_OFFSET.items():
            nr, nc = r - dr, c - dc          # vizinho que drenaria para (r, c)
            nd = get_dir(nr, nc)
            if nd is None or nd == 0 or abs(int(nd)) != d:
                continue
            na = get_acc(nr, nc)
            if na is None:
                continue
            if na > best_acc:
                best, best_acc = (nr, nc), na
        if best is None or best_acc < min_acc:
            break
        path.append(best)
        r, c = best
    return path


# ----------------------------------------------------------------------------
# Parte QGIS (so corre dentro do QGIS)
# ----------------------------------------------------------------------------
def run(flowdir_path, flowacc_path, x, y, out_gpkg, dem_path=None,
        min_acc=10000, snap_radius_m=0, layer_name="canal_principal"):
    from osgeo import gdal, ogr, osr
    import numpy as np

    d_ds = gdal.Open(flowdir_path)
    a_ds = gdal.Open(flowacc_path)
    d_b, a_b = d_ds.GetRasterBand(1), a_ds.GetRasterBand(1)
    gt = d_ds.GetGeoTransform()
    nrow, ncol = d_ds.RasterYSize, d_ds.RasterXSize
    a_nod = a_b.GetNoDataValue()
    d_nod = d_b.GetNoDataValue()
    cs = gt[1]

    def cell_of(px, py):
        return int((py - gt[3]) / gt[5]), int((px - gt[0]) / gt[1])

    def center_of(r, c):
        return gt[0] + (c + 0.5) * gt[1], gt[3] + (r + 0.5) * gt[5]

    def read(band, r, c, nod):
        if r < 0 or c < 0 or r >= nrow or c >= ncol:
            return None
        v = band.ReadAsArray(c, r, 1, 1)[0, 0]
        if nod is not None and v == nod:
            return None
        return v

    get_dir = lambda r, c: read(d_b, r, c, d_nod)
    get_acc = lambda r, c: read(a_b, r, c, a_nod)

    r0, c0 = cell_of(x, y)

    # Snap opcional: celula de maior acumulacao num raio
    if snap_radius_m and snap_radius_m > 0:
        n = int(math.ceil(snap_radius_m / cs))
        best, best_a = (r0, c0), -1
        for rr in range(r0 - n, r0 + n + 1):
            for cc in range(c0 - n, c0 + n + 1):
                if math.hypot(rr - r0, cc - c0) * cs > snap_radius_m:
                    continue
                a = get_acc(rr, cc)
                if a is not None and a > best_a:
                    best, best_a = (rr, cc), a
        r0, c0 = best

    start_acc = get_acc(r0, c0)
    if start_acc is None:
        raise RuntimeError("A celula de saida cai fora do raster ou em nodata.")

    path = trace_upstream(get_dir, get_acc, (r0, c0), min_acc=min_acc)

    # Controlo de qualidade: a acumulacao tem de diminuir a montante
    accs = [float(get_acc(r, c)) for r, c in path]
    bad = sum(1 for i in range(1, len(accs)) if accs[i] >= accs[i - 1])

    pts = [center_of(r, c) for r, c in path]
    length = 0.0
    for (x1, y1), (x2, y2) in zip(pts[:-1], pts[1:]):
        length += math.hypot(x2 - x1, y2 - y1)

    z_out = z_head = slope = None
    if dem_path:
        dem_ds = gdal.Open(dem_path)          # manter o dataset aberto
        dem = dem_ds.GetRasterBand(1)
        dgt = dem_ds.GetGeoTransform()

        def z_at(px, py):
            col = int((px - dgt[0]) / dgt[1])
            row = int((py - dgt[3]) / dgt[5])
            return float(dem.ReadAsArray(col, row, 1, 1)[0, 0])

        z_out = z_at(*pts[0])
        z_head = z_at(*pts[-1])
        if length > 0:
            slope = (z_head - z_out) / length * 100.0   # %

    # Gravar GeoPackage
    drv = ogr.GetDriverByName("GPKG")
    import os
    if os.path.exists(out_gpkg):
        drv.DeleteDataSource(out_gpkg)
    ds = drv.CreateDataSource(out_gpkg)
    srs = osr.SpatialReference()
    srs.ImportFromEPSG(3763)
    lyr = ds.CreateLayer(layer_name, srs, ogr.wkbLineString)
    for name, typ in (("comp_m", ogr.OFTReal), ("n_celulas", ogr.OFTInteger),
                      ("acc_saida", ogr.OFTReal), ("z_saida", ogr.OFTReal),
                      ("z_cabec", ogr.OFTReal), ("decl_pc", ogr.OFTReal)):
        lyr.CreateField(ogr.FieldDefn(name, typ))
    feat = ogr.Feature(lyr.GetLayerDefn())
    line = ogr.Geometry(ogr.wkbLineString)
    for px, py in pts:
        line.AddPoint_2D(px, py)
    feat.SetGeometry(line)
    feat.SetField("comp_m", length)
    feat.SetField("n_celulas", len(path))
    feat.SetField("acc_saida", float(start_acc))
    if z_out is not None:
        feat.SetField("z_saida", z_out)
        feat.SetField("z_cabec", z_head)
        feat.SetField("decl_pc", slope)
    lyr.CreateFeature(feat)
    ds = None

    sx, sy = center_of(r0, c0)
    msg = ("Canal principal: %.0f m, %d celulas | saida ajustada X=%.1f Y=%.1f "
           "(acc=%d, ~%.2f km2) | passos sem queda de acumulacao: %d"
           % (length, len(path), sx, sy, start_acc, start_acc * cs * cs / 1e6, bad))
    if slope is not None:
        msg += " | declive medio do canal: %.2f %%" % slope
    if len(path) < 50 or bad > 0:
        msg += (" | AVISO: caminho curto ou com quedas de acumulacao; confirma a "
                "celula de saida (tem de estar em cima do rio) e a codificacao do flowdir")
    print(msg)
    return msg, path, pts


def run_in_qgis(*args, **kwargs):
    from qgis.utils import iface
    from qgis.core import QgsVectorLayer, QgsProject
    msg, path, pts = run(*args, **kwargs)
    out = args[4] if len(args) > 4 else kwargs["out_gpkg"]
    lyr = QgsVectorLayer(out, "canal_principal", "ogr")
    QgsProject.instance().addMapLayer(lyr)
    iface.messageBar().pushMessage("Canal principal", msg, duration=0)
    return msg
