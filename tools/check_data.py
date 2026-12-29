"""上線前抽查：有名的地方不見了、某個城市突然少很多，就不換。只看總筆數看不出來。

用法：python3 tools/check_data.py info          （跟 git 裡的上一版比；有問題就結束代碼 1，workflow 不會 commit）
      python3 tools/check_data.py shops
      python3 tools/check_data.py places out     （有問題的地區從 out/ 拿掉，留舊檔；其他地區照換，拿掉的寫在 out/dropped.txt）
      加 --list 只列出 LANDMARKS 每一個在三種資料裡有沒有。

- 用 App 的比對方式查（info 是 PlaceInfo.introduction，shops 是店名＋關鍵字），所以也擋得住名字變了、App 對不上的情況。
- 真的歇業、改名：改下面的 LANDMARKS（換名字，或拿掉那種資料的代號）。
"""
import json
import math
import pathlib
import re
import subprocess
import sys

import gen_info

LOST = 0.6   # 一個城市剩不到上一版的六成就不換

# (名字（| 分開，有一個就算）, 緯度, 經度, 哪些資料要有：i=info s=shops p=places)
LANDMARKS = [
    # 台灣
    ("台北101", 25.0339, 121.5645, "isp"), ("國立故宮博物院|故宮", 25.1024, 121.5485, "isp"), ("士林夜市|士林觀光夜市", 25.0880, 121.5241, "isp"), ("龍山寺|艋舺龍山寺", 25.0372, 121.4999, "isp"),
    ("中正紀念堂", 25.0346, 121.5218, "isp"), ("西門町", 25.0422, 121.5078, "isp"), ("九份老街|九份", 25.1099, 121.8452, "isp"), ("逢甲夜市|逢甲觀光夜市", 24.1789, 120.6462, "isp"), ("國立自然科學博物館", 24.1573, 120.6660, "isp"),
    ("日月潭", 23.8573, 120.9159, "isp"), ("安平古堡", 23.0016, 120.1606, "isp"), ("赤崁樓", 22.9974, 120.2025, "isp"), ("花園夜市", 23.0110, 120.2001, "isp"), ("奇美博物館", 22.9347, 120.2260, "isp"),
    ("駁二藝術特區|駁二", 22.6200, 120.2816, "isp"), ("六合夜市|六合觀光夜市", 22.6320, 120.3010, "isp"), ("國立海洋生物博物館|海生館", 22.0463, 120.6980, "isp"), ("阿里山", 23.5100, 120.8050, "isp"), ("羅東夜市|羅東觀光夜市", 24.6768, 121.7697, "isp"),
    ("鼎泰豐", 25.0335, 121.5301, "s"), ("阜杭豆漿", 25.0441, 121.5249, "s"),
    # 日本
    ("東京鐵塔|東京タワー", 35.6586, 139.7454, "isp"), ("淺草寺|浅草寺", 35.7148, 139.7967, "isp"), ("東京晴空塔|晴空塔|東京スカイツリー", 35.7101, 139.8107, "isp"), ("明治神宮", 35.6764, 139.6993, "isp"), ("上野公園|上野恩賜公園", 35.7148, 139.7740, "isp"),
    ("東京迪士尼樂園|東京ディズニーランド", 35.6329, 139.8804, "isp"), ("大阪城|大坂城|大阪城天守閣", 34.6873, 135.5262, "isp"), ("日本環球影城|ユニバーサル・スタジオ・ジャパン", 34.6654, 135.4323, "isp"), ("海遊館", 34.6545, 135.4290, "isp"), ("通天閣", 34.6525, 135.5063, "isp"),
    ("道頓堀", 34.6687, 135.5013, "isp"), ("清水寺", 34.9949, 135.7850, "isp"), ("金閣寺|鹿苑寺", 35.0394, 135.7292, "isp"), ("伏見稻荷大社|伏見稲荷大社", 34.9671, 135.7727, "isp"), ("東大寺", 34.6890, 135.8398, "isp"), ("姬路城|姫路城", 34.8394, 134.6939, "isp"),
    ("名古屋城", 35.1856, 136.8997, "isp"), ("兼六園", 36.5621, 136.6627, "isp"), ("小樽運河", 43.1989, 141.0022, "isp"), ("五稜郭", 41.7970, 140.7569, "isp"), ("嚴島神社|厳島神社", 34.2960, 132.3198, "isp"), ("太宰府天滿宮|太宰府天満宮", 33.5215, 130.5349, "isp"),
    ("首里城", 26.2170, 127.7195, "isp"), ("美麗海水族館|沖繩美麗海水族館|沖縄美ら海水族館", 26.6943, 127.8780, "isp"), ("一蘭", 34.6687, 135.5030, "s"),
    ("伊勢神宮|皇大神宮", 34.4550, 136.7258, "isp"), ("夫婦岩", 34.5094, 136.7883, "is"), ("久能山東照宮", 34.9647, 138.4676, "isp"), ("鳥取砂丘|鳥取沙丘", 35.5413, 134.2253, "isp"), ("水木茂紀念館|水木しげる記念館", 35.5464, 133.2313, "isp"), ("青山剛昌故鄉館|青山剛昌ふるさと館", 35.4980, 133.7618, "isp"),
    # 韓國
    ("大關嶺羊群牧場", 37.6888, 128.7530, "s"), ("SURFYY海灘", 38.0286, 128.7172, "s"), ("全州樂天百貨", 35.8345, 127.1219, "s"), ("浦項樂天百貨", 36.0497, 129.3695, "s"), ("伊加里錨形觀景台", 36.1878, 129.3792, "s"), ("榧子林", 33.4828, 126.8073, "s"),
    ("梧桐島|오동도", 34.7449, 127.7661, "sp"), ("虎尾串|호미곶", 36.0768, 129.5668, "s"), ("河回村|안동하회마을", 36.5381, 128.5206, "is"), ("陶山書院", 36.7272, 128.8433, "isp"), ("月映橋|월영교", 36.5770, 128.7606, "sp"),
    ("景福宮|경복궁", 37.5796, 126.9770, "isp"), ("明洞|명동", 37.5636, 126.9850, "isp"), ("N首爾塔|南山塔|N서울타워|Namsan Seoul Tower", 37.5512, 126.9882, "isp"), ("廣藏市場|광장시장", 37.5700, 126.9995, "is"), ("樂天世界|롯데월드", 37.5111, 127.0982, "isp"),
    ("海東龍宮寺|해동용궁사", 35.1883, 129.2233, "isp"), ("甘川文化村|甘川洞文化村|감천문화마을", 35.0975, 129.0106, "isp"), ("佛國寺|불국사", 35.7900, 129.3320, "isp"), ("城山日出峰|성산일출봉", 33.4581, 126.9425, "isp"),
    # 港澳、東南亞
    ("香港迪士尼樂園", 22.3130, 114.0413, "isp"), ("天壇大佛", 22.2540, 113.9050, "ip"), ("廟街|廟街夜市", 22.3066, 114.1698, "isp"), ("大三巴牌坊", 22.1976, 113.5408, "isp"),
    ("大皇宮|曼谷大皇宮|曼谷大王宮|พระบรมมหาราชวัง", 13.7500, 100.4914, "isp"), ("黎明寺|鄭王廟|วัดอรุณราชวราราม", 13.7437, 100.4889, "isp"), ("恰圖恰|恰圖恰週末市集|ตลาดนัดจตุจักร", 13.7999, 100.5502, "isp"),
    ("魚尾獅公園|Merlion Park", 1.2868, 103.8545, "isp"), ("濱海灣花園", 1.2816, 103.8636, "isp"), ("雙峰塔|雙子星塔|吉隆坡雙子塔|Petronas", 3.1579, 101.7116, "isp"), ("黑風洞", 3.2379, 101.6840, "is"), ("極樂寺", 5.3995, 100.2733, "isp"),
    ("還劍湖", 21.0288, 105.8522, "is"), ("濱城市場|Chợ Bến Thành", 10.7725, 106.6980, "isp"), ("龍橋", 16.0611, 108.2275, "isp"), ("王城區|Intramuros", 14.5896, 120.9747, "isp"),
    ("海神廟|Tanah Lot", -8.6212, 115.0869, "isp"), ("烏布皇宮|Puri Saren", -8.5067, 115.2627, "sp"), ("Garuda Wisnu Kencana", -8.8142, 115.1667, "sp"), ("水上樂園|Waterbom", -8.7284, 115.1705, "sp"), ("戀人岬|Two Lovers", 13.5353, 144.8025, "sp"), ("關島博物館|Guam Museum", 13.4751, 144.7516, "sp"),
    ("帛琉國家博物館|Belau National Museum", 7.3366, 134.4763, "isp"), ("水母湖|Ongeim'l Tketau", 7.1611, 134.3785, "isp"),
    ("吳哥窟|Angkor Wat", 13.4125, 103.8666, "isp"), ("巴戎寺|巴揚寺|Bayon", 13.4412, 103.8589, "isp"), ("塔普倫寺|Ta Prohm", 13.4348, 103.8894, "isp"), ("女皇宮|Banteay Srei", 13.5989, 103.9631, "isp"), ("崩密列|Beng Mealea", 13.4756, 104.2293, "sp"), ("吳哥國家博物館|Angkor National Museum", 13.3664, 103.8595, "sp"),
    ("下龍灣", 20.9000, 107.2000, "i"), ("白廟|龍坤藝術廟|靈光寺", 19.8243, 99.7633, "i"), ("會安古鎮|會安", 15.8770, 108.3280, "s"),
    # 歐洲
    ("艾菲爾鐵塔|Tour Eiffel|Eiffel Tower", 48.8583, 2.2945, "isp"), ("羅浮宮|Musée du Louvre|Louvre Museum", 48.8611, 2.3359, "isp"), ("凱旋門|Arc de Triomphe", 48.8738, 2.2950, "isp"), ("巴黎聖母院|Notre-Dame", 48.8529, 2.3499, "isp"), ("奧賽美術館|奧賽博物館|奧塞美術館|Musée d'Orsay", 48.8599, 2.3265, "isp"),
    ("聖心堂|聖心聖殿", 48.8868, 2.3430, "isp"), ("凡爾賽宮|Château de Versailles", 48.8044, 2.1216, "isp"), ("巴黎迪士尼|Parc Disneyland", 48.8723, 2.7761, "is"), ("Ladurée", 48.8703, 2.3032, "s"),
    ("大笨鐘|Big Ben", 51.5007, -0.1246, "isp"), ("大英博物館|British Museum", 51.5193, -0.1269, "isp"), ("倫敦塔|Tower of London", 51.5081, -0.0763, "isp"), ("倫敦眼|London Eye", 51.5033, -0.1197, "isp"), ("白金漢宮|Buckingham Palace", 51.5008, -0.1427, "isp"), ("波羅市場|Borough Market", 51.5056, -0.0903, "is"), ("哈利波特片場", 51.6904, -0.4184, "s"),
    ("羅馬競技場|Colosseo|Colosseum", 41.8903, 12.4924, "isp"), ("許願池|特雷維噴泉|Fontana di Trevi", 41.9010, 12.4833, "isp"), ("萬神殿|Pantheon", 41.8986, 12.4768, "isp"), ("梵蒂岡博物館|Musei Vaticani", 41.9049, 12.4546, "isp"), ("聖彼得大教堂|Basilica di San Pietro", 41.9022, 12.4537, "isp"), ("聖天使堡|Castel Sant'Angelo", 41.9031, 12.4663, "isp"),
    ("聖家堂|聖家族大教堂|Sagrada Família", 41.4035, 2.1743, "isp"), ("奎爾公園|Park Güell", 41.4142, 2.1516, "isp"), ("巴特婁之家|巴特洛之家|Casa Batlló", 41.3915, 2.1648, "isp"), ("米拉之家|Casa Milà|La Pedrera", 41.3954, 2.1619, "sp"), ("波蓋利亞市場|Boqueria", 41.3817, 2.1716, "is"), ("蒙塞拉特修道院", 41.5934, 1.8381, "s"),
    ("荷蘭國家博物館|荷蘭國立博物館|Rijksmuseum", 52.3599, 4.8850, "isp"), ("梵谷博物館|Van Gogh Museum", 52.3582, 4.8811, "isp"), ("安妮之家|安妮·法蘭克|Anne Frank", 52.3752, 4.8841, "isp"), ("贊斯堡|Zaanse Schans", 52.4749, 4.8183, "is"), ("庫肯霍夫花園", 52.2697, 4.5470, "s"),
    ("布拉格城堡|Pražský hrad|Prague Castle", 50.0908, 14.4017, "isp"), ("查理大橋|查理士橋|Karlův most|Charles Bridge", 50.0864, 14.4124, "is"), ("布拉格天文鐘|天文鐘|orloj|Astronomical Clock", 50.0870, 14.4207, "is"), ("聖維特大教堂|聖維特主教座堂|svatého Víta|Vitus", 50.0909, 14.4006, "isp"), ("U Fleků", 50.0789, 14.4170, "sp"),
    ("美泉宮|Schloss Schönbrunn|Schönbrunn Palace", 48.1850, 16.3123, "sp"), ("聖史蒂芬大教堂|聖斯德望|Stephansdom|Stephen's Cathedral", 48.2085, 16.3732, "isp"), ("美景宮|Belvedere", 48.1915, 16.3809, "isp"), ("霍夫堡皇宮|Hofburg", 48.2063, 16.3658, "isp"), ("維也納國家歌劇院|Staatsoper|State Opera", 48.2033, 16.3692, "is"),
    ("雪梨歌劇院|悉尼歌剧院|Sydney Opera House", -33.8571, 151.2152, "isp"), ("塔隆加動物園|Taronga Zoo", -33.8438, 151.2417, "isp"), ("邦代海灘|Bondi Beach", -33.8912, 151.2761, "s"), ("三姊妹岩|Three Sisters", -33.7325, 150.3120, "is"), ("Black Star Pastry", -33.8716, 151.2070, "s"),
    ("聯邦廣場|联邦广场|Federation Square", -37.8178, 144.9693, "isp"), ("維多利亞女王市場|Queen Victoria Market", -37.8075, 144.9577, "is"), ("企鵝歸巢|Penguin Parade", -38.5086, 145.1490, "sp"), ("龍柏無尾熊動物園|龍柏無尾熊|Lone Pine Koala", -27.5351, 152.9684, "sp"), ("海洋世界|Sea World", -27.9585, 153.4253, "sp"), ("凱恩斯水族館|Cairns Aquarium", -16.9186, 145.7736, "sp"),
    ("白龍寺|白廟", 19.8242, 99.7633, "is"), ("金橋|黃金橋|佛手橋", 15.9949, 107.9963, "i"), ("巴拿山", 15.9953, 107.9949, "s"), ("美功鐵道市場", 13.4078, 100.0002, "s"), ("粉紅清真寺", 2.9361, 101.6891, "s"),
    ("巧克力山", 9.8297, 124.1397, "s"), ("眼鏡猴", 9.6915, 123.9526, "s"), ("可蘭島", 12.9175, 100.7783, "s"), ("涉地可支", 33.4240, 126.9307, "s"), ("東茶屋街", 36.5726, 136.6667, "s"),
    ("胡佛水壩", 36.0157, -114.7381, "s"), ("庫蘭達", -16.8188, 145.6364, "s"), ("棕櫚灣", -16.7445, 145.6710, "s"),
    # 2026-12-27 加的
    ("南怡島|나미나라 공화국|남이섬", 37.7918, 127.5255, "isp"), ("小法國村|쁘띠프랑스", 37.7151, 127.4904, "s"), ("晨靜樹木園|아침고요수목원", 37.7418, 127.3516, "s"), ("春川明洞辣炒雞排街|춘천닭갈비골목", 37.8791, 127.7276, "s"), ("東皮郎壁畫村|동피랑 벽화마을", 34.8457, 128.4277, "s"),
    ("外島|외도보타니아", 34.7693, 128.7119, "s"), ("風之丘|바람의언덕", 34.7440, 128.6633, "s"), ("聖馬可大教堂|聖馬爾谷聖殿|Basilica di San Marco", 45.4346, 12.3397, "isp"), ("里亞托橋|里阿爾托橋|Ponte di Rialto", 45.4380, 12.3359, "is"), ("總督宮|Palazzo Ducale", 45.4337, 12.3404, "is"),
    ("聖母百花大教堂|花之聖母|聖母百花聖殿|Santa Maria del Fiore", 43.7731, 11.2560, "isp"), ("烏菲茲美術館|烏菲齊美術館|Uffizi", 43.7678, 11.2553, "sp"), ("老橋|Ponte Vecchio", 43.7680, 11.2531, "isp"), ("米蘭大教堂|米蘭主教座堂|Duomo di Milano", 45.4642, 9.1919, "isp"), ("史卡拉歌劇院|斯卡拉大劇院|斯卡拉歌劇院|Teatro alla Scala", 45.4674, 9.1896, "isp"),
    ("比薩斜塔|Torre di Pisa", 43.7230, 10.3966, "isp"), ("馬納羅拉|Manarola", 44.1067, 9.7275, "s"), ("The Mall Firenze", 43.7021, 11.4641, "s"), ("蘇黎世大教堂|格羅斯大教堂|Grossmünster", 47.3701, 8.5441, "isp"), ("萊茵瀑布|Rheinfall", 47.6779, 8.6154, "isp"),
    ("卡貝爾橋|卡佩爾廊橋|Kapellbrücke", 47.0517, 8.3075, "isp"), ("少女峰車站|少女峰|Jungfraujoch", 46.5474, 7.9854, "is"), ("馬特洪峰博物館|Matterhorn Museum", 46.0202, 7.7465, "sp"), ("葛納葛拉特|戈爾內格拉特|Gornergrat", 45.9834, 7.7848, "isp"), ("史賓利|Sprüngli", 47.3694, 8.5390, "s"),
    ("瑪利恩廣場|瑪麗恩廣場|Marienplatz", 48.1373, 11.5754, "is"), ("皇家啤酒屋|Hofbräuhaus", 48.1376, 11.5799, "s"), ("BMW博物館|寶馬博物館|BMW Museum", 48.1769, 11.5590, "isp"), ("寧芬堡宮|Schloss Nymphenburg", 48.1583, 11.5033, "isp"), ("新天鵝堡|Schloss Neuschwanstein", 47.5576, 10.7498, "isp"),
    ("聖索菲亞|Ayasofya|Hagia Sophia", 41.0085, 28.9799, "isp"), ("藍色清真寺|Sultanahmet Camii|Sultan Ahmet", 41.0054, 28.9768, "isp"), ("托普卡匹皇宮|托普卡帕宮|托卡比皇宮|Topkapı Sarayı", 41.0115, 28.9834, "isp"), ("大巴扎|大市集|Kapalı Çarşı|Kapalıçarşı", 41.0107, 28.9681, "isp"), ("加拉達塔|加拉塔石塔|加拉塔塔|Galata Kulesi", 41.0256, 28.9741, "is"),
    ("格雷梅露天博物館|Göreme Açık Hava Müzesi", 38.6401, 34.8450, "sp"), ("天空塔|Sky Tower", -36.8485, 174.7622, "isp"), ("奧克蘭博物館|奧克蘭戰爭紀念博物館|Auckland War Memorial Museum|Auckland Museum", -36.8604, 174.7778, "isp"), ("哈比屯|Hobbiton", -37.8721, 175.6829, "sp"), ("蒂普亞|Te Puia", -38.1627, 176.2530, "sp"),
    ("Ferg漢堡|Fergburger", -45.0312, 168.6622, "s"), ("天際線纜車|Skyline", -45.0287, 168.6531, "sp"), ("紙板教堂|Cardboard Cathedral|Transitional Cathedral", -43.5322, 172.6432, "sp"), ("史丹利公園|Stanley Park", 49.3017, -123.1417, "isp"), ("格蘭維爾島公眾市場|Granville Island Public Market", 49.2724, -123.1351, "s"),
    ("卡皮拉諾吊橋|Capilano Suspension Bridge", 49.3429, -123.1149, "sp"), ("加拿大國家電視塔|西恩塔|CN Tower", 43.6426, -79.3871, "isp"), ("皇家安大略博物館|Royal Ontario Museum", 43.6677, -79.3948, "isp"), ("聖羅倫斯市場|St. Lawrence Market|St Lawrence Market", 43.6487, -79.3716, "sp"), ("尼加拉瀑布|Niagara Falls|Horseshoe Falls", 43.0790, -79.0780, "isp"),
    ("班夫纜車|Banff Gondola", 51.1484, -115.5560, "s"), ("班夫溫泉飯店|班夫溫泉酒店|Banff Springs", 51.1645, -115.5617, "isp"), ("露易絲湖|Lake Louise", 51.4166, -116.2177, "isp"), ("夢蓮湖|Moraine Lake", 51.3260, -116.1830, "isp"),
    ("帝國大廈|Empire State Building", 40.7484, -73.9857, "isp"), ("大都會博物館|大都會藝術博物館|Metropolitan Museum of Art", 40.7794, -73.9634, "isp"), ("自由女神像|Statue of Liberty", 40.6892, -74.0445, "is"), ("Katz", 40.7223, -73.9874, "s"), ("格里斐斯天文台|格里菲斯天文台|葛瑞菲斯天文台|Griffith Observatory", 34.1184, -118.3004, "isp"), ("好萊塢環球影城|Universal Studios Hollywood", 34.1380, -118.3553, "isp"), ("加州迪士尼樂園|迪士尼樂園|Disneyland", 33.8121, -117.9190, "isp"),
    ("金門大橋|Golden Gate Bridge", 37.8080, -122.4752, "s"), ("惡魔島|Alcatraz", 37.8266, -122.4230, "isp"), ("球體劇場|Sphere", 36.1212, -115.1621, "is"), ("黑幫博物館|Mob Museum", 36.1728, -115.1413, "isp"), ("馬瑟觀景點|Mather Point", 36.0616, -112.1079, "s"), ("鑽石頭山|Diamond Head", 21.2620, -157.8060, "is"), ("畢夏普博物館|Bishop Museum", 21.3335, -157.8706, "isp"), ("太空針塔|太空針|Space Needle", 47.6205, -122.3493, "isp"), ("派克市場|Pike Place Market", 47.6095, -122.3417, "is"),
    # 門檻放寬才收到的
    ("漢江遊覽船", 37.5258, 126.9385, "s"), ("海雲台遊覽船", 35.1585, 129.1710, "s"), ("馬羅島遊覽船", 33.2074, 126.2905, "s"), ("樹木園路夜市", 33.4702, 126.4880, "s"), ("머니박스 부산역", 35.1158, 129.0392, "s"),
    # 試搜補上的
    ("等等力溪谷", 35.6046, 139.6460, "s"), ("名港水族館", 35.0909, 136.8783, "s"), ("富士山五合目", 35.3945, 138.7331, "s"), ("琉球玻璃", 26.0977, 127.6772, "s"), ("怪獸大廈", 22.2842, 114.2125, "s"), ("愛情橋", 16.0630, 108.2301, "s"), ("雀鳥公園", 3.1436, 101.6889, "s"), ("三十六古街", 21.0346, 105.8533, "s"), ("花神殿", 10.3689, 123.8733, "s"),
    # 墨爾本、洛杉磯、舊金山近郊（介紹還沒抓，抓好再補 i）
    ("普芬比利蒸汽火車|Puffing Billy", -37.9090, 145.3550, "sp"), ("天高觀景台|SkyHigh", -37.8272, 145.3530, "sp"), ("大洋路紀念拱門|Memorial Arch", -38.4719, 144.0447, "sp"), ("厄斯金瀑布|Erskine Falls", -38.5069, 143.9134, "sp"), ("半島溫泉", -38.4069, 144.8429, "s"), ("亞瑟王座纜車", -38.3447, 144.9522, "s"),
    ("蓋蒂別墅|Getty Villa", 34.0460, -118.5652, "sp"), ("馬里布碼頭|Malibu Pier", 34.0366, -118.6762, "sp"), ("瑪麗皇后號|Queen Mary", 33.7527, -118.1902, "sp"), ("太平洋水族館|Aquarium of the Pacific", 33.7622, -118.1970, "sp"), ("穆爾紅木森林", 37.8970, -122.5782, "s"), ("蘇薩利托", 37.8591, -122.4853, "s"),
    ("列儂牆", 50.0862, 14.4068, "s"), ("羅德歐大道", 34.0694, -118.4030, "s"),
    # 二線城市試搜後補的
    ("黃色南瓜", 34.4464, 133.9959, "s"), ("天使之路", 34.4781, 134.1886, "s"), ("唐人墓", 24.3657, 124.1133, "s"), ("舊三笠", 36.3731, 138.6262, "s"), ("束草海灘", 38.1907, 128.6035, "s"), ("祖父祖母石", 9.4519, 100.0396, "s"), ("甲米鎮夜市", 8.0633, 98.9163, "s"),
    # 華欣、帕岸島、濤島、下灘、安曇野、格林諾奇（介紹還沒抓，抓好再補 i）
    ("華欣火車站", 12.5674, 99.9547, "s"), ("蟬市集|Cicada Market", 12.5345, 99.9659, "sp"), ("考塔基", 12.5160, 99.9815, "s"), ("愛與希望之宮|Mrigadayavan", 12.6986, 99.9632, "sp"), ("聖托里尼|Santorini Park", 12.8313, 99.9332, "sp"), ("萬蒙空寺", 12.5531, 99.8247, "s"), ("拉差帕克公園|Rajabhakti", 12.5016, 99.9652, "sp"),
    ("哈林海灘", 9.6765, 100.0673, "s"), ("帕恩瀑布", 9.7352, 100.0122, "s"), ("南園島|Nang Yuan", 10.1180, 99.8140, "sp"), ("約翰蘇萬觀景台|John-Suwan", 10.0602, 99.8294, "sp"), ("自由海灘|Freedom Beach", 7.8750, 98.2750, "s"),
    ("下灘車站", 33.6552, 132.5893, "s"), ("大王山葵農場", 36.3387, 137.9095, "s"), ("穗高神社", 36.3387, 137.8846, "s"), ("格林諾奇", -44.8516, 168.3814, "s"),
    # 熱門旅遊地試搜後補的
    ("花穹", 1.2845, 103.8648, "s"), ("杜莎夫人蠟像館", 22.2712, 114.1497, "s"), ("Grand Hyatt Incheon", 37.4405, 126.4575, "s"), ("淺草花屋敷", 35.7153, 139.7947, "s"),
    ("Da Nerbone", 43.7765, 11.2535, "s"), ("Heng Kee Curry", 1.2852, 103.8459, "s"), ("大三巴胡椒餅", 22.1941, 113.5411, "s"), ("權記骨粥", 22.2004, 113.5374, "s"),
    ("澳洲牛奶公司", 22.3046, 114.1706, "s"), ("義順牛奶公司|Yee Shun", 22.3045, 114.1712, "s"),
    ("箱根海賊船", 35.2374, 138.9947, "s"), ("相生之手", 36.0767, 129.5699, "s"), ("清萊夜市", 19.9049, 99.8332, "s"), ("老鷹廣場", 6.3084, 99.8520, "s"), ("鋼鐵清真寺", 2.9192, 101.6812, "s"), ("馬尼拉大教堂", 14.5917, 120.9734, "s"), ("聖奧古斯丁教堂", 14.5889, 120.9753, "s"), ("十二使徒岩", -38.6606, 143.1052, "s"), ("睡美人城堡", 48.8731, 2.7761, "s"), ("大峽谷火車", 36.0568, -112.1366, "s"),
]
# 英文介面的介紹。
ENGLISH = [("Taipei 101", 25.0339, 121.5645), ("National Palace Museum", 25.1024, 121.5485), ("Shilin Night Market", 25.0880, 121.5241), ("Tokyo Tower", 35.6586, 139.7454), ("Senso-ji", 35.7148, 139.7967),
           ("Kiyomizu-dera", 34.9949, 135.7850), ("Osaka Castle", 34.6873, 135.5262), ("Gyeongbokgung", 37.5796, 126.9770), ("Wat Arun", 13.7437, 100.4889), ("Merlion Park", 1.2868, 103.8545)]


