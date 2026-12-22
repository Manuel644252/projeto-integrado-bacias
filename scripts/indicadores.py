# -*- coding: utf-8 -*-
"""
Passo 9 - Indicadores morfometricos de uma bacia (QGIS, consola Python).

Entradas (todas na MESMA grelha de 5 m):
  basin   : mascara da bacia (r.water.outlet), 1 dentro / nodata fora
  dem     : MDT preenchido (5m_fill)
  streams : rede (r.stream.extract), ids unicos por troco
  strahler: raster de Strahler (SAGA)
  flowdir : direcao D8 do r.watershed (1=NE 2=N 3=NW 4=W 5=SW 6=S 7=SE 8=E)
  canal   : GeoPackage do canal principal (canal_principal.py)
"""
import math, csv, os
import numpy as np

DIR_TO_OFFSET = {1: (-1, 1), 2: (-1, 0), 3: (-1, -1), 4: (0, -1),
                 5: (1, -1), 6: (1, 0), 7: (1, 1), 8: (0, 1)}


def network_strahler(streams, st, flowdir):
    """Ordem de Strahler de cada troco (id) usando SO a rede extraida.
    Um troco drena para o troco que contem a celula a jusante (pela flowdir)."""
    nr, nc = streams.shape
    rr, cc = np.nonzero(st)
    fd = np.abs(flowdir[rr, cc])
    edges = set()
    for code, (dr, dc) in DIR_TO_OFFSET.items():
        sel = fd == code
        r2, c2 = rr[sel] + dr, cc[sel] + dc
        ok = (r2 >= 0) & (r2 < nr) & (c2 >= 0) & (c2 < nc)
        a = streams[rr[sel][ok], cc[sel][ok]]
        b = streams[r2[ok], c2[ok]]
        diff = (b > 0) & (a != b)
        edges.update(zip(a[diff].tolist(), b[diff].tolist()))
    segs = set(np.unique(streams[st]).tolist())
    down = {}
    for a, b in edges:
        down.setdefault(a, set()).add(b)
    ups = {sid: [] for sid in segs}
    for a, bs in down.items():
        b = max(bs, key=lambda x: 0)  # um so destino por troco
        if len(bs) == 1 and b in ups and a in segs:
            ups[b].append(a)
    order, pending = {}, {sid: len(u) for sid, u in ups.items()}
    queue = [sid for sid, n_ in pending.items() if n_ == 0]
    downstream = {a: next(iter(bs)) for a, bs in down.items() if len(bs) == 1}
    while queue:
        sid = queue.pop()
        if not ups[sid]:
            order[sid] = 1
        else:
            o = [order[u] for u in ups[sid]]
            mx = max(o)
            order[sid] = mx + 1 if o.count(mx) >= 2 else mx
        d = downstream.get(sid)
        if d in pending:
            pending[d] -= 1
            if pending[d] == 0:
                queue.append(d)
    return order, len(segs) - len(order)   # (ordens, troços por resolver)


