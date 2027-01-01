"""同一家店列了兩次的合成一筆，和店名就看得出歇業、不是店的不收。

來源常把同一家店用中文、英文各登一次（「旺記冰室」「Mon Kee Cafe」），或多寫幾個字（「隆興」「隆興太宰府店」）。
- 寧可漏掉也不要合錯：電話不一樣的不合；商場、飯店裡很多家共用一支電話的也不合。
- 合掉的店名放進第八欄關鍵字，用哪個名字都還搜得到。
"""
import collections
import difflib
import math
import re
import unicodedata

NEAR = 80        # 公尺
FAR = 150        # 店名、門牌都一樣的放寬到這裡
FOOD = {"food", "cafe", "bakery", "bar"}

GONE = re.compile(
    # 便利商店（故意不收，這些是分類寫成餐飲混進來的）、車站候車室、會員休息室。
    r"^(ナチュラル)?(セブン.{0,2}イレブン|ファミリーマート|ローソン|ミニストップ)(?!.*両替)|^(全家 ?)?(7.?-?eleven|family ?mart|circle k)\b(?!.*(hotel|motel|โรงแรม))|^(?!.*(喫茶|亭|屋|デリカ|旬菜)).+待合室[）)]?$|^イオンラウンジ|"
    r"^乳頭温泉鶴の湯本陣$|"   # 來源位置差 2 公里（山裡會走錯），places/ 那筆才對
    r"已(永久|暫時)?(歇業|停業|結業|搬遷|搬走|搬家|搬至|搬到)|永久(歇業|停業)|歇業中|停業中|休業中|暫停營業|暫停接單|店面搬遷中|搬遷中|[（(]?搬遷至|"
    r"閉店(?!時間|前)|閉業|移転(中|準備中|しました)|に移転|폐업|영업종료|ปิดกิจการ|ปิดถาวร|đã đóng cửa|(permanently|temporarily) closed", re.I)
# 停車場、訂位專線、員工餐廳、廁所。
NOT_OPEN = re.compile(
    "(停車場|駐車場|駐車場入口|주차장|Parking Lot)([（(].*)?$|予約専用|求人|員工餐廳|社員食堂|구내식당|公共廁所|(?<!里)廁所$|三樓廁所|無障礙廁所|景觀廁所|トイレ$|測試網頁|直播測試", re.I)
KEEP_OPEN = re.compile("有.{0,4}停車場|^洋食レストラン 停車場|^停車場$|免費停車場|附.{0,6}停車場")
# 只寫縣市、區的不是店名（「熊本県熊本市」「西宮市羽衣町」）。
ONLY_PLACE = re.compile("(.{2,3}[都道府県].{1,5}[市区町村郡]|.{2,4}市.{1,4}[区町])$")
# 太普通的字，不能拿來當「店名包含店名」的證據。
COMMON = {"cafe", "coffee", "bakery", "restaurant", "bar", "hotel", "hostel", "kitchen", "noodle", "noodles", "food", "house", "shop", "store", "market",
          "sushi", "ramen", "pizza", "burger", "bistro", "tea", "garden", "grill", "thai", "thaifood", "seafood", "streetfood", "guesthouse", "resort", "spa", "massage",
          "餐廳", "咖啡", "咖啡廳", "小吃", "小吃店", "早餐", "早餐店", "麵店", "便當", "火鍋", "食堂", "美食", "美食廣場", "美食街", "食店", "茶餐廳", "冰室", "酒家", "海鮮", "民宿", "飯店", "旅館",
          "居酒屋", "焼肉", "焼鳥", "寿司", "カフェ", "ラーメン", "レストラン", "食堂", "うどん", "そば", "ホテル", "弁当", "酒場", "喫茶", "喫茶店",
          "식당", "카페", "커피", "분식", "치킨", "호텔", "맛집", "포차", "만두집", "국밥", "국수", "칼국수", "ร้านอาหาร", "ก๋วยเตี๋ยว", "กาแฟ", "คาเฟ่", "ร้านกาแฟ", "อาหารตามสั่ง", "ส้มตำ", "ครัว"}
# 商場、大樓的名字：「荃灣廣場」不是裡面的那家火鍋店。
BUILDING = re.compile("廣場|商場|百貨|中心|大廈|市場|車站|機場|モール|イオン|駅|空港|ビル|西武|伊勢丹|高島屋|백화점|시장|역$|공항|mall|plaza|centre|center|tower|station|airport|market|square|building|central|point$|^ตลาด", re.I)


# 「2025/11/01～2026/01/31 暫停營業」過了就會再開。
UNTIL = re.compile(r"\d+/\d+\s*[～~\-－至到]\s*\d+")


def is_gone(name):
    return bool((GONE.search(name) and not UNTIL.search(name)) or (NOT_OPEN.search(name) and not KEEP_OPEN.search(name)) or ONLY_PLACE.fullmatch(name))


