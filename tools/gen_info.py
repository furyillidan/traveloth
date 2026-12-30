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
    n  名字；第一個是顯示用的，後面是比對用的別名（已經正規化）；「｜」開頭的是種類（「｜海灘｜沙灘」），
       只給搜尋用（App 比對「名字裡有這個字」），整串不會跟真的地名一樣，所以不會配錯介紹
    p  [緯度, 經度]
    r  幾公尺內名字對得上才算同一個地方
    t  介紹，語言代號 → 文字（zh-Hant、en）；App 用介面的語言，沒有那個語言就不顯示
    s  來源代號
    k  種類（sight…，跟 shops/ 的種類一樣）；有寫的搜尋分頁才會列出來
    a  地址
    w  維基資料的編號（App 不讀，方便查是哪一條）
    h  「老街」：老街名單上的（old_streets.py），App 1.5 的「老街散步」不看名字直接收
    e  英文名（名單上的才有），英文介面用
    c  維基百科大約有幾種語言介紹它，當作有不有名（App 不讀；決定要不要列進搜尋）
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
import old_streets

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


# 名字看不出種類的地方，照名字結尾和介紹第一句「是…的〇〇」「is a … in」補種類，搜「海灘」「觀景台」才找得到。
# （中文結尾, 英文結尾, 搜尋用的詞）
KINDS = [(re.compile(f"(?:{a})(?:之一|遺[址跡])?$"), re.compile(rf"\b(?:{b})$", re.I), c.split()) for a, b, c in [
    ("海灘|沙灘|泳灘|海水浴場|海濱", "beach(es)?", "海灘 沙灘"),
    ("瀑布", "waterfalls?|falls", "瀑布"),
    ("溫泉|溫泉[區鄉街]", "hot springs?|onsen", "溫泉"),
    ("湖泊|[工水火山塞]湖|潭", "lake|lagoon|reservoir", "湖 湖泊"),
    ("溪谷|峽谷", "gorge|canyon", "峽谷"),
    ("鐘乳[石]?洞|鍾乳洞|溶洞", "(limestone|karst|show) caves?", "鐘乳石洞 洞穴"),
    ("洞穴|岩洞", "caves?|cavern", "洞穴"),
    ("步道|古道", "hiking trail|walking trail|trail|footpath", "步道 健行"),
    ("海角|海岬", "cape|headland", "海角 海岬"),
    ("公園|綠地", "(public |national |urban |city )?park", "公園"),
    ("花園|庭園|園林", "gardens?", "花園 庭園"),
    ("植物園", "botanical gardens?|arboretum", "植物園 花園"),
    ("動物園|野生動物園|鳥園", "zoo|wildlife park|aviary|zoological park", "動物園 親子"),
    ("水族館|海洋館|海洋公園", "(public )?aquarium|oceanarium", "水族館 親子"),
    ("主題樂園|主題公園|遊樂園|水上樂園|[^眾是]樂園", "(amusement|theme|water) park", "遊樂園 主題樂園 樂園 親子"),
    ("摩天輪", "(ferris|observation) wheel", "摩天輪"),
    ("纜車|空中纜車|架空索道|式索道", "cable car|gondola lift|aerial tramway|ropeway|funicular", "纜車"),
    ("瞭望[塔臺台]|觀景[臺台]|展望[臺台]|電波塔|觀光塔|電視塔", "observation (deck|tower)|lookout|(tv|television|communications) tower", "觀景台 展望台 夜景"),
    ("摩天[大樓]+|摩天大廈", "skyscraper", "摩天大樓"),
    ("博物館|文物館|展覽館|紀念館|資料館|文學館|陳列館|蠟像館", "museum", "博物館"),
    ("科學館|科學博物館|科技館|天文館", "science (museum|cent(er|re))|planetarium", "科學館 博物館 親子"),
    ("美術館|藝廊|畫廊", "art (museum|gallery)|gallery", "美術館 藝術"),
    ("圖書館", "library", "圖書館"),
    ("歌劇院|歌劇廳", "opera house|opera company", "歌劇院 劇院"),
    ("劇院|劇場|戲院", "(broadway |west end |performing arts )?theat(er|re)", "劇院 劇場"),
    ("音樂廳", "concert hall", "音樂廳"),
    ("教堂|座堂|聖堂|聖殿|禮拜堂|大教堂", "church|cathedral|basilica|chapel", "教堂"),
    ("修道院", "abbey|priory|convent", "修道院"),
    ("清真寺", "mosque", "清真寺"),
    ("佛寺|寺院|寺廟|佛塔|[^真]寺", "(buddhist )?temple|wat|pagoda", "寺廟 佛寺"),
    ("廟宇|[^寺孔]廟", "(taoist|hindu|chinese|mazu) temple", "寺廟 廟宇"),
    ("孔廟", "confucian temple|temple of confucius", "孔廟"),
    ("神社|神宮", "shinto shrine", "神社"),
    ("猶太會堂", "synagogue", "猶太會堂"),
    ("宮殿|王宮|皇宮|行宮", "palace", "皇宮 宮殿"),
    ("城堡|[平山]城|日本城", "castle", "城堡"),
    ("要塞|堡壘|炮[臺台]|砲[臺台]", "fort|fortress|citadel|battery", "要塞 堡壘 古蹟"),
    ("城門|凱旋門", "(city |triumphal )?(gate|arch)", "城門 古蹟"),
    ("墓園|公墓|墳場", "cemetery|graveyard", "墓園"),
    ("古墳|圓墳|後圓墳|後方墳|古墳群|陵墓|陵寢", "kofun|tomb|mausoleum", "陵墓 古墳"),
    ("古城|古遺址|遺跡|遺址", "archaeological site|ruins|ancient city", "遺跡 遺址 古蹟"),
    ("古蹟|歷史建築|文物保護單位", "historic (house|building)|landmark", "古蹟"),
    ("紀念碑", "monument|memorial", "紀念碑"),
    ("雕[像塑]|銅像|石像", "statue|sculpture", "雕像"),
    ("廣場", "(public |town |city )?(square|plaza)", "廣場"),
    ("噴泉|噴水池", "fountain", "噴泉"),
    ("燈塔", "lighthouse", "燈塔"),
    ("橋|橋[梁樑]|[吊拱大]橋", "(\\w+ )?bridge|footbridge", "橋"),
    ("市政廳|市政大樓", "(city|town) hall", "市政廳"),
    ("議會大廈|國會大廈", "parliament building|capitol", "國會大廈"),
    ("體育場|體育館|球場|競技場", "stadium|arena|ballpark|velodrome", "體育場 球場"),
    ("夜市", "night market", "夜市 市場"),
    ("市場|市集", "(\\w+ )?market", "市場 市集"),
    ("老街|歷史街區|歷史[城區]+|老城區?", "old town|historic (district|cent(er|re))", "老街 老城區"),
    ("唐人街|中國城|中華街", "chinatown", "唐人街 中國城"),
    ("商店街|購物街", "shopping (street|district|arcade)", "商店街 逛街"),
    ("碼頭|漁人碼頭", "pier|wharf", "碼頭"),
    ("島嶼|小島|島", "island|islet", "島"),
    ("[^城本]山|山峰|火山|山丘", "mountain|volcano|hill|mount", "山"),
    ("酒莊|酒廠|啤酒廠|葡萄酒莊", "winery|vineyard|distillery|brewery", "酒莊 酒廠"),
]]
IS_ZH = re.compile(r"[是為係]([^，。；]{2,60}?)(?=[，。；]|$)")
IS_EN = re.compile(r"\b(?:is|are) (?:an?|the|one of the)\b ([^.,;]{3,120}?)(?= (?:in|on|at|of|near|located|situated|along|between|within|from|that|which|and|dedicated|built|for|to|with|by|off|adjacent|operated|owned|designed)\b|[.,;]|$)")
KIND_MARK = "｜"


