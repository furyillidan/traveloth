# 產生 App 內建的地點資料 RoamTrip/Features/LocalPlaces.json（主題排行程用，少問 Apple 地圖）。
# 資料來源：OpenStreetMap（ODbL 授權，App 裡要註明「© OpenStreetMap contributors」）。
# 用法：
#   python3 Scripts/gen_places.py RoamTrip/Features/LocalPlaces.json            # App 內建的：全部地區合成一個檔
#   python3 Scripts/gen_places.py RoamTrip/Features/LocalPlaces.json 台北 東京  # 只重抓這幾個，其他沿用舊檔
#   python3 Scripts/gen_places.py --bundle site/places RoamTrip/Features/LocalPlaces.json  # 用網站上的檔合成內建的
# 每月自動更新（furyillidan/traveloth 的 GitHub Actions，這個檔複製在那邊的 tools/gen_places.py，改了兩邊要一起改）：
#   python3 gen_places.py --fetch taipei tokyo --dir out   # 抓這幾個地區，每個地區一個檔 out/<id>.json
#   python3 gen_places.py --publish out places             # 檢查過（地點數不能比舊的少太多）才換進 places/，重寫 places/index.json
#   App 從 https://furyillidan.github.io/traveloth/places/index.json 看哪個地區有新版，下載那個地區的檔。
# 要加地區就在 REGIONS 加一行（南、西、北、東）。一個地區最好不要超過約 40 × 40 公里，Overpass 會逾時。
#
# 輸出格式（改了要同步改 RoamTrip/Features/LocalPlaces.swift）：
#   {"version": "2026-12-19",
#    "regions": [{"name": "台北", "bbox": [s, w, n, e]}, {"name": "台灣露營", "bbox": […], "kinds": ["camp", …]}, …],
#    （沒有 kinds 的地區涵蓋城市用的全部種類；有的只涵蓋那幾種）
#    "places": [[名稱, 緯度, 經度, 種類, 分數, 地址], …]}
# 種類：food kidfood（標了兒童遊戲區／兒童座椅的餐廳） cafe bakery market sight museum zoo aquarium theme park play view onsen hotel motel
#       露營用：camp fuel supermarket outdoor shower（沒名字的加油站／淋浴間名字是「加油站」「淋浴間」）
# 分數：越高越有名（有維基資料 +3、有網站 +1、有營業時間 +1、有英文名 +1）。

import json, os, re, sys, time, urllib.parse, urllib.request
from datetime import date, datetime, timezone

