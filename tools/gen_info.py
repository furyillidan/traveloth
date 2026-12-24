"""產生景點介紹，切成小塊放在 info/（App 的 PlaceInfo.swift 點開地點時才下載那附近的）。

用法：python3 tools/gen_info.py info                    （只用標準函式庫；下載觀光署的，維基百科的沿用 info/ 裡現有的）
      python3 tools/gen_info.py info --wiki             （維基百科也重抓；限制每分鐘約 10 次，要三、四個小時）
      python3 tools/gen_info.py info --wiki=new         （只抓還沒有介紹的地區；也可以 --wiki=1/3 分三次、--wiki=paris,rome）
      python3 tools/gen_info.py info [--wiki] 某個.zip   （用已經下載好的 Attraction-json.zip）

- App 只認格式、不認來源：要加國家、加英文、換來源、修名字對不上，都只改這裡，不用更新 App。
- index.json
    format   格式版本，App 只讀 1。只加欄位不用動；改掉舊欄位的意思才加，而且舊的 App 會整份不讀。
    sources  來源代號 → 要顯示的出處文字（授權規定一定要顯示），App 照著印。
    strip    比對名字時去掉的開頭、結尾（「台南五妃廟」＝「五妃廟」、「大坡池風景區」＝「大坡池」），App 照著用。
    reach    從地點往外找幾公尺內的介紹。
    cells    有資料的格子 → 內容代號；代號沒變手機就不重新下載。
- <緯度×20>_<經度×20>.json（0.05 度一塊，跟 shops/ 一樣）：一行一個地方
    n  名字；第一個是顯示用的，後面是比對用的別名（已經正規化）
    p  [緯度, 經度]
    r  幾公尺內名字對得上才算同一個地方
    t  介紹，語言代號 → 文字（zh-Hant、en）；App 用介面的語言，沒有那個語言就不顯示
    s  來源代號
    k  種類（sight…，跟 shops/ 的種類一樣）；有寫的搜尋分頁才會列出來
    a  地址
    w  維基資料的編號（App 不讀，方便查是哪一條）
- 來源：台灣景點先用觀光署的（tad，政府資料開放授權條款第 1 版），其他地方、英文、觀光署沒有的用維基百科（wiki，CC BY-SA 4.0，見 gen_wiki.py）。
- 介紹一定要連出處一起顯示。不要跟 places/（ODbL）、shops/（CDLA）混成同一個檔。
"""
import collections
import datetime
import hashlib
import html
import io
import json
import math
import pathlib
import re
import sys
import unicodedata
import urllib.request
import zipfile

import gen_wiki

URL = "https://media.taiwan.net.tw/XMLReleaseAll_public/v2.0/Zh_tw/Attraction-json.zip"
MIN_TEXT, MAX_TEXT = 30, 500
REACH = 3000

CITIES = "台北 新北 基隆 桃園 新竹 苗栗 台中 彰化 南投 雲林 嘉義 台南 高雄 屏東 宜蘭 花蓮 台東 澎湖 金門 馬祖 連江".split()
STRIP = {
    "prefix": sorted({c + s for c in CITIES for s in ("市立", "縣立", "市", "縣", "")} | {"台灣", "國立", "國定古蹟", "市定古蹟", "縣定古蹟", "沖繩", "日本", "東京", "京都", "大阪", "首爾", "釜山", "濟州", "曼谷", "新加坡", "香港", "澳門"},
                     key=lambda s: (-len(s), s)),
    "suffix": ["國家風景區", "風景特定區", "風景區", "遊憩區", "遊客中心", "觀光園區", "園區", "景觀區"],
}
WIDE = re.compile(r"國家公園|風景區|遊樂區|遊憩區|步道|車道|古道|濕地|海灘|沙灘|老街|[山湖潭溪島]$")


def plain(name):
    """比對用的名字：全形轉半形、小寫、臺→台，只留文字和數字。App 的 PlaceInfo.plain 要一樣。"""
    text = unicodedata.normalize("NFKC", name).lower().replace("臺", "台")
    return "".join(c for c in text if c.isalnum())


def core(text):
    """去掉一個開頭、一個結尾；剩不到兩個字就不去。App 的 PlaceInfo.core 要一樣。"""
    for word in STRIP["prefix"]:
        if text.startswith(word) and len(text) - len(word) >= 2:
            text = text[len(word):]
            break
    for word in STRIP["suffix"]:
        if text.endswith(word) and len(text) - len(word) >= 2:
            text = text[:-len(word)]
            break
    return text