def cells_near(lat, lon):
    return [f"{math.floor(lat * 20) + y}_{math.floor(lon * 20) + x}" for y in (-1, 0, 1) for x in (-1, 0, 1)]


def read_cells(folder, lat, lon):
    for cell in cells_near(lat, lon):
        path = pathlib.Path(folder) / f"{cell}.json"
        if path.exists():
            yield from json.loads(path.read_text())


def in_info(names, lat, lon, language="zh-Hant", folder="info"):
    names = {v for n in names.split("|") for v in (gen_info.plain(n), gen_info.core(gen_info.plain(n)))}
    return any(language in e["t"] and names & {gen_info.plain(n) for n in e["n"]} and gen_info.meters((lat, lon), e["p"]) <= e["r"]
               for e in read_cells(folder, lat, lon))


def in_shops(names, lat, lon, folder="shops"):
    names = [gen_info.plain(n) for n in names.split("|")]
    return any(gen_info.meters((lat, lon), s[1:3]) <= 1500 and any(n in gen_info.plain(s[0] + (s[7] if len(s) > 7 else "")) for n in names)
               for s in read_cells(folder, lat, lon))


def in_places(names, lat, lon, places):
    names = [gen_info.plain(n) for n in names.split("|")]
    return any(abs(p[1] - lat) < 0.03 and gen_info.meters((lat, lon), p[1:3]) <= 2000 and any(n in gen_info.plain(p[0]) for n in names) for p in places)


