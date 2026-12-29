"""瑞士、德國、土耳其、紐西蘭、加拿大的店家規則，和義大利多加的威尼斯、佛羅倫斯、米蘭、比薩、五漁村（做法跟歐洲、澳洲一樣，載入時併進 shops_europe.py 的表）。

有名的吃的寫在 WORDS（分店很多），有名的景點、市場、商場寫在 FAMOUS（座標跟 OpenStreetMap 核對過）。
"""
import re

import shops_english as english
import shops_europe as europe

COUNTRIES = ("CH", "DE", "TR", "NZ", "CA")
europe.COUNTRIES += COUNTRIES
europe.CALLING.update({"CH": "41", "DE": "49", "TR": "90", "NZ": "64", "CA": "1"})

for _k, _v in {
    "swiss_restaurant": "瑞士菜 起司鍋", "fondue_restaurant": "起司鍋 起司火鍋 瑞士菜", "german_restaurant": "德國菜 德國豬腳", "canadian_restaurant": "加拿大菜", "poutinerie_restaurant": "肉汁起司薯條 肉汁薯條", "piadina_restaurant": "義式薄餅", "waffle_restaurant": "鬆餅 早午餐 早餐", "kofta_restaurant": "土耳其肉丸",
    "syrian_restaurant": "中東菜", "arabian_restaurant": "中東菜", "egyptian_restaurant": "中東菜 非洲菜", "israeli_restaurant": "中東菜", "afghani_restaurant": "阿富汗菜 烤肉串 亞洲料理", "south_indian_restaurant": "印度菜 咖哩 印度 印度料理", "north_indian_restaurant": "印度菜 咖哩 印度 印度料理", "tibetan_restaurant": "西藏菜 餃子 亞洲料理", "hungarian_restaurant": "匈牙利菜",
}.items():
    europe.CATEGORIES.setdefault(_k, _v)

# 德語區（瑞士、德國）共用。
_GERMAN = [
    (r"r[öo]sti(?!z|c)", "薯餅 瑞士薯餅"), (r"schnitzel", "炸豬排"), (r"schweinshax|haxn|haxe", "德國豬腳 烤豬腳"), (r"w[üu]rst|bratwurst|sternen ?grill", "香腸 德國香腸 小吃"), (r"bre[tz]+[eo]l|bre[tz]n|brezelk", "德國結 蝴蝶餅 麵包"), (r"konditorei|confiseri[ei]", "甜點 蛋糕"), (r"b[äa]cker|backst|backhaus|\bbeck\b|\bbrot|hofpfister|rischart", "麵包"),
    (r"\bbier|br[äa]u(?!n)", "啤酒"), (r"\bwein|vinothek", "葡萄酒"), (r"\beis\b|eiscaf[eé]|eisdiele|gelat", "冰淇淋"), (r"k[äa]se", "起司 乳酪"), (r"kebap|kebab|d[öo]ner", "沙威瑪 土耳其烤肉"), (r"imbiss", "小吃 熱狗"), (r"\bfisch|nordsee", "海鮮 炸魚"), (r"fr[üu]hst[üu]ck", "早餐 早午餐"), (r"\bchina|chinesisch", "中式 中國菜"), (r"\basia\b|asiatisch", "亞洲料理"),
]
_GERMAN_PLACES = [(r"pension|gasthof|gasthaus", "民宿 住宿"), (r"jugendherberge|youth hostel|backpacker", "青年旅館 青旅"), (r"schloss", "城堡 宮殿"), (r"tierpark", "動物園 親子"), (r"\bberghaus|berggasthaus", "山屋 住宿")]
_ENGLISH = [(r"seafood|fish ?market|oyster", "海鮮 生蠔"), (r"lobster", "龍蝦"), (r"tea ?rooms?|high tea", "下午茶 司康"), (r"\bpies?\b", "派 肉派"), (r"cheesecake shop", "蛋糕"), (r"\bpub\b|tavern|ale ?house", "酒吧 啤酒"), (r"boba|bubble tea|gong cha|chatime|coco fresh|the alley|tiger sugar", "珍珠奶茶 手搖"), (r"hot ?pot", "火鍋"), (r"dim sum", "港式飲茶 點心"), (r"bakehouse|baker[yi]|\bbread", "麵包"), (r"roast(er|ery)", "咖啡")]

