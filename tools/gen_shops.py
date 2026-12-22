"""從 Overture Maps（https://overturemaps.org）產生搜尋用的店家資料，切成小塊放在 shops/。

用法：python3 tools/gen_shops.py shops        （要先 pip install pyarrow）

- 只收餐飲。OpenStreetMap（places/）的小吃店很少，這份補搜尋分頁用；自動排行程不用這份，因為會有已經歇業的店。
- 0.05 度（約 5 公里）一塊，檔名是「緯度×20_經度×20.json」。App 搜尋時只下載附近幾塊（App 的 OpenShops.swift）。
- 每一筆：[店名, 緯度, 經度, 種類, 電話, 地址, 料理類型]。格式改了要同步改 OpenShops.swift。
- 授權：Overture 的地點是 CDLA-Permissive-2.0（部分 Foursquare 是 Apache-2.0、AllThePlaces 是 CC0），不含 OpenStreetMap，
  不要跟 places/ 混成同一個檔。
"""
import collections
import datetime
import json
import math
import pathlib
import re
import sys
import urllib.request

# id: 南、西、北、東（0.05 的倍數，邊上的格子才完整）。加地區就加一行。
AREAS = {"greater-taipei": (24.80, 121.30, 25.35, 122.05)}
MIN_CONFIDENCE = 0.6  # 再低歇業、亂填的明顯變多；再高會漏掉真的小店（裕民街紅豆湯圓是 0.62）
BUCKET = "overturemaps-us-west-2"

DISTRICTS = {}
for city, text in {
    "台北市": "100中正區 103大同區 104中山區 105松山區 106大安區 108萬華區 110信義區 111士林區 112北投區 114內湖區 115南港區 116文山區",
    "基隆市": "200仁愛區 201信義區 202中正區 203中山區 204安樂區 205暖暖區 206七堵區",
    "新北市": "207萬里區 208金山區 220板橋區 221汐止區 222深坑區 223石碇區 224瑞芳區 226平溪區 227雙溪區 228貢寮區 231新店區 "
            "232坪林區 233烏來區 234永和區 235中和區 236土城區 237三峽區 238樹林區 239鶯歌區 241三重區 242新莊區 243泰山區 "
            "244林口區 247蘆洲區 248五股區 249八里區 251淡水區 252三芝區 253石門區",
    "桃園市": "320中壢區 324平鎮區 325龍潭區 326楊梅區 327新屋區 328觀音區 330桃園區 333龜山區 334八德區 335大溪區 336復興區 337大園區 338蘆竹區",
    "宜蘭縣": "260宜蘭市 261頭城鎮 262礁溪鄉 263壯圍鄉 264員山鄉",
}.items():
    for item in text.split():
        DISTRICTS[item[:3]] = city + item[3:]

# Overture 的分類 → App 看得懂的 OSM cuisine（TripModels.swift 的 cuisineName）。
CUISINES = {
    "taiwanese_restaurant": "taiwanese", "chinese_restaurant": "chinese", "japanese_restaurant": "japanese",
    "korean_restaurant": "korean", "italian_restaurant": "italian", "american_restaurant": "american",
    "thai_restaurant": "thai", "indian_restaurant": "indian", "vietnamese_restaurant": "vietnamese",
    "vegetarian_restaurant": "vegetarian", "vegan_restaurant": "vegan", "noodle_restaurant": "noodle",
    "ramen_restaurant": "ramen", "sushi_restaurant": "sushi", "hot_pot_restaurant": "hotpot", "fondue_restaurant": "hotpot",
    "barbecue_restaurant": "barbecue", "seafood_restaurant": "seafood", "dessert_shop": "dessert",
    "breakfast_and_brunch_restaurant": "breakfast", "dim_sum_restaurant": "dim_sum", "steakhouse": "steak_house",
    "pizza_restaurant": "pizza", "burger_restaurant": "burger", "tea_room": "tea", "bubble_tea_shop": "tea",
    "bakery": "bakery", "french_restaurant": "french", "mexican_restaurant": "mexican", "ice_cream_shop": "ice_cream",
    "coffee_shop": "coffee_shop",
}
CAFES = {"coffee_shop", "cafe", "tea_room", "bubble_tea_shop", "smoothie_juice_bar", "non_alcoholic_beverage_venue"}

