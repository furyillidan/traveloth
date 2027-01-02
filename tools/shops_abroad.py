"""國外的店家（gen_shops.py 用；日本、韓國的表在這裡，亞洲其他國家在 shops_asia.py、歐洲在 shops_europe.py）：分類、中文關鍵字、地址和電話。

台灣的使用者會打「拉麵」「燒肉」「部隊鍋」「藥妝」，店名寫的是「ラーメン」「焼肉」「부대찌개」「マツモトキヨシ」，
所以每一筆多一欄關鍵字（第八欄），App 搜尋時一起比對、不顯示。搜不到的詞在下面的表加一行就好，App 不用改。
韓文店名看不懂，後面用括號補上賣什麼：「김이박 부대찌개（部隊鍋）」；原文留著，導航、問路要用。
"""
import collections
import math
import re

import shops_asia as asia
import shops_brands as brands
import shops_europe as europe
import shops_cities as cities
import shops_dishes as dishes
import shops_needs as needs
import shops_prayer as prayer
import shops_fun as fun
import shops_near as near
import shops_far as far
import shops_trips as trips
import shops_names as called
import shops_seasons as seasons
import shops_english  # noqa: F401  把澳洲、美國併進 europe 的表
import shops_west  # noqa: F401  瑞士、德國、土耳其、紐西蘭、加拿大，和義大利多加的城市
import shops_more  # noqa: F401  葡萄牙、希臘、匈牙利、比利時、克羅埃西亞、斯洛維尼亞、波蘭、北歐、冰島、阿聯
import shops_words as more

MIN_CONFIDENCE = 0.7
# 店很少的地方，來源給的可信度普遍偏低（帛琉的 Jasmine Thai 是 0.51），門檻放寬這麼多。
LENIENT = {"PW": 0.2, "KH": 0.1, "LA": 0.1, "MV": 0.1}
# 一格（約 5 公里見方）最多幾家：新宿、澀谷那格有兩萬多家，全放手機要下載很久。先留可靠的、看得出賣什麼的，酒吧排後面。
# 飯店、景點原本留 1,500，伊斯坦堡、羅馬市中心有七百多家（多半是飯店）被砍掉，改 3,000。
# 吃的原本 9,000，曼谷、倫敦、紐約市中心會砍到真的店，2026-12-29 改 12,000（最大一格壓縮後約 0.55 MB）。
# 2027-01-01 再改 18,000（約 0.75 MB）：東京、大阪市中心三格還有 2.9 萬家沒放進去。
MAX_FOOD, MAX_OTHER = 18000, 3000
MAX_STORES = 300   # 優衣庫、按摩這種（shops_words.py 的 STORES），一格每種最多幾家；原本 80，曼谷的按摩、巴黎和紐約的藥局超市會切掉（2027-01-02 改）

# 店名的一部分（正規表示式） → 中文關鍵字。第一個關鍵字也拿來當韓文店名的括號說明。None 前面是吃的用，後面是其他地方用。
WORDS = {
    "JP": [
        ("ラーメン|らーめん|らぁめん|ら〜めん|拉麺|中華そば|支那そば|麺屋|つけ麺|つけめん|二郎|一蘭|一風堂|天下一品|家系", "拉麵"), ("つけ麺|つけめん", "沾麵"), ("担々麺|担担麺|坦々麺", "擔擔麵"),
        ("うどん|饂飩", "烏龍麵"), ("そば|蕎麦|ソバ", "蕎麥麵"), ("寿司|鮨|すし|スシ|寿し|鮓", "壽司"), ("刺身|海鮮|魚|鮮魚|磯|漁", "海鮮"), ("海鮮丼", "海鮮丼 生魚片"),
        ("焼肉|焼き肉|やきにく|ホルモン|カルビ|叙々苑|牛角", "燒肉 烤肉"), ("焼鳥|焼き鳥|やきとり|ヤキトリ|鳥貴族|焼とん|串焼", "串燒 燒鳥 烤雞串"),
        ("串カツ|串かつ|串揚", "炸串"), ("とんかつ|トンカツ|豚カツ|豚かつ|かつ屋|カツ丼|勝烈|とん勝", "炸豬排 豬排"), ("牛カツ|牛かつ", "炸牛排"), ("天ぷら|天麩羅|てんぷら|天丼|天婦羅", "天婦羅"),
        ("うなぎ|鰻|ウナギ|ひつまぶし", "鰻魚飯 鰻魚"), ("お好み焼|おこのみ|鶴橋風月|千房", "大阪燒 什錦燒 御好燒"), ("もんじゃ", "文字燒"), ("たこ焼|たこやき|タコ焼|くくる", "章魚燒"), ("鉄板焼", "鐵板燒"),
        ("おでん", "關東煮"), ("しゃぶしゃぶ|しゃぶ|温野菜", "涮涮鍋 火鍋"), ("すき焼|すきやき", "壽喜燒 火鍋"), ("もつ鍋|モツ鍋", "牛腸鍋 內臟鍋 火鍋"), ("沖縄そば|おきなわそば|ソーキそば|八重山そば|宮古そば", "沖繩麵 沖繩拉麵"), ("ちゃんこ|鍋", "火鍋"), ("牛丼|吉野家|すき家|松屋|なか卯", "牛丼 牛肉飯"), ("丼", "丼飯"),
        ("カレー|カリー|ココイチ|壱番屋", "咖哩"), ("スープカレー", "湯咖哩"), ("オムライス|ポムの樹", "蛋包飯"), ("ハンバーグ", "漢堡排"), ("ハンバーガー|バーガー", "漢堡"), ("餃子|ぎょうざ|ギョーザ", "餃子 煎餃"), ("牛タン|牛たん|利久", "牛舌"),
        ("ステーキ|鉄板|ビフテキ", "牛排"), ("和牛|神戸牛|近江牛|松阪牛|飛騨牛", "和牛"), ("居酒屋|酒場|酒蔵|大衆|炉端", "居酒屋"), ("唐揚|からあげ|から揚", "炸雞 唐揚"), ("かに|カニ|蟹", "螃蟹"), ("牡蠣|オイスター|かき小屋", "生蠔 牡蠣"), ("ふぐ|河豚", "河豚"),
        ("ジンギスカン|成吉思汗", "成吉思汗 烤羊肉"), ("おにぎり|おむすび", "飯糰"), ("弁当|べんとう", "便當"), ("朝食|朝ごはん|モーニング|ブランチ", "早餐"), ("定食|食堂|大戸屋|やよい軒", "定食"), ("懐石|会席|割烹|料亭", "懷石料理"), ("豆腐|湯葉", "豆腐料理"),
        ("ビュッフェ|バイキング|食べ放題|ブッフェ", "吃到飽 自助餐"), ("パスタ|スパゲ|イタリア|トラットリア|リストランテ|オステリア|サイゼリヤ", "義大利麵 義式"), ("ピザ|ピッツァ|ピッツェリア", "披薩 比薩"), ("フレンチ|フランス|ビストロ", "法式"),
        ("韓国|サムギョプサル", "韓式"), ("中華|中国料理|四川|北京|広東|飯店$", "中式"), ("台湾", "台灣"), ("タイ料理|タイ国", "泰式"), ("ベトナム|フォー", "越式 河粉"), ("インド|ネパール", "印度"), ("飲茶|点心|小籠包", "飲茶 小籠包"),
        ("カフェ|珈琲|コーヒー|喫茶|Cafe|Coffee|COFFEE|CAFE|café", "咖啡 咖啡廳"), ("喫茶", "喫茶店"), ("抹茶|茶寮|宇治(抹茶|茶|園|金時)", "抹茶"), ("茶房", "喫茶店"), ("パンケーキ|ホットケーキ", "鬆餅"), ("ワッフル", "鬆餅"), ("かき氷|カキ氷|氷", "刨冰 冰"), ("アイス|ジェラート|ソフトクリーム|サーティワン", "冰淇淋"),
        ("和菓子|大福|団子|だんご|饅頭|まんじゅう|どら焼|たい焼|鯛焼|もなか|最中|羊羹|餅|甘味|あんみつ", "和菓子 甜點"), ("たい焼|鯛焼", "鯛魚燒"), ("ケーキ|パティスリー|洋菓子|スイーツ|スウィーツ|タルト|チーズケーキ|Patisserie|PATISSERIE|Pâtisserie", "蛋糕 甜點"), ("プリン", "布丁"), ("クレープ", "可麗餅"),
        ("チョコ|ショコラ", "巧克力"), ("ドーナツ|ドーナッツ", "甜甜圈"), ("パン$|パン屋|ベーカリー|ブーランジェリー|ブレッド|食パン|Bakery|BAKERY|クロワッサン", "麵包"), ("タピオカ|ゴンチャ|貢茶", "珍珠奶茶 手搖"), ("ビール|ブルワリー|ビア", "啤酒"), ("ワイン|バル$", "葡萄酒"), ("横丁|屋台", "屋台 橫丁"),
        ("スターバックス|Starbucks", "星巴克"),
        ("マクドナルド|McDonald", "麥當勞"),
        ("ケンタッキー", "肯德基"),
        ("モスバーガー", "摩斯漢堡"),
        ("コメダ", "客美多"),
        ("ドトール", "羅多倫"),
        ("サイゼリヤ", "薩莉亞"),
        ("くら寿司", "藏壽司"),
        ("スシロー", "壽司郎"),
        ("ブルーボトル|Blue Bottle", "藍瓶"),
        None,
        ("薬局|ドラッグ|薬店|マツモトキヨシ|ココカラファイン|サンドラッグ|ツルハ|スギ薬局|ウエルシア|ダイコク|コクミン|くすり", "藥妝 藥妝店 藥局"), ("マツモトキヨシ", "松本清"), ("ドン・?キホーテ|ドンキ", "唐吉訶德 唐吉軻德 藥妝"),
        ("温泉|湯けむり", "溫泉"), ("銭湯|スーパー銭湯|スパ|健康ランド|の湯$|湯$|岩盤浴", "澡堂 錢湯 溫泉"), ("展望", "觀景台 展望台 夜景"), ("スカイツリー", "晴空塔 天空樹 觀景台"), ("東京タワー", "東京鐵塔 觀景台"), ("遊園地|ランド$|パーク$", "樂園"), ("ディズニー", "迪士尼"),
        ("ユニバーサル・?スタジオ", "環球影城"), ("水族館|アクアリウム", "水族館"), ("ビーチ|海水浴場", "海灘"), ("商店街", "商店街"), ("市場|朝市|マーケット", "市場"), ("アウトレット", "Outlet 暢貨中心"), ("百貨店|デパート|三越|伊勢丹|高島屋|大丸|松坂屋|阪急|阪神|そごう|西武|東武", "百貨 百貨公司"),
        ("ショッピング|イオン|ららぽーと|ルミネ|パルコ|PARCO|マルイ|ヒルズ|モール", "購物中心 商場"), ("土産|みやげ|物産|銘菓|名産", "伴手禮 名產 土產"), ("ポケモン", "寶可夢"), ("ジブリ", "吉卜力"), ("ユニクロ", "UNIQLO"), ("無印良品", "無印良品 MUJI"),
        ("ビックカメラ|ヨドバシ|ヤマダ電機|ヤマダデンキ|エディオン|ジョーシン|家電", "電器 3C"), ("ダイソー|セリア|100円|百円", "大創 百圓商店"), 
        ("サンリオ", "三麗鷗"), ("キディランド", "KIDDY LAND 玩具"), ("アニメイト", "動漫"), ("ゲームセンター|タイトー|GiGO", "電玩 遊樂場"), ("着物|浴衣", "和服 租和服"),
        ("ホテル|旅館|イン$|ホステル|ゲストハウス|民宿|カプセル|Hotel|HOTEL|Hostel", "飯店 旅館 住宿"), ("旅館", "溫泉旅館"), ("ゲストハウス|ホステル|Hostel", "青旅"), ("カプセル", "膠囊旅館"), ("民宿", "民宿"), ("キャンプ", "露營"),
    ],
    "KR": [
        ("부대찌개", "部隊鍋"), ("닭한마리", "一隻雞"), ("삼계탕", "人蔘雞湯 蔘雞湯"), ("닭갈비", "辣炒雞排 春川辣雞"), ("찜닭", "燉雞 安東燉雞"), ("감자탕|뼈해장국", "馬鈴薯排骨湯"), ("순두부", "嫩豆腐鍋 豆腐鍋"), ("설렁탕|곰탕|갈비탕|도가니", "牛骨湯 雪濃湯"),
        ("해장국", "醒酒湯"), ("돼지국밥", "豬肉湯飯"), ("국밥|순대국|순댓국", "湯飯 血腸湯飯"), ("냉면|밀면", "冷麵"), ("칼국수", "刀切麵 刀削麵"), ("국수|우동|면옥", "湯麵 麵"), ("만두", "餃子"), ("떡볶이|떡볶기", "辣炒年糕"), ("김밥", "紫菜包飯 飯捲"), ("분식", "小吃"),
        ("족발", "豬腳"), ("보쌈", "菜包肉"), ("곱창|막창|대창|양곱창", "烤腸 牛小腸 烤肉"), ("간장게장|게장", "醬油蟹 醬蟹"), ("대게|킹크랩|꽃게", "螃蟹 帝王蟹"), ("삼겹살|삼겹|돼지|흑돼지", "烤五花肉 烤肉 豬肉"), ("갈비", "烤排骨 烤肉"), ("한우|소고기", "韓牛 烤肉"),
        ("불고기", "銅盤烤肉 烤肉"), ("숯불|고기|구이|화로|식육|정육", "烤肉"), ("치킨|통닭|닭강정|교촌|BBQ|BHC|bhc", "炸雞"), ("해물|해산물|수산|횟집|회센터|회$|포구|물회", "海鮮 生魚片"), ("조개", "烤貝 海鮮"), ("낙지|쭈꾸미|주꾸미|문어|오징어", "章魚 小章魚"), ("장어", "鰻魚"), ("굴국밥|굴요리", "牡蠣"),
        ("비빔밥", "拌飯"), ("전복", "鮑魚"), ("본죽|죽집|죽$", "粥"), ("포차|포장마차", "布帳馬車 小吃攤"), ("빈대떡|파전|전집|부침", "煎餅 韓式煎餅"), ("막걸리|주막", "馬格利 韓式酒館"), ("한정식", "韓定食"), ("기사식당|백반|집밥|식당", "韓式家常菜"), ("두부", "豆腐料理"), ("전골", "火鍋"), ("샤브", "涮涮鍋 火鍋"),
        ("훠궈", "火鍋"), ("마라", "麻辣燙 麻辣"), ("양꼬치", "羊肉串"), ("짜장|중국집|반점|중화|짬뽕", "炸醬麵 中式"), ("돈까스|돈카츠|돈가스|카츠", "炸豬排 豬排"), ("초밥|스시|참치", "壽司"), ("라멘", "拉麵"), ("이자카야|선술집", "居酒屋"), ("카레|커리", "咖哩"), ("피자", "披薩 比薩"), ("버거", "漢堡"),
        ("파스타|이탈리", "義大利麵 義式"), ("스테이크", "牛排"), ("쌀국수|베트남|포메인", "河粉 越式"), ("태국|타이", "泰式"), ("샌드위치|써브웨이", "三明治"), ("토스트", "吐司 早餐"), ("뷔페", "吃到飽 自助餐"), ("도시락", "便當"),
        ("베이커리|빵|제과|바게뜨|바게트|브레드|Bakery|BAKERY|뚜레쥬르", "麵包"), ("케이크|케익|파티쓰리|파티세리", "蛋糕 甜點"), ("빙수|설빙", "刨冰 雪冰 冰"), ("디저트|마카롱|와플|크로플|크레페|타르트", "甜點"), ("도넛|도너츠|던킨", "甜甜圈"), ("호떡|붕어빵|호두과자", "糖餅 小吃"), ("아이스크림|젤라또|배스킨", "冰淇淋"),
        ("떡집|떡카페|한과", "韓式年糕 傳統點心"), ("찻집|전통차|다방|티하우스", "茶館 傳統茶"), ("공차|버블티|밀크티", "珍珠奶茶 手搖"), ("카페|커피|까페|로스터|Cafe|Coffee|CAFE|COFFEE", "咖啡 咖啡廳"), ("호프|맥주|비어|브루", "啤酒"), ("와인", "葡萄酒"),
        ("스타벅스|Starbucks", "星巴克"), ("맥도날드", "麥當勞"), ("롯데리아", "儂特利"), ("파리바게뜨", "巴黎貝甜"), ("교촌", "橋村"), None,
        ("올리브영", "藥妝 美妝 OliveYoung"), ("약국", "藥局"), ("화장품|이니스프리|에뛰드|더페이스샵|미샤|스킨푸드|시코르", "美妝 化妝品"), ("다이소", "大創"),
        ("카카오프렌즈", "角色商品 KakaoFriends"), ("라인프렌즈", "角色商品 LINE"), ("면세점", "免稅店"), ("백화점", "百貨 百貨公司"), ("아울렛", "Outlet 暢貨中心"), ("쇼핑|몰$|스타필드|타임스퀘어", "購物中心 商場"), ("시장", "市場"), ("이마트|홈플러스|롯데마트|하나로마트", "大賣場 超市"), ("기념품|특산", "伴手禮 名產"),
        ("한복", "韓服 租韓服"), ("궁$|궁궐|경복궁|창덕궁|덕수궁", "宮殿 古宮"), ("한옥|민속", "韓屋"), ("박물관", "博物館"), ("미술관|갤러리", "美術館"), ("기념관|전시관|문화관", "紀念館"), ("공원", "公園"), ("전망대|스카이", "觀景台 夜景"), ("타워$", "塔"), ("해수욕장|해변", "海灘 海水浴場"), ("아쿠아리움|수족관", "水族館"),
        ("동물원", "動物園"), ("놀이공원|월드$|랜드$", "樂園"), ("찜질방|사우나|불가마|스파(?!오)", "汗蒸幕 三溫暖"), ("온천(?!천)", "溫泉"), ("성곽|산성|성벽|읍성", "城牆 古蹟"), ("벽화|문화마을|마을$", "彩繪村 文化村"), ("거리$|골목", "街區 老街"), ("성당", "教堂"), ("수목원|식물원|정원", "植物園 花園"), ("폭포", "瀑布"), ("케이블카", "纜車"),
        ("게스트하우스|호스텔|Hostel", "民宿 青旅 住宿"), ("호텔|모텔|리조트|펜션|여관|스테이|Hotel|HOTEL", "飯店 旅館 住宿"), ("펜션", "民宿"), ("캠핑", "露營"),
    ],
}
WORDS.update(asia.WORDS)
WORDS.update(europe.WORDS)
WEST_AND_ASIA = asia.COUNTRIES + europe.COUNTRIES   # 日本、韓國以外：不分大小寫、規則在各自的檔
FOOD_WORDS = {k: [(re.compile(a, re.I if k in WEST_AND_ASIA else 0), b) for a, b in v[:v.index(None)]] for k, v in WORDS.items()}
PLACE_WORDS = {k: [(re.compile(a, re.I if k in WEST_AND_ASIA else 0), b) for a, b in v[v.index(None) + 1:]] for k, v in WORDS.items()}
for _k in WORDS:
    _flags, _all = (re.I, "ALL") if _k in WEST_AND_ASIA else (0, None)
    FOOD_WORDS[_k] += [(re.compile(a, _flags), b) for a, b in [*more.FOOD.get(_k, []), *more.FOOD.get(_all, [])]]
    PLACE_WORDS[_k] += [(re.compile(a, _flags), b) for a, b in [*more.PLACES.get(_k, []), *more.PLACES.get(_all, [])]]
