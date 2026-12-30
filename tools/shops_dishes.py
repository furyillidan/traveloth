"""店名裡寫了賣什麼、但以前沒對到中文的：各國常見菜名。只加叫法，不擋店。"""

# 哪一國都可能出現的。
EVERYWHERE = [
    (r"\bbiryani\b|\bbiriyani\b", "印度香飯 印度菜"), (r"\bdosas?\b", "印度薄餅 南印度菜"), (r"\bmasala\b", "印度菜 咖哩"), (r"\bpitas?\b", "口袋餅 中東菜"),
    (r"\bmomos\b|\bmomo (house|hut|cafe|king|point)\b", "尼泊爾餃子"), (r"\bjerk\b|\bjamaican\b", "牙買加烤雞 加勒比菜"), (r"(?<!red )\bwings\b|\bchicken wing\b", "雞翅 炸雞"),
    (r"\bempanadas?\b", "餡餅"), (r"\buy?i?gh?ur\b", "新疆菜 維吾爾菜"), (r"\bteppan(yaki)?\b", "鐵板燒"), (r"\bpok[eèé]( ?(bowl|bar|house|shop))?\b", "夏威夷生魚飯"),
    (r"shawa?rma", "沙威瑪 中東菜"), (r"samgyup ?s", "韓式烤肉 五花肉"), (r"\boakberry\b|\ba[çc]a[íi]\b", "巴西莓 果昔碗"), (r"\bsoups?\b(?! kitchen)", "湯"),
    (r"\bcouscous\b", "北非小米 摩洛哥菜"), (r"\bfish (market|house|restaurant|grill|shack)\b", "海鮮 魚"), (r"\bnando'?s\b", "南多士 葡式烤雞"),
]
_WEST = [(r"\bwok\b", "中餐 快炒"), (r"\bantojitos\b", "墨西哥小吃 墨西哥菜"), (r"\bbakehouse\b", "麵包 麵包店")]

LOCAL = {
    "JP": [(r"^グリル|グリル$", "洋食 西餐"), (r"^からやま", "炸雞 唐揚"), (r"ダイニング ?バー", "餐酒館 酒吧")],
    "KR": [(r"코다리", "明太魚 燉明太魚"), (r"골뱅이", "辣拌螺肉 螺肉"), (r"꼬치", "串燒 烤串"), (r"고깃집", "烤肉 韓式烤肉"), (r"경양식", "韓式洋食 炸豬排"), (r"(?<![다행])복집", "河豚"),
           (r"타코(?!야|비|센|와)", "塔可 墨西哥菜"), (r"오리(고기|로스|주물럭|훈제|백숙|탕|구이|요리|불고기)|(유황|훈제|한방|진흙|흙)오리", "鴨肉 烤鴨肉")],
    "TH": [(r"หม่าล่า|หมาล่า", "麻辣 麻辣串 麻辣燙"), (r"แซ่บ", "東北菜 泰式辣味"), (r"เลือดหมู", "豬血湯"), (r"หมูทอด", "炸豬肉"), (r"หมู(?!่)", "豬肉"), (r"ไก่", "雞肉"), (r"เป็ด", "鴨肉"),
           (r"กุ้ง(?!เทพ)", "蝦"), (r"เนื้อ(ย่าง|ตุ๋น|วัว|โคขุน|กระทะ)", "牛肉"), (r"กะบับ|เคบับ", "沙威瑪 烤肉"), (r"เกาเหลา", "泰式清湯 肉湯")],
    "VN": [(r"thịt quay|heo quay", "燒肉 脆皮豬"), (r"\b(gà|ga|vịt|vit) quay\b", "烤雞 烤鴨"), (r"\bbê thui\b|\bbe thui\b", "烤小牛肉"), (r"\blau\b", "火鍋"), (r"\bbun dau\b|bún đậu", "蝦醬米線 炸豆腐米線"),
           (r"\bbun bo\b", "牛肉米線 順化牛肉粉"), (r"\bbun ca\b", "魚肉米線"), (r"\bbun mam\b", "魚醬米線"), (r"bánh đa", "越式寬麵 米餅"), (r"bánh ướt", "越式粉皮"), (r"kichi[- ]?kichi", "迴轉火鍋 Kichi"),
           (r"^lòng |cháo lòng|lòng (lợn|heo|nướng|xào)", "豬雜 內臟")],
    "MY": [(r"asam pedas", "亞參魚 酸辣魚"), (r"\bsup\b", "湯"), (r"\bwestern\b(?! (port|union|digital|hotel))", "西餐"), (r"\bsalai\b", "煙燻肉"), (r"ngiu chap", "牛雜"), (r"char k\w+ t(i|e)[ao]w", "炒粿條"), (r"mookata", "泰式烤肉"), (r"\bbakso\b", "牛肉丸 貢丸湯")],
    "SG": [(r"\bwestern\b(?! (port|union|digital|hotel))", "西餐"), (r"beancurd", "豆花"), (r"kway chap", "粿汁"), (r"fried kway teow|char k\w+ teow", "炒粿條"), (r"\bkoufu\b", "口福 美食街"), (r"\bfoodfare\b", "美食街"), (r"eating house", "咖啡店 小吃 美食街"),
           (r"\bbraised\b", "滷味"), (r"\bduck\b", "鴨肉"), (r"swensen", "雙聖 冰淇淋"), (r"^astons\b", "牛排 西餐")],
    "PH": [(r"sizzling", "鐵板 鐵板料理"), (r"\bpan[cs]it", "菲式炒麵"), (r"\blomi\b", "菲式滷麵"), (r"\btapsi|\btapa\b", "菲式早餐 牛肉飯"), (r"batchoy", "菲式湯麵"), (r"siomai", "燒賣"), (r"^max'?s( restaurant)?\b", "菲律賓炸雞 炸雞"), (r"^conti'?s\b", "蛋糕 甜點")],
    "ID": [(r"\blalapan\b", "印尼炸雞 生菜辣醬飯"), (r"\bsamb[ae]l\b", "辣椒醬 印尼菜"), (r"\btahu\b", "豆腐"), (r"pisang goreng", "炸香蕉")],
    "US": _WEST, "CA": [*_WEST, (r"\broti\b", "咖哩捲餅 加勒比菜")], "GB": [*_WEST, (r"^carluccio'?s?\b", "義大利菜")], "AU": [*_WEST, (r"^roll'd\b", "越南料理 越南春捲"), (r"spud ?bar", "烤馬鈴薯")],
    "NZ": _WEST, "IE": _WEST,
    "FR": [(r"\bwok\b", "中餐 快炒"), (r"^hippopotamus\b", "牛排 連鎖牛排館"), (r"^cojean\b", "輕食 沙拉 三明治"), (r"crousty", "炸雞")],
    "ES": [(r"chiringuito", "海灘酒吧 海邊餐廳"), (r"gastrobar", "餐酒館 Tapas"), (r"\bmasia\b", "農莊餐廳 加泰隆尼亞菜"), (r"\btaverna\b", "小酒館"), (r"\bwok\b", "中餐 快炒")],
    "IT": [(r"^autogrill\b", "休息站 三明治"), (r"^roadhouse\b", "牛排 漢堡"), (r"agriturismo", "農莊餐廳 農莊"), (r"ravioleria", "餃子 中餐"), (r"\bpiad(a|e|ina|ine|ineria)\b", "義式薄餅")],
}