def simple(name):
    """比對用：去掉後面加的中文說明、空白、符號，全形半形一樣。"""
    name = unicodedata.normalize("NFKC", re.sub("（[^（）]*）$", "", name)).replace("臺", "台")
    # 泰文、天城文的母音聲調不算 \w，不能去掉。
    return "".join(c for c in name if unicodedata.category(c)[0] in "LNM").lower()


def script(name):
    """這個名字用的字：a 英文、其他（中日韓泰越）。"""
    return {"a" if c < "\u0250" or "\u1e00" <= c <= "\u1eff" else "x" for c in simple(name) if c.isalpha()}


# 只寫分店名的（「三多店」「大直門市」）。
BRANCH = re.compile(".{1,8}(店|門市|支店|점)$")
# 「湯 @ 美食街」「甜點 by 咖啡店」：後面那個是另一家。
JOINED = re.compile(r"[@&＆+]|\b(at|by|in|x)\b", re.I)


def contains(first, second, a, b, sure):
    """短的是不是長的店名的開頭或結尾，而且短的夠特別。sure：電話一樣，可以寬一點。"""
    if len(a) > len(b):
        first, second, a, b = second, first, b, a
    short, long, starts = a, b, b.startswith(a)
    if short in COMMON or BUILDING.search(short) or not (starts or long.endswith(short)):
        return False
    rest = long[len(short):] if starts else long[:-len(short)]
    if starts and rest.isdigit():   # 「紅花飯店」「紅花飯店 2」是兩家
        return False
    if not sure and not starts and (JOINED.search(second) or (len(short) <= 6 and BRANCH.fullmatch(short) and re.search("三越|百貨|SOGO|" + BUILDING.pattern, rest, re.I))):
        return False
    if short.isascii():
        if not sure:   # 要在字和字中間斷開，Hanur 不是 Hanuri
            words = [fold(simple(w)) for w in re.split(r"[^\w'’]+", second) if simple(w)]
            if not any("".join(words[:i] if starts else words[-i:]) == short for i in range(1, len(words) + 1)):
                return False
        return len(short) >= 5
    return len(short) >= 3 or (len(short) == 2 and rest.isascii())


# 每家都有的字，比名字像不像的時候不算。
FILLER = re.compile(r"\b(bakery|kopitiam|nhật bản|korean|japanese|cafe|café|coffee|restaurants?|bar|hotel|hostel|guest ?house|resort|kitchen|food|house|shop|store|chicken|rice|seafood|noodles?|bistro|nhà hàng|quán|khách sạn|homestay|the|and|of)\b|ร้านอาหาร|ร้าน|餐廳|咖啡|飯店|旅館|民宿|小吃|美食|料理|食堂|ホテル|カフェ|レストラン|居酒屋|식당|카페|커피|호텔", re.I)


def alike(a, b):
    a, b = (simple(FILLER.sub(" ", n)) for n in (a, b))
    return min(len(a), len(b)) >= 2 and re.sub(r"\D", "", a) == re.sub(r"\D", "", b) and difflib.SequenceMatcher(None, a, b).ratio() >= 0.7


def fold(text):
    """é→e、Bắp→bap；只動英文字母上的符號，日文濁音、泰文不動。"""
    out = []
    for c in unicodedata.normalize("NFD", text):
        if unicodedata.combining(c) and out and out[-1].isascii():
            continue
        out.append("d" if c == "đ" else c)
    return unicodedata.normalize("NFC", "".join(out))


def core(name):
    """去掉「餐廳、咖啡」這種每家都有的字，剩下的店名。"""
    return fold(simple(FILLER.sub(" ", re.sub("（[^（）]*）$", "", name))))


def same_door(a, b):
    """地址裡的數字：少的那邊全部都在另一邊（「1丁目2-3」「1-2-3」）。"""
    a, b = (set(re.findall(r"\d+", unicodedata.normalize("NFKC", x))) for x in (a, b))
    return bool(a and b) and (a <= b or b <= a)


def same_core(a, b, whole):
    """whole：剩下的要一模一樣；不然一個包含另一個就算。"""
    if BUILDING.search(a) or BUILDING.search(b):
        return False
    a, b = core(a), core(b)
    if len(a) > len(b):
        a, b = b, a
    if len(a) < (4 if a.isascii() else 3) or a in COMMON or re.sub(r"\D", "", a) != re.sub(r"\D", "", b):
        return False
    return a == b if whole else a in b


def family(kind):
    return "food" if kind in FOOD else kind


def is_same(a, b, na, nb, away, shared):
    """shared：這支電話總共有幾筆在用。"""
    if family(a[3]) != family(b[3]) or not na or not nb:
        return False
    if a[4] and b[4] and a[4] != b[4]:
        return False
    if away > NEAR:   # 座標差比較多的：店名完全一樣，電話或門牌也一樣
        return na == nb and (bool(a[4] and a[4] == b[4] and shared <= 2) or same_door(a[5], b[5]))
    if a[4] and a[4] == b[4]:
        if na == nb or contains(a[0], b[0], na, nb, True):
            return True
        if shared > 2:
            return False
        if alike(a[0], b[0]):
            return True
        if same_door(a[5], b[5]) and same_core(a[0], b[0], False):
            return True
        # 一個只有英文、一個完全沒有英文：同一家的兩種寫法。
        return away <= 50 and sorted(map(sorted, (script(a[0]), script(b[0])))) == [["a"], ["x"]]
    # 有一筆沒電話：靠名字和很近。
    if na == nb:
        return True
    if away <= 30 and same_door(a[5], b[5]) and same_core(a[0], b[0], True):
        return True
    return a[3] not in ("sight", "temple", "market", "mall") and away <= 30 and contains(a[0], b[0], na, nb, False)


