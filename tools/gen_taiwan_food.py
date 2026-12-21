"""從 Geofabrik 台灣 OpenStreetMap PBF 產生補充餐飲地點。需安裝 osmium。"""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import osmium
from gen_places import FOOD_KINDS, REGIONS, classify, pick_name, score, address, region_header


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("pbf")
    parser.add_argument("output")
    args = parser.parse_args()
    name, bbox, options = next(r for r in REGIONS if r[2]["id"] == "taiwan-food")
    # 原有城市資料繼續使用各城市檔案，避免重複收錄。
    existing = [b for _, b, o in REGIONS if "kinds" not in o and o["id"] in
                {"taipei", "taichung", "tainan", "kaohsiung"}]
    def inside(lat, lon, box):
        return box[0] <= lat <= box[2] and box[1] <= lon <= box[3]

    found = {}
    processor = osmium.FileProcessor(args.pbf).with_locations()
    processor = processor.with_filter(osmium.filter.KeyFilter("amenity", "shop"))
    for obj in processor:
        if obj.is_node():
            if not obj.location.valid():
                continue
            lat, lon = obj.location.lat, obj.location.lon
        elif obj.is_way():
            points = [(n.lat, n.lon) for n in obj.nodes if n.location.valid()]
            if not points:
                continue
            lat = (min(p[0] for p in points) + max(p[0] for p in points)) / 2
            lon = (min(p[1] for p in points) + max(p[1] for p in points)) / 2
        else:
            continue
        if not inside(lat, lon, bbox) or any(inside(lat, lon, b) for b in existing):
            continue
        tags = dict(obj.tags)
        kind = classify(tags, FOOD_KINDS)
        title = pick_name(tags)
        if not kind or not title or tags.get("brand") or tags.get("brand:wikidata"):
            continue
        row = [title, round(lat, 5), round(lon, 5), kind, score(tags), address(tags)]
        cuisine = tags.get("cuisine", "").strip()
        if cuisine:
            row.append(cuisine)
        found[(title, row[1], row[2])] = row

    counts = {}
    for row in found.values():
        counts[row[0]] = counts.get(row[0], 0) + 1
    places = [r for r in found.values() if counts[r[0]] <= 4]
    places.sort(key=lambda r: (r[1], r[2], r[0]))
    if not places:
        raise SystemExit("沒有餐飲資料，保留舊檔")
    result = {"version": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H%M"),
              "regions": [region_header(name, bbox, options)], "places": places}
    target = Path(args.output)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(result, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"寫入 {len(places)} 筆餐飲地點至 {target}")


if __name__ == "__main__":
    main()