europe.WORDS.update({
    "CH": [(r"spr[üu]ngli", "史賓利 馬卡龍 巧克力 百年甜點"), (r"l[äa]derach", "萊德拉 巧克力 伴手禮"), (r"\blindt\b", "瑞士蓮 巧克力 伴手禮"), (r"teuscher|max chocolatier|bachmann|honold|chocola|schoggi", "巧克力 伴手禮"), (r"zeughauskeller", "軍械庫餐廳 德國豬腳 香腸"), (r"\bhiltl", "希爾特 世界最老素食餐廳 素食 自助餐"), (r"\btibits", "素食 自助餐"), (r"swiss chuchi|fondue|chäsalp|raclette|walliser|adlers", "起司鍋 起司火鍋 烤起司 瑞士菜"),
           (r"kronenhalle", "王冠餐廳 名畫餐廳 瑞士菜"), (r"migros.?restaurant|coop.?restaurant|manora", "平價自助餐 自助餐"), (r"piz gloria", "007餐廳 旋轉餐廳"), (r"whymper", "起司鍋 瑞士菜"), (r"bergrestaurant|bergrest|bergbeizli|\balp\b|h[üu]tte", "山上餐廳 瑞士菜"), (r"old swiss house", "瑞士老屋餐廳 炸小牛排 瑞士菜"), (r"kai ?mug|suan long", "泰式 亞洲料理"),
           (r"rest(aurant)? .*(krone|kreuz|r[öo]ssli|l[öo]wen|hirschen|adler|b[äa]ren|sternen)|gasthof|gasthaus|wirtschaft|stube", "瑞士菜"), *_GERMAN, *europe._FOOD, None, *_GERMAN_PLACES, *europe._PLACES],
    "DE": [(r"hofbr[äa]uhaus", "皇家啤酒屋 HB啤酒屋 啤酒 德國豬腳"), (r"augustiner", "奧古斯丁 啤酒 德國豬腳"), (r"paulaner|l[öo]wenbr[äa]u|hacker.?pschorr|spaten|franziskaner|sch(ne)?i?neider ?(br[äa]u|weisse)|ayinger|ratskeller|n[üu]rnberger bratwurst", "啤酒 德國菜 德國豬腳 香腸"), (r"haxnbauer|hax ?n", "德國豬腳 烤豬腳 排隊名店"), (r"schmalznudel|caf[eé] frischhut", "炸麵包 排隊名店"), (r"tantris", "米其林"), (r"dallmayr", "達爾麥亞 咖啡 高級食材"), (r"\bk[äa]fer\b", "Käfer 高級食材 德國菜"),
           (r"caf[eé] luitpold|rischart|woerner", "甜點 蛋糕 咖啡廳"), (r"weisswurst|wei[sß]+wurst|zum franziskaner", "白香腸 香腸"), (r"biergarten|beer garden|seehaus|hirschgarten|chinesischer turm|keller\b", "啤酒花園 啤酒 德國豬腳"), (r"wirtshaus|gasthaus|gasthof|gastst[äa]tte|wirtschaft|bayerisch|bavarian|st[üu]berl|stubn|wirt\b|schwaiger", "德國菜 巴伐利亞菜 德國豬腳"), (r"burger ?house|hans im gl[üu]ck|ruff", "漢堡"), (r"pommes", "薯條"), (r"wienerwald", "烤雞"), (r"vinzenzmurr|metzger", "熟食 香腸 德式肉餅"), (r"leberk[äa]", "德式肉餅 小吃"), (r"eat happy", "壽司"), *_GERMAN, *europe._FOOD, None, *_GERMAN_PLACES, *europe._PLACES],
    "TR": [(r"hac[ıi] bekir", "土耳其軟糖 百年老店 伴手禮"), (r"g[üu]ll[üu]o[ğg]lu|baklava", "果仁蜜餅 巴克拉瓦 甜點"), (r"haf[ıi]z mustafa", "果仁蜜餅 土耳其軟糖 百年甜點 排隊名店"), (r"mado\b|dondurma", "土耳其冰淇淋 冰淇淋"), (r"k[üu]nefe", "起司絲餅 甜點"), (r"saray muhallebi|muhallebi|[öo]zs[üu]t|pastane", "米布丁 甜點 蛋糕"), (r"nusr[\- ]?et", "撒鹽哥 撒鹽哥牛排 牛排"), (r"selim usta|sultanahmet k[öo]ftecisi", "蘇丹艾哈邁德肉丸 土耳其肉丸 百年老店"), (r"k[öo]fte", "土耳其肉丸"), (r"[çc]i[ğg] ?k[öo]fte", "生肉丸 素肉丸 捲餅"),
           (r"[iİ]skender", "伊斯坎德烤肉 沙威瑪 烤肉"), (r"d[öo]ner", "沙威瑪 旋轉烤肉 烤肉"), (r"d[üu]r[üu]m", "捲餅 沙威瑪"), (r"testi|pottery kebab|jar kebab", "陶罐燉肉 瓦罐燉肉 烤肉"), (r"kebap|kebab|ocakba[şs][ıi]|\bet\b|adana|urfa|cağ", "土耳其烤肉 烤肉"), (r"simit", "芝麻圈 土耳其貝果 早餐"), (r"\bpide|lahmacun", "土耳其披薩 披薩"), (r"b[öo]rek", "土耳其千層酥 鹹派 早餐"), (r"g[öo]zleme", "土耳其煎餅 煎餅"), (r"kumpir", "烤馬鈴薯 馬鈴薯"), (r"kokore[çc]", "烤羊腸 小吃"), (r"midye", "淡菜飯 淡菜 小吃"), (r"mant[ıi]", "土耳其餃子 餃子"), (r"[çc]orba", "扁豆湯 湯"), (r"tantuni", "碎肉捲餅 捲餅"),
           (r"bal[ıi]k ?ekmek|fish sandwich", "烤魚三明治 鯖魚三明治"), (r"bal[ıi]k|deniz ?[üu]r[üu]n", "海鮮 烤魚"), (r"meyhane", "土耳其小酒館 小菜 酒吧"), (r"kahvalt[ıi]|breakfast|van ", "土耳其早餐 早餐"), (r"kahve|coffee|mandabatmaz", "土耳其咖啡 咖啡"), (r"[çc]ay (bah|ev|oca)|[çc]ay\b", "土耳其紅茶 茶館"), (r"nargile|hookah", "水煙 茶館"), (r"tavuk|pili[çc]", "雞肉 烤雞"), (r"lokanta|ev yemek|mutfa[kğ]|sofras[ıi]|usta\b|restoran", "土耳其菜 家常菜"), (r"f[ıi]r[ıi]n|ekmek", "麵包"), (r"[çc]ikolata", "巧克力"), (r"waffle", "鬆餅"), (r"\bterrace|\broof|teras", "景觀餐廳 屋頂餐廳"), *europe._FOOD, None,
           (r"cave|ma[ğg]ara|\bcav[ea]s?\b", "洞穴飯店 洞窟飯店 住宿"), (r"pansiyon", "民宿 住宿"), (r"konak|k[öo][şs]k", "老宅飯店 宅邸"), (r"\bcami[i]?\b|mosque", "清真寺"), (r"m[üu]ze", "博物館"), (r"(dolma ?bah[çc]e|topkap[ıi]|beylerbeyi|[çc][ıi]ra[ğg]an|y[ıi]ld[ıi]z|tekfur|k[üu][çc][üu]ksu).*(saray|palace)|saray[ıi]? m[üu]ze", "宮殿"), (r"kilise|church", "教堂"), (r"[çc]ar[şs][ıi]", "市集"), *europe._PLACES],
    "NZ": [(r"fergburger", "Ferg漢堡 皇后鎮漢堡 漢堡 排隊名店"), (r"fergbaker|ferg baker", "肉派 麵包 排隊名店"), (r"mrs ferg|patagonia", "冰淇淋 巧克力"), (r"giapo", "冰淇淋 網美冰淇淋"), (r"depot eatery|\bdepot\b", "生蠔 紐西蘭菜 排隊名店"), (r"best ugly", "貝果"), (r"whittaker", "巧克力 伴手禮"), (r"flame bar", "豬肋排 肋排"), (r"lone star", "豬肋排 牛排 美式"), (r"\blamb\b", "羊排 羊肉"), (r"mussel", "淡菜 海鮮"), (r"cr[ae]yfish", "龍蝦 海鮮"), (r"h[aā]ngi", "毛利窯烤 毛利料理"),
           (r"st pierre|sushi", "壽司"), (r"noodle canteen", "炒麵 亞洲料理"), (r"muffin break", "瑪芬 咖啡"), (r"hell pizza|sal.?s", "披薩"), (r"winery|vineyard|cellar door|gibbston|cloudy bay|mudbrick|cable bay|stonyridge", "酒莊 葡萄酒"), (r"cookie ?time|cookie bar", "餅乾 伴手禮"), (r"honey", "蜂蜜 伴手禮"), *_ENGLISH, *europe._FOOD, None,
           (r"motel|motor (inn|lodge)", "汽車旅館 住宿"), (r"holiday park|top 10", "露營車營地 住宿"), (r"resort", "渡假村 飯店 住宿"), (r"thermal|geyser|hot (pool|spring)", "地熱 溫泉"), *europe._PLACES],
    "CA": [(r"tim horton", "提姆霍頓 國民咖啡 甜甜圈 咖啡"), (r"poutine|smoke.?s pout", "肉汁起司薯條 肉汁薯條 加拿大小吃"), (r"japadog", "日式熱狗 熱狗 排隊名店"), (r"beaver ?tails?|queues de castor", "河狸尾巴 海狸尾巴 甜點"), (r"st\.? lawrence .*bacon|carousel bakery|peameal", "豆粕培根三明治 三明治"), (r"\bmiku\b|minami", "炙燒壽司 日本料理 景觀餐廳"), (r"joe fortes", "生蠔 海鮮 牛排"), (r"rodney.?s", "生蠔 海鮮"), (r"tacofino", "墨西哥菜 塔可"), (r"medina", "早午餐 鬆餅 排隊名店"), (r"jam caf[eé]", "早午餐 排隊名店"), (r"lee.?s donuts|cartems|honey.?s", "甜甜圈"),
           (r"earnest ice|rain or shine|bella gelateria|la casa gelato", "冰淇淋"), (r"santouka|ramen|danbo|marutama|kinton", "拉麵"), (r"guu\b|izakaya", "居酒屋"), (r"cactus club|earls|the keg|milestones|moxie", "加拿大連鎖餐廳 牛排 美式"), (r"swiss chalet", "烤雞"), (r"mary brown|popeye|church.?s", "炸雞"), (r"^a ?& ?w\b|harvey.?s|hero certified|triple o|white spot", "漢堡"), (r"pacific mall|crystal mall|richmond night", "亞洲美食"), (r"uncle tetsu", "徹思叔叔 起司蛋糕"), (r"cobs bread", "麵包"), (r"terroni|libretto", "披薩 義大利麵"), (r"canoe\b|360 restaurant|360 the rest", "景觀餐廳 加拿大菜"), (r"sud forno|nadege", "甜點"),
           (r"maple (syrup|sugar|glaz|treat)", "楓糖"), (r"ice ?wine|winery|estate wine|vineyard|inniskillin|peller", "冰酒 酒莊 葡萄酒"), (r"pho\b", "越南河粉 河粉"), (r"shawarma", "沙威瑪"), (r"salmon", "鮭魚 海鮮"), (r"purdy|rocky mountain choc", "巧克力 伴手禮"), *_ENGLISH, *europe._FOOD, None,
           (r"motel|motor (inn|lodge)", "汽車旅館 住宿"), (r"resort", "渡假村 飯店 住宿"), (r"^fairmo?u?nt banff spr|^banff springs$", "班夫溫泉飯店 班夫溫泉酒店 費爾蒙 城堡飯店 飯店 住宿"), (r"fairmont", "費爾蒙 城堡飯店 飯店"), *europe._PLACES],
})
_cut = europe.WORDS["IT"].index(None)
europe.WORDS["IT"][:0] = [
    (r"bistecca|fiorentina", "佛羅倫斯丁骨牛排 丁骨牛排 牛排"), (r"lampredott|trippa", "牛肚包 牛肚 小吃"), (r"schiacciat", "佛卡夏三明治 三明治"), (r"cicchett|bacaro|bacar[oi]\b|osteria al squero|cantin(e|a) del vino", "威尼斯小菜 小酒館"), (r"florian", "花神咖啡館 百年咖啡館"), (r"luini", "炸披薩餃 潘澤羅堤 排隊名店"), (r"spontini", "厚片披薩 披薩"), (r"panettone|marchesi|cova\b", "潘娜朵尼 甜點 百年甜點"), (r"risotto|milanese", "番紅花燉飯 燉飯 米蘭菜"), (r"vivoli|badiani|la sorbettiera|perch[eé] no|suso", "冰淇淋 排隊名店"), (r"harry.?s bar", "貝里尼調酒 調酒 酒吧"), (r"seppia|nero di", "墨魚麵 海鮮"),
    (r"focacc", "佛卡夏 麵包"), (r"pesto", "青醬 義大利麵"), (r"fritt|friggitoria", "炸海鮮 小吃"), (r"pescher|pesce|\bmare\b|frutti di mare", "海鮮"), (r"poke\b|pokeria", "夏威夷蓋飯 生魚蓋飯"), (r"starbucks reserve roastery", "星巴克臻選烘焙工坊 星巴克"),
]
del _cut

