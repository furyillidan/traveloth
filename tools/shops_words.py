"""補的中文搜尋詞，和餐飲以外「台灣人出國常去的店」（shops_abroad.py 會併進去）。

2026-12-23 拿約 300 個常搜的詞在 23 個城市試搜，找不到或很少的補在這裡。再有搜不到的：
- 店有收、只是中文詞沒對上 → FOOD、PLACES 加一行（店名的一部分, 中文關鍵字）。
- 同一種東西有別的叫法 → SAME 加一行（已經有左邊的關鍵字就加上右邊的）。
- 整類沒收（優衣庫、按摩） → STORES 加一行（店名, 中文關鍵字）。STORES 只收店名很確定的，不看來源類別。
便利商店故意不收：到處都是，Apple 地圖就很齊，加了會多好幾萬筆。
"""

FOOD = {
    "JP": [
        ("回転|廻転|くら寿司|スシロー|はま寿司|かっぱ寿司|魚べい|根室花まる|元祖寿司|トリトン|がってん寿司|金沢まいもん", "迴轉壽司"), ("刺身|海鮮丼|海鮮|磯丸", "生魚片 刺身"), ("おまかせ|割烹|懐石|会席", "無菜單 無菜單料理"), ("ソフトクリーム|アイス|ジェラート", "霜淇淋"),
        ("クロワッサン|三日月|croissant", "可頌"), ("シュークリーム|シュー(?=$|[ア (（])|ビアードパパ", "泡芙"), ("すき家", "食其家"), ("叙々苑", "敘敘苑"), ("どら焼|どらやき", "銅鑼燒"), ("広島焼|広島風|広島お好み|広島流", "廣島燒"), ("立ち?食|立ち?呑|立ち?飲|スタンディング", "立食 立飲"),
        ("ベーグル|[Bb]agel", "貝果"), ("モンブラン|栗", "栗子 蒙布朗"), ("フルーツ|果実|パーラー", "水果 聖代"), ("パフェ", "聖代 甜點"), ("食パン|乃が美", "生吐司 吐司"), ("カレーパン", "咖哩麵包"), ("チーズケーキ|チーズタルト", "起司蛋糕"), ("メロンパン", "菠蘿麵包"), ("サンドイッチ|サンド$|サブウェイ", "三明治"),
        ("ちゃんぽん|リンガーハット", "強棒麵"), ("油そば|まぜそば", "乾拌麵 油拌麵"), ("味噌ラーメン|みそラーメン", "味噌拉麵"), ("豚骨|とんこつ|博多ラーメン|長浜ラーメン", "豚骨拉麵"), ("富士宮(焼き|やき)そば", "富士宮炒麵 日式炒麵"), ("伊勢うどん", "伊勢烏龍麵"), ("てこね|手こね寿", "手捏壽司 手鞠壽司"), ("伊勢海老|伊勢エビ", "伊勢龍蝦 龍蝦"), ("さわやか", "漢堡排"), ("静岡おでん|しぞーかおでん", "靜岡關東煮"), ("松葉がに|松葉ガニ|松葉蟹", "松葉蟹 螃蟹"), ("赤福", "赤福餅 麻糬"), ("焼きそば|やきそば", "日式炒麵"), ("親子丼|鳥めし|鶏料理", "親子丼 雞肉飯"), ("ヴィーガン|ビーガン|ベジ|[Vv]egan|精進料理", "素食"), ("無印|Café&Meal", "無印良品"),
        ("アフタヌーンティー|ティールーム|紅茶", "下午茶"), ("チャーハン|炒飯", "炒飯"), ("麻婆", "麻婆豆腐"), ("水炊き", "水炊鍋 雞肉鍋 火鍋"), ("馬肉|馬刺|桜肉", "馬肉"), ("ホルモン|もつ焼", "內臟燒烤"), ("ひつまぶし", "鰻魚三吃"), ("味噌カツ|矢場とん", "味噌炸豬排"), ("手羽先|世界の山ちゃん|風来坊", "雞翅 手羽先"), ("きしめん", "棊子麵"), ("タコライス", "塔可飯"),
        ("マック$|McDonald", "麥當勞"), ("デニーズ|ガスト|ジョナサン|ロイヤルホスト|ココス|びっくりドンキー", "家庭餐廳"), ("KFC", "肯德基"), ("鼎泰豐|鼎泰豊", "鼎泰豐 小籠包"), ("ロイズ|ROYCE", "Royce 生巧克力"), ("ルタオ|LeTAO", "LeTAO 起司蛋糕 伴手禮"), ("六花亭|柳月|北菓楼|白い恋人|東京ばな奈|うなぎパイ|福砂屋|虎屋|とらや|鎌倉紅谷|豊島屋|御菓子御殿|銀座あけぼの|坂角", "伴手禮 名產 甜點"),
    ],
    "KR": [
        ("돌솥|비빔밥", "石鍋拌飯"), ("간고등어", "安東鯖魚 烤鯖魚"), ("헛제사밥", "安東祭祀飯"), ("물회", "冷生魚片湯 水拌生魚片"), ("과메기", "秋刀魚乾"), ("갓김치", "芥菜泡菜"), ("하모|갯장어", "海鰻"), ("안동국시", "安東麵"), ("서대", "涼拌舌鰨魚"), ("충무 ?김밥", "忠武紫菜飯捲 忠武飯捲 紫菜飯捲 海苔飯捲"), ("꿀빵", "蜂蜜麵包 統營蜂蜜麵包 蜂蜜紅豆麵包"), ("김밥", "紫菜飯捲 海苔飯捲"), ("전복죽|전복", "鮑魚粥"), ("김치찌개|김치찜|찌개", "泡菜鍋 泡菜湯"), ("된장", "大醬湯 味噌湯"), ("부대찌개|순두부|김치찌개", "韓式火鍋"), ("빈대떡", "綠豆煎餅"), ("어묵|오뎅|삼진어묵|고래사", "魚板 魚糕"), ("육회|육사시미", "生拌牛肉"), ("소금빵|자연도", "鹽可頌 鹽麵包"), ("베이글|[Bb]agel|BAGEL", "貝果"),
        ("와플|팬케이크|팬케익|핫케이크|크로플", "鬆餅"), ("생선구이|고등어|갈치", "烤魚"), ("생굴|굴전|굴찜|굴보쌈|굴구이|굴국밥|오이스터|석화", "生蠔 牡蠣"), ("간장게장|게장", "醬油螃蟹 醬蟹"), ("산낙지|탕탕이", "活章魚"), ("막국수", "蕎麥冷麵"), ("쫄면", "Q彈拌麵"), ("콩나물", "豆芽湯飯"), ("추어탕", "泥鰍湯"), ("아구|아귀|해물찜", "辣燉海鮮 安康魚"), ("쌈밥", "包飯"), ("고기국수|제주국수", "豬肉湯麵"),
        ("흑돼지", "黑豬肉 濟州黑豬"), ("닭발", "雞爪"), ("순대", "血腸"), ("호떡", "黑糖餅 糖餅"), ("붕어빵", "鯛魚燒"), ("약과|한과", "藥果"), ("꽈배기", "麻花"), ("마카롱", "馬卡龍"), ("푸딩", "布丁"), ("도넛|노티드|던킨|크리스피", "甜甜圈"), ("크루아상|크로와상|크로아상", "可頌"), ("에그타르트", "蛋塔"), ("브런치", "早午餐 早餐"), ("이삭토스트|에그드랍", "早餐 吐司"),
        ("비건|채식|사찰음식", "素食"), ("굽네|네네|처갓집|페리카나|BBQ|BHC|bhc|교촌|푸라닭|깐부", "韓式炸雞"), ("KFC", "肯德基"), ("런던 ?베이글", "倫敦貝果"), ("블루보틀", "藍瓶 藍瓶咖啡"), ("루프탑", "屋頂 景觀咖啡廳"), ("한옥카페", "韓屋咖啡"), ("김치", "泡菜"), ("한식", "韓式料理"), ("명동교자", "明洞餃子 刀削麵"), ("진옥화|공릉", "一隻雞"),
    ],
    "ALL": [
        (r"\bkfc\b|kentucky|肯德基|เคเอฟซี", "肯德基"), (r"afternoon tea|high tea|\btwg\b|下午茶|tea ?room", "下午茶"), (r"shaved ice|bing ?su|น้ำแข็งไส|บิงซู|刨冰|\babc\b|ais kacang|halo-?halo", "剉冰 刨冰"), (r"croissant|可頌|牛角包", "可頌"), (r"bagel|貝果|百吉", "貝果"), (r"pancakes?\b|waffles?\b", "鬆餅"), (r"coconut|มะพร้าว|椰", "椰子"), (r"durian|ทุเรียน|榴[槤莲梿]|sầu riêng", "榴槤"),
        (r"(?<![a-z])(bull)?frogs?(?![a-z])|(?<![反熱])田[雞鸡]", "田雞 田雞粥"), (r"oyster omelet|蠔煎|蚝煎|蚝仔煎|蠔餅|蠔仔|orh luak|หอยทอด|ออส่วน", "蚵仔煎 蠔煎"), (r"hokkien (prawn |fried )?mee|福建[麵面]", "福建麵 炒蝦麵"), (r"prawn (mee|noodle)|har mee|[蝦虾][麵面]", "蝦麵"), (r"yong tau|[釀酿]豆腐", "釀豆腐"), (r"fish ?ball|[魚鱼][圓圆丸]", "魚丸 魚圓 魚圓麵 魚丸麵"), (r"clay ?pot|瓦煲|砂煲|煲仔", "瓦煲雞飯 砂鍋 煲仔飯"),
        (r"teo ?chew (muay|porridge)|潮州粥|潮洲粥", "潮州粥"), (r"zi ?char|tze char|煮炒|大炒|小炒|炒菜|大排[檔档]", "熱炒 煮炒"), (r"pan mee|板[麵面]", "板麵"), (r"rice ball|[雞鸡][飯饭]粒", "雞飯粒"), (r"char (siew|siu)|叉[燒烧]", "叉燒"), (r"roasted? (goose|duck)|[燒烧][鵝鹅鸭鴨]", "燒鴨 燒鵝"), (r"michelin|米其林", "米其林"), (r"cookies?\b|曲奇|jenny bakery", "曲奇 餅乾"), (r"stinky tofu|臭豆腐", "臭豆腐"),
        (r"laksa|喇沙|叻沙", "叻沙 喇沙"), (r"dim ?sum|點心|点心|茶樓|酒樓|酒家|茶居|海鮮酒家", "飲茶 港點 腸粉 蝦餃"), (r"雲吞|云吞|wan ?tan|wonton", "餛飩麵 雲吞麵"), (r"\bjuice|果汁|smoothie", "果汁"), (r"seafood market|海鮮市場", "海鮮"), (r"shabu|suki|涮", "涮涮鍋"), (r"lamian|la ?mian|拉[麵面]", "拉麵"), (r"\bpho\b", "河粉"), (r"banh mi", "法國麵包"), (r"takoyaki|章[魚鱼]", "章魚燒"),
    ],
    "HK": [
        (r"茶餐廳|冰室|冰廳|cha chaan", "菠蘿包 菠蘿油 絲襪奶茶 西多士 蛋治"), (r"牛腩|牛雜", "牛腩麵 牛雜"), (r"義順|澳洲牛奶|牛奶公司|佳佳甜品|milk company", "雙皮奶 燉奶"), (r"許留山|滿記|聰嫂|honeymoon|糖水|甜品", "楊枝甘露"), (r"撈[麵麪]|捞面", "撈麵"), (r"豬扒包|猪扒包|pork chop bun", "豬扒包"), (r"避風塘", "炒蟹 避風塘"), (r"車仔[麵麪]", "車仔麵"), (r"麪|粉麵|麵家", "麵"), (r"火鍋|hot ?pot|邊爐", "打邊爐"), (r"蛋撻|泰昌|檀島|金華冰廳|egg ?tart", "蛋塔 蛋撻"), (r"腸粉", "腸粉"),
    ],
    "MO": [
        (r"茶餐廳|冰室|cha chaan", "菠蘿包 絲襪奶茶 豬扒包"), (r"lord stow|安德[魯魚]|瑪嘉烈|margaret|蛋撻|egg ?tart|pastel de nata", "葡式蛋塔 蛋塔 蛋撻"), (r"義順|禮記|milk company|牛奶公司", "雙皮奶"), (r"serradura|木糠", "木糠布丁"), (r"大利來|豬扒包", "豬扒包"), (r"水蟹", "水蟹粥 螃蟹粥"), (r"咀香園|鉅記|koi kei|杏仁餅|最香餅家|晃記", "杏仁餅 手信 伴手禮"), (r"火鍋|hot ?pot", "打邊爐"),
    ],
    "SG": [(r"\bcrabs?\b|jumbo seafood|珍[寶宝]海鮮|long beach (seafood|@)|red house seafood|no signboard", "辣椒螃蟹 黑胡椒螃蟹 螃蟹"), (r"ch?endol|煎[蕊律]", "珍多冰 煎蕊"), (r"nasi padang", "印尼菜"), (r"carrot cake|菜头粿|菜頭粿", "蘿蔔糕")],
    "MY": [(r"ch?endol|煎[蕊律]", "珍多冰 煎蕊"), (r"ikan bakar|[燒烧][魚鱼]", "燒魚 烤魚"), (r"white coffee|白咖啡|old ?town", "白咖啡"), (r"\bcrabs?\b|螃蟹|肉蟹", "螃蟹"), (r"asam laksa|亞參|亚参", "亞參叻沙")],
    "TH": [
        ("กะเพรา|กระเพรา|kaphrao|krapow", "打拋豬 打拋飯 打拋"), ("เขียวหวาน|green curry", "綠咖哩"), ("ก๋วยเตี๋ยวเรือ|boat noodle|船粉", "船粉 船麵"), ("ปูผัดผงกะหรี่|สมบูรณ์โภชนา|somboon seafood|ปูผงกะหรี่", "咖哩螃蟹"), ("หมูปิ้ง|moo ping|หมูสะเต๊ะ", "烤豬肉串"), ("^(ร้าน)?เจ๊ไฝ(?!\\S)|jay ?fai|ทิพย์สมัย|thip ?samai|เจ๊โอว|jeh o", "米其林 排隊名店"), ("ร้านอาหารริมทาง|street food|ริมทาง", "路邊攤 小吃"),
        ("mango (sticky|tango)|ข้าวเหนียวมะม่วง|ข้าวเหนียวมูน", "芒果糯米飯"), ("som ?tum|som ?tam|ส้มตำ", "青木瓜沙拉"), ("tom ?yum|ต้มยำ", "冬蔭功 酸辣湯"), ("pad ?thai|ผัดไท", "泰式炒河粉 炒河粉"), ("khao ?soi|ข้าวซอย", "泰北咖哩麵"), ("moo ?kratha|mookata|หมูกระทะ", "泰式烤肉"), ("thai tea|ชาไทย|cha ?tra ?mue|ชาตรามือ", "泰式奶茶 手標泰奶"), ("after you|อาฟเตอร์ ?ยู", "蜜糖吐司 剉冰 甜點"), ("khao man gai|ข้าวมันไก่|go-?ang", "海南雞飯"), ("โต้รุ่ง", "宵夜 小吃"), ("กล้วย", "香蕉煎餅 甜點"),
    ],
    "VN": [
        (r"(cà phê|cafe|coffee).{0,4}(cốt )?dừa|cộng cà ?phê|coconut coffee", "椰子咖啡"), (r"(cà phê|cafe).{0,3}trứng|egg coffee|(?<!\w)giảng(?!\w)", "蛋咖啡"), (r"vịt lộn", "鴨仔蛋"), (r"tôm hùm", "龍蝦"), (r"(?<!\w)dừa(?!\w)", "椰子"), (r"bánh flan|caramen", "布丁"), (r"há cảo|sủi cảo|bánh bao", "餃子 包子"), (r"(?<!\w)trà chiều", "下午茶"), (r"bánh mì|bánh mỳ|banh mi", "法國麵包 越南法國麵包"), (r"highlands|phúc long|trung nguyên", "越南咖啡 咖啡"), (r"gỏi cuốn|nem cuốn|phở cuốn", "生春捲 春捲"), (r"đá bào|kem bơ", "剉冰 酪梨冰淇淋"), (r"bánh khọt", "小煎餅"), (r"(?<!\w)nem(?!\w)|chả giò", "炸春捲 春捲"), (r"sầu riêng", "榴槤")],
    "ID": [(r"babi guling", "烤乳豬"), (r"nasi goreng", "印尼炒飯"), (r"kopi luwak|luwak", "貓屎咖啡 麝香貓咖啡"), (r"beach ?club", "海灘俱樂部 沙灘俱樂部"), (r"warung|waroeng", "印尼料理 當地小吃"), (r"(naughty )?nuri", "豬肋排 烤肋排"), (r"jimbaran.*(seafood|cafe|café)|(menega|lia) caf", "金巴蘭海鮮 海鮮燒烤")],
    "LA": [(r"steak", "牛排"), (r"noodle", "麵"), (r"buffet", "吃到飽 自助餐")], "MV": [(r"seafood|crab|lobster", "海鮮 龍蝦"), (r"steak|grill", "牛排 燒烤")],
    "KH": [(r"\bamok", "阿莫克魚"), (r"happy pizza", "披薩"), (r"steak", "牛排"), (r"noodle|គុយទាវ", "麵")],
    "GU": [(r"beachin'? shrimp", "大蒜蝦 蝦"), (r"chamorro|chamoru|meskla", "查莫洛料理 當地料理"), (r"steak", "牛排")], "PW": [(r"seafood|crab", "海鮮 螃蟹")],
    "PH": [(r"halo-?halo", "刨冰 剉冰"), (r"inihaw|ihaw", "烤肉 燒烤"), (r"mang inasal", "烤雞"), (r"dried mango|7d", "芒果乾 伴手禮"), (r"adobo", "菲式燉肉")],
}
PLACES = {
    "JP": [("東横イン|アパホテル|APA|ルートイン|ドーミーイン|スーパーホテル|コンフォートホテル|ビジネスホテル|リッチモンド|三井ガーデン|ヴィアイン|サンルート|フレッサイン|ダイワロイネット|ワシントンホテル|東急REI|ユニゾイン|チサン", "商務旅館 飯店"), ("ドーミーイン", "溫泉飯店 多美迎"), ("東横イン", "東橫INN 東橫"), ("カプセル|ナインアワーズ|ファーストキャビン", "膠囊旅館"), ("寺$|寺[（( ]|院$|大師|不動|観音", "寺廟 佛寺"), ("神社|神宮|大社|天満宮|稲荷|八幡", "神社"),
           ("土産|みやげ|物産|銘菓|名産", "伴手禮 紀念品"), ("サウナ", "三溫暖 桑拿"), ("水族館|アクアリウム", "水族館 親子"), ("動物園|サファリ", "動物園 親子"), ("遊園地|ランド$", "遊樂園 樂園 親子")],
    "KR": [("찜질방|사우나|불가마", "桑拿 汗蒸幕 三溫暖"), ("롯데마트", "樂天超市 樂天瑪特 超市 伴手禮"), ("이마트", "易買得 E-Mart"), ("기념품|특산", "紀念品 伴手禮"), ("면세점", "免稅店"), ("롯데", "樂天"), ("신세계", "新世界"), ("[가-힣]{2}사$|사찰", "寺廟 佛寺"), ("사우나", "桑拿")],
    "ALL": [(r"casino|娛樂場|賭場", "賭場"), (r"souvenir|手信|gift ?shop|ของฝาก|quà lưu niệm|lưu niệm", "伴手禮 紀念品 手信"), (r"floating market|ตลาดน้ำ", "水上市場"), (r"resort", "度假村"), (r"hostel|guest ?house|homestay", "青旅 民宿"), (r"guardian|watsons|mannings|boots\b|matsumoto", "藥妝 藥妝店")],
    "HK": [(r"harbour city|海港城", "海港城")], "MO": [(r"guest ?house|公寓|賓館", "民宿 青旅")],
}