STORES = {k: [(re.compile(a, re.I if k in WEST_AND_ASIA else 0), b) for a, b in v] for k, v in {**more.STORES, **europe.STORES}.items()}
for _k in WORDS:   # 每一國共用的（shops_words.py 最下面）
    FOOD_WORDS[_k] += [(re.compile(a, re.I), b) for a, b in [*more.SHARED_FOOD, *called.SHOPS.get(_k, []), *called.SHOPS["ALL"], *((a, b) for a, k, b in [*cities.NAMES.get(_k, []), *trips.NAMES.get(_k, [])] if k in ("food", "cafe", "bakery", "bar"))]]
    PLACE_WORDS[_k] += [(re.compile(a, re.I), b) for a, b in [*called.PLACES.get(_k, []), *((a, b) for a, k, b in [*cities.NAMES.get(_k, []), *trips.NAMES.get(_k, [])] if k not in ("food", "cafe", "bakery", "bar"))]]
    STORES[_k] += [(re.compile(a, re.I), b) for a, b in more.SHARED_STORES]
    FOOD_WORDS[_k] += [(re.compile(a, re.I), b) for a, b in [*brands.EAT.get(_k, []), *brands.CHAINS, *brands.PLAIN, *dishes.EVERYWHERE, *dishes.LOCAL.get(_k, [])]]
    PLACE_WORDS[_k] += [(re.compile(a, re.I), b) for a, b in [*brands.SHOP.get(_k, []), *brands.MALLS]]
    if _k not in europe.COUNTRIES:
        FOOD_WORDS[_k] += [(re.compile(a, re.I), b) for a, b in more.ASIA_FOOD]
        PLACE_WORDS[_k] += [(re.compile(a, re.I), b) for a, b in more.ASIA_PLACES]
SHARED_PATHS = {k: (re.compile(a, re.I), re.compile(b, re.I), c, d.split()) for k, (a, b, c, d) in more.SHARED_PATHS.items()}
ASIA_PATHS = {k: (re.compile(a, re.I), re.compile(b, re.I), c, d.split()) for k, (a, b, c, d) in more.ASIA_PATHS.items()}
ASIA_SIGHTS = [(a, re.compile(b, re.I), c, d.split()) for a, b, c, d in more.ASIA_SIGHTS]
NOT_ASIA_SIGHTS = re.compile(more.NOT_ASIA_SIGHTS, re.I)
WEST_SIGHTS = [(a, re.compile(b, re.I), c, d.split()) for a, b, c, d in more.WEST_SIGHTS]
NOT_WEST_SIGHTS = re.compile(more.NOT_WEST_SIGHTS, re.I)
ADULT = re.compile(more.ADULT, re.I)
CANNABIS = {k: re.compile(v, re.I) for k, v in more.CANNABIS.items()}
NOT_EASY = re.compile(more.NOT_EASY, re.I)
LOCAL_STORES = {k: [(a, re.compile(b, re.I), re.compile(c, re.I), d, e.split()) for a, b, c, d, e in v] for k, v in more.LOCAL_STORES.items()}
FACILITIES = [(a, re.compile(b, re.I), re.compile(c, re.I), d, e.split()) for a, b, c, d, e in more.FACILITIES]
NOT_STORES = re.compile(more.NOT_STORES, re.I)
COMPANY = re.compile("株式会社|有限会社|本社|営業所|求人|工場|주식회사|㈜|본사|บริษัท|công ty|有限公司|sdn\\.? ?bhd|pte\\.? ?ltd", re.I)
# 店名看不出來就用來源的類別。
CATEGORY_WORDS = {
    "ramen_restaurant": "拉麵", "sushi_restaurant": "壽司", "barbecue_restaurant": "燒肉 烤肉", "japanese_restaurant": "日式 日本料理", "korean_restaurant": "韓式 韓國料理",
    "chinese_restaurant": "中式", "italian_restaurant": "義式 義大利麵", "french_restaurant": "法式", "thai_restaurant": "泰式", "indian_restaurant": "印度 咖哩", "vietnamese_restaurant": "越式",
    "seafood_restaurant": "海鮮", "steakhouse": "牛排", "burger_restaurant": "漢堡", "pizza_restaurant": "披薩 比薩", "chicken_restaurant": "炸雞", "fast_food_restaurant": "速食", "sake_bar": "居酒屋",
    "cafe": "咖啡 咖啡廳", "coffee_shop": "咖啡 咖啡廳", "bakery": "麵包", "dessert_shop": "甜點", "candy_store": "甜點 糖果", "ice_cream_shop": "冰淇淋", "donut_shop": "甜甜圈", "chocolatier": "巧克力",
    "bubble_tea_shop": "珍珠奶茶 手搖", "tea_room": "茶館", "breakfast_and_brunch_restaurant": "早餐 早午餐", "buffet_restaurant": "吃到飽 自助餐", "hot_pot_restaurant": "火鍋", "noodle_restaurant": "麵",
    "dumpling_restaurant": "餃子", "beer_bar": "啤酒", "brewery": "啤酒", "bar": "酒吧", "wine_bar": "酒吧 葡萄酒", "cocktail_bar": "酒吧 調酒", "pub": "酒吧", "vegetarian_restaurant": "素食", "vegan_restaurant": "素食",
    "sandwich_shop": "三明治", "food_court": "美食街", "hong_kong_style_cafe": "茶餐廳 冰室", "dim_sum_restaurant": "點心 港式飲茶", "cantonese_restaurant": "粵菜 港式", "malaysian_restaurant": "馬來菜", "singaporean_restaurant": "新加坡菜 小吃", "indonesian_restaurant": "印尼菜", "filipino_restaurant": "菲律賓菜",
    "portuguese_restaurant": "葡國菜 葡式", "taiwanese_restaurant": "台灣菜 台式", "smoothie_juice_bar": "果汁", "food_truck_stand": "小吃 路邊攤", "curry_restaurant": "咖哩", "pharmacy": "藥局", "drugstore": "藥妝 藥局", "cosmetic_and_beauty_supply_store": "美妝",
}

