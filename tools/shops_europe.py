"""法國（巴黎）、英國（倫敦）、義大利（羅馬）的店家規則（shops_abroad.py 會併進去）。

跟亞洲不一樣：來源的分類很細也很準（法式、炸魚薯條、冰淇淋都分得出來），所以料理種類主要看分類（CATEGORIES），店名再補。
加國家：COUNTRIES、CALLING、WORDS、OTHERS、STORES、LOCAL_AREAS、FAMOUS 各加一份（座標先跟 OpenStreetMap 核對）。
"""
import re

COUNTRIES = ("FR", "GB", "IT")
CALLING = {"FR": "33", "GB": "44", "IT": "39"}

# 來源的分類 → 中文（shops_abroad.py 的 CATEGORY_WORDS 已經有的不用寫）。
CATEGORIES = {
    "french_restaurant": "法式 法國菜", "british_restaurant": "英式 英國菜", "italian_restaurant": "義式 義大利麵 義大利菜", "fish_and_chips_restaurant": "炸魚薯條", "bistro": "小酒館 餐酒館", "brasserie": "餐酒館 法式", "gastropub": "英式酒吧 餐酒館",
    "pub": "英式酒吧 酒吧 啤酒", "irish_pub": "愛爾蘭酒吧 酒吧", "sports_bar": "運動酒吧 酒吧", "wine_bar": "葡萄酒 酒吧", "beer_bar": "啤酒 酒吧", "cocktail_bar": "調酒 酒吧", "bar": "酒吧", "brewery": "啤酒", "winery": "葡萄酒",
    "chocolatier": "巧克力 伴手禮", "candy_store": "糖果 伴手禮", "bakery": "麵包", "patisserie": "甜點 蛋糕", "cupcake_shop": "杯子蛋糕 甜點", "dessert_shop": "甜點", "gelato_shop": "冰淇淋 義式冰淇淋", "ice_cream_shop": "冰淇淋", "frozen_yogurt_shop": "優格冰", "donut_shop": "甜甜圈", "bagel_shop": "貝果",
    "pancake_house": "可麗餅 鬆餅", "tea_room": "下午茶 茶館", "coffee_shop": "咖啡 咖啡廳", "cafe": "咖啡廳 咖啡", "bubble_tea_shop": "珍珠奶茶 手搖", "smoothie_juice_bar": "果汁", "sandwich_shop": "三明治", "salad_bar": "沙拉 輕食", "delicatessen": "熟食 火腿起司", "breakfast_and_brunch_restaurant": "早午餐 早餐",
    "diner": "美式", "american_restaurant": "美式", "mexican_restaurant": "墨西哥菜", "spanish_restaurant": "西班牙菜", "tapas_bar": "西班牙小菜 Tapas", "portuguese_restaurant": "葡萄牙菜", "greek_restaurant": "希臘菜", "turkish_restaurant": "土耳其菜", "lebanese_restaurant": "黎巴嫩菜 中東菜", "middle_eastern_restaurant": "中東菜",
    "moroccan_restaurant": "摩洛哥菜 北非小米", "mediterranean_restaurant": "地中海料理", "doner_kebab_restaurant": "沙威瑪 土耳其烤肉", "halal_restaurant": "清真", "african_restaurant": "非洲菜", "ethiopian_restaurant": "衣索比亞菜", "caribbean_restaurant": "加勒比菜 牙買加烤雞", "peruvian_restaurant": "秘魯菜", "brazilian_restaurant": "巴西菜",
    "argentine_restaurant": "阿根廷烤肉 牛排", "persian_restaurant": "波斯菜", "pakistani_restaurant": "巴基斯坦菜 咖哩", "malaysian_restaurant": "馬來西亞菜", "filipino_restaurant": "菲律賓菜", "asian_restaurant": "亞洲料理", "asian_fusion_restaurant": "亞洲料理", "poke_restaurant": "夏威夷生魚飯",
    "vegetarian_restaurant": "素食", "vegan_restaurant": "素食 純素", "buffet_restaurant": "吃到飽 自助餐", "hookah_bar": "水煙", "food_truck_stand": "餐車 小吃", "kosher_restaurant": "猶太菜", "german_restaurant": "德國菜", "russian_restaurant": "俄羅斯菜", "taiwanese_restaurant": "台灣菜 台式", "hot_pot_restaurant": "火鍋", "dim_sum_restaurant": "港式飲茶 點心",
}

