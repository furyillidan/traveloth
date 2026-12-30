"""亞洲各國旅客會去看的教堂、清真寺（社區教會太多，不全收），和仁川漏掉的大商場；PARKS 是各城市有名的公園、水族館、動物園。2026-12-30
座標取自 Overture，跟一般知道的位置核對過。格式跟 shops_cities.py 的 CITIES 一樣。"""
import re

CITIES = {
    'JP': [
        ('大浦天主堂( \\(Oura Cathedral\\))?|大浦天主堂( \\(Oura Cathedral\\))?|Oura (Cathedral|Church)', 'sight', '大浦天主堂 長崎大浦天主堂 教堂', 32.7341, 129.8702),
        ('東京復活大聖堂|東京復活大聖堂|St\\. Nicholas Cathedral, Tokyo|ニコライ堂', 'sight', '東京復活大聖堂 尼古拉堂 御茶之水教堂 教堂', 35.698, 139.7655),
        ("東京カテドラル聖マリア大聖堂|東京カテドラル聖マリア大聖堂|St\\.? Mary's Cathedral,? Tokyo", 'sight', '聖瑪利亞大聖堂 東京聖瑪利亞主教座堂 丹下健三 教堂', 35.714, 139.726),
        ('Kobe Muslim Mosque|Kobe Muslim Mosque|神戸ムスリムモスク|Kobe Mosque', 'sight', '神戶清真寺 神戶回教寺院 清真寺', 34.6962, 135.1879),
        ('Tokyo Camii|Tokyo Camii|Tokyo Camii & Diyanet Turkish Culture Center|東京ジャーミイ.*', 'sight', '東京清真寺 代代木上原清真寺 清真寺', 35.6682, 139.6766),
        ('カトリック元町教会|カトリック元町教会|Motomachi Catholic Church', 'sight', '函館元町天主堂 元町教堂 教堂', 41.763, 140.713),
    ],
    'KR': [
        ('전동성당|전동성당|Jeondong Cathedral|전주 ?전동성당', 'sight', '全州殿洞聖堂 殿洞聖堂 全州教堂 教堂', 35.8134, 127.1493),
        ('계산성당|계산성당|Gyesan Cathedral|계산주교좌대성당', 'sight', '桂山聖堂 大邱桂山聖堂 大邱教堂 教堂', 35.8679, 128.5878),
        ('서울중앙성원|서울중앙성원|Seoul Central (Mosque|Masjid)', 'sight', '首爾中央清真寺 梨泰院清真寺 清真寺', 37.5334, 126.9977),
        ('답동성당|답동성당|Dap-dong Cathedral', 'sight', '答洞聖堂 仁川答洞聖堂 教堂', 37.4698, 126.6297),
        ('스퀘어원|스퀘어원', 'mall', '仁川SquareOne 延壽SquareOne', 37.406, 126.6837),
        ('트리플스트리트|(송도 ?)?트리플 ?스트리트', 'mall', '松島TripleStreet TripleStreet 仁川松島商場', 37.3808, 126.6593),
        ('인스파이어 몰|인스파이어 ?몰', 'mall', '仁川INSPIRE商場 永宗島INSPIRE', 37.4661, 126.3861),
        ('롯데백화점 인천점|롯데백화점 ?인천(터미널)?점', 'mall', '樂天百貨仁川店 仁川樂天百貨', 37.4426, 126.7013),
        ('신세계 프리미엄 아울렛 시흥|신세계 ?(사이먼 )?시흥 ?프리미엄 ?아울렛', 'mall', '新世界始興Outlet 始興Outlet', 37.3797, 126.7369),
    ],
    'TH': [
        ('Assumption Cathedral|Assumption Cathedral|อาสนวิหารอัสสัมชัญ( กรุงเทพฯ)?', 'sight', '聖母升天主教座堂 曼谷大教堂 曼谷教堂 教堂', 13.723, 100.515),
        ('Santa Cruz Church|Santa Cruz Church|โบสถ์ซางตาครู้ส', 'sight', '聖塔庫魯斯教堂 聖十字教堂 葡萄牙教堂 教堂', 13.739, 100.4938),
    ],
    'VN': [
        ('Nhà thờ Đức Bà|Nhà thờ Đức Bà|(Saigon )?Notre[ -]Dame (Cathedral|Basilica)( Basilica| of Saigon| Ho Chi Minh)?|Saigon Notre-Dame Cathedral Basilica', 'sight', '西貢聖母大教堂 紅教堂 聖母聖殿主教座堂 胡志明紅教堂 教堂', 10.7795, 106.6992),
        ("Nhà Thờ Lớn|Nhà Thờ Lớn|Nhà Thờ Lớn \\(St\\. Joseph's Cathedral\\)|Nhà Thờ Lớn Hà Nội|St\\.? Joseph'?s? Cathedral.*", 'sight', '河內大教堂 聖約瑟夫大教堂 河內聖若瑟主教座堂 教堂', 21.0288, 105.8495),
        ('Nhà thờ Con Gà|Nhà thờ Con Gà|St\\. Nicholas Cathedral of Da Lat|Nhà thờ Chính Tòa Đà Lạt', 'sight', '大叻大教堂 大叻主教座堂 大叻雞教堂 教堂', 11.9364, 108.4377),
        ('Nhà thờ Núi Nha Trang|Nhà thờ Núi Nha Trang|Nhà thờ đá Nha Trang|Nha Trang Cathedral', 'sight', '芽莊大教堂 芽莊石頭教堂 山頂教堂 教堂', 12.2469, 109.1882),
    ],
    'HK': [
        ("St\\. John's Cathedral|St\\. John's Cathedral|聖約翰座堂", 'sight', '聖約翰座堂 聖約翰教堂 教堂', 22.2787, 114.1598),
        ('九龍清真寺|九龍清真寺|Kowloon Mosque.*', 'sight', '九龍清真寺 尖沙咀清真寺 清真寺', 22.2985, 114.1721),
    ],
    'MO': [
        ("St\\. Dominic's Church|St\\. Dominic's Church|玫瑰堂", 'sight', '玫瑰堂 玫瑰聖母堂 聖道明堂 教堂', 22.1947, 113.5404),
        ('Macau Cathedral( Church)?|Macau Cathedral( Church)?|Cathedral of the Nativity of Our Lady, Macau', 'sight', '澳門主教座堂 大堂 聖母聖誕主教座堂 教堂', 22.1936, 113.5415),
    ],
    'SG': [
        ('Masjid Sultan|Masjid Sultan|Masjid Sultan Singapore|Sultan Mosque', 'sight', '蘇丹清真寺 蘇丹回教堂 清真寺', 1.3023, 103.859),
        ("St\\.? Andrew's Cathedral|St\\.? Andrew's Cathedral", 'sight', '聖安德烈座堂 聖安德烈教堂 教堂', 1.2924, 103.8522),
        ('Cathedral of the Good Shepherd|Cathedral of the Good Shepherd', 'sight', '善牧主教座堂 新加坡善牧教堂 教堂', 1.2962, 103.8511),
        ('Jamae Mosque|Jamae Mosque|Masjid Jamae.*', 'sight', '詹美回教堂 詹美清真寺 清真寺', 1.2832, 103.8455),
    ],
    'MY': [
        ('Masjid Jamek|Masjid Jamek|Masjid Jamek Sultan Abdul Samad|Jamek Mosque', 'sight', '占美清真寺 占美回教堂 嘉美克清真寺 清真寺', 3.1489, 101.6956),
        ('Masjid Negara|Masjid Negara|National Mosque of Malaysia', 'sight', '國家清真寺 吉隆坡國家清真寺 清真寺', 3.142, 101.6918),
        ('Masjid Wilayah Persekutuan|Masjid Wilayah Persekutuan|Federal Territory Mosque', 'sight', '聯邦直轄區清真寺 吉隆坡聯邦清真寺 清真寺', 3.172, 101.6708),
        ('Masjid Kapitan Keling|Masjid Kapitan Keling|Kapitan Keling Mosque', 'sight', '甲必丹吉寧清真寺 吉寧甲必丹清真寺 檳城清真寺 清真寺', 5.4167, 100.3374),
        ("St\\. George's Anglican Church|St\\. George's Anglican Church|St\\. George's Church", 'sight', '檳城聖喬治教堂 聖喬治教堂 教堂', 5.4198, 100.3391),
        ('Masjid Bandaraya Kota Kinabalu|Masjid Bandaraya Kota Kinabalu|Kota Kinabalu City Mosque', 'sight', '亞庇水上清真寺 水上清真寺 里卡士清真寺 清真寺', 5.9956, 116.108),
        ('Masjid Selat Melaka|Masjid Selat Melaka|Melaka Straits Mosque', 'sight', '馬六甲海峽清真寺 水上清真寺 馬六甲水上清真寺 清真寺', 2.1794, 102.2494),
        ('Christ Church Melaka|Christ Church Melaka|Christ Church,? Malacca', 'sight', '馬六甲基督堂 紅教堂 荷蘭紅屋教堂 教堂', 2.1943, 102.2494),
        ("St\\. Paul's Hill|St\\. Paul's Hill|St\\. Paul's (Hill|Church)( - Melaka)?", 'sight', '馬六甲聖保羅教堂 聖保羅山 教堂', 2.1926, 102.2493),
    ],
    'PH': [
        ('Quiapo Church|Quiapo Church|Basilica of the Black Nazarene|Minor Basilica of the Black Nazarene', 'sight', '奎阿坡教堂 黑耶穌教堂 奎亞波教堂 教堂', 14.5982, 120.9835),
        ('San Sebastian Church|San Sebastian Church|Minor Basilica of San Sebastian', 'sight', '聖塞巴斯蒂安教堂 鋼鐵教堂 教堂', 14.5995, 120.9894),
        ('Basilica Minore del Santo Niño de Cebu|Basilica Minore del Santo Niño de Cebu|Santo Nino Church|Señor Santo Niño de Cebu|Basilica del (Sto\\.?|Santo) ?Ni[nñ]o', 'sight', '聖嬰聖殿 聖嬰大教堂 宿霧聖嬰教堂 教堂', 10.2942, 123.9021),
        ('Cebu Metropolitan Cathedral|Cebu Metropolitan Cathedral', 'sight', '宿霧大教堂 宿霧主教座堂 教堂', 10.2956, 123.903),
    ],
}

