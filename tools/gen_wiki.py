"""維基百科的景點介紹（中文、英文），給 gen_info.py 用；自己不寫檔。只用標準函式庫。

- 維基資料（CC0）找出範圍裡有中文或英文條目的地方、種類、各語言名字；介紹是條目開頭那段（CC BY-SA 4.0，一定要顯示出處）。
- 種類很雜（車站、學校、戰役都有座標）：SIGHT 是景點（會出現在搜尋結果），WEAK、AREA 只給介紹，其他不收。
- 查詢一定要一小塊一小塊問：東京那種地方一次問 2 度會逾時，失敗就自動切四塊。
- 環境變數 WIKI_CACHE=資料夾：把查過的存起來（在電腦上反覆試的時候用）。
"""
import hashlib
import json
import os
import pathlib
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import gen_places
import old_streets

AGENT = {"User-Agent": "travel-intro-builder/1.0"}
CACHE = os.environ.get("WIKI_CACHE")
# 台灣、日本、韓國整個國家（緯度南、經度西、緯度北、經度東、一塊幾度）；其他國家用 gen_places 的城市範圍。
COUNTRIES = [(21.8, 118, 26.5, 122.2, 2), (24, 122.8, 30, 132, 2), (30, 128.5, 34, 137, 2), (34, 130.8, 38, 141.2, 1),
             (38, 138, 46, 146, 2), (33, 124.5, 38.7, 130.8, 1)]