# 有左邊的關鍵字（或店名就有）就加上右邊的。
SAME = {
    "KR": {"烤肉": "韓式烤肉", "炸雞": "韓式炸雞", "辣炒雞排": "春川辣炒雞 辣炒雞", "燉雞": "醬燉雞", "醒酒湯": "解酒湯", "烤五花肉": "五花肉", "刨冰": "剉冰", "牛骨湯": "牛肉湯", "人蔘雞湯": "人參雞湯 人參雞 人蔘雞", "煎餅": "海鮮煎餅", "百貨": "百貨公司"},
    "JP": {"燒肉": "日式燒肉", "串燒": "居酒屋 串燒", "刨冰": "剉冰", "蕎麥麵": "蕎麥", "大阪燒": "お好み燒 好味燒", "藥妝": "藥妝店", "百貨": "百貨公司"},
    "HK": {"粥": "粥粉麵", "甜點": "糖水 甜品"}, "MO": {"甜點": "糖水 甜品"},
    "ALL": {"咖啡廳": "咖啡店", "披薩": "Pizza", "法棍": "法國麵包", "購物中心": "百貨"},
}

# 餐飲以外常找的店：（店名, 中文關鍵字）。日韓分大小寫，其他國家不分。
_WORLD = [
    (r"\buniqlo\b|ユニクロ|유니클로|ยูนิโคล่|優衣庫", "優衣庫 UNIQLO 衣服 服飾"), (r"\bmuji\b|無印良品|무인양품|มูจิ", "無印良品 MUJI 生活用品"), (r"daiso|ダイソー|ไดโซ", "大創 百元商店 生活用品"), (r"miniso|名創優品", "名創優品 MINISO 生活用品"), (r"don don donki|don quijote|唐吉訶德", "唐吉訶德 驚安殿堂 藥妝 伴手禮"),
    (r"pok[eé]mon cent(er|re)", "寶可夢中心 寶可夢"), (r"duty ?free|king power|免稅|免税", "免稅店"), (r"decathlon|迪卡儂", "迪卡儂 運動用品"), (r"\bikea\b", "IKEA 宜家 家具"), (r"\bh&m\b", "H&M 衣服 服飾"), (r"\bzara\b", "ZARA 衣服 服飾"),
]
_CHANGE = (r"money ?chang|currency exchange|foreign exchange|super ?rich|แลกเปลี่ยนเงิน|แลกเงิน|找換|兌換店|thu đổi ngoại tệ|환전", "換錢 換匯 匯兌")
_MASSAGE = (r"massage|นวด|reflexolog|foot spa|足浴|足療|足底|按摩|推拿|mát ?-?xa|^(?!.*(beauty|facial|wax|skin|nail|\bauto|\bpaw|lash|brow|laser|fitness|caf[eé]|slim|derma|thẩm mỹ|chăm sóc da|trị liệu|baby|yves|美容|hydro)).*(\bspa\b|สปา)|health ?land|let'?s relax", "按摩 腳底按摩 SPA")
_SEA = [(r"\bdiv(e|ers?|ing)\b|scuba|snorkel|freediv", "潛水 浮潛 水肺潛水"), (r"\bsurf(ing)?\b(?! ?(shop ?repair))", "衝浪 衝浪課"), (r"water ?sports?|parasail|jet ?ski|banana boat", "水上活動 拖曳傘 香蕉船")]
STORES = {
    "ID": [*_WORLD, _MASSAGE, _CHANGE, *_SEA, (r"^(bintang supermarket|pepito|popular( |$)|grand ?lucky|coco (supermarket|mart|express)|frestive|hypermart|carrefour|transmart|tiara dewata|lotte grosir|papaya fresh|delta dewata)", "超市 大賣場 伴手禮"), (r"^(guardian|watsons|century (health|pharm|apotek).*)( |$)", "藥妝 藥局"), (r"rafting", "泛舟"), (r"\bswing\b", "鞦韆 叢林鞦韆 拍照"), (r"cooking class", "料理教室"), (r"kecak|(barong|legong|balinese|bali) .{0,12}(danc|show|theat)|tari barong", "克差舞 火舞 巴龍舞 表演"), (r"\batv\b|quad bike", "越野車 ATV"), (r"\byoga\b", "瑜珈"), (r"batik", "蠟染 伴手禮"), (r"\bsilver\b(?!.*(hotel|villa))", "銀飾 銀飾體驗")],
    "GU": [*_WORLD, _MASSAGE, _CHANGE, *_SEA, (r"^(pay-?less(?! ?shoe)|cost-?u-?less|california mart|san-?ho|oka pay|happy mart)", "超市 大賣場 伴手禮"), (r"^abc stores?\b", "ABC Store 便利商店 伴手禮"), (r"^ross( |$)", "Ross 衣服 折扣"), (r"^macy'?s", "百貨 梅西百貨"), (r"shooting|gun (club|range)|firearms", "射擊 實彈射擊 靶場"), (r"dolphin", "賞海豚"), (r"sky ?div", "跳傘"), (r"dinner show|sandcastle|k[aå]rera", "晚餐秀 表演")],
    "KH": [*_WORLD, _MASSAGE, _CHANGE, (r"^(lucky (supermarket|express)|angkor market|thai hout super|asia market|aeon( mall| max.*)?$|makro|new angkor market|triangle market|damnak super|ផ្សារទំនើប)", "超市 伴手禮"), (r"^(u-?care|guardian|pharmacie? )", "藥妝 藥局"), (r"cooking class", "料理教室 廚藝課"), (r"helistar|helicopter", "直升機"), (r"\bgolf\b", "高爾夫"), (r"\byoga\b", "瑜珈"), (r"(scooter|motor ?bike).{0,8}rent", "租機車"), (r"cycling|e-?bike|bicycle", "租腳踏車 單車行程"), (r"\bgallery\b", "藝廊"), (r"ឱសថស្ថាន|\bpharmac(y|ie)\b", "藥局"), (r"បោកអ៊ុត|\blaundry\b", "洗衣"), (r"balloon", "熱氣球 日出"), (r"zipline", "叢林滑索 飛索"), (r"quad|\batv\b", "沙灘車 越野車 ATV"),
           (r"horse", "騎馬"), (r"(boat|floating village).{0,20}(tour|trip)|express boat", "洞里薩湖 遊船"), (r"tuk ?-?tuk(?!.*(pub|cocktail))", "嘟嘟車 包車"), (r"sunrise tour|angkor.{0,20}tour|temple tour", "一日遊 吳哥窟行程 包車"), (r"\bcircus|apsara (show|theat|dance)", "表演 馬戲團 仙女舞"), (r"pottery", "陶藝 手作")],
    "LA": [*_WORLD, _MASSAGE, _CHANGE, (r"^(m-?point|home ideal|rimping|parkson|kok ?kok|big ?c|j-?mart|phimphone)", "超市 便利商店"), (r"pharmacy|ຂາຍຢາ", "藥局"), (r"ock pop tok|weav|textile|silk", "織品 寮國織布 伴手禮"), (r"cooking (class|school)", "料理教室"), (r"elephant", "大象 大象營"), (r"(mekong|slow boat|sunset|river).*(cruise|boat|tour)|slow ?boat", "湄公河遊船 遊船"), (r"kayak|trek|zip ?line|green discovery", "獨木舟 健行 一日遊"), (r"tours?\b|travel", "一日遊 行程"), (r"(motor|bike|scooter).*(rent|hire)|rent.*(motor|bike|scooter)", "租機車 租腳踏車")],
    "MV": [*_WORLD, _MASSAGE, _CHANGE, *_SEA, (r"manta|whale ?shark|dolphin|shark", "魟魚 鯨鯊 海豚 出海"), (r"sea ?plane|trans maldivian|manta air", "水上飛機"), (r"speed ?boat|ferry|transfer", "快艇 接駁船"), (r"excursion|safari|\btours?\b|fishing", "出海 一日遊 跳島"), (r"super ?mart", "超市"), (r"pharmacy", "藥局"), (r"submarine", "潛水艇")],
    "PW": [*_WORLD, _MASSAGE, *_SEA, (r"^(neco marine|sam'?s (dive )?tours?|fish ?n ?fins|impac|cruise control|palau east|belau tour)", "潛水 浮潛 一日遊 出海"), (r"dolphins? pacific", "海豚 海豚灣"), (r"tours?\b", "一日遊 行程")],
    "JP": [
        ("^ユニクロ|^UNIQLO", "優衣庫 UNIQLO 衣服 服飾"), ("^(GU|ジーユー)( |$|　)", "GU 衣服 服飾"), ("^無印良品|^MUJI", "無印良品 MUJI 生活用品"), ("^(ザ・?)?ダイソー|^DAISO", "大創 百元商店 生活用品"), ("^セリア( |$)|^Seria|キャンドゥ|Can★Do", "百元商店 生活用品"), ("^(3COINS|スリーコインズ|3 COINS)", "3COINS 三百元商店 雜貨 生活用品"),
        ("^(\\S{0,4}[ 　]?)?ロフト( |$)|^LOFT|ロフト$", "LOFT 文具 雜貨 生活用品"), ("^東急ハンズ|^ハンズ|^HANDS|ハンズ\\S{0,5}店$", "東急手創館 HANDS 文具 雜貨 生活用品"), ("^ビックカメラ|^BicCamera|^ビックロ|^Bic ?Camera", "BicCamera Bic Camera 電器 家電 藥妝"), ("^ヨドバシ|^Yodobashi", "友都八喜 Yodobashi 電器 家電"),
        ("^(ヤマダ(電機|デンキ)|LABI|エディオン|ジョーシン|Joshin|ケーズデンキ|ノジマ|ソフマップ|コジマ(?= |　|$|×|\\S{1,8}店$))", "電器 家電"), ("^ABC-?MART|^ABCマート", "ABC-MART 鞋店 球鞋"), ("^(しまむら|ファッションセンターしまむら)", "思夢樂 衣服 服飾"), ("^ニトリ", "宜得利 家具 居家 生活用品"), ("^フランフラン|^Francfranc", "Francfranc 居家 雜貨 生活用品"),
        ("^ブックオフ|^BOOK ?OFF", "BOOKOFF 二手書 二手 書店"), ("^まんだらけ|^らしんばん|^駿河屋|^ジャングル", "動漫 公仔 二手 玩具 模型"), ("^(セカンドストリート|2nd STREET|トレファク|トレジャーファクトリー|ハードオフ|オフハウス|ホビーオフ|モードオフ)", "二手 二手店 古著"), ("古着|^(WEGO|キンジ|シカゴ|サンタモニカ|フラミンゴ)( |$)|[Vv]intage|VINTAGE", "古著 二手 衣服"), ("^(コメ兵|大黒屋|ブランドオフ|ブランディア|なんぼや)", "二手名牌 二手 精品"),
        ("^トイザらス|^トイザ|^ハンリーズ|おもちゃ", "玩具 玩具反斗城 親子"), ("^西松屋|^アカチャンホンポ|^バースデイ|^ミキハウス", "嬰兒用品 童裝 親子"), ("ガチャガチャ|ガチャポン|ガシャポン|カプセルトイ|カプセルステーション|#?C-pla", "扭蛋 轉蛋"), ("^アニメイト|^animate", "安利美特 animate 動漫"), ("^(ヴィレッジヴァンガード)", "雜貨 書店"),
        ("^(タイトー(ステーション|Ｆ)|GiGO|namco|モーリーファンタジー|ラウンドワン)", "電玩 夾娃娃 遊戲場"), ("^(ポケモンセンター|ポケモンストア)", "寶可夢中心 寶可夢"), ("^どんぐり共和国", "吉卜力 橡子共和國 龍貓"), ("^(サンリオ|Sanrio)", "三麗鷗 凱蒂貓"), ("^(キデイランド|キディランド|KIDDY ?LAND)", "玩具 角色商品 雜貨"), ("^(Nintendo|ニンテンドー)", "任天堂 Nintendo"), ("^(ちいかわらんど)", "吉伊卡哇 角色商品"), ("ジャンプショップ|JUMP SHOP", "JUMP 動漫 海賊王"),
        ("^(蔦屋書店|TSUTAYA|紀伊國屋書店|紀伊国屋書店|ジュンク堂|丸善(?= |　|$|\\S{1,8}店$|ジュンク)|三省堂|有隣堂|書泉|八重洲ブックセンター|未来屋書店|くまざわ書店)", "書店 蔦屋 文具"), ("^(伊東屋|銀座 ?伊東屋|東京鳩居堂|世界堂|デルフォニックス|トラベラーズファクトリー|ナガサワ文具)|文具店$|文房具", "文具 文具店"),
        ("^(イオン(スタイル)?( |$|　|\\S{1,6}店$)|西友|SEIYU|ライフ[ 　]|マルエツ|サミットストア|業務スーパー|オーケー(?= |　|$|\\S{1,8}店$)|ロピア|LOPIA|マックスバリュ|まいばすけっと|成城石井|カルディ|KALDI|ダイエー|イトーヨーカドー|サンエー|タウンプラザかねひで|ユニオン[ 　]|玉出|スーパー玉出|万代[ 　]|フレスコ|ラルズマート|コープさっぽろ|マルナカ|平和堂(?= |　|$|\\S{1,8}店$)|バロー|サニー[ 　]|アピタ|MEGAドン)", "超市 大賣場 伴手禮"),
        ("^カルディ|^KALDI", "咖樂迪 KALDI 零食"), ("^(二木の菓子|おかしのまちおか|日本一のだがし)", "零食 伴手禮 餅乾"), ("^(ダイコクドラッグ|大国薬局)", "大國藥妝 藥妝 藥妝店"), ("^(OSドラッグ|マツモトキヨシ|サンドラッグ|ココカラファイン|スギ薬局|ツルハドラッグ|コクミン|キリン堂|トモズ|ウエルシア|ドラッグイレブン|サツドラ|サッポロドラッグ|クスリのアオキ|コスモス薬品|ドラッグコスモス)", "藥妝 藥妝店 藥局"), ("^(@cosme|アットコスメ|アインズ&トルペ|アインズ＆トルペ)", "美妝 化妝品 藥妝"),
        ("^(モンベル|mont-?bell|石井スポーツ|好日山荘|スノーピーク|Snow Peak|ワークマン)", "戶外用品 登山 露營用品"), ("^(Alpen|アルペン|スポーツデポ|ゼビオ|ヒマラヤ|スーパースポーツ)", "運動用品 球鞋"), ("^(ゾフ|Zoff|JINS|ジンズ|オンデーズ|OWNDAYS|金子眼鏡|999\\.?9)", "眼鏡 配眼鏡"), ("コインロッカー", "投幣置物櫃 寄物 行李寄放"), ("手荷物(預|一時)", "寄物 行李寄放"),
        ("^(てもみん|りらくる|ラフィネ|もみかる|ほぐしの達人|リラクゼーション)|もみほぐし|足つぼ|足裏マッサージ", "按摩 腳底按摩"), ("着物レンタル|レンタル着物|きもの(レンタル|レンタ)|浴衣レンタル|^(夢館|岡本|梨花和服|VASARA|和楽庵)( |$|　)", "和服 和服體驗 租和服 浴衣"), ("免税店|DUTY ?FREE|Tギャラリア|ラオックス|Laox", "免稅店"),
    ],
    "KR": [
        ("^유니클로", "優衣庫 UNIQLO 衣服 服飾"), ("^무인양품|^MUJI", "無印良品 MUJI 生活用品"), ("^(인생네컷|포토이즘|하루필름|포토그레이|셀픽스|포토시그니처|비룸|모노맨션|플랜비스튜디오|돈룩업|포토매틱|RGB포토)", "人生四格 四格照片 拍貼"), ("^(아트박스|ARTBOX)", "ARTBOX 文具 雜貨 紀念品"), ("^(교보문고|영풍문고|핫트랙스|알라딘 ?중고)", "書店 文具"), ("^(다비치|으뜸50|으뜸플러스|룩옵티컬|젠틀몬스터|Gentle ?Monster|블루엘리펀트|안경 ?매니져|1001안경)|안경(점|원)?$|안경 ", "眼鏡 配眼鏡"),
        ("^(무신사|MUSINSA|스파오|SPAO|탑텐|8세컨즈|에잇세컨즈|마리떼|마뗑킴|이미스|키르시|아더에러|커버낫|디스이즈네버댓|Mardi|마르디)", "衣服 服飾 韓國品牌"), ("^(ABC ?마트|에이비씨마트|슈마커|폴더|JD ?스포츠|나이키|아디다스)", "鞋店 球鞋"), ("^(카카오프렌즈|라인프렌즈|LINE ?FRIENDS|BT21|뽀로로|잔망루피|산리오)", "角色商品 紀念品 伴手禮"),
        ("^(이니스프리|에뛰드|미샤|더페이스샵|토니모리|네이처리퍼블릭|닥터자르트|롬앤|클리오|설화수|3CE|스타일난다|시코르|탬버린즈|논픽션|아모레)", "美妝 化妝品 保養品"), ("^(이마트|롯데마트|홈플러스|트레이더스|코스트코|농협 ?하나로|노브랜드)(?!24|.{0,3}에브리)", "超市 大賣場 伴手禮"), ("제로마트|ZERO ?MART", "樂天超市 超市 伴手禮"), ("환전(소|상)?$|환전소|머니박스|^MONEY ?BOX", "換錢 換匯"),
        ("면세점|DUTY ?FREE|Duty ?Free", "免稅店 免稅"), ("^(찜질방)|(찜질방|불가마)", "汗蒸幕 三溫暖 桑拿"), ("발 ?마사지|(타이|태국|전통) ?마사지|경락 ?마사지|스파( |$)", "按摩 SPA 腳底按摩"), ("한복(대여|체험|남|이야기|렌탈)?", "韓服 租韓服 韓服體驗"), ("악세사리|액세서리|주얼리|귀걸이|^못된고양이|^라템|^뉴뉴|NYUNYU", "飾品 耳環 配件"), ("^(뮤직코리아|위드뮤우|위드뮤|케이타운포유|케이팝|KPOP|K-?POP|메이크스타)", "韓星周邊 專輯 K-POP"), ("퍼스널 ?컬러", "個人色彩 色彩診斷"), ("짐 ?보관|러기지|세이펙스", "寄物 行李寄放"), ("^(정관장|한삼인)", "人蔘 紅蔘 伴手禮"),
    ],
    "TH": [*_WORLD, (_MASSAGE[0], "按摩 泰式按摩 腳底按摩 SPA"), _CHANGE, (r"^(tops(?! ?daily)|gourmet market|villa market|makro|แม็คโคร|foodland)", "超市 大賣場 伴手禮"), (r"^(naraya|นารายา)", "曼谷包 NaRaYa 伴手禮"), (r"muay ?thai|มวยไทย|(ลุมพินี|ราชดำเนิน).{0,8}มวย|boxing stadium", "泰拳"), (r"cabaret|calypso|tiffany.?s show|alcazar|คาบาเร่ต์|simon show", "人妖秀 表演"), (r"cooking class", "料理教室"), (r"ชุดไทย", "泰服 租泰服"), (r"^eveandboy|^beautrium|^karmart", "藥妝 美妝"), (r"elephant (sanctuary|nature|camp|jungle)|ปางช้าง", "大象 大象保護園")],
    "VN": [*_WORLD, _MASSAGE, _CHANGE, (r"(?<!\w)áo dài", "奧黛 越南國服"), (r"gội đầu", "洗頭 按摩"), (r"^(winmart(?! ?\+)|co\.?op ?mart|lotte mart|go!|big ?c|mega market|annam gourmet)", "超市 大賣場 伴手禮"), (r"^(guardian|watsons|hasaki|pharmacity|medicare)", "藥妝 藥妝店 美妝"), (r"cooking class", "料理教室"), (r"water puppet|múa rối", "水上木偶戲 表演")],
    "HK": [*_WORLD, _MASSAGE, _CHANGE, (r"^(百佳|惠康|wellcome|parknshop|city'?super|market place|donki|aeon|佳寶|759)", "超市 大賣場 零食"), (r"^(龍豐(?!閣)|卓悅|bonjour|莎莎|sasa|屈臣氏|watsons|萬寧|mannings|日本城)", "藥妝 藥妝店"), (r"^(誠品|eslite|商務印書館|三聯書店|中華書局)", "書店 文具")],
    "MO": [*_WORLD, _MASSAGE, _CHANGE, (r"^(新苗|來來|百佳|parknshop|澳門百佳|supermercado|royal supermarket)", "超市 大賣場"), (r"^(莎莎|sasa|屈臣氏|watsons|萬寧|mannings|卓悅)", "藥妝 藥妝店"), (r"^(鉅記|koi kei|咀香園|choi heong|晃記|最香)", "手信 伴手禮 杏仁餅"), (r"casino|娛樂場", "賭場")],
    "SG": [*_WORLD, _MASSAGE, _CHANGE, (r"^(ntuc )?fairprice|^cold storage|^sheng siong|^giant( |$)|^mustafa cent", "超市 大賣場 伴手禮"), (r"^(guardian|watsons|unity pharmacy)", "藥妝 藥妝店"), (r"^(kinokuniya|popular book|紀伊)", "書店 文具"), (r"charles ?& ?keith|小ck", "小CK CHARLES & KEITH 包包 鞋店"), (r"^(irvins|bengawan solo|bee cheng hiang|lim chee guan|old seng choong|kele)", "伴手禮 肉乾 鹹蛋魚皮")],
    "MY": [*_WORLD, _MASSAGE, _CHANGE, (r"^(aeon( |$)|lotus'?s|giant( |$)|jaya grocer|village grocer|mydin|econsave|nsk)", "超市 大賣場 伴手禮"), (r"^(guardian|watsons|caring pharmacy|sasa)", "藥妝 藥妝店"), (r"^(vincci|charles ?& ?keith|padini)", "鞋店 包包 服飾"), (r"^(beryl'?s|harriston|royal selangor|ghee hiang|him heang)", "伴手禮 巧克力 豆沙餅")],
    "PH": [*_WORLD, _MASSAGE, _CHANGE, (r"^(sm supermarket|sm hypermarket|robinsons supermarket|puregold|landers|s&r|rustan'?s|metro supermarket|the landmark)", "超市 大賣場 伴手禮"), (r"^(watsons|mercury drug|southstar)", "藥妝 藥局"), (r"kultura|pasalubong|island souvenirs", "伴手禮 紀念品"), (r"\bdiv(e|ing|ers)\b|scuba|freediv", "潛水 浮潛"), (r"island hopping", "跳島 浮潛")],
}
# 名字像、其實不是給遊客去的。
NOT_STORES = (r"株式会社|本社|求人|物流|倉庫|センター事務|駐車場|ATM|\batm\b|買取専門|薬剤師|調剤|整体|整骨|接骨|鍼灸|スクール|養成|学院|本部$|工場|営業所|주식회사|㈜|물류|학원|주차장|본사|아카데미|협회|왁싱|출장|"
              r"academy|school|training|course|therapist|chairs?\b|equipment|supply|supplier|distributor|wholesale|\bco\.,? ?ltd|company|\bpets?\b|\bdogs?\b|grooming|\bcars?\b|\bnails?\b|\bhair\b|salon|aesthetic|สุนัข|รถ|寵物|\bwash\b|\bmotor|\bdental|\bbag spa|hairdress|ขยะ|สนามยิงปืน|สนามฟุตบอล|駐輪|credit|wellness|บริษัท|จำกัด|โรงเรียน|công ty|warehouse|office|head ?quarter|logistic|clinic|คลินิก|hospital|"
              r"warehouse|parking|18\+|adult|nuru|soapy|erotic|escort|sensual|tantra|happy ending|full body to body|อาบอบนวด|b2b|gay|lingam|outcall|home service|delivery|ghế|học|đào tạo|tại nhà|điện máy")