# 餐飲以外的：（種類, 類別, 名字要有的字）；類別和名字都像才收。順序就是先後。
OTHERS = {
    "JP": [
        ("market", {"market", "shopping", "tourist_attraction", "cultural_and_historic", "arts_and_entertainment"}, "市場$|市場[（(]|朝市$|商店街$|横丁$|仲見世通り|仲見世商店街"),
        ("mall", {"department_store", "shopping_mall", "shopping"}, "^\\S{0,5}(三越|伊勢丹|髙島屋|高島屋|大丸|松坂屋|そごう|西武|東武百貨店|東急百貨店|京王百貨店|小田急百貨店|近鉄百貨店|阪急うめだ|阪急百貨店|阪神百貨店|阪神梅田|PARCO|パルコ|ルミネ|マルイ|アトレ|丸井今井|岩田屋|天満屋|井筒屋|山形屋)\\S{0,6}$|"
         "(アウトレット(パーク|モール)?|プレミアム・アウトレット)( ?\\S{1,8})?$|^(三井ショッピングパーク ?)?ららぽーと\\S{0,8}$|^イオンモール\\S{0,8}$|地下街$|^(六本木ヒルズ|表参道ヒルズ|東京ミッドタウン\\S{0,3}|GINZA SIX|ラゾーナ川崎\\S{0,3}|グランフロント大阪|ルクア( ?大阪)?|"
         "なんばパークス|キャナルシティ博多|渋谷ヒカリエ|渋谷スクランブルスクエア|KITTE\\S{0,4}|アクアシティお台場|ダイバーシティ東京( プラザ)?|東京ソラマチ|SHIBUYA ?109|あべのハルカス\\S{0,4})$"),
        ("gift", {"shopping", "health_care", "health_and_medical"}, "土産|みやげ|物産|銘菓|名産|マツモトキヨシ|ココカラファイン|サンドラッグ|ツルハ|スギ薬局|ウエルシア|ダイコクドラッグ|ドラッグストア|コクミン|ドン・?キホーテ|ポケモンセンター|ポケモンストア|"
         "ジブリ|どんぐり共和国|サンリオ|キディランド|ジャンプショップ|アニメイト|まんだらけ|ビックカメラ|ヨドバシカメラ|ユニクロ|^GU |無印良品|ダイソー|ハンズ$|東急ハンズ|ロフト$|LOFT|SHIBUYA109"),
        ("temple", {"religious_organization", "place_of_worship", "historic_site", "tourist_attraction", "cultural_and_historic"}, "神社|神宮|大社|天満宮|天神|八幡|稲荷|不動尊|観音|大師|地蔵|寺$|寺[（( ]|(?<![病医学])院$|明神"),
        ("sight", {"museum", "art_museum", "history_museum", "historic_site", "monument", "garden", "waterfall", "nature_reserve", "beach", "hiking_trail", "lake", "park", "amusement_attraction", "animal_attraction",
                   "hot_springs", "marina", "mountain", "cultural_center", "art_gallery", "geographic_entities", "cultural_and_historic", "tourist_attraction", "arts_and_entertainment", "spa", "public_bath_house"},
         "博物館|美術館|記念館|資料館|文学館|科学館|郷土館|ミュージアム|公園$|公園[（( ]|庭園|御苑|植物園|動物園|水族館|アクアリウム|城$|城跡|城址|城公園|宮殿|皇居|御所|離宮|展望|スカイツリー|東京タワー|通天閣|温泉|銭湯|の湯$|"
         "遊園地|ランド$|ディズニー|ユニバーサル・?スタジオ|レゴランド|サンリオピューロランド|海岸$|海水浴場|ビーチ$|[滝湖沼峠岬]$|渓谷|湿原|牧場|花畑|ラベンダー|岳$|山$|島$|大仏|古墳|遺跡|町並み|街並み|ロープウェイ|観光|運河|灯台|酒造$|工場見学"),
        ("hotel", {"lodging"}, "ホテル|旅館|イン(?![ァ-ヶ])|ホステル|ゲストハウス|民宿|旅荘|山荘|ヴィラ|リゾート|キャンプ場|温泉|荘$|[Hh]otel|HOTEL|[Hh]ostel|[Ii]nn\\b|INN|Resort|House|Villa|RYOKAN|Ryokan"),
    ],
    "KR": [
        ("market", {"market", "shopping", "tourist_attraction", "cultural_and_historic", "arts_and_entertainment"}, "(?<!전)시장$|(?<!전)시장[（(]|야시장$"),
        ("mall", {"department_store", "shopping_mall", "shopping"}, "^(롯데|신세계|현대|갤러리아|NC|엔씨|AK|뉴코아|동부산 ?롯데|기장 ?롯데)( ?프리미엄)? ?(백화점|아울렛)( \\S{1,7}점)?$|^(롯데|신라|신세계|현대백화점|동화)\\s?면세점( \\S{1,7}점)?$|^(스타필드( ?\\S{1,5})?|타임스퀘어|코엑스몰?|롯데월드몰|IFC몰|두타몰?|밀리오레|더현대 ?서울)$"),
        ("gift", {"shopping", "health_care", "health_and_medical", "lifestyle_services"}, "올리브영|OLIVE YOUNG|Olive Young|이니스프리|에뛰드|시코르|카카오프렌즈|라인프렌즈|다이소|이마트(?!24|에브리)|롯데마트|홈플러스|기념품|특산품|한복"),
        ("temple", {"religious_organization", "place_of_worship", "historic_site", "tourist_attraction", "cultural_and_historic"}, "[가-힣]{2}사$|용궁사$|사찰$"),
        ("sight", {"museum", "art_museum", "history_museum", "historic_site", "monument", "garden", "waterfall", "nature_reserve", "beach", "hiking_trail", "lake", "park", "amusement_attraction", "animal_attraction", "hot_springs",
                   "marina", "mountain", "cultural_center", "art_gallery", "geographic_entities", "cultural_and_historic", "tourist_attraction", "arts_and_entertainment", "spa", "public_bath_house"},
         "박물관|미술관|기념관|전시관|과학관|공원$|공원[（( ]|경복궁|창덕궁|창경궁|덕수궁|경희궁|궁$|종묘|한옥|민속촌|성곽|산성|읍성|왕릉|고분|전망대|(서울|부산|월드|83|다이아몬드) ?타워$|스카이워크|해수욕장|해변|아쿠아리움|동물원|수목원|식물원|정원$|놀이공원|롯데월드|에버랜드|랜드$|"
         "찜질방|온천|벽화마을|문화마을|거리$|폭포|케이블카|[도섬]$|봉$|오름$|동굴|유적|광장$|등대|항$|휴양림|플라자$"),
        ("hotel", {"lodging"}, "호텔|모텔|리조트|펜션|여관|스테이|게스트하우스|호스텔|민박|한옥|캠핑|[Hh]otel|HOTEL|[Hh]ostel|[Gg]uest ?[Hh]ouse|[Ss]tay|Resort|House|Inn\\b"),
    ],
}
OTHERS = {k: [(kind, paths, re.compile(words)) for kind, paths, words in v] for k, v in OTHERS.items()}
OTHERS.update({k: [(kind, paths, re.compile(words, re.I)) for kind, paths, words in [*asia.MORE_OTHERS.get(k, []), *asia.OTHERS]] for k in asia.COUNTRIES})
OTHERS.update({k: [(kind, paths, re.compile(words, re.I)) for kind, paths, words in v] for k, v in europe.OTHERS.items()})
NOT_PLACES = re.compile(
    "セブン-?イレブン|ローソン|ファミリーマート|ミニストップ|求人|派遣|物流|喫煙所|写真室|(?<!大)酒店$|セレモニー|斎場|住宅|展示場|전시장|세븐일레븐|GS25|웨딩|모터스|결혼|시험장|연수원|"
    "株式会社|有限会社|合同会社|㈱|\\(株\\)|（株）|事務所|協会|組合|保育|幼稚園|学校|教室|クリニック|病院|医院|歯科|接骨|整体|整骨|美容|ヘア|サロン|ネイル|マンション|駐車|パーキング|不動産|工務店|葬|霊園|墓地|自治会|管理|交番|警察|消防|"
    "公衆トイレ|トイレ|豆腐店|米店|カメラ|食品館|鳥肉|精肉|ピーコック|クイーンズ|製麺|新星堂|パソコン|ヤマダアウトレット|スタジオ(?!・?ジャパン)|ダンス|フットサル|テニス|ゴルフ|野球|体育館|グラウンド|児童|送迎|レンタカー|"
    "주식회사|\\(주\\)|㈜|협회|조합|어린이집|유치원|학교|학원|병원|의원|치과|한의원|미용|헤어|네일|아파트|주차|부동산|공인중개|교회|선교|장례|관리사무소|경찰|소방|화장실|헬스|필라테스|요가|축구|야구장|테니스|골프|체육|센터점$|렌트카|"
    "[Cc]ompany|[Cc]orporation|Co\\.|LLC|\\bInc\\b|[Ss]chool|[Cc]linic|[Ss]alon")
NOT_FOOD = re.compile("株式会社|有限会社|協会|教室|スクール|キッチンカー製作|厨房(機|設備|用品|器具|工業|サービス|メンテ|販売|リース|道具)|食品工業|卸(売|問屋|商社|団地|センター$)|주식회사|㈜|학원|협회|본사$|물류|PC방|피씨방|노래방|키즈카페|스터디")
LOCAL_NOT_FOOD = {k: re.compile(rules.NOT_FOOD, re.I) for rules in (asia, europe) for k in rules.COUNTRIES}
LOCAL_NOT_FOOD.update({k: re.compile(f"{europe.NOT_FOOD}|{v}", re.I) for k, v in europe.NOT_FOOD_HERE.items()})
LOCAL_NOT_PLACES = {k: re.compile(rules.NOT_PLACES, re.I) for rules in (asia, europe) for k in rules.COUNTRIES}
CONFIDENCE = {k: rules.CONFIDENCE for rules in (asia, europe) for k in rules.COUNTRIES}
FOOD = ("food", "cafe", "bakery", "bar")
SKIP_FOOD_PATHS = {"hookah_bar", "internet_cafe", "cigar_bar"}
# food_truck_stand 在亞洲、歐洲大多是固定的攤子（新加坡小販中心、立食蕎麥麵、佛羅倫斯牛肚包），照收；會到處跑的餐車不收。
TRUCKS = re.compile(r"truck|trailer|トラック|キッチンカー|移動販売|트럭|餐車|餐车|รถเข็น", re.I)
TRUCK_COUNTRIES = {"US", "CA", "AU", "NZ", "GB"}
# 「Lucky Seafood Catering」「Restoran Wan Jia Sdn Bhd」：名字看得出是吃的店，後面這些字就不算數（2026-12-29 清查誤擋）。
FOODISH = re.compile(r"restaurant|restoran|ristorante|\bcaf[eé]|coffee|\bteas?\b|seafood|baker|bakes?\b|cakes?\b|grill|\bbar\b|bistro|kitchen|pizz|noodle|sushi|ramen|\bbbq|curry|burger|patisserie|dessert|nasi |cuisine|"
                     r"[茶麵麺面飯饭餐粥肉鍋锅]|酒[樓楼]|海[鮮鲜]|點心|点心|豆腐|拉麵|レストラン|カフェ", re.I)
CONVENIENCE = re.compile(r"เซเว่น|7-?eleven|7-11|family ?mart|circle k\b|セブンイレブン|ファミリーマート|ローソン", re.I)   # 攤子裡混的便利商店
SOFT = re.compile(r"&? ?\bcatering\b|events? places?|playground|laundry|supply (and|&) demand|\bpet |sdn\.? ?bhd\.?|pte\.? ?ltd\.?|有限公司|工場", re.I)

# 日文新字體 → 台灣用的字：「渋谷」打「澀谷」、「東京国立博物館」打「國立」也找得到。
KANJI = str.maketrans(dict(zip(
    "国沢浜広駅麺鶏竜桜円楽満豊黒塩焼寿蔵鉄銭亀辺関総栄条戸郷徳会学図体芸画伝仏宝来両気湾渋恵区団粋酔縄滝斎済覧観庁歩麦売読薬霊万当県横温黄緑旧帰湯鴬桟巣暁渓蛍剣桧壱弐参厳児処労励覚専単嶋曽歯残圧壮声変実写将届岳巌弾従応懐戦択拠挙摂数断昼晩晋様権欧歓毎浅涙渇潜瀬焔犠独獣瓶畳発真砕禅稲穂穏窓竪粛経絵継続総聴脳脇臓蛮装褒訳証誉譲賛軽辞逓遅鋳錬鎮隠隣難頼顔餅騒験髄髪麿黙齢",
    "國澤濱廣站麵雞龍櫻圓樂滿豐黑鹽燒壽藏鐵錢龜邊關總榮條戶鄉德會學圖體藝畫傳佛寶來兩氣灣澀惠區團粹醉繩瀧齋濟覽觀廳步麥賣讀藥靈萬當縣橫溫黃綠舊歸湯鶯棧巢曉溪螢劍檜壹貳參嚴兒處勞勵覺專單島曾齒殘壓壯聲變實寫將屆岳巖彈從應懷戰擇據舉攝數斷晝晚晉樣權歐歡每淺淚渴潛瀨焰犧獨獸瓶疊發真碎禪稻穗穩窗豎肅經繪繼續總聽腦脅臟蠻裝褒譯證譽讓贊輕辭遞遲鑄鍊鎮隱鄰難賴顏餅騷驗髓髮麿默齡")))