# (名稱, (南, 西, 北, 東), 選項)
#   kinds：只抓這幾種（沒寫＝城市用的全部種類，CITY_KINDS）；step：一格幾度（地點稀疏的大範圍用大格子）；
#   zh：名字沒有繁中時改用 name:zh 轉繁體、再沒有用英文名（韓國、泰國的名字是韓文、泰文，看不懂；日本的漢字看得懂，留原名）；
#       吃的只有韓文名字就不收。
FOOD_KINDS = ["food", "kidfood", "cafe", "bakery", "market"]
CAMP_KINDS = ["camp", "fuel", "supermarket", "outdoor", "shower", "onsen"]
# 台灣四個城市以外的景點和住宿（吃的在 taiwan-food）。
SIGHT_KINDS = ["sight", "museum", "zoo", "aquarium", "theme", "park", "play", "view", "onsen", "hotel", "motel"]
REGIONS = [
    ("台北", (24.96, 121.43, 25.21, 121.67), {"id": "taipei"}),
    ("東京", (35.60, 139.55, 35.79, 139.92), {"id": "tokyo"}),  # 西到吉祥寺、東到迪士尼
    ("橫濱", (35.40, 139.58, 35.50, 139.70), {"id": "yokohama"}),
    ("台中", (24.08, 120.58, 24.24, 120.76), {"id": "taichung"}),
    ("台南", (22.93, 120.15, 23.06, 120.28), {"id": "tainan"}),
    ("高雄", (22.56, 120.26, 22.74, 120.38), {"id": "kaohsiung"}),
    ("大阪", (34.60, 135.42, 34.75, 135.58), {"id": "osaka"}),
    ("京都", (34.93, 135.67, 35.07, 135.81), {"id": "kyoto"}),
    ("奈良", (34.64, 135.76, 34.72, 135.87), {"id": "nara"}),
    ("神戶", (34.62, 135.08, 34.82, 135.29), {"id": "kobe"}),  # 北到有馬溫泉
    ("首爾", (37.48, 126.88, 37.63, 127.10), {"id": "seoul", "zh": True}),
    # 台灣旅客常去的海外城市，範圍為主要市區。
    ("香港", (22.14, 113.83, 22.55, 114.43), {"id": "hong-kong"}),
    ("釜山", (35.04, 128.94, 35.29, 129.25), {"id": "busan", "zh": True}),
    ("曼谷", (13.60, 100.35, 13.94, 100.75), {"id": "bangkok", "zh": True}),
    ("新加坡", (1.16, 103.60, 1.49, 104.04), {"id": "singapore"}),
    ("吉隆坡", (3.04, 101.58, 3.23, 101.78), {"id": "kuala-lumpur"}),
    ("河內", (20.95, 105.70, 21.14, 105.94), {"id": "hanoi"}),
    ("胡志明市", (10.68, 106.60, 10.90, 106.80), {"id": "ho-chi-minh"}),
    ("馬尼拉", (14.50, 120.92, 14.74, 121.10), {"id": "manila"}),
    ("宿霧", (10.24, 123.84, 10.42, 123.99), {"id": "cebu"}),
    # 台灣既有城市以外的餐飲資料，由 gen_taiwan_food.py 從 Geofabrik PBF 產生。
    ("台灣其他餐飲", (21.7, 118.0, 26.5, 122.2), {"id": "taiwan-food", "kinds": FOOD_KINDS}),
    ("台灣其他景點住宿", (21.7, 118.0, 26.5, 122.2), {"id": "taiwan-sight", "kinds": SIGHT_KINDS}),
    # 露營用：全台灣的營地、加油站、超市、戶外用品、淋浴間、溫泉澡堂（山上也要有，城市的格子涵蓋不到）。
    ("台灣露營", (21.85, 119.95, 25.35, 122.05), {"id": "taiwan-camp", "kinds": CAMP_KINDS, "step": 0.5}),
]

ENDPOINTS = ["https://maps.mail.ru/osm/tools/overpass/api/interpreter", "https://overpass-api.de/api/interpreter",
             "https://overpass.kumi.systems/api/interpreter"]
# 📘 GitHub Actions 連 overpass-api.de 比較順（雲端工作階段連不上），可以用環境變數換順序（逗號分隔）。
if os.environ.get("OVERPASS_ENDPOINTS"):
    ENDPOINTS = os.environ["OVERPASS_ENDPOINTS"].split(",")