# 按摩、寄物這種來源很亂，可信度要高一點；其他照一般的。
SURE = {"按摩": 0.85, "洗頭": 0.85, "換錢": 0.8, "眼鏡": 0.8, "飾品": 0.85, "古著": 0.8, "韓服": 0.8, "和服": 0.8}

# ---- 國外每一國共用（2026-12-25，拿約 250 個常搜的詞在歐美澳 18 個、亞洲 11 個城市試搜後補的；shops_abroad.py 併進每一國） ----
# 同一種東西的別的叫法：有「韓式」搜「韓式料理」找不到這種。
SAME["ALL"].update({
    "壽司": "生魚片 日式料理", "日本料理": "日式料理", "韓式": "韓式料理 韓國菜", "泰式": "泰式料理 泰國菜", "越式": "越南料理 越南菜", "印度": "印度料理 印度菜", "中式": "中餐 中華料理", "台灣菜": "台灣料理",
    "法式": "法國料理", "義大利菜": "義大利料理", "義大利麵": "義大利料理", "西班牙菜": "西班牙料理", "墨西哥菜": "墨西哥料理", "塔可": "塔可餅 捲餅", "希臘菜": "希臘料理", "土耳其菜": "土耳其料理", "中東菜": "中東料理",
    "美式": "美式餐廳", "夏威夷菜": "夏威夷料理", "夏威夷生魚飯": "波奇飯 波奇碗", "巴西莓果碗": "阿薩伊碗", "珍珠奶茶": "手搖飲 飲料店", "調酒": "雞尾酒", "葡萄酒": "紅酒", "高空酒吧": "屋頂酒吧", "豬肋排": "肋排", "餃子": "水餃",
    "蒜蓉蝦": "大蒜蝦", "蛋料理": "班尼迪克蛋", "維也納炸肉排": "維也納炸豬排", "果汁": "冰沙", "小吃": "街頭小吃", "美食街": "美食廣場", "素食": "蔬食", "沙拉": "健康餐", "燻鮭魚貝果": "煙燻鮭魚", "烤豬腳": "豬腳",
    "寄放行李": "行李寄放", "球鞋": "運動鞋 鞋子", "鞋店": "鞋子", "租腳踏車": "腳踏車 單車出租", "精品": "名牌", "化妝品": "彩妝 美妝", "二手": "二手店", "珠寶": "首飾",
    "義式": "義大利料理", "台灣": "台灣料理", "馬來菜": "馬來西亞料理", "印尼菜": "印尼料理", "手搖": "手搖飲", "餃子の王將": "水餃", "藥局": "藥房",
})
SHARED_FOOD = [
    (r"korean.{0,12}(bbq|barbe|grill)|\bk-? ?bbq|\bgogi|galbi|kalbi|bulgogi", "韓式烤肉 烤肉"), (r"korean fried|bonchon|pelicana|kyochon|bb\.?q chicken", "韓式炸雞 炸雞"), (r"kimchi", "泡菜 韓式料理"), (r"bibimbap", "石鍋拌飯 韓式料理"), (r"donburi|gyudon|katsudon|yoshinoya|sukiya\b", "丼飯 牛丼"), (r"^(?!.*(sushi|gyu|kushi)).*katsu\b|tonkatsu", "日式炸豬排 炸豬排"), (r"gyu ?katsu", "炸牛排"), (r"kushi ?katsu", "炸串"),
    (r"coco ?ichi", "日式咖哩 咖哩飯"), (r"sashimi", "生魚片"), (r"omakase", "無菜單料理 壽司"), (r"matcha", "抹茶"), (r"\bmochi\b|warabimochi", "麻糬"), (r"beef noodle|牛肉[麵面]|lan ?zhou|兰州|蘭州|hand.?pull|la ?mian\b|biang", "牛肉麵 手工麵 蘭州拉麵"), (r"fried rice|炒[飯饭]", "炒飯"),
    (r"soup dumpling|xiao ?long ?(bao|dump)|\bxlb\b|小[籠笼]包", "小籠包"), (r"xiao ?long ?kan|小[龙龍]坎", "川式火鍋 麻辣鍋 火鍋"), (r"(peking|beijing|roast) duck|烤[鴨鸭]", "北京烤鴨 烤鴨"), (r"ma ?la ?tang|麻辣[燙烫]|yang ?guo ?fu|zhang ?liang", "麻辣燙"), (r"skewer|烧烤|燒烤", "串燒 中式燒烤"), (r"risott", "燉飯"), (r"canel[ée]", "可麗露 甜點"), (r"tiramis", "提拉米蘇"), (r"churr[oe]", "吉拿棒"),
    (r"mussel|\bmoules\b|^léon$|^l[ée]on de bruxelles|belgo", "淡菜"), (r"caviar", "魚子醬"), (r"truff(e|le)|tartuf", "松露"), (r"olive oil|olio d.oliva", "橄欖油"), (r"\bjazz\b", "爵士酒吧 爵士樂 現場音樂"), (r"night ?club|discoth", "夜店 夜總會"), (r"gluten.?free|sans gluten|senza glutine|sin gluten|glutenfrei", "無麩質"),
    (r"food ?(court|hall)", "美食廣場 美食街"), (r"\bwhiske?y", "威士忌"), (r"apple pie", "蘋果派"), (r"smoothie", "冰沙"), (r"burrito|\bwraps?\b", "捲餅"), (r"\bfries\b|\bfrites\b|frit(erie|uur)", "薯條"), (r"mac.{0,5}cheese", "起司通心粉"), (r"hot chocolate|chocolat chaud", "熱巧克力"), (r"milk ?shakes?|\bshakes\b", "奶昔"),
    (r"sourdough", "酸種麵包 麵包"), (r"cinnamon|cinnabon", "肉桂捲"), (r"cr[eè]me br[uû]l", "烤布蕾"), (r"wagyu", "和牛"), (r"rib ?eye|prime rib", "肋眼牛排 牛排"), (r"\bfries?d chicken", "炸雞"), (r"beer ?(garden|hall)|biergarten", "啤酒花園 啤酒"),
]
SHARED_STORES = [
    (r"(vat|tax.?free).{0,4}refund|tax refund (lounge|cent)|^global blue|^planet (tax|payment)", "退稅"), (r"^(?!american vintage|.*donation).*\bvintage\b(?!.*(donation|wine|cellar|car|poster|furnitur|print|frame|jewel))|thrift|^goodwill(?!.*donation)|^humana( |$)|^episode$|kilo ?shop|^beyond retro|^buffalo exchange|^crossroads trading|^oxfam", "古著 二手衣 二手店"), (r"^(rimowa|samsonite|tumi)( |$)", "行李箱"),
    (r"^(sunglass hut|ray.?ban|gentle monster|warby parker|oakley)", "太陽眼鏡 眼鏡"), (r"^omega( (boutique|watch|store).*)?$|^(rolex|swatch|tag heuer|breitling|tissot|longines|bucherer|tourneau|watches of switzerland)( |$)", "手錶 名錶"), (r"^lululemon", "瑜珈褲 運動服 lululemon"), (r"^(jo malone|le labo( |$)|byredo|diptyque|penhaligon)", "香水 香氛 伴手禮"), (r"^(kiehl|aesop|l.occitane|the body shop(?!.*(repair|collision|auto))|the ordinary|rituals)", "保養品 伴手禮"),
    (r"^(the north face|patagonia|arc.?teryx|mammut|fj[aä]llr[aä]ven)( |$)|^rei( co-?op)?$", "戶外用品 登山用品 衣服"),
]
# 來源的分類準、店名看不出來的：分類 → （店名要有的字、不能有的字、可信度、中文詞）。
_CAR = r"レンタカー|렌터카|렌트카|เช่ารถ|cho thuê xe|租車|\b(hertz|avis|budget|sixt|europcar|enterprise|alamo|national car|thrifty|dollar|goldcar|centauro|zipcar|green motion|east coast car|jucy|rent-?a-?car|car (rental|hire))\b"
SHARED_PATHS = {
    "laundromat": (r"コインランドリー|コインウォッシュ|빨래방|코인 ?(워시|런드리)|ร้านสะดวกซัก|ซักผ้า|giặt|自助洗衣|洗衣|dobi|laund|lav(erie|ander)|wasch|wasserett|wash|bugader|pr[áa]deln|speed queen", r"cleaners|dry ?clean|car wash|supply|equipment|service$", 0.8, "自助洗衣 洗衣店"),
    "car_rental_service": (_CAR, r"truck|limo|sales|chauffeur|corporate|office|exotic|luxury", 0.85, "租車"),
    "dance_club": (r"クラブ|클럽|ナイト|club|disco|\bnight|fabric|ministry of|razzmatazz|pacha|opium|sutton|sala apolo|heaven|xoyo|marquee|omnia|xs\b|hakkasan|zouk|\bivy\b|webster hall|la mama|escape|paradiso|melkweg|karlovy|duplex|flex$|prater ?dome|grelle|volksgarten|rex club|queen|home the venue", r"luxury|exclusive|\bktv|karaoke|hostess|キャバ|ホスト|スナック|girls|massage|strip|gentlem|golf|country club|social club|dance (school|studio|academy)|ballroom|youth|\bdj\b|swing", 0.85, "夜店 夜總會"),
    "bookstore": (r"book|libr(airie|eria|er[ií]a)|llibre|buch|knih|boek|shakespeare|livr", r"christian|bible|publish|comic|college|university|facebook|bookkeep|booking|\binc\b|\bltd\b|\bllc\b|law\b|adult", 0.9, "書局 書店"),
    "music_and_dvd_store": (r"レコード|ディスク|레코드|음반|唱片|vinyl|record|vinyl|disc|disqu|rough trade|amoeba|\bhmv\b|plat(en|ten)", r"former|studio|school|lesson|corp|\binc\b|\bllc\b|management|production|instrument", 0.85, "唱片行 黑膠唱片"),
    "camera_and_photography_store": (r"カメラ|카메라|相機|攝影器材|กล้อง|camera|leica|\bcanon\b|\bnikon\b|\bsony\b|lomography", r"studio|wedding|booth|walgreens|cvs|passport|production|repair|rental", 0.85, "相機 攝影器材"),
    "movie_theater": (r"シネマ|映画|ピカデリー|시네마|영화관|cgv|메가박스|戲院|影城|影院|โรงภาพยนตร์|เมเจอร์|rạp|\bsf\b|major|golden village|gsc|tgv|cine|cinema|kino|theat|movie|\bamc\b|regal|odeon|vue\b|curzon|everyman|hoyts|event|imax|path[ée]|gaumont|\bugc\b|mk2|yelmo|uci\b|alamo", r"studio|production|festival|media|office|magazine|hospitality|\bltd\b|\binc\b|\bllc\b|association|former|closed", 0.85, "電影院"),
    "stadium_arena": (r"スタジアム|アリーナ|ドーム|球場|競技場|국기관|国技館|경기장|야구장|체육관|월드컵|運動場|體育館|สนาม(กีฬา|ศุภ)|ราชมังคลา|sân vận động|\bdome\b|stadium|stadion|stade\b|stadio|arena|camp nou|estadi|\bfield$|garden$|ballpark|\bpark$|oval$|cricket ground|coliseum", r"school|high|college|parking|gate|section|suite|ticket|box office|hotel|entrance|lot\b|\binc\b", 0.9, "球場 體育館 看球賽"),
    "bike_rental": (r"サイクル|自転車|자전거|單車|单车|จักรยาน|xe đạp|bike|cycl|v[ée]lo|fiets|bici|fahrrad|rad\b|\bkolo", r"citi ?bike|シェア|ポート|コミュニティ|santander|lime\b|station|dock|motor|repair|\bbcycle|bikeshare|bike share|v[ée]lib", 0.85, "租腳踏車 腳踏車 單車出租"),
    "boat_tour": (r"遊覧船|クルーズ|水上バス|유람선|크루즈|요트|遊船|天星小輪|เรือ|ล่องเรือ|du thuyền|thuyền|cruise|boat|sail|ferry|canal|river|harbou?r|bateau|barco|yacht|catamaran|schooner|schiff|rederij|lod[ěe]", r"office|party bus|charter|licen|school|sales|repair|storage|\binc\b|\bllc\b", 0.8, "遊船"),
    "casino": (r"casino", r"night|party|rental|event|bet\w*mgm|online|supply|parking|\binc\b|\bllc\b", 0.9, "賭場"),
    "comedy_club": (r"comedy|laugh|improv|second city", r"\binc\b|\bllc\b|school|class", 0.85, "脫口秀 喜劇 表演"),
    "escape_room": (r"脱出|방탈출|이스케이프|密室|逃脫|escape|room|puzzle|exit", r"\bbar\b|corporate", 0.85, "密室逃脫"),
    "toy_store": (r"toy|jouet|juguet|giocatt|spielzeug|speelgoed|hra[čc]k|hamleys|lego|disney|joguin|build-?a-?bear|jellycat", r"adult|sex|\bdog|repair|\binc\b|\bllc\b|wholesale", 0.8, "玩具 玩具店"),
    "electronics_store": (r"^apple\b(?!.*(repair|service|bank|fix|auth|electr|rental|tech))", r"repair|iphone", 0.85, "蘋果專賣店 蘋果 3C"),
}

