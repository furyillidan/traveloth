"""台灣的店：搜尋用的中文關鍵字（第八欄），和原本整類沒收的店（租車、書店、電影院…）。gen_shops.py 用。

2026-12-25 拿約 200 個常搜的詞在台灣 16 個地方試搜後補的。跟國外的 shops_words.py 分開：台灣店名本來就是中文，
要補的是「別的叫法」（店名寫「韓食」，搜「韓式料理」找不到）和店名看不出來的種類（50嵐 → 手搖飲）。
改了規則 gen_shops.py 的 REVISION 要加 1；改完比新舊兩版，每個詞都不能變少。
"""
import collections
import re

MAX_STORES = 300   # 一格（0.05 度）每種最多幾家，可信度高的先留

# 來源的分類 → 關鍵字。來源常把麵店標成韓式、日式，店名明明是台灣小吃的不補（LOCAL_DISH）。
BY_PATH = {
    "korean_restaurant": "韓式料理 韓國料理 韓式餐廳", "thai_restaurant": "泰式料理 泰國料理 泰國菜", "vietnamese_restaurant": "越南料理 越式料理 越南菜",
    "indian_restaurant": "印度料理 印度菜 咖哩", "italian_restaurant": "義大利料理 義式料理 義式餐廳", "french_restaurant": "法式料理 法國料理 法國菜",
    "spanish_restaurant": "西班牙料理 西班牙菜", "mexican_restaurant": "墨西哥料理 墨西哥菜 塔可", "american_restaurant": "美式餐廳 美式料理", "german_restaurant": "德國料理 德國菜 德國豬腳",
    "middle_eastern_restaurant": "中東料理", "japanese_restaurant": "日式料理 日本料理", "sushi_restaurant": "日式料理 日本料理 生魚片", "vegetarian_restaurant": "素食 蔬食", "vegan_restaurant": "素食 蔬食 全素",
    "steakhouse": "牛排", "pizza_restaurant": "披薩", "burger_restaurant": "漢堡", "hot_pot_restaurant": "火鍋", "fondue_restaurant": "火鍋", "seafood_restaurant": "海鮮",
    "bubble_tea_shop": "手搖飲 飲料店 飲料 珍珠奶茶", "smoothie_juice_bar": "飲料店 果汁", "cocktail_bar": "調酒 雞尾酒 酒吧", "donut_shop": "甜甜圈", "ice_cream_shop": "", "shaved_ice_shop": "剉冰 刨冰 冰店",
    "dim_sum_restaurant": "港式飲茶 港式點心", "hong_kong_style_cafe": "港式料理 茶餐廳", "cantonese_restaurant": "粵菜 港式料理", "health_food_restaurant": "健康餐 健康餐盒", "cafeteria": "自助餐",
}
LOCAL_DISH = re.compile("牛肉麵|滷肉|魯肉|雞肉飯|小吃|豆漿|早餐|早點|便當|自助餐|羹|米粉|粥|鴨|鵝|臭豆腐|滷味|豆花|蔥|意麵|擔仔|鍋燒|陽春|乾麵|切仔|蚵|肉圓|水餃|餛飩|素食|冰店|咖啡|飲料|超商|便利|米糕|涼麵|麵線|鹹酥|鹽酥|雞排|八方雲集|養生會館|有限公司|股份")

