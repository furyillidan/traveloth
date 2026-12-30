"""全球連鎖品牌的中文叫法，每一國共用（shops_abroad.py 用）。格式：（店名規則, 中文叫法）。
HOTELS 只用在住宿；CHAINS 用在吃的；MALLS 用在百貨、購物中心。"""

HOTELS = [
    # 萬豪
    (r"jw marriott|jw ?マリオット|jw ?메리어트", "JW萬豪 萬豪"), (r"marriott|マリオット|메리어트|แมริออท", "萬豪"), (r"ritz[- ]?carlton|リッツ・?カールトン|리츠칼튼", "麗思卡爾頓 麗池卡登"),
    (r"\bst\.? regis|セントレジス", "瑞吉"), (r"^(the )?w (hotels?( |$)|(barcelona|london|paris|new york|chicago|philadelphia|montreal|toronto|boston|hollywood|south beach|washington|san francisco|seattle|dubai|bangkok|singapore|kuala lumpur|bali|osaka|seoul|hong kong|taipei|macau|sydney|melbourne|brisbane|rome|budapest|prague|edinburgh|istanbul|amsterdam|verbier|koh samui|maldives|abu dhabi|algarve|ibiza)( |$|,))", "W飯店 W酒店"), (r"westin|ウェスティン|웨스틴", "威斯汀"), (r"four points|フォーポイント|포포인츠", "福朋喜來登 福朋 喜來登"),
    (r"sheraton|シェラトン|쉐라톤|เชอราตัน", "喜來登"), (r"le m[ée]ridien|ル ?・?メリディアン|르 ?메르디앙", "艾美"), (r"^courtyard$|courtyard (by|marriott)|コートヤード|코트야드", "萬怡 萬豪"), (r"^fairfield$|fairfield (inn|by|marriott)|フェアフィールド|페어필드", "萬楓 萬豪"),
    (r"^residence inn", "萬豪居家 萬豪"), (r"^aloft( |$)|アロフト", "雅樂軒"), (r"^element (by|hotel)|element by westin", "源宿"), (r"^moxy|モクシー|목시", "Moxy 萬豪"), (r"^renaissance .*hotel|renaissance hotel|ルネッサンス", "萬麗"),
    (r"autograph collection", "傲途格 萬豪"), (r"luxury collection", "豪華精選"), (r"tribute portfolio", "臻品之選"), (r"springhill suites|towneplace", "萬豪"), (r"^the .{3,20} edition( hotel)?($|,)|エディション", "艾迪遜"), (r"^ac hotels?( |$)", "AC飯店 萬豪"),
    # 希爾頓
    (r"doubletree|ダブルツリー|더블트리", "希爾頓逸林 逸林 希爾頓"), (r"hilton garden|ヒルトン・?ガーデン|힐튼 ?가든", "希爾頓花園 希爾頓"), (r"hilton|ヒルトン|힐튼|ฮิลตัน", "希爾頓"), (r"^conrad(?! comfort)( |$)|コンラッド|콘래드", "康萊德 希爾頓"),
    (r"waldorf[- ]?astoria", "華爾道夫"), (r"^hampton( inn| by| suites|$)", "希爾頓歡朋 歡朋"), (r"embassy suites", "希爾頓大使套房 希爾頓"), (r"homewood suites|home2 suites", "希爾頓惠庭 希爾頓"), (r"canopy by", "希爾頓嘉悅里 希爾頓"),
    # 凱悅
    (r"grand hyatt|グランド ?・?ハイアット|그랜드 ?하얏트", "君悅 凱悅"), (r"park hyatt|パーク ?・?ハイアット|파크 ?하얏트", "柏悅 凱悅"), (r"hyatt place|ハイアット ?プレイス", "凱悅嘉軒 凱悅"), (r"hyatt centric|ハイアット ?セントリック", "凱悅尚萃 凱悅"), (r"hyatt house|ハイアット ?ハウス", "凱悅嘉寓 凱悅"),
    (r"hyatt|ハイアット|하얏트|ไฮแอท", "凱悅"), (r"\bandaz\b|アンダーズ|안다즈", "安達仕 凱悅"),
    # 洲際
    (r"inter ?continental|インターコンチネンタル|인터컨티넨탈", "洲際"), (r"crowne plaza|クラウン ?プラザ|크라운 ?플라자", "皇冠假日"), (r"holiday inn express|ホリデイ・?イン ?エクスプレス|홀리데이 ?인 ?익스프레스", "智選假日 假日酒店 假日飯店"), (r"holiday inn|ホリデイ・?イン|홀리데이 ?인", "假日酒店 假日飯店"),
    (r"hotel indigo|ホテルインディゴ", "英迪格"), (r"\bkimpton\b|キンプトン", "金普頓"),
    # 雅高
    (r"sofitel|ソフィテル|소피텔", "索菲特"), (r"novotel|ノボテル|노보텔", "諾富特"), (r"\bmercure|メルキュール|머큐어", "美居"), (r"\bibis\b|イビス|이비스", "宜必思"), (r"^(the )?pullman\b|プルマン|풀만", "鉑爾曼"), (r"\bfairmont\b|페어몬트", "費爾蒙"),
    (r"^raffles (hotel|singapore|makati|grand|sentosa|bali|dubai|istanbul|london|le royal|hotel le royal|paris|the palm|doha|boston)", "萊佛士"), (r"swiss[oôó]tel|스위스호텔|スイスホテル", "瑞士酒店 瑞士飯店"), (r"m[öo]venpick", "瑞享"), (r"banyan tree|バンヤンツリー|반얀트리", "悅榕庄"), (r"\bangsana\b", "悅椿"), (r"mgallery", "美憬閣"),
    # 其他國際品牌
    (r"^four seasons|four seasons (hotel|resort)|フォーシーズンズ|포시즌스", "四季飯店 四季酒店"), (r"shangri[- ]?la|シャングリ・?ラ|샹그릴라|แชงกรี", "香格里拉"), (r"mandarin oriental|マンダリン ?・?オリエンタル", "文華東方"), (r"^the peninsula( |$)(?!.*(residence|suites|villas))|ザ・?ペニンシュラ", "半島酒店"),
    (r"^rosewood( |$)(?!inn)", "瑰麗"), (r"six senses|シックスセンシズ", "六善"), (r"anantara", "安納塔拉"), (r"\bdusit\b|デュシット|ดุสิต", "都喜"), (r"centara|เซ็นทารา", "盛泰樂"), (r"^amari( |$)|อมารี", "阿瑪瑞"), (r"\blangham\b", "朗廷"), (r"^cordis( |$)", "康得思"), (r"kempinski", "凱賓斯基"),
    (r"radisson|ラディソン|래디슨", "麗笙"), (r"^park plaza( |$)", "麗亭"), (r"park inn by", "麗柏"), (r"ramada|ラマダ|라마다", "華美達"), (r"wyndham|ウィンダム|윈덤", "溫德姆"), (r"^days (inn|hotel)|デイズ ?イン", "戴斯"), (r"^super 8( |$)", "速8"), (r"howard johnson", "豪生"), (r"^travelodge", "旅客之家"),
    (r"best western|ベストウェスタン|베스트웨스턴", "貝斯特韋斯特 最佳西方"), (r"^comfort (inn|hotel|suites)|コンフォート(ホテル|イン)", "凱富"), (r"citadines|シタディーン|시타딘", "馨樂庭"), (r"^ascott( |$)|アスコット", "雅詩閣"), (r"^oakwood( |$)|オークウッド|오크우드", "奧克伍德"), (r"hard rock hotel|ハードロックホテル", "硬石飯店 硬石酒店"),
    (r"^jumeirah (hotel|beach hotel|al |emirates|lowndes|carlton|bali|maldives|marsa|creekside|living|port|mina|zabeel)", "卓美亞"), (r"^atlantis( |,|$)", "亞特蘭提斯"), (r"\bmeli[áa]\b", "美利亞"), (r"^premier inn", "平價連鎖飯店"), (r"^motel one", "平價連鎖飯店"),
    # 日本、韓國的品牌
    (r"toyoko ?inn|東横 ?(イン|inn)|토요코 ?인", "東橫INN 東橫"), (r"^apa (hotel|villa)|アパ(ホテル|ヴィラ)", "APA APA飯店 阿帕"), (r"dormy ?inn|ドーミーイン|도미인", "多美迎 Dormy"), (r"hotel nikko|nikko hotel|ホテル日航|日航ホテル", "日航飯店 日航"), (r"hotel okura|okura (hotel|tokyo|amsterdam|prestige|macau|manila)|ホテルオークラ|オークラ(東京|プレステージ|千葉|京都|福岡|新潟)", "大倉飯店 大倉"),
    (r"(ザ・?プリンス|グランドプリンス|(品川|新宿|東京ベイ|サンシャインシティ|札幌|函館|釧路|屈斜路|富良野|新富良野|十勝|苗場|軽井沢|嬬恋|万座|志賀高原|箱根|大磯|鎌倉|川越|新横浜|名古屋|びわ湖大津|京都|広島|日南海岸|雫石|雲仙)[^ ]{0,8}プリンスホテル)|(grand|shinagawa|shinjuku|sunshine city|sapporo|naeba|karuizawa|furano|kawagoe|hakone|yokohama) prince (hotel|resort)|^the prince (park|sakura|gallery|kyoto|hakone|karuizawa)", "王子飯店 王子大飯店"), (r"mitsui garden|三井ガーデン", "三井花園"), (r"hotel gracery|グレイスリー", "格拉斯麗"), (r"keio plaza|京王プラザ", "京王廣場"), (r"new otani|ニューオータニ", "新大谷"), (r"daiwa roynet|ダイワロイネット", "大和ROYNET"), (r"リッチモンドホテル|^richmond hotel", "里士滿"),
    (r"lotte (city )?hotel|롯데 ?(시티 ?)?호텔", "樂天飯店 樂天"), (r"\bshilla\b|신라호텔|호텔신라|신라스테이", "新羅飯店 新羅"),
]