# ---- 海灘、瀑布、步道、碼頭、纜車（2026-12-25，國外每一國共用） ----
# 來源有這些分類，但混了很多個人打卡（「Beach!!」「在沙灘發呆」）和飯店，所以分類、名字都要像才收；沒地址是正常的。
# （來源分類（None＝不看分類，只排除吃的、買的）, 名字要有的字, 可信度, 中文詞）
_BEACH = (r"\bbeach( park)?\b|ビーチ|海水浴場|[のヶ]?浜$|海岸$|海灘|沙灘|泳灘|해수욕장|해변|หาด|\bbãi (biển|tắm|sau|trước)|biển |\bpantai\b|\bplatja\b|\bplaya\b|\bplage\b|\bspiaggia\b")
NATURE = [
    ({"beach"}, _BEACH, 0.7, "海灘 沙灘"),
    ({"waterfall"}, r"\b(water)?falls?\b|cascade|滝$|瀑布|폭포|น้ำตก|\bthác\b|air terjun|tegenungan", 0.7, "瀑布"),
    ({"hiking_trail"}, r"\btrail(head)?\b|\bwalk$|\btrack\b|遊歩道|登山道|ハイキングコース|步道|山徑|郊遊徑|둘레길|올레길?|탐방로|산책로|숲길|등산로|\bpath$", 0.75, "步道 健行"),
    ({"cave"}, r"\bcaves?\b|\bcavern|鍾乳洞|洞窟|[^山]洞$|동굴|ถ้ำ|\b(hang|động)\b|\bg[ou]a\b", 0.7, "洞穴"),
    ({"pier", "quay"}, r"\bpier\b|\bwharf\b|\bjetty\b|桟橋|碼頭|码头|선착장|ท่าเ(ที|รื)|\bbến (tàu|cảng)", 0.8, "碼頭"),
    ({"botanical_garden"}, r"botanic|arboretum|植物園|식물원|수목원|สวนพฤกษ|japanese garden|日本庭園", 0.8, "植物園 花園"),
    (None, r"\b(scenic )?(lookout|viewpoint|observation deck|skydeck)\b|展望[台臺所]$|전망대|จุดชมวิว|觀景[台臺]|瞭望[台臺]", 0.8, "觀景台 展望台"),
    (None, r"(?<!classic )cable ?car( (station|terminal|museum|turnaround))?$|\bcableway\b|aerial tram(way)?|\bropeway\b|ロープウ[ェエ][イー]|ケーブルカー|케이블카|กระเช้าลอย|纜車|\bfuni(cular|colare|kul[áa]r)|t[ée]l[ée]ph[ée]rique|\bteleferic|^cáp treo", 0.75, "纜車"),
    (None, r"[가-힣] ?(출렁다리|구름다리)$", 0.7, "吊橋"),
    (None, r"[가-힣] ?스카이워크$", 0.7, "天空步道 觀景台"),
    (None, r"[가-힣] ?레일바이크$", 0.7, "鐵路自行車 鐵道自行車"),
    (None, r"[가-힣] ?모노레일$", 0.7, "單軌電車"),
    (None, r"[가-힣] ?등대$", 0.75, "燈塔"),
]
NOT_NATURE = (r"corporation|research|บริษัท|ร้าน|hotel|hostel|resort|villa|bungalow|\binn\b|suites?\b|apartment|condo|residen|homestay|guest ?house|airbnb|ホテル|旅館|民宿|호텔|펜션|โรงแรม|khách sạn|酒店"
              r"|\bclub\b|\bbars?\b|\bcaf[eé]\b|coffee|restaurant|grill|kitchen|pizza|\btours?\b|travel|ticket|\bvé\b|giá|đại lý|rental|parking|駐車場|停車場|주차장|\bshop\b|store|market|surf|school|\bspa\b|massage"
              r"|volley|tennis|soccer|football|bowling|basketball|court|playground|toilet|restroom|shower|bathroom|life ?(guard|saving)|patrol|church|clinic|dental|office|real estate|realty|\binc\b|\bllc\b|\bltd\b|株式会社|公司"
              r"|\broad\b|\brd\.?$|street|\bst\.?$|avenue|blvd|boulevard|highway|bus stop|駅$|\bstation \d|zone ?\d|\btower \d|soi |dog|wedding|festival|party|sunset$|sunrise$|cruise|tailor|liquor|chorus|souvenir|救援|\bnear\b|\bmy\b|\bour\b|\bhome\b|\blife\b|\bwith\b|[!?~。，,：:#@❤️…]"
              r"|group|association|foundation|corner|estate|village|center|centre|plaza|mall|house$|cottage|lounge|deli\b|mart\b|gym|fitness|yoga|dive|diving|mortgage|studio|\brun$|\bon melrose|chabad|friends of|hiker|camping|jogging|jumbo|botanica |oaxaca|adelaide|燒烤|貨櫃|car park|customs|海關|珍寶")
