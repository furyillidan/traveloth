"""從 Overture Maps（https://overturemaps.org）產生搜尋用的店家資料，切成小塊放在 shops/。

用法：python3 tools/gen_shops.py shops        （要先 pip install pyarrow）

- 餐飲之外，2026-12-23 加了景點、廟宇、市場夜市、伴手禮、百貨、住宿（類別很亂，用「類別＋名稱」一起判斷）。OpenStreetMap（places/）的小吃店很少，這份補搜尋分頁用；自動排行程不用這份，因為會有已經歇業的店。
- 0.05 度（約 5 公里）一塊，檔名是「緯度×20_經度×20.json」。App 搜尋時只下載附近幾塊（App 的 OpenShops.swift）。
- 2026-12-23 加了日本、韓國，和香港、澳門、泰國、越南、新加坡、馬來西亞、菲律賓常去的城市，2026-12-24 加了峇里島、關島、帛琉、暹粒（ABROAD，規則在 shops_abroad.py、shops_asia.py、shops_europe.py），接著加了巴黎、倫敦、羅馬、巴塞隆納、阿姆斯特丹、布拉格、維也納，還有澳洲、美國的大城市（shops_english.py）；2026-12-27 加了義大利北部、瑞士、慕尼黑一帶、伊斯坦堡、卡帕多奇亞、紐西蘭、加拿大（shops_west.py），韓國加了春川加平、統營巨濟。加城市＝ABROAD 加一行。
- 每一筆：[店名, 緯度, 經度, 種類, 電話, 地址, 料理類型, 搜尋用的中文關鍵字（沒有就不寫；台灣的規則在 shops_taiwan.py）]。格式改了要同步改 OpenShops.swift。
- 授權：Overture 的地點是 CDLA-Permissive-2.0（部分 Foursquare 是 Apache-2.0、AllThePlaces 是 CC0），不含 OpenStreetMap，
  不要跟 places/ 混成同一個檔。
"""
import collections
import concurrent.futures
import datetime
import json
import math
import pathlib
import re
import sys
import time
import urllib.request

import shops_merge
import shops_taiwan