PARKS = {
    'TH': [
        ('SEA LIFE Bangkok|SEA LIFE Bangkok.*|Siam Ocean World', 'sight', '曼谷海洋世界 暹羅海洋世界 水族館 親子', 13.7462, 100.5351),
        ('สวนลุมพินี|Lumph?ini Park', 'sight', '倫披尼公園 隆披尼公園 公園', 13.7311, 100.5417),
        ('Benjakitti Park|Benjakitti (Forest )?Park|สวนเบญจกิติ', 'sight', '班嘉奇蒂公園 班嘉奇蒂森林公園 本查基提公園 公園', 13.7292, 100.5585),
        ('Chatuchak Park|สวนจตุจักร', 'sight', '恰圖恰公園 公園', 13.8084, 100.5558),
    ],
    'PT': [
        ('Jardim Zoológico|Jardim Zoológico( de Lisboa)?|Lisbon Zoo', 'sight', '里斯本動物園 動物園 親子', 38.7429, -9.1689),
        ('Parque Eduardo VII', 'sight', '愛德華七世公園 公園 夜景 觀景台', 38.7283, -9.1527),
    ],
    'CZ': [
        ('Mořský svět', 'sight', '布拉格海洋世界 水族館 親子', 50.1066, 14.4333),
    ],
    'HU': [
        ('Tropicarium Oceanarium|Tropicarium( Budapest)?', 'sight', '布達佩斯水族館 熱帶水族館 水族館 親子', 47.4068, 19.017),
        ('Városliget|City Park', 'sight', '布達佩斯城市公園 城市公園 公園', 47.5149, 19.0838),
    ],
    'ES': [
        ('Acuario de Sevilla', 'sight', '塞維亞水族館 水族館 親子', 37.3702, -5.9911),
    ],
    'VN': [
        ('Lotte World Aquarium Hà Nội|Lotte World Aquarium( Hanoi)?|Thủy Cung Lotte World.*', 'sight', '河內樂天水族館 樂天世界水族館 水族館 親子', 21.076, 105.8129),
        ('Công viên Thủ Lệ|Công viên Thủ Lệ - Vườn thú Hà Nội.*', 'sight', '守麗公園 河內動物園 動物園 公園 親子', 21.0313, 105.8047),
        ('Công Viên Văn Hóa Tao Đàn|Tao Dan Park', 'sight', '騷壇公園 公園', 10.7758, 106.6921),
        ('Công Viên 23-9', 'sight', '九二三公園 范五老公園 公園', 10.7685, 106.6929),
    ],
    'DE': [
        ('Tierpark Berlin', 'sight', '東柏林動物園 柏林動物公園 動物園 親子', 52.4987, 13.5268),
        ('Tiergarten|Tiergarten( Park)?|Großer Tiergarten', 'sight', '蒂爾加滕公園 蒂爾加滕 公園', 52.5145, 13.3501),
    ],
    'SE': [
        ('Skansen Akvariet|Skansen-Akvariet.*', 'sight', '斯堪森水族館 水族館 親子', 59.3245, 18.1033),
        ('Kungsträdgården', 'sight', '國王花園 公園 櫻花', 59.3313, 18.0716),
    ],
    'AE': [
        ('Dubai Safari Park', 'sight', '杜拜野生動物園 動物園 親子', 25.1745, 55.4475),
        ('Zabeel Park', 'sight', '扎比爾公園 公園', 25.2349, 55.2974),
        ('Al Barsha Pond Park', 'sight', '巴沙公園 公園', 25.1033, 55.2026),
    ],
    'MY': [
        ('Penang Bird Park', 'sight', '檳城飛禽公園 鳥園 動物園 親子', 5.3942, 100.395),
    ],
    'US': [
        ('Griffith Park', 'sight', '格里菲斯公園 公園 步道', 34.1368, -118.2997),
        ('Echo Park Lake', 'sight', '回聲公園 回聲公園湖 公園', 34.0753, -118.2608),
        ('Rock Creek Park', 'sight', '岩溪公園 公園 步道', 38.9561, -77.0459),
        ('Meridian Hill Park|Malcolm X Park', 'sight', '子午線山公園 公園', 38.921, -77.0358),
    ],
    'GB': [
        ('Heaton Park', 'sight', '希頓公園 公園', 53.535, -2.2563),
    ],
    'KH': [
        ('Wat Botum Park', 'sight', '波東寺公園 公園', 11.561, 104.9324),
    ],
    'SG': [
        ('Fort Canning Park', 'sight', '福康寧公園 福康寧 樹洞 公園', 1.2944, 103.8466),
        ('East Coast Park', 'sight', '東海岸公園 公園 海灘', 1.2998, 103.9097),
    ],
    'AU': [
        ('Elder Park', 'sight', '艾爾德公園 公園', -34.918, 138.5984),
    ],
    'AT': [
        ('Stadtpark', 'sight', '維也納市立公園 公園', 48.2045, 16.3795),
    ],
    'IT': [
        ('Villa Borghese|(Jardins da |Parco (di )?)?Villa Borghese', 'sight', '波各賽公園 博爾蓋塞公園 公園', 41.9142, 12.4922),
    ],
    'GR': [
        ('National Garden|National Garden, Athens|Εθνικός Κήπος( / National Garden)?', 'sight', '雅典國家花園 公園', 37.972, 23.7357),
    ],
    'TR': [
        ('Emirgan Parkı|Emirgan (Korusu|Park)', 'sight', '埃米爾甘公園 鬱金香 公園', 41.1091, 29.0487),
    ],
}

# 新加坡、馬來西亞的印度廟，以前只標「寺廟」，搜「印度廟」找不到。
HINDU = re.compile(r"hindu|\bkovil\b|(arulmigu|murugan|muniswar|muneeswar|mariamman|vinayagar|krishna|perumal|\bshiva|\bsiva |kaliamman|hanuman|ganesh).*(temple|alayam|mandir)|\bmandir\b")