# 每一國都用；店名的一部分 → 中文。前面的先對。
_FOOD = [
    (r"\bramen\b|拉麵|拉面", "拉麵"), (r"\bsushi\b|壽司|寿司", "壽司"), (r"izakaya|居酒屋", "居酒屋"), (r"\budon\b", "烏龍麵"), (r"\bsoba\b", "蕎麥麵"), (r"yakitori", "串燒"), (r"hot ?pot|fondue chinoise|shabu|火鍋|火锅|haidilao|海底[撈捞]", "火鍋"), (r"dim ?sum|點心|点心", "港式飲茶 點心"), (r"dumplings?\b|raviolis? chinois|jiaozi|gyoza|餃|饺", "餃子"), (r"\bbao\b|包子", "包子"),
    (r"noodles?\b|nouilles|麵|面(馆|店)", "麵"), (r"\bph[oở]\b", "越南河粉 河粉"), (r"bo ?bun|b[uú]n\b", "越式米線 涼拌米線"), (r"b[aá]nh ?m[iì]", "越式法國麵包"), (r"bubble.{0,4}tea|bubbleology|\bboba\b|chatime|gong ?cha|tiger sugar|the alley|xing fu tang|幸福堂|coco fresh|yifang|一芳", "珍珠奶茶 手搖"), (r"ta[iï]wan|台灣|台湾", "台灣菜 台式"), (r"si ?chuan|四川|川菜|麻辣|mala\b", "川菜 麻辣"), (r"canton|粵|粤|燒臘", "粵菜 港式"),
    (r"cor[eé]en|korean?|coreano|한식", "韓式"), (r"japon|japan|giappon", "日式 日本料理"), (r"chino?is|chinese|cinese|\bchine\b", "中式 中國菜"), (r"tha[iï]\b|tha[iï]landais|thailandese", "泰式"), (r"vi[eê]t", "越式"), (r"indien|\bindian?\b|indiano|tandoo?r|\bcurry\b", "印度 咖哩"), (r"mexic|messican|taco|burrito", "墨西哥菜 塔可"), (r"liban|lebanese", "黎巴嫩菜 中東菜"),
    (r"kebab|kebap|doner|d[öo]ner|shawarma", "沙威瑪 土耳其烤肉"), (r"fala+f+el", "炸豆泥球 口袋餅"), (r"couscous|tajine|tagine", "北非小米 摩洛哥菜"), (r"tapas", "西班牙小菜 Tapas"), (r"paella", "西班牙海鮮飯"), (r"\bpoke\b|pok[eé] ?bowl", "夏威夷生魚飯"), (r"burgers?\b|hamburger", "漢堡"), (r"steak|entrec[oô]te|bistecc|bracer", "牛排"), (r"bbq|barbe(c|q)ue|\bgrill|grillad", "燒烤 烤肉"),
    (r"lobster|homard|aragost", "龍蝦"), (r"oysters?\b|hu[iî]tres?|ostric", "生蠔 牡蠣 海鮮"), (r"seafood|fruits? de mer|poisson|\bpesce\b|pescator|pescheria", "海鮮"), (r"fried chicken|poulet frit|\bkfc\b", "炸雞"), (r"pizz", "披薩 比薩"), (r"pasta|spaghett|tagliatell|carbonara", "義大利麵"), (r"trattoria|osteria|hostaria|hosteria|ristorante", "義大利菜 義大利麵"),
    (r"cr[eêè]p(e|er)", "可麗餅"), (r"galettes?\b", "鹹可麗餅 可麗餅"), (r"gaufre|waffle", "鬆餅"), (r"pancake", "鬆餅 早午餐"), (r"brunch|breakfast|petit.d[ée]j|colazion", "早午餐 早餐"), (r"croissant", "可頌 麵包"), (r"macaron", "馬卡龍 伴手禮"), (r"[ée]clair", "閃電泡芙 甜點"), (r"cheesecake", "起司蛋糕 蛋糕"), (r"cookies?\b", "餅乾"), (r"dou?gh?nuts?\b", "甜甜圈"), (r"bagels?\b|beigel", "貝果"),
    (r"boulang|panific|\bforno\b|baker(y|s)\b|\bpain\b|\bpane\b", "麵包 法國麵包"), (r"p[âa]tiss|pasticc|\bcakes?\b|g[âa]teau|dolci", "甜點 蛋糕"), (r"gelat|glacier|\bglaces?\b|ice ?cream", "冰淇淋"), (r"choco|cioccol", "巧克力"), (r"fromag|cheese|formagg", "起司 乳酪"), (r"raclette|fondue", "起司鍋"), (r"sandwich|panin", "三明治"), (r"salad|insalat", "沙拉 輕食"), (r"soupe?\b|zuppa", "湯"),
    (r"tea ?rooms?|salon de th[ée]|afternoon tea|high tea", "下午茶"), (r"caf[eéè]s?\b|caff[eéè]|coffee|espresso|roaster|torr[ée]f", "咖啡 咖啡廳"), (r"\bvins?\b|\bwine|\bcaves?\b|enoteca|vineria|\bvino\b", "葡萄酒"), (r"\bpub\b|\barms\b|tavern\b|\bbi[eè]re|\bbeer|brew|birr", "啤酒 酒吧"), (r"rooftop|sky ?bar|terrazza", "高空酒吧 景觀 夜景"), (r"cocktail|speakeasy", "調酒 酒吧"), (r"v[ée]g[ée]t|vegan|veget", "素食"), (r"halal", "清真"), (r"buffet|all you can eat|[àa] volont[ée]", "吃到飽 自助餐"),
    (r"starbucks", "星巴克"), (r"mc ?donald|mccaf", "麥當勞"), (r"burger king", "漢堡王"), (r"five guys", "漢堡 五兄弟漢堡"), (r"subway", "潛艇堡"), (r"din tai fung|鼎泰", "鼎泰豐 小籠包"), (r"\bpaul\b", "PAUL 麵包"), (r"ladur[ée]e", "馬卡龍 拉杜蕾 伴手禮"), (r"pierre herm[ée]", "馬卡龍 皮耶艾曼 伴手禮"),
]
_PLACES = [
    (r"apart|appart|flats?\b|studios?\b|residen[cz]", "公寓式酒店 住宿"), (r"hostel|auberge de jeunesse|ostello|backpack", "青旅 青年旅館 住宿"), (r"b ?& ?b\b|bed (and|&) breakfast|guest ?house|chambres? d.h[ôo]te|affittacamere|\brooms?\b|camere", "民宿 住宿"), (r"h[ôo]tel|\binn\b|albergo|suites?\b|domus|palace", "飯店 旅館 住宿"),
    (r"mus[ée]e|museum|museo|musei", "博物館 美術館"), (r"galler(y|ia)|galerie", "美術館 藝廊"), (r"ch[âa]teau|castle|castel", "城堡"), (r"\bzoo\b|bioparco", "動物園 親子"), (r"aquarium|acquario", "水族館 親子"), (r"puces|\bflea\b|brocante|antiques?.*market|vintage market", "跳蚤市場 二手 古董市集"), (r"^(?!.*(super|hyper|inter|carrefour|express|bon march|luggage|simply)).*(\bmarch[ée]|\bmarket\b|\bmercat)", "市集 市場"), (r"outlet", "Outlet 暢貨中心"), (r"duty ?free|tax ?free", "免稅店 退稅"),
    (r"disney", "迪士尼"), (r"souvenir|\bgifts?\b|cadeaux", "伴手禮 紀念品"),
]
WORDS = {
    "FR": [(r"caf[ée] de flore", "花神咖啡館 名人咖啡館"), (r"deux magots", "雙叟咖啡館 名人咖啡館"), (r"\bangelina\b", "蒙布朗 熱巧克力 下午茶"), (r"berthillon", "冰淇淋 貝蒂永"), (r"relais de l.entrec", "牛排薯條 牛排"), (r"\bbouillon\b", "平價法國菜 法式"), (r"as du fal+af+el", "口袋餅 瑪黑區美食"), (r"poil[âa]ne", "鄉村麵包 麵包"), (r"le procope", "最古老咖啡館 法式"), (r"c[ée]dric grolet", "水果造型甜點 甜點"),
           (r"stohrer", "最古老甜點店 甜點"), (r"du pain et des id[ée]es", "蝸牛麵包 可頌"), (r"r[ôo]tisserie", "烤雞 法式"), (r"escargot", "蝸牛 法式"), (r"foie gras", "鵝肝 鴨肝 法式"), (r"canard|confit", "油封鴨 鴨胸 法式"), (r"brasserie", "餐酒館 法式"), (r"bistrot?", "小酒館 法式"), (r"traiteur", "熟食 外帶"), (r"\bpoulet", "雞肉 烤雞"), *_FOOD, None, (r"gare", "車站旁"), *_PLACES],
    "GB": [(r"fish ?(&|and|n) ?chips|fish bar|chippy|fryer|fisheries|poppie.?s", "炸魚薯條"), (r"flat iron", "平價牛排 牛排"), (r"burger (&|and) lobster", "龍蝦堡 龍蝦"), (r"dishoom", "印度菜 排隊名店 早餐"), (r"duck (&|and) waffle", "高空景觀餐廳 夜景"), (r"^sketch\b", "粉紅下午茶 下午茶"), (r"padella", "義大利麵 排隊名店"), (r"gordon ramsay|hell.?s kitchen", "地獄廚神 戈登拉姆齊"), (r"wagamama", "日式拉麵"),
           (r"four seasons.*(chinese|duck)|^four seasons( restaurant)?$", "文興酒家 烤鴨"), (r"beigel (bake|shop)", "鹹牛肉貝果 貝果"), (r"nando.?s|peri", "葡式烤雞 烤雞"), (r"pret a manger|\bpret\b", "三明治 輕食"), (r"greggs", "香腸捲 平價麵包"), (r"ben.?s cookies", "軟餅乾 餅乾"), (r"gail.?s", "麵包 可頌"), (r"monmouth", "咖啡 排隊名店"), (r"\bpies?\b", "鹹派 英式"), (r"\broasts?\b|carvery", "週日烤肉 烤牛肉 英式"), (r"scones?\b", "司康 下午茶"),
           (r"jerk|caribbean", "牙買加烤雞 加勒比菜"), (r"spice|balti|masala", "印度 咖哩"), (r"duck", "鴨肉 烤鴨"), *_FOOD, None, *_PLACES],
    "IT": [(r"tiramis[uù]|^pompi|two sizes", "提拉米蘇 甜點"), (r"sant.?eustachio", "鹿角咖啡 咖啡"), (r"tazza d.oro", "金杯咖啡 咖啡冰沙"), (r"caff[eè] greco", "希臘咖啡館 最古老咖啡館"), (r"giolitti", "冰淇淋 百年冰淇淋"), (r"antico vinaio", "排隊三明治 三明治"), (r"pizzarium|bonci", "切片披薩 披薩"), (r"roscioli", "培根蛋麵 麵包"), (r"supp?l[iì]", "炸飯糰 小吃"), (r"maritozz", "鮮奶油麵包 甜點"), (r"porchetta|fraschetta", "烤豬肉 小酒館"),
           (r"pins[ae]\b|pinser", "羅馬披薩 披薩"), (r"al taglio", "切片披薩 披薩"), (r"piadin", "義式薄餅"), (r"cannol", "西西里捲 甜點"), (r"carciof|ghetto|giudia", "炸朝鮮薊 猶太菜"), (r"tavola calda|rosticceria|gastronomia", "熟食 自助餐"), (r"aperitiv", "餐前酒 酒吧"), (r"norcineria|salum", "火腿 熟食"), (r"cucina|locanda|taverna|antica", "義大利菜"), *_FOOD, (r"^(gran )?bar\b", "咖啡 義式咖啡"), None, *_PLACES],
}