# id: 南、西、北、東（0.05 的倍數，邊上的格子才完整）。加地區就加一行。
AREAS = {
    "taiwan": (21.85, 119.95, 25.35, 122.10),
    "penghu": (23.15, 119.30, 23.85, 119.75),
    "kinmen": (24.35, 118.15, 24.60, 118.55),  # 框到一點廈門，靠國家欄位濾掉
    "matsu": (25.90, 119.85, 26.45, 120.55),
}
# 國外常去的城市（規則在 shops_abroad.py）。範圍可以重疊，重疊的格子算前面那個的。
ABROAD = {
    "JP": {
        "tokyo": (35.50, 139.50, 35.85, 139.95), "yokohama": (35.30, 139.50, 35.50, 139.75), "kamakura": (35.25, 139.45, 35.40, 139.60),
        "hakone": (35.15, 138.95, 35.30, 139.15), "atami-izu": (34.85, 138.85, 35.15, 139.15), "kawaguchiko": (35.35, 138.55, 35.55, 138.90),
        "kawagoe": (35.85, 139.45, 35.95, 139.55), "narita": (35.70, 140.25, 35.85, 140.45), "nikko": (36.70, 139.40, 36.85, 139.75),
        "karuizawa": (36.30, 138.50, 36.45, 138.70), "matsumoto": (36.15, 137.55, 36.30, 138.05), "azumino": (36.30, 137.80, 36.40, 137.95), "osaka": (34.55, 135.35, 34.90, 135.65),
        "kansai-airport": (34.35, 135.20, 34.50, 135.40), "kyoto": (34.90, 135.60, 35.15, 135.85), "uji": (34.85, 135.75, 34.95, 135.85),
        "nara": (34.60, 135.75, 34.75, 135.90), "kobe": (34.60, 135.05, 34.85, 135.35), "himeji": (34.80, 134.60, 34.90, 134.75),
        "shirahama": (33.60, 135.30, 33.75, 135.45), "nagoya": (35.05, 136.80, 35.25, 137.05), "takayama": (36.05, 136.85, 36.30, 137.35),
        "kanazawa": (36.50, 136.55, 36.65, 136.75), "toyama": (36.65, 137.15, 36.75, 137.30), "sapporo": (42.95, 141.20, 43.15, 141.50),
        "otaru": (43.15, 140.95, 43.25, 141.05), "yoichi": (43.15, 140.75, 43.25, 140.85), "chitose": (42.75, 141.60, 42.90, 141.75), "hakodate": (41.70, 140.65, 41.85, 140.80), "furano-biei": (43.30, 142.35, 43.65, 142.65),
        "asahikawa": (43.70, 142.20, 43.85, 142.50), "toya-noboribetsu": (42.40, 140.70, 42.65, 141.20), "sendai": (38.20, 140.60, 38.45, 141.10),
        "hiroshima": (34.25, 132.25, 34.45, 132.55), "okayama": (34.40, 133.70, 34.70, 134.00), "takamatsu": (34.25, 133.95, 34.55, 134.40),
        "matsuyama": (33.80, 132.70, 33.90, 132.85), "shimonada": (33.60, 132.50, 33.70, 132.65), "fukuoka": (33.45, 130.30, 33.70, 130.60), "beppu-yufuin": (33.20, 131.30, 33.45, 131.55),
        "kumamoto": (32.75, 130.65, 32.90, 130.80), "nagasaki": (32.70, 129.80, 32.80, 129.95), "kagoshima": (31.50, 130.50, 31.65, 130.75),
        "okinawa": (26.05, 127.60, 26.90, 128.35), "miyako": (24.70, 125.10, 24.95, 125.50), "ishigaki": (24.30, 124.05, 24.65, 124.35),
        "ise-shima": (34.20, 136.65, 34.55, 136.95), "shizuoka": (34.90, 138.30, 35.10, 138.60), "fujinomiya": (35.15, 138.55, 35.35, 138.75),
        "tottori": (35.45, 134.10, 35.65, 134.40), "kurayoshi": (35.40, 133.70, 35.55, 133.95), "yonago-sakaiminato": (35.30, 133.20, 35.60, 133.60),
        "niigata": (37.80, 138.95, 38.00, 139.15), "yuzawa": (36.75, 138.70, 37.00, 138.85), "aomori": (40.60, 140.65, 40.95, 140.90), "hirosaki": (40.55, 140.40, 40.70, 140.55), "akita": (39.65, 140.05, 39.80, 140.20), "kakunodate": (39.55, 140.50, 39.80, 140.75), "fukui": (35.95, 136.10, 36.30, 136.55), "tokushima": (34.00, 134.40, 34.30, 134.70), "kochi": (33.45, 133.45, 33.70, 133.80), "saga": (33.05, 129.85, 33.35, 130.40), "miyazaki": (31.60, 131.30, 32.00, 131.50), "takachiho": (32.65, 131.25, 32.80, 131.40), "amami": (28.25, 129.35, 28.55, 129.75),
        # 2026-12-31 加的：近郊景點、Outlet、北九州。
        "nagakute": (35.10, 137.05, 35.25, 137.20), "inuyama": (35.30, 136.85, 35.45, 137.05), "nagashima": (34.95, 136.60, 35.15, 136.90), "tokoname": (34.80, 136.75, 34.95, 136.90),
        "gotemba": (35.25, 138.85, 35.40, 139.00), "horyuji": (34.55, 135.65, 34.65, 135.80), "sasebo": (33.05, 129.65, 33.25, 129.85), "arima-sanda": (34.85, 135.15, 34.95, 135.30),
        "kitakyushu": (33.85, 130.80, 34.00, 131.05), "tama": (35.60, 139.35, 35.75, 139.50), "takao": (35.60, 139.20, 35.70, 139.35), "okunoshima": (34.25, 132.85, 34.35, 133.05),
        "akashi-awaji": (34.50, 134.90, 34.70, 135.05), "kisarazu": (35.30, 139.85, 35.50, 140.05),
        # 2026-12-31 再加的。
        "matsue": (35.35, 132.90, 35.55, 133.20), "izumo": (35.30, 132.60, 35.45, 132.80), "kotohira": (34.15, 133.75, 34.25, 133.90), "nyuto": (39.75, 140.75, 39.85, 140.85),
        "higashi-izu": (34.70, 138.90, 34.85, 139.15), "kokonoe-kurokawa": (33.00, 131.00, 33.25, 131.30), "aso": (32.85, 130.95, 33.00, 131.20), "gokayama": (36.35, 136.85, 36.50, 137.00),
        "kinosaki": (35.40, 134.75, 35.70, 134.95), "amanohashidate-ine": (35.50, 135.15, 35.80, 135.35), "hiraizumi": (38.90, 141.00, 39.05, 141.30), "yamagata-zao": (38.10, 140.25, 38.35, 140.50),
        "ginzan": (38.55, 140.50, 38.60, 140.55), "kusatsu": (36.60, 138.55, 36.65, 138.65), "nagano-jigokudani": (36.55, 138.15, 36.80, 138.50), "hakuba": (36.60, 137.75, 36.80, 137.95),
        "hitachinaka": (36.30, 140.40, 36.45, 140.65), "ashikaga": (36.25, 139.40, 36.40, 139.65), "nasu": (36.95, 139.95, 37.15, 140.10), "koyasan": (34.20, 135.55, 34.25, 135.65),
        "nachi-katsuura": (33.55, 135.85, 33.75, 136.05), "iriomote": (24.25, 123.65, 24.45, 124.05), "yakushima": (30.20, 130.35, 30.50, 130.70), "kushiro-akan": (42.95, 144.05, 43.65, 144.55),
        "abashiri-shiretoko": (43.95, 144.10, 44.20, 145.25),
    },
    "KR": {
        "seoul": (37.40, 126.75, 37.70, 127.20), "incheon": (37.35, 126.35, 37.55, 126.75), "suwon": (37.20, 126.95, 37.35, 127.10),
        "busan": (35.00, 128.90, 35.30, 129.30), "gyeongju": (35.65, 129.10, 36.05, 129.55), "daegu": (35.80, 128.50, 36.00, 128.75),
        "jeonju": (35.75, 127.05, 35.90, 127.20), "gangneung": (37.55, 128.60, 37.90, 129.10), "sokcho": (37.95, 128.35, 38.30, 128.80),
        "jeju": (33.10, 126.10, 33.60, 127.00),
        "yeosu": (34.45, 127.60, 34.85, 127.85), "suncheon": (34.80, 127.20, 35.05, 127.60), "pohang": (35.90, 129.25, 36.30, 129.60), "andong": (36.45, 128.50, 36.75, 128.95),
        "chuncheon-gapyeong": (37.70, 127.35, 38.00, 127.90), "tongyeong-geoje": (34.70, 128.35, 35.00, 128.75),   # 南怡島、小法國村；外島、風之丘
        # 2026-12-31 再加的。
        "ganghwa": (37.55, 126.25, 37.80, 126.55), "damyang-gwangju": (35.10, 126.75, 35.40, 127.05), "paju": (37.70, 126.65, 37.95, 126.85), "daejeon": (36.25, 127.30, 36.45, 127.50),
        "danyang": (36.95, 128.30, 37.05, 128.50),
    },
    "HK": {
        "hong-kong": (22.10, 113.80, 22.55, 114.45),
    },
    "MO": {
        "macau": (22.10, 113.50, 22.25, 113.65),
    },
    "TH": {
        "bangkok": (13.60, 100.35, 13.95, 100.75), "chiang-mai": (18.70, 98.85, 18.90, 99.10), "chiang-rai": (19.80, 99.70, 20.05, 99.95), "maeklong": (13.35, 99.90, 13.55, 100.05), "phuket": (7.75, 98.25, 8.20, 98.45),
        "pattaya": (12.70, 100.75, 13.05, 101.05), "krabi": (7.95, 98.65, 8.15, 98.95), "emerald-pool": (7.90, 99.15, 7.95, 99.30), "samui": (9.40, 99.90, 9.60, 100.10), "hua-hin": (12.40, 99.80, 12.90, 100.05), "koh-phangan": (9.65, 99.90, 9.85, 100.10), "koh-tao": (10.05, 99.75, 10.15, 99.90),
        "ayutthaya": (14.30, 100.50, 14.40, 100.65),
        "kanchanaburi": (13.90, 99.30, 14.15, 99.65), "khao-yai": (14.25, 101.25, 14.75, 101.60), "pai": (19.25, 98.35, 19.45, 98.50),
        "koh-phi-phi": (7.65, 98.70, 7.85, 98.85), "koh-lanta": (7.45, 99.00, 7.70, 99.15), "koh-chang": (11.95, 102.25, 12.20, 102.45), "koh-samet": (12.50, 101.40, 12.60, 101.50), "doi-inthanon": (18.45, 98.40, 18.65, 98.70),
        # 2026-12-31 再加的。
        "koh-lipe": (6.45, 99.25, 6.55, 99.35), "sukhothai": (16.95, 99.65, 17.05, 99.85), "erawan": (14.30, 99.05, 14.45, 99.20), "hat-yai": (6.95, 100.40, 7.05, 100.55),
    },
    "VN": {
        "hanoi": (20.95, 105.70, 21.15, 105.95), "ho-chi-minh": (10.65, 106.60, 10.90, 106.80), "da-nang": (15.85, 107.95, 16.25, 108.40),
        "nha-trang": (12.15, 109.10, 12.35, 109.30), "phu-quoc": (9.95, 103.80, 10.45, 104.10), "da-lat": (11.80, 108.30, 12.05, 108.50),
        "ha-long": (20.80, 106.90, 21.05, 107.25), "sa-pa": (22.25, 103.75, 22.40, 103.90), "ninh-binh": (20.15, 105.80, 20.40, 106.05), "mui-ne": (10.85, 108.05, 11.10, 108.45),
        "hue": (16.35, 107.45, 16.60, 107.70), "cu-chi": (11.00, 106.40, 11.15, 106.55), "my-tho": (10.25, 106.25, 10.45, 106.45),
    },
    "SG": {
        "singapore": (1.15, 103.60, 1.50, 104.05),
    },
    "MY": {
        "kuala-lumpur": (3.00, 101.55, 3.25, 101.80), "putrajaya": (2.90, 101.65, 3.00, 101.75), "genting": (3.35, 101.75, 3.45, 101.85), "penang": (5.25, 100.15, 5.50, 100.40), "malacca": (2.15, 102.20, 2.25, 102.30),
        "kota-kinabalu": (5.90, 116.00, 6.10, 116.20), "langkawi": (6.20, 99.60, 6.50, 99.95),
        "johor-bahru": (1.40, 103.55, 1.70, 103.90), "ipoh": (4.45, 101.00, 4.70, 101.20), "cameron-highlands": (4.40, 101.30, 4.60, 101.45),
        # 2026-12-31 再加的。
        "semporna": (4.20, 118.55, 4.55, 118.75),
    },
    "PH": {
        "manila": (14.50, 120.90, 14.75, 121.10), "cebu": (10.20, 123.80, 10.45, 124.05), "boracay": (11.90, 121.90, 12.00, 122.00),
        "bohol": (9.50, 123.65, 9.85, 124.25),
        "el-nido": (11.05, 119.25, 11.35, 119.50), "puerto-princesa": (9.65, 118.65, 9.90, 118.85), "moalboal": (9.75, 123.30, 10.00, 123.45), "oslob": (9.40, 123.30, 9.60, 123.50),
        # 2026-12-31 再加的。
        "siargao": (9.70, 126.00, 9.95, 126.20), "coron": (11.95, 120.15, 12.05, 120.25), "baguio": (16.35, 120.55, 16.50, 120.65),
    },
    "ID": {
        "bali": (-8.90, 114.45, -8.00, 115.75),
        "yogyakarta": (-7.95, 110.15, -7.55, 110.55),
        # 2026-12-31 再加的。
        "gili-lombok": (-8.55, 116.00, -8.30, 116.15), "labuan-bajo": (-8.80, 119.35, -8.40, 119.95),
    },
    "GU": {
        "guam": (13.20, 144.60, 13.70, 145.00),
    },
    "PW": {
        "palau": (6.85, 134.10, 7.80, 134.70),
    },
    "KH": {
        "siem-reap": (13.10, 103.65, 13.85, 104.60),   # 吳哥窟，含崩密列、貢開
        "phnom-penh": (11.45, 104.80, 11.65, 105.00),
    },
    # 歐洲的範圍很密，一日遊的地方另外框小塊。
    "FR": {
        "paris": (48.80, 2.20, 48.95, 2.45), "versailles": (48.75, 2.10, 48.85, 2.15), "disneyland-paris": (48.85, 2.75, 48.90, 2.80),
        "nice-monaco": (43.65, 7.15, 43.80, 7.50), "lyon": (45.70, 4.75, 45.80, 4.95), "strasbourg": (48.50, 7.65, 48.65, 7.85), "colmar": (48.00, 7.25, 48.25, 7.40), "mont-saint-michel": (48.55, -1.55, 48.70, -1.40), "cannes": (43.50, 6.90, 43.65, 7.15), "menton": (43.70, 7.50, 43.85, 7.55),
        # 2026-12-31 再加的。
        "chamonix": (45.80, 6.80, 46.00, 7.00), "avignon": (43.90, 4.75, 44.00, 4.90), "annecy": (45.85, 6.05, 45.95, 6.20),
    },
    "GB": {
        "london": (51.40, -0.35, 51.60, 0.05), "windsor": (51.45, -0.65, 51.50, -0.55), "harry-potter-studio": (51.65, -0.45, 51.70, -0.40),
        "edinburgh": (55.85, -3.40, 56.00, -3.05), "manchester": (53.40, -2.35, 53.55, -2.15), "liverpool": (53.35, -3.05, 53.45, -2.85), "oxford": (51.70, -1.40, 51.90, -1.10), "cambridge": (52.15, 0.05, 52.25, 0.20), "bath": (51.35, -2.45, 51.45, -2.30),
        "stonehenge": (51.05, -1.90, 51.20, -1.75), "cotswolds": (51.70, -2.00, 52.10, -1.60), "york": (53.90, -1.20, 54.00, -1.00),
    },
    "IT": {
        "rome": (41.80, 12.40, 42.00, 12.60), "venice": (45.40, 12.20, 45.55, 12.45), "florence": (43.70, 11.15, 43.85, 11.35), "the-mall-firenze": (43.70, 11.45, 43.75, 11.50),
        "milan": (45.40, 9.05, 45.55, 9.30), "serravalle-outlet": (44.70, 8.80, 44.75, 8.90), "pisa": (43.65, 10.35, 43.75, 10.45), "cinque-terre": (44.05, 9.60, 44.20, 9.85),
        "naples": (40.70, 14.10, 40.95, 14.55), "amalfi": (40.50, 14.15, 40.70, 14.70),
        # 2026-12-31 再加的。
        "verona": (45.40, 10.90, 45.50, 11.05), "como": (45.75, 9.05, 46.05, 9.30), "siena": (43.25, 11.25, 43.35, 11.40), "bologna": (44.45, 11.25, 44.55, 11.40),
    },
    "ES": {
        "barcelona": (41.30, 2.05, 41.50, 2.25), "montserrat": (41.55, 1.80, 41.65, 1.90), "la-roca-village": (41.60, 2.30, 41.65, 2.40),
        "madrid": (40.35, -3.80, 40.55, -3.55), "toledo": (39.80, -4.05, 39.90, -3.95), "seville": (37.30, -6.05, 37.45, -5.90), "granada": (37.10, -3.65, 37.25, -3.55),
        # 2026-12-31 再加的。
        "valencia": (39.40, -0.45, 39.50, -0.30), "cordoba": (37.85, -4.85, 37.95, -4.70), "ronda": (36.70, -5.20, 36.80, -5.10), "san-sebastian": (43.25, -2.05, 43.35, -1.90),
    },
    "NL": {
        "amsterdam": (52.30, 4.75, 52.45, 5.05), "zaanse-schans": (52.45, 4.75, 52.50, 4.85), "keukenhof": (52.25, 4.50, 52.30, 4.60),
        "giethoorn": (52.65, 6.00, 52.80, 6.20),
    },
    "CZ": {
        "prague": (50.00, 14.30, 50.15, 14.60),
        "cesky-krumlov": (48.75, 14.25, 48.85, 14.40), "karlovy-vary": (50.15, 12.70, 50.30, 12.95),
    },
    "AT": {
        "vienna": (48.10, 16.25, 48.30, 16.50), "parndorf": (47.95, 16.80, 48.00, 16.90),
        "salzburg": (47.70, 12.95, 47.90, 13.15), "hallstatt": (47.50, 13.55, 47.65, 13.75), "innsbruck": (47.20, 11.30, 47.35, 11.65),
    },
    # 規則在 shops_west.py
    "CH": {
        "zurich": (47.30, 8.40, 47.50, 8.65), "rhine-falls": (47.65, 8.55, 47.70, 8.70), "lucerne": (46.95, 8.15, 47.10, 8.50), "titlis": (46.75, 8.35, 46.85, 8.45),
        "interlaken-jungfrau": (46.45, 7.65, 46.80, 8.10), "zermatt": (45.90, 7.65, 46.05, 7.80),
        "geneva": (46.15, 6.05, 46.30, 6.25), "bern": (46.90, 7.35, 47.00, 7.50),
        "montreux": (46.35, 6.80, 46.50, 7.00),
    },
    "DE": {
        "munich": (48.05, 11.40, 48.30, 11.75), "munich-airport": (48.30, 11.70, 48.40, 11.85), "neuschwanstein": (47.50, 10.65, 47.65, 10.85),
        "berlin": (52.40, 13.20, 52.60, 13.55), "potsdam": (52.35, 13.00, 52.45, 13.15), "frankfurt": (50.00, 8.55, 50.20, 8.80), "hamburg": (53.50, 9.85, 53.65, 10.10), "cologne": (50.75, 6.85, 51.00, 7.10), "heidelberg": (49.35, 8.60, 49.45, 8.75), "rothenburg": (49.35, 10.15, 49.40, 10.25),
        # 2026-12-31 再加的。
        "berchtesgaden": (47.50, 12.80, 47.70, 13.05),
    },
    "TR": {
        "istanbul": (40.85, 28.80, 41.15, 29.15), "istanbul-airport": (41.25, 28.70, 41.30, 28.80), "cappadocia": (38.35, 34.70, 38.75, 34.95),
        "pamukkale": (37.75, 29.00, 38.00, 29.20), "ephesus": (37.80, 27.20, 38.00, 27.45),
    },
    "AU": {
        "sydney": (-34.00, 151.05, -33.70, 151.35), "blue-mountains": (-33.75, 150.25, -33.65, 150.40), "melbourne": (-37.95, 144.85, -37.70, 145.10), "twelve-apostles": (-38.70, 143.05, -38.60, 143.15),
        "phillip-island": (-38.55, 145.10, -38.40, 145.40), "brisbane": (-27.60, 152.90, -27.35, 153.15), "gold-coast": (-28.20, 153.25, -27.85, 153.55), "cairns": (-17.00, 145.55, -16.65, 146.05),
        "dandenong": (-38.00, 145.30, -37.80, 145.50), "great-ocean-road": (-38.90, 143.45, -38.30, 144.40), "mornington": (-38.50, 144.65, -38.20, 145.10),
        "perth": (-32.10, 115.70, -31.80, 115.95), "adelaide": (-35.05, 138.45, -34.85, 138.85), "hobart": (-42.95, 147.20, -42.65, 147.50),
    },
    "NZ": {
        "auckland": (-37.05, 174.60, -36.75, 175.15), "hobbiton": (-37.90, 175.60, -37.80, 175.80), "rotorua": (-38.40, 176.10, -38.05, 176.45), "queenstown": (-45.15, 168.50, -44.90, 168.90), "glenorchy": (-44.95, 168.30, -44.75, 168.50),
        "christchurch": (-43.65, 172.45, -43.40, 172.80), "akaroa": (-43.85, 172.90, -43.75, 173.00),
        "wellington": (-41.35, 174.70, -41.25, 174.85), "wanaka": (-44.75, 169.00, -44.65, 169.25), "tekapo-mount-cook": (-44.30, 170.05, -43.65, 170.60),
    },
    "CA": {
        "vancouver": (49.10, -123.30, 49.40, -122.90), "toronto": (43.55, -79.65, 43.85, -79.15), "niagara": (43.00, -79.20, 43.30, -79.00), "banff": (51.10, -115.70, 51.25, -115.45), "lake-louise": (51.30, -116.30, 51.45, -116.10), "johnston-canyon": (51.20, -115.90, 51.30, -115.75),
        "montreal": (45.40, -73.70, 45.60, -73.50), "quebec-city": (46.75, -71.35, 46.90, -71.10), "victoria-bc": (48.40, -123.50, 48.60, -123.30),
        "whistler": (50.05, -123.05, 50.20, -122.85), "white-rock": (49.00, -122.90, 49.10, -122.70),
    },
    "US": {
        "new-york": (40.55, -74.05, 40.90, -73.75), "woodbury": (41.30, -74.15, 41.35, -74.10), "los-angeles": (33.90, -118.55, 34.20, -118.05), "anaheim": (33.75, -118.00, 33.90, -117.85),
        "san-francisco": (37.60, -122.55, 37.85, -122.35), "silicon-valley": (37.25, -122.20, 37.45, -121.85), "las-vegas": (36.00, -115.35, 36.30, -115.05), "hoover-dam": (36.00, -114.80, 36.05, -114.70), "grand-canyon": (36.00, -112.20, 36.10, -111.95),
        "page": (36.80, -111.60, 37.00, -111.30), "santa-clarita": (34.35, -118.65, 34.45, -118.50),
        "oahu": (21.25, -158.30, 21.75, -157.65), "seattle": (47.50, -122.45, 47.70, -122.25),
        "malibu": (34.00, -118.95, 34.10, -118.55), "long-beach": (33.70, -118.30, 33.85, -118.10), "marin": (37.85, -122.65, 37.95, -122.40),
        "boston": (42.25, -71.20, 42.45, -70.95), "washington-dc": (38.80, -77.15, 39.00, -76.95), "chicago": (41.75, -87.75, 42.00, -87.55), "philadelphia": (39.85, -75.25, 40.05, -75.10), "san-diego": (32.50, -117.30, 32.95, -117.00), "orlando": (28.30, -81.65, 28.65, -81.30), "maui": (20.55, -156.75, 21.05, -155.95),
        # 2026-12-31 再加的。
        "yosemite": (37.45, -119.75, 37.80, -119.50), "zion": (37.15, -113.05, 37.30, -112.90), "miami": (25.70, -80.30, 25.90, -80.10), "new-orleans": (29.90, -90.15, 30.00, -90.00),
    },
    # 2026-12-29 加的國家：規則在 shops_more.py（歐洲、阿聯）和 shops_asia.py（寮國、馬爾地夫）
    "PT": {
        "lisbon": (38.65, -9.55, 38.85, -9.05), "porto": (41.10, -8.75, 41.20, -8.55),
    },
    "GR": {
        "athens": (37.85, 23.60, 38.05, 23.85), "santorini": (36.30, 25.30, 36.50, 25.50),
        # 2026-12-31 再加的。
        "mykonos": (37.35, 25.25, 37.50, 25.45), "meteora": (39.65, 21.60, 39.75, 21.70),
    },
    "HU": {
        "budapest": (47.40, 18.95, 47.60, 19.20),
    },
    "BE": {
        "brussels": (50.75, 4.25, 50.95, 4.50), "bruges": (51.15, 3.15, 51.25, 3.30),
    },
    "HR": {
        "dubrovnik": (42.60, 18.00, 42.70, 18.20), "zagreb": (45.75, 15.85, 45.85, 16.10), "split": (43.45, 16.35, 43.55, 16.55), "plitvice": (44.80, 15.55, 44.95, 15.70),
    },
    "SI": {
        "ljubljana": (46.00, 14.45, 46.10, 14.60), "bled": (46.30, 14.00, 46.40, 14.15),
    },
    "PL": {
        "krakow": (49.95, 19.85, 50.15, 20.10), "auschwitz": (50.00, 19.15, 50.05, 19.25),
    },
    "DK": {
        "copenhagen": (55.60, 12.45, 55.75, 12.70),
    },
    "SE": {
        "stockholm": (59.25, 17.90, 59.40, 18.20),
    },
    "NO": {
        "oslo": (59.85, 10.60, 60.00, 10.90), "bergen": (60.30, 5.20, 60.45, 5.45), "tromso": (69.60, 18.80, 69.70, 19.10),
    },
    "FI": {
        "helsinki": (60.10, 24.80, 60.25, 25.10), "rovaniemi": (66.45, 25.60, 66.60, 25.90),
    },
    "IS": {
        "reykjavik": (64.05, -22.10, 64.20, -21.70), "blue-lagoon": (63.85, -22.50, 63.90, -22.40), "golden-circle": (64.10, -21.25, 64.35, -20.05),
    },
    "AE": {
        "dubai": (24.95, 54.95, 25.35, 55.45), "abu-dhabi": (24.30, 54.25, 24.60, 54.70),
    },
    "MV": {
        "maldives": (3.75, 73.30, 4.50, 73.70),
    },
    "LA": {
        "vientiane": (17.90, 102.55, 18.05, 102.80), "luang-prabang": (19.70, 101.95, 20.10, 102.25),
    },
}
COUNTRY = "TW"
# 分類規則改了就加 1：版本號不一樣，手機才會重新下載同一個月的資料。
REVISION = 62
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
    "宜蘭縣": "260宜蘭市 261頭城鎮 262礁溪鄉 263壯圍鄉 264員山鄉 265羅東鎮 266三星鄉 267大同鄉 268五結鄉 269冬山鄉 270蘇澳鎮 272南澳鄉",
    "連江縣": "209南竿鄉 210北竿鄉 211莒光鄉 212東引鄉",
    "新竹市": "300",
    "新竹縣": "302竹北市 303湖口鄉 304新豐鄉 305新埔鎮 306關西鎮 307芎林鄉 308寶山鄉 310竹東鎮 311五峰鄉 312橫山鄉 313尖石鄉 314北埔鄉 315峨眉鄉",
    "苗栗縣": "350竹南鎮 351頭份市 352三灣鄉 353南庄鄉 354獅潭鄉 356後龍鎮 357通霄鎮 358苑裡鎮 360苗栗市 361造橋鄉 362頭屋鄉 363公館鄉 "
            "364大湖鄉 365泰安鄉 366銅鑼鄉 367三義鄉 368西湖鄉 369卓蘭鎮",
    "台中市": "400中區 401東區 402南區 403西區 404北區 406北屯區 407西屯區 408南屯區 411太平區 412大里區 413霧峰區 414烏日區 420豐原區 "
            "421后里區 422石岡區 423東勢區 424和平區 426新社區 427潭子區 428大雅區 429神岡區 432大肚區 433沙鹿區 434龍井區 435梧棲區 "
            "436清水區 437大甲區 438外埔區 439大安區",
    "彰化縣": "500彰化市 502芬園鄉 503花壇鄉 504秀水鄉 505鹿港鎮 506福興鄉 507線西鄉 508和美鎮 509伸港鄉 510員林市 511社頭鄉 512永靖鄉 "
            "513埔心鄉 514溪湖鎮 515大村鄉 516埔鹽鄉 520田中鎮 521北斗鎮 522田尾鄉 523埤頭鄉 524溪州鄉 525竹塘鄉 526二林鎮 527大城鄉 "
            "528芳苑鄉 530二水鄉",
    "南投縣": "540南投市 541中寮鄉 542草屯鎮 544國姓鄉 545埔里鎮 546仁愛鄉 551名間鄉 552集集鎮 553水里鄉 555魚池鄉 556信義鄉 557竹山鎮 558鹿谷鄉",
    "嘉義市": "600",
    "嘉義縣": "602番路鄉 603梅山鄉 604竹崎鄉 605阿里山鄉 606中埔鄉 607大埔鄉 608水上鄉 611鹿草鄉 612太保市 613朴子市 614東石鄉 615六腳鄉 "
            "616新港鄉 621民雄鄉 622大林鎮 623溪口鄉 624義竹鄉 625布袋鎮",
    "雲林縣": "630斗南鎮 631大埤鄉 632虎尾鎮 633土庫鎮 634褒忠鄉 635東勢鄉 636臺西鄉 637崙背鄉 638麥寮鄉 640斗六市 643林內鄉 646古坑鄉 "
            "647莿桐鄉 648西螺鎮 649二崙鄉 651北港鎮 652水林鄉 653口湖鄉 654四湖鄉 655元長鄉",
    "台南市": "700中西區 701東區 702南區 704北區 708安平區 709安南區 710永康區 711歸仁區 712新化區 713左鎮區 714玉井區 715楠西區 716南化區 "
            "717仁德區 718關廟區 719龍崎區 720官田區 721麻豆區 722佳里區 723西港區 724七股區 725將軍區 726學甲區 727北門區 730新營區 "
            "731後壁區 732白河區 733東山區 734六甲區 735下營區 736柳營區 737鹽水區 741善化區 742大內區 743山上區 744新市區 745安定區",
    "高雄市": "800新興區 801前金區 802苓雅區 803鹽埕區 804鼓山區 805旗津區 806前鎮區 807三民區 811楠梓區 812小港區 813左營區 814仁武區 "
            "815大社區 820岡山區 821路竹區 822阿蓮區 823田寮區 824燕巢區 825橋頭區 826梓官區 827彌陀區 828永安區 829湖內區 830鳳山區 "
            "831大寮區 832林園區 833鳥松區 840大樹區 842旗山區 843美濃區 844六龜區 845內門區 846杉林區 847甲仙區 848桃源區 849那瑪夏區 "
            "851茂林區 852茄萣區",
    "澎湖縣": "880馬公市 881西嶼鄉 882望安鄉 883七美鄉 884白沙鄉 885湖西鄉",
    "金門縣": "890金沙鎮 891金湖鎮 892金寧鄉 893金城鎮 894烈嶼鄉 896烏坵鄉",
    "屏東縣": "900屏東市 901三地門鄉 902霧台鄉 903瑪家鄉 904九如鄉 905里港鄉 906高樹鄉 907鹽埔鄉 908長治鄉 909麟洛鄉 911竹田鄉 912內埔鄉 "
            "913萬丹鄉 920潮州鎮 921泰武鄉 922來義鄉 923萬巒鄉 924崁頂鄉 925新埤鄉 926南州鄉 927林邊鄉 928東港鎮 929琉球鄉 931佳冬鄉 "
            "932新園鄉 940枋寮鄉 941枋山鄉 942春日鄉 943獅子鄉 944車城鄉 945牡丹鄉 946恆春鎮 947滿州鄉",
    "台東縣": "950台東市 951綠島鄉 952蘭嶼鄉 953延平鄉 954卑南鄉 955鹿野鄉 956關山鎮 957海端鄉 958池上鄉 959東河鄉 961成功鎮 962長濱鄉 "
            "963太麻里鄉 964金峰鄉 965大武鄉 966達仁鄉",
    "花蓮縣": "970花蓮市 971新城鄉 972秀林鄉 973吉安鄉 974壽豐鄉 975鳳林鎮 976光復鄉 977豐濱鄉 978瑞穗鄉 979萬榮鄉 981玉里鎮 982卓溪鄉 983富里鄉",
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