def compute(mask, dem, streams, strahler, flowdir, cs, canal, lb_mode="dist_max",
            p_simpl=None, outlet_xy=None, cell_xy=None):
    """Calcula os indicadores. Arrays 2D com a mesma forma.
    mask: bool; dem: float (nan = sem dados); streams/strahler/flowdir: int.
    canal: dict com Lc, Hsource, Houtlet, sinuosidade (opcional).
    cell_xy(rows, cols) -> (x, y) centros; outlet_xy: (x, y) da saida.
    """
    A = mask.sum() * cs * cs                                   # m2
    # perimetro "em escada" (soma das faces expostas)
    m = np.pad(mask, 1)
    exposed = ((m[1:-1, 1:-1] & ~m[:-2, 1:-1]).sum() + (m[1:-1, 1:-1] & ~m[2:, 1:-1]).sum()
               + (m[1:-1, 1:-1] & ~m[1:-1, :-2]).sum() + (m[1:-1, 1:-1] & ~m[1:-1, 2:]).sum())
    P_raw = exposed * cs
    P = p_simpl if p_simpl else P_raw

    # Relevo
    z = np.where(mask, dem, np.nan)
    Hmax, Hmin, Hmean = np.nanmax(z), np.nanmin(z), np.nanmean(z)
    H = Hmax - Hmin
    HI = (Hmean - Hmin) / (Hmax - Hmin) if H > 0 else float("nan")

    # Declive medio da bacia (diferencas centrais), em %
    dz_dy, dz_dx = np.gradient(np.where(np.isnan(dem), np.nanmean(z), dem), cs)
    slope_pc = np.hypot(dz_dx, dz_dy) * 100.0
    S_mean_pc = float(np.nanmean(np.where(mask, slope_pc, np.nan)))
    S_mean_deg = float(np.nanmean(np.where(mask, np.degrees(np.arctan(slope_pc / 100.0)), np.nan)))

    # Rede dentro da bacia
    st = mask & (streams > 0)
    ids = streams[st]
    N = int(np.unique(ids).size)
    # Ltotal: soma dos passos entre celulas da rede (a jusante pela flowdir)
    Ltotal = 0.0
    nr, nc = streams.shape
    rr, cc = np.nonzero(st)
    fd = np.abs(flowdir[rr, cc])
    for code, (dr, dc) in DIR_TO_OFFSET.items():
        sel = fd == code
        r2, c2 = rr[sel] + dr, cc[sel] + dc
        ok = (r2 >= 0) & (r2 < nr) & (c2 >= 0) & (c2 < nc)
        ok[ok] = st[r2[ok], c2[ok]]
        Ltotal += ok.sum() * cs * math.hypot(dr, dc)
    # Strahler calculado so sobre a rede extraida (topologia dos trocos)
    order, unresolved = network_strahler(streams, st, flowdir)
    Nu = {}
    for o in order.values():
        Nu[o] = Nu.get(o, 0) + 1
    # so para comparacao: ordens do raster SAGA nas celulas da rede
    saga_min, saga_max = int(strahler[st].min()), int(strahler[st].max())
    omax = max(Nu) if Nu else 0
    rb = [Nu.get(u, 0) / Nu[u + 1] for u in range(1, omax) if Nu.get(u + 1, 0) > 0]
    Rb = float(np.mean(rb)) if rb else float("nan")

    # Comprimento da bacia
    Lc = canal["Lc"]
    if lb_mode == "canal":
        Lb = Lc
    else:  # distancia maxima da saida a uma celula da bacia
        rows, cols = np.nonzero(mask)
        x, y = cell_xy(rows, cols)
        Lb = float(np.max(np.hypot(x - outlet_xy[0], y - outlet_xy[1])))

    Dd = Ltotal / A
    Fs = N / A
    out = {
        "A_km2": A / 1e6, "P_m": P, "P_escada_m": P_raw, "Lb_m": Lb,
        "Ltotal_m": Ltotal, "N_troços": N, "ordem_max": omax,
        "Re": 2 * math.sqrt(A / math.pi) / Lb,
        "Rc": 4 * math.pi * A / P ** 2,
        "Ff": A / Lb ** 2,
        "Dd_m_por_m2": Dd, "Dd_km_por_km2": Dd * 1000.0,
        "Fs_por_m2": Fs, "Fs_por_km2": Fs * 1e6,
        "Rb": Rb, "trocos_sem_ordem": unresolved,
        "SAGA_ordem_min_na_rede": saga_min, "SAGA_ordem_max_na_rede": saga_max,
        "T_por_m": N / P,
        "Rh": H / Lb,
        "Rn": Dd * H,
        "S_media_bacia_pc": S_mean_pc, "S_media_bacia_graus": S_mean_deg,
        "HI": HI, "Hmax": Hmax, "Hmin": Hmin, "Hmean": Hmean, "H": H,
        "Sc": (canal["Hsource"] - canal["Houtlet"]) / Lc,
        "Cc": P / (2 * math.sqrt(math.pi * A)),
        "Lo_m": 1 / (2 * Dd),
        "C_m2_por_m": 1 / Dd,
        "If": Dd * Fs,
        # versoes em unidades usuais (km, km2)
        "T_por_km": N / (P / 1000.0),
        "Lo_km": 1 / (2 * Dd * 1000.0),
        "C_km": 1 / (Dd * 1000.0),
        "If_km": (Dd * 1000.0) * (Fs * 1e6),
        "Lc_m": Lc,
    }
    if "sinuosidade" in canal:
        out["sinuosidade"] = canal["sinuosidade"]
    for u in sorted(Nu):
        out["N_ordem_%d" % u] = Nu[u]
    return out