HOTEL = ("hotel", {"lodging"}, r"^(?!.*(\bspa$|restaurant|lounge|\bbar\b|parking|conference|luggage)).*(?:h[ôo]tel|hostel|\binn\b|albergo|b ?& ?b\b|guest ?house|suites?\b|residen[cz]|novotel|ibis|mercure|hilton|marriott|premier inn|travelodge|holiday inn|citadines|citizenm|domus|relais|pensione|auberge)")
# 打卡亂取的名字（「Londres. Museo. Britanico」）：提到這些有名的地方、又對不上 FAMOUS 的景點不收。
NOT_SIGHTS = r"louvre|l[uo]v+re|lourve|loure |amboise|athens|londra|parigi|birmingham|honiman|versall|vers[ae]i?ll?es|versalles|chambord|commarin|british mus|britan|natur.*hist|natural hyst|nat.*history|scien\w* mus|muse\w+ de science|tuss?aud|tussad|[sc]+herlock|victoria.*albert|windsor|eiffel|orsay|rod[ai]n|invalid|vatican|vatik|coloss|borghese|sistin|pompidou|d.orsay|gladiator|copenhagen|denmark|oxford|cambridge|londres|\bitaly|firenze|venezia|milano|napoli|madrid|barcelona|amsterdam|new york|human zoo|zoo art|tattoo|앞|sidewalk|gestito|prison"

MUSEUM = ("sight", {"museum", "art_museum", "history_museum", "science_museum", "zoo", "aquarium", "palace", "castle"}, r"mus[ée]e|museum|museo|musei|\bgallery|galleria (nazionale|borghese|d.arte)|fondation|\bzoo\b|bioparco|aquarium|acquario|\bpalace\b|castle|castel|ch[âa]teau")
GIFT = ("gift", {"gift_shop", "souvenir_store"}, r"souvenir|cadeaux|\bgifts?\b|regali")
OTHERS = {
    "FR": [("market", {"shopping", "market", "farmers_market"}, r"^(?!.*(super|hyper|inter|brico|cocci|pharma|petit|c[ôo]t[ée]|branch|city|bio\b|carrefour|auchan|franprix|express|garage|gambler|[àa] pied|c[ée]line|exotique|sarl|frais|kasher|afrique|votre|du temps|bon march|[oô] march[ée]|gourmand)).*\bmarch[ée] (?:couvert|aux|de|des|du|d.|saint|bio|[A-Z]?\w+)\b"),
           ("mall", {"department_store", "shopping_mall"}, r"^(centre commercial .{3,28}|beaugrenelle.*|italie ?(2|deux)|les quatre temps|westfield les 4 temps|passy plaza|bercy village|carrousel du louvre|la vall[ée]e village|val d.europe)$"), MUSEUM, GIFT, HOTEL],
    "GB": [("market", {"shopping", "market", "farmers_market"}, r"^(?!.*(super|mini|express|foods? market|off licen|ltd|marketing|research|halal|meat|fish market|stock)).*(?:farmers.? market|(street|road|lane|flea|antiques?|flower|vintage|christmas|night|maltby|broadway|leather lane|greenwich|sunday|night) market)( |$)"),
           ("mall", {"department_store", "shopping_mall", "shopping"}, r"^(?!.*(argos|parking|keys|management|,|shoes|webuy|asylum|office|gift|mr |aldo)).*(?:shopping cent(re|er)$|^john lewis( (&|and) partners)?( oxford street)?$|^one new change$|^burlington arcade$|^brent cross$|^peter jones$|^london designer outlet$|^icon outlet)"), MUSEUM, GIFT, HOTEL],
    "IT": [("market", {"shopping", "market", "farmers_market"}, r"^(?!.*(in.?s mercato|super|ingrosso|usato|parchegg|immobil|srl|s\.r\.l|box|market)).*\bmercato (?:rionale|coperto|di|delle|dei|del|della|contadino|campagna|settimanale|san|flaminio|latino|esquilino)\b"),
           ("mall", {"department_store", "shopping_mall", "shopping"}, r"^(centro commerciale .{3,28}|coin( excelsior.*)?|euroma ?2|porta di roma.*|castel romano.*outlet.*|maximo shopping center|galleria commerciale .{3,20})$"), MUSEUM, GIFT, HOTEL],
}