_SUPER = europe._SUPER
_GERMAN_STORES = [(r"apotheke", "藥局 藥妝"), (r"^(dm$|dm.?drogerie|dm .*markt|rossmann|bipa)|^m[üu]ller( drogerie.*| markt.*| parf.*| reformhaus)?$", "藥妝 德國藥妝 伴手禮"), (r"^import parfumerie|^marionnaud|^douglas", "香水 美妝"), (r"dirndl|tracht|lederhose|angermaier", "巴伐利亞傳統服飾 傳統服飾"), (r"chocola|schokola|confiserie", "巧克力 伴手禮"), (r"^(thalia|hugendubel|orell f[üu]ssli)", "書店"), (r"(velo|fahrrad|bike).*(verleih|verm|rent)|rent.?a.?bike", "租腳踏車"), (r"skiverleih|ski ?rent|^skiset|intersport.*rent|\brent\b.*\b(ski|sport)", "租雪具 滑雪"), (r"paraglid|gleitschirm|tandem.?(fl[uy]|paragl|factory)", "飛行傘 滑翔傘"), (r"swarovski", "施華洛世奇 水晶 伴手禮")]
europe.STORES.update({
    "CH": [*europe._COMMON, (r"^pharmacie|^farmacia|pharmacie (?!v[ée]t)", "藥局 藥妝"), (r"^(librairie|payot)( |$)", "書店"), (r"^(coop( |$)|migros( |$)|denner|aldi|lidl|spar( |$)|volg|globus|manor food)(?!.*(pronto|bank|klub|bau|reis|tank|vital))", _SUPER), (r"bucherer|rolex|omega( |$)|^iwc|patek|tag heuer|breitling|tissot|longines|uhren|watches of|^swatch( |$)|hublot|k[iu]rchhofer|g[üu]belin", "手錶 瑞士錶 名錶"), (r"victorinox|schweizer messer|swiss army", "瑞士刀 伴手禮"), (r"^(l[äa]derach|lindt|spr[üu]ngli)", "巧克力 伴手禮"), (r"^freitag( |$)", "FREITAG 帆布包 包包"), (r"^on (store|shop|flagship)|^on running", "On昂跑 運動鞋 球鞋"), (r"^mammut", "長毛象 登山用品"), (r"^caran.?d.?ache", "卡達 文具 色鉛筆 伴手禮"), (r"souvenir|schweizer heimatwerk|swiss made", "紀念品 伴手禮"), (r"k[äa]serei|cheese", "起司 乳酪 伴手禮"), *_GERMAN_STORES],
    "DE": [*europe._COMMON, (r"^(rewe|edeka|aldi|lidl|penny|netto|norma|kaufland|tengelmann|tegut|hit |alnatura|denn.?s|vollcorner|e center)(?!.*(bau|getr|reise|tank|tele|express))", _SUPER), (r"^birkenstock", "勃肯鞋 鞋店"), (r"^rimowa", "日默瓦 行李箱"), (r"^(mcm|bree)( |$)", "德國品牌 包包"), (r"\bwmf|^zwilling|silit|fissler", "鍋具 刀具 廚具 德國製"), (r"^steiff", "金耳扣泰迪熊 玩具 伴手禮"), (r"k[äa]the wohlfahrt|weihnachts?.?(artikel|schmuck|deko|welt|laden|haus)|christmas (shop|store)", "聖誕飾品 伴手禮"), (r"^haribo|^ritter sport|^milka", "軟糖 巧克力 伴手禮"), (r"porzellan.*nymphenburg|rosenthal( (studio|store|shop|m[üu]nchen|outlet).*)?$|\bmeissen", "瓷器 伴手禮"), (r"fc bayern.*(fan.?shop|store|shop|world)|\bfan.?shop", "拜仁慕尼黑 球衣 紀念品"), (r"^(ludwig beck|oberpollinger|galeria)", "百貨"), (r"^nivea", "妮維雅 保養品 伴手禮"), (r"hofbr[äa]uhaus.*(shop|store)", "啤酒杯 伴手禮"), *_GERMAN_STORES],
    "TR": [*europe._COMMON, (r"^([şs]ok( |$)|migros|m migros|carrefoursa|b[iİ]m( |$)|a ?101|macrocenter|happy center)(?!.*(petrol|depo|bank))", _SUPER), (r"eczane", "藥局"), (r"^(gratis|watsons|rossmann|eve( (shop|kozmetik.*))?$|flormar|golden rose)", "藥妝 化妝品 美妝"), (r"hamam[ıi]?\b|turkish bath", "土耳其浴 澡堂 SPA"), (r"lokum|turkish delight|[şs]ekerci(?!han| o[ğg]| vet)|haf[ıi]z mustafa(?! efendi)|hac[ıi] bekir", "土耳其軟糖 伴手禮"), (r"baharat|spice|m[ıi]s[ıi]r [çc]ar[şs]", "香料 伴手禮"), (r"kuru ?yemi[şs]|nuts", "堅果 伴手禮"), (r"kuru ?kahveci mehmet|^mehmet efendi", "土耳其咖啡 咖啡粉 伴手禮"), (r"\bhal[ıi](c[ıi](?!o)| (?!saha|y[ıi]ka))|\bhal[ıi]$|carpet(?! clean)|kilim(?!ci)|\brugs?\b", "地毯 土耳其地毯 伴手禮"), (r"seramik|ceramic(?! garage)|(?<!sigorta )[çc]ini\b|pottery|[çc][öo]mlek", "陶瓷 彩繪瓷盤 伴手禮"), (r"(mosaic|mozaik).*(lamp|lamba|at[öo]lye|studio|\bart|work)|(turkish|ottoman) lamp|\blambac[ıi]", "馬賽克燈 土耳其燈 伴手禮"), (r"^pa[şs]abah[çc]e( (ma[ğg]aza|store|outlet).*)?$", "玻璃杯 茶杯 伴手禮"), (r"^(madame coco|englı?i?sh home)|^karaca( (home|ev |z[üu]cc|ma[ğg]aza|outlet|jumbo).*)?$", "餐具 居家用品"),
           (r"\bderi\b|leather", "皮件 皮革 皮衣"), (r"evil ?eye|nazar boncu", "藍眼睛 惡魔之眼 伴手禮"), (r"^(lc wa[iİ]k[iİ]k[iİ]|defacto|koton|mavi( (jeans|store|ma[ğg]aza.*|outlet))?$|colin.?s|ipekyol( |$)|boyner|beymen|vakko|mudo)", "土耳其品牌 衣服 服飾"), (r"^(d&r|remzi kitab|pandora kitap)", "書店"), (r"fenerium|gs ?store|galatasaray store|kartal yuvas", "球衣 紀念品"), (r"d[öo]viz|(?<!armani )(?<!crypto )\bexchange$", "換錢 換匯 匯兌"), (r"balloon|\bbalon(culuk|lar[ıi]? tur| tur)", "熱氣球"), (r"\batv\b(?!.*(st[üu]dyo|m[üu]ge))|jeep safari|horse (riding|ranch)|\bat [çc]iftli[ğg]i", "沙灘車 騎馬 體驗"), (r"(bosphorus|bosporus|bo[ğg]az|istanbul).*(boat|cruise|yacht|tekne)|bo[ğg]az.*\btur(u|lar[ıi])?\b|bosphorus tour|turyol|[şs]ehir hatlar[ıi]|dentur", "博斯普魯斯遊船 遊船"), (r"whirling|^dervish|(sema|semazen).*(t[öo]ren|show|cerem|g[öo]ster)", "旋轉舞 表演"), (r"turkish night", "土耳其之夜 表演"), (r"cooking (class|school|course|alaturka)", "料理教室")],
    "NZ": [*europe._COMMON, (r"^(countdown|woolworths|new world|pak.?n.?save|four square|fresh ?choice|super ?value|costco|farro)(?!.*(fuel|pharm))", "超市 伴手禮"), (r"^(chemist warehouse|unichem|life pharmacy|bargain chemist)", "藥妝 保健食品 便宜藥妝"), (r"pharmacy", "藥局"), (r"m[aā]nuka\b|honey\b|comvita", "麥蘆卡蜂蜜 蜂蜜 伴手禮"), (r"aotea gifts|kiwi (gift|souvenir)|skykiwi|discovery (shop|gift)", "紐西蘭伴手禮 伴手禮"), (r"merino|possum|\bwool(?!w|s?ton)|sheepskin|icebreaker|untouched world|\bugg", "羊毛 美麗諾羊毛 衣服 伴手禮"), (r"^(kathmandu|macpac|torpedo7|bivouac|outside sports)", "登山用品 戶外用品"), (r"pounamu(?! gard)|greenstone(?! (recr|tv|group|terr))|mountain jade|\bjade (factory|carv|and|&|gallery)|by jade$", "綠石 玉 伴手禮"), (r"^(the warehouse|kmart)( |$)(?!stat)", "平價百貨 生活用品"), (r"^farmers( (?!fresh|market|support|pay|box|santa).*)?$|^ballantynes", "百貨"), (r"^(whitcoulls|paper plus|unity books|dymocks)", "書店 文具"), (r"^smiggle|^typo$", "文具 伴手禮"), (r"^jb hi.?fi|^noel leeming", "3C 電器"), (r"^(glassons|hallenstein|cotton on|barkers|max$)", "紐西蘭品牌 衣服 服飾"),
           (r"bung[ye]+|aj hackett", "高空彈跳"), (r"skydiv|\bnzone", "跳傘"), (r"jet ?boat|shotover jet|kjet|kawarau jet", "噴射快艇"), (r"\bzorb", "滾球 太空球"), (r"paraglid|g ?force", "飛行傘 滑翔傘"), (r"^(?!.*(rescue|trust)).*heli(copter|works|line| tours|views)|^over the top", "直升機 觀光"), (r"milford (sound|track|cruise)|pure milford|real ?nz|real journeys|cruise milford|southern discoveries|doubtful sound", "米佛峽灣 一日遊 遊船"), (r"whale.*(watch|safari|dolphin)|dolphin.*(safari|cruise|swim|encounter|watch)", "賞鯨 賞海豚 遊船"), (r"fullers|explore group|harbour (cruise|sail)|\bferry (terminal|building|ticket|service)|\bferries\b", "渡輪 遊船"), (r"stargaz|dark sky", "觀星"), (r"campervan|jucy|maui (rental|motor)|britz|apollo motor|motorhome", "露營車 租車"), (r"hot air balloon|ballooning", "熱氣球"), (r"ski (rental|hire)|snowboard (rental|hire)|snow rental", "租雪具 滑雪"), (r"luge", "斜坡滑車"), (r"rafting", "泛舟"), (r"wine t(our|rail)", "酒莊行程 葡萄酒"), (r"hobbiton", "哈比屯 一日遊")],
    "CA": [*europe._COMMON, (r"^(loblaws|metro( ?[-#].*| plus.*| ontario.*)?$|sobeys|no ?frills|real canadian superstore|save.?on.?foods|safeway|whole foods|longo.?s|walmart|costco|freshco|food basics|t ?& ?t( super.*)?$|h mart|iga( |$)|farm boy|city market|urban fare|galleria super|pat (mart|central)|fortinos)(?!.*(gas|pharm|optic|photo|liquor|vision|tire|medic))", "超市 伴手禮"), (r"^(t ?& ?t( super.*)?$|h mart|galleria super|pat (mart|central)|osaka super)", "亞洲超市 大統華"), (r"^(shoppers drug mart|rexall|london drugs|pharmaprix|pharmasave)", "藥妝 藥局"), (r"pharmacy|drug mart", "藥局"), (r"maple (syrup|sugar|gift|souvenir|treat|delight|leaf (gift|souvenir|place$))|canad(a|ian) (gift|souvenir)|souvenir", "楓糖 紀念品 伴手禮"), (r"^roots( canada.*| x .*| leather.*| .*outpost| kids| store| outlet)?$", "Roots 加拿大品牌 衣服"), (r"^canada goose", "加拿大鵝 羽絨衣 加拿大品牌"), (r"^arc.?teryx", "始祖鳥 登山用品 加拿大品牌"), (r"^lululemon", "露露樂蒙 瑜珈褲 運動服 加拿大品牌"), (r"^(aritzia|moose knuckles|mackage|nobis|frank (&|and) oak|joe fresh|ssense|kit (&|and) ace)", "加拿大品牌 衣服 服飾"),
           (r"^(winners( .*(homesense|marshalls).*)?$|marshalls|homesense|saks off|nordstrom rack)", "折扣服飾 便宜名牌 衣服"), (r"^(mec( |$)|mountain equipment|sport chek|altitude sports|atmosphere$)", "登山用品 戶外用品"), (r"^holt renfrew|^simons$", "百貨"), (r"^(indigo( |$)(?!.*(body|manuf|medic|educ|event|meadow|sutra|park))|chapters|bmv books)", "書店"), (r"^dollarama", "一元商店 平價百貨 生活用品"), (r"^best buy(?!.*(auto|inc|ltd))|^apple (store|eaton|pacific|yorkdale|sherway|square one|richmond)", "3C 電器"), (r"^david.?s ?tea|^tea ?leaves|murchie", "茶葉 伴手禮"), (r"^(purdys|rogers.? choc|laura secord(?! (mon|apa|home|sch|pub))|soma choc)", "巧克力 伴手禮"), (r"^(lcbo|bc liquor|wine rack|the wine shop)", "冰酒 葡萄酒 酒專賣"), (r"ice ?wine", "冰酒 伴手禮"), (r"^(raptors|maple leafs|canucks|blue jays).*(store|shop|clubhouse)|^real sports app|jays shop|team store", "球衣 紀念品"), (r"whale.*(watch|tour|safari)|wild whales", "賞鯨 遊船"), (r"heli(copter| tours)", "直升機 觀光"), (r"(harbou?r|city|niagara|hornblower).*(cruise|tours?$)|boat tour", "遊船"), (r"(bike|cycle|spokes).*rent|rent.*bike", "租腳踏車"), (r"(ski|snow).*(rental)|rental.*(ski|snow)", "租雪具 滑雪"), (r"(canoe|kayak).*(rent|cent|tour|advent|shop)|(rent|tour).*(canoe|kayak)|canoes (and|&) kayak", "獨木舟")],
})
_IT_STORES = [(r"^(?!.*(imbarc|municip|\btour|\bisl|isola|museo|actv|faro|duomo|ufficio|fermata|hotel|rooms|parrocch)).*\bmurano\b|vetreria artistic|vetri d.arte|glass art|venetian glass", "玻璃 穆拉諾玻璃 伴手禮"), (r"maschere|\bmasks?\b(?! (parr|di omb))|ca.? macana", "威尼斯面具 面具 伴手禮"), (r"^(?!.*(fotogr|shoes|piazza|conserv|gondolina)).*gondol", "貢多拉 遊船"), (r"merlett|\blace\b(?! beauty)|^emili[ao] burano", "蕾絲 伴手禮"), (r"officina profumo", "香氛 百年藥局 伴手禮"), (r"scuola del cuoio|cuoio", "皮件 皮革 包包"), (r"^borsalino", "帽子 義大利品牌"), (r"^(geox|tod.?s\b|ferragamo|salvatore ferragamo)", "義大利品牌 鞋店"), (r"^(max mara|armani|emporio armani|dolce ?(&|e) ?gabbana|versace|missoni|etro\b|furla\b|coccinelle)", "義大利品牌 精品"), (r"^legami|boutique legami", "文具 伴手禮"), (r"^tigot[àa]|^acqua ?(&|e) ?sapone", "藥妝"), (r"\bboats? (tour|rent|exper|trip)|\bcruises?\b(?! term)|\bbattello|vaporetto", "遊船")]
europe.STORES["IT"] += _IT_STORES