# 來源常把小吃店標錯類別（「24湯圓」標成雜貨店）：店名明明是吃的就收，賣材料、教做菜、開公司的不收。
FOOD_NAMES = re.compile(
    "湯圓|豆花|小吃|麵店|麵館|拉麵|牛肉麵|湯麵|炒麵|便當|餐盒|早餐|早點|豆漿|蛋餅|飯糰|咖啡|滷肉飯|魯肉飯|雞肉飯|炒飯|"
    "炸雞|雞排|鹹酥雞|鹽酥雞|火鍋|涮涮鍋|燒肉|燒烤|熱炒|水餃|鍋貼|包子|饅頭|肉圓|臭豆腐|滷味|米粉湯|羹|粥|壽司|冰店|剉冰|"
    "芋圓|仙草|甜品|甜點|蛋糕|烘焙|麵包|餐廳|餐館|食堂|小館|飯館|茶飲|手搖|蔥油餅|胡椒餅|潤餅|刈包|割包|肉粽|麻糬")
NOT_SHOPS = re.compile(
    "材料|器具|器材|用品|機械|設備|咖啡機|展示|公司|協會|社團|補習|教室|教學|課程|烹飪|體驗|工廠|批發|水產|食品行|修理|"
    "停更|停業|歇業|寵物|中途|賞屋|俱樂部|訓練|設計|裝潢|餐飲集團|火鍋料|月子")
NOT_FOOD_PATHS = {"animal_or_pet_service", "education", "real_estate_service", "social_or_community_service", "manufacturer"}


def is_food(name, path):
    if path[:1] == ["food_and_drink"]:
        return True
    return bool(FOOD_NAMES.search(name)) and not NOT_SHOPS.search(name) and not NOT_FOOD_PATHS & set(path)


def kind_of(path, name=""):
    if path[:1] != ["food_and_drink"]:
        return "cafe" if "咖啡" in name or "茶飲" in name else "bakery" if re.search("蛋糕|烘焙|麵包", name) else "food"
    if "alcoholic_beverage_venue" in path or "gastropub" in path:
        return "bar"
    if "bakery" in path:
        return "bakery"
    return "cafe" if CAFES & set(path) else "food"


def clean_name(name):
    name = re.sub(r"\s+", " ", name or "").strip()
    name = re.sub(r"[\s\-_|｜(（【]*(官方)?粉絲(團|專頁|頁)[)）】]*$", "", name).strip()
    # 只有地名、路名、門牌的不是店名（「新北市新莊區中華路」）。
    if len(name) < 2 or len(name) > 60 or re.fullmatch(r"[\d\W]+", name):
        return ""
    if re.fullmatch(r"(.{2}[市縣])?(.{1,3}[區鄉鎮市])?(.{1,8}[路街])?(.段)?[\d之巷弄號樓、\-]*", name) and re.search(r"[市縣區鄉鎮路街號]", name[-1]):
        if re.match(r".{2}[市縣]", name) or re.search(r"\d", name):
            return ""
    return name


def clean_address(raw):
    text = re.sub(r"\s+", " ", raw.get("freeform") or "").strip()
    area = DISTRICTS.get(re.sub(r"\D", "", raw.get("postcode") or "")[:3], "")
    if not text:
        return area or raw.get("locality") or ""
    full = re.search(r"[^\d\s,，]{2}[市縣][^\d\s]{1,3}[區鄉鎮市].*", text)
    if full:
        return full.group(0).replace("臺", "台")
    text = re.sub(r"\bNo\. (\d+)號", r"No. \1", text)
    text = re.sub(r"號號", "號", text)
    if re.search(r"[A-Za-z]{2,}", text):
        return f"{area} {text}".strip()
    return area + text if area and not text.startswith(area[:2]) else text


def clean_phone(phones):
    digits = re.sub(r"\D", "", (phones or [""])[0] or "")
    if not digits.startswith("886"):
        return ""
    local = digits[3:].lstrip("0")
    if len(local) not in (8, 9):
        return ""
    if local[0] == "9":
        return f"0{local[:3]}-{local[3:6]}-{local[6:]}" if len(local) == 9 else ""
    return f"0{local[0]}-{local[1:-4]}-{local[-4:]}"


