# 產生地點資料（主題排行程用，少問 Apple 地圖）：網站的 places/，和 App 內建的 RoamTrip/Features/LocalPlaces/。
# 資料來源：OpenStreetMap（ODbL 授權，App 裡要註明「© OpenStreetMap contributors」）。
# 更新 App 內建的（送審前）：
#   python3 Scripts/gen_places.py --bundle <traveloth repo>/places RoamTrip/Features/LocalPlaces
# 每月自動更新（furyillidan/traveloth 的 GitHub Actions，這個檔複製在那邊的 tools/gen_places.py，改了兩邊要一起改）：
#   python3 gen_places.py --fetch taipei tokyo --dir out   # 抓這幾個地區，每個地區一個檔 out/<id>.json
#   python3 gen_places.py --publish out places             # 檢查過（地點數不能比舊的少太多）才換進 places/，重寫 places/index.json
#   App 從 https://furyillidan.github.io/traveloth/places/index.json 看哪個地區有新版，下載那個地區的檔。
# 要加地區就在 REGIONS 加一行（南、西、北、東）。一個地區最好不要超過約 40 × 40 公里，Overpass 會逾時。
#
# 每個地區一個檔的格式（改了要同步改 RoamTrip/Features/LocalPlaces.swift）：
#   {"version": "2026-12-19",
#    "regions": [{"id": "taipei", "name": "台北", "bbox": [s, w, n, e]}],   （台灣露營那種多一個 "kinds": ["camp", …]）
#    （沒有 kinds 的地區涵蓋城市用的全部種類；有的只涵蓋那幾種）
#    "places": [[名稱, 緯度, 經度, 種類, 分數, 地址], …]}
# 種類：food kidfood（標了兒童遊戲區／兒童座椅的餐廳） cafe bakery market sight museum zoo aquarium theme park play view onsen hotel motel
#       露營用：camp fuel supermarket outdoor shower（沒名字的加油站／淋浴間名字是「加油站」「淋浴間」）
# 分數：越高越有名（有維基資料 +3、有網站 +1、有營業時間 +1、有英文名 +1）。

import json, os, re, shutil, sys, time, urllib.parse, urllib.request
from datetime import datetime, timezone