MARGIN = 0.05   # 城市範圍往外多看一點（黑風洞在吉隆坡外面一點點）
# 不是城市、但很多人會去的地方（一日遊）；加一行就好。
TRIPS = [
    (20.75, 106.90, 21.00, 107.30), (20.15, 105.80, 20.40, 106.05), (16.35, 107.50, 16.52, 107.70), (15.93, 107.93, 16.05, 108.10), (15.72, 108.05, 15.82, 108.18),   # 下龍灣、寧平、順化、巴拿山、美山聖地
    (22.25, 103.70, 22.42, 103.95), (11.00, 106.40, 11.20, 106.60), (10.88, 108.15, 11.02, 108.35),   # 沙壩、古芝地道、美奈
    (19.70, 99.60, 20.05, 100.00), (13.35, 99.85, 13.62, 100.05), (13.95, 99.35, 14.20, 99.65), (12.40, 99.85, 12.75, 100.02), (7.60, 98.68, 7.85, 98.88), (18.50, 98.40, 18.65, 98.60),   # 清萊、丹嫩莎朵和美功、北碧、華欣、皮皮島、茵他儂山
    (3.35, 101.70, 3.50, 101.85), (4.30, 101.30, 4.65, 101.50), (4.50, 101.00, 4.70, 101.15),   # 雲頂、金馬崙、怡保
    (11.05, 119.25, 11.30, 119.55), (11.85, 120.00, 12.10, 120.35), (9.65, 118.65, 10.25, 118.98), (13.95, 120.85, 14.20, 121.10),   # 愛妮島、科隆、公主港、大雅台
]
# 台灣常用、維基資料沒寫的叫法（App 用名字比對）。
MORE_NAMES = {
    "Q12512": ["聖彼得大教堂", "Basilica di San Pietro"], "Q1334899": ["波蓋利亞市場", "波格利亞市場", "Mercat de la Boqueria"], "Q505518": ["海洋世界", "Sea World Gold Coast"],
    "Q126488453": ["蒙塞拉特修道院", "蒙特塞拉特修道院"], "Q641873": ["龍柏無尾熊保育區", "龍柏無尾熊保護區"], "Q729370": ["Pražský orloj"],
    "Q780905": ["鳥取砂丘"], "Q333875": ["二見夫婦岩", "二見興玉神社"], "Q19826408": ["三佛寺", "三德山三佛寺", "三徳山三佛寺"], "Q4026928": ["日本平夢テラス", "日本平夢露台"],
    "Q1068311": ["恰圖恰週末市集", "恰圖恰假日市集", "恰圖恰", "洽圖洽", "札都甲", "Chatuchak Market", "Jatujak Market", "ตลาดนัดจตุจักร"], "Q873769": ["大皇宮", "曼谷大王宮", "大王宮", "The Grand Palace"],
    "Q12498977": ["神鷹廣場", "GWK", "GWK文化公園", "Garuda Wisnu Kencana"], "Q2037360": ["象洞", "象窟", "Goa Gajah"], "Q43876": ["巴杜爾火山", "巴圖爾火山", "京打馬尼火山", "Mount Batur", "Gunung Batur"], "Q158470": ["阿貢火山", "Mount Agung", "Gunung Agung"], "Q263422": ["水母湖", "Jellyfish Lake"],
    "Q496543": ["白廟", "龍坤藝術廟", "靈光寺", "White Temple", "วัดร่องขุ่น"], "Q69134": ["南山塔", "首爾塔", "N서울타워", "N Seoul Tower", "Namsan Tower", "南山首爾塔"], "Q3232879": ["檳城市場", "濱城市場", "Ben Thanh Market", "Chợ Bến Thành"], "Q822518": ["極樂寺", "Kek Lok Si Temple"], "Q772211": ["馬尼拉王城區", "王城"],
    # 台灣人的叫法：日韓、東南亞其他城市（2026-12-26）
    "Q587108": ["地標塔", "橫濱地標塔"], "Q863153": ["八景島"], "Q2496472": ["麵包超人博物館", "橫濱麵包超人博物館"], "Q104905343": ["空中纜車", "橫濱空中纜車"],
    "Q11259219": ["江之島神社"], "Q642681": ["錢洗弁財天", "錢洗弁天"], "Q11502657": ["新江之島水族館", "江之島水族館"], "Q11380531": ["仙人掌動物公園", "伊豆仙人掌動物公園", "水豚泡湯"],
    "Q22119967": ["三島天空步道", "天空步道"], "Q7699891": ["天上山纜車", "卡奇卡奇山纜車"], "Q1965453": ["鳴澤冰穴"], "Q5363719": ["鬼怒川", "鬼怒川溫泉"],
    "Q37814": ["龍頭瀑布"], "Q11504902": ["金谷飯店", "日光金谷飯店"], "Q11504885": ["日光江戶村", "江戶村"], "Q11353819": ["萬平飯店"],
    "Q847860": ["碓冰峠"], "Q716411": ["開智學校"], "Q11589733": ["麵包超人博物館", "神戶麵包超人博物館"], "Q2587322": ["冒險世界", "熊貓"],
    "Q1002193": ["合掌村"], "Q5751493": ["飛驒之里"], "Q28689689": ["縣美術館", "富山縣美術館"], "Q11261729": ["小樽水族館"],
    "Q11405627": ["鮭魚水族館", "千歲水族館"], "Q11647285": ["金森紅磚倉庫"], "Q3916336": ["湯之川", "湯之川溫泉"], "Q11510926": ["舊函館區公所"],
    "Q4504662": ["東正教堂", "哈里斯特"], "Q11321811": ["特拉皮斯修道院", "特拉皮斯女子修道院"], "Q11579106": ["海洋公園尼克斯", "登別尼克斯"], "Q7775113": ["溫莎飯店", "洞爺溫莎飯店"],
    "Q17222417": ["仙台海洋之森水族館", "仙台水族館"], "Q11263021": ["御好村"], "Q11676287": ["鷲羽山"], "Q670725": ["玉藻公園"],
    "Q94760": ["金刀比羅宮", "金毘羅宮"], "Q1037748": ["道後溫泉本館"], "Q11370332": ["九州自然動物公園", "野生動物園"], "Q11370450": ["九重夢大吊橋"],
    "Q11568009": ["熊本動植物園"], "Q285468": ["軍艦島", "端島"], "Q4141258": ["維新故鄉館"], "Q5753922": ["東平安名崎"],
    "Q4520855": ["伊良部大橋"], "Q705012": ["17END", "下地島"], "Q10947551": ["德國文化村"], "Q6849883": ["珍珠島", "御木本珍珠島"],
    "Q494673": ["愛寶樂園"], "Q495266": ["良洞村"], "Q12583900": ["慶州世界"], "Q491548": ["黃龍寺", "黃龍寺址"],
    "Q624313": ["八公山"], "Q4782147": ["前山公園"], "Q12608061": ["烏竹軒"], "Q27341175": ["束草海邊"],
    "Q2157711": ["柱狀節理", "大浦柱狀節理"], "Q495557": ["天帝淵", "天帝淵瀑布"], "Q24901295": ["中文海水浴場", "中文"], "Q24000167": ["獨立岩", "獨立巖"],
    "Q12600001": ["山房山"], "Q27340793": ["翰林公園"], "Q107008851": ["Aqua Planet", "濟州水族館"], "Q55734281": ["石頭文化公園"],
    "Q130259788": ["每日偶來市場"], "Q7561214": ["松岳山"], "Q496912": ["牛島"], "Q13424404": ["卡倫海灘", "卡倫"],
    "Q14220372": ["卡塔海灘", "卡塔"], "Q2089159": ["幻多奇", "幻多奇樂園"], "Q10542974": ["迦瑪拉海灘", "迦瑪拉"], "Q139558901": ["四方水上市場"],
    "Q2444945": ["東芭樂園"], "Q2423544": ["喬木提恩海灘", "中天海灘"], "Q25894317": ["羅摩衍那水上樂園", "Ramayana"], "Q130279086": ["哥倫比亞水上樂園", "卡通水上樂園"],
    "Q31358377": ["七珍佛山"], "Q664877": ["萊利海灘", "萊利"], "Q6710654": ["虎穴寺"], "Q5617474": ["波達島", "四島"],
    "Q16004283": ["甲米白廟", "白廟"], "Q15907894": ["大佛寺", "蘇美島大佛"], "Q15980279": ["千手觀音", "觀音寺"], "Q14216076": ["恩通", "那通"],
    "Q15908032": ["肉身寺", "肉身和尚"], "Q15980294": ["魔法花園", "秘密佛園"], "Q660585": ["樹中佛頭", "瑪哈泰寺"], "Q663107": ["臥佛寺", "臥佛", "羅卡雅蘇塔寺"],
    "Q2552345": ["帕南稱寺"], "Q2552379": ["拉差布拉那寺"], "Q1062477": ["昭衫帕雅國家博物館"], "Q64737962": ["大城水上市場"],
    "Q2552414": ["亞柴蒙坤寺"], "Q600269": ["占婆塔", "婆那加占婆塔"], "Q2277986": ["龍山寺", "芽莊龍山寺", "大佛"], "Q2942901": ["石頭教堂", "芽莊大教堂"],
    "Q123376181": ["大世界"], "Q10800904": ["大叻大教堂", "大叻教堂", "雞教堂"], "Q10800882": ["粉紅教堂"], "Q7847137": ["竹林禪院"],
    "Q10748461": ["靈福寺", "玻璃瓶寺"], "Q10755588": ["保大皇宮", "保大夏宮"], "Q56072444": ["林園廣場"], "Q10748819": ["大叻市場", "大叻夜市"],
    "Q5091627": ["張弼士故居", "藍屋"], "Q28034427": ["娘惹博物館", "檳城僑生博物館"], "Q3237825": ["海上清真寺", "水上清真寺"], "Q12697616": ["馬六甲塔", "旋轉塔"],
    "Q7353928": ["蘇丹皇宮", "蘇丹王宮"], "Q7232683": ["葡萄牙村"], "Q19458029": ["英雄廣場"], "Q3397006": ["水上清真寺"],
    "Q3394882": ["沙巴州清真寺"], "Q1636043": ["加雅島"], "Q7259240": ["馬努干島"], "Q24439138": ["加雅街", "週日市集"],
    "Q12518239": ["絲綢灣"], "Q4281727": ["阿金森鐘樓", "鐘樓"], "Q136653239": ["馬里馬里文化村", "馬里馬里"], "Q28187444": ["普陀寺"],
    "Q2209383": ["沙巴博物館"], "Q6433804": ["紅樹林", "濕地中心"], "Q1164611": ["天空之橋"], "Q666552": ["聖嬰大教堂"],
    "Q1472845": ["聖佩特羅堡"], "Q1869800": ["道教觀", "天壇"], "Q141580856": ["維納斯神殿", "利亞神殿"], "Q5037917": ["卡邦市場"],
    "Q85751065": ["海洋公園", "水族館", "宿霧海洋公園"], "Q17485759": ["阿羅娜海灘", "阿羅娜"], "Q31761495": ["達義教堂"], "Q5765624": ["鐘乳石洞"],
    "Q1028566": ["塔曼阿尤寺", "塔曼阿尤"], "Q6120858": ["密克羅尼西亞購物中心"], "Q7883060": ["關島海底世界", "海底世界", "水族館"], "Q22950225": ["拉提石"],
    "Q15218129": ["索萊達堡"], "Q55668993": ["埃皮森博物館"], "Q50635": ["十二生肖塔"],
    "Q616520": ["癲瘋王平台", "癩王台"], "Q6359305": ["空邦魯", "空邦魯水上村"], "Q1092258": ["普利科神廟", "普利科"], "Q116947633": ["阿普沙拉舞"],
    # 台灣人的叫法：歐美澳（2026-12-25）
    "Q30678467": ["國王十字車站", "國王十字"], "Q2943": ["西斯廷禮拜堂", "西斯汀禮拜堂"], "Q303001": ["雅尼庫倫山"], "Q377070": ["巴塞隆塔", "巴塞隆尼塔"],
    "Q643079": ["浮動花市"], "Q2342892": ["阿爾伯特市場"], "Q1419691": ["沃德公園", "冯德爾公園"], "Q1422000": ["NEMO科學博物館"],
    "Q2077489": ["皮包博物館"], "Q244816": ["跳舞房子"], "Q688614": ["鼠疫紀念柱", "黑死病紀念柱"], "Q59435": ["列奧波多博物館", "李奧波多博物館"],
    "Q686720": ["金色大廳", "音樂協會"], "Q279260": ["薩赫飯店"], "Q220728": ["熨斗大樓"], "Q628201": ["康尼島"],
    "Q952270": ["勇者號", "無畏號", "無畏號博物館"], "Q17060100": ["布洛德博物館", "布羅德美術館"], "Q3305282": ["梅爾羅斯", "Melrose"], "Q3990464": ["聖塔莫尼卡第三街", "第三街步行區"],
    "Q6159207": ["日本城", "舊金山日本城"], "Q4852412": ["壁畫", "教會區壁畫", "巴爾米巷"], "Q5127018": ["壁畫", "教會區壁畫"], "Q966263": ["藝術宮殿"],
    "Q25007": ["百樂宮", "貝拉吉歐"], "Q637389": ["盧克索", "金字塔酒店"], "Q1429071": ["紐約紐約"], "Q845846": ["雲霄塔", "高空塔", "平流層塔"],
    "Q2382966": ["論壇購物中心"], "Q1368842": ["佛蒙特街", "佛瑞蒙街", "老街天幕"], "Q448450": ["阿羅哈塔"], "Q5097315": ["奇胡利玻璃藝術園", "奇胡利玻璃花園"],
    "Q629046": ["西雅圖地下城", "地下城"], "Q1068032": ["中國友誼花園"], "Q1851145": ["紐敦", "新鎮"], "Q270407": ["尤利卡塔"],
    "Q7270900": ["昆士蘭美術館"], "Q55315889": ["哈德遜廣場", "哈德遜城市廣場"], "Q225293": ["城堡區"], "Q1147168": ["石油坑"],
    "Q6941059": ["奧斯卡博物館"],
    "Q12506": ["聖索菲亞", "聖索菲亞大教堂", "聖索菲亞清真寺", "聖索菲亞博物館", "Ayasofya"], "Q51112": ["艾曼紐二世迴廊", "艾曼紐二世拱廊"],
    "Q128910": ["最後的晚餐", "Cenacolo Vinciano"], "Q387548": ["賽馬場廣場", "蘇丹艾哈邁德廣場"], "Q151198": ["達豪集中營紀念館"],
    # 台灣人的叫法：日本、韓國、港澳、東南亞（2026-12-25）
    "Q1050353": ["博多運河城", "キャナルシティ博多"], "Q5359224": ["綠洲21", "オアシス21"], "Q1477078": ["海雲嶺", "海雲隘口"], "Q55954790": ["黃金橋", "佛手橋", "巴拿山佛手橋", "巴拿山黃金橋", "Golden Bridge"],
    "Q81648240": ["藍廟", "清萊藍廟", "Blue Temple"], "Q109941651": ["黑屋", "黑廟", "清萊黑屋"], "Q54152981": ["琉璃光院", "瑠璃光院"],
    "Q1076070": ["表參道之丘", "表参道ヒルズ", "Omotesando Hills"], "Q97189958": ["麻布台之丘", "麻布台ヒルズ"], "Q1151808": ["梅田藍天大樓", "梅田スカイビル", "空中庭園"], "Q548263": ["天保山摩天輪", "天保山大観覧車"],
    "Q899319": ["杯麵博物館", "泡麵博物館", "日清泡麵博物館", "合味道紀念館", "カップヌードルミュージアム 大阪池田"], "Q42580801": ["杯麵博物館", "日清杯麵博物館", "橫濱杯麵博物館", "合味道紀念館", "カップヌードルミュージアム 横浜"], "Q11555353": ["八坂塔", "八坂之塔", "八坂の塔"], "Q10887680": ["保津川遊船", "保津川"],
    "Q1298335": ["莫埃來沼公園", "モエレ沼公園"], "Q1055944": ["札幌啤酒園", "サッポロビール博物館"], "Q11572695": ["沖繩世界玉泉洞"], "Q5362576": ["磁浮鐵道館", "リニア・鉄道館"],
    "Q494895": ["樂天塔", "樂天世界塔", "롯데월드타워", "首爾天空"], "Q80704016": ["獨角獸鋼彈", "鋼彈", "台場鋼彈", "實物大鋼彈"], "Q1133851": ["三麗鷗彩虹樂園", "三麗鷗樂園"], "Q857264": ["天星小輪", "尖沙咀天星小輪"],
    "Q7600710": ["天星小輪", "中環天星小輪"], "Q1568304": ["澳門塔", "旅遊塔", "澳門旅遊塔", "Macau Tower"], "Q977437": ["倫披尼公園", "倫坡尼公園", "倫批尼公園", "隆比尼公園"], "Q1640197": ["瑪哈納功", "瑪哈納功大樓", "王權瑪哈納功", "King Power Mahanakhon"],
    "Q1657130": ["帕辛寺", "帕邢寺", "Wat Phra Singh"], "Q59641379": ["銀廟", "素攀寺", "銀寺"], "Q839965": ["牛車水佛牙寺", "新加坡佛牙寺", "佛牙寺"], "Q55756195": ["SEA海洋館", "S.E.A. Aquarium", "新加坡海洋館", "聖淘沙海洋館"],
    "Q1949129": ["西貢歌劇院", "胡志明歌劇院", "胡志明大劇院"], "Q874234": ["胡志明陵墓", "胡志明陵寢", "胡志明紀念堂"], "Q1923783": ["聖約瑟夫大教堂", "河內大教堂", "聖若瑟大教堂"], "Q10800905": ["粉紅教堂", "峴港大教堂", "峴港粉紅教堂", "公雞教堂"],
    "Q6940790": ["占婆博物館", "占婆雕刻博物館"], "Q13014948": ["丹嫩莎多水上市場", "丹嫩沙多水上市場", "丹能莎朵水上市場"], "Q2660049": ["吉隆坡鳥園", "吉隆坡飛禽公園", "鳥園"], "Q660598": ["三頭象神博物館", "三頭象", "愛侶灣博物館"],
    "Q4036104": ["清邁夜間動物園", "夜間動物園"], "Q125018135": ["帕蓬夜市"], "Q109458312": ["釜山樂天世界", "樂天世界"], "Q12616233": ["樂天世界購物中心", "樂天世界Mall"],
    "Q117148543": ["哈利波特影城", "東京哈利波特影城", "哈利波特片場", "華納哈利波特"], "Q11574990": ["三年坂"], "Q80622906": ["二年坂"], "Q7416895": ["倫敦人"],
    "Q18207985": ["巴黎人"], "Q1033099": ["新葡京"], "Q1047611": ["葡京酒店"], "Q995639": ["銀河酒店"],
    "Q1926372": ["MBK", "MBK Center"], "Q3270302": ["中央世界", "CentralWorld", "Central World"], "Q1021951": ["Gaysorn"], "Q13024979": ["Central Embassy", "中央大使館"],
    "Q13026076": ["河濱碼頭", "河濱碼頭夜市"], "Q3146786": ["ION", "ION Orchard"], "Q7937930": ["VivoCity", "Vivo City"], "Q85513950": ["Saloma Bridge", "莎羅馬人行天橋"],
    "Q7443923": ["Sunway Pyramid"], "Q922702": ["Starhill"], "Q17058506": ["雲頂天城世界", "雲頂主題樂園", "雲頂天城世界主題樂園"], "Q7400074": ["Saigon Centre", "西貢高島屋"],
    "Q5095199": ["清邁夜市", "長康路夜市", "清邁夜間市集"], "Q11252013": ["宗右衛門町"], "Q2842754": ["北大植物園"], "Q864752": ["河內旗塔"],
    "Q7966983": ["灣仔天星碼頭", "天星小輪"], "Q1190803": ["香港迪士尼"], "Q18641306": ["甘川洞文化村", "感川洞文化村"], "Q5961370": ["釜山X the SKY", "BUSAN X the SKY", "LCT"],
    "Q14020347": ["電影的殿堂"], "Q10871919": ["舊中區警署"], "Q109595002": ["歌舞伎町塔"], "Q11103541": ["太秦映畫村"],
    "Q4745722": ["大阪美國村", "アメリカ村"], "Q1187503": ["自由之丘", "自由が丘"], "Q626140": ["漢江鷺得島"],
}

