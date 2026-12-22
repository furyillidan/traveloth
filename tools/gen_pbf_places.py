"""從 Geofabrik 公開 PBF 產生指定地區的地點檔，需 osmium 和 opencc。"""
import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path

import osmium
from gen_places import (REGIONS, CITY_KINDS, EATS, UNNAMED, classify, pick_name,
                        has_readable_name, score, address, region_header)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("pbf")
    parser.add_argument("--regions", required=True)
    parser.add_argument("--dir", required=True)
    args = parser.parse_args()
    ids = set(args.regions.split())
    regions = [(n, b, o) for n, b, o in REGIONS if o["id"] in ids]
    if {o["id"] for _, _, o in regions} != ids:
        raise SystemExit("地區代號不完整")
    excluded = [b for _, b, o in REGIONS if o["id"] in {"taipei", "taichung", "tainan", "kaohsiung"}]
    def inside(lat, lon, box):
        return box[0] <= lat <= box[2] and box[1] <= lon <= box[3]
    found = {o["id"]: {} for _, _, o in regions}
    keys = osmium.filter.KeyFilter(
        "amenity", "shop", "tourism", "leisure", "natural", "historic", "bath:type")
    # 📘 with_areas：很多有名的地方（東京鐵塔、環球影城、上野公園）在 OSM 是多塊拼成的範圍（multipolygon），
    # 只讀點和線會整個漏掉。會先掃一遍檔案，花的時間約兩倍。
    processor = osmium.FileProcessor(args.pbf).with_areas(keys).with_filter(keys)
    for obj in processor:
        if obj.is_node() and obj.location.valid():
            lat, lon = obj.location.lat, obj.location.lon
        elif obj.is_way():
            points = [(n.lat, n.lon) for n in obj.nodes if n.location.valid()]
            if not points:
                continue
            lat = (min(p[0] for p in points) + max(p[0] for p in points)) / 2
            lon = (min(p[1] for p in points) + max(p[1] for p in points)) / 2
        elif obj.is_area() and not obj.from_way():  # 封閉的線在上面 is_way 已經收了
            points = [(n.lat, n.lon) for ring in obj.outer_rings() for n in ring if n.location.valid()]
            if not points:
                continue
            lat = (min(p[0] for p in points) + max(p[0] for p in points)) / 2
            lon = (min(p[1] for p in points) + max(p[1] for p in points)) / 2
        else:
            continue
        matches = [(n, b, o) for n, b, o in regions if inside(lat, lon, b)
                   and not (o["id"] in ("taiwan-food", "taiwan-sight") and any(inside(lat, lon, x) for x in excluded))]
        if not matches:
            continue
        tags = dict(obj.tags)
        for _, _, options in matches:
            kinds = options.get("kinds", CITY_KINDS)
            kind = classify(tags, kinds)
            name = pick_name(tags, options.get("zh", False))
            if not name and kind in UNNAMED:
                name = (tags.get("brand") or tags.get("operator") or UNNAMED[kind]).strip()
            if not kind or not name:
                continue
            if kind in EATS and (tags.get("brand") or tags.get("brand:wikidata")):
                continue
            if options.get("zh") and kind in EATS and not has_readable_name(tags):
                continue
            row = [name, round(lat, 5), round(lon, 5), kind, score(tags), address(tags)]
            if kind in EATS and tags.get("cuisine"):
                row.append(tags["cuisine"])
            found[options["id"]][(name, row[1], row[2])] = row
    target = Path(args.dir)
    target.mkdir(parents=True, exist_ok=True)
    version = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H%M")
    written = 0
    for name, box, options in regions:
        rows = list(found[options["id"]].values())
        counts = {}
        for row in rows:
            if row[3] in EATS:
                counts[row[0]] = counts.get(row[0], 0) + 1
        rows = [r for r in rows if r[3] not in EATS or counts[r[0]] <= 4]
        if not rows:
            print(f"{options['id']} 沒有資料，保留舊檔")
            continue
        rows.sort(key=lambda r: (r[1], r[2], r[0]))
        result = {"version": version, "regions": [region_header(name, box, options)], "places": rows}
        (target / (options["id"] + ".json")).write_text(
            json.dumps(result, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        print(f"{options['id']}：{len(rows)} 筆")
        written += 1
    if not written:
        raise SystemExit("沒有可輸出的地點")


if __name__ == "__main__":
    main()