# (名稱, (南, 西, 北, 東), 選項)
#   kinds：只抓這幾種（沒寫＝城市用的全部種類，CITY_KINDS）；step：一格幾度（地點稀疏的大範圍用大格子）；
#   zh：名字沒有繁中時改用 name:zh 轉繁體、再沒有用英文名（韓國、泰國的名字是韓文、泰文，看不懂；日本的漢字看得懂，留原名）；
#       吃的只有韓文名字就不收。
#   latin：跟 zh 一起用，店名本來就是英文的也留著；每一種都要看得懂才收（柬埔寨）。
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
    ("宿霧", (10.24, 123.82, 10.42, 124.05), {"id": "cebu"}),
    # 2026-12-22 加的旅遊地區。
    ("福岡太宰府", (33.49, 130.30, 33.70, 130.56), {"id": "fukuoka"}),
    ("由布院別府", (33.22, 131.32, 33.36, 131.55), {"id": "yufuin-beppu"}),
    ("熊本", (32.75, 130.66, 32.85, 130.78), {"id": "kumamoto"}),
    ("長崎", (32.71, 129.82, 32.80, 129.92), {"id": "nagasaki"}),
    ("鹿兒島", (31.54, 130.50, 31.64, 130.70), {"id": "kagoshima"}),
    ("沖繩本島", (26.07, 127.63, 26.88, 128.34), {"id": "okinawa"}),
    ("宮古島", (24.70, 125.12, 24.95, 125.50), {"id": "miyakojima"}),
    ("石垣島", (24.32, 124.07, 24.62, 124.35), {"id": "ishigaki"}),
    ("札幌", (42.94, 141.14, 43.13, 141.47), {"id": "sapporo"}),
    ("小樽", (43.15, 140.96, 43.24, 141.05), {"id": "otaru"}),
    ("函館", (41.74, 140.68, 41.83, 140.80), {"id": "hakodate"}),
    ("富良野美瑛", (43.28, 142.33, 43.62, 142.58), {"id": "furano-biei"}),
    ("旭川", (43.72, 142.30, 43.82, 142.50), {"id": "asahikawa"}),
    ("登別洞爺湖", (42.40, 140.72, 42.63, 141.20), {"id": "noboribetsu-toya"}),
    ("名古屋", (35.05, 136.80, 35.24, 137.02), {"id": "nagoya"}),
    ("高山白川鄉", (36.08, 136.86, 36.30, 137.32), {"id": "takayama-shirakawago"}),
    ("金澤", (36.52, 136.58, 36.62, 136.72), {"id": "kanazawa"}),
    ("河口湖富士山", (35.38, 138.58, 35.53, 138.87), {"id": "kawaguchiko"}),
    ("輕井澤", (36.30, 138.54, 36.40, 138.68), {"id": "karuizawa"}),
    ("松本上高地", (36.15, 137.58, 36.30, 138.02), {"id": "matsumoto-kamikochi"}),
    ("安曇野", (36.30, 137.80, 36.40, 137.95), {"id": "azumino"}),
    ("熱海伊豆", (34.93, 138.92, 35.14, 139.14), {"id": "atami-izu"}),
    ("鎌倉江之島", (35.28, 139.46, 35.36, 139.58), {"id": "kamakura"}),
    ("箱根", (35.17, 138.97, 35.28, 139.12), {"id": "hakone"}),
    ("日光", (36.70, 139.40, 36.83, 139.75), {"id": "nikko"}),
    ("川越", (35.89, 139.46, 35.95, 139.52), {"id": "kawagoe"}),
    ("成田", (35.74, 140.28, 35.80, 140.42), {"id": "narita"}),
    ("宇治", (34.87, 135.77, 34.93, 135.84), {"id": "uji"}),
    ("姬路", (34.80, 134.62, 34.88, 134.73), {"id": "himeji"}),
    ("白濱", (33.63, 135.32, 33.72, 135.42), {"id": "shirahama"}),
    ("仙台松島", (38.20, 140.80, 38.42, 141.10), {"id": "sendai"}),
    ("廣島宮島", (34.25, 132.28, 34.45, 132.52), {"id": "hiroshima"}),
    ("岡山倉敷", (34.57, 133.74, 34.70, 133.97), {"id": "okayama"}),
    ("高松小豆島", (34.28, 133.98, 34.56, 134.36), {"id": "takamatsu"}),
    ("松山", (33.80, 132.72, 33.88, 132.82), {"id": "matsuyama"}),
    ("下灘", (33.60, 132.50, 33.70, 132.65), {"id": "shimonada"}),
    ("澳門", (22.10, 113.52, 22.22, 113.61), {"id": "macau"}),
    ("濟州島", (33.10, 126.14, 33.58, 126.98), {"id": "jeju", "zh": True}),
    ("慶州", (35.75, 129.15, 35.88, 129.40), {"id": "gyeongju", "zh": True}),
    ("大邱", (35.80, 128.50, 35.95, 128.72), {"id": "daegu", "zh": True}),
    ("仁川", (37.36, 126.60, 37.52, 126.76), {"id": "incheon", "zh": True}),
    ("伊勢志摩", (34.20, 136.65, 34.55, 136.95), {"id": "ise-shima"}),
    ("靜岡", (34.90, 138.30, 35.08, 138.55), {"id": "shizuoka"}),
    ("富士宮", (35.18, 138.55, 35.35, 138.72), {"id": "fujinomiya"}),
    ("鳥取", (35.45, 134.10, 35.62, 134.38), {"id": "tottori"}),
    ("倉吉北榮", (35.40, 133.70, 35.52, 133.92), {"id": "kurayoshi"}),
    ("米子境港大山", (35.32, 133.20, 35.58, 133.58), {"id": "yonago-sakaiminato"}),
    ("麗水", (34.57, 127.60, 34.83, 127.83), {"id": "yeosu", "zh": True}),
    ("順天", (34.85, 127.32, 34.98, 127.55), {"id": "suncheon", "zh": True}),
    ("浦項", (35.95, 129.28, 36.28, 129.60), {"id": "pohang", "zh": True}),
    ("安東", (36.50, 128.50, 36.75, 128.88), {"id": "andong", "zh": True}),
    ("春川加平", (37.70, 127.35, 38.00, 127.90), {"id": "chuncheon-gapyeong", "zh": True}),
    ("統營巨濟", (34.70, 128.35, 35.00, 128.75), {"id": "tongyeong-geoje", "zh": True}),
    ("清邁", (18.70, 98.85, 18.86, 99.06), {"id": "chiang-mai", "zh": True}),
    ("清萊", (19.80, 99.70, 20.05, 99.95), {"id": "chiang-rai", "zh": True}),
    ("美功丹嫩莎多", (13.35, 99.90, 13.55, 100.05), {"id": "maeklong", "zh": True}),
    ("布城", (2.90, 101.65, 3.00, 101.75), {"id": "putrajaya"}),
    ("雲頂", (3.35, 101.75, 3.45, 101.85), {"id": "genting"}),
    ("普吉島", (7.75, 98.25, 8.20, 98.45), {"id": "phuket", "zh": True}),
    ("芭達雅", (12.74, 100.76, 13.02, 101.02), {"id": "pattaya", "zh": True}),
    ("喀比", (7.90, 98.66, 8.12, 99.30), {"id": "krabi", "zh": True}),
    ("蘇美島", (9.40, 99.91, 9.60, 100.10), {"id": "samui", "zh": True}),
    ("華欣", (12.40, 99.80, 12.90, 100.05), {"id": "hua-hin", "zh": True}),
    ("帕岸島", (9.65, 99.90, 9.85, 100.10), {"id": "koh-phangan", "zh": True}),
    ("濤島、南園島", (10.05, 99.75, 10.15, 99.90), {"id": "koh-tao", "zh": True}),
    ("大城", (14.30, 100.50, 14.40, 100.62), {"id": "ayutthaya", "zh": True}),
    ("檳城", (5.25, 100.17, 5.48, 100.36), {"id": "penang"}),
    ("馬六甲", (2.17, 102.20, 2.24, 102.30), {"id": "malacca"}),
    ("亞庇", (5.90, 116.00, 6.06, 116.16), {"id": "kota-kinabalu"}),
    ("蘭卡威", (6.24, 99.63, 6.48, 99.93), {"id": "langkawi"}),
    ("峴港會安", (15.85, 107.95, 16.25, 108.40), {"id": "da-nang"}),
    ("芽莊", (12.15, 109.14, 12.32, 109.28), {"id": "nha-trang"}),
    ("富國島", (9.98, 103.82, 10.45, 104.10), {"id": "phu-quoc"}),
    ("大叻", (11.81, 108.32, 12.05, 108.50), {"id": "da-lat"}),
    ("長灘島", (11.93, 121.90, 12.00, 121.96), {"id": "boracay"}),
    ("薄荷島", (9.50, 123.68, 9.85, 124.20), {"id": "bohol"}),
    # 2026-12-24 加的：峇里島含佩尼達島、藍夢島，西邊國家公園那一帶不含。
    ("峇里島", (-8.86, 114.95, -8.05, 115.72), {"id": "bali"}),
    ("關島", (13.22, 144.61, 13.67, 144.97), {"id": "guam"}),
    ("帛琉", (6.87, 134.12, 7.75, 134.68), {"id": "palau"}),
    # 吳哥窟；含空邦魯、崩密列、貢開。
    ("暹粒", (13.08, 103.68, 13.82, 104.58), {"id": "siem-reap", "zh": True, "latin": True}),
    # 歐洲：有中文名的用中文，不然用英文、當地名字。
    ("巴黎", (48.80, 2.20, 48.95, 2.45), {"id": "paris", "zh": True, "latin": True}),
    ("凡爾賽", (48.75, 2.10, 48.85, 2.15), {"id": "versailles", "zh": True, "latin": True}),
    ("巴黎迪士尼", (48.85, 2.75, 48.90, 2.80), {"id": "disneyland-paris", "zh": True, "latin": True}),
    ("倫敦", (51.40, -0.35, 51.60, 0.05), {"id": "london", "zh": True, "latin": True}),
    ("羅馬", (41.80, 12.40, 42.00, 12.60), {"id": "rome", "zh": True, "latin": True}),
    ("威尼斯", (45.40, 12.20, 45.55, 12.45), {"id": "venice", "zh": True, "latin": True}),
    ("佛羅倫斯", (43.70, 11.15, 43.85, 11.35), {"id": "florence", "zh": True, "latin": True}),
    ("米蘭", (45.40, 9.05, 45.55, 9.30), {"id": "milan", "zh": True, "latin": True}),
    ("比薩", (43.65, 10.35, 43.75, 10.45), {"id": "pisa", "zh": True, "latin": True}),
    ("五漁村", (44.05, 9.60, 44.20, 9.85), {"id": "cinque-terre", "zh": True, "latin": True}),
    ("巴塞隆納", (41.30, 2.05, 41.50, 2.25), {"id": "barcelona", "zh": True, "latin": True}),
    ("蒙塞拉特", (41.55, 1.80, 41.65, 1.90), {"id": "montserrat", "zh": True, "latin": True}),
    ("阿姆斯特丹", (52.30, 4.75, 52.45, 5.05), {"id": "amsterdam", "zh": True, "latin": True}),
    ("贊斯堡", (52.45, 4.75, 52.50, 4.85), {"id": "zaanse-schans", "zh": True, "latin": True}),
    ("布拉格", (50.00, 14.30, 50.15, 14.60), {"id": "prague", "zh": True, "latin": True}),
    ("維也納", (48.10, 16.25, 48.30, 16.50), {"id": "vienna", "zh": True, "latin": True}),
    ("蘇黎世", (47.30, 8.40, 47.50, 8.65), {"id": "zurich", "zh": True, "latin": True}),
    ("萊茵瀑布", (47.65, 8.55, 47.70, 8.70), {"id": "rhine-falls", "zh": True, "latin": True}),
    ("琉森", (46.95, 8.15, 47.10, 8.50), {"id": "lucerne", "zh": True, "latin": True}),
    ("英格堡（鐵力士山）", (46.75, 8.35, 46.85, 8.45), {"id": "titlis", "zh": True, "latin": True}),
    ("因特拉肯（少女峰）", (46.45, 7.65, 46.80, 8.10), {"id": "interlaken-jungfrau", "zh": True, "latin": True}),
    ("策馬特", (45.90, 7.65, 46.05, 7.80), {"id": "zermatt", "zh": True, "latin": True}),
    ("慕尼黑", (48.05, 11.40, 48.30, 11.75), {"id": "munich", "zh": True, "latin": True}),
    ("新天鵝堡（福森）", (47.50, 10.65, 47.65, 10.85), {"id": "neuschwanstein", "zh": True, "latin": True}),
    ("伊斯坦堡", (40.85, 28.80, 41.15, 29.15), {"id": "istanbul", "zh": True, "latin": True}),
    ("卡帕多奇亞", (38.35, 34.70, 38.75, 34.95), {"id": "cappadocia", "zh": True, "latin": True}),
    ("雪梨", (-34.00, 151.05, -33.70, 151.35), {"id": "sydney", "zh": True, "latin": True}),
    ("藍山", (-33.75, 150.25, -33.65, 150.40), {"id": "blue-mountains", "zh": True, "latin": True}),
    ("墨爾本", (-37.95, 144.85, -37.70, 145.10), {"id": "melbourne", "zh": True, "latin": True}),
    ("大洋路十二門徒", (-38.70, 143.05, -38.60, 143.15), {"id": "twelve-apostles", "zh": True, "latin": True}),
    ("菲利普島", (-38.55, 145.10, -38.40, 145.40), {"id": "phillip-island", "zh": True, "latin": True}),
    ("丹德農山脈（普芬比利蒸汽火車）", (-38.00, 145.30, -37.80, 145.50), {"id": "dandenong", "zh": True, "latin": True}),
    ("大洋路", (-38.90, 143.45, -38.30, 144.40), {"id": "great-ocean-road", "zh": True, "latin": True}),
    ("摩寧頓半島", (-38.50, 144.65, -38.20, 145.10), {"id": "mornington", "zh": True, "latin": True}),
    ("布里斯本", (-27.60, 152.90, -27.35, 153.15), {"id": "brisbane", "zh": True, "latin": True}),
    ("黃金海岸", (-28.20, 153.25, -27.85, 153.55), {"id": "gold-coast", "zh": True, "latin": True}),
    ("凱恩斯", (-17.00, 145.55, -16.65, 146.05), {"id": "cairns", "zh": True, "latin": True}),
    ("奧克蘭", (-37.05, 174.60, -36.75, 175.15), {"id": "auckland", "zh": True, "latin": True}),
    ("瑪塔瑪塔（哈比屯）", (-37.90, 175.60, -37.80, 175.80), {"id": "hobbiton", "zh": True, "latin": True}),
    ("羅托魯瓦", (-38.40, 176.10, -38.05, 176.45), {"id": "rotorua", "zh": True, "latin": True}),
    ("皇后鎮", (-45.15, 168.50, -44.90, 168.90), {"id": "queenstown", "zh": True, "latin": True}),
    ("格林諾奇", (-44.95, 168.30, -44.75, 168.50), {"id": "glenorchy", "zh": True, "latin": True}),
    ("基督城", (-43.65, 172.45, -43.40, 172.80), {"id": "christchurch", "zh": True, "latin": True}),
    ("紐約", (40.55, -74.05, 40.90, -73.75), {"id": "new-york", "zh": True, "latin": True}),
    ("洛杉磯", (33.90, -118.55, 34.20, -118.05), {"id": "los-angeles", "zh": True, "latin": True}),
    ("安納罕（加州迪士尼）", (33.75, -118.00, 33.90, -117.85), {"id": "anaheim", "zh": True, "latin": True}),
    ("馬里布", (34.00, -118.95, 34.10, -118.55), {"id": "malibu", "zh": True, "latin": True}),
    ("長灘", (33.70, -118.30, 33.85, -118.10), {"id": "long-beach", "zh": True, "latin": True}),
    ("舊金山", (37.60, -122.55, 37.85, -122.35), {"id": "san-francisco", "zh": True, "latin": True}),
    ("蘇薩利托、穆爾紅木森林", (37.85, -122.65, 37.95, -122.40), {"id": "marin", "zh": True, "latin": True}),
    ("矽谷", (37.25, -122.20, 37.45, -121.85), {"id": "silicon-valley", "zh": True, "latin": True}),
    ("拉斯維加斯", (36.00, -115.35, 36.30, -115.05), {"id": "las-vegas", "zh": True, "latin": True}),
    ("大峽谷", (36.00, -112.20, 36.10, -111.95), {"id": "grand-canyon", "zh": True, "latin": True}),
    ("歐胡島（檀香山）", (21.25, -158.30, 21.75, -157.65), {"id": "oahu", "zh": True, "latin": True}),
    ("西雅圖", (47.50, -122.45, 47.70, -122.25), {"id": "seattle", "zh": True, "latin": True}),
    ("溫哥華", (49.10, -123.30, 49.40, -122.90), {"id": "vancouver", "zh": True, "latin": True}),
    ("多倫多", (43.55, -79.65, 43.85, -79.15), {"id": "toronto", "zh": True, "latin": True}),
    ("尼加拉瀑布", (43.00, -79.20, 43.30, -79.00), {"id": "niagara", "zh": True, "latin": True}),
    ("班夫", (51.10, -115.70, 51.25, -115.45), {"id": "banff", "zh": True, "latin": True}),
    ("露易絲湖", (51.30, -116.30, 51.45, -116.10), {"id": "lake-louise", "zh": True, "latin": True}),
    # 2026-12-29 加的（已有國家的其他城市）
    ("新潟", (37.80, 138.95, 38.00, 139.15), {"id": "niigata"}),
    ("越後湯澤", (36.75, 138.70, 37.00, 138.85), {"id": "yuzawa"}),
    ("青森", (40.60, 140.65, 40.95, 140.90), {"id": "aomori"}),
    ("弘前", (40.55, 140.40, 40.70, 140.55), {"id": "hirosaki"}),
    ("秋田", (39.65, 140.05, 39.80, 140.20), {"id": "akita"}),
    ("角館、田澤湖", (39.55, 140.50, 39.80, 140.75), {"id": "kakunodate"}),
    ("福井", (35.95, 136.10, 36.30, 136.55), {"id": "fukui"}),
    ("德島、鳴門", (34.00, 134.40, 34.30, 134.70), {"id": "tokushima"}),
    ("高知", (33.45, 133.45, 33.70, 133.80), {"id": "kochi"}),
    ("佐賀、嬉野、武雄", (33.05, 129.85, 33.35, 130.40), {"id": "saga"}),
    ("宮崎", (31.60, 131.30, 32.00, 131.50), {"id": "miyazaki"}),
    ("高千穗", (32.65, 131.25, 32.80, 131.40), {"id": "takachiho"}),
    ("奄美大島", (28.25, 129.35, 28.55, 129.75), {"id": "amami"}),
    ("北碧", (13.90, 99.30, 14.15, 99.65), {"id": "kanchanaburi", "zh": True}),
    ("考艾", (14.25, 101.25, 14.75, 101.60), {"id": "khao-yai", "zh": True}),
    ("拜縣", (19.25, 98.35, 19.45, 98.50), {"id": "pai", "zh": True}),
    ("下龍灣", (20.80, 106.90, 21.05, 107.25), {"id": "ha-long"}),
    ("沙壩", (22.25, 103.75, 22.40, 103.90), {"id": "sa-pa"}),
    ("寧平", (20.15, 105.80, 20.40, 106.05), {"id": "ninh-binh"}),
    ("美奈", (10.85, 108.05, 11.10, 108.45), {"id": "mui-ne"}),
    ("新山", (1.40, 103.55, 1.70, 103.90), {"id": "johor-bahru"}),
    ("怡保", (4.45, 101.00, 4.70, 101.20), {"id": "ipoh"}),
    ("金馬崙高原", (4.40, 101.30, 4.60, 101.45), {"id": "cameron-highlands"}),
    ("愛妮島", (11.05, 119.25, 11.35, 119.50), {"id": "el-nido"}),
    ("公主港", (9.65, 118.65, 9.90, 118.85), {"id": "puerto-princesa"}),
    ("日惹", (-7.95, 110.15, -7.55, 110.55), {"id": "yogyakarta"}),
    ("金邊", (11.45, 104.80, 11.65, 105.00), {"id": "phnom-penh", "zh": True, "latin": True}),
    ("尼斯、摩納哥", (43.65, 7.15, 43.80, 7.50), {"id": "nice-monaco", "zh": True, "latin": True}),
    ("里昂", (45.70, 4.75, 45.80, 4.95), {"id": "lyon", "zh": True, "latin": True}),
    ("史特拉斯堡", (48.50, 7.65, 48.65, 7.85), {"id": "strasbourg", "zh": True, "latin": True}),
    ("科瑪", (48.00, 7.25, 48.25, 7.40), {"id": "colmar", "zh": True, "latin": True}),
    ("聖米歇爾山", (48.55, -1.55, 48.70, -1.40), {"id": "mont-saint-michel", "zh": True, "latin": True}),
    ("愛丁堡", (55.85, -3.40, 56.00, -3.05), {"id": "edinburgh", "zh": True, "latin": True}),
    ("曼徹斯特", (53.40, -2.35, 53.55, -2.15), {"id": "manchester", "zh": True, "latin": True}),
    ("利物浦", (53.35, -3.05, 53.45, -2.85), {"id": "liverpool", "zh": True, "latin": True}),
    ("牛津、比斯特購物村", (51.70, -1.40, 51.90, -1.10), {"id": "oxford", "zh": True, "latin": True}),
    ("劍橋", (52.15, 0.05, 52.25, 0.20), {"id": "cambridge", "zh": True, "latin": True}),
    ("巴斯", (51.35, -2.45, 51.45, -2.30), {"id": "bath", "zh": True, "latin": True}),
    ("拿坡里、龐貝", (40.70, 14.10, 40.95, 14.55), {"id": "naples", "zh": True, "latin": True}),
    ("阿瑪菲海岸、蘇連多、卡布里", (40.50, 14.15, 40.70, 14.70), {"id": "amalfi", "zh": True, "latin": True}),
    ("馬德里", (40.35, -3.80, 40.55, -3.55), {"id": "madrid", "zh": True, "latin": True}),
    ("托雷多", (39.80, -4.05, 39.90, -3.95), {"id": "toledo", "zh": True, "latin": True}),
    ("塞維亞", (37.30, -6.05, 37.45, -5.90), {"id": "seville", "zh": True, "latin": True}),
    ("格拉納達", (37.10, -3.65, 37.25, -3.55), {"id": "granada", "zh": True, "latin": True}),
    ("庫倫洛夫", (48.75, 14.25, 48.85, 14.40), {"id": "cesky-krumlov", "zh": True, "latin": True}),
    ("卡羅維瓦利", (50.15, 12.70, 50.30, 12.95), {"id": "karlovy-vary", "zh": True, "latin": True}),
    ("薩爾斯堡", (47.70, 12.95, 47.90, 13.15), {"id": "salzburg", "zh": True, "latin": True}),
    ("哈修塔特", (47.50, 13.55, 47.65, 13.75), {"id": "hallstatt", "zh": True, "latin": True}),
    ("因斯布魯克", (47.20, 11.30, 47.35, 11.65), {"id": "innsbruck", "zh": True, "latin": True}),
    ("日內瓦", (46.15, 6.05, 46.30, 6.25), {"id": "geneva", "zh": True, "latin": True}),
    ("伯恩", (46.90, 7.35, 47.00, 7.50), {"id": "bern", "zh": True, "latin": True}),
    ("柏林", (52.40, 13.20, 52.60, 13.55), {"id": "berlin", "zh": True, "latin": True}),
    ("波茨坦", (52.35, 13.00, 52.45, 13.15), {"id": "potsdam", "zh": True, "latin": True}),
    ("法蘭克福", (50.00, 8.55, 50.20, 8.80), {"id": "frankfurt", "zh": True, "latin": True}),
    ("漢堡", (53.50, 9.85, 53.65, 10.10), {"id": "hamburg", "zh": True, "latin": True}),
    ("科隆", (50.75, 6.85, 51.00, 7.10), {"id": "cologne", "zh": True, "latin": True}),
    ("海德堡", (49.35, 8.60, 49.45, 8.75), {"id": "heidelberg", "zh": True, "latin": True}),
    ("羅騰堡", (49.35, 10.15, 49.40, 10.25), {"id": "rothenburg", "zh": True, "latin": True}),
    ("伯斯", (-32.10, 115.70, -31.80, 115.95), {"id": "perth", "zh": True, "latin": True}),
    ("阿德雷德", (-35.05, 138.45, -34.85, 138.85), {"id": "adelaide", "zh": True, "latin": True}),
    ("荷巴特", (-42.95, 147.20, -42.65, 147.50), {"id": "hobart", "zh": True, "latin": True}),
    ("威靈頓", (-41.35, 174.70, -41.25, 174.85), {"id": "wellington", "zh": True, "latin": True}),
    ("瓦納卡", (-44.75, 169.00, -44.65, 169.25), {"id": "wanaka", "zh": True, "latin": True}),
    ("蒂卡波湖、庫克山", (-44.30, 170.05, -43.65, 170.60), {"id": "tekapo-mount-cook", "zh": True, "latin": True}),
    ("蒙特婁", (45.40, -73.70, 45.60, -73.50), {"id": "montreal", "zh": True, "latin": True}),
    ("魁北克市", (46.75, -71.35, 46.90, -71.10), {"id": "quebec-city", "zh": True, "latin": True}),
    ("維多利亞（加拿大）", (48.40, -123.50, 48.60, -123.30), {"id": "victoria-bc", "zh": True, "latin": True}),
    ("波士頓", (42.25, -71.20, 42.45, -70.95), {"id": "boston", "zh": True, "latin": True}),
    ("華盛頓", (38.80, -77.15, 39.00, -76.95), {"id": "washington-dc", "zh": True, "latin": True}),
    ("芝加哥", (41.75, -87.75, 42.00, -87.55), {"id": "chicago", "zh": True, "latin": True}),
    ("費城", (39.85, -75.25, 40.05, -75.10), {"id": "philadelphia", "zh": True, "latin": True}),
    ("聖地牙哥", (32.50, -117.30, 32.95, -117.00), {"id": "san-diego", "zh": True, "latin": True}),
    ("奧蘭多", (28.30, -81.65, 28.65, -81.30), {"id": "orlando", "zh": True, "latin": True}),
    ("茂宜島", (20.55, -156.75, 21.05, -155.95), {"id": "maui", "zh": True, "latin": True}),
    # 2026-12-29 加的（新的國家）
    ("里斯本、辛特拉", (38.65, -9.55, 38.85, -9.05), {"id": "lisbon", "zh": True, "latin": True}),
    ("波多", (41.10, -8.75, 41.20, -8.55), {"id": "porto", "zh": True, "latin": True}),
    ("雅典", (37.85, 23.60, 38.05, 23.85), {"id": "athens", "zh": True, "latin": True}),
    ("聖托里尼", (36.30, 25.30, 36.50, 25.50), {"id": "santorini", "zh": True, "latin": True}),
    ("布達佩斯", (47.40, 18.95, 47.60, 19.20), {"id": "budapest", "zh": True, "latin": True}),
    ("布魯塞爾", (50.75, 4.25, 50.95, 4.50), {"id": "brussels", "zh": True, "latin": True}),
    ("布魯日", (51.15, 3.15, 51.25, 3.30), {"id": "bruges", "zh": True, "latin": True}),
    ("杜布羅夫尼克", (42.60, 18.00, 42.70, 18.20), {"id": "dubrovnik", "zh": True, "latin": True}),
    ("札格瑞布", (45.75, 15.85, 45.85, 16.10), {"id": "zagreb", "zh": True, "latin": True}),
    ("斯普利特", (43.45, 16.35, 43.55, 16.55), {"id": "split", "zh": True, "latin": True}),
    ("十六湖國家公園", (44.80, 15.55, 44.95, 15.70), {"id": "plitvice", "zh": True, "latin": True}),
    ("盧比安納", (46.00, 14.45, 46.10, 14.60), {"id": "ljubljana", "zh": True, "latin": True}),
    ("布雷德湖", (46.30, 14.00, 46.40, 14.15), {"id": "bled", "zh": True, "latin": True}),
    ("克拉科夫", (49.95, 19.85, 50.15, 20.10), {"id": "krakow", "zh": True, "latin": True}),
    ("奧斯威辛", (50.00, 19.15, 50.05, 19.25), {"id": "auschwitz", "zh": True, "latin": True}),
    ("哥本哈根", (55.60, 12.45, 55.75, 12.70), {"id": "copenhagen", "zh": True, "latin": True}),
    ("斯德哥爾摩", (59.25, 17.90, 59.40, 18.20), {"id": "stockholm", "zh": True, "latin": True}),
    ("奧斯陸", (59.85, 10.60, 60.00, 10.90), {"id": "oslo", "zh": True, "latin": True}),
    ("卑爾根", (60.30, 5.20, 60.45, 5.45), {"id": "bergen", "zh": True, "latin": True}),
    ("特羅姆瑟", (69.60, 18.80, 69.70, 19.10), {"id": "tromso", "zh": True, "latin": True}),
    ("赫爾辛基", (60.10, 24.80, 60.25, 25.10), {"id": "helsinki", "zh": True, "latin": True}),
    ("羅瓦涅米", (66.45, 25.60, 66.60, 25.90), {"id": "rovaniemi", "zh": True, "latin": True}),
    ("雷克雅維克", (64.05, -22.10, 64.20, -21.70), {"id": "reykjavik", "zh": True, "latin": True}),
    ("藍湖溫泉", (63.85, -22.50, 63.90, -22.40), {"id": "blue-lagoon", "zh": True, "latin": True}),
    ("冰島黃金圈", (64.10, -21.25, 64.35, -20.05), {"id": "golden-circle", "zh": True, "latin": True}),
    ("杜拜", (24.95, 54.95, 25.35, 55.45), {"id": "dubai", "zh": True, "latin": True}),
    ("阿布達比", (24.30, 54.25, 24.60, 54.70), {"id": "abu-dhabi", "zh": True, "latin": True}),
    ("馬爾地夫", (3.75, 73.30, 4.50, 73.70), {"id": "maldives", "zh": True, "latin": True}),
    ("永珍", (17.90, 102.55, 18.05, 102.80), {"id": "vientiane", "zh": True, "latin": True}),
    ("龍坡邦", (19.70, 101.95, 20.10, 102.25), {"id": "luang-prabang", "zh": True, "latin": True}),
    # 台灣既有城市以外的餐飲資料，由 gen_taiwan_food.py 從 Geofabrik PBF 產生。
    ("台灣其他餐飲", (21.7, 118.0, 26.5, 122.2), {"id": "taiwan-food", "kinds": FOOD_KINDS}),
    ("台灣其他景點住宿", (21.7, 118.0, 26.5, 122.2), {"id": "taiwan-sight", "kinds": SIGHT_KINDS}),
    # 露營用：全台灣的營地、加油站、超市、戶外用品、淋浴間、溫泉澡堂（山上也要有，城市的格子涵蓋不到）。
    ("台灣露營", (21.85, 119.95, 25.35, 122.05), {"id": "taiwan-camp", "kinds": CAMP_KINDS, "step": 0.5}),
    # 2026-12-30 加的。
    ("皮皮島", (7.65, 98.70, 7.85, 98.85), {"id": "koh-phi-phi", "zh": True}),
    ("蘭塔島", (7.45, 99.00, 7.70, 99.15), {"id": "koh-lanta", "zh": True}),
    ("象島", (11.95, 102.25, 12.20, 102.45), {"id": "koh-chang", "zh": True}),
    ("沙美島", (12.50, 101.40, 12.60, 101.50), {"id": "koh-samet", "zh": True}),
    ("順化", (16.35, 107.45, 16.60, 107.70), {"id": "hue"}),
    ("棉堡", (37.75, 29.00, 38.00, 29.20), {"id": "pamukkale", "zh": True, "latin": True}),
    ("以弗所、庫薩達瑟", (37.80, 27.20, 38.00, 27.45), {"id": "ephesus", "zh": True, "latin": True}),
    ("巨石陣、索爾茲伯里", (51.05, -1.90, 51.20, -1.75), {"id": "stonehenge", "zh": True, "latin": True}),
    ("科茲窩", (51.70, -2.00, 52.10, -1.60), {"id": "cotswolds", "zh": True, "latin": True}),
    ("約克", (53.90, -1.20, 54.00, -1.00), {"id": "york", "zh": True, "latin": True}),
    ("羊角村", (52.65, 6.00, 52.80, 6.20), {"id": "giethoorn", "zh": True, "latin": True}),
    ("蒙特勒", (46.35, 6.80, 46.50, 7.00), {"id": "montreux", "zh": True, "latin": True}),
    ("羚羊峽谷、馬蹄灣", (36.80, -111.60, 37.00, -111.30), {"id": "page", "zh": True, "latin": True}),
    ("惠斯勒", (50.05, -123.05, 50.20, -122.85), {"id": "whistler", "zh": True, "latin": True}),
    # 2026-12-31 加的。
    ("長久手（吉卜力公園）", (35.10, 137.02, 35.25, 137.20), {"id": "nagakute"}),
    ("犬山", (35.30, 136.85, 35.45, 137.05), {"id": "inuyama"}),
    ("長島、桑名", (34.95, 136.60, 35.15, 136.80), {"id": "nagashima"}),
    ("名古屋港金城埠頭", (34.98, 136.80, 35.05, 136.92), {"id": "nagoya-port"}),
    ("常滑、中部機場", (34.80, 136.75, 34.95, 136.90), {"id": "tokoname"}),
    ("御殿場", (35.25, 138.85, 35.40, 139.00), {"id": "gotemba"}),
    ("法隆寺", (34.55, 135.65, 34.65, 135.80), {"id": "horyuji"}),
    ("佐世保、豪斯登堡", (33.05, 129.65, 33.25, 129.85), {"id": "sasebo"}),
    ("三田、有馬北", (34.85, 135.15, 34.95, 135.30), {"id": "arima-sanda"}),
    ("北九州、門司港", (33.85, 130.80, 33.95, 131.05), {"id": "kitakyushu"}),
    ("下關", (33.95, 130.85, 34.00, 131.05), {"id": "shimonoseki"}),
    ("多摩、立川", (35.60, 139.35, 35.75, 139.50), {"id": "tama"}),
    ("高尾山、八王子", (35.60, 139.20, 35.70, 139.35), {"id": "takao"}),
    ("大久野島、竹原", (34.25, 132.85, 34.35, 133.05), {"id": "okunoshima"}),
    ("明石、淡路島北", (34.50, 134.90, 34.70, 135.05), {"id": "akashi-awaji"}),
    ("木更津", (35.30, 139.85, 35.50, 140.05), {"id": "kisarazu"}),
    ("墨寶", (9.75, 123.30, 10.00, 123.45), {"id": "moalboal"}),
    ("歐斯陸", (9.40, 123.30, 9.60, 123.50), {"id": "oslob"}),
    ("坎城", (43.50, 6.90, 43.65, 7.15), {"id": "cannes", "zh": True, "latin": True}),
    ("芒通", (43.70, 7.50, 43.85, 7.55), {"id": "menton", "zh": True, "latin": True}),
    ("古芝", (11.00, 106.40, 11.15, 106.55), {"id": "cu-chi"}),
    ("美萩、湄公河", (10.25, 106.25, 10.45, 106.45), {"id": "my-tho"}),
    ("茵他儂山", (18.45, 98.40, 18.65, 98.70), {"id": "doi-inthanon", "zh": True}),
    ("聖塔克拉利塔（六旗）", (34.35, -118.65, 34.45, -118.50), {"id": "santa-clarita", "zh": True, "latin": True}),
    ("白石", (49.00, -122.90, 49.10, -122.70), {"id": "white-rock", "zh": True, "latin": True}),
    # 2026-12-31 再加的 58 個。
    ("松江、足立美術館", (35.35, 132.90, 35.55, 133.20), {"id": "matsue"}),
    ("出雲", (35.30, 132.60, 35.45, 132.80), {"id": "izumo"}),
    ("琴平（金刀比羅宮）", (34.15, 133.75, 34.25, 133.90), {"id": "kotohira"}),
    ("乳頭溫泉", (39.75, 140.75, 39.85, 140.85), {"id": "nyuto"}),
    ("東伊豆、河津", (34.70, 138.90, 34.85, 139.15), {"id": "higashi-izu"}),
    ("九重、黑川溫泉", (33.00, 131.00, 33.25, 131.30), {"id": "kokonoe-kurokawa"}),
    ("阿蘇", (32.85, 130.95, 33.00, 131.20), {"id": "aso"}),
    ("五箇山", (36.35, 136.85, 36.50, 137.00), {"id": "gokayama"}),
    ("城崎溫泉、出石", (35.40, 134.75, 35.70, 134.95), {"id": "kinosaki"}),
    ("天橋立、伊根", (35.50, 135.15, 35.80, 135.35), {"id": "amanohashidate-ine"}),
    ("平泉、一關", (38.90, 141.00, 39.05, 141.30), {"id": "hiraizumi"}),
    ("山形、藏王", (38.10, 140.25, 38.35, 140.50), {"id": "yamagata-zao"}),
    ("銀山溫泉", (38.55, 140.50, 38.60, 140.55), {"id": "ginzan"}),
    ("草津溫泉", (36.60, 138.55, 36.65, 138.65), {"id": "kusatsu"}),
    ("長野、地獄谷", (36.55, 138.15, 36.80, 138.50), {"id": "nagano-jigokudani"}),
    ("白馬", (36.60, 137.75, 36.80, 137.95), {"id": "hakuba"}),
    ("水戶、常陸海濱公園", (36.30, 140.40, 36.45, 140.65), {"id": "hitachinaka"}),
    ("足利、佐野", (36.25, 139.40, 36.40, 139.65), {"id": "ashikaga"}),
    ("那須", (36.95, 139.95, 37.15, 140.10), {"id": "nasu"}),
    ("高野山", (34.20, 135.55, 34.25, 135.65), {"id": "koyasan"}),
    ("那智勝浦、新宮", (33.55, 135.85, 33.75, 136.05), {"id": "nachi-katsuura"}),
    ("西表島", (24.25, 123.65, 24.45, 124.05), {"id": "iriomote"}),
    ("屋久島", (30.20, 130.35, 30.50, 130.70), {"id": "yakushima"}),
    ("釧路、阿寒湖", (42.95, 144.05, 43.65, 144.55), {"id": "kushiro-akan"}),
    ("網走、知床", (43.95, 144.10, 44.20, 145.25), {"id": "abashiri-shiretoko"}),
    ("江華島", (37.55, 126.25, 37.80, 126.55), {"id": "ganghwa", "zh": True}),
    ("潭陽、光州", (35.10, 126.75, 35.40, 127.05), {"id": "damyang-gwangju", "zh": True}),
    ("坡州", (37.70, 126.65, 37.95, 126.85), {"id": "paju", "zh": True}),
    ("大田", (36.25, 127.30, 36.45, 127.50), {"id": "daejeon", "zh": True}),
    ("丹陽", (36.95, 128.30, 37.05, 128.50), {"id": "danyang", "zh": True}),
    ("麗貝島", (6.45, 99.25, 6.55, 99.35), {"id": "koh-lipe", "zh": True}),
    ("素可泰", (16.95, 99.65, 17.05, 99.85), {"id": "sukhothai", "zh": True}),
    ("愛侶灣瀑布", (14.30, 99.05, 14.45, 99.20), {"id": "erawan", "zh": True}),
    ("合艾", (6.95, 100.40, 7.05, 100.55), {"id": "hat-yai", "zh": True}),
    ("吉利群島、龍目島", (-8.55, 116.00, -8.30, 116.15), {"id": "gili-lombok"}),
    ("科莫多、拉布安巴焦", (-8.80, 119.35, -8.40, 119.95), {"id": "labuan-bajo"}),
    ("錫亞高", (9.70, 126.00, 9.95, 126.20), {"id": "siargao"}),
    ("科隆島", (11.95, 120.15, 12.05, 120.25), {"id": "coron"}),
    ("碧瑤", (16.35, 120.55, 16.50, 120.65), {"id": "baguio"}),
    ("仙本那", (4.20, 118.55, 4.55, 118.75), {"id": "semporna"}),
    ("國王湖、貝希特斯加登", (47.50, 12.80, 47.70, 13.05), {"id": "berchtesgaden", "zh": True, "latin": True}),
    ("霞慕尼", (45.80, 6.80, 46.00, 7.00), {"id": "chamonix", "zh": True, "latin": True}),
    ("亞維儂", (43.90, 4.75, 44.00, 4.90), {"id": "avignon", "zh": True, "latin": True}),
    ("安錫", (45.85, 6.05, 45.95, 6.20), {"id": "annecy", "zh": True, "latin": True}),
    ("維洛納", (45.40, 10.90, 45.50, 11.05), {"id": "verona", "zh": True, "latin": True}),
    ("科莫湖", (45.75, 9.05, 46.05, 9.30), {"id": "como", "zh": True, "latin": True}),
    ("西恩納", (43.25, 11.25, 43.35, 11.40), {"id": "siena", "zh": True, "latin": True}),
    ("波隆那", (44.45, 11.25, 44.55, 11.40), {"id": "bologna", "zh": True, "latin": True}),
    ("瓦倫西亞", (39.40, -0.45, 39.50, -0.30), {"id": "valencia", "zh": True, "latin": True}),
    ("哥多華", (37.85, -4.85, 37.95, -4.70), {"id": "cordoba", "zh": True, "latin": True}),
    ("隆達", (36.70, -5.20, 36.80, -5.10), {"id": "ronda", "zh": True, "latin": True}),
    ("聖塞巴斯提安", (43.25, -2.05, 43.35, -1.90), {"id": "san-sebastian", "zh": True, "latin": True}),
    ("米克諾斯", (37.35, 25.25, 37.50, 25.45), {"id": "mykonos", "zh": True, "latin": True}),
    ("梅特歐拉（天空之城）", (39.65, 21.60, 39.75, 21.70), {"id": "meteora", "zh": True, "latin": True}),
    ("優勝美地", (37.45, -119.75, 37.80, -119.50), {"id": "yosemite", "zh": True, "latin": True}),
    ("錫安國家公園", (37.15, -113.05, 37.30, -112.90), {"id": "zion", "zh": True, "latin": True}),
    ("邁阿密", (25.70, -80.30, 25.90, -80.10), {"id": "miami", "zh": True, "latin": True}),
    ("紐奧良", (29.90, -90.15, 30.00, -90.00), {"id": "new-orleans", "zh": True, "latin": True}),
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
        return _s2t.convert(tags["name:zh"].strip()).replace("悉尼", "雪梨").replace("三藩市", "舊金山")  # 台灣的叫法
    if zh and tags.get("name:en"):
        return tags["name:en"].strip()
    return tags.get("name", "").strip() or None