# 餐飲以外的：來源的類別很亂（寵物店標成水族館、眼鏡行標成電玩場），類別對、名字也像才收。
# （種類, 類別, 名字要有的字）；照順序，第一個符合的。
OTHERS = [
    ("market", {"market", "second_hand_store", "shopping", "tourist_attraction"},
     "夜市$|夜市[（(]|市集|市場$|市場[（(]|黃昏市場|早市|跳蚤|Night Market|商圈$"),
    # 只收整棟的；「〇〇服飾 SOGO 店」這種專櫃、生活百貨行不收。
    ("mall", {"department_store", "shopping_mall"},
     "^(?!.*(佛具|服飾|寢具|嬰|大創|小北|生活百貨|零食|網|專櫃|百貨行|文具|精品|鞋|包包|燈|貨車|果|材料|特賣)).*"
     "(百貨$|百貨公司|百貨[ -]|購物中心|購物廣場|Outlet|商場$|地下街$|^新光三越|^遠東|SOGO$|^微風|^誠品生活|夢時代|^環球|統一時代|Mall)"),
    ("gift", {"shopping"},
     "伴手禮|名產|特產|土產|鳳梨酥|太陽餅|糕餅|餅舖|餅鋪|餅店|餅行|喜餅|牛軋糖|肉乾|肉鬆|蜜餞|茶行|茶莊|茶葉|茶業|農會|觀光工廠|花生糖|麻花捲|牛舌餅|方塊酥|烏魚子|文創|紀念品|伴禮"),
    ("temple", {"religious_organization", "place_of_worship", "historic_site"},
     "[宮廟寺祠殿堂壇庵岩府]$|[宮廟寺祠殿庵]([（(【\\-_ ]|$)|教堂|教會|Temple|Church|Cathedral"),
    ("sight", {"museum", "art_museum", "history_museum", "historic_site", "monument", "garden", "waterfall", "nature_reserve",
               "beach", "hiking_trail", "lake", "park", "amusement_attraction", "animal_attraction", "hot_springs", "marina",
               "mountain", "cultural_center", "art_gallery", "geographic_entities", "sports_and_recreation", "cultural_and_historic",
               "arts_and_entertainment", "tourist_attraction"},
     "博物館|博物院|美術館|文物館|紀念館|紀念堂|故事館|展示館|文化館|藝術館|科學館|天文館|故居|古厝|大厝|老街|古道|步道|瀑布|公園|園區|農場|牧場|森林|樂園|"
     "動物園|水族館|海洋館|海生館|植物園|花園|溫泉|冷泉|漁港|燈塔|海灘|沙灘|海岸|海水浴場|濕地|[湖潭溪]$|水庫|吊橋|大橋$|古蹟|遺址|砲台|砲臺|城門|"
     "古城|觀景|展望|眷村|彩繪|秘境|祕境|酒廠|觀光工廠|大佛|風景區|遊樂|遊憩|國家公園|自然中心|[山岳峰岩洞島]$|部落$|花海|綠道|自行車道|車站$|文化中心|藝文中心"),
    ("hotel", {"lodging"},
     "飯店|旅館|旅店|旅社|酒店|民宿|客棧|行館|會館|旅宿|文旅|青旅|背包|露營|營地|營區|莊園|渡假|度假|山莊|小屋|包棟|villa|hotel|hostel|\\binn\\b|b&b|homestay|resort|house|motel"),
]
OTHERS = [(kind, paths, re.compile(words, re.I)) for kind, paths, words in OTHERS]
NOT_PLACES = re.compile(
    "有限公司|股份|協會|管理委員會|社區|活動中心|停車|公廁|洗手間|籃球|羽球|網球|棒球|球場|健身|瑜[伽珈]|舞蹈|托嬰|幼兒|補習|教室|診所|醫|藥|"
    "寵物|五金|機車|汽車(?!旅館)|輪胎|當[舖鋪]|彩券|眼鏡|手機|通訊|電腦|家具|傢俱|窗簾|建材|工程|水電|搬家|禮儀|殯葬|靈骨|墓園|納骨|法律|代書|"
    "房屋|不動產|建案|工地|宿舍|大樓$|大廈|派出所|消防|分局|加油站|充電站|YouBike|公車|補給|器材|設備|批發|回收|鍍膜|美容|髮|美甲|按摩|"
    "志工|讀書會|共修|道場$|補天|算命|命理|塔羅|廟口|前$|旁$|附近|停業|歇業")
