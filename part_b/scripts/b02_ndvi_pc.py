"""Part B, recomputed without Earth Engine: growing-season NDVI for the Sokoto-Rima basin and its correlation
with rainfall, raw, detrended and year to year.

NDVI: MODIS Terra MOD13Q1 v6.1 (250 m, 16-day; Didan, 2021) from Microsoft Planetary Computer, tile h18v07,
which contains the whole basin. The tile is read at its full 250 m resolution in a window around the basin, and each
pixel is screened before any averaging: pixel reliability 0 (good) or 1 (marginal), NDVI fill (-3000) dropped.
(Until November 2026 the tile was read at 1 km from the files' overviews, which averaged NDVI before masking, so
fill and cloudy pixels entered the means; the method of research/audit-2026-11-16/reproduction/r03_modis.py
is now used here.) Growing season: the composites starting in July-October; years
2001-2024 (2000 is partial). Basin: HydroBASINS unit 1040760290, as in Part B.
Rainfall: annual basin totals from part_b/data/rain_spi.json (CHIRPS v2.0).

Why detrend: both rainfall and NDVI rose over the period (Sahel recovery and re-greening), and a shared trend
alone produces a correlation. A linear trend is removed from each series, and year-to-year differences are
tested as a second check.

Output: part_b/data/ndvi.json
"""
import json, os
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import time
import rasterio
from rasterio import features
from rasterio.windows import Window, from_bounds
from shapely.geometry import shape, mapping
from shapely.ops import transform as shp_transform
from pyproj import Transformer
from scipy import stats
from scipy.signal import detrend
import pystac_client, planetary_computer as pc

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
YEARS = range(2001, 2025)
cat = pystac_client.Client.open("https://planetarycomputer.microsoft.com/api/stac/v1", modifier=pc.sign_inplace)
basin = shape([f for f in json.load(open(os.path.join(ROOT, "part_c", "data", "domains.geojson")))["features"]
               if f["properties"]["id"] == "sokoto_rima"][0]["geometry"])
_mask, _win = {}, {}


def window_arrays(item, key, geom_ll):
    """NDVI and pixel reliability at full 250 m in a window around geom_ll (lon/lat), with the window's transform
    and the geometry in the tile's projection. Retries with a fresh signature on network errors."""
    for attempt in range(4):
        try:
            item = pc.sign(item)
            with rasterio.open(item.assets["250m_16_days_NDVI"].href) as src:
                if key not in _win:
                    g = shp_transform(Transformer.from_crs("EPSG:4326", src.crs, always_xy=True).transform, geom_ll)
                    win = from_bounds(*g.bounds, transform=src.transform).round_offsets().round_lengths()
                    win = win.intersection(Window(0, 0, src.width, src.height))
                    _win[key] = (win, src.window_transform(win), src.crs, g)
                win = _win[key][0]
                nd = src.read(1, window=win)
            with rasterio.open(item.assets["250m_16_days_pixel_reliability"].href) as src:
                rel = src.read(1, window=win)
            return nd, rel, _win[key]
        except Exception as e:  # noqa: BLE001 - network reads from cloud storage
            print("retry", item.id, e, flush=True); time.sleep(10 * (attempt + 1))
    raise RuntimeError("could not read " + item.id)


def read(item):
    """Basin mean NDVI of pixels that pass the screen, and the share of basin pixels that pass."""
    nd, rel, (win, tr, crs, g) = window_arrays(item, "basin", basin)
    if "m" not in _mask:  # basin = pixels whose centre is inside the polygon
        _mask["m"] = features.rasterize([(mapping(g), 1)], out_shape=nd.shape, transform=tr, all_touched=False).astype(bool)
    ok = _mask["m"] & (rel >= 0) & (rel <= 1) & (nd > -2000)
    return (float(nd[ok].mean() * 1e-4) if ok.any() else float("nan")), float(ok.sum() / _mask["m"].sum())


def composites(y, m0, m1):
    items = cat.search(collections=["modis-13Q1-061"], bbox=[5, 13, 6, 14], datetime=f"{y}-06-15/{y}-11-15").items()
    return sorted([i for i in items if i.id.startswith("MOD13Q1") and "h18v07" in i.id], key=lambda i: i.id)


def corr(a, b):
    r, p = stats.pearsonr(a, b); rho, ps = stats.spearmanr(a, b)
    return {"pearson_r": round(float(r), 3), "pearson_p": float(p), "spearman_rho": round(float(rho), 3), "spearman_p": float(ps), "n": int(len(a))}


def main():
    pool = ThreadPoolExecutor(6)
    DOYS = [193, 209, 225, 241, 257, 273, 289]  # composites starting in July-October
    per, cover = {}, {}
    for y in YEARS:
        newest = {}
        for i in composites(y, 7, 10):  # some composites exist in several processing versions: keep the newest
            doy = int(i.id.split(".")[1][5:8])
            if doy in DOYS and (doy not in newest or i.id.split(".")[-1] > newest[doy].id.split(".")[-1]):
                newest[doy] = i
        vals = dict(zip(newest, pool.map(read, newest.values())))
        per[y] = {d: v for d, (v, c) in vals.items() if c > 0.5}
        cover[y] = round(float(np.mean([c for _, c in vals.values()])), 3)
        print(y, sorted(per[y]), cover[y], flush=True)
    # a missing composite is filled with that date's mean over all years, shifted by the year's anomaly on its other dates
    clim = {d: float(np.mean([per[y][d] for y in YEARS if d in per[y]])) for d in DOYS}
    gs, filled = {}, {}
    for y in YEARS:
        have = [d for d in DOYS if d in per[y]]
        anom = float(np.mean([per[y][d] - clim[d] for d in have]))
        gs[y] = float(np.mean([per[y][d] if d in per[y] else clim[d] + anom for d in DOYS]))
        filled[y] = [d for d in DOYS if d not in per[y]]
    rain = {r["year"]: r["rain_mm"] for r in json.load(open(os.path.join(ROOT, "part_b", "data", "rain_spi.json")))["years"]}
    yrs = np.array(list(YEARS)); x = np.array([rain[y] for y in yrs]); v = np.array([gs[y] for y in yrs])
    res = {
        "source": "MODIS MOD13Q1 v6.1 via Planetary Computer, tile h18v07, pixel reliability 0-1, screened at 250 m before averaging, July-October composites",
        "years": [int(yrs[0]), int(yrs[-1])],
        "ndvi_growing_season": {str(y): round(gs[y], 4) for y in yrs}, "valid_share": {str(y): cover[y] for y in yrs},
        "filled_composites": {str(y): filled[y] for y in yrs if filled[y]},
        "raw": corr(x, v), "detrended": corr(detrend(x), detrend(v)), "differenced": corr(np.diff(x), np.diff(v)),
        "trend_rain_mm_per_decade": round(float(10 * stats.linregress(yrs, x).slope), 1),
        "trend_ndvi_per_decade": round(float(10 * stats.linregress(yrs, v).slope), 4),
        "trend_ndvi_p": float(stats.linregress(yrs, v).pvalue),
    }
    json.dump(res, open(os.path.join(ROOT, "part_b", "data", "ndvi.json"), "w"), indent=1)
    print(json.dumps({k: res[k] for k in ("raw", "detrended", "differenced", "trend_ndvi_per_decade", "trend_ndvi_p")}, indent=1))


if __name__ == "__main__":
    main()