CHAINS = [
    (r"^costa (coffee|express)|^costa$", "咖世家 連鎖咖啡"), (r"coffee bean (&|and) tea leaf", "香啡繽 連鎖咖啡"), (r"^caff[eè] nero|^nero express", "尼祿咖啡 連鎖咖啡"), (r"^tchibo", "奇堡 德國咖啡 連鎖咖啡"), (r"^espresso house", "北歐連鎖咖啡 連鎖咖啡"),
    (r"^caribou coffee", "馴鹿咖啡 連鎖咖啡"), (r"^peet.?s coffee", "皮爺咖啡 連鎖咖啡"), (r"gloria jean", "高樂雅咖啡 連鎖咖啡"), (r"^luckin", "瑞幸咖啡 瑞幸"), (r"^cotti coffee", "庫迪咖啡"), (r"seattle.?s best", "西雅圖極品咖啡 連鎖咖啡"), (r"^tully.?s coffee", "塔利咖啡 連鎖咖啡"),
    (r"^second cup|^the coffee club|^coffee island|^coffee fellows|^black sheep coffee|^blank street|^zus coffee|^kenangan|^wayne.?s coffee|^mikel coffee|^caf[eé] van houtte|^timothy.?s world|^black canyon|^dome caf|^coffee berry|^espressolab|^santagloria", "連鎖咖啡"),
    (r"^nespresso", "膠囊咖啡 雀巢"), (r"^illy\b", "意利咖啡 義大利咖啡"), (r"^lavazza", "拉瓦薩 義大利咖啡"), (r"^segafredo", "世家蘭鐸 義大利咖啡"), (r"^philz", "手沖咖啡"), (r"dean (&|and) deluca", "DEAN&DELUCA 手提袋"), (r"^tom n toms", "韓國連鎖咖啡"), (r"^caff[eé] bene", "咖啡陪你"),
    (r"^panera", "帕內拉 三明治 濃湯"), (r"^paris baguette", "巴黎貝甜 麵包 蛋糕"), (r"^tous les jours", "多樂之日 麵包 蛋糕"), (r"^bread ?talk", "麵包新語"), (r"^le pain quotidien", "每日麵包 早午餐"), (r"^au bon pain", "三明治 麵包"), (r"^auntie anne", "蝴蝶餅 椒鹽捲餅 安妮阿姨"), (r"\bkayser\b", "艾瑞克凱瑟 可頌 法棍"),
    (r"^famous amos|^mrs\.? fields|^crumbl( |$)|^chip city|^insomnia cookies", "餅乾 曲奇"), (r"^beard papa", "泡芙 日式泡芙"), (r"^ch[âa]teraise|シャトレーゼ", "夏特麗斯 蛋糕 甜點"), (r"^nothing bundt", "邦特蛋糕"), (r"^secret recipe", "食之秘 蛋糕"), (r"^brioche dor[ée]e|^le crobag", "可頌 三明治"), (r"^d[ée]lifrance", "可頌 三明治"),
    (r"padaria portuguesa", "葡式蛋塔 早餐"), (r"^rodilla", "三明治 西班牙三明治"), (r"aux merveilleux de fred", "蛋白霜蛋糕 甜點"), (r"patisserie valerie", "蛋糕 下午茶"), (r"^uncle tetsu", "徹思叔叔 起司蛋糕 乳酪蛋糕"), (r"baked cheese tart|^bake cheese", "起司塔 乳酪塔"), (r"^tokyo milk cheese", "東京牛奶起司工房 伴手禮 餅乾"),
    (r"^rotiboy|papp?a ?roti", "墨西哥麵包 咖啡麵包"), (r"^goldilocks|^red ribbon($| bake| cake)", "菲律賓蛋糕 蛋糕"), (r"^pan de manila", "菲律賓麵包 潘德薩"), (r"^max brenner", "巧克力 甜點"), (r"^leonidas", "比利時巧克力 巧克力 伴手禮"), (r"^h[äa]a?gen[- ]?dazs", "哈根達斯 喜見達 冰淇淋"),
    (r"^applebee", "蘋果蜂 美式餐廳"), (r"^bella italia|^ginos( |$)", "義式 義大利麵 披薩"), (r"^meet fresh", "鮮芋仙 芋圓 台灣甜點"), (r"^hui lau shan", "許留山 芒果甜品"), (r"^tsujiri", "辻利 抹茶"), (r"^koi (cafe|th[ée])", "KOI 珍珠奶茶 手搖飲"), (r"^yogen fr[üu]z|^16 handles", "優格冰 霜淇淋"),
    (r"^plaza premium", "環亞貴賓室 機場貴賓室"), (r"^harvey.?s$", "漢堡 速食"), (r"^exki", "輕食 沙拉"), (r"^maison kayser", "早午餐"), (r"^bluestone lane", "澳式咖啡 早午餐"), (r"^bakers delight|^brumby", "連鎖麵包店"), (r"^t2( tea)?$", "澳洲茶 茶葉 伴手禮"), (r"^hoshino coffee|星乃珈琲", "星乃咖啡 鬆餅 舒芙蕾"),
]