OTHER_CONFIDENCE = {"temple": 0.8}


def is_camp_business(name):
    """露營車出租、露營用品店，不是可以住的營地（跟 App 的 CampFinder.isCampBusiness 一樣）。"""
    if not re.search("露營|車宿|camp", name, re.I):
        return False
    if re.search("到府|租車|租賃|露營車出租|露營車租|用品店|用品專賣", name):
        return True
    return bool(re.search("出租|租借|用品|裝備|改裝|專賣|選物|rental|camping gear", name, re.I)
                and not re.search("露營區|露營場|營地|campground|campsite", name, re.I))


def other_kind(name, path, confidence):
    """景點、廟、市場、伴手禮、百貨、住宿；都不是就 None。"""
    if path[:1] == ["food_and_drink"] or len(name) > 34 or NOT_PLACES.search(name) or is_camp_business(name):
        return None
    for kind, paths, words in OTHERS:
        if paths & set(path) and words.search(name):
            return kind if confidence >= OTHER_CONFIDENCE.get(kind, 0.65) else None
    # 旅館類標得比較準，名字看不出來的高分也收（「華源美麗灣」）。
    if {"hotel", "bed_and_breakfast", "hostel", "resort"} & set(path) and path[0] == "lodging" and confidence >= 0.9:
        return "hotel"
    return None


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