def aliases(name, others):
    """「法鼓山_農禪寺」「奎閣(魁星樓)」這種寫法拆開，每一段都可以對。"""
    parts = [name, re.sub(r"[（(【].*?[)）】]", "", name), *re.findall(r"[（(](.*?)[)）]", name), *others]
    for text in list(parts):
        parts += re.split(r"[_/／﹣－|｜]| - ", text)
    names = [plain(p) for p in parts]
    return list(dict.fromkeys(n for n in names if len(n) >= 2))


def clean(text):
    text = html.unescape(re.sub(r"<!--.*?(-->|$)|<[^>]+>", " ", text, flags=re.S))
    text = re.sub(r"https?://\S+", "", text)
    text = re.sub(r"\s*\n\s*|[ \t\u3000]{2,}", "\n", text.strip())
    if len(text) <= MAX_TEXT:
        return text
    cut = text[:MAX_TEXT]
    end = max(cut.rfind(c) for c in "。！？!?")
    return cut[:end + 1] if end > MAX_TEXT // 3 else cut.rstrip() + "…"


def meters(a, b):
    return math.hypot((a[0] - b[0]) * 111_000, (a[1] - b[1]) * 111_000 * math.cos(math.radians(a[0])))


def nearby(items):
    """回傳函式：某一點附近（自己和周圍八格，約 5 公里）的項目。"""
    grid = collections.defaultdict(list)
    for item in items:
        grid[int(item["p"][0] * 20), int(item["p"][1] * 20)].append(item)
    return lambda p: [i for x in (-1, 0, 1) for y in (-1, 0, 1) for i in grid.get((int(p[0] * 20) + x, int(p[1] * 20) + y), ())]


def taiwan(archive):
    with zipfile.ZipFile(archive) as z:
        rows = json.loads(z.read("AttractionList.json").decode("utf-8-sig"))
    rows = next(v for v in rows.values() if isinstance(v, list))
    items = []
    for row in rows:
        name, text = " ".join(row["AttractionName"].split()), clean(row.get("Description") or "")
        lat, lon = row.get("PositionLat") or 0, row.get("PositionLon") or 0
        if len(text) < MIN_TEXT or not (21.8 < lat < 26.5 and 118 < lon < 122.2) or str(row.get("ServiceStatus")) == "0":
            continue
        address = row.get("PostalAddress") or {}
        city = address.get("City") or ""
        items.append({
            "n": [name], "names": aliases(name, row.get("AlternateNames") or []), "p": [round(lat, 5), round(lon, 5)],
            "r": 3000 if WIDE.search(name) else 600, "t": {"zh-Hant": text}, "s": "tad",
            # 沒有正常開放的（整修、災後封閉）只給介紹，不在搜尋裡推薦。
            "k": "sight" if str(row.get("ServiceStatus")) == "1" and str(row.get("IsPublicAccess")) == "1" else "",
            "a": city + (address.get("Town") or "") + (address.get("StreetAddress") or "") if city else "", "city": city})
    # 座標填錯的（地址寫的縣市在附近幾乎沒有別人）不收。
    around, kept = nearby(items), []
    for item in items:
        near = around(item["p"])
        if len(near) >= 10 and item["city"] and sum(i["city"] == item["city"] for i in near) < max(2, len(near) * 0.02):
            print("座標和地址對不上，不收：", item["n"][0], item["a"])
            continue
        kept.append(item)
    return kept


def finish(items):
    """同一個地方只留介紹最長的；別名在附近有好幾個人用就不算數（「大溪木藝生態博物館」底下有十幾棟）。"""
    around, gone = nearby(items), set()
    for item in items:
        for other in around(item["p"]):
            if other is not item and id(other) not in gone and id(item) not in gone and plain(other["n"][0]) == plain(item["n"][0]) \
                    and meters(item["p"], other["p"]) < 600:
                gone.add(id(min(item, other, key=lambda i: len(str(i["t"])))))
    items = [i for i in items if id(i) not in gone]
    around, result = nearby(items), []
    for item in items:   # 附近的都要比，先算好才快
        item["every"] = {plain(item["n"][0]), *item["names"], *map(core, item["names"])}
    for item in items:
        own = plain(item["n"][0])
        near = [o for o in around(item["p"]) if o is not item]
        extra = []
        for name in dict.fromkeys(v for n in item["names"] for v in (n, core(n))):
            taken = any(name in o["every"] for o in near)
            if name != own and len(name) >= 2 and not taken and name not in CITIES:
                extra.append(name)
        entry = {"n": item["n"] + [own] * (own != item["n"][0]) + extra}
        entry.update((k, item[k]) for k in ("p", "r", "t", "s", "k", "a") if item[k])
        if "id" in item:
            entry["w"] = item["id"]
        result.append(entry)
    return result