def covers(box, lat, lon):
    return box[0] <= lat <= box[2] and box[1] <= lon <= box[3]


def before(path):
    """git 裡的上一版；沒有就 None。"""
    result = subprocess.run(["git", "show", f"HEAD:{path}"], capture_output=True)
    return json.loads(result.stdout) if result.returncode == 0 else None


# 有介紹還不夠，也要標了種類（k）、搜尋列得出來的：2026-12-25 發現大英博物館、凱旋門都只有介紹。
LISTED = [   # gen_info.py 的 LISTED 抽查
    ("薩赫酒店", 48.2042, 16.3697),
    ("百樂宮酒店", 36.1120, -115.1753),
    ("表參道Hills", 35.66725, 139.70874),
    ("甘川文化村", 35.0975, 129.00917),
    ("大館", 22.28126, 114.15404),
    ("愛雍·烏節", 1.30444, 103.832),
    ("澳門巴黎人", 22.14368, 113.56072),
    ("范五老街", 10.76847, 106.69278),
    ("大英博物館", 51.51944, -0.12694),
    ("打狗英國領事館及官邸", 22.61888, 120.2669),
    ("二二八和平紀念公園", 25.04222, 121.515),
    ("倫敦塔橋", 51.50556, -0.07528),
    ("巴黎凱旋門", 48.87378, 2.29504),
    ("帝國大廈", 40.74833, -73.98556),
    ("大都會藝術博物館", 40.77944, -73.96333),
    ("金門大橋", 37.81972, -122.47861),
    ("邦代海灘", -33.89111, 151.27417),
    ("秋葉原", 35.69833, 139.77306),
    ("彩虹大橋", 35.63639, 139.76361),
    ("道頓堀", 34.66861, 135.50139),
    ("布魯克林大橋", 40.70567, -73.99633),
]