def kind_words(item, every=False):
    """這個地方是哪一類（最多三類的詞）；名字裡已經有的詞不重複。"""
    ends = [re.sub(r"[（(].*?[)）]", "", item["n"][0]).strip()]
    ends[0] = re.sub(r"\d+$", "", ends[0])
    if item["s"] == "wiki":   # 觀光署的介紹是宣傳文字，第一句看不出種類，只看名字
        chinese = re.sub(r"[（(].*?[)）]", "", item["t"].get("zh-Hant", "")).split("。")[0]
        kind = next(iter(IS_ZH.findall(chinese)), "").strip(" 「」『』")
        if "的" in kind or not re.match(r"(?:一[^，]?)?[座位坐]落?[於在]", kind):   # 「是位於中之島，」說的是地點，不是種類
            ends.append(kind)
    english = IS_EN.search(re.sub(r"\([^()]*\)", "", item["t"].get("en", ""))) if item["s"] == "wiki" else None
    words = []
    for zh, en, found in KINDS:
        if any(zh.search(e) for e in ends) or (english and en.search(english[1])):
            words += [w for w in found if w not in words]
    return words if every else [w for w in words if w not in plain(item["n"][0])][:8]


# 只有介紹、沒列進搜尋的，夠有名就列進去（第五大道、倫敦塔橋、聖莫尼卡海灘）；門檻是維基百科幾種語言有介紹。
NOT_PLACES = re.compile(r"[區市縣郡省州]$|[^\u4e00-\u9fff]町$|大學|學院|學校|[中小]學$|醫院|車站|[^驛]站$|公路|快速道路|高速|(?<!百貨)公司|集團|村$|車道$|[^林]海$|國$|獎$|自治|時期$|聯邦$|王朝|^攻占|^新尼德蘭$|(?<!古)監獄|銀行|協會|學會|研究所|使館|領事館|機場|空港|警察局|法院|辦公|總部"
                        r"|市政大[廈樓]|政府|議會$|山脈|諸島|群島|列島|海峽$|水庫|水塘|配水|酒店|飯店|旅館|旅店|賓館|客棧|公寓|社區|住宅|花園大廈|屋[邨苑]|電視台|電台|國際都市|會議中心|部大[廈樓]|事件|戰役|學區|選區|礁$|[^\u4e00-\u9fff]*號$")