# 每個種類的 Overpass 條件（都要有名字）。
QUERIES = {
    "food": ['nwr["amenity"="restaurant"]["name"]', 'nwr["amenity"="fast_food"]["name"]["cuisine"!~"burger|chicken|pizza"]',
             'nwr["amenity"="food_court"]["name"]'],
    "kidfood": [],  # 跟 food 同一批查詢，回來再看標籤分類
    "cafe": ['nwr["amenity"="cafe"]["name"]'],
    "bakery": ['nwr["shop"="bakery"]["name"]', 'nwr["shop"="pastry"]["name"]'],
    "market": ['nwr["amenity"="marketplace"]["name"~"夜市|night market",i]'],
    "sight": ['nwr["tourism"="attraction"]["name"]', 'nwr["historic"]["name"]["wikidata"]',
              'nwr["tourism"="gallery"]["name"]', 'nwr["amenity"="place_of_worship"]["name"]["wikidata"]'],
    "museum": ['nwr["tourism"="museum"]["name"]'],
    "zoo": ['nwr["tourism"="zoo"]["name"]'],
    "aquarium": ['nwr["tourism"="aquarium"]["name"]'],
    "theme": ['nwr["tourism"="theme_park"]["name"]', 'nwr["leisure"="water_park"]["name"]'],
    "park": ['wr["leisure"="park"]["name"]'],
    "play": ['nwr["leisure"="playground"]["name"]', 'nwr["leisure"="indoor_play"]["name"]'],
    "view": ['nwr["tourism"="viewpoint"]["name"]'],
    "onsen": ['nwr["natural"="hot_spring"]["name"]', 'nwr["amenity"="public_bath"]["name"]', 'nwr["bath:type"="onsen"]["name"]'],
    "hotel": ['nwr["tourism"="hotel"]["name"]', 'nwr["tourism"="guest_house"]["name"]'],
    "motel": ['nwr["tourism"="motel"]["name"]'],
    # 露營用（只在 kinds 有寫的地區抓）
    "camp": ['nwr["tourism"="camp_site"]["name"]'],
    "fuel": ['nwr["amenity"="fuel"]'],
    "supermarket": ['nwr["shop"="supermarket"]["name"]', 'nwr["shop"="wholesale"]["name"]'],
    "outdoor": ['nwr["shop"="outdoor"]["name"]', 'nwr["shop"="sports"]["sport"~"camping|hiking|climbing"]["name"]'],
    "shower": ['nwr["amenity"="shower"]'],
}

CITY_KINDS = ["kidfood", "food", "cafe", "bakery", "market", "sight", "museum", "zoo", "aquarium", "theme", "park", "play",
              "view", "onsen", "hotel", "motel"]

# 沒有名字也收的種類（加油站、淋浴間常常沒名字），用這個當名字（App 會在地化顯示）。
UNNAMED = {"fuel": "加油站", "shower": "淋浴間"}

EATS = {"food", "kidfood", "cafe", "bakery"}

# 同一個地方符合好幾種時，留排前面的（動物園不要變成一般景點）。
PRIORITY = ["zoo", "aquarium", "theme", "museum", "onsen", "market", "view", "sight", "play", "park",
            "motel", "hotel", "camp", "fuel", "supermarket", "outdoor", "shower", "bakery", "cafe", "kidfood", "food"]


class Busy(Exception):
    pass


def overpass(query, tries=3):
    body = urllib.parse.urlencode({"data": query}).encode()
    for attempt in range(tries):
        url = ENDPOINTS[0] if attempt < tries - 1 else ENDPOINTS[1 + attempt % (len(ENDPOINTS) - 1)]
        try:
            req = urllib.request.Request(url, data=body, headers={"User-Agent": "traveloth-places-builder"})
            with urllib.request.urlopen(req, timeout=300) as r:
                return json.load(r)
        except Exception as e:  # 逾時、太忙（429/504）就等一下再試
            print(f"  {url} 失敗：{e}", file=sys.stderr)
            time.sleep(10 + 10 * attempt)
    raise Busy()


# 抓好的格子先存起來（中斷重跑不用從頭抓）。
CACHE_DIR = os.environ.get("PLACES_CACHE", "/tmp/traveloth-places-cache")


def query_box(box, kinds, depth=0):
    """查一格；一直逾時（市中心資料太多）就切成四格再查，最多切三次。"""
    os.makedirs(CACHE_DIR, exist_ok=True)
    tag = "" if kinds == CITY_KINDS else "-".join(kinds) + "_"
    path = os.path.join(CACHE_DIR, tag + "_".join(map(str, box)) + ".json")
    if os.path.exists(path):
        return json.load(open(path))
    s, w, n, e = box
    lines = "".join(f"{q}({s},{w},{n},{e});" for k in kinds for q in QUERIES[k])
    try:
        elements = overpass(f"[out:json][timeout:180];({lines});out center tags;").get("elements", [])
    except Busy:
        if depth >= 3:
            # 已經很小了還是逾時：伺服器忙，多等幾次再試。
            # 📘 GitHub Actions 上東京、大阪這種很密的城市常常這樣（2026-12-21 第一次跑就這兩個失敗），多等幾次。
            for wait in (60, 120, 240, 480, 600, 600, 900):
                time.sleep(wait)
                try:
                    elements = overpass(f"[out:json][timeout:180];({lines});out center tags;").get("elements", [])
                    json.dump(elements, open(path, "w"))
                    return elements
                except Busy:
                    pass
            raise SystemExit(f"{box} 一直查不到")
        ml, mo = round((s + n) / 2, 4), round((w + e) / 2, 4)
        print(f"  {box} 切成四格", file=sys.stderr)
        elements = []
        for sub in [(s, w, ml, mo), (s, mo, ml, e), (ml, w, n, mo), (ml, mo, n, e)]:
            elements += query_box(sub, kinds, depth + 1)
        # 切開查完的也存一份整格的，下次重跑不用再等它逾時。
        json.dump(elements, open(path, "w"))
        return elements
    json.dump(elements, open(path, "w"))
    time.sleep(2)
    return elements