def check_info():
    bad = [f"沒有「{l[0]}」的介紹" for l in LANDMARKS if "i" in l[3] and not in_info(*l[:3])]
    bad += [f"沒有「{name}」的英文介紹" for name, lat, lon in ENGLISH if not in_info(name, lat, lon, "en")]
    bad += [f"搜尋列不出「{name}」" for name, lat, lon in LISTED
            if not any(name == i["n"][0] and i.get("k") for i in read_cells("info", lat, lon))]
    new, old = json.loads(pathlib.Path("info/index.json").read_text()), before("info/index.json")
    bad += [f"來源 {s} 沒有出處文字" for s in ("tad", "wiki") if not new["sources"].get(s)]
    if old and len(new["cells"]) < len(old["cells"]) * 0.9:
        bad.append(f"有介紹的格子從 {len(old['cells'])} 變成 {len(new['cells'])}")
    return bad


def check_shops():
    bad = [f"沒有「{l[0]}」" for l in LANDMARKS if "s" in l[3] and not in_shops(*l[:3])]
    new, old = json.loads(pathlib.Path("shops/index.json").read_text()), before("shops/index.json")

    def total(index, box):
        return sum(n for cell, n in index["cells"].items() for y, x in [map(int, cell.split("_"))]
                   if covers(box, (y + 0.5) / 20, (x + 0.5) / 20))
    for area in (old or {}).get("areas", []):
        was, now = total(old, area["bbox"]), total(new, area["bbox"])
        if now < was * LOST:
            bad.append(f"{area['id']} 從 {was} 家變成 {now} 家")
    return bad