NOT_PLACES_TEXT = re.compile(r"屋苑|屋邨|住宅區|住宅項目|高速公路|寫字樓|獎項")
NOT_PLACES_AREA = re.compile(r"行政區|行政村|下轄|的(?:一個)?(?:城市|市鎮|町|村)$|政權|戰爭|王國")   # 看不出是哪一類景點的才比
# 規則會擋掉、語言數又不夠，但一定要列的。
LISTED = {"Canal City Hakata",
          # 日韓、東南亞其他城市（2026-12-26）
          "Yokohama Anpanman Children's Museum & Mall", "Enoshima Aquarium", "箱根西麓·三島大吊橋", "Kawaguchiko Mt. Fuji Panoramic Ropeway", "Ryūzu Falls", "日光金谷酒店", "萬平酒店", "碓冰峠",
          "舊開智學校", "Kobe Anpanman Children's Museum & Mall", "Adventure World", "Otaru Aquarium", "Chitose Aquarium", "金森紅磚倉庫", "Yunokawa Onsen", "Our Lady of the Angels Trappistine Abbey",
          "Noboribetsu Marine Park Nixe", "The Windsor Hotel Toya Resort & Spa", "Sendai Umino-Mori Aquarium", "Okonomi-mura", "鷲羽山", "Kyushu Natural Animal Park African Safari", "九重「夢」大吊橋", "Museum of the Meiji Restoration",
          "伊良部大橋", "Ueno German Culture Village", "Gyeongju World", "Palgongsan", "Apsan Park", "烏竹軒", "Sokcho Beach", "Daepo Jusangjeolli Cliff",
          "Cheonjeyeon Waterfalls", "Jungmun Saekdal Beach", "Oedolgae", "山房山", "Hallim Park", "Aqua Planet Jeju", "Jeju Stone Park", "Seogwipo Maeil Olle Market",
          "松岳山", "Hat Kata", "Phuket FantaSea", "Kamala Beach", "Pattaya Floating Market", "Jomtien Beach", "Columbia Pictures Aquaverse", "Buddha Mountain",
          "Ko Poda", "Wat Kaew Korawaram", "Wat Phra Yai", "Wat Plai Laem", "Nathon", "Wat Khunaram", "Secret Buddha Garden", "Wat Lokayasutharam",
          "Wat Ratchaburana, Ayutthaya", "Chao Sam Phraya National Museum", "Ayothaya Floating Market", "Wat Yai Chai Mongkhon", "Long Sơn Temple", "Trúc Lâm Monastery of Da Lat", "保大夏宮", "Lam Vien Square",
          "Da Lat Market", "張弼士故居", "Taming Sari Tower", "Portuguese Settlement, Malacca", "Dataran Pahlawan Melaka Megamall", "Gaya Island", "Manukan Island", "加雅街",
          "Sutera Harbour", "Atkinson Clock Tower", "Mari Mari Cultural Village", "Pu Tuo Si Temple", "Cebu Taoist Temple", "Temple of Leah", "Carbon Market", "Cebu Ocean Park",
          "Alona Beach", "Dauis Church", "Hinagdanan Cave", "Pura Taman Ayun", "Micronesia Mall", "Aquarium of Guam",
          "Fort Nuestra Señora de la Soledad", "Etpison Museum", "Terrace of the Leper King", "Kampong Phluk", "Preah Ko", "Angkor Village Apsara Theatre",
          # 歐美澳（2026-12-25）
          "King's Cross", "維也納音樂協會大樓", "One Hudson Yards", "The Broad", "梅爾羅斯大道", "Third Street Promenade", "Japantown, San Francisco", "Balmy Alley", "Clarion Alley", "百樂宮酒店", "盧克索酒店", "紐約-紐約酒店", "The Forum Shops at Caesars", "Fremont Street Experience", "Aloha Tower", "Chihuly Garden and Glass", "Seattle Underground", "紐鎮", "Queensland Art Gallery", "Plague Column, Vienna", "城堡廣場", "薩赫酒店",
          "Oasis 21", "海雲關", "心齋橋", "弘大", "原宿貓街", "裏原宿", "金魚街", "唐寧街10號", "蘇豪區", "紐約蘇豪區", "瑪萊區", "拉丁區", "曼哈頓金融區", "澳門歷史城區", "王城區", "摩羅街", "阿拉伯街", "利源東街",
          "格林尼治村", "河回村", "良洞村", "聯合國總部大樓", "大中央總站", "查令十字站",
          # 台灣（2026-12-25）
          "彩虹眷村", "臺北孔子廟", "二二八和平紀念公園", "國立自然科學博物館九二一地震教育園區", "打狗英國領事館及官邸", "臺北府城北門", "臺北府城南門", "臺北府城小南門", "臺北府城東門",
          "三峽長福巖", "大港橋", "高雄市忠烈祠", "華西街夜市", "桃園孔子廟", "國立臺灣大學醫學人文博物館", "霧峰林家宅園", "朴子配天宮", "金門民俗文化村",
          "嘉義孔子廟", "嘉義植物園", "岡山水塔", "臺中州警察署宿舍", "原臺南水道", "原臺南山林事務所", "新竹市文化局影像博物館", "國姓鄉北港溪石橋", "南莊老街",
          "桃園市立圖書館總館", "臺中市立圖書館總館", "京站時尚廣場", "LaLaport南港", "中友百貨公司", "耐斯廣場", "大坵島", "壽峠", "台北天空塔",
          # 日本、韓國、港澳、東南亞（2026-12-25）
          "東京中城", "東京中城日比谷", "代官山町", "神田神保町", "表參道Hills", "麻布台Hills", "秋葉原無線電會館", "自由之丘", "澀谷Scramble Square", "澀谷HIKARIE", "新宿黃金街", "惠比壽花園廣場",
          "東急歌舞伎町塔", "時之鐘", "御茶之水", "明治座", "大宮盆栽村", "東京華納兄弟哈利波特影城", "東京晴空塔城", "台場城東京", "美國村", "寶塚大劇場", "難波豪華花月", "大阪市中央公會堂",
          "大阪府立中之島圖書館", "宗右衛門町", "臨空城", "產寧坂", "二寧坂", "東映太秦映畫村", "木屋町通", "寺町通", "中洲", "北海道大學植物園", "豐平館", "Moerenuma Park",
          "狎鷗亭洞", "藝術殿堂", "大學路", "鷺得島", "駱山", "鍾路塔", "五六島", "甘川文化村", "電影殿堂", "海雲臺LCT頂尖", "影島大橋", "Lotte World Adventure Busan",
          "Lotte World Mall", "蘭桂坊", "大館", "香港迪士尼樂園度假區", "西港城", "凌霄閣", "香港禮賓府", "上環", "堅尼地城", "中環天星碼頭", "尖沙咀天星碼頭", "灣仔碼頭",
          "昂坪", "東薈城", "赤柱", "澳門新葡京酒店", "澳門金沙", "澳門銀河", "澳門葡京酒店", "澳門倫敦人", "澳門巴黎人", "美獅美高梅", "盧家大屋", "路氹金光大道",
          "新濠影滙", "MBK購物中心", "尚泰中央世界購物中心", "暹羅中心", "曼谷唐人街", "蓋頌生活購物商城", "尚泰領使商場", "Asiatique河濱夜市", "Erawan Museum", "Damnoen Saduak Floating Market", "Chiang Mai Night Safari", "Chiang Mai Night Bazaar",
          "Wat Sri Suphan", "Patpong Night Market", "富麗敦酒店", "萊佛士酒店", "甘榜格南", "濱海堤壩", "荷蘭村", "新達城", "萊佛士城", "怡豐城", "義安城", "愛雍·烏節",
          "聖淘沙名勝世界", "維多利亞劇院及音樂會堂", "Singapore Oceanarium", "武吉免登", "升禧廣場", "雙威金字塔", "莎羅馬行人天橋", "孟沙", "十五碑", "甘榜峇魯", "Kuala Lumpur Bird Park", "Genting SkyWorlds",
          "范五老街", "同起街", "鑽石廣場", "西貢中心", "龜塔", "河內旗台", "棉行街"}