SIGHT = re.compile(r"temple|\bwat\b|shrine|jing[uū]\b|shikinai|\bchurch|cathedral|basilica|mosque|pagoda|monaster|nunnery|museum|art gallery|castle|gusuku"
                   r"|\bfort|palace|garden|\bparks?\b|\bzoo|aquarium|historic|monument|memorial|statue|archaeological|kofun|\bruins|beach|\bcape\b"
                   r"|waterfall|\blake\b|\bpond\b|hot spring|onsen|lighthouse|\bmarkets?\b|marketplace|observation|ferris|scenic|tourist attraction|city gate|mausoleum"
                   r"|\btomb\b|\bcave|gorge|canyon|ski resort|cultural (heritage|cent|property)|arts cent|national treasure|nature reserve|protected area"
                   r"|recreation area|geopark|walled village|world heritage|aerial tramway|science cent|architectural landmark"
                   r"|\bdunes?\b|structure of worship|rock formation|sea stack|\biwa\b|rolling country|^dō$", re.I)   # 鳥取沙丘、夫婦岩、日本平、投入堂
WEAK = re.compile(r"mountain|volcano|\bhill\b|summit|\bisland\b|islet|\bbay\b|peninsula|valley|wetland|\briver\b|\bstreet\b|\bavenue\b|promenade|trail"
                  r"|shopping|department store|skyscraper|\btower\b|square|plaza|bridge|\bdam\b|reservoir|theat|concert hall|stadium|arena|ballpark"
                  r"|\bhouse\b|mansion|\bbuilding|\bpier\b|\bhotel\b|resort|ryokan|library|geological|plateau|marsh|canal|venue|attraction|paifang", re.I)