def stored(folder):
    """info/ 裡現有的維基百科項目（別名都在 n 裡）。"""
    rows = [i for path in sorted(pathlib.Path(folder).glob("*_*.json")) for i in json.loads(path.read_text()) if i["s"] == "wiki"]
    return [{"k": "", "a": "", "city": "", **i, "n": i["n"][:1], "names": [plain(n) for n in [*i["n"], *gen_wiki.MORE_NAMES.get(i["w"], [])]], "id": i["w"]} for i in rows]


def refreshed(old, scope):
    """只重抓一部分：那幾塊用新的，其他沿用現有的。"""
    add = scope.startswith("+")   # +paris,rome、+all：只補缺的，已經有的不動也不重抓（改了收錄規則時用）
    parts = gen_wiki.choose(scope.lstrip("+"), [i["p"] for i in old])
    print("這次抓", len(parts), "塊", flush=True)
    if not parts:
        return old
    new = gen_wiki.items(plain, clean, MIN_TEXT, parts, {i["id"] for i in old} if add else ())
    if add:
        print("補了", len(new), "筆：", [i["n"][0] for i in new][:300])
        return old + new
    ids, before = {i["id"] for i in new}, sum(any(gen_wiki.inside(i["p"], b) for b in parts) for i in old)
    if len(new) < before * 0.6:
        sys.exit(f"這幾塊只抓到 {len(new)} 筆，比舊的 {before} 筆少太多，不換")
    return [i for i in old if i["id"] not in ids and not any(gen_wiki.inside(i["p"], b) for b in parts)] + new


def wikipedia(official, found):
    """維基百科的；觀光署已經有中文介紹的地方只補英文，也不重複列在搜尋結果。"""
    around, kept = nearby(official), []
    for item in found:
        names = {v for n in item["names"] for v in (n, core(n))}
        same = [o for o in around(item["p"]) if meters(o["p"], item["p"]) <= max(o["r"], item["r"])
                and names & {v for n in o["names"] for v in (n, core(n))}]
        if same:
            item["k"] = ""
            # 觀光署的叫「西門町商圈」、維基百科叫「西門町」：兩個名字都要查得到，就兩份都留。
            if {plain(item["n"][0]), core(plain(item["n"][0]))} & {v for o in same for n in o["names"] for v in (n, core(n))}:
                item["t"].pop("zh-Hant", None)
        if item["t"]:
            kept.append(item)
    return kept


def write(folder, items):
    folder = pathlib.Path(folder)
    index = folder / "index.json"
    old = json.loads(index.read_text())["count"] if index.exists() else 0
    if not items or len(items) < old * 0.6:
        sys.exit(f"只有 {len(items)} 筆，比舊的 {old} 筆少太多，不換")
    cells = collections.defaultdict(list)
    for item in items:
        cells[f"{math.floor(item['p'][0] * 20 + 1e-6)}_{math.floor(item['p'][1] * 20 + 1e-6)}"].append(item)
    folder.mkdir(parents=True, exist_ok=True)
    for path in folder.glob("*_*.json"):
        path.unlink()
    codes = {}
    for cell, group in sorted(cells.items()):
        lines = ",\n".join(json.dumps(i, ensure_ascii=False, separators=(",", ":")) for i in sorted(group, key=lambda i: (i["p"], i["n"])))
        data = ("[\n" + lines + "\n]\n").encode()
        codes[cell] = hashlib.sha256(data).hexdigest()[:10]
        (folder / f"{cell}.json").write_bytes(data)
    year = datetime.date.today().year
    index.write_text(json.dumps({
        "format": 1, "updated": datetime.date.today().isoformat(), "count": len(items), "reach": REACH,
        "sources": {"tad": f"資料來源：交通部觀光署 {year}「觀光資訊資料庫」，依政府資料開放授權條款第 1 版（data.gov.tw/license）使用",
                    "wiki": "資料來源：維基百科 Wikipedia（CC BY-SA 4.0），內容有刪節"},
        "strip": STRIP, "cells": codes}, ensure_ascii=False, indent=1) + "\n")
    print("共", len(items), "筆，", len(cells), "塊")


def main(folder, *options):
    archive = next((o for o in options if not o.startswith("--wiki")), None)
    if archive is None:
        request = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
        archive = io.BytesIO(urllib.request.urlopen(request, timeout=120).read())
    official = taiwan(archive)
    scope = next((o.partition("=")[2] or "all" for o in options if o.startswith("--wiki")), None)
    wiki = wikipedia(official, refreshed(stored(folder), scope) if scope else stored(folder))
    if len(wiki) < 10_000:
        sys.exit(f"維基百科只有 {len(wiki)} 筆，不換")
    write(folder, finish(official) + finish(wiki))


if __name__ == "__main__":
    main(*sys.argv[1:])