def short_name(raw):
    """店名後面塞了一長串介紹、超過長度的，只留最前面的店名（「廖榕小吃店-花蓮北埔美食|午晚餐推薦|…」）。"""
    raw = re.sub(r"\s+", " ", raw or "").strip()
    if len(raw) <= 60:
        return ""
    first = next((p for p in re.split(r"\s*[|｜/／•–—:：()（）【】\[\]《》「」，,。!！~～✨]+\s*|\s*-\s*", raw) if p.strip()), "").strip()
    return clean_name(first) if 3 <= len(first) <= 30 else ""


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
    text = text.replace("臺", "台")
    if len(area) > 3 and text.startswith(area[3:]):  # 「湖西鄉潭邊村…」「屏東市民生路…」前面補縣市就好
        return area[:3] + text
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
    # 苗栗、南投、台東、金門、馬祖的區碼比較長。
    code = next((c for c in ("836", "37", "49", "89", "82") if local.startswith(c)), local[0])
    rest = local[len(code):]
    split = {5: 0, 6: 3}.get(len(rest), len(rest) - 4)
    return "-".join(["0" + code] + ([rest[:split]] if split else []) + [rest[split:]])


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
                        filesystem=fs.S3FileSystem(anonymous=True, region="us-west-2", request_timeout=120, connect_timeout=30))
    south, west, north, east = box
    x, y = pc.field("bbox", "xmin"), pc.field("bbox", "ymin")
    columns = ["names", "bbox", "taxonomy", "confidence", "addresses", "phones", "operating_status", "brand"]
    return source.to_table(columns=columns, filter=(x >= west) & (x < east) & (y >= south) & (y < north)).to_pylist()