def tiles(bbox, step=0.07):
    """📘 一次查整個地區常逾時（公共的 Overpass 很忙），切成約 7 公里的小格一格一格查。"""
    s, w, n, e = bbox
    lat = s
    while lat < n:
        lon = w
        while lon < e:
            yield (round(lat, 4), round(lon, 4), round(min(lat + step, n), 4), round(min(lon + step, e), 4))
            lon += step
        lat += step


_s2t = None


def pick_name(tags, zh=False):
    global _s2t
    for key in ("name:zh-Hant", "name:zh-TW"):
        if tags.get(key):
            return tags[key].strip()
    if zh and tags.get("name:zh"):
        if _s2t is None:
            from opencc import OpenCC  # pip install opencc-python-reimplemented
            _s2t = OpenCC("s2twp")
        return _s2t.convert(tags["name:zh"].strip())
    if zh and tags.get("name:en"):
        return tags["name:en"].strip()
    return tags.get("name", "").strip() or None


def has_readable_name(tags):
    """有中文或英文名字（韓國的店只有韓文名字的話看不懂，吃的就不收）。"""
    return any(tags.get(k) for k in ("name:zh-Hant", "name:zh-TW", "name:zh", "name:en"))


def address(tags):
    parts = [tags.get(k, "") for k in ("addr:province", "addr:city", "addr:district", "addr:suburb",
                                       "addr:quarter", "addr:street", "addr:housenumber")]
    text = "".join(p for p in parts if p)
    return text or tags.get("addr:full", "")


def score(tags):
    s = 0
    if tags.get("wikidata") or tags.get("wikipedia"): s += 3
    if tags.get("website") or tags.get("contact:website"): s += 1
    if tags.get("opening_hours"): s += 1
    if tags.get("name:en"): s += 1
    return s


def classify(tags, allowed):
    """照 PRIORITY 的順序，第一個符合的種類（跟 QUERIES 的條件一樣）。"""
    t = tags.get
    amenity, tourism, leisure, shop = t("amenity"), t("tourism"), t("leisure"), t("shop")
    name = t("name", "")
    famous = bool(t("wikidata") or t("wikipedia"))
    checks = {
        "zoo": tourism == "zoo",
        "aquarium": tourism == "aquarium",
        "theme": tourism == "theme_park" or leisure == "water_park",
        "museum": tourism == "museum",
        "onsen": t("natural") == "hot_spring" or amenity == "public_bath" or t("bath:type") == "onsen",
        "market": amenity == "marketplace" and ("夜市" in name or "night market" in name.lower()),
        "view": tourism == "viewpoint",
        "sight": tourism in ("attraction", "gallery") or (famous and (t("historic") or amenity == "place_of_worship")),
        "play": leisure in ("playground", "indoor_play"),
        "park": leisure == "park" and (famous or bool(tourism)),
        "motel": tourism == "motel",
        "hotel": tourism in ("hotel", "guest_house"),
        "bakery": shop in ("bakery", "pastry"),
        "cafe": amenity == "cafe",
        "camp": tourism == "camp_site",
        "fuel": amenity == "fuel" and not re.search("煤氣|瓦斯|ガス販売|LPG", name),
        "supermarket": shop in ("supermarket", "wholesale"),
        "outdoor": shop == "outdoor" or (shop == "sports" and bool(re.search("camping|hiking|climbing", t("sport", "")))),
        "shower": amenity == "shower",
        "kidfood": (amenity in ("restaurant", "food_court", "fast_food")
                    and any(t(k) in ("yes", "limited") for k in ("kids_area", "highchair", "changing_table"))
                    and not (t("brand") or t("brand:wikidata"))),
        "food": amenity in ("restaurant", "food_court")
                or (amenity == "fast_food" and not re.search("burger|chicken|pizza", t("cuisine", ""))),
    }
    return next((k for k in PRIORITY if k in allowed and checks[k]), None)