PLAIN_SIGHTS = {"橋", "島", "山", "廣場", "劇院", "體育場", "圖書館", "摩天大樓", "音樂廳", "碼頭", "雕像"}


def well_known(item):
    name, count = item["n"][0], item.get("c", 0)
    if name in LISTED:
        return True
    if "zh-Hant" not in item["t"] or NOT_PLACES_TEXT.search(re.sub(r"[（(].*?[)）]", "", item["t"]["zh-Hant"]).split("。")[0]) or not re.search(r"[\u4e00-\u9fff]", name) or NOT_PLACES.search(re.sub(r"[（(].*?[)）]", "", name)):
        return False
    if re.search(r"[川河溪江]$", name):
        return count >= 40
    if re.search(r"[灣町里街路道]$|半島$", name):
        return count >= (12 if re.search(r"[街路道]$", name) else 20)
    kinds = kind_words({**item, "n": ["？"], "t": {"zh-Hant": item["t"]["zh-Hant"]}}) + kind_words({**item, "t": {}, "s": "", "n": [name]}, True)
    if not kinds:
        return count >= 15 and not NOT_PLACES_AREA.search(re.sub(r"[（(].*?[)）]", "", item["t"]["zh-Hant"]).split("。")[0])
    return count >= (8 if kinds[0] in PLAIN_SIGHTS else 4)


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
        kinds = kind_words(item) if item["k"] else []
        if item.get("h"):   # 搜尋分頁打「老街」也找得到
            kinds = [w for w in ("老街", "老城區") if w not in plain(item["n"][0]) and w not in kinds] + kinds
        if kinds:
            entry["n"].append(KIND_MARK + KIND_MARK.join(kinds))
        entry.update((k, item[k]) for k in ("p", "r", "t", "s", "k", "a", "c", "h", "e") if item.get(k))
        entry.setdefault("t", {})   # 只有名字和位置的
        if "id" in item:
            entry["w"] = item["id"]
        result.append(entry)
    return result