# 有名的地方：來源常常沒標類別、標錯或只有英文名字，名字對上就收。
# 來源也混了使用者亂打卡的位置（東京有「姫路城」），所以要在寫的座標 1.5 公里內才算，太遠的不收，留最近的一筆；來源沒有的就用這裡的座標補。（名字, 種類, 中文名字和別名, 緯度, 經度）
FAMOUS = {
    "JP": [
        ("浅草寺|Senso-?ji", "temple", "淺草寺 雷門", 35.7148, 139.7967), ("雷門", "sight", "雷門 淺草", 35.711, 139.7964), ("明治神宮", "temple", "明治神宮", 35.6764, 139.6993), ("東京タワー|Tokyo Tower", "sight", "東京鐵塔", 35.6586, 139.7454), ("東京スカイツリー|Tokyo Skytree", "sight", "晴空塔 天空樹", 35.7101, 139.8107),
        ("築地場外市場|Tsukiji Outer Market", "market", "築地場外市場", 35.6655, 139.7707), ("豊洲市場", "market", "豐洲市場", 35.6455, 139.785), ("アメ横(商店街|丁)?|アメヤ横丁|Ameyoko", "market", "阿美橫町 阿美橫丁", 35.7095, 139.7745), ("上野(恩賜)?公園", "sight", "上野公園", 35.7148, 139.774), ("代々木公園", "sight", "代代木公園", 35.6717, 139.6949),
        ("新宿御苑", "sight", "新宿御苑", 35.6852, 139.71), ("東京ディズニーランド|Tokyo Disneyland", "sight", "東京迪士尼樂園", 35.6329, 139.8804), ("東京ディズニーシー|Tokyo DisneySea", "sight", "東京迪士尼海洋", 35.6267, 139.885), ("teamLab Planets|チームラボ ?プラネッツ", "sight", "teamLab 豐洲", 35.649, 139.7898),
        ("teamLab Borderless|チームラボ ?ボーダレス", "sight", "teamLab 麻布台", 35.6605, 139.7405), ("SHIBUYA ?SKY|渋谷スカイ", "sight", "澀谷SKY 澀谷 SKY 觀景台", 35.6585, 139.702), ("SHIBUYA ?109", "mall", "澀谷109", 35.6595, 139.6988), ("忠犬ハチ公像?|Hachiko", "sight", "忠犬八公像 澀谷", 35.659, 139.7006), ("サンシャインシティ|サンシャイン水族館", "sight", "陽光城 水族館 池袋", 35.7289, 139.7195),
        ("東京都庁|Tokyo Metropolitan Government", "sight", "東京都廳 觀景台", 35.6896, 139.6917), ("三鷹の森ジブリ美術館|Ghibli Museum", "sight", "吉卜力美術館", 35.6962, 139.5704), ("豪徳寺", "temple", "豪德寺 招財貓", 35.6486, 139.6474), ("高徳院|鎌倉大仏", "temple", "鎌倉大佛", 35.3167, 139.5357), ("鶴岡八幡宮", "temple", "鶴岡八幡宮", 35.3258, 139.5563),
        ("新横浜ラーメン博物館", "sight", "新橫濱拉麵博物館", 35.5099, 139.6147), ("横浜赤レンガ倉庫", "mall", "橫濱紅磚倉庫", 35.4526, 139.6429), ("カップヌードルミュージアム.*", "sight", "杯麵博物館 日清", 35.4553, 139.6389), ("八景島シーパラダイス", "sight", "八景島海島樂園", 35.3372, 139.6455),
        ("箱根神社", "temple", "箱根神社", 35.2048, 139.0253), ("彫刻の森美術館", "sight", "雕刻之森美術館", 35.2447, 139.0516), ("大涌谷", "sight", "大涌谷", 35.2439, 139.0197), ("忍野八海", "sight", "忍野八海", 35.4602, 138.8327), ("富士急ハイランド", "sight", "富士急樂園", 35.487, 138.7805), ("新倉山浅間公園", "sight", "新倉山淺間公園 富士山", 35.5008, 138.8015), ("日光東照宮", "temple", "日光東照宮", 36.7581, 139.5989),
        ("ユニバーサル・?スタジオ・?ジャパン|Universal Studios (Japan|Osaka)", "sight", "日本環球影城 大阪環球影城 USJ", 34.6654, 135.4323), ("海遊館|Osaka Aquarium Kaiyukan", "sight", "海遊館 大阪水族館", 34.6545, 135.429), ("梅田スカイビル|空中庭園展望台|Umeda Sky Building", "sight", "梅田藍天大廈 空中庭園", 34.7053, 135.4903),
        ("大阪城(天守閣)?|Osaka Castle", "sight", "大阪城 天守閣", 34.6873, 135.5262), ("黒門市場", "market", "黑門市場", 34.6654, 135.5065), ("通天閣", "sight", "通天閣 新世界", 34.6525, 135.5063), ("あべのハルカス|ハルカス300", "sight", "阿倍野展望台 觀景台", 34.6459, 135.5139), ("四天王寺", "temple", "四天王寺", 34.6534, 135.5165), ("住吉大社", "temple", "住吉大社", 34.6124, 135.493), ("万博記念公園", "sight", "萬博紀念公園", 34.8064, 135.5302),
        ("伏見稲荷大社|Fushimi Inari.*", "temple", "伏見稻荷大社 千本鳥居", 34.9671, 135.7727), ("清水寺|Kiyomizu-?dera.*", "temple", "清水寺", 34.9949, 135.785), ("金閣寺|鹿苑寺|Kinkaku-?ji.*", "temple", "金閣寺", 35.0394, 135.7292), ("銀閣寺|慈照寺|Ginkaku-?ji.*", "temple", "銀閣寺", 35.027, 135.7982), ("錦市場(商店街)?|Nishiki Market", "market", "錦市場", 35.005, 135.7649),
        ("二条城|元離宮二条城|Nijo Castle", "sight", "二條城", 35.0142, 135.7482), ("八坂神社", "temple", "八坂神社 祇園", 35.0037, 135.7785), ("三十三間堂|蓮華王院三十三間堂", "temple", "三十三間堂", 34.9879, 135.7717), ("東寺", "temple", "東寺", 34.9806, 135.7478), ("平等院(鳳凰堂)?|宇治平等院", "temple", "平等院 宇治", 34.8893, 135.8077), ("渡月橋", "sight", "渡月橋 嵐山", 35.0128, 135.6777),
        ("天龍寺", "temple", "天龍寺 嵐山", 35.0158, 135.6738), ("竹林の小径|嵯峨野竹林", "sight", "嵐山竹林小徑", 35.017, 135.672), ("北野天満宮", "temple", "北野天滿宮", 35.0314, 135.7351), ("貴船神社", "temple", "貴船神社", 35.1218, 135.7627), ("京都タワー|Kyoto Tower", "sight", "京都塔 觀景台", 34.9875, 135.7592), ("京都鉄道博物館", "sight", "京都鐵道博物館", 34.9872, 135.7425),
        ("奈良公園|Nara Park", "sight", "奈良公園 鹿", 34.685, 135.843), ("東大寺(大仏殿)?|Todai-?ji.*", "temple", "東大寺 大佛", 34.689, 135.8398), ("春日大社", "temple", "春日大社", 34.6814, 135.8484), ("神戸ポートタワー", "sight", "神戶港塔", 34.6826, 135.1867), ("姫路城|Himeji Castle", "sight", "姬路城", 34.8394, 134.6939), ("アドベンチャーワールド", "sight", "冒險世界 白濱 動物園", 33.6685, 135.3745),
        ("名古屋城", "sight", "名古屋城", 35.1856, 136.8997), ("熱田神宮", "temple", "熱田神宮", 35.1275, 136.9087), ("大須商店街", "market", "大須商店街", 35.1593, 136.9025), ("白川郷.*", "sight", "白川鄉 合掌村", 36.2575, 136.9063), ("兼六園", "sight", "兼六園", 36.5621, 136.6627), ("近江町市場", "market", "近江町市場", 36.5716, 136.6563), ("金沢21世紀美術館", "sight", "金澤21世紀美術館", 36.5608, 136.6583),
        ("大通公園", "sight", "大通公園 札幌", 43.06, 141.3487), ("白い恋人パーク", "sight", "白色戀人公園", 43.0888, 141.2714), ("札幌場外市場|二条市場", "market", "札幌市場 海鮮", 43.058, 141.352), ("藻岩山.*", "sight", "藻岩山 夜景", 43.0225, 141.322), ("北海道神宮", "temple", "北海道神宮", 43.0543, 141.3077), ("小樽運河", "sight", "小樽運河", 43.1985, 141.0025), ("小樽オルゴール堂.*", "sight", "小樽音樂盒堂", 43.1895, 141.0076),
        ("函館朝市", "market", "函館朝市", 41.7731, 140.7262), ("函館山.*", "sight", "函館山 夜景", 41.759, 140.7044), ("五稜郭(公園|タワー)?", "sight", "五稜郭", 41.797, 140.7569), ("旭山動物園", "sight", "旭山動物園", 43.768, 142.4797), ("ファーム富田", "sight", "富田農場 薰衣草", 43.4184, 142.4275), ("青い池|白金青い池", "sight", "青池 美瑛", 43.4937, 142.614), ("登別地獄谷|地獄谷", "sight", "登別地獄谷", 42.4977, 141.146),
        ("厳島神社", "temple", "嚴島神社 宮島", 34.296, 132.3198), ("原爆ドーム", "sight", "原爆圓頂館", 34.3955, 132.4536), ("広島平和記念(公園|資料館)", "sight", "廣島和平紀念公園", 34.3925, 132.4525), ("岡山城", "sight", "岡山城", 34.6652, 133.936), ("後楽園|岡山後楽園", "sight", "岡山後樂園", 34.6675, 133.9356), ("栗林公園", "sight", "栗林公園", 34.3293, 134.0443), ("道後温泉本館", "sight", "道後溫泉", 33.852, 132.7864), ("松山城", "sight", "松山城", 33.8455, 132.7657),
        ("太宰府天満宮", "temple", "太宰府天滿宮", 33.5215, 130.5349), ("櫛田神社", "temple", "櫛田神社", 33.593, 130.4105), ("福岡タワー", "sight", "福岡塔", 33.5933, 130.3515), ("柳橋連合市場", "market", "柳橋連合市場", 33.5868, 130.4077), ("別府地獄.*|海地獄", "sight", "別府地獄 海地獄", 33.3165, 131.4695), ("金鱗湖", "sight", "金鱗湖 由布院", 33.2667, 131.3697), ("熊本城", "sight", "熊本城", 32.8062, 130.7058),
        ("グラバー園", "sight", "哥拉巴園", 32.734, 129.8691), ("稲佐山.*", "sight", "稻佐山 夜景", 32.753, 129.8495), ("美ら海水族館|沖縄美ら海水族館", "sight", "美麗海水族館 沖繩水族館", 26.6943, 127.878), ("首里城.*", "sight", "首里城", 26.217, 127.7195), ("国際通り(商店街)?", "market", "國際通", 26.2145, 127.685), ("第一牧志公設市場", "market", "牧志公設市場", 26.2148, 127.6885),
        ("万座毛", "sight", "萬座毛", 26.505, 127.8504), ("アメリカンビレッジ|美浜アメリカンビレッジ", "mall", "美國村", 26.3165, 127.7575), ("古宇利(島|大橋)", "sight", "古宇利島", 26.702, 128.02), ("波上宮", "temple", "波上宮", 26.2205, 127.6713), ("川平湾", "sight", "川平灣", 24.4605, 124.1445),
        # 伊勢志摩、靜岡、鳥取（2026-12-24）
        ("伊勢神宮 ?(内宮|\\(内宮\\)|（内宮）|皇大神宮.*)?|皇大神宮.*|Ise (Jingu|Grand Shrine).*", "temple", "伊勢神宮 內宮", 34.455, 136.7258),
        ("伊勢神宮 ?外宮.*|豊受大神宮.*", "temple", "伊勢神宮外宮 豐受大神宮", 34.4872, 136.7033),
        ("猿田彦神社", "temple", "猿田彥神社", 34.4666, 136.7213),
        ("二見興玉神社|夫婦岩", "temple", "夫婦岩 二見興玉神社", 34.509, 136.788),
        ("おかげ横丁", "market", "托福橫丁 厄除町 伊勢老街", 34.463, 136.7226),
        ("おはらい町(通り)?", "market", "祓町 伊勢老街", 34.4622, 136.7228),
        ("鳥羽水族館", "sight", "鳥羽水族館", 34.4817, 136.846),
        ("ミキモト真珠島", "sight", "御木本真珠島 珍珠", 34.4833, 136.8469),
        ("志摩スペイン村.*|パルケエスパーニャ", "sight", "志摩西班牙村", 34.3618, 136.8443),
        ("横山展望台", "sight", "橫山展望台 英虞灣", 34.33187, 136.79902),
        ("久能山東照宮", "temple", "久能山東照宮", 34.9647, 138.4676),
        ("三保の?松原", "sight", "三保松原 富士山", 34.9937, 138.5229),
        ("駿府城公園", "sight", "駿府城公園", 34.9792, 138.3833),
        ("静岡浅間神社", "temple", "靜岡淺間神社", 34.9836, 138.3753),
        ("日本平夢テラス", "sight", "日本平夢露台 富士山 觀景台", 34.97448, 138.46586),
        ("ちびまる子ちゃんランド", "sight", "櫻桃小丸子樂園", 35.01076, 138.49265),
        ("エスパルスドリームプラザ", "mall", "S-PULSE夢幻廣場", 35.01, 138.4905),
        ("清水魚市場 ?河岸の市|河岸の市", "market", "清水魚市場 海鮮", 35.0157, 138.4916),
        ("(富士山本宮)?浅間大社|富士山本宮浅間大社", "temple", "富士山本宮淺間大社", 35.2274, 138.6102),
        ("白糸の滝", "sight", "白絲瀑布", 35.3125, 138.5889),
        ("鳥取砂丘", "sight", "鳥取砂丘", 35.542, 134.2285),
        ("(鳥取砂丘 ?)?砂の美術館", "sight", "砂之美術館", 35.5397, 134.2381),
        ("白兎神社", "temple", "白兔神社", 35.5242, 134.1156),
        ("浦富海岸.*", "sight", "浦富海岸", 35.5904, 134.326),
        ("水木しげるロード", "sight", "水木茂之路 鬼太郎", 35.5453, 133.2285),
        ("水木しげる記念館", "sight", "水木茂紀念館 鬼太郎", 35.5464, 133.2313),
        ("(青山剛昌|コナン) ?ふるさと館|青山剛昌ふるさと館", "sight", "青山剛昌故鄉館 柯南", 35.498, 133.7618),
        ("大山寺", "temple", "大山寺", 35.391, 133.5349),
        ("とっとり花回廊", "sight", "鳥取花回廊", 35.3479, 133.425),
        ("(倉吉)?白壁土蔵群.*", "sight", "倉吉白壁土藏群 老街", 35.432, 133.824),
    ],
    "KR": [
        ("(종로 ?)?광장(전통)?시장|Gwangjang Market", "market", "廣藏市場", 37.57, 126.9995), ("남대문시장|Namdaemun Market", "market", "南大門市場", 37.5592, 126.9776), ("동대문(종합)?시장", "market", "東大門市場", 37.5705, 127.007), ("망원시장", "market", "望遠市場", 37.556, 126.906), ("통인시장", "market", "通仁市場", 37.5807, 126.97), ("노량진 ?수산(물도매)?시장", "market", "鷺梁津水產市場", 37.5152, 126.9407),
        ("(가톨릭 ?)?명동(대)?성당|Myeongdong Cathedral", "temple", "明洞聖堂 明洞教堂", 37.5633, 126.9874), ("동대문디자인플라자|DDP", "sight", "東大門設計廣場 DDP", 37.5669, 127.0095), ("경복궁|Gyeongbokgung( Palace)?", "sight", "景福宮", 37.5796, 126.977), ("창덕궁|Changdeokgung( Palace)?", "sight", "昌德宮", 37.5794, 126.991), ("창경궁", "sight", "昌慶宮", 37.5788, 126.9949), ("덕수궁", "sight", "德壽宮", 37.5658, 126.9751),
        ("북촌 ?한옥마을|Bukchon Hanok Village", "sight", "北村韓屋村", 37.5826, 126.9836), ("남산골 ?한옥마을", "sight", "南山谷韓屋村", 37.5593, 126.9942), ("(N ?|남산 ?)?서울타워|N Seoul Tower|Namsan Seoul Tower", "sight", "N首爾塔 南山塔 夜景", 37.5512, 126.9882), ("인사동( ?쌈지길)?|쌈지길", "sight", "仁寺洞 森吉街", 37.5742, 126.9857), ("청계천", "sight", "清溪川", 37.569, 126.9787), ("광화문( ?광장)?", "sight", "光化門", 37.572, 126.9769),
        ("롯데월드( ?어드벤처)?|Lotte World( Adventure)?", "sight", "樂天世界", 37.5111, 127.0982), ("서울스카이|Seoul Sky", "sight", "樂天世界塔 首爾天空 觀景台", 37.5126, 127.1026), ("별마당 ?도서관|Starfield Library", "sight", "星空圖書館", 37.51, 127.0601), ("코엑스|COEX( Mall)?", "mall", "COEX 商場", 37.5118, 127.0592), ("더현대 ?서울|The Hyundai Seoul", "mall", "現代百貨 汝矣島", 37.5259, 126.9284),
        ("국립중앙박물관", "sight", "國立中央博物館", 37.5239, 126.9804), ("전쟁기념관", "sight", "戰爭紀念館", 37.5366, 126.9771), ("서울숲", "sight", "首爾林 聖水洞", 37.5444, 127.0374), ("여의도 ?한강공원", "sight", "汝矣島漢江公園", 37.5284, 126.9329), ("조계사", "temple", "曹溪寺", 37.5739, 126.9819), ("봉은사", "temple", "奉恩寺", 37.5148, 127.0573), ("이화(동 ?)?벽화마을", "sight", "梨花洞壁畫村", 37.5778, 127.0068),
        ("월미도", "sight", "月尾島", 37.4753, 126.598), ("차이나타운|인천차이나타운", "sight", "仁川中華街", 37.4759, 126.6177), ("송월동 ?동화마을", "sight", "松月洞童話村", 37.4775, 126.6205), ("수원 ?화성(행궁)?", "sight", "水原華城", 37.282, 127.014),
        ("해운대 ?해수욕장|Haeundae Beach", "sight", "海雲台海水浴場", 35.1587, 129.1604), ("광안리 ?해수욕장|Gwangalli Beach", "sight", "廣安里海水浴場 廣安大橋", 35.1532, 129.1187), ("자갈치 ?시장|Jagalchi( Fish)? Market", "market", "札嘎其市場 札嘎其海鮮市場", 35.0967, 129.0306), ("국제시장", "market", "國際市場", 35.1015, 129.028), ("부평 ?깡통(야)?시장", "market", "富平罐頭市場 夜市", 35.1018, 129.0262),
        ("감천 ?문화마을|(Busan )?Gamcheon Culture Village", "sight", "甘川洞文化村", 35.0975, 129.0106), ("해동 ?용궁사( 대웅보전)?|Haedong Yonggungsa( Temple)?", "temple", "海東龍宮寺", 35.1883, 129.2233), ("태종대", "sight", "太宗台", 35.0535, 129.087), ("흰여울 ?문화마을", "sight", "白淺灘文化村", 35.0785, 129.045), ("범어사", "temple", "梵魚寺", 35.284, 129.0685), ("부산타워|용두산공원", "sight", "釜山塔 龍頭山公園", 35.1007, 129.0325),
        ("송도 ?해상 ?케이블카", "sight", "松島海上纜車", 35.0765, 129.0235), ("해운대 ?블루라인 ?파크", "sight", "海雲台藍線公園 膠囊列車", 35.16, 129.18), ("부산 ?엑스 ?더 ?스카이|BUSAN X the SKY", "sight", "釜山X the SKY 觀景台", 35.1604, 129.169), ("불국사", "temple", "佛國寺", 35.79, 129.332), ("석굴암", "temple", "石窟庵", 35.7949, 129.3493), ("첨성대", "sight", "瞻星台", 35.8347, 129.219), ("동궁과 ?월지", "sight", "東宮與月池 雁鴨池 夜景", 35.8348, 129.2266), ("황리단길", "sight", "皇理團路", 35.8375, 129.2095),
        ("대릉원|천마총", "sight", "大陵苑 天馬塚", 35.838, 129.2115), ("서문시장", "market", "西門市場 夜市", 35.8693, 128.5803), ("전주 ?한옥마을", "sight", "全州韓屋村", 35.8147, 127.1526), ("강릉 ?중앙시장", "market", "江陵中央市場", 37.754, 128.8985), ("안목 ?해변|강릉 ?커피거리", "sight", "安木海邊 咖啡街", 37.7715, 128.9475), ("속초 ?관광수산시장|속초 ?중앙시장", "market", "束草觀光水產市場", 38.2043, 128.5905), ("설악산.*", "sight", "雪嶽山", 38.17, 128.49),
        ("성산 ?일출봉", "sight", "城山日出峰", 33.4581, 126.9425), ("만장굴", "sight", "萬丈窟", 33.5284, 126.7716), ("동문 ?(재래|수산)?시장", "market", "東門市場 濟州", 33.5117, 126.526), ("서귀포 ?매일올레시장", "market", "西歸浦偶來市場", 33.2505, 126.5635), ("천지연 ?폭포", "sight", "天地淵瀑布", 33.2469, 126.5545), ("정방 ?폭포", "sight", "正房瀑布", 33.2449, 126.5718), ("협재 ?해(수욕장|변)", "sight", "挾才海水浴場", 33.394, 126.2396), ("함덕 ?해(수욕장|변)", "sight", "咸德海水浴場", 33.5431, 126.6693),
        ("월정리 ?해(수욕장|변)", "sight", "月汀里海邊", 33.5564, 126.7956), ("오설록 ?티 ?뮤지엄", "sight", "OSULLOC 綠茶博物館", 33.3059, 126.2895), ("카멜리아 ?힐", "sight", "山茶花之丘", 33.29, 126.368), ("우도", "sight", "牛島", 33.503, 126.952), ("에코랜드( ?테마파크)?", "sight", "Ecoland 生態樂園", 33.456, 126.6685), ("아쿠아플라넷 ?제주", "sight", "濟州水族館", 33.4326, 126.928),
        # 麗水、順天、浦項、安東（2026-12-24）
        ("오동도", "sight", "梧桐島 麗水", 34.7449, 127.7661),
        ("(여수 ?)?향일암", "temple", "向日庵", 34.5916, 127.8039),
        ("여수 ?해상 ?케이블카.*", "sight", "麗水海上纜車", 34.731, 127.7425),
        ("(여수 ?)?이순신 ?광장", "sight", "李舜臣廣場", 34.7386, 127.7361),
        ("(여수 ?)?진남관", "sight", "鎮南館", 34.7419, 127.7367),
        ("아쿠아플라넷 ?여수.*", "sight", "麗水水族館", 34.7475, 127.749),
        ("(여수 ?)?낭만포차.*거리", "market", "浪漫布帳馬車街 麗水", 34.73631, 127.74918),
        ("순천만 ?국가 ?정원", "sight", "順天灣國家庭園", 34.929, 127.509),
        ("순천만 ?습지", "sight", "順天灣濕地", 34.8857, 127.5093),
        ("(순천 ?)?낙안 ?읍성.*", "sight", "樂安邑城", 34.9061, 127.3358),
        ("호미곶( ?해맞이 ?광장)?", "sight", "虎尾串 日出廣場", 36.0768, 129.5668),
        ("(포항 ?|환호공원 ?)?스페이스 ?워크|Space ?Walk", "sight", "太空步道 Space Walk 浦項", 36.06511, 129.39044),
        ("(포항 ?)?죽도 ?시장", "market", "竹島市場 浦項", 36.036, 129.3655),
        ("(포항 ?)?영일대 ?해수욕장", "sight", "迎日台海水浴場", 36.0561, 129.378),
        ("구룡포 ?일본인 ?가옥 ?거리|구룡포근대문화역사거리", "sight", "九龍浦日本人家屋街 山茶花開時", 35.9903, 129.5605),
        ("보경사", "temple", "寶鏡寺 內延山", 36.251, 129.319),
        ("(안동 ?)?하회 ?마을", "sight", "河回村 安東", 36.5381, 128.5206),
        ("병산 ?서원", "sight", "屏山書院", 36.5403, 128.5528),
        ("도산 ?서원", "sight", "陶山書院", 36.7272, 128.8433),
        ("(안동 ?)?월영교", "sight", "月映橋", 36.577, 128.7606),
        ("(안동 ?)?봉정사", "temple", "鳳停寺", 36.6533, 128.662),
        ("안동 ?구 ?시장|안동 ?찜닭 ?골목", "market", "安東舊市場 安東燉雞街", 36.5655, 128.73),
    ],
}
FAMOUS.update(asia.FAMOUS)
FAMOUS.update(europe.FAMOUS)
FAMOUS = {k: [*v, *called.SIGHTS.get(k, []), *cities.CITIES.get(k, []), *trips.CITIES.get(k, []), *near.CITIES.get(k, []), *far.CITIES.get(k, []), *prayer.CITIES.get(k, []), *prayer.PARKS.get(k, []), *brands.LANDMARKS.get(k, [])] for k, v in FAMOUS.items()}
# 來源的座標差了一公里左右（拿 OpenStreetMap 核對過），用上面表的。
FAMOUS_ROWS = FAMOUS
PINNED = {"夫婦岩 二見興玉神社", "白絲瀑布", "竹島市場 浦項", "南園島觀景台 南園島 觀景台", "七岩海灘 七岩 海灘",
          "大王山葵農場 大王芥末農場 山葵 芥末 水車小屋 黑澤明"}