def fetch(bbox, options):
    """📘 一次查整個地區常逾時（公共的 Overpass 很忙），切成小格；每格一次查全部種類，回來再分類。"""
    found = {}
    kinds = options.get("kinds", CITY_KINDS)
    boxes = list(tiles(bbox, options.get("step", 0.07)))
    for i, (s, w, n, e) in enumerate(boxes):
        for el in query_box((s, w, n, e), kinds):
            tags = el.get("tags", {})
            kind = classify(tags, kinds)
            name = pick_name(tags, options.get("zh", False))
            if not name and kind in UNNAMED:
                # 加油站沒名字就用品牌（中油、台塑），再沒有就叫「加油站」。
                name = (tags.get("brand") or tags.get("operator") or UNNAMED[kind]).strip()
            lat = el.get("lat", el.get("center", {}).get("lat"))
            lon = el.get("lon", el.get("center", {}).get("lon"))
            if not name or lat is None or lon is None or not kind:
                continue
            # 📘 連鎖店（有品牌標記的）不收吃的：排進旅程很無趣（星巴克、すき家、八方雲集）。
            if kind in EATS and (tags.get("brand") or tags.get("brand:wikidata")):
                continue
            if options.get("zh") and kind in EATS and not has_readable_name(tags):
                continue
            found[f"{el['type'][0]}{el['id']}"] = [name, round(lat, 5), round(lon, 5), kind, score(tags), address(tags)]
            if kind in EATS and tags.get("cuisine"):
                found[f"{el['type'][0]}{el['id']}"].append(tags["cuisine"])
        print(f"  {i + 1}/{len(boxes)} 格，累計 {len(found)}", file=sys.stderr)
    # 沒有品牌標記的連鎖店、店名只是分類的（「早餐店」「素食」）：同一個地區同名超過 4 家的吃的都不收。
    names = {}
    for p in found.values():
        if p[3] in EATS:
            names[p[0]] = names.get(p[0], 0) + 1
    found = {k: p for k, p in found.items() if not (p[3] in EATS and names.get(p[0], 0) > 4)}
    counts = {}
    for p in found.values():
        counts[p[3]] = counts.get(p[3], 0) + 1
    print("  " + " ".join(f"{k}:{counts.get(k, 0)}" for k in PRIORITY if k in kinds), file=sys.stderr)
    return list(found.values())


def main():
    out_path = sys.argv[1]
    only = set(sys.argv[2:])
    old = {}
    if only and os.path.exists(out_path):
        old = json.load(open(out_path, encoding="utf-8"))
    regions, places = [], []
    for name, bbox, options in REGIONS:
        s, w, n, e = bbox
        kinds = options.get("kinds", CITY_KINDS)
        region = {"name": name, "bbox": list(bbox)}
        if "kinds" in options:
            region["kinds"] = kinds
        regions.append(region)
        if only and name not in only and old:
            places += [p for p in old.get("places", []) if s <= p[1] <= n and w <= p[2] <= e and p[3] in kinds]
            continue
        print(f"{name} {bbox}", file=sys.stderr)
        places += fetch(bbox, options)
    # 地區重疊時同名同位置的只留一個
    seen, unique = set(), []
    for p in places:
        k = (p[0], p[1], p[2])
        if k not in seen:
            seen.add(k); unique.append(p)
    result = {"version": date.today().isoformat(), "regions": regions, "places": unique}
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, separators=(",", ":"))
    print(f"共 {len(unique)} 個地點，{os.path.getsize(out_path) // 1024} KB", file=sys.stderr)