# 分店名前面會補品牌的（來源的品牌欄很亂，只認這些）。
BRANDS = {"starbucks": "星巴克", "星巴克": "星巴克", "louisa coffee": "路易莎咖啡", "路易莎咖啡": "路易莎咖啡", "mcdonald's": "麥當勞", "麥當勞": "麥當勞",
          "kfc": "肯德基", "肯德基": "肯德基", "mos burger": "摩斯漢堡", "摩斯漢堡": "摩斯漢堡", "pizza hut": "必勝客", "必勝客": "必勝客",
          "domino's": "達美樂", "domino's pizza": "達美樂", "達美樂": "達美樂", "爭鮮": "爭鮮"}


def with_brand(name, brand):
    """只寫分店名的（「大直門市」）前面補品牌；店名已經有品牌的字就不補。"""
    brand = BRANDS.get((((brand or {}).get("names") or {}).get("primary") or "").strip().lower())
    if not brand or not re.fullmatch(r"[一-龥\d]{2,8}(門市|店)", name) or brand[:2] in name:
        return name
    return f"{brand} {name}"


def shops(rows):
    """整理好的店，信心高的在前；同名 80 公尺內只留一個（名字不同的同一家店由 shops_merge.py 合）。"""
    result, seen = [], collections.defaultdict(list)
    for row in sorted(rows, key=lambda r: -(r["confidence"] or 0)):
        path = (row["taxonomy"] or {}).get("hierarchy") or []
        if (row["confidence"] or 0) < MIN_CONFIDENCE:
            continue
        if "closed" in (row["operating_status"] or ""):
            continue
        if ((row["addresses"] or [{}])[0] or {}).get("country") not in (None, COUNTRY):
            continue
        name = clean_name((row["names"] or {}).get("primary")) or (short_name((row["names"] or {}).get("primary")) if path[:1] == ["food_and_drink"] else "")
        if not name:
            continue
        name = with_brand(name, row.get("brand"))
        kind = other_kind(name, path, row["confidence"]) or (kind_of(path, name) if is_food(name, path) else None)
        store = [] if kind else shops_taiwan.store(name, path, row["confidence"])
        kind = kind or (store and "gift")
        if not kind:
            continue
        cuisine = next((CUISINES[p] for p in reversed(path) if p in CUISINES), "") if path[:1] == ["food_and_drink"] else ""
        shop = [name, round(row["bbox"]["ymin"], 5), round(row["bbox"]["xmin"], 5), kind,
                clean_phone(row["phones"]), clean_address((row["addresses"] or [{}])[0] or {}), cuisine]
        words = shops_taiwan.trim(name, store) if store else shops_taiwan.keywords(name, path, kind)
        if words:
            shop.append(" ".join(words))
        key = re.sub(r"\W", "", name).lower()
        if any(meters(shop, other) < 80 for other in seen[key]):
            continue
        seen[key].append(shop)
        result.append((shop, store[0] if store else None))
    return shops_taiwan.limit(result, cell_of)