# 重點商場的座標是店裡各家店的中間點，比來源那一筆可靠（來源的六本木之丘、中央世界差了一公里多）。
PINNED |= {row[2] for rows in brands.LANDMARKS.values() for row in rows}
SOURCES = {k: [v[0] for v in places] for k, places in FAMOUS.items()}
FAMOUS = {k: [(re.compile(f"(?:{a})(?: ?[(（].*|, .*| ?[-–]? ?[\u0e80-\u0eff\u1780-\u17ff].*)?"), (kind, words, lat, lon)) for a, kind, words, lat, lon in v] for k, v in FAMOUS.items()}
# 店名裡的地名：打「弘大 咖啡」「心齋橋」也找得到（日文漢字由 KANJI 換）。
AREAS = [("홍대", "弘大"), ("명동", "明洞"), ("강남", "江南"), ("이태원", "梨泰院"), ("성수", "聖水"), ("동대문", "東大門"), ("남대문", "南大門"), ("인사동", "仁寺洞"), ("신촌", "新村"), ("이대", "梨大"), ("연남", "延南洞"), ("익선동", "益善洞"), ("북촌", "北村"),
         ("서촌", "西村"), ("삼청", "三清洞"), ("압구정", "狎鷗亭"), ("가로수길", "林蔭道 新沙洞"), ("신사", "新沙"), ("잠실", "蠶室"), ("종로", "鐘路"), ("을지로", "乙支路"), ("여의도", "汝矣島"), ("건대", "建大"), ("해운대", "海雲台"), ("광안리", "廣安里"), ("서면", "西面"), ("남포", "南浦洞"),
         ("전포", "田浦"), ("경주", "慶州"), ("여수", "麗水"), ("순천", "順天"), ("포항", "浦項"), ("안동", "安東"), ("제주", "濟州"), ("서귀포", "西歸浦"), ("성산", "城山"), ("애월", "涯月"), ("전주", "全州"), ("춘천", "春川"), ("부산", "釜山"), ("서울", "首爾")]