def region_header(name, bbox, options):
    region = {"id": options["id"], "name": name, "bbox": list(bbox)}
    if "kinds" in options:
        region["kinds"] = options["kinds"]
    return region


def fetch_regions(ids, out_dir):
    """--fetch：每個地區一個檔（格式跟內建的一樣，只是 regions 只有一個）。"""
    os.makedirs(out_dir, exist_ok=True)
    for name, bbox, options in REGIONS:
        if options["id"] not in ids:
            continue
        print(f"{name} {bbox}", file=sys.stderr)
        # 📘 版本到分鐘（UTC）：同一天更新兩次，手機也看得出有新版（App 用字串比大小）。
        version = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H%M")
        result = {"version": version, "regions": [region_header(name, bbox, options)],
                  "places": fetch(bbox, options)}
        path = os.path.join(out_dir, options["id"] + ".json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, separators=(",", ":"))
        print(f"  {len(result['places'])} 個地點，{os.path.getsize(path) // 1024} KB", file=sys.stderr)


def publish(src_dir, dest_dir):
    """--publish：新抓的檔換進網站的資料夾，重寫索引。
    📘 新的地點數少於舊的 60% 就不換（Overpass 回傳不完整、OSM 被亂改），App 繼續用舊的。"""
    os.makedirs(dest_dir, exist_ok=True)
    known = {options["id"] for _, _, options in REGIONS}
    for file in sorted(os.listdir(src_dir)) if os.path.isdir(src_dir) else []:
        region_id = file[:-5] if file.endswith(".json") else None
        if region_id not in known:
            continue
        new = json.load(open(os.path.join(src_dir, file), encoding="utf-8"))
        old_path = os.path.join(dest_dir, file)
        if os.path.exists(old_path):
            old_count = len(json.load(open(old_path, encoding="utf-8"))["places"])
            if len(new["places"]) < old_count * 0.6:
                print(f"{region_id}：新的只有 {len(new['places'])} 個（舊的 {old_count}），不換", file=sys.stderr)
                continue
        with open(old_path, "w", encoding="utf-8") as f:
            json.dump(new, f, ensure_ascii=False, separators=(",", ":"))
        print(f"{region_id}：{len(new['places'])} 個地點", file=sys.stderr)
    entries = []
    for name, bbox, options in REGIONS:
        path = os.path.join(dest_dir, options["id"] + ".json")
        if not os.path.exists(path):
            continue
        data = json.load(open(path, encoding="utf-8"))
        entry = region_header(name, bbox, options)
        entry.update({"version": data["version"], "count": len(data["places"]), "file": options["id"] + ".json",
                      "bytes": os.path.getsize(path)})
        entries.append(entry)
    index = {"format": 1, "version": max((e["version"] for e in entries), default=""),
             "attribution": "© OpenStreetMap contributors (ODbL)", "regions": entries}
    with open(os.path.join(dest_dir, "index.json"), "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=1)


def bundle(src_dir, out_path):
    """--bundle：網站上每個地區的檔合成 App 內建的一個檔。"""
    regions, places = [], []
    for name, bbox, options in REGIONS:
        path = os.path.join(src_dir, options["id"] + ".json")
        if not os.path.exists(path):
            continue
        data = json.load(open(path, encoding="utf-8"))
        regions.append(region_header(name, bbox, options))
        places += data["places"]
    seen, unique = set(), []
    for p in places:
        k = (p[0], p[1], p[2])
        if k not in seen:
            seen.add(k); unique.append(p)
    result = {"version": date.today().isoformat(), "regions": regions, "places": unique}
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["--fetch"]:
        out = args[args.index("--dir") + 1] if "--dir" in args else "out"
        fetch_regions({a for a in args[1:] if not a.startswith("--") and a != out}, out)
    elif args[:1] == ["--publish"]:
        publish(args[1], args[2])
    elif args[:1] == ["--bundle"]:
        bundle(args[1], args[2])
    else:
        main()
