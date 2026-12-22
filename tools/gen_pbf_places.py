"""從 Geofabrik 公開 PBF 產生指定地區的地點檔，需 osmium 和 opencc。"""
import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path

import osmium
from gen_places import (REGIONS, CITY_KINDS, EATS, UNNAMED, classify, pick_name,
                        has_readable_name, score, address, region_header)


def center(points):
    """外框的中心；沒有點就是 None。"""
    if not points:
        return None
    lats, lons = [p[0] for p in points], [p[1] for p in points]
    return (min(lats) + max(lats)) / 2, (min(lons) + max(lons)) / 2


def relation_centers(pbf, relations):
    """組不成範圍的關聯（海遊館是建築群組、神護寺是一群建築）：用成員的位置算中心。
    relations：{關聯 id: [(成員種類, 成員 id)]}；回傳 {關聯 id: (緯度, 經度)}。"""
    children = {ref for members in relations.values() for kind, ref in members if kind == "r"}
    nested = {}
    if children:  # 成員又是關聯的，往下找一層
        for obj in osmium.FileProcessor(pbf, osmium.osm.RELATION).with_filter(osmium.filter.IdFilter(children)):
            nested[obj.id] = [(m.type, m.ref) for m in obj.members if m.type != "r"]
    members = {rid: [x for kind, ref in items for x in (nested.get(ref, []) if kind == "r" else [(kind, ref)])]
               for rid, items in relations.items()}
    ways = {ref for items in members.values() for kind, ref in items if kind == "w"}
    nodes = {ref for items in members.values() for kind, ref in items if kind == "n"}
    points = {}
    if nodes:
        for obj in osmium.FileProcessor(pbf, osmium.osm.NODE).with_filter(osmium.filter.IdFilter(nodes)):
            if obj.location.valid():
                points[("n", obj.id)] = [(obj.location.lat, obj.location.lon)]
    if ways:
        processor = (osmium.FileProcessor(pbf, osmium.osm.NODE | osmium.osm.WAY).with_locations()
                     .with_filter(osmium.filter.EntityFilter(osmium.osm.WAY))
                     .with_filter(osmium.filter.IdFilter(ways)))
        for obj in processor:
            points[("w", obj.id)] = [(n.lat, n.lon) for n in obj.nodes if n.location.valid()]
    result = {}
    for rid, items in members.items():
        every = [p for item in items for p in points.get(item, [])]
        if not every:
            continue
        # 橫跨好幾公里的（舊街道、整個京都的世界遺產）中心點沒有意義，不收。
        if any(max(p[i] for p in every) - min(p[i] for p in every) > 0.04 for i in (0, 1)):
            continue
        result[rid] = center(every)
    return result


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
    def add(lat, lon, tags):
        matches = [(n, b, o) for n, b, o in regions if inside(lat, lon, b)
                   and not (o["id"] in ("taiwan-food", "taiwan-sight") and any(inside(lat, lon, x) for x in excluded))]
        if not matches:
            return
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

    relations, assembled = {}, set()
    for obj in processor:
        if obj.is_node() and obj.location.valid():
            point = (obj.location.lat, obj.location.lon)
        elif obj.is_way():
            point = center([(n.lat, n.lon) for n in obj.nodes if n.location.valid()])
        elif obj.is_relation():
            if obj.tags.get("type") != "route" and any(
                    classify(obj.tags, o.get("kinds", CITY_KINDS)) for _, _, o in regions):
                relations[obj.id] = (dict(obj.tags), [(m.type, m.ref) for m in obj.members])
            continue
        elif obj.is_area() and not obj.from_way():  # 封閉的線在上面 is_way 已經收了
            point = center([(n.lat, n.lon) for ring in obj.outer_rings() for n in ring if n.location.valid()])
            if point:
                assembled.add(obj.orig_id())
        else:
            continue
        if point:
            add(*point, dict(obj.tags))
    left = {rid: members for rid, (_, members) in relations.items() if rid not in assembled}
    centers = relation_centers(args.pbf, left) if left else {}
    for rid, point in centers.items():
        add(*point, relations[rid][0])
    print(f"組不成範圍的關聯：{len(left)} 個，用成員位置補了 {len(centers)} 個")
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