def check_places(folder):
    """每個地區分開看；回傳 {檔案: [問題]}。"""
    bad = {}
    for path in sorted(pathlib.Path(folder).glob("*.json")):
        if path.name == "index.json":
            continue
        data = json.loads(path.read_text())
        region = data["regions"][0]
        # 有範圍的城市才查；全台灣那幾份只收部分種類。
        problems = [] if region["id"].startswith("taiwan-") else [
            f"沒有「{l[0]}」" for l in LANDMARKS if "p" in l[3] and covers(region["bbox"], *l[1:3]) and not in_places(*l[:3], data["places"])]
        old = before(f"places/{path.name}")
        if old and len(data["places"]) < len(old["places"]) * LOST:
            problems.append(f"從 {len(old['places'])} 筆變成 {len(data['places'])} 筆")
        if problems:
            bad[path] = problems
    return bad


def listing():
    regions = [json.loads(p.read_text()) for p in pathlib.Path("places").glob("*.json") if p.name != "index.json" and not p.name.startswith("taiwan-")]
    for names, lat, lon, wanted in LANDMARKS:
        covering = [d["places"] for d in regions if covers(d["regions"][0]["bbox"], lat, lon)]
        has = ("i" if in_info(names, lat, lon) else "") + ("s" if in_shops(names, lat, lon) else "") + ("p" if covering and all(in_places(names, lat, lon, p) for p in covering) else "")
        print("  " if set(wanted) <= set(has) or (set(wanted) - set(has) == {"p"} and not covering) else "✗ ", names, "要", wanted, "有", has, "" if covering else "（不在城市範圍）")


def main(kind, *options):
    if kind == "--list" or "--list" in options:
        return listing()
    if kind == "places":
        folder = pathlib.Path(options[0])
        bad = check_places(folder)
        for path, problems in bad.items():
            print(f"::error::{path.stem} 這次不換：{'；'.join(problems)}")
            path.unlink()
        if bad:
            (folder / "dropped.txt").write_text("\n".join(p.stem for p in bad) + "\n")
        print("抽查完，拿掉", len(bad), "個地區")
        return None
    bad = {"info": check_info, "shops": check_shops}[kind]()
    for problem in bad:
        print(f"::error::{problem}")
    if bad:
        sys.exit(f"{kind} 抽查沒過（{len(bad)} 個問題），不換")
    print(kind, "抽查通過")
    return None


if __name__ == "__main__":
    main(*sys.argv[1:])