_LUXURY = [
    (r"^(maison )?louis vuitton", "LV 路易威登 精品 包包"), (r"^chanel\b", "香奈兒 精品 包包"), (r"^herm[èe]s( (paris|boutique|london|roma))?$", "愛馬仕 精品 包包"), (r"^(christian )?dior( |$)", "迪奧 精品"), (r"^gucci", "古馳 精品 包包"), (r"^prada", "普拉達 精品 包包"), (r"^c[eé]line( (paris|london|rom[ae]).*)?$", "思琳 精品 包包"), (r"^longchamp", "瓏驤 包包 水餃包"), (r"^(maison )?goyard", "戈雅 精品 包包"), (r"^burberry", "博柏利 精品 風衣"),
    (r"^(saint laurent|yves saint laurent)", "聖羅蘭 YSL 精品"), (r"^cartier", "卡地亞 精品 珠寶"), (r"^tiffany", "蒂芙尼 珠寶"), (r"^(bulgari|bvlgari)", "寶格麗 精品 珠寶"), (r"^fendi", "芬迪 精品 包包"), (r"^(bottega veneta|balenciaga|loewe|valentino|givenchy|miu miu|moncler)( (boutique|paris|london|rom[ae]).*)?$", "精品 包包"), (r"^polene|^pol[èe]ne", "Polène 包包"), (r"^(vivienne westwood)", "薇薇安魏斯伍德 土星項鍊"),
]
_COMMON = [
    *_LUXURY, (r"\buniqlo\b", "優衣庫 UNIQLO 衣服 服飾"), (r"^muji\b", "無印良品 MUJI 生活用品"), (r"^zara( |$)|^h ?& ?m( |$)|^mango( |$)|^cos$", "衣服 服飾"), (r"^sephora", "絲芙蘭 化妝品 美妝"), (r"^primark", "平價衣服 服飾"), (r"^lush( |$)", "手工皂 浴球 伴手禮"), (r"^disney ?store", "迪士尼商店 玩具"), (r"^(the )?lego\W*$|^(the )?lego\b.*(store|shop|harrods)", "樂高 玩具"), (r"^pop ?mart", "泡泡瑪特 公仔"), (r"^(foot locker|jd sports|nike( |$)|adidas( |$))", "球鞋 鞋店"), (r"^decathlon", "迪卡儂 運動用品"),
    (r"nannybag|luggage storage|left luggage|\bconsigne|deposito bagagli|bagbnb|stasher", "寄放行李 行李寄存 寄物"), (r"bureau de change|currency exchange|money exchange|foreign exchange|cambio (valut|val)|^change (?!ma |de |ton)|no1 currency", "換錢 換匯 匯兌"), (r"^(?!.*(tantr|naturi|[ée]roti|yoni|lingam|sensu|nuru|\bnud|adult|escort|body ?to ?body|happy|outcall|gay|for men|homme)).*(\bmassages?\b|massaggi)", "按摩 SPA"), (r"cooking class|cours de cuisine|la cuisine paris|cooking school", "料理教室"), (r"twinings|whittard|mariage fr[èe]res|kusmi|\bdammann|palais des th[ée]s|bird (&|and) blend", "茶葉 伴手禮"), (r"official.*(shop|store)|club shop|megastore", "球衣 紀念品"),
]
STORES = {
    "FR": [*_COMMON, (r"^monoprix", "Monoprix 超市 伴手禮"), (r"^(carrefour (city|market)|franprix|intermarch[ée]|auchan|u express|lidl|la grande [ée]picerie)", "超市"), (r"^citypharma|pharmacie monge", "藥妝 便宜藥妝 藥局"), (r"pharmacie", "藥局 藥妝"), (r"^nicolas$|caviste|repaire de bacchus|lavinia", "葡萄酒 酒專賣"), (r"^fnac\b", "書店 3C"), (r"diptyque|officine universelle|buly", "香氛 香水 伴手禮"), (r"^(parfum\w* |mus[ée]e du parfum )?fragonard", "香水 香水博物館 伴手禮"), (r"bateaux? (mouches|parisiens)|vedettes", "塞納河遊船 遊船"), (r"sandro|^maje$|claudie pierlot|^ba&sh", "法國品牌 女裝 衣服")],
    "GB": [*_COMMON, (r"^(m&s( (simply food|foodhall))?|marks (&|and) spencer( .*food.*)?)$", "瑪莎 超市 伴手禮 餅乾"), (r"^(waitrose|sainsbury.?s( local)?|tesco( (superstore|metro|express|extra))?|whole foods|asda|lidl|aldi|morrisons|co-op food)( |$)", "超市"), (r"^(boots|superdrug)( pharmacy)?$", "藥妝 藥局"), (r"^(waterstones|foyles|daunt books|hatchards)", "書店"), (r"^(jo malone|penhaligon)", "香水 伴手禮"), (r"^cath kidston", "碎花包 伴手禮"), (r"^(the )?whisky|whiskey", "威士忌 酒專賣"), (r"^dr\.? ?martens", "馬汀鞋 靴子"), (r"thames clippers|river cruise|city cruises", "泰晤士河遊船 遊船"), (r"^tk ?maxx", "折扣服飾 衣服"), (r"house of minalima|harry potter", "哈利波特 紀念品")],
    "IT": [*_COMMON, (r"^(conad|coop( (?!social)|$)|carrefour|pam( |$)|todis|elite super|supermercato|esselunga|lidl|eurospin|penny|tigre)", "超市 伴手禮"), (r"^farmacia (?!.*(veterin))", "藥局 藥妝"), (r"santa maria novella", "香氛 百年藥局 伴手禮"), (r"^(kiko|wycon)", "平價彩妝 化妝品"), (r"^bialetti", "摩卡壺 伴手禮"), (r"^(feltrinelli|la feltrinelli|mondadori)", "書店"), (r"^(ovs|upim)$", "平價衣服 服飾"), (r"^eataly", "義大利食材 伴手禮 超市"), (r"pelletteria|\bpelle\b|leather", "皮件 皮革 包包"), (r"^castroni", "咖啡豆 食材 伴手禮"), (r"^venchi", "巧克力 冰淇淋 伴手禮"), (r"vespa.*(rent|tour|nolegg)|scooter rent", "偉士牌 租機車")],
}
CONFIDENCE = {"mall": 0.8, "market": 0.75, "hotel": 0.75, "sight": 0.85}
NOT_FOOD = r"sodexo|compass group|cantine d.entreprise|staff (restaurant|canteen)|mensa (aziendale|universitaria)|\batm\b|internet cafe|supplier|equipment|wholesale|\bclosed\b|permanently|ferm[ée] d[ée]finitiv|chiuso definitiv|cat[ée]ring|events? (ltd|company|agency)|[ée]v[ée]nementiel|laundr|\boffice|head ?quarter|si[èe]ge social|food ?truck hire|consult"
NOT_PLACES = r"parking|parchegg|\batm\b|hall of res|ambassador.?s res|student|[ée]tudiant|studenti|\badoma\b|\behpad\b|care home|nursing|casa di riposo|property|properties|lettings|immobili|laundry|lavander|construction|furniture|driving|academy of|closed|permanently|ferm[ée] d[ée]finitiv|estate agent|head ?office|si[èe]ge social|serviced office"