# 店名（吃的）→ 關鍵字。後面的字店名裡已經有的不會重複寫。
FOOD = [
    # 各國料理的店名
    (r"韓(式|國|食|料|味|鍋|舍|館)|涓豆腐|豆腐煲|銅盤烤肉|姜滿堂|起家雞|北村|한|高麗園", "韓式料理 韓國料理"), (r"韓式?炸雞|起家雞|cheogajip|脆穀|bb\.?q chicken|bonchon|nene ?chicken|pelicana", "韓式炸雞 炸雞"),
    (r"(韓.{0,4}|銅盤|姜滿堂|新麻蒲|菜豚屋|啾哇嘿喲|八色).{0,4}(烤肉|燒肉)|^(姜滿堂|新麻蒲|菜豚屋|啾哇嘿喲|豬對有韓式)|korean.{0,6}bbq", "韓式烤肉 韓式料理 烤肉"), (r"部隊鍋|兩餐|2餐|年糕鍋|豆腐鍋|豆腐煲|涓豆腐|韓.{0,6}鍋", "部隊鍋 韓式料理 豆腐鍋"),
    (r"^(?!.*養生).*泰(式|國(?!蝦)|味|緬)|瓦城|饗泰多|非常泰|大心|thai\b", "泰式料理 泰國料理"), (r"越(南|式)|西貢|河粉|vietnam|\bpho\b", "越南料理 越式料理 河粉"), (r"印度(?!尼|支那|拉茶)|\bindian?\b|\bcurry\b", "印度料理 咖哩"), (r"印尼|indonesia", "印尼料理"),
    (r"義(式|大利)|義麵|\bpast[ae]s?\b|\bitalian?\b|osteria|trattoria|ristorante|cucina", "義大利料理 義大利麵 義式料理"), (r"義式餐|義大利麵|\bpasta\b|燉飯|risott|洋城|古拉爵|薄多義|貳樓|樂尼尼", "燉飯 義大利麵"),
    (r"法式(?!.{0,3}(吐司|麵包|甜點|烘焙|千層|燒餅))|法國(?!麵包)|\bfrench\b", "法式料理 法國料理"), (r"西班牙|\bspanish\b|paella|\btapas\b", "西班牙料理 西班牙燉飯 tapas"), (r"墨西哥(?!麵包)|\btacos?\b|塔可|mexican|burrito", "墨西哥料理 塔可 捲餅"),
    (r"沙威瑪|kebab|shawerma|阿拉伯|中東|土耳其", "沙威瑪 中東料理"), (r"日(式|本)?料理|日料|割烹|懷石|和食|壽司|鮨|\bsushi\b|丼", "日式料理 日本料理"), (r"鮨|壽司|\bsushi\b|刺身|生魚", "壽司 生魚片"), (r"無菜單|omakase|割烹|懷石|鮨|板前", "無菜單料理"), (r"丼|すき家|吉野家|sukiya|定食8", "丼飯 牛丼"),
    (r"美式|\bamerican\b|\bdiner\b|\btgi\b|friday", "美式餐廳 美式料理"),
    # 中菜
    (r"客家|客棧小炒|粄條|客家小", "客家菜 客家料理"), (r"台菜|臺菜|欣葉|青葉|海霸王|辦桌", "台菜 台灣料理 合菜"), (r"合菜|桌菜|私房菜|海鮮餐廳|活海鮮|海產|熱炒|快炒|小炒|現炒", "合菜"), (r"熱炒|快炒|小炒|現炒|生猛|海產|100元|百元", "熱炒 快炒 宵夜"),
    (r"川菜|四川|重慶(?!店|路|門市|北|南)|成都(?!店|路|門市)|川味|川食|開飯川|\bkiki\b|麻辣(火)?鍋", "川菜"), (r"麻辣.{0,3}(鍋|火鍋)|馬辣|詹記|鼎王|太和殿|老四川|滿堂紅|海底撈|辣鍋|麻神|嗑肉石鍋", "麻辣鍋 麻辣火鍋 火鍋"),
    (r"粵菜|廣東|港式|香港|燒臘|港點|飲茶|茶餐廳|冰室|點點心|添好運|京星|點水樓|翠園|漢來海港", "港式料理 粵菜"), (r"港式|港點|飲茶|點點心|添好運|京星|港飲|點心專", "港式飲茶 港點"), (r"小[籠笼]|湯包|鼎泰豐|點水樓|杭州.{0,2}湯包", "小籠包 湯包"), (r"涮涮|鍋物|石二鍋|聚北海道|錢都|築間|石頭火鍋|小火鍋|湯鍋|海底撈|一鍋|shabu", "火鍋 涮涮鍋"),
    # 台灣小吃：同一種的別的叫法
    (r"雞肉飯", "火雞肉飯"), (r"火雞", "雞肉飯"), (r"魯肉|滷肉|肉燥飯|焢肉|爌肉|控肉", "滷肉飯 魯肉飯 控肉飯"), (r"蚵仔?煎|蚵仔(?!麵)|蠔煎", "蚵仔煎"), (r"大腸麵線|蚵仔麵線|麵線", "蚵仔麵線 大腸麵線"), (r"鹹酥雞|鹽酥雞|鹹水雞|鹽水雞", "鹹酥雞 鹽酥雞 宵夜"), (r"雞排", "雞排 炸雞"),
    (r"車輪餅|紅豆餅|管仔粿|甘仔粿", "車輪餅 紅豆餅"), (r"潤餅|春捲|春卷", "潤餅 春捲"), (r"刈包|割包|虎咬豬", "刈包 割包"), (r"剉冰|刨冰|雪花冰|冰店|冰果|冰城|冰品|八寶冰|製冰|芒果冰|雪冰|冰舖|冰鋪", "剉冰 刨冰 冰店"), (r"冰淇淋|霜淇淋|gelato|雪糕|ice ?cream|冰棒|枝仔冰", "冰淇淋 義式冰淇淋"),
    (r"肉[粽棕]|粽子", "肉粽 粽子"), (r"魚湯|鮮魚|虱目魚", "魚湯"), (r"擔仔|担仔|度小月", "擔仔麵"), (r"土雞(城|園|餐廳|莊|館|山莊)|甕[仔缸窯]+雞|甕窯|放山雞", "土雞城 甕仔雞 合菜"), (r"薑母鴨|羊肉爐|麻油雞|燒酒雞", "進補"), (r"豆漿|燒餅|飯糰|蛋餅", "早餐 中式早餐"),
    (r"美而美|麥味登|拉亞|弘爺|呷尚寶|美芝城|q ?burger|晨間廚房|早安山丘|早午餐|brunch|巨林美而美|瑞麟|真芳|早餐|早點|蛋餅|永和豆漿", "早餐"), (r"brunch|麥味登|拉亞|晨間廚房|q ?burger|樂子|貳樓|早午餐", "早午餐"), (r"便當|餐盒|餐盤|排骨飯|池上飯包|悟饕", "便當"),
    (r"健康|餐盒|舒肥|水煮|低卡|低脂|沙拉|輕食|健身|\bpoke\b|波奇|夏威夷拌飯|subway|\bsalad", "健康餐 沙拉"), (r"蔬食|素食|vegan|純素|全素|素料|齋", "素食 蔬食"), (r"吃到飽|自助百匯|\bbuffet\b|饗食(?!麵)|饗饗|漢來海港|欣葉日本|島語|旭集|果然匯|典華百匯|百匯", "吃到飽 自助餐 buffet"),
    # 甜點、飲料
    (r"^(?!.*[蔥餅派捲麵]).*千層|塔吉特千層|lady m( |$)|深藍咖啡|時飴", "千層蛋糕 甜點"), (r"可麗露|canel[ée]", "可麗露 甜點"), (r"甜甜圈|多拿滋|donut|doughnut|krispy", "甜甜圈"), (r"鬆餅|waffle|pancake|舒芙蕾|米朗琪|杏桃", "鬆餅 舒芙蕾 甜點"), (r"貝果|bagel", "貝果"), (r"patisserie|p[âa]tisserie|法式甜點|蛋糕|塔$|dessert|cake", "甜點 蛋糕"), (r"芋圓|湯圓|豆花|仙草|燒仙草|鮮芋仙|愛玉|甜湯|紅豆湯|甜品", "甜點 甜湯"), (r"鮮芋仙|芋圓", "芋圓 仙草 豆花"),
    (r"50嵐|五十嵐|清心福全|coco都可|^coco( |$)|迷客夏|milksha|可不可|麻古|得正|五桐號|龜記|鶴茶樓|大苑子|茶湯會|一沐日|珍煮丹|老虎堂|春水堂|翰林茶|萬波|烏弄|再睡5|再睡五|八曜和茶|先喝道|茶の魔手|茶的魔手|日出茶太|chatime|康青龍|水巷茶弄|約翰紅茶|清原芋圓|鮮茶道|天仁茗茶|吃茶三千|幸福堂|comebuy|功夫茶|圓石|紅茶巴士|手搖|茶飲|冷飲|鮮奶茶|珍奶|珍珠", "手搖飲 飲料店 飲料 珍珠奶茶"),
    (r"果汁|水果|鮮果|青草茶|木瓜牛奶|冬瓜茶|甘蔗汁|飲料|飲品", "飲料店 飲料"), (r"茶館|茶屋|茶藝|(?<!麻古)茶坊|茶空間|喫茶(?!小舖)", "茶館 喝茶"), (r"不限時|不限時間|\bK書|自習", "不限時咖啡 咖啡廳"), (r"咖啡|coffee|caf[eé]|星巴克|starbucks|louisa|路易莎|cama\b|珈琲", "咖啡 咖啡廳 咖啡店"),
    # 喝酒、氣氛
    (r"餐酒|gastropub|\bbistro\b|酒食", "餐酒館"), (r"調酒|cocktail|speakeasy|mixolog", "調酒 雞尾酒 酒吧"), (r"啤酒|精釀|craft beer|\bbeer\b|brew(ery|ing)|taproom|啜飲室|臺虎|臺灣虎|金色三麥", "精釀啤酒 啤酒"), (r"高空|roof ?top|頂樓|空中|\bsky (bar|lounge)", "屋頂酒吧 高空酒吧 夜景"),
    (r"景觀|夜景|觀景|觀海|望海|海景|看海|\bview\b", "景觀餐廳 夜景 看夜景"), (r"親子|家庭(餐|友善)|大樹先生|騎士堡|小人國|遊戲室", "親子餐廳 親子友善"), (r"寵物|毛小孩|狗狗|柴犬|\bpets?\b", "寵物友善 寵物餐廳"), (r"貓咖|貓咪|貓屋|(?<!麝香)貓.{0,4}(咖啡|caf)|cat caf", "貓咪咖啡 貓咖 寵物餐廳"), (r"深夜|宵夜|消夜|永和豆漿", "宵夜"),
]
BAR_WORDS = "酒吧 調酒"