def merge(found, country):
    """合好的；順序不變（前面的比較可靠）。"""
    found = [s for s in found if not is_gone(s[0])]
    names = [fold(simple(s[0])) for s in found]
    shared = collections.Counter(s[4] for s in found if s[4])
    grid, gone = collections.defaultdict(list), 0
    result = []
    for i, shop in enumerate(found):
        y = shop[1] * 111_000
        x = shop[2] * 111_000 * math.cos(math.radians(round(shop[1], 1)))
        row, column = int(y // FAR), int(x // FAR)
        match = None
        for r in (row - 1, row, row + 1):
            for c in (column - 1, column, column + 1):
                for group in grid.get((r, c), ()):
                    away = math.hypot(y - group["y"], x - group["x"])
                    # 跟這一組的每一筆都要像，才不會 A 像 B、B 像 C 就全部串起來。
                    if away <= FAR and all(is_same(shop, found[j], names[i], names[j], away, shared[shop[4]]) for j in group["members"]):
                        match = match if match and match[0] <= away else (away, group)
        if match:
            match[1]["members"].append(i)
            gone += 1
        else:
            group = {"members": [i], "y": y, "x": x}
            grid[row, column].append(group)
            result.append(group)
    return [combine([found[i] for i in group["members"]], country) for group in result], gone


def combine(shops, country):
    if len(shops) == 1:
        return shops[0]
    # 台灣、港澳留有中文的，其他國家留當地文字的（招牌寫的）；再來留寫得完整的，太長的不要。
    def rank(shop):
        name = shop[0]
        local = bool(re.search("[一-龥]", name)) if country in ("TW", "HK", "MO") else bool(script(name) - {"a"})
        return (not BRANCH.fullmatch(name) or any(fold(simple(name)).startswith(fold(simple(s[0]))) for s in shops if s is not shop), local, len(name) <= 24, bool(shop[4]), len(simple(name)) if len(name) <= 24 else -len(name))
    best = max(shops, key=rank)
    merged = list(best)
    for i in (4, 5, 6):
        merged[i] = best[i] or next((s[i] for s in shops if s[i]), "")
    if not re.search(r"\d", merged[5]):
        merged[5] = next((s[5] for s in shops if re.search(r"\d", s[5])), merged[5])
    words = []
    for shop in [best] + [s for s in shops if s is not best]:
        words += (shop[7].split(" ") if len(shop) > 7 else []) + ([shop[0]] if shop is not best else [])
    words = [w for w in dict.fromkeys(words) if w and w.lower() not in merged[0].lower()]
    merged = merged[:7] + ([" ".join(words)] if words or len(best) > 7 else [])
    return merged


if __name__ == "__main__":
    a = ["旺記冰室", 22.3, 114.2, "food", "+852 2511-2533", "英皇道955號", "", ""]
    b = ["Mon Kee Cafe", 22.30005, 114.2, "cafe", "+852 2511-2533", "", "", ""]
    c = ["旺記冰室", 22.3001, 114.2, "food", "+852 9999-0000", "", "", ""]
    out, gone = merge([a, b, c], "HK")
    assert gone == 1 and out[0][0] == "旺記冰室" and out[0][7] == "Mon Kee Cafe" and len(out) == 2
    assert is_gone("已歇業-素德蔬食") and is_gone("閉店・豆松カフェ") and is_gone("熊本県熊本市")
    assert not is_gone("なごみ庵") and not is_gone("未来屋書店 11/1まで閉店時間が18時") and not is_gone("小嶼奏｜免費停車場｜下午茶")
    d, e, f = (["Khách sạn Hoa Hồng" + x, 10.0, 106.0, "hotel", "", "", "", ""] for x in ("", " 2", " Quận 1"))
    assert len(merge([d, e], "VN")[0]) == 2 and len(merge([d, f], "VN")[0]) == 1
    g, h = ["Time Café", 45.0, 9.0, "cafe", "", "Corso Roma 2", "", ""], ["Time Cafe", 45.0004, 9.0, "cafe", "", "Corso di Roma 2", "", ""]
    assert len(merge([g, h], "IT")[0]) == 1 and fold("ビアバー") == "ビアバー" and fold("đặc") == "dac"
    i, j = ["Greggs", 51.0, 0.0, "bakery", "", "35 The Quadrant", "", ""], ["Greggs", 51.001, 0.0, "food", "", "7 Station Rd", "", ""]
    assert len(merge([i, j], "GB")[0]) == 2
    print("ok")