AREA = re.compile(r"neighbou?rhood|chōchō|prosperous area|entertainment district|commercial district|shopping district|chinatown|city center"
                  r"|settlement|\bvillage\b|thoroughfare|historical region|electronics district|business district|quarter|plain", re.I)
DENY = re.compile(r"station|school|universit|college|facult|municipalit|battle|siege|war\b(?! memorial)|accident|earthquake|disaster|conflagration|incident|crime|murder"
                  r"|massacre|protest|festival|season|event|edition|competition|championship|grand prix|discipline|constituency|organi[sz]ation|company"
                  r"|business|enterprise|publisher|agency|institut|government|prefecture|province|county|ward of|\bcity\b(?! gate| park| walls?| cent)|\btown\b"
                  r"|township|subdistrict|\bdong\b|\beup\b|myeon|khwaeng|tambon|administrative|\bhan\b|country|state\b|airbase|military base|destroyer|\bship\b"
                  r"|prison|hospital|power (station|plant)|railway(?! museum)|metro\b|rapid transit|interchange|junction|expressway|highway|housing|public rental"
                  r"|home ownership|apartment|embassy|consulate|cemetery|studio|broadcaster|newspaper|police|meetup|heya|district of|\bline\b|depot|yard\b|office"
                  r"|headquarters|factory|destroyed|demolished|proposed|tunnel|roller coaster|\bride\b|address|scandal|collision|crash|explosion|attack|bombing"
                  r"|television station|radio|airport|aerodrome|exchange|\btext\b|language|strait|\bsea\b|region of|baseball team|nuclear|racing|circuit", re.I)