def local_name(pattern, chinese, country):
    """來源沒有時顯示的名字：表上第一個寫法，去掉可有可無的部分。"""
    name = re.sub(r"\([^()]*\)\?| \?|\?|\.\*", "", re.match(r"(?:\([^()]*\)|[^|])*", pattern).group())
    if re.search(r"[()|\[\]\\]|\.(?! )", name):
        return chinese
    return f"{name}（{chinese}）" if country == "KR" else name


def famous(name, path, country, lat, lon):
    if set(path[:1]) & {"food_and_drink", "lodging", "travel_and_transportation", "education"} and country == "JP" or path[:1] == ["lodging"] or "parking" in path:
        return None
    # 同名的挑最近的；離三十公里以上是別的城市剛好同名（每個城市都有「市集廣場」「中央市場」），照一般的規則看。吃的和商店有分店，離一公里半以上就當分店。
    place = min((place for pattern, place in FAMOUS[country] if pattern.fullmatch(name)), key=lambda p: meters((0, lat, lon), (0, p[2], p[3])), default=None)
    if place and meters((0, lat, lon), (0, place[2], place[3])) > (1500 if place[0] in FOOD or place[0] == "gift" else 30_000):
        return None
    # 羅浮宮旁邊也有叫 Le Louvre 的餐廳。
    return None if place and country in europe.COUNTRIES and (path[:1] == ["travel_and_transportation"] or place[0] == "sight" and path[:1] in (["food_and_drink"], ["services_and_business"], ["shopping"])) else place


def meters(a, b):
    return math.hypot((a[1] - b[1]) * 111_000, (a[2] - b[2]) * 111_000 * math.cos(math.radians(a[1])))


def clean_name(name):
    name = re.sub(r"\s+", " ", name or "").strip()
    name = re.sub(r"\s*[-|｜/]\s*(公式|公式サイト|공식).*$", "", name)
    return "" if len(name) < 2 or len(name) > 50 or re.fullmatch(r"[\d\W]+", name) else name


HOTEL_SURE = re.compile(r"\b(hotel|hostel|resort|inn|motel|guest ?house|backpackers|aparthotel|h[ôo]tel|suites by|hyatt|hilton|marriott|sheraton|westin|ibis|novotel|mercure|citadines|mgallery|tribute portfolio|(luxury|autograph|trademark|unbound|curio|tapestry) collection)\b|호텔|ホテル|โรงแรม|รีสอร์ท|khách sạn", re.I)
NOT_HOTEL_SURE = re.compile(r"gmbh|betrieb|gastronomie|fisioterap|phase ?\d|subdivi|\bvillage,|arbeiter|clinica|école|ecole|closed|gesellschaft|\b(llc|snc|srl|sas|inc|corp|ltd|dba|e\.? ?v)\b|holdings|universit|student|anziani|\btel\b|street|\b(lot|blk|barangay|brgy)\b|dorm|clinic|clínica|klinik|floor|reception|boardroom|bank|training|school|escola|luggage|storage|restrauant|corporation|computer|bordell|stunden|hodinov|parken|car ?park|rentenberater|management|sale|swimming|standard twin|bedroom|\bapartment in\b|international center|reservi|preisver|presiver|seemann|test hotel|wedding|staff|\bjobs?\b|tuyển|cho thuê|sang nhượng", re.I)


def hotel_name(raw):
    """名字超過 50 字的飯店：先砍掉後面的介紹，砍不了的 66 字以內照收（「Hilton Garden Inn Kuala Lumpur Jalan Tuanku Abdul Rahman North」）。"""
    raw = re.sub(r"\s+", " ", raw or "").strip()
    if len(raw) <= 50 or not HOTEL_SURE.search(raw) or NOT_HOTEL_SURE.search(raw):
        return ""
    first = re.split(r"\s*[|｜•–—(（【\[]\s*|\s+-\s+|,\s| managed by | near | formerly ", raw)[0].strip(" -")
    if len(first) < 6 or not (HOTEL_SURE.search(first) or re.search("collection|marriott|hyatt|hilton|tribute", raw, re.I)):
        first = raw
    return first if len(first) <= 66 else ""


def food_name(raw):
    """clean_name 不收、但其實是正常的吃的店：一個漢字的店名（藁、澤）；後面接一長串介紹的，只留前面的店名。"""
    raw = re.sub(r"\s+", " ", raw or "").strip()
    if re.fullmatch("[一-龥가-힣]", raw):
        return raw
    if len(raw) <= 50:
        return ""
    if re.search(r"\b(llc|inc|dba|insurance|consulting|designs|head office)\b|株式会社|有限会社|주식회사|บริษัท|công ty", raw, re.I):
        return ""
    first = re.split(r"\s*[|｜/／•–—:：(（【\[]\s*|\s+-\s+|,\s", raw)[0].strip(" -\"'")
    return first if len(first) >= 3 and clean_name(first) else ""


def clean_address(raw, country=""):
    text = re.sub(r"\s+", " ", raw.get("freeform") or "").strip()
    text = re.sub(r"^(KR|JP|동 KR|日本、?)\s*", "", text)
    text = re.sub(r"\s*(エリア|地区): .*$", "", text)
    place = (raw.get("locality") or "").strip()
    if country in WEST_AND_ASIA:
        return (f"{text}, {place}" if text and place and place.lower() not in text.lower() and not re.search("[一-龥]", text) else text or place)[:70].strip(" ,")
    if place and place not in text and not re.match(r".{2,3}[都道府県]|서울|부산|대구|인천|제주|경북|경상", text):
        text = f"{place}{'' if re.search('[ぁ-んァ-ヶ一-龥]$', place) and not re.match('[A-Za-z]', text) else ' '}{text}"
    return text.strip()[:60].strip()


def clean_phone(phone, country):
    digits = re.sub(r"\D", "", phone or "")
    if country in europe.COUNTRIES:
        return europe.clean_phone(digits, country)
    if country in WEST_AND_ASIA:
        code = asia.CALLING[country]
        local = digits[len(code):].lstrip("0")
        if country in ("GU", "PW", "MV"):   # 七碼
            return f"+{code[:1]} {code[1:]}-{local[:3]}-{local[3:]}" if country == "GU" and digits.startswith(code) and len(local) == 7 else \
                f"+{code} {local[:3]}-{local[3:]}" if digits.startswith(code) and len(local) == 7 else ""
        if country == "ID":   # 手機 812-xxxx-xxxx、市話 361-xxxxxx
            return f"+{code} {local[:3]}-{local[3:-4]}-{local[-4:]}" if digits.startswith(code) and 9 <= len(local) <= 12 else ""
        if country == "KH":   # 12-345-678、12-345-6789
            return f"+{code} {local[:2]}-{local[2:5]}-{local[5:]}" if digits.startswith(code) and 8 <= len(local) <= 9 else ""
        if not digits.startswith(code) or not 8 <= len(local) <= 10:
            return ""
        return f"+{code} {local[:-4]}-{local[-4:]}" if len(local) == 8 else f"+{code} {local[:2]}-{local[2:-4]}-{local[-4:]}"
    code = {"JP": "81", "KR": "82"}[country]
    if not digits.startswith(code):
        return ""
    local = digits[2:].lstrip("0")
    if not 8 <= len(local) <= 10:
        return ""
    # 台灣的手機要直接打得通，所以留國碼。
    area = 1 if local[0] in ("36" if country == "JP" else "2") and len(local) <= 9 else 2
    return f"+{code} {local[:area]}-{local[area:-4]}-{local[-4:]}"


HOTEL_BRANDS = [(re.compile(a, re.I), b.split()) for a, b in [*brands.HOTELS, *brands.STAYS]]


SMALL_COUNTRIES = {"JP", "KR", *asia.COUNTRIES} - {"GU"}   # 關島是美國
REALLY_AMERICAN = re.compile(brands.REALLY_AMERICAN, re.I)
NOT_EATERY = {k: re.compile(v, re.I) for k, v in brands.NOT_EATERY.items()}
EATERY = re.compile(brands.EATERY, re.I)


def keywords(name, path, names, country, is_food):
    """（中文關鍵字, 看店名就知道賣什麼的那一個）。"""
    found, first = [], ""
    for pattern, words in (FOOD_WORDS if is_food else PLACE_WORDS)[country]:
        if pattern.search(name):
            first = first or words.split()[0]
            found += words.split()
    table = {**CATEGORY_WORDS, **europe.CATEGORIES} if country in europe.COUNTRIES else CATEGORY_WORDS
    if country in ("US", "CA", "GB", "AU", "NZ"):   # 英語國家的 deli 是賣三明治的熟食店，不是火腿起司專賣
        table = {**table, "delicatessen": "熟食 三明治"}
    for category in reversed(path):
        if category in table:
            found += table[category].split()
            break
    if country not in europe.COUNTRIES and path and path[-1] not in CATEGORY_WORDS:   # 墨西哥菜、西班牙菜這種亞洲的表沒有的
        small = brands.SMALL_EATERY.get(path[-1]) if country in SMALL_COUNTRIES and not REALLY_AMERICAN.search(name) else None
        found += (small or europe.CATEGORIES.get(path[-1], "")).split()
    traditional = name.translate(KANJI) if country == "JP" else name.translate(asia.TRADITIONAL) if country in WEST_AND_ASIA else ""
    if traditional and traditional != name:
        found.append(traditional)
    found += [v for k, v in names.items() if k in ("zh", "zh-Hant", "zh-TW", "en") and v]
    return list(dict.fromkeys(w for w in found if w and w not in name)), first


def same_things(words, name, country):
    """同一種東西的其他叫法。"""
    extra = [w for table in (more.SAME["ALL"], more.SAME.get(country, {})) for k, v in table.items() if k in words or k in name for w in v.split()]
    return words + [w for w in dict.fromkeys(extra) if w not in words and w not in name]


LESSONS = re.compile(r"(?<=surf) (school|camp|academy|lessons?|training)|(?<=dive) (school|academy|training)", re.I)   # 衝浪學校是給遊客去的


NATURE = [(a, re.compile(b, re.I), c, d.split()) for a, b, c, d in more.NATURE]
NOT_NATURE = re.compile(more.NOT_NATURE, re.I)
# 比「是不是同一個地方」時拿掉的字：「Patong Beach, Phuket」＝「Patong Beach」。
NATURE_CORE = re.compile(r"[（(].*?[)）]|[,，–-].*$|\b(the|beach|park|trail(head)?|walk|track|falls?|waterfalls?|public|pier|wharf|jetty|cable ?car|ropeway|station|terminal|lookout|viewpoint|pantai|hawaii|oahu|phuket|bali|sydney)\b|海水浴場|ビーチ|海灘|沙灘|泳灘|해수욕장|해변|ロープウ[ェエ][イー]|케이블카|纜車站?|หาด|\W", re.I)


ELSEWHERE = {k: re.compile(v, re.I) for k, v in more.NATURE_ELSEWHERE.items()}