# 打卡名字寫的是別的國家的（香港出現「釧路濕原展望台」「沖繩豐崎海灘」）。
NATURE_ELSEWHERE = {"JP": "沖繩|冲繩|沖縄|okinawa|釧路|北海道|hokkaido", "KR": "濟州|제주|jeju|釜山|busan", "TH": "phuket|普吉|krabi|samui", "ID": r"\bbali\b|峇里", "US": "hawaii|夏威夷|california", "AU": "sydney|雪梨", "VN": "da ?nang|峴港"}
# 打卡打錯地方的有名海灘：（名字, 緯度, 經度），離太遠的不收。
FAR_BEACHES = [("prevelly", -33.98, 114.99), ("ledge beach", -35.02, 118.00), ("goolwa", -35.52, 138.77), ("victor harb", -35.56, 138.62), ("aldinga", -35.27, 138.44), ("greenly", -34.35, 135.36),
               ("yanchep", -31.55, 115.63), ("rockingham", -32.27, 115.73), ("preston beach", -32.88, 115.65), ("dunvegan", 57.50, -6.64), ("marbella", 36.51, -4.88),
               ("waikiki", 21.276, -157.827), ("santa monica", 34.01, -118.50), ("venice beach", 33.985, -118.473), ("malibu", 34.03, -118.72), ("bondi", -33.891, 151.277), ("manly", -33.797, 151.289),
               ("patong", 7.896, 98.296), ("kuta", -8.718, 115.169), ("haeundae", 35.159, 129.160), ("해운대", 35.159, 129.160), ("광안리", 35.153, 129.119), ("miami", 25.79, -80.13), ("huntington beach", 33.655, -118.0), ("newport beach", 33.61, -117.93), ("marina del rey", 33.98, -118.45), ("copacabana", -22.97, -43.18),
               ("boracay", 11.96, 121.92), ("my khe", 16.06, 108.247), ("palawan", 1.249, 103.822), ("maui", 20.8, -156.4), ("lake tahoe", 39.1, -120.0), ("railay", 8.012, 98.838), ("nusa dua", -8.80, 115.23)]