def meters(a, b):
    return math.hypot((a[1] - b[1]) * 111_000, (a[2] - b[2]) * 111_000 * math.cos(math.radians(a[1])))


def latest_release():
    url = f"https://{BUCKET}.s3.amazonaws.com/?list-type=2&prefix=release/&delimiter=/"
    text = urllib.request.urlopen(url, timeout=60).read().decode()
    return sorted(set(re.findall(r"release/(\d[\d.\-]*)/", text)))[-1]


def read_area(release, box):
    import pyarrow.compute as pc
    import pyarrow.dataset as ds
    from pyarrow import fs
    source = ds.dataset(f"{BUCKET}/release/{release}/theme=places/type=place/", format="parquet",
                        filesystem=fs.S3FileSystem(anonymous=True, region="us-west-2"))
    south, west, north, east = box
    x, y = pc.field("bbox", "xmin"), pc.field("bbox", "ymin")
    columns = ["names", "bbox", "taxonomy", "confidence", "addresses", "phones", "operating_status"]
    return source.to_table(columns=columns, filter=(x >= west) & (x < east) & (y >= south) & (y < north)).to_pylist()


def shops(rows):
    """整理好的店，信心高的在前；同名 80 公尺內只留一個。"""
    result, seen = [], collections.defaultdict(list)
    for row in sorted(rows, key=lambda r: -(r["confidence"] or 0)):
        path = (row["taxonomy"] or {}).get("hierarchy") or []
        if (row["confidence"] or 0) < MIN_CONFIDENCE:
            continue
        if "closed" in (row["operating_status"] or ""):
            continue
        name = clean_name((row["names"] or {}).get("primary"))
        if not name or not is_food(name, path):
            continue
        cuisine = next((CUISINES[p] for p in reversed(path) if p in CUISINES), "")
        shop = [name, round(row["bbox"]["ymin"], 5), round(row["bbox"]["xmin"], 5), kind_of(path, name),
                clean_phone(row["phones"]), clean_address((row["addresses"] or [{}])[0] or {}), cuisine]
        key = re.sub(r"\W", "", name).lower()
        if any(meters(shop, other) < 80 for other in seen[key]):
            continue
        seen[key].append(shop)
        result.append(shop)
    return result


def main(folder):
    folder = pathlib.Path(folder)
    release = latest_release()
    cells = collections.defaultdict(list)
    for name, box in AREAS.items():
        found = shops(read_area(release, box))
        print(name, len(found))
        for shop in found:
            cells[f"{math.floor(shop[1] * 20 + 1e-6)}_{math.floor(shop[2] * 20 + 1e-6)}"].append(shop)
    count = sum(map(len, cells.values()))
    index = folder / "index.json"
    old = json.loads(index.read_text())["count"] if index.exists() else 0
    if count < old * 0.6 or not count:
        sys.exit(f"只有 {count} 筆，比舊的 {old} 筆少太多，不換")
    folder.mkdir(parents=True, exist_ok=True)
    for path in folder.glob("*_*.json"):
        path.unlink()
    for cell, items in cells.items():
        lines = ",\n".join(json.dumps(s, ensure_ascii=False, separators=(",", ":")) for s in sorted(items, key=lambda s: (s[1], s[2], s[0])))
        (folder / f"{cell}.json").write_text("[\n" + lines + "\n]\n")
    index.write_text(json.dumps({
        "format": 1, "version": release, "updated": datetime.date.today().isoformat(), "count": count,
        "source": "Overture Maps Foundation, overturemaps.org",
        "license": "https://cdla.dev/permissive-2-0/ (Foursquare: Apache-2.0, AllThePlaces: CC0-1.0)",
        # 整個範圍的格子都列（沒有店的格子也算涵蓋），App 才知道這一帶有沒有資料。
        "areas": [{"id": k, "bbox": list(v)} for k, v in AREAS.items()],
        "cells": {c: len(v) for c, v in sorted(cells.items())}}, ensure_ascii=False, indent=1) + "\n")
    print("共", count, "筆，", len(cells), "塊，版本", release)


if __name__ == "__main__":
    main(sys.argv[1])