# 德語區很多飯店叫「Hotel Restaurant Krone」，名字有 restaurant 也算；shops_english 的排除詞照用。
_HOTEL_NAMES = europe.HOTEL_2[2].split(")).*(?:", 1)[1][:-1]
HOTEL = ("hotel", {"lodging"}, r"^(?!.*(parking|conference|luggage|verwaltung|gmbh$)).*(?:" + _HOTEL_NAMES + r"|gasthof|gasthaus|jugendherberge|backpacker|lodge\b|resort|ferienwohn|chalet|motel ?one|hyatt|sheraton|westin|four seasons|berghaus)")
HOTEL_TR = ("hotel", {"lodging"}, r"^(?!.*(\bspa$|\bbar\b|parking|otopark|luggage|yurdu|yurt\b|apart\b)).*(?:" + _HOTEL_NAMES + r"|\botel[iİ]?\b|pansiyon|konak|cave|ma[ğg]ara|kona[ğg][ıi]|resort|palace|palas|hyatt|sheraton|four seasons|swissotel|cappadocia|bosphorus)")
_GERMAN_MARKET = r"^(?!.*(super|gmbh|bio ?markt|penny|bau|getr[äa]nke|elektro|drogerie|arbeits|fach|raiffeisen|fressnapf|exotic|entr[üu]mp|hunde|mini|asia|verlag)).*(?:flohmarkt|bauernmarkt|christkindl?markt|weihnachtsmarkt|wochenmarkt|farmers.? market|markthalle|b[üu]rkliplatz markt|elisabethmarkt|wiener ?markt|pasinger viktualienmarkt)\b"
europe.OTHERS.update({
    "CH": [("market", {"shopping", "market", "farmers_market"}, _GERMAN_MARKET), ("mall", {"department_store", "shopping_mall", "shopping"}, r"^(einkaufszentrum .{3,24}|shopping ?center .{3,20}|glattzentrum|sihlcity( .*)?|(shop.?ville|railcity).{0,24}|emmen ?center|mall of switzerland|the circle.{0,20}|manor( (ag|z[üu]rich|luzern|warenhaus))?|globus( (z[üu]rich|luzern|bahnhofstrasse|bellevue))?|loeb|airport shopping.{0,12})$"), europe.MUSEUM_2, europe.GIFT, HOTEL],
    "DE": [("market", {"shopping", "market", "farmers_market"}, _GERMAN_MARKET), ("mall", {"department_store", "shopping_mall", "shopping"}, r"^(einkaufszentrum .{3,24}|ekz .{3,20}|(pep|oez|olympia).{0,3}(neuperlach|einkaufszentrum)( ?\(.*\)| m[üu]nchen)?|pep|riem arcaden|pasing arcaden|stachus passagen|f[üu]nf h[öo]fe|hofstatt|galeria( .{3,24})?|karstadt( .{3,20})?|kaufhof( .{3,20})?|kustermann|mira( einkaufs.*)?|schwabylon|elisenhof|ingolstadt village)$"), europe.MUSEUM_2, europe.GIFT, HOTEL],
    "TR": [("market", {"shopping", "market", "farmers_market"}, r"^(?!.*(super|mini|express|s[üu]per|ltd|a\.?[şs]\.?$|bal[ıi]k market|\bet\b|etve|tavuk|g[ıi]da|hal[ıi]\b|\bbebe|antep|ucuzluk|galeri|\bav\b|amerikan|japon|\baeg\b|altun|kuru ?yemi)).*(?:pazar[ıi]$|bit pazar[ıi]|flea market|organik pazar|bazaar$|kapal[ıi] ?[çc]ar[şs][ıi]$|bedesten)"),
           ("mall", {"department_store", "shopping_mall", "shopping"}, r"^(?!.*(otopark|parking|ma[ğg]aza|[şs]ube|eczane|optik|kuaf|tekstil|gsm|cep |e-?bebek|tavuk|media ?markt|rossmann|pronail|levi|adidas|nike|hilfiger|kuyum|p[ıi]rlanta|moda$|boutique|evidea|do[ğg]ta[şs]|[iıİ]da[şs] |hatemo|g[üu]ltekin|homevim|mudo|imaginarium|toyzz|sneaks|sephora|^[şs]ok |lizay|gizia|boyner|bambi|gereç|alt[ıi]nba[şs]))(.{2,28} (avm|al[ıi][şs]veri[şs] merkezi|shopping (mall|center|centre)|outlet( center)?)|cevahir.{0,16}|zorlu center|kanyon( .{3,8})?|metrocity|istinyepark( istanbul)?|[öo]zd[iİ]lek ?park.{0,12}|akasya( .{3,8})?|emaar square.{0,8}|city.?s ni[şs]anta[şs][ıi]|demir[öo]ren.{0,12}|forum istanbul|mall of istanbul|marmara forum|vialand.{0,12}|galataport( istanbul)?|sapphire.{0,10}|trump (al[ıi][şs].*|towers.*)|capacity|galleria( atak[öo]y)?|tepe nautilus|capitol)$"),
           ("sight", europe.MUSEUM[1], r"^(?!.*(d[üu]kkan|shop|kafe|cafe|dernek|vakf[ıi]$|okul|school|gift)).*(?:m[üu]zes[iİ]|\bmuseum|galer[iİ]s[iİ]|saray[ıi]\b|palace$|akvaryum|aquarium|hayvanat|\bzoo\b|kasr[ıi]$|h[iİ]sar[ıi]$|castle$)"), europe.GIFT, HOTEL_TR],
    "NZ": [("market", {"shopping", "market", "farmers_market"}, english._MARKET), ("mall", {"department_store", "shopping_mall", "shopping"}, english._NOT_MALL + r".*(?:shopping (?:centre|center|mall|plaza)|^westfield .{3,24}|^sylvia park|^commercial bay|^botany town.*|^dress ?smart.*|^farmers( .{3,18})?|\bmall$|^the tannery|^riccarton (?:mall|house market)|^outlet city)$"), english.MUSEUM, europe.GIFT, english.HOTEL],
    "CA": [("market", {"shopping", "market", "farmers_market"}, english._MARKET), ("mall", {"department_store", "shopping_mall", "shopping"}, english._NOT_MALL + r"(?!.*(cannabis|cozy|fashion at|bikini|eyecare|pharm)).*(?:shopping (?:centre|center|mall)|\bmall$|town cent(?:re|er)$|^cf .{3,24}|^yorkdale( (?:mall|shopping).*)?|^holt renfrew.{0,12}|premium outlets?.*|^(?:toronto|tsawwassen|mcarthurglen|outlet collection|vaughan|designer|dixie|canada one).{0,14}outlet.{0,20}|^square one|^aberdeen centre|^parker place|^lansdowne centre|^oakridge.{0,16}|^the amazing brentwood|^bayview village|^dufferin mall|^promenade)$"), english.MUSEUM, europe.GIFT, english.HOTEL],
})