COUNTY = re.compile(r"\s*\d{0,6}\s*(?:台灣(?:省)?)?\s*(" + "|".join(sorted({v[:3] for v in DISTRICTS.values()})) + ")")


def drop_misplaced(found):
    """拿掉地址的縣市跟座標對不上的（「宜蘭羅東夜市」標在台北市中正區）。

    來源有些座標或地址是錯的，分不出哪個對，乾脆不收。看附近（約 2 公里，店少就放寬到 5、9 公里）的店都在哪個縣市：
    自己的縣市不到 2% 就是對不上。縣市交界兩邊的店都有，不會被拿掉；地址看不出縣市、附近店太少的照收。
    """
    def county(shop):
        match = COUNTY.match(shop[5].replace("臺", "台"))
        return match and match.group(1)

    grid = collections.defaultdict(collections.Counter)
    for shop in found:
        if county(shop):
            grid[int(shop[1] * 50), int(shop[2] * 50)][county(shop)] += 1
    around = {}

    def nearby(row, column):
        if (row, column) not in around:
            for size in (1, 2, 4):
                total = collections.Counter()
                for y in range(row - size, row + size + 1):
                    for x in range(column - size, column + size + 1):
                        total.update(grid.get((y, x), {}))
                if sum(total.values()) >= 30:
                    break
            around[row, column] = total
        return around[row, column]

    def misplaced(shop):
        own = county(shop)
        if not own:
            return False
        total = nearby(int(shop[1] * 50), int(shop[2] * 50))
        return sum(total.values()) >= 10 and total[own] < sum(total.values()) * 0.02

    return [shop for shop in found if not misplaced(shop)]