INLAND = [(6.95, 100.40, 7.05, 100.55), (16.95, 99.65, 17.05, 99.85), (47.50, 12.80, 47.70, 13.05), (45.80, 6.80, 46.00, 7.00), (43.90, 4.75, 44.00, 4.90), (45.40, 10.90, 45.50, 11.05), (43.25, 11.25, 43.35, 11.40), (44.45, 11.25, 44.55, 11.40), (37.85, -4.85, 37.95, -4.70), (36.70, -5.20, 36.80, -5.10), (39.65, 21.60, 39.75, 21.70), (37.45, -119.75, 37.80, -119.50), (37.15, -113.05, 37.30, -112.90), (29.90, -90.15, 30.00, -90.00),   # 國王湖、霞慕尼、亞維儂、維洛納、西恩納、波隆那、哥多華、隆達、梅特歐拉、優勝美地、錫安、紐奧良（最前面是合艾、素可泰）
          (34.35, -118.65, 34.45, -118.50), (51.05, -1.90, 51.20, -1.75), (51.70, -2.00, 52.10, -1.60), (53.90, -1.20, 54.00, -1.00), (37.75, 29.00, 38.00, 29.20),   # 巨石陣、科茲窩、約克、棉堡
          (40.35, -3.80, 40.55, -3.55), (39.80, -4.05, 39.90, -3.95), (37.30, -6.05, 37.45, -5.90), (37.10, -3.65, 37.25, -3.55),   # 馬德里、托雷多、塞維亞、格拉納達
          (53.40, -2.35, 53.55, -2.15), (28.30, -81.65, 28.65, -81.30), (50.75, 4.25, 50.95, 4.50)]   # 曼徹斯特、奧蘭多、布魯塞爾


def nature_words(path, name, confidence, row, country):
    """海灘、瀑布、步道、纜車的中文關鍵字；不是就空的。"""
    if len(name) > 40 or NOT_NATURE.search(name) or path[:1] in (["food_and_drink"], ["lodging"], ["shopping"], ["education"], ["health_care"]):
        return []
    if any(k != country and v.search(name) for k, v in ELSEWHERE.items()):
        return []
    if country in more.CITY_BEACH and re.search(more.CITY_BEACH[country], name, re.I):
        return []
    lat, lon = row["bbox"]["ymin"], row["bbox"]["xmin"]
    if any(n in name.lower() and meters((0, lat, lon), (0, y, x)) > 12000 for n, y, x in more.FAR_BEACHES):
        return []
    for wanted, pattern, least, words in NATURE:
        if confidence >= least and (wanted is None or (path and path[-1] in wanted)) and pattern.search(name) and len(re.sub(r"\W", "", pattern.sub("", name))) >= 2:
            if "海灘" in words and any(s <= lat < n and w <= lon < e for s, w, n, e in INLAND) or "洞穴" in words and country == "FR" and not re.search("grotte", name, re.I):
                return []   # 不靠海的城市：海灘都是打卡打錯地方；法文的 cave 是酒窖
            return words
    return []


def local_store(path, name, confidence, country):
    """共用規則沒收到的店：只有這一國才套用的，和名字準、門檻可以低一點的；不是就空的。"""
    if not path or path[0] in ("food_and_drink", "lodging", "education") or len(name) > 45 or COMPANY.search(name):
        return []
    for wanted, good, bad, least, words in LOCAL_STORES.get(country, []):
        if (wanted is None or path[-1] in wanted) and confidence >= least and good.search(name) and not bad.search(name):
            return words
    good, bad, _, words = SHARED_PATHS.get(path[-1]) or (country not in europe.COUNTRIES and ASIA_PATHS.get(path[-1])) or (None, None, 0, [""])
    return words if words[0] in more.EASY and confidence >= more.EASY_LEAST and good.search(name) and not bad.search(name) and not NOT_EASY.search(name) else []


def store_words(path, name, confidence, country):
    """優衣庫、按摩、換錢這種店的中文關鍵字；不是就空的。"""
    table = SHARED_PATHS if country in europe.COUNTRIES else {**SHARED_PATHS, **ASIA_PATHS}
    if path and path[-1] in table and len(name) <= 45 and not COMPANY.search(name):
        good, bad, least, words = table[path[-1]]
        if confidence >= least and good.search(name) and not bad.search(name):
            return words + [w for pattern, b in STORES[country] if pattern.search(name) for w in b.split() if w not in words]
    if path[:1] in (["food_and_drink"], ["lodging"], ["education"]) or len(name) > 45 or NOT_STORES.search(LESSONS.sub("", name)):
        return []
    found = [b.split() for pattern, b in STORES[country] if pattern.search(name)]
    if not found or confidence < more.SURE.get(found[0][0], 0.75):
        return []
    found = list(dict.fromkeys(w for words in found for w in words))
    return found if country not in europe.STORE_OK or europe.STORE_OK[country](path, name, found) else []


def asia_sight_words(path, name, confidence, row, country):
    """原本沒收到的設施（亞洲：博物館、動物園、樂園、草莓園；歐美：劇院、溜冰場、遊船）；不是就空的。"""
    west = country in europe.COUNTRIES
    if path and len(name) <= 40 and not any(k != country and v.search(name) for k, v in ELSEWHERE.items()):
        for wanted, good, bad, least, words in FACILITIES:
            if path[-1] in wanted and confidence >= least and good.search(name) and not bad.search(name) and len(re.sub(r"\W", "", good.sub("", name))) >= 2:
                return words
    if not path or len(name) > 40 or (NOT_WEST_SIGHTS if west else NOT_ASIA_SIGHTS).search(name) or not ((row["addresses"] or [{}])[0] or {}).get("freeform"):
        return []
    if any(k != country and v.search(name) for k, v in ELSEWHERE.items()):
        return []
    for wanted, pattern, least, words in WEST_SIGHTS if west else ASIA_SIGHTS:
        if path[-1] in wanted and confidence >= least and pattern.search(name) and len(re.sub(r"\W", "", pattern.sub("", name))) >= 2:
            return words
    if confidence >= SURE:
        if west:
            return next((words for wanted, good, words in WEST_SURE if path[-1] in wanted and good.search(name) and not NOT_WEST_SURE.search(name)), "").split()
        if not NOT_SURE_SIGHTS.search(name):
            return next((words for wanted, words in SURE_SIGHTS if path[-1] in wanted), "").split()
    return []


# 飯店名字後面接的「& Spa」「and Restaurant」：是飯店附的，不是 SPA 或餐廳。
HOTEL_EXTRAS = re.compile(r"\b(hotels?|resorts?|residences?|villas?|hostel|boutique|inn|suites?|lodge|guest ?house|palace)\b([^&+|@,]{0,25}?) ?(&|\+|,|\band\b) ?(day |wellness |pool |rooftop |luxury |serviced? )*(spa|bar|restaurant|lounge|caf[eé]|apart(ment|hotel)?|conference|convention|event)s?\b.*$", re.I)
# 「Oakwood Serviced Apartments」訂房網訂得到，當飯店。
SERVICED = re.compile(r"\bservice[d]? (apartment|residence|suite)s?\b", re.I)
# 來源很確定（0.97 以上）的購物中心、景點設施，名字不必有「Mall」「Museum」（2026-12-29 清查：新加坡花穹、雲霧林、杜莎夫人蠟像館都漏了）。
SURE = 0.97
SURE_MALL = re.compile(r"\b(plaza|square|mall|outlets?|market ?place|arcade|shopping|shoppes|complex|kompleks|passage|pasáž|gaisano|robinson'?s|starmall|sunway|parade|promenade)\b|\b(cent(er|re)|walk|point|quay|isle)$|townmall|winkelcentrum|einkaufs|지하상가|쇼핑|아울렛|몰$", re.I)
NOT_SURE_MALL = re.compile(r"medical|adult|car ?park|personal|flight cent|footasylum|\bcoles\b|拱北|street|market$|event|\bltd\b|recreation|business|fitness|service|parking|salon|store\b|shop\b|office|residen|tower|school|church|hospital|clinic|pharma|건강|웨딩|parco giochi|training|learning|community|computer|sports?\b|playground|wedding|dugun|piazza|station|genel|merkez", re.I)
SURE_SIGHTS = [
    ({"museum", "history_museum", "science_museum", "military_museum", "childrens_museum"}, "博物館 展覽館"), ({"art_museum"}, "美術館"),
    ({"aquarium"}, "水族館 親子"), ({"zoo"}, "動物園 親子"), ({"amusement_park", "theme_park"}, "樂園 遊樂園 親子"),
    ({"botanical_garden"}, "植物園 花園"), ({"national_park"}, "國家公園 自然"), ({"observatory"}, "觀景台"), ({"palace", "castle"}, "宮殿 城堡"),
]
NOT_SURE_SIGHTS = re.compile(r"tailor|図書館|동물병원|病院|児童|マリーナ|駐輪|展示場|ゴルフ|ドライブウ|研究所|薬膳|学院|データバンク|食肉|フラワーチャイルド|フィットネス|カラオケ|ボウリング|ゲームセンター|バッティング|도서관|どうぶつ|防災|promenade|パーキング|発電所|センター$|専用|アトリエ$|事業|スタジオ|サロン|中醫|錦鯉|科技園|luxe|collection$|aquatic|akuatar|aquascape|pets?\b|\bvr\b|playground|play ?centre|kid|키즈|archive|association|surf|bungalow|resto|lounge|\bcentre$|\bcenter$|สำนัก|ที่ทำการ|menara|\bclub\b|\bmall\b|studio|training|house$|toko|vintage|custom|연수|교회|웨딩|(earth|hong kong|astronomical) observatory|galaxy cc|conservation|geria|wisma|exhibition gallery", re.I)
WEST_SURE = [
    ({"national_park"}, re.compile(r"national park|rain ?forest|regional park|headland", re.I), "國家公園 自然 步道"),
    ({"botanical_garden"}, re.compile(r"gardens?$|\bjard[ií]n|jardins|giardin|botan|conservatory|(palm|temperate) house", re.I), "花園 植物園"),
    ({"museum", "history_museum", "art_museum", "science_museum"}, re.compile(r"\b(house|cottage|homestead|heritage|historic|galler(y|ies)|collection|memorial|observatory|gaol|farmhouse|courtauld|shipyards?)\b|\bmu[sz][eé]|muz[ei]|sammlung|schatzkammer|m[ée]morial|fundaci|fondation|fondazione|centrale montemartini|leonardo3|micropia|ripley|tussaud", re.I), "博物館 展覽館"),
    ({"observatory"}, re.compile(r"observator|sternwarte|hv[eě]zd[aá]rna|planet", re.I), "天文台"),
    ({"zoo"}, re.compile(r"\bzoo|reptil|bird kingdom|wildlife", re.I), "動物園 親子"),
]
NOT_WEST_SURE = re.compile(r"prodejn|selfie|our house|vibrator|carpet|blue plaque|paris|monet|society|stichting|foundation trust|\bltd|\bshop|winkel|banquet|service|galerie |musuem|louvre|lauvre|versal|chambord|orsay|academ|school|library|knihovn|design|community|student|office|god's|child|catedral|basili|spain|francia|cathedral", re.I)



def kind_of(path, name, confidence, country):
    if path[:1] == ["food_and_drink"]:
        plain = SOFT.sub(" ", name) if FOODISH.search(SOFT.sub(" ", name)) else name
        if NOT_FOOD.search(plain) or (country in WEST_AND_ASIA and LOCAL_NOT_FOOD[country].search(plain)) or SKIP_FOOD_PATHS & set(path) \
                or ("food_truck_stand" in path and (country in TRUCK_COUNTRIES or TRUCKS.search(name) or CONVENIENCE.search(name))):
            return None
        if country in NOT_EATERY and NOT_EATERY[country].search(name.strip()) and not EATERY.search(name):
            return None
        if "bakery" in path:
            return "bakery"
        if "sake_bar" in path:
            return "food"   # 居酒屋
        if "alcoholic_beverage_venue" in path or "bar" in path or "gastropub" in path or "pub" in path:
            return "bar"
        return "cafe" if {"coffee_shop", "cafe", "tea_room", "bubble_tea_shop", "smoothie_juice_bar", "non_alcoholic_beverage_venue"} & set(path) else "food"
    if path[:1] == ["lodging"] and country in WEST_AND_ASIA:
        if country in asia.COUNTRIES and confidence >= 0.9:
            name = SERVICED.sub("Suites", name)
        name = HOTEL_EXTRAS.sub(r"\1\2", name)
    if country in WEST_AND_ASIA:
        if LOCAL_NOT_PLACES[country].search(name) or len(name) > 45 and not (path[:1] == ["lodging"] and HOTEL_SURE.search(name) and not NOT_HOTEL_SURE.search(name)):
            return None
    elif NOT_PLACES.search(name):
        return None
    for kind, paths, words in OTHERS[country]:
        if paths & set(path) and words.search(name):
            return kind if country not in WEST_AND_ASIA or confidence >= CONFIDENCE[country].get(kind, 0.75) else None
    if {"hotel", "bed_and_breakfast", "hostel", "resort", "ryokan"} & set(path) and path[0] == "lodging" and confidence >= 0.85 \
            and not (country in WEST_AND_ASIA and asia.NOT_HOTEL.search(name)):
        return "hotel"
    if path and path[-1] == "shopping_mall" and confidence >= SURE and len(name) <= 40 and SURE_MALL.search(name) and not NOT_SURE_MALL.search(name) and not ADULT.search(name):
        return "mall"
    return None


# 社區小公園、小神社太多；這些字要是有名的（來源標成觀光景點、有外文名字、很確定）才收。
MINOR = re.compile("公園|神社|稲荷|地蔵|寺|院$|の湯|湯$|島$|山$|공원|사$|광장|거리|[도섬]$|정원")


HINTS = {"temple": "寺廟", "market": "市場"}