# 吃的以外：（種類們, 店名, 關鍵字）
PLACES = [
    ("sight", r"^(?!.*(別墅|沙灘車)).*(沙灘|海灘|海水浴場)|\bbeach\b", "海灘 沙灘 海邊"), ("sight", r"海岸|海邊|濱海", "海邊"), ("sight", r"步道|古道|林道|登山(步道|口|健行)|\btrail\b|[山岳峰]$", "步道 健行 登山"), ("sight", r"瀑布|waterfall", "瀑布"),
    ("sight", r"觀景|展望[台臺]|瞭望|觀海|觀夕|觀日|眺望|\bview ?point\b", "觀景台 展望台"), ("sight", r"觀夕|夕照|夕陽|落日|關渡碼頭|漁人碼頭|高美濕地|旗津(海岸|沙灘|海水|漁港|燈塔|風車)|西子灣|青埔落日", "看夕陽 夕陽"), ("sight", r"漁港|漁人碼頭|觀光魚市|魚市", "漁港 海鮮"), ("sight", r"溫泉|冷泉", "泡湯 溫泉"),
    ("hotel", r"溫泉|湯泉|湯屋|泉旅|風呂", "泡湯 溫泉 湯屋 溫泉飯店"), ("hotel", r"民宿|homestay|b&b", "民宿"), ("hotel", r"青旅|背包|hostel|膠囊|capsule|backpack", "青年旅館 青旅 背包客棧"), ("hotel", r"汽車旅館|\bmotel\b|摩鐵", "汽車旅館"),
    ("hotel", r"露營|營地|營區|\bcamp(ing|site|ground)?\b|glamping|星空帳|帳篷|狩獵帳", "露營 露營區 營地"), ("hotel", r"豪華露營|免裝備|免搭帳|懶人露營|glamping|星空帳|狩獵帳|奢華露營", "豪華露營 免裝備露營"), ("hotel", r"飯店|酒店|\bhotel\b|旅館|旅店|文旅|商旅|行旅|旅社", "飯店 旅館 住宿"),
    ("sight", r"動物園|\bzoo\b|野生動物|頑皮世界", "動物園 親子"), ("sight", r"水族館|海生館|海洋館|海洋公園|xpark", "水族館 親子"), ("sight", r"農場|牧場|農園|果園|莊園", "農場 休閒農場 親子"), ("sight", r"牧場|羊|飛牛", "牧場"), ("sight", r"草莓", "採草莓"), ("sight", r"^(?!.*(娃娃|貓)).*(遊樂園|主題樂園|主題遊樂|遊樂世界$|兒童新樂園|六福村|劍湖山|麗寶樂園|義大世界|九族文化|小人國|尚順)", "遊樂園 樂園 親子"),
    ("sight", r"科學|科工館|科教館|天文|科博館|自然博物館|科學工藝", "科學館 博物館 親子"), ("sight", r"博物[館院]|美術館|文物館|故事館|展示館|藝廊|藝術館|紀念館|gallery|museum", "展覽 看展"), ("sight", r"文創|文化創意|藝文特區|駁二|藝術村|鐵花村|花生騷", "文創園區"), ("sight", r"共融|特色公園|遊戲場|溜滑梯|兒童公園|兒童樂園|親子公園", "特色公園 遊戲場 親子公園"),
    ("sight", r"古蹟|故居|古厝|砲[台臺]|城門|遺址|古城|官邸|公會堂|洋樓|舊城|宅邸", "古蹟"), ("sight", r"自行車道|單車道|鐵馬道|腳踏車道|后豐|東豐|綠廊", "自行車道 騎腳踏車"), ("sight", r"國家森林|森林遊樂|林場|森林遊憩", "森林遊樂區 森林"), ("sight", r"吊橋|天空步道|天梯", "吊橋"), ("sight", r"[湖潭]$|水庫|埤$", "湖"), ("sight", r"老街", "老街 小吃"),
    ("sight", r"^(象山(步道|公園)?|虎山峰|碧山巖|貓空|鳶山|大崙頭山|九份老街|忘憂谷|望高寮.*|都會公園|高雄都會公園|八卦山.*|寒溪呢.*|壽山情人觀景[台臺]|情人觀景[台臺]|虎頭山(公園|環保公園)?|十八尖山|青草湖|鯉魚山(公園)?|琵琶湖|星光隧道)$", "夜景 看夜景"),
    ("sight", r"櫻花|賞櫻|武陵農場|九族文化村|阿里山|天元宮|陽明公園|東方寺|淡水天元|芬園花卉", "櫻花 賞櫻 賞花"), ("sight", r"花海|植物園|花卉|向日葵|薰衣草|金針|繡球|海芋|油桐|桐花|梅園|荷花|蓮花", "賞花"), ("sight", r"落羽松", "落羽松"), ("sight", r"螢火蟲|賞螢", "螢火蟲 賞螢"), ("sight", r"藍晒圖|彩繪|壁畫|彩虹眷村|秘境|祕境", "拍照 打卡景點"),
    ("temple", r"天后宮|媽祖|鎮瀾宮|朝天宮|奉天宮|慈后宮|媽宮|慈生宮", "媽祖廟 寺廟 拜拜"), ("temple", r"[宮廟寺祠殿堂壇庵岩府]$", "寺廟 廟"), ("temple", r"月老|霞海城隍|月下老人", "月老 求姻緣"), ("temple", r"教堂|教會|church|cathedral", "教堂"),
    ("market", r"夜市|night market", "夜市 小吃 宵夜"), ("market", r"市場|早市|黃昏", "市場 傳統市場 菜市場"), ("market", r"市集|跳蚤", "市集"),
    ("mall", r".", "百貨 百貨公司 購物中心 商場 逛街"), ("mall", r"outlet|華泰|麗寶|義大", "outlet 暢貨中心"),
    ("gift", r"鳳梨酥|微熱山丘|佳德(糕餅|鳳梨|$)|小潘|日出(-|$|土鳳|大地|旅人|鳳梨)|俊美|維格|舊振南|一福堂|手信坊|李鵠|sunny ?hills", "鳳梨酥 伴手禮 名產"), ("gift", r"^(?!.*(原料|器具|鬆餅)).*(餅店|餅舖|餅鋪|糕餅|餅行)", "伴手禮 名產 糕餅"), ("gift", r"太陽餅", "太陽餅 伴手禮 名產"), ("gift", r"牛軋糖|糖村", "牛軋糖 伴手禮"), ("gift", r"名產|特產|土產|伴手|伴禮|牛舌餅|方塊酥|烏魚子|肉乾|肉鬆|花生糖|麻花捲|蜜餞|農會|紀念品", "伴手禮 名產 特產"), ("gift", r"茶行|茶莊|茶葉|茶業", "茶葉 伴手禮"), ("gift|sight", r"觀光工廠|夢工場|博物館.*觀光", "觀光工廠 親子 伴手禮"),
]