# ----------------------------------------------------------------------------
# Parte QGIS
# ----------------------------------------------------------------------------
def run(basin_path, dem_path, streams_path, strahler_path, flowdir_path, canal_gpkg,
        out_csv, nome="Bacia", lb_mode="dist_max", simplify_m=None):
    from osgeo import gdal, ogr
    ds = {k: gdal.Open(p) for k, p in dict(basin=basin_path, dem=dem_path, streams=streams_path,
                                            strahler=strahler_path, flowdir=flowdir_path).items()}
    ref = ds["basin"]
    gt = ref.GetGeoTransform()
    for k, d in ds.items():
        if d.GetGeoTransform() != gt or (d.RasterXSize, d.RasterYSize) != (ref.RasterXSize, ref.RasterYSize):
            raise RuntimeError("O raster '%s' nao esta na mesma grelha da mascara da bacia." % k)
    cs = gt[1]

    def read(k, win=None):
        b = ds[k].GetRasterBand(1)
        arr = b.ReadAsArray(*win) if win else b.ReadAsArray()
        nod = b.GetNoDataValue()
        return arr, nod

    bm, bnod = read("basin")
    m = (bm == 1) if bnod is None else ((bm != bnod) & (bm > 0))
    rows, cols = np.nonzero(m)
    r0, r1, c0, c1 = rows.min(), rows.max() + 1, cols.min(), cols.max() + 1
    win = (int(c0), int(r0), int(c1 - c0), int(r1 - r0))
    mask = m[r0:r1, c0:c1]

    def sub(k, as_float=False):
        a, nod = read(k, win)
        if as_float:
            a = a.astype("float64")
            if nod is not None:
                a[a == nod] = np.nan
            return a
        a = a.astype("int64")
        if nod is not None:
            a[a == int(nod)] = 0
        return a

    dem = sub("dem", True)
    streams, strahler, flowdir = sub("streams"), sub("strahler"), sub("flowdir")
    streams[streams < 0] = 0

    # Canal principal (gpkg)
    cds = ogr.Open(canal_gpkg)
    lyr = cds.GetLayer(0)
    f = lyr.GetNextFeature()
    geom = f.GetGeometryRef()
    p0, p1 = geom.GetPoint_2D(0), geom.GetPoint_2D(geom.GetPointCount() - 1)
    Lc = f.GetField("comp_m")
    straight = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    canal = dict(Lc=Lc, Hsource=f.GetField("z_cabec"), Houtlet=f.GetField("z_saida"),
                 sinuosidade=Lc / straight if straight > 0 else float("nan"))

    # Perimetro simplificado (poligono da mascara)
    p_simpl = None
    try:
        drv = ogr.GetDriverByName("Memory")
        mem = drv.CreateDataSource("x")
        pl = mem.CreateLayer("p", srs=None, geom_type=ogr.wkbPolygon)
        pl.CreateField(ogr.FieldDefn("DN", ogr.OFTInteger))
        band = ref.GetRasterBand(1)
        gdal.Polygonize(band, band.GetMaskBand(), pl, 0)
        biggest = None
        for feat in pl:
            g = feat.GetGeometryRef()
            if feat.GetField("DN") == 1 and (biggest is None or g.Area() > biggest.Area()):
                biggest = g.Clone()
        if biggest is not None:
            tol = simplify_m or cs * 2
            p_simpl = biggest.Simplify(tol).Boundary().Length()
    except Exception as e:
        print("Aviso: perimetro simplificado nao calculado (%s); uso o perimetro em escada." % e)

    def cell_xy(rr, cc):
        return gt[0] + (cc + c0 + 0.5) * gt[1], gt[3] + (rr + r0 + 0.5) * gt[5]

    res = compute(mask, dem, streams, strahler, flowdir, cs, canal, lb_mode=lb_mode,
                  p_simpl=p_simpl, outlet_xy=p0, cell_xy=cell_xy)

    with open(out_csv, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["bacia", nome])
        for k, v in res.items():
            w.writerow([k, ("%.6g" % v) if isinstance(v, float) else v])
    msg = "Indicadores de %s: A=%.1f km2, Lb=%.1f km, Dd=%.2f km/km2, Fs=%.2f /km2 -> %s" % (
        nome, res["A_km2"], res["Lb_m"] / 1000, res["Dd_km_por_km2"], res["Fs_por_km2"], out_csv)
    print(msg)
    for k, v in res.items():
        print("  %-22s %s" % (k, ("%.6g" % v) if isinstance(v, float) else v))
    return res, msg


def run_in_qgis(*args, **kwargs):
    from qgis.utils import iface
    res, msg = run(*args, **kwargs)
    iface.messageBar().pushMessage("Indicadores", msg, duration=0)
    return res