_FOREIGN = r"louvre|eiffel|vatican|coloss|versaill|british mus|sagrada|\btokyo\b|tattoo|sidewalk|prison|human zoo|zoo art|my house|\bhome\b|sex|erotic|cannabis|torture|bitcoin"
_ROME = "|".join(p for p in europe.NOT_SIGHTS.split("|") if p not in ("firenze", "venezia", "milano", r"\bitaly"))
europe.OWN_SIGHTS.update({
    "IT": _ROME + r"|\buf+iz+i|galleria del+.accademia|academia gal|ponte vecchio|bridge of sighs|leaning tower|last supper|\bcenacolo|da vinci.*last",
    "CH": _FOREIGN + r"|landesmuseum|national mus|kunsthaus|fifa|verkehrshaus|transport mus|lindt home|chapel bridge|lion mon|matterhorn mus|jungfrau",
    "DE": _FOREIGN + r"|deutsches mus|german mus|pinakothek|\bbmw\b|nymphenburg|neuschwan|hohenschwan|residen[cz]|allianz|linderhof|dachau|glypto|lenbach|brandhorst",
    "TR": _FOREIGN + r"|aya ?sof|hagia|top ?kap[ıi]|dolmabah|basilica|yerebatan|galata (tower|kule)|blue mosque|masumiyet|innocence|g[öo]reme (open|a[çc][ıi]k)|open air mus|a[çc][ıi]k ?hava|archaeolog.* mus|arkeoloji m|madame|rahmi|pera m[üu]|islamic art|t[üu]rk ve [iİ]slam|chora|kariye|beylerbeyi (pal|sar)|\bnone\b",
    "NZ": _FOREIGN + r"|sky ?tower|war memorial|auckland (museum|zoo)|kelly tarl|motat|art gallery|hobbiton|te puia|wai.?o.?tapu|agrodome|antarctic|canterbury mus|orana|willowbank|skyline",
    "CA": _FOREIGN + r"|cn tower|royal ontario|\brom\b|\bago\b|casa loma|ripley|hockey hall|science cent|vancouver (aquarium|art)|anthropology|science world|capilano|toronto zoo|bata shoe|aga khan|niagara falls|whyte",
})
for _k, _pattern in {"CH": r"\b(z[üu]rich|luzern|lucerne)\b", "DE": r"\b(munich|m[üu]nchen)\b", "TR": r"\bistanbul\b", "NZ": r"\bauckland\b", "CA": r"\b(toronto|vancouver)\b"}.items():
    europe.OTHER_CITIES[_k] = _pattern

