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
    # 重點商場（來源常漏掉或位置差很遠）
    ("暹羅百麗宮", 13.7464, 100.5347, "s"), ("中央世界", 13.7465, 100.5393, "s"), ("MBK", 13.7447, 100.5300, "s"), ("義安城", 1.3029, 103.8344, "s"), ("柏威年", 3.1490, 101.7131, "s"),
    ("六本木之丘", 35.6605, 139.7295, "s"), ("銀座SIX", 35.6697, 139.7640, "s"), ("新宿伊勢丹", 35.6916, 139.7046, "s"), ("博多運河城", 33.5896, 130.4111, "s"), ("朗豪坊", 22.3181, 114.1687, "s"),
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
    # 2026-12-29 加的城市
    ("普拉多美術館|普拉多博物館|Museo del Prado", 40.4138, -3.6921, "sp"), ("索菲亞王后美術館|蘇菲亞王后藝術中心|Museo Nacional Centro de Arte Reina Sofía", 40.408, -3.6945, "sp"), ("提森美術館|提森博內米薩|Museo Nacional Thyssen-Bornemisza", 40.416, -3.6949, "s"),   # ES madrid
    ("托雷多大教堂|托萊多大教堂|Catedral Primada", 39.8571, -4.0236, "sp"), ("托雷多城堡|阿爾卡薩城堡|Alcázar de Toledo", 39.858, -4.0207, "s"), ("聖胡安皇家修道院|修道院|Monasterio de San Juan de los Reyes", 39.8578, -4.0315, "sp"),   # ES toledo
    ("塞維亞王宮|塞維利亞王宮|Real Alcázar de Sevilla", 37.3831, -5.9902, "sp"), ("塞維亞大教堂|塞維利亞大教堂|Catedral de Sevilla", 37.3858, -5.9931, "s"), ("希拉達塔|吉拉達鐘樓|La Giralda", 37.3862, -5.9925, "sp"),   # ES seville
    ("阿爾罕布拉宮|La Alhambra", 37.1761, -3.5881, "sp"), ("赫內拉利費宮|軒尼洛里菲宮|Generalife", 37.1768, -3.5843, "sp"), ("納薩里宮|阿爾罕布拉宮|Palacios Nazaríes", 37.1772, -3.5898, "s"),   # ES granada
    ("英國人散步大道|盎格魯街|Promenade des Anglais", 43.6947, 7.2602, "s"), ("城堡山|尼斯城堡山|Colline du Château", 43.6954, 7.2797, "sp"), ("薩萊雅市集|尼斯花市|Cours Saleya", 43.6955, 7.2758, "s"),   # FR nice-monaco
    ("富維耶聖母院|富維耶聖母大教堂|Basilique Notre-Dame de Fourvière", 45.7623, 4.8226, "s"), ("聖若望大教堂|里昂主教座堂|Cathédrale Saint-Jean-Baptiste", 45.7607, 4.8272, "s"), ("白萊果廣場|貝勒庫爾廣場|Place Bellecour", 45.7577, 4.8322, "s"),   # FR lyon
    ("史特拉斯堡大教堂|聖母院|Cathédrale Notre-Dame de Strasbourg", 48.5818, 7.7509, "s"), ("小法國|小法蘭西|La Petite France", 48.5808, 7.7412, "s"), ("羅昂宮|博物館|Palais Rohan", 48.5809, 7.7523, "sp"),   # FR strasbourg
    ("小威尼斯|科瑪小威尼斯|La Petite Venise", 48.0742, 7.3594, "sp"), ("菲斯特之屋|霍爾的移動城堡|Maison Pfister", 48.0771, 7.3577, "s"), ("恩特林登博物館|菩提樹下博物館|Musée Unterlinden", 48.0797, 7.3557, "sp"),   # FR colmar
    ("聖米歇爾山修道院|聖米歇爾山|Abbaye du Mont-Saint-Michel", 48.636, -1.5115, "sp"), ("聖米歇爾山|天空之城|Le Mont-Saint-Michel", 48.6355, -1.5105, "sp"), ("聖米歇爾山水壩|拍照點|Barrage du Mont-Saint-Michel", 48.6175, -1.5112, "s"),   # FR mont-saint-michel
    ("拿坡里考古博物館|那不勒斯考古博物館|Museo Archeologico Nazionale di Napoli", 40.8535, 14.2505, "s"), ("Castel dell'Ovo", 40.828, 14.2476, "s"), ("安茹城堡|Castel Nuovo", 40.8385, 14.2526, "sp"),   # IT naples
    ("阿瑪菲大教堂|聖安德烈大教堂|Duomo di Amalfi", 40.6343, 14.603, "sp"), ("魯弗洛別墅|拉維洛|Villa Rufolo", 40.6489, 14.6116, "sp"), ("辛布洛內別墅|拉維洛|Villa Cimbrone", 40.644, 14.611, "sp"),   # IT amalfi
    ("愛丁堡城堡|Edinburgh Castle", 55.9486, -3.1999, "sp"), ("荷里路德宮|Palace of Holyroodhouse", 55.9527, -3.1723, "sp"), ("亞瑟王座|Arthur's Seat", 55.9441, -3.1618, "sp"),   # GB edinburgh
    ("老特拉福德球場|曼聯主場|Old Trafford", 53.4631, -2.2913, "sp"), ("曼聯博物館|老特拉福德|Manchester United Museum & Stadium Tour", 53.4635, -2.2898, "s"), ("伊蒂哈德球場|曼城主場|Etihad Stadium", 53.4831, -2.2004, "s"),   # GB manchester
    ("披頭四故事館|披頭四博物館|The Beatles Story", 53.3993, -2.992, "sp"), ("洞穴俱樂部|披頭四|Cavern Club", 53.4064, -2.9871, "s"), ("皇家亞伯特碼頭|阿爾伯特碼頭|Royal Albert Dock", 53.4003, -2.993, "s"),   # GB liverpool
    ("基督堂學院|哈利波特|Christ Church", 51.7501, -1.256, "sp"), ("博德利圖書館|哈利波特|Bodleian Library", 51.754, -1.2549, "sp"), ("拉德克利夫圖書館|圓形圖書館|Radcliffe Camera", 51.7534, -1.254, "s"),   # GB oxford
    ("國王學院禮拜堂|劍橋大學|King's College Chapel", 52.2048, 0.1165, "sp"), ("國王學院|劍橋大學|King's College", 52.2043, 0.1165, "sp"), ("三一學院|牛頓蘋果樹|Trinity College", 52.207, 0.117, "sp"),   # GB cambridge
    ("羅馬浴場|古羅馬浴場|Roman Baths", 51.3811, -2.3595, "sp"), ("巴斯修道院|大教堂|Bath Abbey", 51.3815, -2.3587, "sp"), ("皇家新月樓|柏捷頓家族|Royal Crescent", 51.3871, -2.3683, "sp"),   # GB bath
    ("布蘭登堡門|布蘭登堡大門|Brandenburger Tor", 52.5163, 13.3777, "sp"), ("德國國會大廈|國會大廈|Reichstagsgebäude", 52.5186, 13.3762, "sp"), ("東邊畫廊|東區畫廊|East Side Gallery", 52.505, 13.4397, "sp"),   # DE berlin
    ("無憂宮|波茨坦|Schloss Sanssouci", 52.4042, 13.0385, "sp"), ("新宮殿|波茨坦|Neues Palais", 52.4014, 13.0159, "s"), ("荷蘭區|波茨坦|Holländisches Viertel", 52.4026, 13.0606, "sp"),   # DE potsdam
    ("羅馬廣場|羅馬貝格廣場|Römerberg", 50.1105, 8.682, "sp"), ("羅馬人之家|法蘭克福市政廳|Römer", 50.1105, 8.6818, "sp"), ("美因塔|觀景台|Main Tower", 50.1125, 8.6722, "sp"),   # DE frankfurt
    ("微縮景觀世界|小人國|Miniatur Wunderland", 53.5438, 9.9888, "sp"), ("易北愛樂廳|音樂廳|Elbphilharmonie", 53.5413, 9.9841, "sp"), ("倉庫城|世界遺產|Speicherstadt", 53.5438, 9.993, "sp"),   # DE hamburg
    ("科隆大教堂|大教堂|Kölner Dom", 50.9413, 6.9583, "sp"), ("霍亨索倫橋|愛情鎖橋|Hohenzollernbrücke", 50.9414, 6.9656, "sp"), ("巧克力博物館|瑞士蓮|Schokoladenmuseum Köln", 50.9321, 6.9643, "s"),   # DE cologne
    ("海德堡城堡|海德堡古堡|Schloss Heidelberg", 49.4106, 8.7156, "s"), ("卡爾特奧多橋|Karl-Theodor-Brücke", 49.4138, 8.7098, "s"), ("哲學家之路|哲學家小徑|Philosophenweg", 49.4155, 8.703, "sp"),   # DE heidelberg
    ("普勒恩萊|小廣場|Plönlein", 49.3751, 10.1794, "sp"), ("德國聖誕博物館|聖誕節博物館|Deutsches Weihnachtsmuseum", 49.3767, 10.1788, "sp"), ("羅騰堡市政廳|市政廳塔|Rathaus Rothenburg", 49.3772, 10.1786, "sp"),   # DE rothenburg
    ("薩爾斯堡要塞|高薩爾斯堡城堡|Festung Hohensalzburg", 47.7951, 13.0471, "sp"), ("米拉貝爾宮|米拉貝爾花園|Schloss Mirabell", 47.8056, 13.0418, "sp"), ("莫札特出生地|莫札特故居|Mozarts Geburtshaus", 47.8, 13.0435, "sp"),   # AT salzburg
    ("哈修塔特|哈爾施塔特|Hallstatt", 47.5622, 13.6493, "sp"), ("哈修塔特市集廣場|市集廣場|Marktplatz Hallstatt", 47.5621, 13.6493, "s"), ("哈修塔特鹽礦|Salzwelten Hallstatt", 47.5614, 13.64, "sp"),   # AT hallstatt
    ("黃金屋頂|金色屋頂|Goldenes Dachl", 47.2686, 11.3933, "sp"), ("因斯布魯克皇宮|霍夫堡皇宮|Hofburg Innsbruck", 47.2691, 11.3944, "s"), ("施華洛世奇水晶世界|水晶世界|Swarovski Kristallwelten", 47.2945, 11.6005, "sp"),   # AT innsbruck
    ("庫倫洛夫城堡|克魯姆洛夫城堡|Státní hrad a zámek Český Krumlov", 48.8128, 14.3152, "sp"), ("城堡塔|彩繪塔|Zámecká věž", 48.8124, 14.3163, "sp"), ("城堡花園|Zámecká zahrada", 48.8111, 14.3092, "s"),   # CZ cesky-krumlov
    ("磨坊溫泉迴廊|溫泉迴廊|Mlýnská kolonáda", 50.2252, 12.882, "s"), ("市集溫泉迴廊|溫泉迴廊|Tržní kolonáda", 50.2228, 12.884, "s"), ("溫泉迴廊|間歇泉|Vřídelní kolonáda", 50.223, 12.8846, "s"),   # CZ karlovy-vary
    ("日內瓦大噴泉|大噴泉|Jet d'Eau", 46.2074, 6.1559, "sp"), ("日內瓦花鐘|Horloge Fleurie", 46.2041, 6.151, "s"), ("聖彼得大教堂|日內瓦大教堂|Cathédrale Saint-Pierre", 46.2011, 6.1485, "sp"),   # CH geneva
    ("伯恩鐘樓|時鐘塔|Zytglogge", 46.9479, 7.4477, "s"), ("熊公園|伯恩熊|Bärenpark", 46.9481, 7.4596, "sp"), ("伯恩大教堂|大教堂|Berner Münster", 46.9472, 7.4513, "sp"),   # CH bern
    ("驚訝洞|鐘乳石洞|Hang Sửng Sốt", 20.8447, 107.0905, "s"), ("天宮洞|鐘乳石洞|Động Thiên Cung", 20.9105, 107.019, "s"), ("木頭洞|鐘乳石洞|Hang Đầu Gỗ", 20.9107, 107.018, "s"),   # VN ha-long
    ("番西邦峰纜車|番西邦|Sun World Fansipan Legend", 22.333, 103.823, "s"), ("番西邦峰|越南最高峰|Fansipan", 22.3033, 103.7751, "s"), ("貓貓村|吉吉村|Bản Cát Cát", 22.33, 103.832, "s"),   # VN sa-pa
    ("長安生態旅遊區|長安名勝|Tràng An", 20.253, 105.918, "sp"), ("陸龍灣|Tam Cốc", 20.216, 105.936, "sp"), ("碧洞寺|碧峒古寺|Chùa Bích Động", 20.218, 105.915, "s"),   # VN ninh-binh
    ("紅沙丘|美奈沙丘|Đồi Cát Bay", 10.948, 108.297, "sp"), ("白沙丘|Bàu Trắng", 11.065, 108.427, "s"), ("仙女溪|仙人溪|Suối Tiên", 10.951, 108.259, "sp"),   # VN mui-ne
    ("桂河大橋|死亡鐵路|สะพานข้ามแม่น้ำแคว", 14.041, 99.5037, "sp"), ("盟軍公墓|戰爭公墓|สุสานทหารสัมพันธมิตรดอนรัก", 14.0316, 99.5255, "s"), ("泰緬鐵路博物館|博物館|ศูนย์รถไฟไทย-พม่า", 14.0318, 99.5243, "sp"),   # TH kanchanaburi
    ("考艾國家公園|國家公園|อุทยานแห่งชาติเขาใหญ่", 14.439, 101.372, "s"), ("黑蘇瓦瀑布|น้ำตกเหวสุวัต", 14.435, 101.415, "s"), ("義大利小鎮|พรีโม พิอาซซ่า", 14.5431, 101.3365, "s"),   # TH khao-yai
    ("拜縣大峽谷|大峽谷|ปาย แคนยอน", 19.3061, 98.4527, "sp"), ("拜縣步行街|ถนนคนเดินปาย", 19.3595, 98.4411, "s"), ("二戰紀念橋|拜縣歷史橋|สะพานประวัติศาสตร์ท่าปาย", 19.2974, 98.4654, "s"),   # TH pai
    ("馬來西亞樂高樂園|樂高樂園|Legoland Malaysia Resort", 1.4276, 103.63, "s"), ("新山城市廣場|購物中心|Johor Bahru City Square", 1.4617, 103.7644, "s"), ("光大購物中心|KOMTAR|Komtar JBCC", 1.463, 103.763, "s"),   # MY johor-bahru
    ("二奶巷|怡保老街|Concubine Lane", 4.5968, 101.0783, "sp"), ("凱利古堡|凱利城堡|Kellie's Castle", 4.4743, 101.0877, "sp"), ("三寶洞|洞穴寺廟|Sam Poh Tong Temple", 4.564, 101.115, "s"),   # MY ipoh
    ("寶樂茶園|BOH茶園|BOH Tea Centre Sungai Palas", 4.516, 101.415, "s"), ("巴拉特茶園|Cameron Valley Tea House", 4.453, 101.369, "sp"), ("苔蘚森林|苔蘚步道|Mossy Forest", 4.524, 101.382, "sp"),   # MY cameron-highlands
    ("大潟湖|Big Lagoon", 11.1496, 119.3203, "s"), ("秘密潟湖|Secret Lagoon", 11.1455, 119.3127, "s"), ("清水島|Shimizu Island", 11.1389, 119.3186, "s"),   # PH el-nido
    ("海濱步道|海鮮燒烤|Puerto Princesa Baywalk", 9.744, 118.73, "s"), ("聖母無玷始胎主教座堂|藍色教堂|Immaculate Conception Cathedral", 9.74, 118.731, "sp"), ("夸特爾廣場|二戰遺址|Plaza Cuartel", 9.7402, 118.7292, "sp"),   # PH puerto-princesa
    ("婆羅浮屠|Candi Borobudur", -7.6079, 110.2038, "s"), ("普蘭巴南|印度教神廟|Candi Prambanan", -7.752, 110.4915, "sp"), ("日惹王宮|日惹皇宮|Keraton Yogyakarta", -7.8053, 110.3642, "s"),   # ID yogyakarta
    ("金邊皇宮|柬埔寨王宮|Royal Palace", 11.5638, 104.9312, "sp"), ("銀閣寺|Silver Pagoda", 11.5622, 104.9316, "s"), ("柬埔寨國家博物館|國家博物館|National Museum of Cambodia", 11.5659, 104.929, "sp"),   # KH phnom-penh
    ("萬代橋|信濃川", 37.9196, 139.051, "sp"), ("朱鷺展覽館|朱鷺展望台|朱鷺メッセ", 37.9258, 139.059, "s"), ("新潟水族館|Marinepia日本海|新潟市水族館マリンピア日本海", 37.9236, 139.0279, "sp"),   # JP niigata
    ("GALA湯澤滑雪場|滑雪場|ガーラ湯沢スキー場", 36.9507, 138.7995, "s"), ("湯澤高原|空中纜車|湯沢高原パノラマパーク", 36.9401, 138.8041, "s"), ("苗場滑雪場|滑雪場|苗場スキー場", 36.7919, 138.7848, "s"),   # JP yuzawa
    ("睡魔之家|睡魔祭|ねぶたの家 ワ・ラッセ", 40.8302, 140.7356, "sp"), ("青森縣觀光物產館|ASPAM|青森県観光物産館アスパム", 40.8296, 140.7409, "s"), ("A-FACTORY|蘋果酒工房", 40.8303, 140.7365, "s"),   # JP aomori
    ("弘前城", 40.608, 140.464, "sp"), ("弘前公園", 40.6075, 140.465, "sp"), ("弘前紅磚倉庫美術館|奈良美智|弘前れんが倉庫美術館", 40.5975, 140.472, "s"),   # JP hirosaki
    ("千秋公園|久保田城", 39.723, 140.123, "sp"), ("秋田市民市場", 39.7155, 140.127, "s"), ("秋田縣立美術館|藤田嗣治|秋田県立美術館", 39.718, 140.121, "sp"),   # JP akita
    ("角館武家屋敷|武家屋敷", 39.599, 140.5615, "sp"), ("青柳家|武家屋敷", 39.6005, 140.5625, "sp"), ("石黑家|武家屋敷|石黒家", 39.6015, 140.5625, "sp"),   # JP kakunodate
    ("永平寺|曹洞宗|大本山永平寺", 36.056, 136.356, "sp"), ("福井縣立恐龍博物館|恐龍博物館|福井県立恐竜博物館", 36.083, 136.5066, "sp"), ("東尋坊", 36.2378, 136.1253, "sp"),   # JP fukui
    ("大塚國際美術館|陶板名畫|大塚国際美術館", 34.2323, 134.6387, "sp"), ("渦之道|鳴門漩渦|渦の道", 34.2377, 134.643, "sp"), ("鳴門公園|鳴門漩渦", 34.236, 134.642, "sp"),   # JP tokushima
    ("高知城|現存天守", 33.5607, 133.5315, "sp"), ("弘人市場|廣目市場|ひろめ市場", 33.5608, 133.5358, "s"), ("坂本龍馬像|桂浜", 33.497, 133.575, "sp"),   # JP kochi
    ("佐賀城|佐賀城本丸歷史館|佐賀城跡", 33.246, 130.302, "sp"), ("祐德稻荷神社|日本三大稻荷|祐徳稲荷神社", 33.0736, 130.108, "s"), ("武雄市圖書館|最美圖書館|武雄市図書館", 33.1891, 130.0236, "s"),   # JP saga
    ("青島神社|鬼之洗衣板", 31.8048, 131.475, "sp"), ("鬼之洗衣板|青島", 31.804, 131.474, "sp"), ("鳳凰休息站|日南海岸|道の駅フェニックス", 31.7691, 131.4786, "sp"),   # JP miyazaki
    ("高千穗峽|高千穂峡", 32.7015, 131.3008, "sp"), ("真名井瀑布|高千穗峽|真名井の滝", 32.7019, 131.301, "s"), ("高千穗神社|夜神樂|高千穂神社", 32.7065, 131.3022, "sp"),   # JP takachiho
    ("綾丸岬|觀景台|あやまる岬", 28.473, 129.718, "sp"), ("土盛海岸", 28.4614, 129.7187, "s"), ("大濱海濱公園|大浜海浜公園", 28.4027, 129.4553, "sp"),   # JP amami
    ("國王公園|植物園|Kings Park", -31.961, 115.833, "sp"), ("伊莉莎白碼頭|Elizabeth Quay", -31.958, 115.857, "sp"), ("天鵝鐘塔|The Bell Tower", -31.959, 115.8583, "sp"),   # AU perth
    ("阿德雷德中央市場|Adelaide Central Market", -34.9296, 138.5975, "s"), ("阿德雷德橢圓球場|Adelaide Oval", -34.9156, 138.5961, "s"), ("阿德雷德植物園|植物園|Adelaide Botanic Garden", -34.9204, 138.6109, "s"),   # AU adelaide
    ("薩拉曼卡市集|薩拉曼卡市場|Salamanca Market", -42.8867, 147.332, "sp"), ("MONA美術館|古今藝術博物館|Mona", -42.8126, 147.261, "sp"), ("威靈頓山|觀景台|Mount Wellington", -42.896, 147.237, "sp"),   # AU hobart
    ("蒂帕帕博物館|紐西蘭國家博物館|Museum of New Zealand Te Papa Tongarewa", -41.2905, 174.7821, "sp"), ("威靈頓纜車|紅色纜車|Wellington Cable Car", -41.2847, 174.7747, "s"), ("維多利亞山|觀景台|Mount Victoria", -41.296, 174.7945, "sp"),   # NZ wellington
    ("瓦納卡之樹|孤獨樹|That Wānaka Tree", -44.6985, 169.118, "sp"), ("瓦納卡湖|Lake Wānaka", -44.6958, 169.1323, "s"), ("迷宮世界|益智世界|Puzzling World", -44.6966, 169.161, "sp"),   # NZ wanaka
    ("好牧羊人教堂|牧羊人教堂|Church of the Good Shepherd", -44.003, 170.482, "sp"), ("蒂卡波湖|特卡波湖|Lake Tekapo", -43.99, 170.49, "sp"), ("暗夜星空計畫|Dark Sky Project", -44.0033, 170.4771, "s"),   # NZ tekapo-mount-cook
    ("蒙特婁聖母院|諾特丹聖母大教堂|Basilique Notre-Dame de Montréal", 45.5045, -73.5561, "s"), ("皇家山公園|皇家山|Parc du Mont-Royal", 45.5016, -73.5932, "s"), ("聖約瑟夫大教堂|聖若瑟聖堂|L'Oratoire Saint-Joseph du Mont-Royal", 45.492, -73.617, "s"),   # CA montreal
    ("達夫林平台|觀景台|Terrasse Dufferin", 46.8118, -71.2043, "s"), ("小香普蘭街|小尚普蘭區|Quartier Petit Champlain", 46.8115, -71.203, "s"), ("魁北克城堡|Citadelle de Québec", 46.8084, -71.2108, "s"),   # CA quebec-city
    ("布查特花園|布查花園|The Butchart Gardens", 48.5636, -123.4706, "sp"), ("卑詩省議會大廈|省議會|British Columbia Parliament Buildings", 48.4194, -123.3703, "s"), ("皇家卑詩博物館|博物館|Royal BC Museum", 48.4198, -123.3676, "sp"),   # CA victoria-bc
    ("托利松保護區|Torrey Pines State Natural Reserve", 32.9209, -117.2515, "s"), ("拉斯美洲Outlet|Outlet|Las Americas Premium Outlets", 32.5433, -117.0384, "sp"), ("聖地牙哥動物園|San Diego Zoo", 32.736, -117.151, "sp"),   # US san-diego
    ("自由之路|自由步道|Freedom Trail", 42.3554, -71.064, "s"), ("波士頓公園|波士頓公共綠地|Boston Common", 42.355, -71.0656, "sp"), ("波士頓公共花園|天鵝船|Boston Public Garden", 42.3541, -71.07, "sp"),   # US boston
    ("The White House", 38.8977, -77.0365, "s"), ("美國國會大廈|國會大廈|United States Capitol", 38.8899, -77.0091, "sp"), ("林肯紀念堂|Lincoln Memorial", 38.8893, -77.0502, "sp"),   # US washington-dc
    ("大豆子|Cloud Gate", 41.8827, -87.6233, "s"), ("千禧公園|Millennium Park", 41.8826, -87.6226, "sp"), ("芝加哥藝術博物館|芝加哥美術館|Art Institute of Chicago", 41.8796, -87.6237, "sp"),   # US chicago
    ("自由鐘|Liberty Bell", 39.9496, -75.1503, "sp"), ("獨立廳|獨立宮|Independence Hall", 39.9489, -75.15, "sp"), ("費城美術館|費城藝術博物館|Philadelphia Museum of Art", 39.9656, -75.181, "sp"),   # US philadelphia
    ("神奇王國|迪士尼世界|Magic Kingdom Park", 28.4177, -81.5812, "s"), ("未來世界|艾波卡特|EPCOT", 28.371, -81.55, "sp"), ("迪士尼好萊塢影城|星際大戰|Disney's Hollywood Studios", 28.3575, -81.5583, "sp"),   # US orlando
    ("哈雷阿卡拉國家公園|Haleakalā National Park", 20.7204, -156.1552, "s"), ("哈納公路|天堂之路|Road to Hana", 20.8628, -156.1472, "s"), ("伊奧谷|伊奧山谷|ʻĪao Valley State Monument", 20.8809, -156.5452, "sp"),   # US maui
    ("貝倫塔|世界遺產|Torre de Belém", 38.6916, -9.216, "sp"), ("傑羅尼莫斯修道院|熱羅尼莫斯修道院|Mosteiro dos Jerónimos", 38.6979, -9.2068, "sp"), ("發現者紀念碑|大航海紀念碑|Padrão dos Descobrimentos", 38.6936, -9.2057, "sp"),   # PT lisbon
    ("萊羅書店|哈利波特書店|Livraria Lello", 41.1469, -8.6148, "sp"), ("路易一世大橋|路易斯一世鐵橋|Ponte Dom Luís I", 41.1399, -8.6094, "s"), ("里貝拉|Cais da Ribeira", 41.1406, -8.6128, "s"),   # PT porto
    ("雅典衛城|Ακρόπολη", 37.9715, 23.7261, "sp"), ("帕德嫩神廟|帕特農神廟|Παρθενώνας", 37.9715, 23.7266, "sp"), ("衛城博物館|博物館|Μουσείο Ακρόπολης", 37.9685, 23.7285, "sp"),   # GR athens
    ("伊亞城堡|伊亞夕陽|Oia Castle", 36.4603, 25.3727, "s"), ("伊亞小鎮|Oia", 36.4618, 25.3774, "sp"), ("三鐘教堂|Three Bells of Fira", 36.424, 25.429, "s"),   # GR santorini
    ("匈牙利國會大廈|國會大廈|Országház", 47.5071, 19.0457, "sp"), ("漁人堡|觀景台|Halászbástya", 47.5022, 19.0348, "sp"), ("布達城堡|布達皇宮|Budavári Palota", 47.4962, 19.0396, "sp"),   # HU budapest
    ("布魯塞爾大廣場|黃金大廣場|Grand-Place", 50.8467, 4.3525, "sp"), ("尿尿小童|尿尿小童雕像|Manneken Pis", 50.845, 4.35, "sp"), ("原子塔|原子球塔|Atomium", 50.8949, 4.3415, "sp"),   # BE brussels
    ("布魯日鐘樓|Belfort", 51.2083, 3.2247, "sp"), ("布魯日市集廣場|市集廣場|Markt", 51.2087, 3.2242, "sp"), ("玫瑰堤岸|運河拍照點|Rozenhoedkaai", 51.207, 3.2265, "s"),   # BE bruges
    ("杜布羅夫尼克城牆|古城牆|Gradske zidine", 42.6416, 18.1075, "s"), ("聖勞倫斯堡壘|Tvrđava Lovrijenac", 42.6406, 18.1043, "s"), ("史特拉敦大道|Stradun", 42.6412, 18.109, "sp"),   # HR dubrovnik
    ("聖馬可教堂|彩磚屋頂|Crkva sv. Marka", 45.8164, 15.9736, "s"), ("札格瑞布大教堂|聖母升天大教堂|Katedrala Uznesenja Blažene Djevice Marije", 45.8145, 15.9797, "s"), ("多拉茨市場|紅傘市場|Tržnica Dolac", 45.8142, 15.9775, "s"),   # HR zagreb
    ("戴克里先宮|羅馬皇宮|Dioklecijanova palača", 43.5083, 16.4402, "s"), ("聖多米努斯大教堂|Katedrala sv. Duje", 43.5081, 16.4404, "s"), ("列柱廣場|戴克里先宮|Peristil", 43.5083, 16.44, "sp"),   # HR split
    ("十六湖國家公園|普利特維采湖|Nacionalni park Plitvička jezera", 44.8859, 15.6121, "sp"), ("大瀑布|十六湖|Veliki slap", 44.903, 15.61, "s"),   # HR plitvice
    ("盧比安納城堡|Ljubljanski grad", 46.0489, 14.5085, "s"), ("飛龍橋|Zmajski most", 46.0521, 14.5105, "s"), ("三重橋|Tromostovje", 46.0511, 14.5062, "sp"),   # SI ljubljana
    ("布雷德湖|布萊德湖|Blejsko jezero", 46.364, 14.094, "sp"), ("布雷德島|湖心島|Blejski otok", 46.3622, 14.0903, "s"), ("布雷德城堡|Blejski grad", 46.37, 14.1007, "sp"),   # SI bled
    ("瓦維爾城堡|瓦維爾皇家城堡|Zamek Królewski na Wawelu", 50.054, 19.9354, "sp"), ("瓦維爾主教座堂|大教堂|Katedra Wawelska", 50.0547, 19.9354, "sp"), ("中央集市廣場|中央廣場|Rynek Główny", 50.0617, 19.9373, "sp"),   # PL krakow
    ("奧斯威辛集中營|奧許維茲集中營|Państwowe Muzeum Auschwitz-Birkenau", 50.0267, 19.2035, "s"), ("比克瑙集中營|奧斯威辛二號營|Auschwitz II-Birkenau", 50.0343, 19.181, "sp"),   # PL auschwitz
    ("小美人魚|美人魚雕像|Den lille Havfrue", 55.6929, 12.5993, "s"), ("彩色屋|Nyhavn", 55.6798, 12.5915, "sp"), ("蒂沃利樂園|趣伏里樂園|Tivoli", 55.6737, 12.5681, "sp"),   # DK copenhagen
    ("瓦薩沉船博物館|瓦薩博物館|Vasamuseet", 59.328, 18.0914, "sp"), ("斯堪森|露天博物館|Skansen", 59.3261, 18.1035, "sp"), ("斯德哥爾摩老城|Gamla stan", 59.325, 18.0708, "sp"),   # SE stockholm
    ("維格蘭雕塑公園|維格蘭公園|Vigelandsparken", 59.927, 10.7003, "s"), ("奧斯陸歌劇院|歌劇院|Operahuset", 59.9075, 10.7531, "sp"), ("孟克美術館|MUNCH", 59.9059, 10.755, "sp"),   # NO oslo
    ("布呂根|木屋區|Bryggen", 60.3975, 5.3245, "sp"), ("弗洛伊恩纜車|登山纜車|Fløibanen", 60.3964, 5.3286, "sp"), ("弗洛伊恩山|觀景台|Fløyen", 60.3945, 5.343, "sp"),   # NO bergen
    ("北極大教堂|冰海大教堂|Ishavskatedralen", 69.6481, 18.9875, "s"), ("特羅姆瑟纜車|Fjellheisen", 69.641, 18.985, "s"), ("極地博物館|水族館|Polaria", 69.6437, 18.948, "sp"),   # NO tromso
    ("赫爾辛基大教堂|白教堂|Helsingin tuomiokirkko", 60.1704, 24.9522, "sp"), ("岩石教堂|Temppeliaukion kirkko", 60.173, 24.9252, "sp"), ("芬蘭堡|海上要塞|Suomenlinna", 60.1454, 24.9881, "sp"),   # FI helsinki
    ("聖誕老人村|北極圈|Santa Claus Village", 66.5436, 25.8473, "sp"), ("聖誕老人辦公室|聖誕老人|Santa Claus Office", 66.5434, 25.8475, "sp"), ("聖誕老人郵局|明信片|Santa Claus Main Post Office", 66.5437, 25.8468, "s"),   # FI rovaniemi
    ("哈爾格林姆教堂|管風琴教堂|Hallgrímskirkja", 64.1417, -21.9266, "s"), ("哈帕音樂廳|音樂廳|Harpa", 64.1504, -21.9325, "s"), ("太陽航海者|維京船雕塑|Sólfar", 64.1476, -21.9223, "s"),   # IS reykjavik
    ("藍湖溫泉|Bláa Lónið", 63.8804, -22.4495, "s"),   # IS blue-lagoon
    ("黃金瀑布|Gullfoss", 64.3271, -20.1199, "sp"), ("間歇泉|史托克間歇泉|Geysir", 64.3127, -20.3007, "sp"), ("辛格維利爾國家公園|國家公園|Þingvellir", 64.2559, -21.1295, "sp"),   # IS golden-circle
    ("哈里發塔|杜拜塔|Burj Khalifa", 25.1972, 55.2744, "sp"), ("杜拜購物中心|杜拜mall|The Dubai Mall", 25.1975, 55.279, "s"), ("杜拜噴泉|The Dubai Fountain", 25.1953, 55.275, "s"),   # AE dubai
    ("謝赫扎耶德大清真寺|大清真寺|Sheikh Zayed Grand Mosque", 24.4128, 54.475, "sp"), ("阿布達比羅浮宮|羅浮宮|Louvre Abu Dhabi", 24.5337, 54.3983, "sp"), ("總統府|國家宮殿|Qasr Al Watan", 24.4625, 54.305, "sp"),   # AE abu-dhabi
    ("馬列魚市場|魚市場|Malé Fish Market", 4.1778, 73.5075, "s"), ("馬列傳統市場|Malé Local Market", 4.1775, 73.5082, "s"), ("古清真寺|珊瑚清真寺|Hukuru Miskiy", 4.178, 73.5123, "s"),   # MV maldives
    ("大佛塔|Pha That Luang", 17.9764, 102.6368, "s"), ("凱旋門|勝利門|Patuxai", 17.9705, 102.6186, "sp"), ("西薩格寺|沙格庫寺|Wat Si Saket", 17.9634, 102.6117, "s"),   # LA vientiane
    ("香通寺|生命之樹|Wat Xieng Thong", 19.8977, 102.1433, "sp"), ("普西山|Phousi Hill", 19.8901, 102.1376, "sp"), ("關西瀑布|光西瀑布|Kuang Si Falls", 19.749, 101.993, "sp"),   # LA luang-prabang
    # 2026-12-30 加的地區
    ("瑪雅灣|Maya Bay", 7.6766, 98.7663, "s"),
    ("蘭塔島老城|Lanta Old Town", 7.5314, 99.0943, "s"),
    ("孤獨海灘|Lonely Beach", 12.0047, 102.2951, "s"),
    ("月牙灣", 12.5549, 101.4509, "s"),
    ("順化皇城|Imperial City of Hue", 16.4695, 107.5774, "s"),
    ("啟定皇陵", 16.3987, 107.59, "s"),
    ("天姥寺", 16.4531, 107.5449, "s"),
    ("棉堡|Pamukkale", 37.9236, 29.1223, "s"),
    ("希拉波利斯|Hierapolis", 37.9249, 29.1232, "s"),
    ("以弗所|Ephesus Ancient City", 37.9409, 27.3415, "s"),
    ("塞爾蘇斯圖書館", 37.9391, 27.3407, "s"),
    ("巨石陣|Stonehenge", 51.1789, -1.8262, "s"),
    ("水上伯頓|Bourton-on-the-Water", 51.886, -1.759, "s"),
    ("拜伯里|Bibury", 51.759, -1.8338, "s"),
    ("約克大教堂|York Minster", 53.9623, -1.0819, "s"),
    ("肉舖街|The Shambles", 53.9593, -1.08, "s"),
    ("羊角村|Giethoorn", 52.7397, 6.0775, "s"),
    ("西庸城堡|Chillon Castle", 46.4142, 6.9277, "s"),
    ("馬蹄灣|Horseshoe Bend", 36.8791, -111.5104, "s"),
    ("羚羊峽谷|Antelope Canyon", 36.862, -111.3744, "s"),
    ("惠斯勒村|Whistler Village", 50.1144, -122.9558, "s"),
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