def is_minor(name, path, common, confidence):
    return bool(MINOR.search(name)) and confidence < 0.97 and not common and "tourist_attraction" not in path


def without_branches(found, country):
    """「Splash - Marina Mall」「Lids Mall of Berlin」是商場（市場）裡的店：附近有名字更短、包在它裡面的，就改成商店，不當商場。
    同一個商場登記了好幾次、位置差一兩公里的，留最可靠的。"""
    if country not in europe.COUNTRIES:
        return found
    flat = lambda shop: re.sub(r"\W|^the ", "", shop[0].lower())
    big = [(flat(s), s) for _, s in found if s[3] in ("mall", "market")]
    big += [(flat([n]), (n, lat, lon)) for names, kind, _, lat, lon in cities.CITIES.get(country, []) if kind in ("mall", "market") for n in names.split("|")]   # 別的寫法
    big = [(n, s) for n, s in big if len(n) >= 5]
    result, malls = [], []
    for score, shop in sorted(found, key=lambda f: -f[0]):
        if shop[3] in ("mall", "market") and (country in europe.STRICT_MALLS or europe.new_city(*shop[1:3])):
            name = flat(shop)
            if shop[3] == "mall" and len(name) >= 8:
                if any(n == name and meters(shop, m) < 2000 for n, m in malls):
                    continue
                malls.append((name, shop))
            if any(name.find(n) >= 2 and meters(shop, o) < (4000 if len(n) >= 8 else 1000) for n, o in big) \
                    and not re.match(r"centro ?comercial|centre ?commercial|shopping|westfield|mercado|dubai|.{0,14}(kauppa|bevás)", name):
                shop[3] = "gift"
                shop[7] = " ".join(w for w in shop[7].split() if w not in ("購物中心", "商場", "百貨", "市場", "市集"))
        result.append((score, shop))
    return result


BAR_NAME = re.compile(r"\bbars?\b|\bpubs?\b|kneipe|(?<!メン)バー(?![ガグベズ])|スナック|펍|[a-z]bar$", re.I)
KIOSK = re.compile(r"\bb[üu]f[eé]", re.I)


def evenly(group):
    """分數高的在前；同分的每個小街區（約 200 公尺）輪流拿，不然超過上限時會把整片街區切掉（霞關、大阪生野）。"""
    turn, result = collections.Counter(), []
    for score, shop in sorted(group, key=lambda g: -g[0]):
        block = round(score, 2), math.floor(shop[1] * 500), math.floor(shop[2] * 500)
        turn[block] += 1
        result.append((-round(score, 2), turn[block], score, shop))
    return [(score, shop) for _, _, score, shop in sorted(result, key=lambda r: r[:2])]


def shops(rows, country, cuisines, box):
    """整理好的店 [店名, 緯度, 經度, 種類, 電話, 地址, 料理類型, 關鍵字]；一格太多家時挑可靠的。"""
    found, stores, seen, nearest = [], [], collections.defaultdict(list), {}
    # 柬埔寨很多店查不到地址，來源就全部放在市中心或巴戎寺同一點：位置是錯的，不收。
    spot = lambda row: (round(row["bbox"]["ymin"], 4), round(row["bbox"]["xmin"], 4))
    piled = {p for p, n in collections.Counter(map(spot, rows)).items() if n >= 20} if country == "KH" else ()
    is_small = needs.small(rows)
    for row in sorted(rows, key=lambda r: -(r["confidence"] or 0)):
        confidence = row["confidence"] or 0
        address = (row["addresses"] or [{}])[0] or {}
        if confidence < 0.5 or "closed" in (row["operating_status"] or "") or address.get("country") not in (None, country, {"IT": "VA", "FR": "MC"}.get(country, country)):
            continue
        confidence = min(1, confidence + LENIENT.get(country, 0))
        path = (row["taxonomy"] or {}).get("hierarchy") or []
        names = row["names"] or {}
        name = clean_name(names.get("primary")) or (food_name(names.get("primary")) if path[:1] == ["food_and_drink"] else hotel_name(names.get("primary")) if path[:1] == ["lodging"] and confidence >= 0.9 else "")
        known = name and famous(name, path, country, row["bbox"]["ymin"], row["bbox"]["xmin"])
        kind = known[0] if known else name and kind_of(path, name, confidence, country)
        store = store_words(path, name, confidence, country) if name and not known and kind not in FOOD else []
        store = store or (local_store(path, name, confidence, country) if name and not known and not kind else [])
        nature = nature_words(path, name, confidence, row, country) if name and not known and not store and kind not in FOOD and kind != "hotel" else []
        if name and not known and not store and not nature and not kind:
            nature = asia_sight_words(path, name, confidence, row, country)
        if name and not known and not store and not nature and not kind:
            store = fun.words(path, name, confidence, country)
        needed = False
        if name and not known and not store and not nature and not kind:
            store = needs.words(path, name, confidence, country, is_small)
            needed = bool(store)
            if store[:1] == ["博物館"]:   # 是景點，不是店
                nature = store
        store = store or nature
        if country in CANNABIS and CANNABIS[country].search(name) and not re.search(r"hotel|hostel", name, re.I):
            continue
        if store and store[0] not in ("博物館", "美術館") and ADULT.search(name):
            continue
        only_store = bool(store) and (bool(nature) or not kind)
        kind = "sight" if nature else kind or (store and "gift")
        if not kind or (confidence < MIN_CONFIDENCE and not known and not needed):
            continue
        if not known and spot(row) in piled:
            continue
        if not known and kind == "sight" and country in europe.COUNTRIES and europe.fake_sight(name, country, row["bbox"]["ymin"], row["bbox"]["xmin"]):
            continue
        common = dict(names.get("common") or [])
        if not known and not nature and kind in ("sight", "temple") and (is_minor(name, path, common, confidence) or re.search("丁目|児童|어린이|근린|소공원", name)):
            continue
        if known:
            away = meters((0, row["bbox"]["ymin"], row["bbox"]["xmin"]), (0, known[2], known[3]))
            # 歐洲的景點很密，離太遠的是別家冒名（夏樂宮的「La Tour Eiffel」），沒有對的就照表補。
            if away > (500 if kind == "sight" and country in europe.COUNTRIES else 1500):
                continue
        # 假打卡多半沒地址或可信度低。
        if not known and not nature and kind in ("sight", "temple", "market") and (confidence <= 0.8 or not address.get("freeform")):
            continue
        words, first = keywords(name, path, common, country, kind in FOOD)
        if store:
            if only_store:   # 「Dive Center」的 Center 不是購物中心
                words = [w for w in words if w not in ("購物中心", "商場", "百貨")]
            words, first = list(dict.fromkeys([w for w in store if w not in name] + words)), store[0]
        if known:
            words = list(dict.fromkeys(known[1].split() + words))
        if country == "KR":
            words += [w for korean, chinese in AREAS if korean in name for w in chinese.split()]
        phone = clean_phone((row["phones"] or [""])[0], country)
        if country == "KR" and re.search("[가-힣]", name) and not re.search("[一-龥]", name):
            hint = known[1].split()[0] if known else common.get("zh") or HINTS.get(kind) or first or (common.get("en") if not re.search("[A-Za-z]", name) else "")
            if hint and len(name) + len(hint) < 40:
                name = f"{name}（{hint}）"
        if country in WEST_AND_ASIA:
            words += [w for w in asia.KIND_WORDS.get(kind, "").split() if w not in words and w not in name]
            words += [w for pattern, chinese in europe.LOCAL_AREAS.get(country) or [*asia.AREAS, *asia.LOCAL_AREAS.get(country, [])] if pattern.search(name) for w in chinese.split() if w not in words]
        # 泰文、柬埔寨文、寮文、希臘文、阿拉伯文看不懂，跟韓文一樣後面寫賣什麼。
        if country in ("TH", "KH", "LA", "GR", "AE") and not re.search("[A-Za-z一-龥]", name):
            hint = known[1].split()[0] if known else first or HINTS.get(kind, "")
            if hint and len(name) + len(hint) < 48:
                name = f"{name}（{hint}）"
        if country in ("SG", "MY") and kind == "temple" and prayer.HINDU.search(" ".join([name, *path]).lower()):
            words += [w for w in ("印度廟", "興都廟") if w not in words]
        if kind == "hotel":
            words += [w for pattern, chinese in HOTEL_BRANDS if pattern.search(name) for w in chinese if w not in words and w not in name]
            words += [w for w in ("飯店", "旅館", "住宿") if w not in words and w not in name and not re.search(r"camp|キャンプ|캠핑|露營", name, re.I)]   # 日本、韓國只寫英文名的以前沒有
        if store and kind == "gift":   # 「Prasat Keo Pharmacy」「仁川富平驛舍電影院」只是名字像廟
            words = [w for w in words if w not in ("寺廟", "佛寺")]
        if needed:   # 法國的 Casino 是連鎖超市，不是賭場
            words = [w for w in words if w not in ("賭場", "飯店", "旅館", "住宿", "神社")]
        if kind == "sight" and country in ("JP", "KR") and "博物館" not in name + "".join(words) and re.search("ミュージアム|記念館|資料館|郷土館|科学館|뮤지엄|전시관|기념관|과학관", name):
            words.append("博物館")
        # 酒吧類裡混了貴賓室、會所，店名真的寫酒吧的才補。
        if kind == "bar" and BAR_NAME.search(name) and "酒" not in name + "".join(words):
            words.append("酒吧")
        if country in ("TR", "HU") and KIOSK.search(name) and not re.search(r"a[çc][ıi]k|svéd|kínai|all you", name, re.I):   # büfe 是小吃攤，不是 buffet
            words = [w for w in words if w not in ("吃到飽", "自助餐")]
            words += [w for w in ("小吃",) if w not in words]
        words = same_things(words, name, country)
        if country in europe.TIDY:
            words = europe.TIDY[country](words, kind, name)
        cuisine = next((cuisines[p] for p in reversed(path) if p in cuisines), "") if path[:1] == ["food_and_drink"] else ""
        shop = [name, round(row["bbox"]["ymin"], 5), round(row["bbox"]["xmin"], 5), kind, phone, clean_address(address, country), cuisine, " ".join(words)]
        key = re.sub(r"\W", "", names.get("primary") or "").lower()
        if any(meters(shop, other) < (300 if kind == "hotel" and country in WEST_AND_ASIA else 80 if kind in FOOD or kind in ("gift", "hotel") else 600) for other in seen[key]):
            continue
        if nature:   # 同一片海灘的不同寫法只留可信度最高的
            core = nature[0] + (NATURE_CORE.sub("", name.lower()) or name.lower())
            if any(meters(shop, other) < 1500 for other in seen[core]):
                continue
            same = next((o for o in seen["種類" + nature[0]] if meters(shop, o) < 200), None) if nature[0] not in ("博物館", "美術館", "劇院", "音樂廳") else None
            if same:   # 「淺水灣海灘」和「Repulse Bay Beach」：留一個，另一個名字也搜得到
                same[7] = " ".join(dict.fromkeys([*same[7].split(), *name.split()]))
                continue
            seen[core].append(shop)
            seen["種類" + nature[0]].append(shop)
        seen[key].append(shop)
        if known:
            nearest[known[1]] = min(nearest.get(known[1], (away, shop)), (away, shop), key=lambda n: n[0])
            continue
        score = confidence + 0.05 * bool(phone) + 0.1 * bool(first) + 0.1 * bool(common) - 0.25 * (kind == "bar")
        (stores if only_store else found).append((score, shop, store[0]) if only_store else (score, shop))
    for pattern, (_, (kind, words, lat, lon)) in zip(SOURCES[country], FAMOUS[country]):
        if words not in nearest and box[0] <= lat < box[2] and box[1] <= lon < box[3]:
            name = local_name(pattern, words.split()[0], country)
            others = [w for p, more_words in called.PLACES.get(country, []) if re.search(p, name, re.I) for w in more_words.split()]   # 別的叫法（shops_names.py 的 PLACES）照表補的也要有
            nearest[words] = (0, [name, lat, lon, kind, "", "", "", " ".join(dict.fromkeys([*words.split(), *others]))])
    for _, _, words, lat, lon in FAMOUS_ROWS[country]:
        if words in PINNED and words in nearest:
            nearest[words][1][1:3] = [lat, lon]
    found += [(9, shop) for _, shop in nearest.values()]
    found = without_branches(found, country)
    cells = collections.defaultdict(list)
    for score, shop in found:
        cells[math.floor(shop[1] * 20 + 1e-6), math.floor(shop[2] * 20 + 1e-6), shop[3] in FOOD].append((score, shop))
    kept, each = [], collections.Counter()
    for _, shop, what in sorted(stores, key=lambda s: -s[0]):
        cell = math.floor(shop[1] * 20 + 1e-6), math.floor(shop[2] * 20 + 1e-6), what
        each[cell] += 1
        if each[cell] <= MAX_STORES:
            kept.append(shop)
    for (_, _, food), group in cells.items():
        most = MAX_FOOD if food else MAX_OTHER
        kept += [shop for _, shop in (sorted(group, key=lambda g: -g[0]) if len(group) <= most else evenly(group)[:most])]

    return kept + seasons.add(kept, country, box, meters)