europe.NOT_FOOD_HERE.update({
    "CH": europe._ADULT + r"|personalrestaurant|betriebsrest|mensa\b|kantine|wild bean|kontakt ?bar|cabaret|eurest|\bsv (group|rest)|migrolino|k kiosk|avec( |$)",
    "DE": europe._ADULT + r"|betriebsrest|mensa\b|kantine|casino gmbh|vereinsheim|eurest|nachtclub|kabarett|\bspielothek|shisha|verkaufsstelle|gmbh ?(&|u\.) ?co|partyservice",
    "TR": europe._ADULT + r"|pavyon|gazino|gece kul[üu]b|yemekhane|kantin[iİ]?\b|\bbayi[i]?\b|tekel\b|d[üu][ğg][üu]n|organizasyon|\btic\b|ltd|a\.?[şs]\.?$|genel m[üu]d|b[öo]lge m[üu]d|toptan|market$|k[ıi]raathane",
    "NZ": english._SKIP + r"|wild ?bean|\bltd\b|tuckshop|\btab\b|^bp ",
    "CA": english._SKIP + r"|cannabis|\binc\.?$|\bltd\.?$|\bcorp|circle k|legion\b|on the run",
})

europe.LOCAL_AREAS.update({k: [(re.compile(a, re.I), b) for a, b in v] for k, v in {
    "CH": [(r"bahnhofstrasse", "班霍夫大街 車站大街"), (r"niederdorf", "尼德多夫 老城區"), (r"hauptbahnhof|\bhb\b", "中央車站"), (r"grindelwald", "格林德瓦"), (r"lauterbrunnen", "勞特布魯嫩"), (r"interlaken", "因特拉肯"), (r"\bwengen", "溫根"), (r"m[üu]rren", "米倫"), (r"brienz", "布里恩茨"), (r"\bthun\b", "圖恩"), (r"jungfrau", "少女峰"), (r"zermatt", "策馬特"), (r"gornergrat", "葛納葛拉特"), (r"engelberg", "英格堡"), (r"titlis", "鐵力士山"), (r"pilatus", "皮拉圖斯山"), (r"\brigi\b", "瑞吉山"), (r"l[uo]zern|lucerne", "琉森 盧塞恩"), (r"z[üu]rich", "蘇黎世"), (r"flughafen|airport", "機場")],
    "DE": [(r"marienplatz", "瑪利恩廣場"), (r"viktualienmarkt", "穀物市場 維克圖阿連市場"), (r"schwabing", "施瓦賓"), (r"odeonsplatz", "音樂廳廣場"), (r"olympia", "奧林匹克公園"), (r"nymphenburg", "寧芬堡"), (r"hauptbahnhof", "中央車站"), (r"karlsplatz|stachus", "卡爾廣場"), (r"englisch.*garten", "英國花園"), (r"sendlinger", "森德林"), (r"flughafen|airport", "機場"), (r"f[üu]ssen", "福森 菲森"), (r"neuschwanstein|hohenschwangau|schwangau", "新天鵝堡"), (r"dachau", "達豪"), (r"m[üu]nchen|munich", "慕尼黑")],
    "TR": [(r"sultanahmet", "蘇丹艾哈邁德 老城區"), (r"taks[iİ]m", "塔克西姆 塔克辛"), (r"galata\b", "加拉達 加拉塔"), (r"karak[öo]y", "卡拉寇伊"), (r"be[şs][iİ]kta[şs]", "貝西克塔什"), (r"ortak[öo]y", "奧塔科伊"), (r"kad[ıi]k[öo]y", "卡德柯伊"), (r"[üu]sk[üu]dar", "于斯屈達爾"), (r"emin[öo]n[üu]", "艾米諾努"), (r"balat\b", "巴拉特 彩色屋"), (r"beyo[ğg]lu", "貝伊奧盧"), (r"[iİ]stiklal", "獨立大街"), (r"ni[şs]anta[şs]", "尼尚塔什"), (r"bosphorus|bo[ğg]az", "博斯普魯斯"), (r"g[öo]reme", "格雷梅 哥樂美"), (r"[üu]rg[üu]p", "于爾居普"), (r"u[çc]hisar", "烏奇薩"), (r"avanos", "阿瓦諾斯"), (r"nev[şs]eh[iİ]r", "內夫謝希爾"), (r"[ck]appadocia|kapadokya", "卡帕多奇亞"), (r"[iİ]stanbul", "伊斯坦堡")],
    "NZ": [(r"ponsonby", "龐森比"), (r"viaduct", "高架橋港"), (r"parnell", "帕奈爾"), (r"newmarket", "紐馬克特"), (r"mission bay", "傳教灣"), (r"waiheke", "懷希基島 激流島"), (r"devonport", "德文波特"), (r"takapuna", "塔卡普納"), (r"arrowtown", "箭鎮"), (r"lyttelton", "利特爾頓"), (r"akaroa", "阿卡羅阿"), (r"queenstown", "皇后鎮"), (r"rotorua", "羅托魯瓦"), (r"christchurch", "基督城"), (r"auckland", "奧克蘭"), (r"hobbiton|matamata", "哈比屯 瑪塔瑪塔")],
    "CA": [(r"gastown", "蓋士鎮 煤氣鎮"), (r"granville island", "格蘭維爾島 固蘭湖島"), (r"yaletown", "耶魯鎮"), (r"kitsilano|\bkits\b", "基斯蘭奴"), (r"robson", "羅布森街"), (r"chinatown", "唐人街 中國城"), (r"richmond", "列治文"), (r"metrotown", "鐵道鎮 麗晶廣場"), (r"\bburnaby", "本拿比"), (r"\bubc\b", "英屬哥倫比亞大學"), (r"yorkville", "約克維爾"), (r"kensington", "肯辛頓市場"), (r"distillery", "古釀酒廠區"), (r"harbou?rfront", "湖濱"), (r"markham", "萬錦"), (r"scarborough", "士嘉堡"), (r"queen (st|west)", "皇后街"), (r"union station", "聯合車站"), (r"niagara.on.the.lake", "濱湖尼加拉"), (r"clifton hill", "克利夫頓山"), (r"niagara", "尼加拉瀑布"), (r"lake louise", "露易絲湖"), (r"banff", "班夫"), (r"vancouver", "溫哥華"), (r"toronto", "多倫多")],
}.items()})
europe.LOCAL_AREAS["IT"] += [(re.compile(a, re.I), b) for a, b in [(r"san marco", "聖馬可"), (r"rialto", "里亞托橋"), (r"murano", "穆拉諾 玻璃島"), (r"burano", "布拉諾 彩色島"), (r"mestre", "梅斯特雷"), (r"cannaregio", "卡納雷吉歐"), (r"dorsoduro", "多爾索杜羅"), (r"vene(zia|ice)\b", "威尼斯"), (r"santa croce", "聖十字"), (r"oltrarno|santo spirito", "聖靈區"), (r"michelangelo", "米開朗基羅廣場"), (r"firenze|florence", "佛羅倫斯"), (r"navigli", "運河區"), (r"\bbrera\b", "布雷拉"), (r"\bduomo\b", "大教堂"), (r"montenapoleone", "蒙特拿破崙大街"), (r"porta (nuova|garibaldi)", "新門區"), (r"milano?\b", "米蘭"), (r"\bpisa\b", "比薩"), (r"cinque ?terre", "五漁村"), (r"monterosso", "蒙特羅索"), (r"vernazza", "維納扎"), (r"corniglia", "科爾尼利亞"), (r"manarola", "馬納羅拉"), (r"riomaggiore", "里奧馬焦雷"), (r"la spezia", "拉斯佩齊亞")]]