# ---- 亞洲再補一輪（2026-12-26，拿約 100 個常搜的詞在 65 個小一點的地方試搜後補的；歐洲、澳洲、美國不用） ----
SAME["ALL"].update({"青旅": "青年旅館 背包客棧", "冬陰功": "冬蔭功", "冬蔭功": "冬陰功", "海南雞飯": "雞飯", "租機車": "租摩托車"})
ASIA_FOOD = [
    (r"우동|\budon\b|อูด้ง", "烏龍麵"), (r"메밀|막국수|\bsoba\b", "蕎麥麵"), (r"텐동|튀김|덴푸라|tempura|\btendon\b", "天婦羅 炸物"), (r"덮밥|돈부리|텐동|규동|사케동|ข้าวหน้า", "丼飯 蓋飯"), (r"카이센동|회덮밥", "海鮮丼 生魚片蓋飯"),
    (r"볶음밥|\bnasi goreng|cơm (chiên|rang)|ข้าวผัด", "炒飯"), (r"랍스터|바닷가재|\blobster|tôm hùm|กุ้งมังกร|ロブスター", "龍蝦"), (r"월남쌈|spring rolls?\b|gỏi cuốn|chả giò|nem (nướng|rán|lụi|cua)|\bram cuốn|\bpopiah|\blumpia|ปอเปี๊ยะ", "春捲"),
    (r"반미|\bb[aá]nh m[iì]\b|バインミー", "越南麵包 法國麵包"), (r"\bsatay\b|\bsate\b|สะเต๊ะ", "沙嗲"), (r"bak ?kut ?teh|肉骨茶", "肉骨茶"), (r"tom ?yum|ต้มยำ|똠얌|トムヤム", "冬陰功 酸辣湯"), (r"กะเพรา|กระเพรา|ka ?-?phrao|kra ?-?pao\b", "打拋豬 打拋飯"),
    (r"mango sticky|ข้าวเหนียวมะม่วง", "芒果糯米飯"), (r"cơm gà(?! rán)|nasi ayam|chicken rice|ข้าวมันไก่", "海南雞飯 雞飯"), (r"cơm tấm", "碎米飯 排骨飯"), (r"(?<!taiwan )\bcua\b(?! hàng)|\bghẹ\b|\bcrabs?\b", "螃蟹"),
]
ASIA_PLACES = [(r"灯台|ประภาคาร|hải đăng|\blighthouse|mercusuar", "燈塔"), (r"リゾート|리조트", "度假村"), (r"hostel|ホステル|호스텔|backpacker", "青旅 青年旅館 背包客棧")]
# 跟 SHARED_PATHS 一樣：分類 →（店名要有的字、不能有的字、可信度、中文詞）。
_RENT = r"(motor ?-?(bike|cycle)s?|scooters?|\bbikes?|moped).{0,12}(rent|hire)|(rent|hire).{0,14}(motor|scooter|bike|moped)|thuê xe máy|เช่า(รถ)?(มอเตอร์ไซ|จักรยานยนต์)|오토바이|スクーター|レンタルバイク|バイクレンタル|(?<!サイクル)レンタルスクーター"
_DRUG = r"약국|nhà thuốc|ร้านขายยา|ร้านยา|เภสัช|ฟาสซิโน|fascino|pharmac(y|ie)|farmasi|apotek|apotik|\bboots\b|藥房|藥局|药房"
ASIA_PATHS = {
    "scuba_diving_center": (r"ダイビング|ダイブ|ダイバー|다이빙|다이브|다이버|스쿠버|ดำน้ำ|\blặn\b|\bdiv(e|ers?|ing)\b|scuba|snorkel|padi", r"equipment|wholesale|เครื่องมือ|\bbar\b|sky ?div", 0.75, "潛水 浮潛 水肺潛水"),
    "motorcycle_rental_service": (_RENT + r"|rent|thuê|เช่า", r"repair|sale|sửa|\bcar only", 0.75, "租機車"),
    "motorcycle_dealer": (_RENT, r"repair|sửa|買取|販売", 0.8, "租機車"),
    "karaoke_venue": (r"カラオケ|ジャンカラ|まねきねこ|ビッグエコー|big ?echo|歌広場|コート・?ダジュール|노래방|노래연습장|코인노래|코노", r"スナック|喫茶|パブ|教室|居酒屋|ラウンジ|クラブ|同好会|設備|bar|バー|呑み|도우미|유흥|룸|가요|주점|클럽|타운", 0.8, "KTV 卡拉OK 唱歌"),
    "arcade": (r"ゲーム|ゲーセン|アミューズメント|アドアーズ|クレーン|오락실|게임|arcade|game|timezone|fun ?(station|world)|molly fantasy", r"パチンコ|パチスロ|スロット|マルハン|麻雀|성인|\bpc\b|피시|internet|shopping|hotel|center arcade|gam(e|ing) (shop|store)|cửa hàng|casino", 0.8, "遊戲場 電玩 夾娃娃"),
    "pharmacy": (_DRUG, r"調剤|animal|\bvet|thú y|สัตว์|동물|hospital|college|consult", 0.8, "藥局 藥房"),
    "drugstore": (_DRUG + r"|ドラッグ|サツドラ|ツルハ|コスモス|マツモトキヨシ|ゲンキー|サンキ", r"調剤|동물", 0.8, "藥妝 藥妝店 藥局"),
    "luggage_storage": (r"luggage|storage|荷物|手荷物|짐|locker|ฝากกระเป๋า|gửi hành lý|寄存", r"self.?storage|warehouse|moving", 0.75, "寄放行李 行李寄放"),
    "currency_exchange": (r"exchange|両替|환전|แลก|đổi tiền|兌換|找換|money", r"stock|crypto|bitcoin|forex|loan|\bfx\b", 0.8, "換錢 換匯 匯兌"),
    "ferry_boat_company": (r"フェリー|汽船|高速船|ferry|ferries|speed ?boat|express|여객|페리|유람선|เรือ|tàu|hydrofoil|jet", r"office only|cargo|logistic|shipping", 0.75, "渡輪 船票"),
    "indoor_playcenter": (r"키즈 ?카페|キッズ|アンパンマン|あそび|ボーネルンド|kid|play|toddler|jump|trampoline|khu vui chơi", r"school|academy|학교|유치원|保育|kids?.{0,2} club|hotel", 0.75, "親子 遊樂場 室內遊樂場"),
    "tour_operator": (r"(island|speed ?-?boat|snorkel|\bphi ?phi|similan|\bđảo\b|\blặn\b|เกาะ).{0,25}(tour|trip|hopping|excursion|cruise)|(tour|trip|cruise).{0,12}(island|đảo|snorkel)|ทัวร์.{0,8}(เกาะ|ดำน้ำ)|스노클", r"visa|office|\bbar\b", 0.75, "跳島 一日遊 浮潛"),
}
# 跟 NATURE 一樣，放成景點（種類 sight）；原本就收得到的不動。
ASIA_SIGHTS = [
    ({"museum", "history_museum", "science_museum", "childrens_museum", "art_museum", "design_museum", "military_museum"}, r"美術館|미술관|art museum|museum of (modern |contemporary |fine )?art|หอศิลป์|bảo tàng mỹ thuật", 0.8, "美術館"),
    ({"museum", "history_museum", "science_museum", "childrens_museum", "art_museum", "design_museum", "military_museum"}, r"博物館|資料館|記念館|歴史館|文学館|民俗館|科学館|ミュージアム|박물관|기념관|전시관|역사관|문학관|museum|muzium|พิพิธภัณฑ์|bảo tàng", 0.8, "博物館 展覽館"),
    ({"zoo", "safari_park", "petting_zoo", "wildlife_sanctuary"}, r"動物園|サファリ|동물원|สวนสัตว์|\bzoo\b|safari|sở thú|elephant (sanctuary|park|camp|jungle)", 0.8, "動物園 親子"),
    ({"aquarium"}, r"水族館|アクアリウム|아쿠아리움|수족관|aquarium$|aquaria\b|สถานแสดงพันธุ์สัตว์น้ำ|thủy cung", 0.85, "水族館 親子"),
    ({"water_park"}, r"ウォーターパーク|ウォーターランド|プール$|워터파크|물놀이|water ?(park|world)|สวนน้ำ|công viên nước|splash|slide", 0.8, "水上樂園 樂園 親子"),
    ({"amusement_park", "theme_park"}, r"遊園地|ランド$|パーク$|놀이공원|랜드$|월드$|theme park|amusement|\bpark$|\bland\b|\bworld\b|สวนสนุก|công viên", 0.85, "樂園 遊樂園 親子"),
    ({"theatre_venue", "performing_arts_venue", "opera_house"}, r"劇場$|劇場[ (（]|歌舞伎座|能楽堂|文楽|演舞場|극장$|국악당|劇院|戲院$|大會堂|\btheat(re|er)s?\b|playhouse|opera house|puppet|โรงละคร|เธียเตอร์|nhà hát|múa rối|teatr", 0.8, "劇院 劇場 看戲 表演"),
    ({"theatre_venue", "performing_arts_venue", "music_venue"}, r"コンサートホール|音楽堂|シンフォニーホール|콘서트홀|아트홀|예술의전당|예술회관|音樂廳|演藝廳|concert ?hall|philharmonic hall|symphony hall|recital hall|nhạc viện", 0.8, "音樂廳 音樂會 表演"),
    ({"ice_skating_rink", "skating_rink"}, r"スケート(場|リンク|センター)|アイス(アリーナ|リンク|スケート)|スケ(ート)?場|아이스(링크|아레나)|빙상장|스케이트장|溜冰|滑冰|冰上|\bice\b|\brink\b|ลานสเก็ต|ไอซ์สเก็ต|trượt băng", 0.75, "溜冰場 溜冰 滑冰"),
    ({"boat_tour", "ferry_boat_company", "ferry_service", "ferry_terminal"}, r"遊覧船|観光船|屋形船|水上バス|クルーズ|フェリー|汽船|渡船|유람선|크루즈|여객터미널|페리|\bcruises?\b|\bferr(y|ies)\b|boat (trip|tour)s?|fast ?boat|\bjunk\b|bum ?boat|渡輪|遊船|小輪|碼頭|du thuyền|tàu cao tốc|ท่าเรือ|ล่องเรือ", 0.75, "遊船 坐船 渡輪"),
    ({"hot_springs", "public_bath_house"}, r"温泉|溫泉|온천|hot ?springs?|onsen|น้ำพุร้อน|air panas|suối (nước )?(khoáng )?nóng", 0.75, "溫泉 泡湯"),
    ({"farm", "fruit_farm", "orchard"}, r"vườn dâu|dâu tây|strawberr|いちご|딸기|สตรอเบอ", 0.7, "草莓園 採草莓"),
    ({"farm", "ranch", "attraction_farm", "dairy_farm"}, r"牧場|목장|\branch\b|sheep|alpaca|ฟาร์มแกะ|cừu", 0.75, "牧場 親子"),
    ({"farm", "orchard", "fruit_farm"}, r"りんご園|ぶどう園|果樹園|観光農園|果物狩り|みかん園|さくらんぼ|체험농장|과수원|fruit farm|orchard|สวนผลไม้", 0.75, "採果 果園"),
]
# 博物館類不套用海灘那張排除表（「Center」「House」是正常名字），只擋這些。
NOT_ASIA_SIGHTS = r"erotic|\bktv\b|night ?club|operati(ng|on) (theat|complex)|lecture theat|dressing room|guest ?house|市民劇場|子ども劇場|劇団|協会|協同組合|予約センター|営業所|llao|great world|shopping|hotel|resort|villa|homestay|ホテル|호텔|펜션|โรงแรม|khách sạn|\bcaf[eé]|coffee|커피|카페|restaurant|\bshops?\b|ショップ|売店|店$|store|ticket|parking|駐車場|주차장|入口|出口|前$|office|事務所|株式会社|有限会社|company|công ty|corporation|\bco\.|school|office|toilet|トイレ|\bgate\b|アパート|マンション|condo|apartment|\bzone\b|支店|大学|ペット|\bpets?\b|\bfish\b|熱帯魚|supply|駅$|estate|industrial|market|ตลาด|golf|driving|\bday \d|party|[!?~❤️#@]"