OLD = re.compile(r"castle|\bfort|gusuku|palace|historic|archaeolog|kofun|\bruins|monument|heritage", re.I)
BIG = re.compile(r"\bparks?\b|mountain|volcano|\bhill\b|island|\bbay\b|\blake|river|street|avenue|market|trail|beach|valley|peninsula|scenic|resort|castle|gorge", re.I)
# 明洞、烏節路、澀谷：行政區或馬路，但大家當成景點；要很多語言都有條目才收。
FAMED = re.compile(r"\bdong of|^road$|\bstreet\b|avenue|chōme|district of (Seoul|Busan|Bangkok|Hong Kong|Manila)|districts of Hong Kong|planning area|special ward", re.I)
LANGUAGES = ("zh-tw", "zh-hant", "zh-hk", "zh", "ja", "ko", "en")


def call(url, data=None, tries=12):
    """讀 JSON；被限流就照對方說的等。"""
    key = CACHE and pathlib.Path(CACHE) / (hashlib.sha256((url + repr(data)).encode()).hexdigest()[:24] + ".json")
    if key and key.exists():
        return json.loads(key.read_text())
    body = urllib.parse.urlencode(data).encode() if data else None
    for attempt in range(tries):
        try:
            request = urllib.request.Request(url, data=body, headers={**AGENT, "Accept": "application/json"})
            result = json.loads(urllib.request.urlopen(request, timeout=45).read())
            if "error" in result:
                raise OSError(result["error"].get("code"))
            break
        except urllib.error.HTTPError as error:
            if error.code not in (429, 502, 503) or attempt == tries - 1:
                raise
            time.sleep(min(int(error.headers.get("Retry-After") or 5 * (attempt + 1)), 60) + 1)
        except (OSError, ValueError):
            if attempt == tries - 1:
                raise
            time.sleep(3 * (attempt + 1))
    if key:
        key.parent.mkdir(parents=True, exist_ok=True)
        key.write_text(json.dumps(result, ensure_ascii=False))
    return result