# 名字對得上還不夠：「Metro Roofing」「Müller Architekten」不是超市、藥妝店。賣東西的店，來源分類要是商店才收。
_SERVICE = re.compile(r"按摩|洗衣|租|寄放|換錢|密室|電影|球場|夜店|遊船|熱氣球|沙灘車|表演|教室|觀光|飛行傘 滑翔傘|跳傘|高空|快艇|滾球|滑車|泛舟|行程|一日遊|渡輪|賞鯨|直升機|旋轉舞|觀星|獨木舟|土耳其浴|SPA|劇|喜劇|脫口秀|賭場|體驗|樂園|音樂|保齡")
_NO_SERVICE = {"health_care", "community_and_government", "cultural_and_historic", "education", "geographic_entities"}
_TRADE = {"b2b_service", "shipping_or_delivery_service", "corporate_or_business_office"}
_COMPANY = re.compile(r"gmbh|\bag$|\binc\b|\bltd|\bcorp|\bllc|distribution|head ?office|\bhq\b|holding|genel m[üu]d|support centre|consult", re.I)


def store_ok(path, name, words):
    """path 是來源的分類，words 是店家規則給的字。"""
    top, second = [*path, "", ""][:2]
    if _SERVICE.search(" ".join(words)):
        return top not in _NO_SERVICE and second not in ("real_estate_service", "home_service", "legal_service")
    if not top or top == "shopping":
        return second != "vehicle_dealer"
    if words[0] == "藥局" or "藥妝" in words:
        return top == "health_care" and not {"dental_clinic", "veterinary_care"} & set(path) and re.search(r"pharm|apothe|eczane|drug", name, re.I) is not None or second in _TRADE and not re.search("leasing|distribution|corporate|dhl|warehouse", name, re.I)
    return second in _TRADE and not _COMPANY.search(name) or second in ("arts_and_crafts_space", "wellness_service")