# ---- 歐洲、澳洲、紐西蘭、美國、加拿大的景點設施（2026-12-27）：來源分類很雜，分類和名字兩個都要像才收 ----
WEST_SIGHTS = [
    ({"theatre_venue", "performing_arts_venue"}, r"\btheat(re|er)s?\b|\bth[ée][âa]tre|\bteatro\b|\bteatre\b|theater\b|\bdivadlo\b|\btiyatro|\bopera\b|\bop[ée]ra\b|\boper\b|opernhaus|playhouse|schauspielhaus|sahnesi$", 0.85, "劇院 戲院 表演 看戲"),
    ({"music_venue", "performing_arts_venue", "theatre_venue", "band_orchestra_symphony"}, r"concert ?hall|symphony|philharmon|konzerthaus|konzertsaal|music hall|auditori(um|o)?\b|sala? de concerts?|konser salonu|concertgebouw|tonhalle|recital hall", 0.85, "音樂廳 音樂會 表演"),
    ({"ice_skating_rink", "skating_rink"}, r"\bice\b|\brinks?\b|eis(bahn|halle|lauf|sport|zauber|zentrum)|skat|patin|pattinaggio|ghiaccio|\bhielo\b|schaats|ijsbaan|brusl|\bbuz\b", 0.8, "溜冰場 溜冰 滑冰"),
    ({"ski_resort", "ski_resort_area"}, r"\bski\b|skigebiet|skiarena|ski ?paradise|snow|\bslopes?\b|\bpiste|ski ?(field|area)|\bmt\.? |\bmount\b|kayak merkezi", 0.8, "滑雪場 滑雪 雪場"),
    ({"boat_tour", "ferry_boat_company", "ferry_service", "ferry_terminal"}, r"\bboats?\b|cruises?\b|\bferr(y|ies)\b|schiff ?fahrt|bootsfahrt|\bbateaux?\b|battello|traghett|\bgolondrinas|rondvaart|rederij|\bvapur|\btekne|jet ?boat|sail(ing)?\b|\bplavby\b|\blod[eě]\b", 0.8, "遊船 坐船 渡輪"),
    ({"hot_springs", "water_park", "spa", "public_bath_house"}, r"hot (springs?|pools?)|thermal ?(bad|baths?|spa|pools?|springs?)|\btherme[ns]?\b|\bterme\b|\bthermes\b|kapl[ıi]ca", 0.8, "溫泉 泡湯"),
    ({"zoo", "safari_park", "wildlife_sanctuary", "petting_zoo"}, r"\bzoo\b|tierpark|tiergarten|wild(life|tier) ?(park|sanctuary|reserve)|bioparco|zoologi|safari park|hayvanat|city farm|\banimal park", 0.8, "動物園 親子"),
    ({"aquarium"}, r"aquarium$|\bsea ?life\b|acquario|aqu[aà]ri(o|um)?\b|akvaryum(u)?$", 0.85, "水族館 親子"),
    ({"water_park"}, r"water ?(park|world|slides?)|aqua ?(park|land)|\bwaterpark|wasserpark|su park[ıi]", 0.8, "水上樂園 親子"),
    ({"amusement_park", "theme_park"}, r"theme park|amusement|\blunapark|luna park|fun ?(park|fair)|freizeitpark|parc d.attractions|parque de atracciones|parco divertimenti|wonderland|trampolin|pretpark|adventure park", 0.85, "遊樂園 樂園 親子"),
]
# 學校、公司、社團、劇院裡的店。
NOT_WEST_SIGHTS = (r"amusements$|algerie|\bkyoto|orchestr|orkest|\bunion\b|\be\. ?v\.|\btrust$|escola|col·legi|institut|asociaci|associaci|associazione|sociedad|compa[ñn][ií]|companyia|compagnia|\bamics|freundeskreis|kulturverein|stichting|werkstatt|mobiles|\bgroup$|festival|academ|school|schule|scuola|escuela|[ée]cole|college|\bclass(es)?\b|course|lesson|kurs|\bclub\b|\bverein|society|association|foundation|stiftung|\binc\b|\bllc\b|\bltd\b|\bgmbh\b|\bag\b|company|\bco\b|management|production|agency|supply|supplies|equipment"
                   r"|repair|sales|dealer|marina|storage|construction|builder|design|consult|service|\boffice\b|\bschiffstation|hotel|hostel|apartment|suites?\b|restaurant|\bbars?\b|caf[eé]|bistro|grill|parking|parkhaus|car ?park|otopark|\bshop\b|store|pet ?shop|pharmac|dental|clinic|medical|hospital|surg|operating"
                   r"|cinema|\bkino\b|movie|\bimax\b|sinema|cine\b|home theat|church|workshop|rehears|studio|children.?s theatre group|\bskate ?(shop|board|park)|figure skating|hockey|costume|ticket|freight|cargo|yacht (sales|broker)|charter|cruise ?(planners|holidays|travel|center|centre|ship)|expedia cruises|fishing|insurance|massage|flat\b|dinghy")