# 原本整類沒收的店：（來源分類（None＝不看）, 店名要有的字, 不能有的字, 可信度, 關鍵字）。第一個符合的算；第一個關鍵字是種類，用來算每格的上限。
_COMPANY = r"股份|協會|工會|公會|總公司|倉庫|物流|批發商|維修|修理|補習|教室|招募|徵才|工程|當[舖鋪]|貸款|借款|停業|歇業|停車"
STORES = [
    ({"motorcycle_rental_service", "car_rental_service"}, r"(機車|重機|重車|電動車|摩托車|檔車).{0,10}租|租.{0,4}(機車|重機|電動車)|(scooter|motorcycle|motorbike).{0,3}rent|灰熊", r"買賣|貸|托運", 0.7, "租機車 機車出租 租車"),
    ({"car_rental_service"}, r"租車|出租|租賃|\b(hertz|avis|alamo|national|budget|irent)\b|carplus|zipcar", r"超跑|禮車|貨車|遊覽車|交通有限|長租|\d{8}|仲介", 0.75, "租車 汽車出租"),
    ({"bike_rental", "bicycle_shop", "sporting_goods_store", "rental_service"}, r"(單車|自行車|腳踏車|電輔車|鐵馬|bike).{0,8}(租|出租|驛站|rental)|租.{0,4}(單車|自行車|腳踏車|電輔車)", r"youbike|t-bike|moovo|停車場站", 0.65, "租腳踏車 腳踏車出租 單車出租"),
    (None, r"自助洗衣|自助式?洗衣|洗脫烘|自助洗|coin ?(op )?laundry|laundromat|speed queen", r"加盟|寵物|洗車|洗狗", 0.7, "自助洗衣 洗衣店"),
    ({"laundromat"}, r"洗衣|laundry|wash|洗", r"洗車|地毯|沙發|精緻手洗|乾洗", 0.8, "自助洗衣 洗衣店"),
    ({"storage_facility", "luggage_storage", "self_storage_facility", "travel_service", "professional_service"}, r"行李.{0,6}(寄|存|托|保管)|寄放行李|寄物|luggage|baggage", r"維修|專賣", 0.65, "寄放行李 行李寄放 寄物"),
    ({"movie_theater"}, r"影城|戲院|影院|電影館|cinema|showtime|imax|威秀|秀泰|國賓|u2", r"簽唱|簽名|有限|粉絲|廳$", 0.75, "電影院 看電影 影城"),
    ({"karaoke_venue", "dance_club", "bar", "arts_and_entertainment"}, r"錢櫃|好樂迪|星聚點|享溫馨|超級巨星|凱悅ktv|銀櫃|歡唱|自助式?ktv|party ?world|holiday ktv", r"會館|酒店|時尚|小姐|制服|便服", 0.7, "KTV 唱歌"),
    ({"dance_club"}, r"夜店|night ?club|\bomni\b|ai-x|\bclub (m2|cu)|\bikon\b|klash|\bfinale?\b|wave|triangle|x-?cube|disco", r"酒店|會館|ktv|卡拉|歌坊|歌友|舞廳|仕女|男模|國標|俱樂部", 0.75, "夜店 夜總會 酒吧"),
    ({"bookstore", "comic_books_store", "second_hand_store", "used_bookstore"}, r"書店|書局|書屋|書房|書坊|誠品|金石堂|茉莉|蔦屋|書齋|書苑|書城|圖書|書室|\bbooks?|三民|讀書|漫畫|閱讀", r"參考書|總經銷|出版|教科|租|公益|補教|佛|考試", 0.65, "書店 書局"),
    (None, r"文具|手帳|書寫|鋼筆|紙膠帶|101 ?stationery|九乘九|墊腳石|久大|金玉堂", r"批發|辦公|有限|事務|典當", 0.75, "文具 文具店"),
    ({"music_and_dvd_store", "vinyl_record_store", "record_label", "second_hand_clothing_store"}, r"唱片|黑膠|\brecords?\b|vinyl", r"滾石|音樂股份|教室|樂器|舊址", 0.65, "唱片行 黑膠唱片"),
    ({"fashion_and_apparel_store", "clothing_store", "second_hand_clothing_store", "vintage_store", "thrift_store", "second_hand_store", "womens_clothing_store", "mens_clothing_store", "fashion_boutique"}, r"古著|vintage|二手衣|二手服飾|復古|\bretro\b|2nd ?street", r"家具|相機|車", 0.65, "古著 二手衣"),
    (None, r"選物|select ?shop|select ?store|生活雜貨|雜貨舖|設計商店", r"餐|咖啡|代購|批發|拍賣|露營|寵物|娃娃機|夾|販賣|手機|婚戒|美甲|嬰", 0.75, "選物店 雜貨"),
    ({"outdoor_store", "sporting_goods_store", "camping_store", "shopping"}, r"戶外|登山|百岳|露營|歐都納|atunas|山林|mountain|outdoor|jack wolfskin|the north face|columbia|mammut|arc.?teryx|patagonia|迪卡儂|decathlon|camp|台北山水|山水戶外", r"露營車|廚具|家具|旅行社|出租|婚", 0.65, "戶外用品 登山用品 露營用品"),
    ({"sporting_goods_store", "shoe_store", "fashion_and_apparel_store", "clothing_store"}, r"體育|運動|迪卡儂|\b(nike|adidas|puma|asics|new balance|under armour|mizuno|skechers|decathlon)\b|美津濃|亞瑟士|摩曼頓|momentum|球具", r"健康科技|專櫃|課|館$|中心|傷害|專家", 0.7, "運動用品 體育用品 球鞋"),
    (None, r"燦坤|全國電子|順發3c|順發|法雅客|studio ?a\b|德誼|三創|光華商場|光華數位|apple (信義|store|101|台北)|良興|原價屋|大同3c|小米(之家|台灣|專賣)|sony store|\b3c\b", r"維修|加盟|回收|服務站|快修|包膜|餐|機車|動漫", 0.7, "3C 電器 手機"),
    ({"camera_and_photography_store", "photography_store_and_services", "electronics_store"}, r"相機|攝影器材|底片|\bcamera|leica|canon|nikon|數位影像|沖印", r"維修|婚紗|工作室|攝影棚|監視", 0.7, "相機 攝影器材 底片"),
    ({"toy_store", "hobby_shop", "comic_books_store", "anime_store", "gift_shop"}, r"玩具|toys?\b|模型|公仔|扭蛋|\blego\b|樂高|卡牌|積木|盒玩|泡泡瑪特|pop ?mart|animate|安利美特|動漫|toranoana|虎之穴", r"情趣|成人|批發商", 0.65, "玩具 玩具店 公仔"),
    (None, r"桌遊|board ?game", r"出版|教", 0.65, "桌遊 桌遊店"), (None, r"密室|逃脫|escape ?(room|game)|真人實境|實境遊戲|\bangelost\b", r"企劃有限|防災|消防", 0.6, "密室逃脫"), (None, r"保齡球|\bbowling\b", r"有限|用品|協會|專賣|工作室|研究室|精品|服務處", 0.6, "保齡球 保齡球館"), (None, r"撞球|billiard", r"器材|用品|協會|公司", 0.65, "撞球 撞球館"),
    ({"arcade", "arcade_and_gaming", "playground", "indoor_playcenter", "amusement_attraction", "arts_and_entertainment", "sports_and_recreation", "sport_or_fitness_facility", "social_or_community_service", "event_or_party_service"}, r"親子館|親子(樂園|遊戲|探索|運動)|室內(遊樂|樂園)|大魯閣|騎士堡|貝兒絲|yukids|kid.?s ?(land|club|park)|遊戲愛樂園|球池|悠遊堂|湯姆熊|ume|彈跳|跳床|trampoline|mini ?boss|baby ?boss|e7 ?play", r"夾|娃娃機|麻將|補|棋牌|棒壘|直排輪|體操|打擊|戶外", 0.65, "親子館 室內遊樂場 親子樂園"),
    ({"swimming_pool", "sports_and_recreation", "sport_or_fitness_facility", "gym", "water_park"}, r"游泳池|泳池|水上樂園|水樂園|戲水|水都|(市|區|國民|兒童)運動中心$|國民運動中心", r"用品|學校|國小|國中|高中|教練|工程|籃球|停車|清潔", 0.7, "游泳池 游泳 運動中心"),
    ({"gym", "sport_or_fitness_facility"}, r"world gym|世界健身|健身工廠|成吉思汗|健身中心|健身俱樂部|anytime fitness|fitness factory", r"教練|用品|器材|顧問", 0.7, "健身房 健身中心"),
    ({"stadium_arena", "sports_and_recreation", "baseball_stadium", "football_stadium"}, r"棒球場$|巨蛋$|體育館$|體育場$|足球場$|小巨蛋|大巨蛋|洲際棒球場|田徑場$|\b(dome|arena|stadium)$", r"國小|國中|高中|大學|校區|打擊|社區|停車|公園|室內足球|學院", 0.75, "體育館 球場 看球賽"),
    ({"baseball_stadium", "sports_and_recreation", "stadium_arena", "sport_or_fitness_facility"}, r"棒球打擊|打擊練習", r"協會|隊", 0.65, "打擊場 棒球打擊場"),
    ({"comedy_club", "arts_and_entertainment", "theatre_venue", "performing_arts_venue", "music_venue"}, r"卡米地|comedy|喜劇|live ?house|legacy|河岸留言|the wall|女巫店|音樂展演|歌劇院|戲劇院|音樂廳|表演藝術|大劇院|藝文特區|展演", r"股份|傳播|排練|國小|大學|製作", 0.65, "表演 live house 看表演"),
    (None, r"(?<!髮)按摩|養生館|養生會館|足體|腳底|泰式按摩|足療|推拿|足湯|massage|薰衣草森林spa|\bspa\b", r"外出|到府|男(士|按|師|仕|子)|油壓|私密|情趣|寵物|車|美睫|美甲|除毛|紋|孕|產後|月子|美容|美妍|美體|醫|診所|學苑|課|機|椅|餐|國術|中心電話|整復|髮|gay|\bmen|♂|💋|💞|❤|外送|外約|茶(?!樹)|魚|商務|制服|24h|理容|舒壓|\bcar\b|coating", 0.8, "按摩 腳底按摩 SPA"),
    (None, r"洗頭|洗髮|頭療|頭皮 ?spa", r"用品|材料|沙拉|批發|植髮|診所|醫|學", 0.75, "洗頭 頭皮護理 洗髮"), (None, r"美甲|\bnails?\b|指甲", r"教學|材料|用品|批發|課|美容乙|除毛|私密", 0.8, "美甲 指甲彩繪"),
    (None, r"潛水|浮潛|\bdiv(e|er|ers|ing)\b|scuba|自由潛", r"\bbar\b|協會|器材批|工程|餐|俱樂部會館|水肺工", 0.6, "潛水 浮潛"), (None, r"衝浪|\bsurf\b(?!ace)", r"協會|餐|網|咖啡|修", 0.6, "衝浪 衝浪課"),
    (None, r"獨木舟|立槳|立式划槳|\bsup\b|canoe|kayak|水上活動|水上運動|風帆|香蕉船|拖曳傘", r"協會|委員|soup|餐|spa|公司$|民宿", 0.6, "獨木舟 SUP 立槳 水上活動"), (None, r"賞鯨|鯨豚|多羅滿|whale", r"協會|保育", 0.55, "賞鯨 遊船"),
    ({"boat_tour", "tour_operator", "travel_service", "travel_and_transportation", "marina", "pier", "ferry_service", "ferry_boat_company", "attraction_and_activity", "tourist_attraction"}, r"遊艇|遊船|遊河|遊港|運河|藍色公路|愛之船|貢多拉|半潛艇|渡輪|渡船|觀光船|交通船|太陽能船|水上巴士", r"買賣|製造|旅行社|保養|駕照|服務|公司|文化館|遊艇碼頭|遊艇港|站$", 0.55, "遊船 搭船"),
    (None, r"溯溪|泛舟|飛行傘|高空彈跳|泛舟|沙灘車|攀岩|卡丁車|漆彈|射箭|滑草|叢林飛索|rafting|paraglid", r"協會|用品|有限|課|國小|國中|大學", 0.6, "戶外活動 體驗"), (None, r"手作|diy|陶藝|陶瓷體驗|金工|銀飾體驗|玻璃體驗|烘焙體驗", r"材料|五金|車|moto|工具|甜點|傢|裝潢|補習|國小|餐|蛋糕|便當|麵|有限|社團|餅|香皂批", 0.8, "手作 DIY 體驗課"),
    ({"shopping", "health_care", "lifestyle_services", "health_and_medical"}, r"屈臣氏|watsons|康是美|cosmed|寶雅|poya|日藥本|札幌藥妝|sapporo drug|松本清|matsumoto|佑全|tomod|美華泰|藥[妝粧]", r"物流|倉|有限|洗腎", 0.65, "藥妝 藥妝店 美妝"),
    ({"shopping"}, r"全聯|家樂福|大潤發|好市多|costco|carrefour|愛買|美廉社|頂好|wellcome|city'?super|mia ?c'?bon|喜互惠|楓康超市|lopia|唐吉訶德|don don donki|超市$|量販|聖德科斯|裕毛屋", r"物流|停車|專櫃|當|水產|海鮮|烏龜|五金|鞋|喬山|花境|俗賣|佛|倉|\bsim", 0.65, "超市 量販店"),
    ({"shopping"}, r"^(uniqlo|優衣庫|gu( |$)|無印良品|muji|zara|h&m|net( |$)|lativ|大創|daiso|宜得利|nitori|ikea|宜家|特力屋|hola|小北百貨|金興發|光南大批發|寶家)", r"有限|物流", 0.65, "逛街 生活用品 衣服"),
    (None, r"(?<![中雙永])和服(?!務)|韓服(?!飾)|漢服|旗袍(租|體驗)|古裝", r"訂製|教|協會|婚|服務", 0.65, "和服體驗 換裝 拍照"),
    (None, r"人生四格|自助拍貼|拍貼機|photomatic|life4cuts|photoism|自拍館", r"加盟|出租", 0.65, "拍貼 人生四格"),
    ({"pharmacy"}, r"藥局|藥房|pharmacy", r"中藥|獸|動物|寵物|批發|醫院|診所|衛生所|門診|器材|資訊|管理|有限", 0.75, "藥局 買藥 藥妝"),
    ({"theatre_venue", "performing_arts_venue", "music_venue", "arts_and_entertainment", "cultural_center", "opera_house"}, r"劇[場院]|戲[院臺台]$|theat(er|re)\b|playhouse", r"影城|影音|家庭劇院|投影|音響|電影|舞蹈|舞團|劇團|讚美|股份|傳播|排練|國小|國中|高中|製作|密室|教", 0.7, "劇院 劇場 看戲 表演"),
    ({"theatre_venue", "performing_arts_venue", "music_venue", "arts_and_entertainment", "cultural_center", "government_office", "community_and_government"}, r"音樂廳|演藝廳|演藝中心|(流行|海洋)音樂中心|concert hall", r"床|會館|圖書|國小|國中|高中|小學|股份|傳播|教|前$|停車", 0.7, "音樂廳 演藝廳 音樂會 表演"),
    ({"ice_skating_rink", "roller_skating_rink", "skating_rink", "sports_and_recreation", "sport_or_fitness_facility"}, r"溜冰場|滑冰|冰宮|冰上樂園|直排輪場|\bice (arena|rink|skat)|skating rink", r"教學|專賣|用品|協會|社區|國小|國中|高中|大學|隊$|委員", 0.7, "溜冰場 溜冰 滑冰"),
    ({"ferry_boat_company", "ferry_service", "ferry_terminal", "boat_tour", "pier", "marina", "historic_site", "river", "travel_and_transportation", "transportation"}, r"輪渡站|渡輪站|渡船(碼)?頭$|渡船頭河岸|交通船|客運碼頭", r"租車|萊爾富|便利|機車|股份|店$", 0.6, "渡輪 坐船 搭船 碼頭"),
    ({"museum", "attraction_and_activity", "tourist_attraction", "arts_and_entertainment", "tour_operator", "shopping", "factory_tour", "cultural_center"}, r"觀光工廠|(梅子|機器人)夢工廠", r"有限|股份|醫美|床墊|婚紗|婚禮|車|髮|攝影|影像|音樂", 0.65, "觀光工廠 親子 DIY"),
]
SKIP_PATHS = {"food_and_drink", "lodging", "education", "real_estate_service", "animal_or_pet_service", "manufacturer"}


