"""每月分四批更新；手動執行時也可以只選一個地區。"""
import json
import os

BATCHES = {
    "batch-1": ["tokyo", "taiwan-food"],
    "batch-2": ["osaka", "kyoto"],
    "batch-3": ["taipei", "seoul", "taiwan-camp"],
    "batch-4": ["taichung", "tainan", "kaohsiung"],
}
SCHEDULES = {
    "37 17 1 * *": "batch-1",
    "37 17 8 * *": "batch-2",
    "37 17 15 * *": "batch-3",
    "37 17 22 * *": "batch-4",
}


def select_regions(schedule="", selection="batch-1"):
    selection = SCHEDULES[schedule] if schedule in SCHEDULES else selection
    if selection in BATCHES:
        return BATCHES[selection]
    if selection in {region for batch in BATCHES.values() for region in batch}:
        return [selection]
    raise ValueError(f"未知的地區或批次：{selection}")


if __name__ == "__main__":
    print(json.dumps(select_regions(os.environ.get("SCHEDULE", ""),
                                    os.environ.get("SELECTION") or "batch-1"),
                     separators=(",", ":")))
