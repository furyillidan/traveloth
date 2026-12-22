"""按月先更新台灣，再更新日港韓及其他旅遊城市。"""
import os
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

BASE = "https://download.geofabrik.de/asia/"
SOURCES = {
    "taiwan": "taiwan-latest.osm.pbf",
    "kanto": "japan/kanto-latest.osm.pbf",
    "kansai": "japan/kansai-latest.osm.pbf",
    "hong-kong": "china/hong-kong-latest.osm.pbf",
    "korea": "south-korea-latest.osm.pbf",
    "thailand": "thailand-latest.osm.pbf",
    "malaysia": "malaysia-singapore-brunei/malaysia-singapore-brunei-latest.osm.pbf",
    "vietnam": "vietnam-latest.osm.pbf",
    "philippines": "philippines-latest.osm.pbf",
}
BATCHES = {
    "tw-north-central": ("taiwan", ["taipei", "taichung"]),
    "tw-south": ("taiwan", ["tainan", "kaohsiung"]),
    "tw-extra": ("taiwan", ["taiwan-food", "taiwan-sight", "taiwan-camp"]),
    "japan-east": ("kanto", ["tokyo", "yokohama"]),
    "japan-west": ("kansai", ["osaka", "kyoto", "nara", "kobe"]),
    "hong-kong": ("hong-kong", ["hong-kong"]),
    "korea": ("korea", ["seoul", "busan"]),
    "thailand": ("thailand", ["bangkok"]),
    "malaysia-singapore": ("malaysia", ["kuala-lumpur", "singapore"]),
    "vietnam": ("vietnam", ["hanoi", "ho-chi-minh"]),
    "philippines": ("philippines", ["manila", "cebu"]),
}
DAYS = [1, 3, 5, 8, 10, 12, 14, 17, 20, 23, 26]
SCHEDULES = {f"37 17 {day} * *": batch for day, batch in zip(DAYS, BATCHES)}


def select(schedule="", selection="tw-north-central", versions=None, month=None):
    batch = SCHEDULES.get(schedule, selection)
    # 定期執行時，台灣有尚未更新的地區就先補跑。手動選擇可直接執行指定地區。
    if schedule in SCHEDULES and not batch.startswith("tw-") and versions is not None:
        month = month or datetime.now(timezone.utc).strftime("%Y-%m")
        for name, (source, regions) in BATCHES.items():
            if not name.startswith("tw-"):
                continue
            missing = [r for r in regions if not versions.get(r, "").startswith(month)]
            if missing:
                print(f"先補跑台灣地區：{' '.join(missing)}", file=sys.stderr)
                return source, missing
    if batch in BATCHES:
        source, regions = BATCHES[batch]
        return source, regions
    for source, regions in BATCHES.values():
        if batch in regions:
            return source, [batch]
    raise ValueError(f"未知的地區或批次：{batch}")


if __name__ == "__main__":
    index = json.loads(Path("places/index.json").read_text(encoding="utf-8"))
    versions = {r["id"]: r.get("version", "") for r in index["regions"]}
    selection = os.environ.get("SELECTION") or "tw-north-central"
    schedule = os.environ.get("SCHEDULE", "")
    # 手動選 all：每一批都跑一次（還沒發佈前先把全部地區跑一輪用）。
    if not schedule and selection == "all":
        chosen = [(name, source, regions) for name, (source, regions) in BATCHES.items()]
    else:
        source, regions = select(schedule, selection, versions)
        chosen = [(selection if not schedule else SCHEDULES.get(schedule, selection), source, regions)]
    batches = [{"name": name, "url": BASE + SOURCES[source], "regions": " ".join(regions)}
               for name, source, regions in chosen]
    print("batches=" + json.dumps(batches, ensure_ascii=False))