def has_readable_name(tags, latin=False):
    """有中文或英文名字（韓國的店只有韓文名字的話看不懂，吃的就不收）。"""
    return any(tags.get(k) for k in ("name:zh-Hant", "name:zh-TW", "name:zh", "name:en")) \
        or bool(latin and re.search("[A-Za-z]{2}|[一-龥]", tags.get("name", "")))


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


DAYS = ["mo", "tu", "we", "th", "fr", "sa", "su"]
_DAY = "(?:mo|tu|we|th|fr|sa|su|ph|sh)"
_SPAN = r"\d{1,2}:\d{2}\s*-\s*\d{1,2}:\d{2}"
_RULE = re.compile(rf"((?:{_DAY}(?:\s*-\s*{_DAY})?\s*,?\s*)+)?:?\s*({_SPAN}(?:\s*,\s*{_SPAN})*|off|closed)")


def weekly_hours(text):
    """OSM 的 opening_hours → 週一到週日，「1100-1400,1700-2100;…」共七段，公休是空的；每天一樣就只寫一段。
    有季節、日期、第幾個星期日這種寫法的看不準，回傳空字串（寧可不顯示，不要顯示錯的）。"""
    text = re.sub(r'"[^"]*"', "", text or "").lower().replace("–", "-").replace("24:00-24:00", "00:00-24:00").strip()
    # 「每月第一個週日公休」「一到三月公休」沒辦法用一週七天表示。
    if not text or "[" in text or re.search(r"(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s*-", text):
        return ""
    if re.fullmatch(r"24/7|(mo-su\s*)?00:00-24:00", text):
        return "0000-2400"
    week = [None] * 7
    for rule in filter(None, (r.strip() for r in re.split(r";|\|\|", text))):
        if re.fullmatch(r".*\b(off|closed)", rule) and re.search(r"\d|jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|easter", rule):
            continue  # 「12/25 公休」這種特別日子，不影響平常
        if re.sub(r"[\s,:]", "", _RULE.sub("", rule)):
            return ""
        first = {}
        for days, times in _RULE.findall(rule):
            chosen = set()
            for a, b in re.findall(rf"({_DAY})(?:\s*-\s*({_DAY}))?", days):
                if a in ("ph", "sh") or b in ("ph", "sh"):
                    continue
                i, j = DAYS.index(a), DAYS.index(b or a)
                chosen |= {(i + k) % 7 for k in range((j - i) % 7 + 1)}
            if not days.strip():
                chosen = set(range(7))
            spans = []
            for h1, m1, h2, m2 in re.findall(r"(\d{1,2}):(\d{2})\s*-\s*(\d{1,2}):(\d{2})", times):
                h1, h2 = int(h1), int(h2)
                if h1 > 24 or h2 > 30 or int(m1) > 59 or int(m2) > 59:
                    return ""
                if (h2, m2) > (24, "00"):
                    h2 -= 24
                spans.append(f"{h1:02d}{m1}-{h2:02d}{m2}")
            for day in chosen:
                first[day] = first.get(day, []) + spans  # 同一條規則裡寫了兩次就接起來
        for day, spans in first.items():
            week[day] = spans
    if not any(week):
        return ""
    parts = [",".join(sorted(d or [])) for d in week]
    return parts[0] if len(set(parts)) == 1 else ";".join(parts)