def sparql(query, tries=6):
    return call("https://query.wikidata.org/sparql?format=json", {"query": query}, tries)["results"]["bindings"]


def cities():
    """台灣、日本、韓國以外的城市。"""
    return [r for r in gen_places.REGIONS if not any(s <= r[1][0] <= n and w <= r[1][1] <= e for s, w, n, e, _ in COUNTRIES)]


def grown(box):
    return (round(box[0] - MARGIN, 4), round(box[1] - MARGIN, 4), round(box[2] + MARGIN, 4), round(box[3] + MARGIN, 4))


def boxes():
    for south, west, north, east, step in COUNTRIES:
        y = south
        while y < north:
            x = west
            while x < east:
                yield y, x, min(y + step, north), min(x + step, east)
                x += step
            y += step
    for _, box, _ in cities():
        yield grown(box)
    yield from TRIPS


def inside(point, box):
    return box[0] <= point[0] <= box[2] and box[1] <= point[1] <= box[3]


def choose(scope, points):
    """這次要抓哪幾塊：all 全部、new 還沒有介紹、或不到 3 篇的（points 是現有的位置）、1/3 分三次的第一次、或用逗號隔開的地區 id。"""
    every = list(boxes())
    if scope == "all":
        return every
    if scope == "new":
        return [box for box in every[-len(TRIPS) - len(cities()):] if sum(inside(p, box) for p in points) < 3]   # 只有一兩篇的多半是別處剛好收到的，也要抓
    if re.fullmatch(r"[1-9]/[1-9]", scope):
        turn, total = map(int, scope.split("/"))
        return every[turn - 1::total]
    ids = {i.strip() for i in scope.split(",")}
    known = {options.get("id") for _, _, options in cities()}
    if ids - known:
        sys.exit(f"沒有這些地區（台灣、日本、韓國是整國抓的）：{sorted(ids - known)}")
    return [grown(box) for _, box, options in cities() if options.get("id") in ids]


def scan_ids(ids):
    """指定編號的（老街名單上、不在城市範圍裡的）；位置由名單給。"""
    found = {i: {"p": [0, 0], "count": 0, "title": {}} for i in ids}
    for part in chunks(sorted(ids), 100):
        for row in sparql("SELECT ?i ?zh ?en ?n WHERE { VALUES ?i {" + " ".join("wd:" + i for i in part) + "} ?i wikibase:sitelinks ?n . "
                          "OPTIONAL { ?z schema:about ?i; schema:isPartOf <https://zh.wikipedia.org/>; schema:name ?zh } "
                          "OPTIONAL { ?e schema:about ?i; schema:isPartOf <https://en.wikipedia.org/>; schema:name ?en } }"):
            found[row["i"]["value"].rsplit("/", 1)[1]].update(count=int(row["n"]["value"]), title={k: row[k]["value"] for k in ("zh", "en") if k in row})
    return [(k, v) for k, v in found.items() if v["title"]]


def scan(box):
    if isinstance(box, list):
        return scan_ids(box)
    south, west, north, east = box
    try:
        rows = sparql(f'''SELECT ?i ?c ?zh ?en ?n WHERE {{
 SERVICE wikibase:box {{ ?i wdt:P625 ?c . bd:serviceParam wikibase:cornerWest "Point({west} {south})"^^geo:wktLiteral;
   wikibase:cornerEast "Point({east} {north})"^^geo:wktLiteral. }}
 ?i wikibase:sitelinks ?n . FILTER(?n>0)
 OPTIONAL {{ ?z schema:about ?i; schema:isPartOf <https://zh.wikipedia.org/>; schema:name ?zh }}
 OPTIONAL {{ ?e schema:about ?i; schema:isPartOf <https://en.wikipedia.org/>; schema:name ?en }}
 FILTER(BOUND(?zh)||BOUND(?en)) }}''', tries=2)
    except (OSError, ValueError):
        if north - south < 0.05:
            raise
        y, x = (south + north) / 2, (west + east) / 2
        return [row for part in ((south, west, y, x), (south, x, y, east), (y, west, north, x), (y, x, north, east)) for row in scan(part)]
    found = []
    for row in rows:
        lon, lat = map(float, row["c"]["value"][6:-1].split())
        found.append((row["i"]["value"].rsplit("/", 1)[1], {"p": [round(lat, 5), round(lon, 5)], "count": int(row["n"]["value"]),
                                                            "title": {k: row[k]["value"] for k in ("zh", "en") if k in row}}))
    return found


def kinds(part):
    return sparql("SELECT ?i ?k ?l ?end WHERE { VALUES ?i {" + " ".join("wd:" + i for i in part) + "} ?i wdt:P31 ?k. "
                  "OPTIONAL{?k rdfs:label ?l FILTER(LANG(?l)='en')} OPTIONAL{?i wdt:P576|wdt:P582 ?end} }")