def _compile(rows, at):
    return [tuple(re.compile(v, re.I) if i in at else v for i, v in enumerate(row)) for row in rows]


FOOD, PLACES, STORES = _compile(FOOD, {0}), _compile(PLACES, {1}), _compile(STORES, {1, 2})
COMPANY = re.compile(_COMPANY)


def store(name, path, confidence):
    """原本不收的店的關鍵字（第一個是種類）；不是就空的。"""
    if not path or SKIP_PATHS & set(path) or len(name) > 40 or COMPANY.search(name):
        return []
    for paths, good, bad, least, words in STORES:
        if (paths is None or paths & set(path)) and confidence >= least and good.search(name) and not bad.search(name):
            return words.split(" ")
    return []


def keywords(name, path, kind):
    """這家店用哪些別的詞也該搜得到。店名裡已經有的不寫。"""
    words = []
    if kind in ("food", "cafe", "bakery", "bar"):
        for pattern, more in FOOD:
            if pattern.search(name):
                words += more.split()
        for step in reversed(path):
            if step in BY_PATH and not LOCAL_DISH.search(name):
                words += BY_PATH[step].split()
        if kind == "bar":
            words += BAR_WORDS.split()
    else:
        for kinds, pattern, more in PLACES:
            if kind in kinds.split("|") and pattern.search(name):
                words += more.split()
    return trim(name, words)


def trim(name, words):
    """已經搜得到的不寫（搜尋是比對一段字，有「沙灘 海邊」就不用再寫「沙灘」）。"""
    name, words = name.lower(), list(dict.fromkeys(words))
    return [w for w in words if w.lower() not in name and not any(w != o and w.lower() in o.lower() for o in words)]


def limit(found, cell_of):
    """found 是 [(店, 種類詞或 None)]，可信度高的在前；一格每種最多 MAX_STORES 家。"""
    each, result = collections.Counter(), []
    for shop, group in found:
        if group:
            each[cell_of(shop), group] += 1
            if each[cell_of(shop), group] > MAX_STORES:
                continue
        result.append(shop)
    return result


if __name__ == "__main__":
    assert "韓式料理" in keywords("娘子韓食", ["food_and_drink", "restaurant", "korean_restaurant"], "food")
    assert not keywords("金品牛肉麵", ["food_and_drink", "korean_restaurant"], "food")
    assert store("澎湖中興租車行", ["travel_and_transportation", "car_rental_service"], 0.9)[0] == "租車"
    assert not store("男按摩師 外出按摩", ["lifestyle_services", "spa"], 0.95)