def extras(kind, tags):
    """第七欄料理類型、第八欄每週營業時間；沒有就不寫。住宿的營業時間是櫃台時間，不收。"""
    cuisine = tags.get("cuisine", "") if kind in EATS else ""
    hours = "" if kind in ("hotel", "motel", "camp") else weekly_hours(tags.get("opening_hours", ""))
    return [cuisine, hours] if hours else [cuisine] if cuisine else []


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
            if options.get("zh") and (kind in EATS or options.get("latin")) and not has_readable_name(tags, options.get("latin")):
                continue
            found[f"{el['type'][0]}{el['id']}"] = [name, round(lat, 5), round(lon, 5), kind, score(tags), address(tags)]
            found[f"{el['type'][0]}{el['id']}"] += extras(kind, tags)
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


def bundle(src_dir, out_dir):
    """--bundle：網站上每個地區的檔和索引原封不動複製成 App 內建的資料夾（版本一樣，剛裝好的手機才不會重複下載）。"""
    os.makedirs(out_dir, exist_ok=True)
    files = {"index.json"} | {r["file"] for r in json.load(open(os.path.join(src_dir, "index.json"), encoding="utf-8"))["regions"]}
    for old in set(os.listdir(out_dir)) - files:
        if old.endswith(".json"):
            os.remove(os.path.join(out_dir, old))
    for file in sorted(files):
        shutil.copyfile(os.path.join(src_dir, file), os.path.join(out_dir, file))
    print(f"{len(files) - 1} 個地區", file=sys.stderr)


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
        sys.exit("用法看檔案最上面")
