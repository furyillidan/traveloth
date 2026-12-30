"""2026-12-30 加的 14 個地區：重點景點（名字的各種寫法、種類、中文叫法、座標）。

座標取自 Overture 或 Wikidata（CC0）；第一個寫法是來源沒有這個地方時顯示的名字。格式跟 shops_cities.py 的 CITIES 一樣。
"""

CITIES = {
    "TH": [
        # koh-phi-phi
        ("Maya Bay|Maya Beach|อ่าวมาหยา", "sight", "瑪雅灣 瑪雅海灘 海灘 皮皮島", 7.6766, 98.7663),
        ("Phi Phi View ?point( 1| 2)?|Koh Phi Phi View ?point|จุดชมวิวเกาะพีพี", "sight", "皮皮島觀景台 觀景台", 7.7441, 98.7774),
        ("Monkey Beach|หาดลิง", "sight", "猴子海灘 海灘", 7.7432, 98.7616),
        ("Loh Dalum( Bay| Beach)?|Ao Loh Dalum|อ่าวโละดาลัม", "sight", "羅達拉姆灣 海灘", 7.7403, 98.7703),
        ("Ton ?sai( Pier| Bay)|Phi Phi (Don )?Pier|Ton Sai Pier|ท่าเรือเกาะพีพี", "sight", "通賽碼頭 皮皮島碼頭", 7.7374, 98.7707),
        ("Bamboo Island|Bamboo Island|Ko(h)? ?(Mai )?Phai|เกาะไผ่", "sight", "竹子島 海灘", 7.8167, 98.7955),
        ("Koh Phi Phi|(Koh|Ko) Phi ?Phi( Don)?|Phi ?Phi Islands?|เกาะพีพี(ดอน)?", "sight", "皮皮島 大皮皮島 PP島", 7.7443, 98.7811),
        # koh-lanta
        ("Lanta Old Town|Ko(h)? Lanta Old Town|เมืองเก่าลันตา", "sight", "蘭塔島老城 蘭塔老街", 7.5314, 99.0943),
        ("Klong Dao Beach|Khlong Dao Beach|หาดคลองดาว", "sight", "孔道海灘 海灘", 7.6348, 99.0309),
        ("Long Beach Koh Lanta|(Long Beach|Phra Ae Beach)( Koh Lanta)?|หาดพระแอะ", "sight", "蘭塔長灘 海灘", 7.6081, 99.0334),
        ("Kantiang Bay|Kantiang Beach|หาดกันเตียง", "sight", "甘天灣 海灘", 7.4933, 99.0759),
        ("Koh Lanta|(Koh|Ko) Lanta( Yai)?|เกาะลันตา(ใหญ่)?", "sight", "蘭塔島 大蘭塔島", 7.6556, 99.0419),
        # koh-chang
        ("White Sand Beach|หาดทรายขาว", "sight", "白沙灘 海灘 象島白沙灘", 12.1064, 102.2711),
        ("Lonely Beach|หาดท่าน้ำ", "sight", "孤獨海灘 海灘", 12.0047, 102.2951),
        ("Klong Prao Beach|หาดคลองพร้าว", "sight", "孔拋海灘 海灘", 12.0613, 102.2876),
        ("Kai ?Bae Beach|หาดไก่แบ้", "sight", "凱貝海灘 海灘", 12.0328, 102.2908),
        ("Kai ?Bae View ?point|จุดชมวิวไก่แบ้", "sight", "凱貝觀景台 觀景台", 12.0206, 102.2919),
        ("Klong Plu Waterfall|Khlong Phlu Waterfall|น้ำตกคลองพลู", "sight", "孔普魯瀑布 瀑布", 12.0631, 102.3116),
        # koh-samet
        ("Ao Phai( Beach)?|อ่าวไผ่", "sight", "派灣 海灘", 12.5642, 101.4576),
        ("Ao Wong ?duean( Beach)?|Ao Wong Duan( Beach)?|อ่าววงเดือน", "sight", "月牙灣 海灘", 12.5549, 101.4509),
        ("Koh Samet|(Koh|Ko) Samet|เกาะเสม็ด", "sight", "沙美島", 12.5678, 101.4547),
    ],
    "VN": [
        # hue
        ("Đại Nội Huế|Đại [Nn]ội( Huế)?|Imperial City( of Hu[ếe]| Hue)?|Hoàng [Tt]hành Huế|Hue Imperial City|Kinh thành Huế", "sight", "順化皇城 順化古都 紫禁城 京城", 16.4695, 107.5774),
        ("Lăng (Vua )?Khải Định|Khai Dinh Tomb|Tomb of Khai Dinh|Khai Dinh King.?s Tomb", "sight", "啟定皇陵 啟定陵", 16.3987, 107.59),
        ("Lăng (Vua )?Minh Mạng|Minh Mang Tomb|Tomb of Minh Mang", "sight", "明命皇陵 明命陵", 16.3876, 107.5704),
        ("Lăng (Vua )?Tự Đức|Tu Duc Tomb|Tomb of Tu Duc", "sight", "嗣德皇陵 嗣德陵", 16.4318, 107.5667),
        ("Chùa Thiên Mụ|Thien Mu Pagoda|Thiên Mụ Pagoda", "temple", "天姥寺", 16.4531, 107.5449),
        ("Chợ Đông Ba|Dong Ba Market", "market", "東巴市場", 16.4725, 107.5886),
        ("Cầu Trường Tiền|Cầu Tràng Tiền|Truong Tien Bridge|Trang Tien Bridge", "sight", "長錢橋", 16.4677, 107.5902),
        ("Bảo tàng Cổ vật Cung đình Huế|Hue Royal Antiquities Museum|Museum of Royal Antiquities|Bảo Tàng Mỹ Thuật Cung Đình Huế", "sight", "順化宮廷古物博物館 博物館", 16.4713, 107.5819),
        ("Đồi Vọng Cảnh|Vong Canh Hill", "sight", "望景山 觀景台", 16.4287, 107.5643),
        ("Quốc Học Huế|Quốc Học.{0,8}Huế|Trường THPT Chuyên Quốc Học.*|Quoc Hoc.*", "sight", "國學高中 順化國學", 16.4558, 107.585),
        ("Phố đi bộ Huế|Phố đi bộ.*|Hue Walking Street|Hu[ếe] Walking Street", "sight", "順化步行街 步行街", 16.4703, 107.5948),
        ("Hồ Thủy Tiên|Hồ Thủy Tiên|Thuy Tien Lake.*|Công viên nước Hồ Thủy Tiên|Hue Abandoned Water ?park", "sight", "水仙湖 廢棄水上樂園", 16.4079, 107.5785),
        ("Chùa Từ Hiếu|Tu Hieu Pagoda|Từ Hiếu Pagoda", "temple", "慈孝寺 一行禪師", 16.4389, 107.5721),
        ("Điện Hòn Chén|Hon Chen Temple", "temple", "玉盞殿", 16.4201, 107.5621),
    ],
    "TR": [
        # pamukkale
        ("Pamukkale( Traver?te?n.*)?|Pamukkale Thermal Pools|Pamukkale Cotton Castle|Pamukkale Travertines", "sight", "棉堡 白色石灰棚 溫泉池 帕木克卡萊", 37.9236, 29.1223),
        ("Ken's Tours|Hierapolis( Antik Kenti| Ancient City)?|Hierapolis.{0,14}(Kent|City).*", "sight", "希拉波利斯 赫拉波利斯 古城遺址", 37.9299, 29.1256),
        ("Hierapolis (Antik )?Tiyatro(su)?|Hierapolis (Ancient )?Theat(er|re)", "sight", "希拉波利斯古劇場 古劇場", 37.9261, 29.1256),
        ("Cleopatra.{0,16}(Pool|Havuzu?).*|Kleopatra.{0,16}(Havuzu?|Pool).*|Antique Pool|Antik Havuz|Pamukkale Antik Havuz", "sight", "克麗奧佩脫拉溫泉 埃及艷后溫泉 古溫泉池", 37.9261, 29.1255),
        ("Laodikeia.*|Laodicea.*", "sight", "勞迪西亞古城 老底嘉", 37.8358, 29.1075),
        ("Karahayıt Kırmızı Su|Karahayıt.{0,12}(Kırmızı Su|Red Springs?)|Kırmızı Su( Karahayıt)?|Red Springs", "sight", "紅泉 卡拉哈耶特 溫泉", 37.9676, 29.1026),
        ("Forum Çamlık.*", "mall", "Forum商場 代尼茲利購物中心", 37.7537, 29.0897),
        # ephesus
        ("Ken's Tours|Efes( Antik Kenti| Ören Yeri| Harabeleri)?|Ephesus( Ancient City| Archaeological Site)?|Ancient City of Ephesus", "sight", "以弗所 以弗所古城 艾菲索斯 遺址", 37.9409, 27.3415),
        ("Library of Celsus|Celsus (Library|Kütüphanesi)|Library of Celsus", "sight", "塞爾蘇斯圖書館 塞爾瑟斯圖書館", 37.9391, 27.3407),
        ("Ephesus Theatre|Efes (Antik )?Tiyatro(su)?|Ephesus (Ancient )?Theat(er|re)", "sight", "以弗所大劇場 古劇場", 37.941, 27.3427),
        ("House of Virgin Mary|Meryem ?[Aa]na( Evi)?|House of (the )?Virgin Mary|Virgin Mary House", "temple", "聖母瑪利亞之家 聖母之家", 37.9118, 27.334),
        ("Efes (Müzesi|Arkeoloji Müzesi)|Ephesus (Archaeological )?Museum", "sight", "以弗所博物館 博物館", 37.949, 27.3679),
        ("Temple of Artemis|Artemis (Tapınağı|Temple)|Temple of Artemis", "sight", "阿耳忒彌斯神廟 月神廟", 37.9497, 27.3639),
        ("Basilica of Saint John|St\\.? Jean (Kilisesi|Bazilikası|Anıtı)|(St\\.?|Saint) John.{0,4} Basilica|Basilica of (St\\.?|Saint) John.*|Aziz Yuhanna.*", "temple", "聖約翰大教堂 教堂", 37.9529, 27.3673),
        ("İsa Bey Cami(i|si)?|Isa Bey Mosque|İsabey Camii", "temple", "伊薩貝清真寺 清真寺", 37.9522, 27.3659),
        ("Şirince|Şirince( Köyü)?|Sirince( Village)?", "sight", "席林傑 希林傑村 小鎮", 37.9414, 27.4331),
        ("Güvercinada( Kalesi)?|Güvercin Adası|Pigeon Island( Castle)?|Guvercinada", "sight", "鴿子島 庫薩達斯城堡", 37.8637, 27.2476),
        ("Kadınlar Denizi|Kadınlar Denizi( Plajı)?|Ladies Beach", "sight", "女士海灘 海灘", 37.8447, 27.2428),
        ("Selçuk Kalesi|Ayasuluk Kalesi|Ayasuluk (Castle|Hill)", "sight", "塞爾丘克城堡 城堡", 37.9553, 27.3679),
    ],
    "GB": [
        # stonehenge
        ("Stonehenge", "sight", "巨石陣 史前巨石陣", 51.1789, -1.8262),
        ("Salisbury Cathedral", "temple", "索爾茲伯里大教堂 索茲斯柏立大教堂 大憲章 教堂", 51.065, -1.7973),
        ("Old Sarum( Castle)?|English Heritage - Old Sarum", "sight", "舊塞勒姆 老薩勒姆 遺址", 51.0932, -1.8048),
        ("Stonehenge Visitor.{0,3} Cent(re|er)", "sight", "巨石陣遊客中心 遊客中心", 51.1843, -1.8574),
        ("Salisbury (Charter )?Market( Place)?|Salisbury Charter Market", "market", "索爾茲伯里市集 市集", 51.0693, -1.7955),
        ("The Salisbury Museum|(The )?Salisbury Museum", "sight", "索爾茲伯里博物館 博物館", 51.0644, -1.7997),
        # cotswolds
        ("Bourton-on-the-Water|Bourton[- ]on[- ]the[- ]Water", "sight", "水上伯頓 科茲窩威尼斯 小鎮", 51.886, -1.759),
        ("The Model Village|(The )?Model Village|Bourton Model Village", "sight", "模型村 水上伯頓模型村", 51.8832, -1.7554),
        ("Birdland( Park.*)?", "sight", "鳥園 企鵝", 51.8816, -1.754),
        ("Cotswold Motoring Museum.*", "sight", "科茲窩汽車博物館 博物館", 51.8847, -1.7587),
        ("Arlington Row.*", "sight", "阿靈頓排屋 拜伯里", 51.7585, -1.8348),
        ("Bibury( Village)?", "sight", "拜伯里 英國最美村莊 小鎮", 51.759, -1.8338),
        ("Bibury Trout Farm", "sight", "拜伯里鱒魚農場 鱒魚", 51.7605, -1.8359),
        ("Broadway Tower.*", "sight", "百老匯塔 高塔", 52.0242, -1.8358),
        ("St\\.? Edward.?s Church.*", "temple", "聖愛德華教堂 魔戒門 教堂", 51.93, -1.7238),
        ("Chipping Campden( Market Hall)?", "sight", "奇平坎登 小鎮", 52.054, -1.773),
        ("Hidcote( Manor Garden)?|National Trust - Hidcote.*", "sight", "希德寇特花園 花園", 52.084, -1.745),
        ("Lower Slaughter", "sight", "下斯勞特 小鎮", 51.9012, -1.7611),
        ("Burford", "sight", "伯福德 小鎮", 51.8081, -1.637),
        ("Daylesford Organic.*|Daylesford Farm.*", "food", "戴爾斯福德有機農場 有機農場", 51.929, -1.6423),
        # york
        ("York Minster", "temple", "約克大教堂 約克座堂 教堂", 53.9623, -1.0819),
        ("The Shambles|(The )?Shambles", "sight", "肉舖街 謝姆博街 斜角巷", 53.9593, -1.08),
        ("Shambles Market", "market", "肉舖街市集 市集", 53.9593, -1.0805),
        ("Clifford.?s Tower.*", "sight", "克利福德塔 城堡", 53.9559, -1.08),
        ("National Railway Museum( York)?", "sight", "國家鐵路博物館 鐵道博物館 博物館", 53.9604, -1.0961),
        ("JORVIK Viking Centre|J[OØ]RVIK Viking Cent(re|er)", "sight", "約維克維京中心 維京博物館", 53.9575, -1.0804),
        ("York City Walls|Bar Walls", "sight", "約克城牆 古城牆", 53.9584, -1.0906),
        ("York Castle Museum", "sight", "約克城堡博物館 博物館", 53.9553, -1.0784),
        ("Bettys York|Bettys( Cafe| Café)?( Tea ?[Rr]ooms?)?.*", "cafe", "貝蒂茶館 下午茶", 53.9601, -1.0842),
        ("The Shop That Must Not Be Named", "gift", "哈利波特商店 魔法商店", 53.959, -1.08),
        ("York.?s Chocolate Story", "sight", "約克巧克力故事館 巧克力博物館", 53.9601, -1.0804),
        ("Museum Gardens|(York )?Museum Gardens", "sight", "博物館花園 花園", 53.9615, -1.0881),
        ("Yorkshire Museum", "sight", "約克郡博物館 博物館", 53.9618, -1.0876),
        ("The York Dungeon|(The )?York Dungeon", "sight", "約克地牢", 53.957, -1.0818),
    ],
    "NL": [
        # giethoorn
        ("Giethoorn", "sight", "羊角村 運河 北方威尼斯", 52.7397, 6.0775),
        ("Museum Giethoorn 't Olde Maat Uus|Museum Giethoorn.*|.*Olde Maat Uus", "sight", "羊角村博物館 博物館", 52.7223, 6.0899),
        ("Museum De Oude Aarde|(Museum )?De Oude Aarde", "sight", "寶石博物館 礦石博物館", 52.7252, 6.0905),
        ("Grand Café Fanfare|Grand Caf[eé] Fanfare|Fanfare", "food", "羊角村Fanfare餐廳", 52.7208, 6.09),
    ],
    "CH": [
        # montreux
        ("Château de Chillon|Ch[aâ]teau de Chillon( .*)?|Chillon Castle|Ch[aâ]teau de Chillon™", "sight", "西庸城堡 石墉古堡 錫永城堡", 46.4142, 6.9277),
        ("Statue of Freddie Mercury|(Statue (de |of )?)?Freddie Mercury( Statue)?|Statue de Freddie.*", "sight", "佛萊迪墨裘瑞雕像 皇后合唱團", 46.4321, 6.9092),
        ("Queen.{0,3}(The )?Studio Experience", "sight", "皇后合唱團錄音室 博物館", 46.4297, 6.9118),
        ("Marché couvert de Montreux|March[ée] (Couvert )?(de )?Montreux|Marché couvert", "market", "蒙特勒市集 市集", 46.4323, 6.9098),
        ("Rochers-de-Naye|Rochers[- ]de[- ]Naye", "sight", "羅謝德內 奈峰 齒軌火車", 46.4319, 6.9762),
        ("Chaplin.?s World.*", "sight", "卓別林世界 卓別林博物館 博物館", 46.4755, 6.8514),
        ("Alimentarium.*", "sight", "食物博物館 大叉子 博物館", 46.4582, 6.8464),
        ("La Fourchette|(La |The )?(Fourchette|Fork)( de Vevey| of Vevey)?", "sight", "大叉子 沃韋叉子", 46.4578, 6.8463),
    ],
    "US": [
        # page
        ("Horseshoe Bend( Overlook| Viewpoint)?", "sight", "馬蹄灣 科羅拉多河", 36.8791, -111.5104),
        ("Upper Antelope Canyon.*", "sight", "上羚羊峽谷 羚羊峽谷", 36.8626, -111.3748),
        ("Lower Antelope Canyon.*", "sight", "下羚羊峽谷 羚羊峽谷", 36.9019, -111.411),
        ("Antelope Canyon( Tours)?|Antelope Canyon Navajo.*", "sight", "羚羊峽谷", 36.862, -111.3744),
        ("Glen Canyon Dam.*", "sight", "格倫峽谷大壩 水壩", 36.9357, -111.4831),
        ("Carl Hayden Visitor Center", "sight", "卡爾海登遊客中心 遊客中心", 36.9357, -111.4863),
        ("Lake Powell|Lake Powell", "sight", "鮑威爾湖 包偉湖", 36.9388, -111.4847),
        ("Wahweap( Marina| Overlook| Bay)?.*", "sight", "瓦威普碼頭 遊船", 36.994, -111.484),
        ("Ken's Tours|Ken.?s Tours.*", "sight", "下羚羊峽谷 羚羊峽谷行程", 36.9025, -111.4112),
    ],
    "CA": [
        # whistler
        ("Whistler Village", "sight", "惠斯勒村 惠斯勒", 50.1144, -122.9558),
        ("Whistler Blackcomb|Whistler Blackcomb.*", "sight", "惠斯勒黑梳山 滑雪場 滑雪", 50.1163, -122.9571),
        ("PEAK 2 PEAK Gondola|P(EAK|eak) 2 P(EAK|eak)( Gondola)?", "sight", "峰頂纜車 橫渡纜車 纜車", 50.0694, -122.946),
        ("Audain Art Museum", "sight", "奧丹美術館 美術館", 50.1179, -122.9533),
        ("Squamish Lil.?wat Cultural Cent(re|er)", "sight", "原住民文化中心", 50.1189, -122.9471),
        ("Scandinave Spa( Whistler)?", "sight", "斯堪地那維亞水療 SPA 溫泉", 50.1362, -122.948),
        ("Lost Lake( Park)?", "sight", "失落湖", 50.1287, -122.9372),
        ("Whistler Olympic Plaza", "sight", "奧運廣場 奧運五環", 50.1186, -122.9543),
        ("Train Wreck( Trail| Falls)?|Whistler Train Wreck.*", "sight", "火車殘骸步道 步道", 50.0876, -123.0421),
        ("Alta Lake( Park)?", "sight", "阿爾塔湖", 50.1199, -122.9835),
    ],
}
# 來源和 Wikidata 都沒有座標的：只補中文叫法。
NAMES = {
    "TH": [
        ("^(?:Long Beach|Hat Yao|หาดยาว)$", "sight", "長灘 海灘 皮皮島長灘"),
        ("^(?:Viking Cave|ถ้ำไวกิ้ง)$", "sight", "維京洞穴 維京洞"),
        ("^(?:Pi(leh| Leh) Lagoon|ปิเละลากูน)$", "sight", "皮列潟湖 綠寶石潟湖"),
        ("^(?:Mu Ko Lanta National Park|อุทยานแห่งชาติหมู่เกาะลันตา)$", "sight", "蘭塔群島國家公園 燈塔 國家公園"),
        ("^(?:Bang ?bao( Pier| Fishing Village| Village)?|บางเบ้า)$", "sight", "邦寶漁村 邦寶碼頭 漁村"),
        ("^(?:(Hat )?Sai ?Kaew( Beach)?|หาดทรายแก้ว)$", "sight", "沙美島鑽石海灘 鑽石海灘 海灘"),
        ("^(?:Ao Prao( Beach)?|อ่าวพร้าว)$", "sight", "椰子灣 海灘 夕陽"),
    ],
    "VN": [
        ("^(?:Vincom Plaza Hu[ếe])$", "mall", "順化Vincom VincomPlaza"),
        ("^(?:Aeon Mall Hu[ếe])$", "mall", "順化永旺 AEON"),
        ("^(?:Làng [Hh]ương Thủy Xuân|Thuy Xuan Incense Village|Incense Village)$", "sight", "水春香村 線香村"),
    ],
    "TR": [
        ("^(?:Denizli Teleferik|Denizli Cable ?car)$", "sight", "代尼茲利纜車 纜車"),
    ],
    "GB": [
        ("^(?:Stow[- ]on[- ]the[- ]Wold)$", "sight", "斯托昂澤沃爾德 小鎮"),
        ("^(?:Diddly Squat Farm Shop)$", "gift", "頂級跑車農場 克拉克森農場"),
    ],
    "NL": [
        ("^(?:.*(Nationaal Park|National Park) Weerribben.*|Weerribben-Wieden)$", "sight", "韋里本維登國家公園 國家公園"),
    ],
    "CH": [
        ("^(?:Nest( - .*)?|nest.{0,14}Nestl[ée].*)$", "sight", "雀巢博物館 博物館"),
        ("^(?:Maison Cailler.*)$", "sight", "卡耶巧克力工廠"),
    ],
    "CA": [
        ("^(?:Whistler Village Gondola)$", "sight", "惠斯勒村纜車 纜車"),
        ("^(?:Brandywine Falls.*)$", "sight", "白蘭地酒瀑布 瀑布"),
        ("^(?:Vallea Lumina)$", "sight", "光影森林 夜間燈光步道"),
        ("^(?:Peak Suspension Bridge|Cloudraker Skybridge)$", "sight", "雲端吊橋 吊橋"),
    ],
}