def counts(ids):
    """編號 → 維基百科有幾種語言的條目，當作有不有名。"""
    found = {}
    for part in chunks(sorted(ids), 500):
        for row in sparql("SELECT ?i ?c WHERE { VALUES ?i {" + " ".join("wd:" + i for i in part) + "} ?i wikibase:sitelinks ?c }"):
            found[row["i"]["value"].rsplit("/", 1)[1]] = int(row["c"]["value"])
    return found


GONE = re.compile(r"destroyed|demolished|proposed|battle|siege|event|\bcity\b|country", re.I)
# 種類只標「住宅」「郊區」「監獄」但一定要有的：美泉宮、米拉之家、邦代海灘、巴黎古監獄、三個巴黎墓園、羅浮宮金字塔、阿庇亞古道、紐約證交所。
ALWAYS = {"Q131330", "Q207870", "Q673418", "Q138101", "Q311", "Q272208", "Q746647", "Q13397", "Q189417", "Q13677",
          # 聖索菲亞（標「已結束」）、米蘭艾曼紐二世迴廊、最後的晚餐、五漁村、馬納羅拉、君士坦丁堡城牆和競技場、達豪集中營紀念館。
          "Q12506", "Q51112", "Q128910", "Q275639", "Q917970", "Q89917", "Q387548", "Q151198"}
ALWAYS |= {p["id"] for p in old_streets.PLACES if p["id"]}   # 老街名單（祇園、哥特區…種類多半是「街區」「城市」）
LANDMARK = re.compile(r"\barch\b|fountain|observatory", re.I)


def sort(item):
    """sight 列在搜尋、info 只給介紹、空的不收。"""
    kinds = item["kinds"]
    sights, denied = [k for k in kinds if SIGHT.search(k)], [k for k in kinds if DENY.search(k)]
    if item["ended"] and not any(OLD.search(k) for k in kinds):
        return ""
    if sights and not denied:
        return "sight"
    if len(sights) >= len(denied) > 0:
        return "info"
    # 帝國大廈、金門大橋、凱旋門：種類標了十幾種（辦公大樓、公司…），但三十種語言都有條目，一定是名勝。
    if item["count"] >= 30 and any(SIGHT.search(k) or WEAK.search(k) or LANDMARK.search(k) for k in kinds) and not any(GONE.search(k) for k in kinds):
        return "info"
    if not denied and any(LANDMARK.search(k) for k in kinds):
        return "info"
    if item["count"] >= 12 and any(FAMED.search(k) for k in kinds):
        return "info"
    if not denied and any(WEAK.search(k) for k in kinds):
        return "info"
    return "info" if item["count"] >= 5 and any(AREA.search(k) for k in kinds) and not any(re.search(r"\b(city|town|country|station)\b", k) for k in kinds if not AREA.search(k)) else ""


def labels(part):
    url = "https://www.wikidata.org/w/api.php?" + urllib.parse.urlencode({
        "action": "wbgetentities", "format": "json", "props": "labels|aliases", "languages": "|".join(LANGUAGES), "ids": "|".join(part)})
    return call(url)["entities"]


def extracts(language, part):
    """條目開頭那段；中文轉成台灣用字，順便拿轉好的標題。"""
    query = {"action": "query", "format": "json", "formatversion": 2, "prop": "extracts|info", "exintro": 1, "explaintext": 1, "exlimit": 20,
             "inprop": "varianttitles", "titles": "|".join(part)}
    if language == "zh":
        query["variant"] = "zh-tw"
    result, more = {}, {}
    for _ in range(20):
        data = call(f"https://{language}.wikipedia.org/w/api.php?" + urllib.parse.urlencode({**query, **more}))
        for page in data["query"].get("pages", []):
            entry = result.setdefault(page["title"], {})
            if page.get("extract"):
                entry["text"] = page["extract"]
            if page.get("varianttitles"):
                entry["name"] = page["varianttitles"].get("zh-tw")
        if "continue" not in data:
            return result
        more = data["continue"]
    return result


def tidy(text, language):
    """拿掉括號裡的外文名、讀音（「（日語：清水寺／きよみずでら）」），只留好讀的句子。"""
    inner = r"[^（()）]*"
    for _ in range(3):
        text = re.sub(rf"\s*[（(]({inner})[)）]", lambda m: "" if noise(m.group(1), language) else m.group(0).replace("(", "\ue000").replace(")", "\ue001"), text)
    text = re.sub(r"[ \t\u00a0]{2,}", " ", text)
    text = text.replace("\ue000", "(").replace("\ue001", ")")
    return re.sub(r"[ \t]+([,.，。])", r"\1", re.sub(r"\n{2,}", "\n", text)).strip()


def noise(inner, language):
    if not inner.strip(" ,;，；、:："):
        return True
    if language == "zh":
        return bool(re.search(r"[語语文]\s*[：:]|[ぁ-ヿ가-힣ก-๛ㄅ-ㄩ]|羅馬字|罗马字|發音|拼音|IATA|諺文|漢字|^\s*[A-Za-zÀ-ỹ ,.'’\-]+$|座標", inner))
    return bool(re.search(r"[^\x00-\u024f\u2010-\u2030°′″]|[ˈːəɔɛ]|lit\.|IPA|pinyin|romani[sz]ed|Japanese|Korean|Chinese|Thai:|Vietnamese:|Malay:", inner))