def stored(folder):
    """info/ 裡現有的維基百科項目（別名都在 n 裡）。"""
    rows = [i for path in sorted(pathlib.Path(folder).glob("*_*.json")) for i in json.loads(path.read_text()) if i["s"] == "wiki"]
    for row in rows:
        row.pop("h", None), row.pop("e", None)   # 每次照 old_streets.py 重新標
        row["n"] = [n for n in row["n"] if not n.startswith(KIND_MARK)]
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
            # 名單上的、觀光署用別的名字（「二二八和平公園」），照樣列出來，不然用這個名字搜不到。
            if item["n"][0] not in LISTED or any(plain(item["n"][0]) in plain(o["n"][0]) for o in same):
                item["k"] = ""
            # 觀光署的叫「西門町商圈」、維基百科叫「西門町」：兩個名字都要查得到，就兩份都留。
            if {plain(item["n"][0]), core(plain(item["n"][0]))} & {v for o in same for n in o["names"] for v in (n, core(n))}:
                item["t"].pop("zh-Hant", None)
        if item["t"]:
            kept.append(item)
    return kept


def old_towns(found):
    """老街名單：已經有介紹的標上去，沒有的去抓；維基百科也沒有的只列名字和位置。"""
    have = {i["id"]: i for i in found}
    missing = [p["id"] for p in old_streets.PLACES if p["id"] and p["id"] not in have]
    if missing:
        new = {i["id"]: i for i in gen_wiki.items(plain, clean, MIN_TEXT, [missing])}
        print("老街名單補介紹", len(new), "/", len(missing), "沒有的：", sorted(set(missing) - set(new)), flush=True)
        found += new.values()
        have.update(new)
    bare = []
    for place in old_streets.PLACES:
        item = have.get(place["id"])
        if item is None:
            item = {"n": [place["zh"]], "names": [], "p": place["p"], "r": 600, "t": {}, "s": "old", "a": "", "city": ""}
            bare.append(item)
        # 名字、位置照名單的（維基百科叫「外台伯河」，台灣習慣叫「越台伯河區」）；原本的名字留著，照樣搜得到。
        item["names"] = list(dict.fromkeys([plain(place["zh"]), plain(place["en"]), *map(plain, place["names"]), plain(item["n"][0]), *item["names"]]))
        item.update(n=[place["zh"]], p=place["p"], k="sight", h="老街", e=place["en"])
    return bare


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
                    "wiki": "資料來源：維基百科 Wikipedia（CC BY-SA 4.0），內容有刪節", "old": "懶得趕路整理"},
        "strip": STRIP, "cells": codes}, ensure_ascii=False, indent=1) + "\n")
    print("共", len(items), "筆，", len(cells), "塊")


def main(folder, *options):
    archive = next((o for o in options if not o.startswith("--wiki")), None)
    if archive is None:
        request = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
        archive = io.BytesIO(urllib.request.urlopen(request, timeout=120).read())
    official = taiwan(archive)
    scope = next((o.partition("=")[2] or "all" for o in options if o.startswith("--wiki")), None)
    found = refreshed(stored(folder), scope) if scope else stored(folder)
    unknown = [i for i in found if not i.get("c")]
    if unknown:
        known = gen_wiki.counts({i["id"] for i in unknown})
        print("補知名度", len(known), "/", len(unknown), flush=True)
        for item in unknown:
            item["c"] = known.get(item["id"], 0)
    bare = old_towns(found)
    listed = [i for i in found if not i["k"] and well_known(i)]
    for item in listed:
        item["k"] = "sight"
    print("夠有名、列進搜尋的", len(listed), flush=True)
    wiki = wikipedia(official, found)
    if len(wiki) < 10_000:
        sys.exit(f"維基百科只有 {len(wiki)} 筆，不換")
    write(folder, finish(official) + finish(wiki + bare))


if __name__ == "__main__":
    main(*sys.argv[1:])