LOCAL_AREAS = {
    "FR": [(r"montmartre", "蒙馬特"), (r"\bmarais\b", "瑪黑區"), (r"saint.germain|st.germain", "聖日耳曼"), (r"champs.?[ée]lys", "香榭麗舍 香榭大道"), (r"quartier latin", "拉丁區"), (r"bastille", "巴士底"), (r"\bop[ée]ra\b", "歌劇院區"), (r"louvre", "羅浮宮"), (r"eiffel", "艾菲爾鐵塔"), (r"belleville", "美麗城"), (r"montparnasse", "蒙帕納斯"), (r"gare du nord", "巴黎北站"), (r"gare de lyon", "里昂車站"),
           (r"pigalle", "皮加勒"), (r"versailles", "凡爾賽"), (r"d[ée]fense", "拉德芳斯"), (r"disney", "迪士尼"), (r"\bparis\b", "巴黎")],
    "GB": [(r"\bsoho\b", "蘇活區"), (r"covent garden", "柯芬園"), (r"camden", "肯頓"), (r"shoreditch", "肖迪奇"), (r"mayfair", "梅費爾"), (r"kensington", "肯辛頓"), (r"chelsea", "切爾西"), (r"notting hill", "諾丁丘"), (r"greenwich", "格林威治"), (r"king.?s cross", "國王十字"), (r"westminster", "西敏"), (r"victoria\b", "維多利亞"), (r"paddington", "帕丁頓"), (r"hyde park", "海德公園"), (r"canary wharf", "金絲雀碼頭"),
           (r"piccadilly", "皮卡迪利"), (r"oxford (street|circus)", "牛津街"), (r"chinatown", "中國城 唐人街"), (r"wembley", "溫布利"), (r"wimbledon", "溫布頓"), (r"windsor", "溫莎"), (r"london", "倫敦")],
    "IT": [(r"trastevere", "越台伯河區 特拉斯提弗列"), (r"\btrevi\b", "許願池"), (r"navona", "納沃納廣場"), (r"vatican", "梵蒂岡"), (r"termini", "特米尼車站"), (r"colosse", "競技場"), (r"\bmonti\b", "蒙蒂區"), (r"testaccio", "泰斯塔奇奧"), (r"spagna|spanish steps", "西班牙廣場"), (r"pantheon", "萬神殿"), (r"\brom[ae]\b", "羅馬")],
}
LOCAL_AREAS = {k: [(re.compile(a, re.I), b) for a, b in v] for k, v in LOCAL_AREAS.items()}


def clean_phone(digits, country):
    """法國 1-23-45-67-89、英國 20-7946-0000、義大利市話前面的 0 要留著（06-1234567）。"""
    code = CALLING[country]
    if not digits.startswith(code):
        return ""
    local = digits[len(code):]
    if country == "IT":
        if not 8 <= len(local) <= 11:
            return ""
        cut = 2 if local.startswith("06") else 3
        return f"+39 {local[:cut]}-{local[cut:]}"
    local = local.lstrip("0")
    if country == "FR":
        return f"+33 {local[0]}-{local[1:3]}-{local[3:5]}-{local[5:7]}-{local[7:]}" if len(local) == 9 else ""
    if len(local) != 10:
        return ""
    return f"+44 {local[:2]}-{local[2:6]}-{local[6:]}" if local.startswith("2") else f"+44 {local[:4]}-{local[4:]}"