def abroad(release):
    """國家代號 → 店。"""
    from shops_abroad import shops as foreign
    result = {}
    pool = concurrent.futures.ThreadPoolExecutor(4)   # 下載慢，四個城市一起；用完就放掉，不要整個國家都留在記憶體
    jobs = {(country, name): None for country, cities in ABROAD.items() for name in cities}
    waiting = list(jobs)

    def read(key):
        for wait in (20, 60, 0):
            try:
                return read_area(release, ABROAD[key[0]][key[1]])
            except OSError:
                if not wait:
                    raise
                time.sleep(wait)
    for country, cities in ABROAD.items():
        result[country], taken = [], set()   # 一個國家一份：新山市中心跟新加坡同一格，不能因為格子裡有新加坡的店就不收
        for name, box in cities.items():
            for key in waiting[:4]:
                jobs[key] = jobs[key] or pool.submit(read, key)
            rows = jobs.pop(waiting.pop(0)).result()
            found = [s for s in foreign(rows, country, CUISINES, box) if cell_of(s) not in taken]
            # 剛好在交界線上的店（四捨五入後 36.30）算到隔壁那一格，不能因為它就把隔壁地區整格占走。
            taken |= {cell_of(s) for s in found if inside(s, box)}
            print(name, len(found), flush=True)
            result[country] += found
    return result


def cell_of(shop):
    return f"{math.floor(shop[1] * 20 + 1e-6)}_{math.floor(shop[2] * 20 + 1e-6)}"


def inside(shop, box):
    return box[0] <= shop[1] < box[2] and box[1] <= shop[2] < box[3]


def main(folder):
    release = latest_release()
    found = []
    for name, box in AREAS.items():
        rows = shops(read_area(release, box))
        print(name, len(rows), flush=True)
        found += rows
    kept = drop_misplaced(found)
    print("地址和座標對不上，不收", len(found) - len(kept), "筆")
    countries = {}
    for country, rows in {"TW": kept, **abroad(release)}.items():
        countries[country], same = shops_merge.merge(rows, country)
        print(country, "同一家合併", same, "筆，歇業或不是店", len(rows) - same - len(countries[country]), "筆")
    write(folder, release, countries)


def write(folder, release, countries):
    folder = pathlib.Path(folder)
    version = f"{release}-{REVISION}"
    index = folder / "index.json"
    old = json.loads(index.read_text()) if index.exists() else {}
    olds = old.get("countries") or {"TW": old.get("count", 0)}
    counts = {country: len(found) for country, found in countries.items()}
    for country, count in olds.items():
        if counts.get(country, 0) < count * 0.6 or not counts.get(country):
            sys.exit(f"{country} 只有 {counts.get(country, 0)} 筆，比舊的 {count} 筆少太多，不換")
    cells = collections.defaultdict(list)
    for found in countries.values():
        for shop in found:
            cells[cell_of(shop)].append(shop)
    folder.mkdir(parents=True, exist_ok=True)
    for path in folder.glob("*_*.json"):
        path.unlink()
    for cell, items in cells.items():
        lines = ",\n".join(json.dumps(s, ensure_ascii=False, separators=(",", ":")) for s in sorted(items, key=lambda s: (s[1], s[2], s[0])))
        (folder / f"{cell}.json").write_text("[\n" + lines + "\n]\n")
    index.write_text(json.dumps({
        "format": 1, "version": version, "updated": datetime.date.today().isoformat(), "count": sum(counts.values()), "countries": counts,
        "source": "Overture Maps Foundation, overturemaps.org",
        "license": "https://cdla.dev/permissive-2-0/ (Foursquare: Apache-2.0, AllThePlaces: CC0-1.0)",
        # 整個範圍的格子都列（沒有店的格子也算涵蓋），App 才知道這一帶有沒有資料。
        "areas": [{"id": k, "bbox": list(v)} for group in (AREAS, *ABROAD.values()) for k, v in group.items()],
        "cells": {c: len(v) for c, v in sorted(cells.items())}}, ensure_ascii=False, indent=1) + "\n")
    print("共", counts, "，", len(cells), "塊，版本", version)


if __name__ == "__main__":
    main(sys.argv[1])