MALLS = [
    (r"^macy.?s( |$)", "梅西百貨"), (r"^bloomingdale.?s", "布魯明戴爾 布魯明黛百貨"), (r"^nordstrom rack", "諾德斯特龍 折扣百貨 Outlet"), (r"^nordstrom( |$)(?!rack)", "諾德斯特龍 諾德斯特龍百貨"), (r"^saks fifth", "薩克斯第五大道"), (r"^neiman marcus", "尼曼百貨"), (r"^galeries lafayette", "老佛爺 老佛爺百貨"), (r"^harvey nichols", "夏菲尼高"), (r"^selfridges", "塞爾福里奇百貨"),
    (r"^john lewis", "約翰路易斯百貨"), (r"^marks (&|and) spencer|^m&s$", "瑪莎百貨 馬莎百貨"), (r"^el corte ingl", "英國宮百貨 英格列斯百貨"), (r"^la rinascente|^rinascente", "文藝復興百貨"), (r"^david jones", "大衛瓊斯百貨"), (r"^myer( |$)", "邁爾百貨"), (r"^kohl.?s( |$)", "科爾士百貨"),
]

# 店名自己就寫了是什麼的。放在最後面，前面的規則先算
PLAIN = [
    (r"airport lounge|airlines? .*lounge|lounge .*airport|(first|business|prestige) class lounge|\b(sky ?team|star alliance|oneworld|delta sky|qantas|swiss (first|business|senator)|lufthansa|korean air|ana|jal|emirates|marhaba|al mourjan|admirals|united club|centurion|primeclass|priority pass|cathay|british airways|air france|klm|turkish airlines|aspire)\b.{0,30}lounge", "機場貴賓室 貴賓室"),
    (r"(executive|club|concierge|regency) lounge", "行政酒廊"), (r"\bbistr(o|ot|ò)\b|ビストロ|비스트로|บิสโทร", "小酒館 餐酒館"), (r"\bbrasserie\b", "餐酒館 法式"), (r"food ?trucks?\b|キッチンカー|푸드트럭", "餐車"),
    (r"(fried|crispy|broasted) chicken", "炸雞"), (r"\bchicken\b", "雞肉"), (r"\bdeli\b", "熟食 三明治"), (r"\bitalian[oa]? (restaurant|kitchen|cuisine|food|bistro|grill|bar)|(cucina|trattoria|ristorante) italian|trattoria|osteria|\bristorante\b|イタリアン", "義大利料理 義式"),
    (r"\bindian (restaurant|food|cuisine|kitchen)|\bindi(sk|sch)\w* (restau|kök|kitchen|küche|speis)", "印度料理 印度菜"), (r"\bchin(a|ese|esisch\w*) (restaurant|food|kitchen|express|garden|house|palace|wok|town|bistro|cuisine|land|box)|(golden|new|royal|great) china\b", "中餐 中國菜"), (r"\basian (restaurant|food|kitchen|cuisine|bistro|fusion|bowl|grill|street)", "亞洲料理"),
    (r"tom ?yam\b", "冬蔭功 酸辣湯"), (r"\bwestern food\b|\bwestern (kitchen|cuisine|grill)", "西餐"), (r"\bdiner$|\bdiner\b (&|and)", "美式餐館"), (r"sports? (bar|pub)", "運動酒吧 看球"), (r"\bwine ?bar\b|vinoteca|weinbar|bar [àa] vins?\b|enoteca|ワインバー", "葡萄酒 紅酒 酒吧"),
    (r"ほっともっと|hotto ?motto|ほっかほっか亭|オリジン弁当", "便當 外帶便當"), (r"pepper lunch|ペッパーランチ", "胡椒廚房 鐵板 牛排"), (r"\btaberna\b|\btasca\b", "小酒館"), (r"r[oô]tisserie", "烤雞"), (r"\basado(r|ero)\b", "烤肉 烤雞"), (r"\bcurry\b", "咖哩"), (r"kebab|kebap|d[öo]ner", "沙威瑪 烤肉"),
    (r"\bpoke\b", "夏威夷生魚飯"), (r"\bsnack ?bar\b", "小吃 點心"), (r"(?<!^)\bbbq\b|barbe[cq]ue|smokehouse", "烤肉 BBQ"), (r"\bhalal\b", "清真"), (r"ethiopian", "衣索比亞料理"), (r"\bnepal(i|ese)?\b", "尼泊爾料理"), (r"\bpersian\b", "波斯料理 伊朗菜"), (r"\blebanese\b", "黎巴嫩料理 中東"),
    (r"\bturkish (restaurant|food|kitchen|cuisine|grill|street|and)", "土耳其料理"), (r"\bgreek (restaurant|food|taverna|kitchen|cuisine|grill|street)", "希臘料理"), (r"\bvietnam(ese)? (restaurant|food|pho|kitchen|sky)", "越南料理"), (r"\bthai (restaurant|food|kitchen|cuisine)", "泰式 泰國菜"), (r"\bkorean (restaurant|food|kitchen|cuisine|bbq)", "韓式 韓國菜"), (r"\bjapanese (restaurant|food|kitchen|cuisine|bistro)|\bizakaya\b", "日式 日本料理"),
    (r"taqueria|\bmexican (restaurant|food|grill|kitchen)", "墨西哥料理 塔可"), (r"\bramen\b", "拉麵"), (r"\bsushi\b", "壽司"), (r"roof ?top", "頂樓 高空酒吧"), (r"\bvegan\b|vegetarian", "素食 蔬食"), (r"\bbuffet\b", "自助餐 吃到飽"),
]
STAYS = [
    (r"\bryokan\b", "日式旅館"), (r"guest ?house|ゲストハウス|게스트하우스", "民宿 青旅"), (r"ペンション|\bpension\b|펜션|minshuku|\bhomestay\b", "民宿"), (r"\bhostel\b|ホステル|호스텔", "青旅 青年旅館 背包客棧"), (r"\bresort\b|リゾート|리조트", "度假村"), (r"\bvillas\b|(pool|private|garden|beach|ocean|sea|family|luxury) villa|ヴィラ|풀빌라", "別墅 度假別墅"),
    (r"capsule|カプセル|캡슐", "膠囊旅館"), (r"ski resort|スキー場|스키장", "滑雪場"),
]
