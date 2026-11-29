#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
関東1都6県の市区町村について「境界を接する自治体（隣接）」と重心座標を求め、
data/kanto_neighbors.json に保存する。build_site.py は制度詳細ページの
「近くの自治体の同じ制度」でこれを使う（ファイルが無ければその欄を出さないだけ）。

データ: 国土数値情報 行政区域(N03, 2021) を簡略化した公開GeoJSON（県別）
        https://github.com/smartnews-smri/japan-topography （data/municipality/geojson/s0010/）
  python3 build/build_neighbors.py              # ダウンロードして生成（キャッシュ: /tmp/kanto_geo/）
  GEO_DIR=/path/to/dir python3 build/build_neighbors.py   # 取得済みファイルを使う

隣接判定: 同じ出典データ内の境界は頂点座標を共有するため、頂点（小数6桁）を
2点以上共有する自治体どうしを隣接とみなす。政令市の区は市単位にまとめる。
"""
import os, sys, json, math, urllib.request, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "build"))
from pref_registry import SLUGS_BY_PREF

URL = "https://raw.githubusercontent.com/smartnews-smri/japan-topography/main/data/municipality/geojson/s0010/N03-21_{code}_210101.json"
GEO_DIR = os.environ.get("GEO_DIR", "/tmp/kanto_geo")
OUT = os.path.join(ROOT, "data", "kanto_neighbors.json")
CODES = ["08", "09", "10", "11", "12", "13", "14"]

def load(code):
    fp = os.path.join(GEO_DIR, f"N03-21_{code}_210101.json")
    if not os.path.exists(fp):
        os.makedirs(GEO_DIR, exist_ok=True)
        urllib.request.urlretrieve(URL.format(code=code), fp)
    return json.load(open(fp, encoding="utf-8"))

def muni_name(p):
    city, ward = p.get("N03_003") or "", p.get("N03_004") or ""
    if city.endswith("市") and ward.endswith("区"):   # 政令市の区 -> 市
        return city
    return ward or city

def rings(geom):
    if geom["type"] == "Polygon":
        return [geom["coordinates"][0]]
    if geom["type"] == "MultiPolygon":
        return [poly[0] for poly in geom["coordinates"]]
    return []

def ring_area_centroid(r):
    a = cx = cy = 0.0
    for (x0, y0), (x1, y1) in zip(r, r[1:]):
        f = x0 * y1 - x1 * y0
        a += f; cx += (x0 + x1) * f; cy += (y0 + y1) * f
    if a == 0:
        return 0.0, 0.0, 0.0
    return abs(a / 2), cx / (3 * a), cy / (3 * a)

def main():
    wanted = {code: set(m.keys()) for code, m in SLUGS_BY_PREF.items()}
    acc = {}                           # (code,name) -> [面積, Σx·面積, Σy·面積]
    vert = collections.defaultdict(set)  # 頂点 -> {(code,name)}
    for code in CODES:
        for f in load(code)["features"]:
            nm = muni_name(f["properties"])
            key = (code, nm)
            if nm not in wanted.get(code, ()):
                continue
            for r in rings(f["geometry"]):
                ar, x, y = ring_area_centroid(r)
                a = acc.setdefault(key, [0.0, 0.0, 0.0])
                a[0] += ar; a[1] += x * ar; a[2] += y * ar
                for lon, lat in r:
                    vert[(round(lon, 6), round(lat, 6))].add(key)
    shared = collections.Counter()
    for ks in vert.values():
        if 1 < len(ks) < 6:
            ks = sorted(ks)
            for i in range(len(ks)):
                for j in range(i + 1, len(ks)):
                    shared[(ks[i], ks[j])] += 1
    adj = collections.defaultdict(set)
    for (a, b), n in shared.items():
        if n >= 2:
            adj[a].add(b); adj[b].add(a)
    out = {}
    missing = []
    for code in CODES:
        for nm in SLUGS_BY_PREF.get(code, {}):
            key = (code, nm)
            if key not in acc or acc[key][0] == 0:
                missing.append(f"{code}:{nm}"); continue
            ar, sx, sy = acc[key]
            out.setdefault(code, {})[nm] = {
                "c": [round(sy / ar, 5), round(sx / ar, 5)],   # [緯度, 経度]
                "adj": sorted(f"{c}:{n}" for c, n in adj.get(key, ())),
            }
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    n = sum(len(v) for v in out.values())
    print(f"隣接データ: {n}市区町村 -> {OUT}")
    if missing:
        print("座標が取れなかった自治体:", ", ".join(missing))

if __name__ == "__main__":
    main()