# 有名的地方：（名字, 種類, 中文, 緯度, 經度）。教堂放 sight，不放 temple（App 會寫成寺廟）。
FAMOUS = {
    "FR": [
        ("Tour Eiffel|La Tour Eiffel|Eiffel Tower", "sight", "艾菲爾鐵塔 巴黎鐵塔 夜景", 48.8583, 2.2945),
        ("(Mus[ée]e du )?Louvre( Museum)?|Le Louvre", "sight", "羅浮宮 盧浮宮 蒙娜麗莎 博物館", 48.8611, 2.3359),
        ("Pyramide du Louvre|Louvre Pyramid", "sight", "玻璃金字塔 羅浮宮金字塔", 48.861, 2.3359),
        ("Arc de Triomphe( de l.[ÉE]toile)?", "sight", "凱旋門", 48.8738, 2.295),
        ("(Cath[ée]drale )?Notre[- ]Dame( de Paris)?( Cathedral)?", "sight", "巴黎聖母院 聖母院 教堂", 48.8529, 2.3499),
        ("(La )?Sainte[- ]Chapelle", "sight", "聖禮拜堂 彩繪玻璃 教堂", 48.8554, 2.345),
        ("(La )?Conciergerie", "sight", "巴黎古監獄", 48.8559, 2.346),
        ("Mus[ée]e d.Orsay|Orsay Museum", "sight", "奧賽美術館 奧賽博物館 印象派 梵谷", 48.8599, 2.3265),
        ("Mus[ée]e de l.Orangerie", "sight", "橘園美術館 莫內 睡蓮", 48.8638, 2.3227),
        ("(Basilique du )?Sacr[ée][- ]C(œ|oe)ur( de Montmartre)?( Basilica)?", "sight", "聖心堂 蒙馬特 教堂 夜景", 48.8868, 2.343),
        ("Place du Tertre", "sight", "小丘廣場 畫家廣場 蒙馬特", 48.8863, 2.3409),
        ("(Le )?Mur des Je t.aime|Wall of Love", "sight", "愛牆 我愛你牆", 48.8848, 2.3385),
        ("(Le )?Moulin Rouge", "sight", "紅磨坊 歌舞秀", 48.8841, 2.3324),
        ("(Palais|Op[ée]ra) Garnier|Op[ée]ra National de Paris", "sight", "巴黎歌劇院 加尼葉歌劇院 歌劇魅影", 48.872, 2.3317),
        ("(Centre (Georges )?Pompidou|Pompidou Cent(er|re))", "sight", "龐畢度中心 現代藝術", 48.8605, 2.3524),
        ("(Le )?Panth[ée]on( de Paris)?", "sight", "先賢祠 萬神殿", 48.8462, 2.3461),
        ("(Jardin du|Jardins du) Luxembourg|Luxembourg Gardens?", "sight", "盧森堡公園", 48.8467, 2.3364),
        ("Jardin des Tuileries|Tuileries Garden", "sight", "杜樂麗花園", 48.8637, 2.3267),
        ("(L.)?H[ôo]tel (national )?des Invalides|Les Invalides", "sight", "傷兵院 榮軍院 拿破崙墓", 48.856, 2.3126),
        ("Mus[ée]e Rodin", "sight", "羅丹美術館 沉思者", 48.8547, 2.3159),
        ("Mus[ée]e (national )?Picasso([- ]Paris)?", "sight", "畢卡索美術館", 48.8599, 2.3621),
        ("Mus[ée]e Marmottan( Monet)?", "sight", "瑪摩丹美術館 莫內 日出印象", 48.8594, 2.2673),
        ("Grand Palais", "sight", "大皇宮", 48.8662, 2.3123),
        ("Petit Palais.*", "sight", "小皇宮 免費美術館", 48.866, 2.315),
        ("Pont Alexandre III", "sight", "亞歷山大三世橋", 48.8637, 2.3135),
        ("Place de la Concorde", "sight", "協和廣場 方尖碑", 48.8655, 2.3212),
        ("Place Vend[ôo]me", "sight", "凡登廣場 精品", 48.8675, 2.3294),
        ("Place des Vosges", "sight", "孚日廣場 瑪黑區", 48.8556, 2.3655),
        ("(Esplanade du )?Trocad[ée]ro", "sight", "特羅卡德羅 鐵塔拍照", 48.862, 2.2887),
        ("(Observatoire Panoramique de la )?Tour Montparnasse", "sight", "蒙帕納斯大樓 觀景台 夜景", 48.8421, 2.322),
        ("Fondation Louis Vuitton", "sight", "LV基金會 路易威登藝術中心", 48.8767, 2.2633),
        ("(Les )?Catacombes( de Paris)?|Catacombs of Paris", "sight", "巴黎地下墓穴 人骨", 48.8337, 2.3323),
        ("(Cimeti[èe]re du )?P[èe]re[- ]Lachaise( Cemetery)?", "sight", "拉雪茲神父公墓 名人墓園", 48.8601, 2.3891),
        ("Jardin des Plantes", "sight", "巴黎植物園 植物園", 48.844, 2.3597),
        ("(Grande Galerie de l.[ÉE]volution|Mus[ée]um national d.[Hh]istoire naturelle)", "sight", "自然史博物館 進化大展廊 親子", 48.8421, 2.3562),
        ("Cit[ée] des [Ss]ciences( et de l.[Ii]ndustrie)?", "sight", "科學工業城 科學館 親子", 48.8958, 2.388),
        ("Palais[- ]Royal|Domaine national du Palais-Royal", "sight", "皇家宮殿 黑白柱", 48.8635, 2.3369),
        ("Galerie Vivienne", "sight", "薇薇安拱廊 拱廊街", 48.8667, 2.3397),
        ("Shakespeare (and|&) Company", "gift", "莎士比亞書店 書店", 48.8526, 2.3471),
        ("Pont Neuf", "sight", "新橋", 48.8578, 2.3419),
        ("Pont des Arts", "sight", "藝術橋 情人橋", 48.8584, 2.3375),
        ("(Bourse de Commerce.*|Pinault Collection)", "sight", "皮諾美術館 商業交易所", 48.8628, 2.3428),
        ("Atelier des Lumi[èe]res", "sight", "光影工坊 光之工作室 沉浸式", 48.8619, 2.3811),
        ("(The )?Ch[âa]teau de Versailles|Palace of Versailles|Versailles Palace", "sight", "凡爾賽宮 鏡廳", 48.8044, 2.1216),
        ("Galeries Lafayette( (Paris )?Haussmann)?( Paris)?", "mall", "老佛爺百貨 拉法葉百貨 百貨", 48.8737, 2.3322),
        ("Printemps( Haussmann)?( Paris)?", "mall", "春天百貨 百貨", 48.874, 2.3277),
        ("(Le )?Bon March[ée]( Rive Gauche)?", "mall", "樂蓬馬歇百貨 百貨", 48.8516, 2.3237),
        ("La Samaritaine|Samaritaine|DFS Samaritaine", "mall", "莎瑪麗丹百貨 百貨", 48.8593, 2.3424),
        ("BHV( .*)?|(Le )?BHV( .*)?", "mall", "BHV 市政廳百貨 百貨", 48.8575, 2.3533),
        ("(Westfield )?Forum des Halles", "mall", "磊阿勒商場 購物中心", 48.8619, 2.3471),
        ("March[ée] aux Puces( de Saint-Ouen.*)?|Puces de Saint-Ouen.*", "market", "聖圖安跳蚤市場 跳蚤市場 二手市集", 48.903, 2.3401),
        ("March[ée] des Enfants[- ]Rouges", "market", "紅孩兒市場 市場小吃", 48.8633, 2.3609),
        ("Parc Disneyland( Paris)?|Disneyland (Park|Paris)|Disneyland Park Paris", "sight", "巴黎迪士尼 迪士尼樂園 親子", 48.8723, 2.7761),
    ],
    "GB": [
        ("Big Ben|Elizabeth Tower", "sight", "大笨鐘", 51.5007, -0.1246),
        ("(Houses of Parliament|Palace of Westminster|UK Parliament)", "sight", "國會大廈 西敏宮", 51.4994, -0.1246),
        ("Westminster Abbey", "sight", "西敏寺 教堂", 51.4994, -0.1274),
        ("(The )?British Museum", "sight", "大英博物館 博物館", 51.5193, -0.1269),
        ("Buckingham Palace", "sight", "白金漢宮 衛兵交接", 51.5008, -0.1427),
        ("(The )?London Eye|lastminute.com London Eye", "sight", "倫敦眼 摩天輪", 51.5033, -0.1197),
        ("(The )?Tower of London", "sight", "倫敦塔 皇冠珠寶", 51.5081, -0.0763),
        ("Tower Bridge( Exhibition)?", "sight", "倫敦塔橋 塔橋", 51.5055, -0.0754),
        ("St\\.? Paul.?s Cathedral", "sight", "聖保羅大教堂 教堂", 51.5138, -0.0984),
        ("(The )?National Gallery", "sight", "國家美術館 國家藝廊 梵谷向日葵", 51.5089, -0.1288),
        ("National Portrait Gallery", "sight", "國家肖像館", 51.5093, -0.1282),
        ("Trafalgar Square", "sight", "特拉法加廣場", 51.5082, -0.1283),
        ("Tate Modern", "sight", "泰特現代美術館", 51.5074, -0.0994),
        ("Tate Britain", "sight", "泰特不列顛 泰納", 51.4911, -0.1276),
        ("(The )?Natural History Museum", "sight", "自然史博物館 恐龍 親子", 51.4965, -0.176),
        ("(The )?Science Museum", "sight", "科學博物館 親子", 51.4974, -0.1762),
        ("(The )?(Victoria (and|&) Albert Museum|V ?& ?A( Museum)?)", "sight", "維多利亞與亞伯特博物館 V&A", 51.4969, -0.1721),
        ("Hyde Park", "sight", "海德公園", 51.5074, -0.1631),
        ("Kensington Palace", "sight", "肯辛頓宮", 51.5051, -0.1881),
        ("Regent.?s Park", "sight", "攝政公園", 51.5301, -0.1556),
        ("St\\.? James.?s Park", "sight", "聖詹姆士公園", 51.5031, -0.1344),
        ("Primrose Hill", "sight", "櫻草花丘 倫敦夜景", 51.5391, -0.1616),
        ("(ZSL )?London Zoo", "sight", "倫敦動物園 親子", 51.5353, -0.1552),
        ("SEA ?LIFE.*(London)?( Aquarium)?", "sight", "倫敦水族館 親子", 51.5016, -0.1195),
        ("Madame Tussauds( London)?", "sight", "杜莎夫人蠟像館 蠟像館", 51.5229, -0.1549),
        ("(The )?Sherlock Holmes Museum", "sight", "福爾摩斯博物館 貝克街221B", 51.5238, -0.1585),
        ("Piccadilly Circus", "sight", "皮卡迪利圓環", 51.5099, -0.1344),
        ("Leicester Square", "sight", "萊斯特廣場 音樂劇票", 51.5104, -0.1301),
        ("Covent Garden( Market)?", "market", "柯芬園 街頭藝人 市集", 51.512, -0.1227),
        ("(The )?Shard|(The )?View from (The|the) Shard", "sight", "碎片塔 觀景台 夜景", 51.5044, -0.0865),
        ("Sky Garden", "sight", "空中花園 免費觀景台 夜景", 51.5112, -0.0835),
        ("(The )?Horizon 22", "sight", "Horizon 22 免費觀景台", 51.5144, -0.0831),
        ("Millennium Bridge", "sight", "千禧橋 哈利波特", 51.5098, -0.0985),
        ("Shakespeare.?s Globe( Theatre)?", "sight", "莎士比亞環球劇場", 51.5081, -0.0971),
        ("Churchill War Rooms", "sight", "邱吉爾戰情室", 51.5022, -0.1293),
        ("HMS Belfast", "sight", "貝爾法斯特號 軍艦", 51.5066, -0.0813),
        ("Royal Observatory( Greenwich)?", "sight", "格林威治天文台 本初子午線", 51.4773, -0.0012),
        ("Cutty Sark", "sight", "卡蒂薩克號 帆船", 51.4829, -0.0096),
        ("Greenwich Market", "market", "格林威治市集 市集", 51.4816, -0.009),
        ("(The )?Abbey Road( (Crossing|Studios))?", "sight", "艾比路 披頭四 斑馬線", 51.532, -0.1782),
        ("Platform 9.*|(The )?Harry Potter Shop( at (Platform 9.*|King.*))?", "sight", "九又四分之三月台 哈利波特", 51.5322, -0.1239),
        ("Leadenhall Market", "market", "利德賀市場 哈利波特", 51.5127, -0.0836),
        ("Borough Market", "market", "波羅市場 美食市場", 51.5056, -0.0903),
        ("Camden (Market|Lock Market)", "market", "肯頓市集 市集", 51.5413, -0.1461),
        ("Portobello Road( Market)?", "market", "波多貝羅市集 諾丁丘 古董市集", 51.5161, -0.2051),
        ("(Old )?Spitalfields Market", "market", "老斯皮塔佛德市集 市集", 51.5196, -0.0754),
        ("Columbia Road Flower Market", "market", "哥倫比亞路花市 花市", 51.5294, -0.0694),
        ("Brick Lane( Market)?", "market", "紅磚巷 市集 塗鴉", 51.5175, -0.0707),
        ("Harrods", "mall", "哈洛德百貨 百貨", 51.4992, -0.163),
        ("Selfridges( London)?", "mall", "塞爾福里奇百貨 百貨", 51.5145, -0.1523),
        ("Liberty( London)?", "mall", "利百提百貨 百貨", 51.5138, -0.1401),
        ("Fortnum (&|and) Mason", "mall", "福南梅森 茶葉 下午茶 伴手禮", 51.5082, -0.1382),
        ("Harvey Nichols", "mall", "哈維尼克斯百貨 百貨", 51.5016, -0.1597),
        ("Hamleys( Toy Shop)?( London)?", "gift", "哈姆雷斯玩具店 玩具 親子", 51.5128, -0.1401),
        ("M ?& ?M.?s (World|London|Store)( London)?", "gift", "M&M巧克力世界 巧克力", 51.5105, -0.1311),
        ("(The )?LEGO.? Store( London| Leicester Square)?", "gift", "樂高旗艦店 樂高", 51.5105, -0.1307),
        ("Battersea Power Station", "mall", "巴特西發電廠 購物中心", 51.4818, -0.1446),
        ("Coal Drops Yard", "mall", "煤炭場購物區 購物中心", 51.5358, -0.1265),
        ("Westfield Stratford City|West ?[Ff]ields?.*(Strat|Stafford|Statford|Straf).*", "mall", "西田購物中心 史特拉福", 51.5431, -0.0072),
        ("Westfield London|West ?[Ff]ields?.*", "mall", "西田購物中心", 51.5075, -0.2213),
        ("(Royal Botanic Gardens,? )?Kew( Gardens)?", "sight", "邱園 皇家植物園", 51.4782, -0.2985),
        ("Hampton Court Palace", "sight", "漢普頓宮", 51.4037, -0.3377),
        ("Emirates Stadium", "sight", "酋長球場 兵工廠 足球", 51.555, -0.1084),
        ("Stamford Bridge( Stadium)?", "sight", "史丹佛橋球場 切爾西 足球", 51.4817, -0.191),
        ("Wembley Stadium", "sight", "溫布利球場 足球", 51.5561, -0.2796),
        ("(All England Lawn Tennis.*|Wimbledon (Lawn Tennis )?Museum)", "sight", "溫布頓網球場 網球", 51.4345, -0.2134),
        ("(His|Her) Majesty.?s Theatre", "sight", "歌劇魅影 音樂劇", 51.5081, -0.132),
        ("Lyceum Theatre( London)?", "sight", "獅子王 音樂劇", 51.5115, -0.1201),
        ("Sondheim Theatre", "sight", "悲慘世界 音樂劇", 51.512, -0.1328),
        ("Apollo Victoria( Theatre)?", "sight", "女巫前傳 Wicked 音樂劇", 51.4956, -0.1426),
        ("Palace Theatre( London)?", "sight", "哈利波特舞台劇", 51.5131, -0.1298),
        ("Royal Albert Hall", "sight", "皇家亞伯特音樂廳", 51.501, -0.1774),
        ("Little Venice", "sight", "小威尼斯 運河", 51.5212, -0.1824),
        ("Neal.?s Yard", "sight", "尼爾巷 彩色小巷", 51.5144, -0.1263),
        ("(The )?(Making of Harry Potter|Warner Bros\\.? Studio Tour).*", "sight", "哈利波特片場 哈利波特影城 華納兄弟 親子", 51.6904, -0.4184),
        ("Windsor Castle", "sight", "溫莎城堡", 51.4839, -0.6044),
    ],
    "IT": [
        ("Colosseo|(The )?Colosseum|(Parco archeologico del )Colosseo", "sight", "羅馬競技場 競技場 鬥獸場", 41.8903, 12.4924),
        ("Foro Romano|(The )?Roman Forum", "sight", "古羅馬廣場 羅馬廣場 羅馬議事廣場", 41.892, 12.4864),
        ("(Monte )?Palatino|Palatine Hill", "sight", "帕拉提諾山 巴拉丁諾山", 41.8882, 12.487),
        ("Arco di Costantino|Arch of Constantine", "sight", "君士坦丁凱旋門", 41.8898, 12.4907),
        ("Pantheon( Roma?)?", "sight", "萬神殿 萬神廟", 41.8986, 12.4768),
        ("(La )?Fontana di Trevi|Trevi Fountain", "sight", "許願池 特雷維噴泉 特萊維噴泉", 41.901, 12.4833),
        ("(Scalinata di )?(Trinit[àa] dei Monti)|Spanish Steps", "sight", "西班牙階梯 羅馬假期", 41.906, 12.4828),
        ("Piazza di Spagna", "sight", "西班牙廣場", 41.9057, 12.4823),
        ("Piazza Navona", "sight", "納沃納廣場 四河噴泉", 41.8989, 12.4731),
        ("Piazza Venezia", "sight", "威尼斯廣場", 41.8961, 12.4824),
        ("(Altare della Patria|(Monumento a )?Vittorio Emanuele II( Monument)?|Il Vittoriano)", "sight", "祖國祭壇 維托里亞諾 結婚蛋糕", 41.8947, 12.4832),
        ("(Basilica di San Pietro|St\\.? Peter.?s Basilica).*", "sight", "聖彼得大教堂 梵蒂岡 圓頂", 41.9022, 12.4537),
        ("Piazza San Pietro|St\\.? Peter.?s Square", "sight", "聖彼得廣場 梵蒂岡", 41.9022, 12.4574),
        ("Musei Vaticani|Vatican Museums?", "sight", "梵蒂岡博物館", 41.9049, 12.4546),
        ("(Cappella Sistina|Sistine Chapel)", "sight", "西斯汀禮拜堂 創世紀 最後的審判", 41.9029, 12.4544),
        ("Castel Sant.?Angelo", "sight", "聖天使堡", 41.9031, 12.4663),
        ("Ponte Sant.?Angelo", "sight", "聖天使橋", 41.9019, 12.4664),
        ("Bocca della Verit[àa]|Mouth of Truth", "sight", "真理之口 羅馬假期", 41.8883, 12.4815),
        ("(Galleria|Museo e Galleria) Borghese|Borghese Gallery", "sight", "博爾蓋塞美術館 貝尼尼", 41.9141, 12.4921),
        ("Villa Borghese", "sight", "博爾蓋塞公園", 41.9129, 12.4847),
        ("(Terrazza del )?Pincio", "sight", "蘋丘 夕陽 觀景台", 41.9112, 12.4793),
        ("Piazza del Popolo", "sight", "人民廣場", 41.9107, 12.4764),
        ("Campo de.? ?Fiori", "market", "花市廣場 百花廣場 市集", 41.8956, 12.4721),
        ("Musei Capitolini|Capitoline Museums?", "sight", "卡比托利歐博物館 母狼", 41.8929, 12.4828),
        ("(Piazza del )?Campidoglio", "sight", "卡比托利歐廣場 米開朗基羅", 41.8932, 12.483),
        ("(Fori Imperiali|Foro di Traiano|Mercati di Traiano.*)", "sight", "圖拉真市場 帝國廣場", 41.8952, 12.4852),
        ("Terme di Caracalla|Baths of Caracalla", "sight", "卡拉卡拉浴場", 41.8789, 12.4924),
        ("Terme di Diocleziano.*", "sight", "戴克里先浴場", 41.9037, 12.498),
        ("Circo Massimo", "sight", "大競技場 馬西莫賽車場", 41.886, 12.4857),
        ("Largo (di Torre )?Argentina|(Area [Ss]acra di )?Largo.*Argentina", "sight", "銀塔廣場 貓咪廣場 凱撒遇刺", 41.8954, 12.4769),
        ("(Papal )?(Basilica (Papale )?di )?Santa Maria Maggiore", "sight", "聖母大殿 教堂", 41.8976, 12.4985),
        ("(Arcibasilica |Basilica )?(di )?San Giovanni in Laterano", "sight", "拉特朗聖若望大殿 教堂", 41.8858, 12.5056),
        ("(Basilica (di )?)?San Pietro in Vincoli", "sight", "聖彼得鎖鏈教堂 摩西像", 41.8939, 12.4932),
        ("(Basilica (di )?)?Santa Maria in Trastevere", "sight", "越台伯河聖母大殿 教堂", 41.8894, 12.4695),
        ("(Chiesa (di )?)?Santa Maria della Vittoria", "sight", "勝利聖母教堂 聖女大德蘭 貝尼尼", 41.9047, 12.4942),
        ("(Chiesa (di )?)?Sant.?Ignazio( di Loyola)?.*", "sight", "聖依納爵教堂 天頂畫 鏡子", 41.8988, 12.4798),
        ("(Basilica (di )?)?San Paolo fuori le Mura", "sight", "城外聖保羅大殿", 41.8587, 12.4768),
        ("(Belvedere del )?Gianicolo", "sight", "賈尼科洛山 觀景台 夕陽", 41.8915, 12.4614),
        ("Giardino degli Aranci", "sight", "橘子公園 夕陽", 41.885, 12.4804),
        ("(Il )?Buco della [Ss]erratura.*|(The )?Aventine Keyhole", "sight", "鑰匙孔 馬爾他騎士團", 41.8829, 12.4784),
        ("Via Appia Antica|Appia Antica", "sight", "亞壁古道", 41.8568, 12.5228),
        ("Catacombe di San Callisto", "sight", "聖加理多地下墓穴", 41.8589, 12.5107),
        ("Catacombe di San Sebastiano", "sight", "聖塞巴斯蒂亞諾地下墓穴", 41.8559, 12.5158),
        ("(MAXXI.*|Museo nazionale delle arti del XXI secolo)", "sight", "MAXXI 二十一世紀美術館", 41.9288, 12.4657),
        ("Piramide (Cestia|di Caio Cestio)", "sight", "塞斯提烏斯金字塔", 41.8764, 12.4809),
        ("(Quartiere )?Copped[èe]|Quartiere Copped[èe]", "sight", "科佩德街區", 41.9184, 12.503),
        ("Fontana (del Tritone)", "sight", "海神噴泉", 41.9037, 12.4885),
        ("Palazzo Barberini|(Gallerie|Galleria) Nazional[ei].*Barberini.*", "sight", "巴貝里尼宮 國立古代藝術美術館", 41.9035, 12.4903),
        ("Palazzo Doria Pamphil[ij]|(Galleria )?Doria Pamphil[ij]", "sight", "多利亞潘菲利美術館", 41.8973, 12.4811),
        ("(La )?Rinascente( Roma)?.*", "mall", "文藝復興百貨 百貨", 41.9033, 12.4847),
        ("Galleria Alberto Sordi", "mall", "阿爾貝托索迪拱廊 購物中心", 41.901, 12.4808),
        ("Mercato (di )?Testaccio", "market", "泰斯塔奇奧市場 美食市場", 41.8768, 12.4738),
        ("Mercato Trionfale", "market", "特里翁法萊市場 傳統市場", 41.9097, 12.4526),
        ("Mercato Centrale( Roma)?", "market", "中央市場 美食街 特米尼", 41.8987, 12.5037),
        ("(Mercato di )?Porta Portese", "market", "波塔波泰塞跳蚤市場 跳蚤市場", 41.8839, 12.474),
    ],
}