def without_marks(name):
    """Dōtonbori → Dotonbori（只處理拉丁字母，假名的濁音不能拿掉）。"""
    return "".join(c for c in unicodedata.normalize("NFD", name) if not "\u0300" <= c <= "\u036f")


def remembered():
    """WIKI_CACHE 裡抓過的：（編號 → 名字, 語言 → 標題 → 介紹）；分組變了也不用重抓。"""
    entities, texts = {}, {"zh": {}, "en": {}}
    for path in pathlib.Path(CACHE).glob("*.json") if CACHE else ():
        data = json.loads(path.read_text())
        entities.update(data.get("entities", {}))
        for page in data.get("query", {}).get("pages", []):
            language = "zh" if "zh-tw" in page.get("varianttitles", {}) else "en"
            entry = texts[language].setdefault(page["title"], {})
            if page.get("extract"):
                entry["text"] = page["extract"]
            if page.get("varianttitles"):
                entry["name"] = page["varianttitles"].get("zh-tw")
    return entities, texts


def chunks(values, size):
    values = list(values)
    return [values[i:i + size] for i in range(0, len(values), size)]


def items(plain, clean, minimum, parts, have=()):
    """回傳跟 gen_info.taiwan 一樣的項目（多了 en）；have 是已經有的編號，不再抓。"""
    with ThreadPoolExecutor(4) as pool:
        found = {key: value for rows in pool.map(scan, parts) for key, value in rows}
        found = {k: v for k, v in found.items() if k not in have}
        for value in found.values():
            value.update(kinds=[], ended=False)
        for rows in pool.map(kinds, chunks(sorted(found), 500)):
            for row in rows:
                value = found[row["i"]["value"].rsplit("/", 1)[1]]
                name = row.get("l", {}).get("value", "")
                if name and name not in value["kinds"]:
                    value["kinds"].append(name)
                value["ended"] |= "end" in row
        print("維基資料", len(found), "筆", flush=True)
        for key in list(found):
            found[key]["group"] = "info" if key in ALWAYS else sort(found[key])
            if not found[key]["group"]:
                if found[key]["count"] >= 40:   # 漏掉有名的地方時，看這裡就知道是哪個種類擋住的
                    print("不收：", key, found[key]["title"], found[key]["count"], "已結束" * found[key]["ended"], found[key]["kinds"])
                del found[key]
        print("像景點的", len(found), "筆", flush=True)
        known, texts = remembered()
        for entities in [known, *pool.map(labels, chunks(sorted(found.keys() - known.keys()), 50))]:
            for key, entity in entities.items():
                if key not in found:
                    continue
                names = {lang: entity.get("labels", {}).get(lang, {}).get("value") for lang in LANGUAGES}
                found[key]["labels"] = {k: v for k, v in names.items() if v}
                found[key]["aliases"] = [a["value"] for lang in LANGUAGES for a in entity.get("aliases", {}).get(lang, [])]
    with ThreadPoolExecutor(3) as pool:  # 維基百科請大家不要同時問太多
        for language in ("zh", "en"):
            titles = sorted({v["title"][language] for v in found.values() if language in v["title"]} - texts[language].keys())
            for part in pool.map(lambda p, lang=language: extracts(lang, p), chunks(titles, 20)):
                texts[language].update(part)
            print(language, "新抓", len(titles), "共", len(texts[language]), "篇", flush=True)

    result = []
    for key, value in sorted(found.items()):
        text, name = {}, None
        for language, code in (("zh", "zh-Hant"), ("en", "en")):
            page = texts[language].get(value["title"].get(language), {})
            words = clean(tidy(page.get("text", ""), language))
            if len(words) >= (minimum if language == "zh" else minimum * 2) and not re.search(r"可以指|可能指|重新導向|may refer to", words[:80]):
                text[code] = words
            if language == "zh":
                name = page.get("name") or value["title"].get("zh")
        # 灌溉用的小水壩有上千個，只有英文一兩句，不收。
        if not text or ("zh-Hant" not in text and value["group"] == "info" and value["kinds"] and all(re.search("dam$|reservoir", k) for k in value["kinds"])):
            continue
        label = value.get("labels", {})
        name = re.sub(r"\s*[（(].*?[)）]$", "", name or label.get("zh-tw") or label.get("zh-hant") or label.get("zh-hk") or "")
        # 沒有中文名：日文名有漢字就用，不然用英文（只給介紹，不列在搜尋結果）。
        if not name and re.search(r"[一-鿿]", label.get("ja", "")) and not re.search(r"[ぁ-ヿ]", label["ja"]):
            name = label["ja"]
        chinese = bool(name)
        name = name or re.sub(r"\s*\(.*?\)$", "", value["title"].get("en", ""))
        if len(plain(name)) < 2:
            continue
        others = [re.sub(r"\s*[（(].*?[)）]$", "", n) for n in [*value["title"].values(), *label.values(), *value.get("aliases", []), *MORE_NAMES.get(key, [])]]
        result.append({"n": [name], "names": list(dict.fromkeys(p for p in map(plain, [name, *others, *(without_marks(o) for o in others if re.match(r"[A-Za-zÀ-ỹ]", o))]) if len(p) >= 2)), "p": value["p"],
                       "r": 2500 if any(BIG.search(k) for k in value["kinds"]) else 600, "t": text, "s": "wiki",
                       "k": "sight" if value["group"] == "sight" and chinese else "", "a": "", "city": "", "id": key, "c": value["count"]})
    return result