# ---- 各國都補（2026-12-27）：（分類, 名字要有, 名字不能有, 最低可信度, 關鍵字）。名字很雜，每種各自排除 ----
FACILITIES = [
    ({"golf_course", "golf_club"}, r"golf ?(club|course|links|resort)|\bgolf (&|and|\+) |\blinks$|country club|ゴルフ(場|倶楽部|クラブ|コース|リゾート)|カントリー|컨트리 ?클럽|골프(장| ?클럽| ?리조트)|\bCC$|สนามกอล์ฟ|sân (gôn|golf)|高爾夫|哥爾夫|golfclub|golfplatz|golf de |golfbaan|club de golf|campo da golf", r"indoor|golfzon|수리|스쿨|레인지|파크$|\bpark$|\blab\b|インドア|室内|室內|실내|練習|연습|studio|スタジオ|스튜디오|academy|アカデミー|아카데미|school|スクール|lesson|레슨|simulat|screen|스크린|골프존|골프샵|virtual|trackman|toptracer|\bputt|パター|パーク ?ゴルフ|파크골프|park ?golf|\bmini|disc golf|\bbars?\b|バー\b|caf[eé]|hotel|hostel|condo|resid|villa|\brange\b|レンジ|driving|\btập\b|store|\bshop|ショップ|repair|fitting|equipment|cart|センター|office|society|association|tour|gym|fitness|工房|ガレージ|garage|ไดร์ฟ|hole \d|clubhouse restaurant|lounge|restaurant|\bspa\b|dealer|event", 0.75, "高爾夫球場 高爾夫 打球"),
    ({"campground"}, r"\bcamp ?(ing|sites?|grounds?)\b|キャンプ|캠핑|야영|글램핑|glamping|グランピング|แคมป์|เต็นท์|cắm trại|露營|營地|\brv park|holiday park|caravan park", r"dining|\bass(n|ociation)\b|direct$|shower|kiosk|trips|camping car|showers|事務所|\bbb\b|flat|army|military|air force|marine|shop|store|用品|equipment|rental|レンタル|training|boot ?camp|summer camp|day ?camp|language|school|academy|kids camp|refugee|caf[eé]|coffee|restaurant|\bbars?\b|sales|dealer|office|concentration", 0.7, "露營 露營區 營地"),
    ({"lighthouse"}, r"灯台|등대|light ?house|lightstation|燈塔|灯塔|hải đăng|ประภาคาร|mercusuar|\bfaro\b|\bphare\b|leuchtturm|fener", r"church|hotel|resid|school|ministr|caf[eé]|coffee|売店|restaurant|\bbars?\b|shop|store|studio", 0.7, "燈塔"),
    ({"historic_site", "tourist_attraction", "travel_service", "park"}, r"灯台$|등대$|\blight ?house$|燈塔$|^hải đăng", r"church|hotel|resid|school|ministr|\bthe lighthouse$|売店|公園|ちょうちん", 0.8, "燈塔"),
    ({"bridge", "historic_site", "tourist_attraction", "travel_service"}, r"(吊|つ)り?橋$|つりばし$|suspension bridge$|hanging bridge$|구름다리$|출렁다리$|canopy walk(way)?$", r"駐車|parking|入口", 0.7, "吊橋"),
    ({"amusement_park", "park", "historic_site", "tourist_attraction", "amusement_attraction", "travel_service"}, r"観覧車$|대관람차$|ferris wheel|observation wheel|摩天輪|ชิงช้าสวรรค์", r"駅|cafe|shop|公園$|parking|gallery", 0.7, "摩天輪"),
]
SAME["ALL"].update({"居酒屋": "宵夜", "夜市": "宵夜 小吃"})
SAME.setdefault("KR", {}).update({"布帳馬車": "宵夜"})

# ---- 只給某一國的店（2026-12-28）：（分類（None＝不看）, 名字要有, 不能有, 最低可信度, 關鍵字）----
# 韓國的藥局、洗衣店、換錢所，來源的可信度多半剛好 0.77，共用的門檻 0.8 會整批擋掉。
LOCAL_STORES = {"KR": [
    ({"pharmacy", "drugstore"}, r"약국|pharmacy", r"동물|한약|병원|의원|정류장|협회", 0.7, "藥局 藥房"),
    ({"currency_exchange"}, r"환전|머니박스|money ?box|money ?planet|exchange|両替", r"은행|\bbank|armani|language|stock|crypto|bitcoin", 0.7, "換錢 換匯 匯兌 換錢所"),
    ({"laundromat", "laundry_service", "dry_cleaning"}, r"빨래방|빨래터|코인 ?워시|코인 ?런드리|셀프.{0,3}세탁|워시(엔|앤)조이|워시피플|에코런드렛|런드리 ?24|laundry ?24|coin ?(wash|laundry)|버블맨|the laundry|더런드리|런드리파크", r"세탁소|운동화|가죽|카페트|공장", 0.7, "自助洗衣 洗衣店"),
    ({"car_rental_service", "travel_service", "travel_and_transportation"}, r"렌터카|렌트카|rent ?a ?car", r"리무진|버스|가격비교|협동조합|중고|장기|본사|사고|운전", 0.7, "租車"),
    ({"motorcycle_dealer", "motorcycle_rental_service", "bike_rental", "travel_service"}, r"스쿠터|바이크 ?(대여|렌)", r"푸조|수리|센터|매매|대리점|따릉이", 0.7, "租機車 租摩托車"),
    ({"bookstore", "used_bookstore"}, r"서점|책방|문고|북스토어", r"기독교|성서|독서실|고시|교육|학원|주민|만화|어린이|참고서|총판|출판|도매|대학|법문", 0.75, "書店 書局"),
    (None, r"유람선|요트 ?(투어|탈|데이)|투명 ?카(누|약)", r"주차|학교|아카데미|호텔|횟집|정비|분양|안내소|협회|편의점", 0.7, "遊船 坐船 遊覽船"),
    (None, r"여객선? ?터미널|크루즈 ?터미널", r"종합|시외|고속|버스|주차|안내소|편의점|^cu\b|gs25|세븐|이마트|은행|공항|정류", 0.7, "渡輪 坐船 船票 碼頭"),
    ({"spa", "sauna", "health_spa", "public_bath_house"}, r"찜질|불가마", r"설비|제작|호텔|기기", 0.7, "汗蒸幕 三溫暖 桑拿"),
]}
# 共用表的門檻多半 0.8～0.9，但很多真的店剛好 0.77（SF Cinema、玩具反斗城、GSC）；這幾種名字準，放寬到 0.75。
# 夜店、腳踏車（混進公共單車站）、唱片行（混進唱片公司）、相機（混進監視器行）、球場不放寬。
EASY_LEAST = 0.75
EASY = {"藥局", "藥妝", "自助洗衣", "書局", "電影院", "玩具", "換錢", "租車", "遊戲場"}
NOT_EASY = r"enterprises?,? (inc|llp|llc|ltd)|holdings|試写室|spare parts|rèm|\bcouncil\b|movie club|cinema club"
# 成人電影院、情趣用品店不收（整個國外都套用；博物館不算）。
ADULT = r"erotic|erotik|\bporn|成人映画|ピンク映画|ポルノ|성인용품|sex ?shop|gay.?kino|\b(sexy?|adult|gay) (theat|cinema|movie|kino|book|video|toy)|\b(cinema|kino|movie) (sex|erot)"
# 泰國賣大麻的店（常登記成咖啡廳、酒吧）跟荷蘭 coffeeshop 一樣不收；海藻（seaweed、sea-weed）是吃的，要留。
CANNABIS = {"TH": r"cannabis|ganja|marih?uana|กัญชา|dispensar(y|ies)|(?<!sea[- ])\bweed(ery|land|shop|vibes|69)?|\b420\b"}
# 加州長灘是市名，打卡「Long Beach Ca」不是海灘（富國島的 Long Beach 是）。
CITY_BEACH = {"US": r"long ?beach(?! (city beach|peninsula|boardwalk)$)|playa larga"}
