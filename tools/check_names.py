"""整份名單檢查：手工整理的景點和中文叫法，這次更新後還在不在。check_data.py 只抽查幾百個，這裡全部查。

用法：python3 tools/check_names.py shops      （店家更新後跑，結果寫到 tools/names_report.json，跟上一次的比）

三種問題：
- missing：景點用中文名搜不到了（多半是跟別家併錯）。
- unused：中文叫法一家都對不到（店改名、歇業，或規則寫錯）。
- ours：來源沒有這個景點，只有我們照名單補的那筆。原本有、這次才變成這樣的，可能歇業或改名，要去查。
平常只列出來、不擋更新；這次新少的（missing＋unused）超過名單的 5% 才擋，表示來源或規則壞了。
"""
import collections
import json
import math
import os
import pathlib
import sys

import gen_info
import gen_shops
import shops_abroad
import shops_names

REPORT = pathlib.Path(__file__).with_name("names_report.json")
TOO_MANY = 0.05
TITLES = {"missing": "搜不到的景點", "unused": "對不到店的中文叫法", "ours": "來源沒有、靠我們補的景點（新增的可能是歇業或改名）"}


def read(folder):
    """{格子: 店}、{國家: 店}。"""
    cells = {p.stem: json.loads(p.read_text()) for p in pathlib.Path(folder).glob("*_*.json")}
    countries = collections.defaultdict(list)
    for name, shops in cells.items():
        y, x = map(int, name.split("_"))
        lat, lon = (y + 0.5) / 20, (x + 0.5) / 20
        for country, areas in gen_shops.ABROAD.items():
            if any(s <= lat <= n and w <= lon <= e for s, w, n, e in areas.values()):
                countries[country] += shops
                break
    return cells, countries


def sights(cells):
    missing, ours = [], []
    for country, rows in shops_abroad.FAMOUS_ROWS.items():
        for _, _, words, lat, lon in rows:
            name = words.split()[0]
            y, x = math.floor(lat * 20 + 1e-6), math.floor(lon * 20 + 1e-6)
            near = [s for a in (-1, 0, 1) for b in (-1, 0, 1) for s in cells.get(f"{y + a}_{x + b}", [])
                    if gen_info.meters((lat, lon), s[1:3]) <= 1500 and gen_info.plain(name) in gen_info.plain(s[0] + s[7])]
            if not near:
                missing.append(f"{country} {name}")
            elif all(s[1:3] == [lat, lon] and not (s[4] or s[5] or s[6]) for s in near):   # 照表補的：座標一模一樣、沒有電話地址
                ours.append(f"{country} {name}")
    return missing, ours


def unused(countries):
    result = []
    for country, shops in countries.items():
        text = "\n".join(f"{s[0]} {s[7]}" for s in shops)
        rules = [r for r in shops_abroad.WORDS.get(country, []) if r] + shops_names.PLACES.get(country, []) + shops_names.SHOPS.get(country, [])
        result += [f"{country} {words.split()[0]}" for _, words in rules if words.strip() and words.split()[0] not in text]
    return result, sum(len([r for r in shops_abroad.WORDS.get(c, []) if r]) + len(shops_names.PLACES.get(c, [])) + len(shops_names.SHOPS.get(c, [])) for c in countries)


def main(folder):
    cells, countries = read(folder)
    missing, ours = sights(cells)
    lost, rules = unused(countries)
    total = sum(map(len, shops_abroad.FAMOUS_ROWS.values())) + rules
    now = {"missing": sorted(set(missing)), "unused": sorted(set(lost)), "ours": sorted(set(ours))}
    old = json.loads(REPORT.read_text()) if REPORT.exists() else None
    new = {k: [n for n in v if old and n not in old[k]] for k, v in now.items()}
    lines = ["## 整份名單檢查", f"共 {total} 個景點和中文叫法。" + ("" if old else "第一次查，沒有上一次可以比。")]
    for key, title in TITLES.items():
        lines.append(f"- {title}：{len(now[key])} 個，這次新增 {len(new[key])} 個" + (f"：{'、'.join(new[key])}" if new[key] else ""))
    print("\n".join(lines))
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as summary:
            summary.write("\n".join(lines) + "\n")
    gone = len(new["missing"]) + len(new["unused"])
    if gone > total * TOO_MANY:
        sys.exit(f"名單一次少了 {gone} 個，不換")
    if any(new.values()):
        print(f"::warning::名單這次有變動：搜不到 {len(new['missing'])}、叫法失效 {len(new['unused'])}、來源沒有了 {len(new['ours'])}")
    REPORT.write_text(json.dumps({"total": total, **now}, ensure_ascii=False, indent=1) + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