def tidy(words, kind, name):
    """宮殿不是飯店（palace）、名字有 Studio 的店不是公寓、租車的 Thrifty 不是二手店。"""
    drop = set() if kind == "hotel" else {"飯店", "旅館", "住宿", "公寓式酒店", "民宿", "青旅", "青年旅館", "背包客棧"}
    if kind in ("gift", "mall", "food", "bakery", "cafe", "bar"):
        drop |= {"美術館", "藝廊", "動物園"}
    if re.match("thrifty", name, re.I):
        drop |= {"古著", "二手衣", "二手店"}
    return [w for w in words if w not in drop]


europe.STORE_OK.update({k: store_ok for k in COUNTRIES})
europe.TIDY.update({k: tidy for k in COUNTRIES})


def clean_phone(digits, country):
    """瑞士 44-221-22-33、德國 89-2901360、土耳其 212-522-17-50、紐西蘭 9-363-6000、加拿大跟美國一樣。"""
    code = europe.CALLING[country]
    local = digits[len(code):].lstrip("0")
    if country == "CA":
        return english.clean_phone(digits, "US")
    if country == "CH":
        return f"+41 {local[:2]}-{local[2:5]}-{local[5:7]}-{local[7:]}" if len(local) == 9 else ""
    if country == "TR":
        return f"+90 {local[:3]}-{local[3:6]}-{local[6:8]}-{local[8:]}" if len(local) == 10 else ""
    if country == "DE":
        cut = 2 if local[:2] in ("89", "30", "40", "69") else 3 if local[:3] in ("221", "331") or local[:1] == "1" else 4
        return f"+49 {local[:cut]}-{local[cut:]}" if 7 <= len(local) <= 12 else ""
    if not 8 <= len(local) <= 10:
        return ""
    cut = 2 if local.startswith("2") else 3 if local.startswith(("800", "508")) else 1
    return f"+64 {local[:cut]}-{local[cut:-4]}-{local[-4:]}"


europe.CLEAN_PHONE.update({k: clean_phone for k in COUNTRIES})

import shops_west_sights  # noqa: E402,F401  有名的景點、市場、商場
