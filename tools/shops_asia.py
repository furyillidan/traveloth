"""香港、澳門、泰國、越南、新加坡、馬來西亞、菲律賓、印尼（峇里島）、關島、帛琉、柬埔寨（暹粒）的店家規則（shops_abroad.py 會併進去）。

這幾國的來源類別很亂（車行標成商場、火葬場標成公園），所以只收吃的、住宿、市場夜市、整棟的商場、藥妝伴手禮；
景點、寺廟主要靠 info/（gen_wiki.py，App 搜尋時一起列），這裡只補 FAMOUS 和很確定的寺廟。
搜不到的中文詞：各國的表加一行（店名的一部分, 中文關鍵字）。None 前面是吃的用，後面是其他地方用。
"""
import re

COUNTRIES = ("HK", "MO", "TH", "VN", "SG", "MY", "PH", "ID", "GU", "PW", "KH", "LA", "MV")

# 英文、中文店名，每一國都用。英文要整個字才算（I 不分大小寫）。
FOOD = [
    (r"\bramen\b|拉麵|拉面", "拉麵"), (r"\bsushi\b|壽司|寿司", "壽司"), (r"\bizakaya\b", "居酒屋"), (r"yakiniku|燒肉|烧肉", "燒肉 烤肉"), (r"yakitori", "串燒"), (r"tonkatsu", "炸豬排 豬排"), (r"\budon\b", "烏龍麵"), (r"\bomakase\b", "無菜單 日本料理"),
    (r"hot ?pot|steamboat|shabu|火鍋|火锅", "火鍋 涮涮鍋"), (r"dim ?sum|tim ?sum|點心|点心", "點心 港式飲茶"), (r"dumplings?\b|餃|饺", "餃子"), (r"\bbao\b|包子", "包子"), (r"congee|porridge|粥", "粥"), (r"wan ?tan|wonton|雲吞|云吞", "餛飩 雲吞麵"),
    (r"chicken rice|雞飯|鸡饭", "海南雞飯 雞飯"), (r"roast (goose|duck|meat)|燒味|烧味|燒臘|烧腊|燒鵝", "燒臘 燒鵝"), (r"bak kut teh|肉骨茶", "肉骨茶"), (r"laksa|叻沙", "叻沙"), (r"satay|沙嗲|沙爹", "沙嗲"), (r"\bcurry\b|咖喱|咖哩", "咖哩"),
    (r"nasi lemak|椰漿飯|椰浆饭", "椰漿飯"), (r"\broti\b|prata", "印度煎餅 甩餅"), (r"beef noodles?|牛肉麵|牛肉面", "牛肉麵"), (r"\bnoodles?\b|麵|面(馆|店|家)", "麵"), (r"fish ?ball|魚蛋|鱼丸|魚丸", "魚丸 魚蛋"), (r"\bfish\b|seafood|海鮮|海鲜", "海鮮"),
    (r"\bcrabs?\b|螃蟹|蟹", "螃蟹"), (r"lobster|龍蝦|龙虾", "龍蝦"), (r"oysters?\b|生蠔|蚝", "生蠔 牡蠣"), (r"\bprawn|\bshrimp|蝦|虾", "蝦"), (r"bbq|barbe(c|q)ue|燒烤|烧烤|\bgrill", "燒烤 烤肉"), (r"steak|牛扒|牛排", "牛排"),
    (r"burgers?\b|漢堡|汉堡", "漢堡"), (r"pizz(a|eria)", "披薩 比薩"), (r"pasta|spaghetti|trattoria|osteria", "義大利麵 義式"), (r"fried chicken|炸雞|炸鸡", "炸雞"), (r"sandwich|三文治|三明治", "三明治"), (r"buffet|自助餐|放題", "吃到飽 自助餐"),
    (r"vegetarian|vegan|素食|齋|斋", "素食"), (r"breakfast|brunch|早餐", "早餐 早午餐"), (r"food ?court|美食廣場|美食中心", "美食街"), (r"hawker|food cent(re|er)|熟食中心|小販中心|小贩中心", "小販中心 熟食中心 美食街"), (r"food stalls?|大排檔|大排档|dai pai dong", "大排檔 小吃"),
    (r"茶餐廳|茶餐厅|冰室|cha chaan teng", "茶餐廳 冰室"), (r"egg ?tarts?|蛋撻|蛋挞", "蛋塔 蛋撻"), (r"egg ?waffle|雞蛋仔", "雞蛋仔 甜點"), (r"desserts?|甜品|糖水", "甜點 糖水"), (r"ice ?cream|gelato|雪糕", "冰淇淋"), (r"cakes?\b|蛋糕|patisserie", "蛋糕 甜點"),
    (r"donuts?|doughnuts?", "甜甜圈"), (r"baker(y|s)|麵包|面包|餅店|饼家|餅家", "麵包"), (r"kopi ?tiam|咖啡店|coffee ?shop", "咖啡店 傳統咖啡"), (r"caf[eé]s?\b|coffee|咖啡|espresso|roaster", "咖啡 咖啡廳"), (r"milk ?tea|bubble tea|\bboba\b|奶茶|tea ?house|茶飲|tealive|gong cha|貢茶|chagee", "珍珠奶茶 手搖"),
    (r"rooftop|sky ?bar", "高空酒吧 夜景 酒吧"), (r"\bpub\b|\bbeer|brew(ery|house|ing)", "啤酒 酒吧"), (r"\bthai\b|泰國|泰国|泰式", "泰式"), (r"viet|越南", "越式"), (r"korean?\b|韓|韩", "韓式"), (r"japan(ese)?\b|日本|日式", "日式 日本料理"), (r"\bindian?\b|tandoor|印度", "印度 咖哩"),
    (r"peranakan|nyonya|nonya|娘惹", "娘惹菜"), (r"teo ?chew|潮州", "潮州菜"), (r"canton(ese)?\b|粵菜|粤菜", "粵菜"), (r"si ?chuan|szechuan|川菜|四川|麻辣|mala\b", "川菜 麻辣"), (r"portug(uese|al)|葡(國|式|萄牙)", "葡國菜 葡式"),
    (r"starbucks", "星巴克"), (r"mcdonald", "麥當勞"), (r"din tai fung|鼎泰", "鼎泰豐 小籠包"), (r"hai ?di ?lao|海底捞", "海底撈 火鍋"), (r"toast box|ya ?kun|killiney|吐司", "咖椰吐司 早餐"), (r"kaya", "咖椰吐司"),
]
PLACES = [
    (r"night ?market|夜市", "夜市"), (r"\bmarket\b|市場|市场|街市|\bpasar\b", "市場"), (r"\bmall\b|shopping|plaza|商場|商场|購物|购物|cent(er|re)\b", "購物中心 商場 百貨"), (r"outlet", "Outlet 暢貨中心"), (r"duty ?free|免稅", "免稅店"),
    (r"watsons|屈臣氏", "屈臣氏 藥妝"), (r"guardian|mannings|萬寧", "藥妝 萬寧"), (r"sa ?sa\b|莎莎", "莎莎 藥妝 美妝"), (r"donki|don don|驚安|驚安", "唐吉訶德 驚安殿堂 藥妝"), (r"eu yan sang|余仁生", "余仁生 伴手禮"), (r"bee cheng hiang|美珍香|bakkwa|肉乾|肉干", "肉乾 伴手禮"),
    (r"souvenir|手信|gift|特產|特产", "伴手禮 紀念品"), (r"big ?c\b|\blotus'?s\b(?! (hotel|spa|cafe))|lotte mart|tesco|supermarket|超市|超級市場|fairprice", "超市 大賣場 伴手禮"), (r"temple|\bwat\b|pagoda|廟|庙|寺|宮|宫", "寺廟"),
    (r"hostel|guest ?house|backpack|青年旅", "青旅 民宿 住宿"), (r"resort|度假", "度假村 住宿"), (r"hotel|\binn\b|suites?|residence|酒店|旅館|賓館|宾馆", "飯店 旅館 住宿"),
]
THAI = [
    ("ก๋วยเตี๋ยวเรือ", "船麵"), ("เย็นตาโฟ", "釀豆腐麵 紅湯粉"), ("ราดหน้า", "燴河粉"), ("ผัดไท", "泰式炒河粉"), ("ก๋วยจั๊บ", "粿汁 胡椒豬雜湯"), ("ก๋วยเตี๋ยว|เตี๋ยว", "粿條 泰式湯麵 河粉"), ("ข้าวซอย", "泰北咖哩麵 金麵"), ("บะหมี่|เกี๊ยว", "雞蛋麵 餛飩麵"), ("ขนมจีน", "泰式米線"),
    ("ข้าวมันไก่", "海南雞飯 雞飯"), ("ข้าวขาหมู|ขาหมู", "豬腳飯"), ("หมูแดง|หมูกรอบ", "叉燒飯 脆皮豬"), ("ข้าวต้ม|โจ๊ก", "粥"), ("ข้าวแกง|ข้าวราดแกง", "自助餐 咖哩飯"), ("หมูกระทะ|หมูกะทะ", "泰式烤肉 銅盤烤肉"), ("จิ้มจุ่ม", "泰式火鍋"), ("สุกี้|ชาบู|หม้อไฟ", "火鍋 泰式火鍋"), ("หมูปิ้ง|ไก่ย่าง|ปิ้งย่าง|ย่าง", "烤肉 燒烤"),
    ("ส้มตำ|ตำ(?!รวจ|บล)", "青木瓜沙拉 涼拌木瓜"), ("ลาบ|อีสาน", "東北菜 涼拌肉末"), ("ต้มยำ", "冬蔭功 酸辣湯"), ("แกง", "咖哩"), ("ซีฟู้ด|ทะเล|ปู|กุ้ง|หอย|ปลา", "海鮮"), ("ข้าวเหนียวมะม่วง|มะม่วง", "芒果糯米飯 芒果"), ("เป็ด", "烤鴨 鴨肉"), ("ติ่มซำ|แต่เตี๊ยม", "點心 港式飲茶"),
    ("ราเมน|ราเม็ง", "拉麵"), ("ซูชิ", "壽司"), ("ญี่ปุ่น", "日式 日本料理"), ("เกาหลี", "韓式"), ("เวียดนาม|แหนมเนือง", "越式"), ("สเต็ก|สเต๊ก", "牛排"), ("พิซซ่า", "披薩 比薩"), ("เบอร์เกอร์", "漢堡"), ("ไก่ทอด", "炸雞"), ("ยำ", "涼拌 泰式沙拉"), ("เจ(?=\\s|$)|มังสวิรัติ", "素食"),
    ("บุฟเฟ่ต์|บุฟเฟต์", "吃到飽 自助餐"), ("ตามสั่ง|ครัว|ร้านอาหาร|อาหาร|ข้าว", "泰式 小吃 熱炒"), ("ขนมปัง|ปัง|เบเกอรี่", "麵包 烤吐司"), ("เค้ก", "蛋糕 甜點"), ("น้ำแข็งไส|บิงซู|ไอศกรีม|ไอติม", "冰 冰淇淋"), ("ขนม|เครป|ของหวาน|บัวลอย|โรตี", "甜點 小吃"),
    ("ชานม|ชาไทย|ชา(?=\\s|$)", "泰式奶茶 手搖"), ("กาแฟ|คาเฟ่|คอฟฟี่", "咖啡 咖啡廳"), ("น้ำผลไม้|สมูทตี้", "果汁"), ("บาร์|เหล้า|เบียร์", "酒吧"),
]
THAI_PLACES = [
    ("ตลาดน้ำ", "水上市場"), ("ตลาดนัดจตุจักร|จตุจักร", "恰圖恰 洽圖洽 週末市集"), ("ตลาดนัด", "市集 夜市"), ("ตลาด", "市場"), ("เซ็นทรัล", "百貨 購物中心 Central"), ("ศูนย์การค้า|พลาซ่า|มอลล์", "購物中心 商場"), ("บิ๊กซี", "BigC 超市 大賣場 伴手禮"), ("โลตัส", "Lotus 超市 大賣場"),
    ("ของฝาก|ของที่ระลึก", "伴手禮 紀念品"), ("วัด", "寺廟 佛寺"), ("ศาลเจ้า", "廟"), ("โรงแรม|รีสอร์ท|โฮเทล", "飯店 旅館 住宿"), ("โฮสเทล|เกสต์เฮ้าส์|โฮมสเตย์", "青旅 民宿 住宿"),
]
VIET = [
    ("phở", "河粉 越南河粉"), ("bún chả", "烤肉米線"), ("bún bò", "順化牛肉米線 米線"), ("bún riêu", "蟹肉米線 米線"), ("bún đậu", "豆腐米線 蝦醬"), ("bún", "米線"), ("bánh mì|bánh mỳ", "越式法國麵包 法棍 麵包"), ("bánh xèo", "越式煎餅"), ("bánh cuốn", "粉捲 越式腸粉"), ("bánh canh", "粗米粉 粿條"), ("bánh tráng", "米紙 小吃"),
    ("mì quảng|mỳ quảng", "廣南麵"), ("cao lầu", "高樓麵"), ("hủ tiếu|hủ tíu", "粿條 湯河粉"), ("mì|mỳ", "麵"), ("miến", "冬粉"), ("cơm tấm", "碎米飯 排骨飯"), ("cơm gà", "雞飯"), ("cơm", "飯 便當"), ("cháo", "粥"), ("xôi", "糯米飯"), ("chè", "甜湯 甜點"), ("gỏi cuốn|nem|chả giò", "春捲"), ("lẩu", "火鍋"),
    ("nướng", "烤肉 燒烤"), ("hải sản", "海鮮"), ("ốc", "螺 海鮮"), ("cua|ghẹ", "螃蟹 海鮮"), ("tôm", "蝦 海鮮"), ("cá", "魚 海鮮"), ("vịt", "鴨肉"), ("gà rán", "炸雞"), ("gà", "雞肉"), ("bò bít tết|bít tết", "牛排"), ("bò", "牛肉"), ("dê", "羊肉"), ("chay", "素食"), ("trà sữa", "珍珠奶茶 手搖"), ("trà", "茶飲"),
    ("cà phê|cafe|cà fê|coffee", "咖啡 咖啡廳"), ("sinh tố|nước ép", "果汁 冰沙"), ("kem", "冰淇淋"), ("bánh kem|bánh ngọt|tiệm bánh", "蛋糕 麵包"), ("bia", "啤酒"), ("quán nhậu|nhậu", "熱炒 啤酒"), ("nhà hàng|quán ăn|quán", "越式 餐廳"), ("thái", "泰式"),
]
VIET_PLACES = [("chợ đêm", "夜市"), ("chợ", "市場"), ("siêu thị", "超市 大賣場"), ("đặc sản|quà lưu niệm", "伴手禮 名產"), ("chùa", "寺廟 佛寺"), ("nhà thờ", "教堂"), ("khách sạn", "飯店 旅館 住宿"), ("nhà nghỉ|homestay", "民宿 住宿"), ("vincom|trung tâm thương mại", "購物中心 商場")]
MALAY = [("nasi kandar", "扁擔飯 咖哩飯"), ("nasi ayam", "雞飯"), ("nasi", "飯 馬來菜"), ("mee|mi goreng|\\bmi\\b", "麵"), ("char k(uey|oay|way) teow|ckt\\b", "炒粿條"), ("cendol|chendul|煎蕊", "煎蕊 珍多冰 甜點"), ("rojak", "囉惹 水果沙拉"), ("ayam", "雞肉"), ("ikan bakar|ikan", "烤魚 海鮮"), ("warung|gerai|restoran|kedai makan", "小吃 馬來菜"),
         ("mamak", "嘛嘛檔 印度煎餅"), ("durian|榴[槤莲梿]", "榴槤"), ("kopitiam|kopi", "咖啡店 白咖啡")]
FILIPINO = [("lechon", "烤乳豬"), ("inasal", "烤雞"), ("sisig", "鐵板豬肉"), ("halo-?halo", "刨冰 甜點 Halo-Halo"), ("jollibee", "快樂蜂 炸雞"), ("kamayan|boodle", "手抓飯"), ("lugaw|goto", "粥"), ("pares", "牛肉飯"), ("bulalo", "牛骨湯"), ("silog", "早餐 菲式早餐"), ("dampa", "海鮮代客料理 海鮮"), ("carinderia|eatery|lutong|kusina", "小吃 菲律賓菜"), ("mango|mangga", "芒果")]
INDONESIAN = [("babi guling", "烤乳豬 烤豬飯"), ("babi", "豬肉"), ("bebek|\\bduck\\b", "髒鴨餐 鴨肉"), ("bebek bengil|dirty duck", "髒鴨餐"), ("betutu", "峇里島香料雞 雞肉"), ("lawar", "峇里島涼拌菜"), ("nasi goreng", "印尼炒飯 炒飯"), ("nasi campur", "印尼什錦飯 自助餐"), ("nasi padang|masakan padang|\\bpadang\\b(?! ?padang)|minang", "巴東菜 自助餐"),
              ("nasi|\\brice\\b", "飯"), ("mie goreng|mi goreng", "印尼炒麵 炒麵"), ("\\bmie\\b|bakmi|bakmie", "麵"), ("bakso|baso", "肉丸湯 貢丸湯"), ("\\bsoto\\b", "印尼湯 雞湯"), ("\\bsate\\b|satay", "沙嗲 烤肉串"), ("ayam geprek|geprek|ayam goreng|fried chicken", "炸雞"), ("ayam", "雞肉"), ("iga|\\bribs?\\b", "豬肋排 烤肋排"), ("ikan bakar", "烤魚 海鮮"), ("ikan|udang|kepiting", "海鮮"),
              ("seafood", "海鮮 BBQ 海鮮燒烤"), ("bakar|\\bbbq\\b", "燒烤 烤肉"), ("martabak|terang bulan", "印尼煎餅 甜點"), ("bubur", "粥"), ("rujak|gado", "印尼沙拉"), ("tempeh?\\b", "天貝"), ("kopi luwak|luwak", "麝香貓咖啡 咖啡"), ("kopi", "咖啡"), ("es krim|gelat(o|eria)", "冰淇淋"), ("\\bes\\b|\\bjus\\b", "冰 果汁"), ("roti|kue\\b", "麵包 糕點"),
              ("beach ?club|day ?club", "海灘俱樂部 酒吧"), ("smoothie bowl|a[cç]a[ií]|poke", "果昔碗 健康餐"), ("warung|waroeng|rumah makan|kedai|lesehan|depot|angkringan|dapoer|dapur|resto", "印尼菜 小吃"), ("muslim|halal", "清真"), ("babi|bali(nese)?\\b", "峇里島菜")]
INDONESIAN_PLACES = [("oleh ?-?oleh", "伴手禮 名產 紀念品"), ("pasar malam", "夜市"), ("pasar seni|art market", "藝術市場 傳統市場 伴手禮"), ("pasar", "市場 傳統市場"), ("^krisna", "Krisna 伴手禮 紀念品"), ("pura\\b", "寺廟 廟"), ("penginapan|losmen|pondok|wisma|homestay|guest ?house", "民宿 住宿"), ("villas?\\b", "Villa 別墅 住宿"), ("bungalows?", "小屋 度假村 住宿"), ("glamping|camping", "露營 豪華露營"), ("\\bmal\\b", "購物中心 商場")]
CHAMORRO = [("chamorro|chamoru|kelaguen|red rice|meskla|fiesta", "查莫洛料理 關島料理"), ("\\bribs?\\b", "烤肋排"), ("shrimp", "蝦 大蒜蝦"), ("taco|burrito|mexican", "墨西哥菜"), ("poke", "生魚丼"), ("loco moco|hawaiian", "夏威夷菜"), ("ihop|denny'?s|eggs ?'?n", "早餐 早午餐 鬆餅"), ("diner|american", "美式"), ("mai ?thai|thai", "泰式"), ("teppan", "鐵板燒"), ("bento", "便當"), ("winchell|donut", "甜甜圈"), ("hard rock", "Hard Rock 美式")]
KHMER = [("នំបញ្ចុក|khmer noodle", "柬式米線 米線"), ("គុយទាវ|kuy ?teav|kuyteav", "粿條 金邊粿條 河粉"), ("មីហឹរ", "辣麵 韓式辣麵"), ("មី(?!ង)", "麵"), ("ស៊ុប", "火鍋 湯鍋"), ("មាន់ដុត", "烤雞"), ("មាន់", "雞肉"), ("សាច់អាំង|អាំង|bbq", "烤肉 燒烤"), ("បបរ", "粥"), ("បាយ", "飯"),
         ("ឡុកឡាក់|lok ?lak", "柬式炒牛肉 牛肉"), ("អាម៉ុក|\\bamok", "阿莫克 椰漿蒸魚"), ("គោ", "牛肉"), ("ត្រី", "魚 海鮮"), ("បង្គា", "蝦 海鮮"), ("គ្រឿងសមុទ្រ", "海鮮"), ("ក្ដាម|ក្តាម", "螃蟹 海鮮"), ("ឆា", "熱炒"), ("ភីហ្សា", "披薩 比薩"), ("កាហ្វេ|កាហ្វែ", "咖啡 咖啡廳"), ("តែគុជ|តែទឹកដោះគោ", "珍珠奶茶 手搖"),
         ("បង្អែម", "甜點 甜湯"), ("នំប៉័ង|នំបុ័ង|នំបុ័ង", "麵包 法國麵包"), ("នំ(?!បញ្ចុក)", "糕點 甜點"), ("ការ៉េម", "冰淇淋"), ("ម្លប់ចេក|អាហារ|ភោជ|ម្ហូប|ផ្ទះបាយ|khmer|cambodia", "柬埔寨菜 高棉菜"), ("\\bhalal|muslim", "清真"), ("crocodile", "鱷魚肉"), ("apsara|dinner show", "晚餐秀 仙女舞 表演")]
KHMER_PLACES = [("ផ្សាររាត្រី", "夜市"), ("ផ្សារទំនើប", "超市 購物中心"), ("ផ្សារ|\\bph?sar\\b", "市場 傳統市場"), ("វត្ត|ប្រាសាទ|prasat", "寺廟"), ("សណ្ឋាគារ", "飯店 旅館 住宿"), ("ផ្ទះសំណាក់", "民宿 住宿"), ("រីសត", "度假村 住宿"), ("អនុស្សាវរីយ៍", "伴手禮 紀念品"), ("villas?\\b", "Villa 別墅 住宿"), ("ម៉ាស្សា", "按摩")]
LAO = [("ເຂົ້າປຽກ|kh?ao (piak|piek)", "寮國米線 米線"), ("ເຂົ້າຊອຍ|kh?ao soi", "龍坡邦米線 番茄肉醬米線"), ("ເຝີ|\\b(fer|feu|pho)\\b", "河粉"), ("ຕຳ|tam mak hoong|papaya salad", "涼拌木瓜 青木瓜沙拉"), ("ປີ້ງ|ping kai", "烤雞 燒烤"), ("ຊີ້ນດາດ|sin ?dad", "寮國燒肉 燒肉 火鍋"), ("ເຂົ້າຈີ່|baguette|kh?ao jee", "法國麵包 法棍三明治"), ("ເບຍ|beer ?lao", "寮國啤酒 啤酒"), ("ກາເຟ|ຄາເຟ|dao coffee|sinouk", "寮國咖啡 咖啡 咖啡廳"), ("ເບເກີຣີ|joma", "麵包 蛋糕 咖啡廳"), ("ອາຫານທະເລ", "海鮮"), ("ຮ້ານອາຫານ|\\blaos?\\b.*(food|kitchen|restaurant)", "寮國菜"), ("luang prabang (food|cuisine)|tamarind|manda de laos|dyen sabai", "寮國菜 排隊名店")]
LAO_PLACES = [("ຕະຫຼາດກາງຄືນ|ຕະຫລາດກາງຄືນ", "夜市"), ("ຕະຫຼາດ|ຕະຫລາດ|\\btalat\\b", "市場"), ("ໂຮງແຮມ", "飯店 住宿"), ("ເຮືອນພັກ|ບ້ານພັກ", "民宿 住宿"), ("^ວັດ", "寺廟"), ("ຮ້ານຂາຍຢາ", "藥局")]
MALDIVIAN = [("hotaa|teashop|tea ?shop", "馬爾地夫小吃 茶館"), ("mas ?huni|maldivian", "馬爾地夫菜 鮪魚"), ("tuna|seafood|fish|lobster|\\bmas\\b", "海鮮 鮪魚"), ("curry|\\bindian\\b|biryani", "印度 咖哩"), ("undersea|underwater|subsix|ithaa", "海底餐廳 水下餐廳"), ("beach (club|bar|grill)|sunset", "海灘餐廳 景觀餐廳")]
PALAUAN = [("bento", "便當"), ("carp", "海鮮 中式"), ("\\btaj\\b", "印度 咖哩"), ("\\bbem ?ermii", "漢堡"), ("elilai", "景觀餐廳 海鮮"), ("drop ?off", "海鮮 酒吧"), ("rock island", "披薩 美式"), ("brew", "啤酒"), ("mog mog", "海鮮")]
WORDS = {
    "ID": [*INDONESIAN, *FOOD, None, *INDONESIAN_PLACES, *PLACES], "GU": [*CHAMORRO, *FOOD, None, *PLACES], "PW": [*PALAUAN, *FOOD, None, *PLACES],
    "KH": [*KHMER, *FOOD, None, *KHMER_PLACES, *PLACES],
    "LA": [*LAO, *FOOD, None, *LAO_PLACES, *PLACES], "MV": [*MALDIVIAN, *FOOD, None, *PLACES],
    "HK": [*FOOD, None, *PLACES], "MO": [*FOOD, None, *PLACES], "SG": [*MALAY, *FOOD, None, *PLACES], "MY": [*MALAY, *FOOD, None, *PLACES], "PH": [*FILIPINO, *FOOD, None, *PLACES],
    "TH": [*THAI, *FOOD, None, *THAI_PLACES, *PLACES],
    # 越南文的詞要整個字才算（「cá」不是「các」）。
    "VN": [*((rf"(?<!\w)(?:{a})(?!\w)", b) for a, b in VIET), *FOOD, None, *((rf"(?<!\w)(?:{a})(?!\w)", b) for a, b in VIET_PLACES), *PLACES],
}

MARKET = ("market", {"market", "shopping", "second_hand_store", "food_court", "cultural_and_historic"},
          r"^(?!.*(超級|超级|supermarket|mini ?mart|mini market|pet shop|pulsa|^warung|電器|電腦|điện máy|siêu thị|nhà thờ|halal market|marketing)).*(?:night ?market|night bazaar|floating market|(fish|central|old|weekend|farmers.?|railway|flower|chinatown|wet|public|craft)\W{0,3}market|夜市|街市$|市場$|熟食(中心|市場)|^ตลาด|chợ|^pasar (malam|seni|besar|borong|baru)|\bmarket$)")
MALL = ("mall", {"department_store", "shopping_mall"},
        r"\bmall\b.{0,14}$|shopping (cent(re|er)|complex|plaza)|(?<!服務)(商場|購物中心|购物中心|百貨|购物广场)$|(?<![\s\S])central(world| world|plaza|festival| embassy| chidlom| village| pattaya| ladprao)|(?<![\s\S])(เซ็นทรัล|สยาม|ไอคอนสยาม|terminal 21|iconsiam|siam (paragon|center|discovery|square)|mbk|big c supercenter|the emporium|emquartier|asiatique|"
        r"vincom|takashimaya|aeon|lotte|pavilion|suria klcc|mid valley|sunway pyramid|berjaya times|1 utama|the gardens|gurney|sm |ayala|greenbelt|glorietta|robinsons|power plant|harbour city|海港城|times square|時代廣場|k11|elements|圓方|ifc|pacific place|太古|apm|朗豪|langham place|citygate|東薈城|the venetian|"
        r"ion orchard|ngee ann|vivo ?city|jewel changi|marina bay sands|plaza singapura|bugis (junction|\+)|suntec|313|paragon|mustafa)")
NOT_MALL = r"^(?!.*(專櫃|專賣店|lounge|index living|department|@|lotteria|aeon style|supermarket|customer|office|branch|service|parking|car ?park|gym|dental|clinic|kiosk|atm\b|jewel(?!.*changi)|optic|mobile|phone|repair|furniture|motor|condo|supplier|@|\bat\b|สาขา|บริษัท|điện|xe |shop đồ|超市|壹|分店|教室|管理處))"
GIFT = ("gift", {"shopping", "health_care", "health_and_medical", "lifestyle_services", "pharmacy_and_drug_store"},
        r"^(watsons|屈臣氏|guardian|mannings|萬寧|sa ?sa(?! spa)\b|莎莎|don don donki|donki|eu yan sang|余仁生|bee cheng hiang|美珍香|lim chee guan|林志源|fragrance bak|kee wah (bakery|cake)|奇華|wing wah cake|榮華餅|koi kei|鉅記|pastelaria|choi heong yuen|咀香園|big ?c\b(?! mini)|บิ๊กซี(?! ?มินิ)|lotte mart|go!|mustafa|boots\b|naraya|jim thompson|pokémon center|miniso|muji|uniqlo|daiso)"
        r"|souvenir|手信|ของฝาก|đặc sản|quà lưu niệm|特產|特产|伴手禮")
TEMPLE = ("temple", {"buddhist_place_of_worship", "place_of_worship", "hindu_place_of_worship"}, r"^(?!.*(church|bible|baptist|bethel|assembly|gospel|faith temple|manila temple)).*(?:^วัด|^wat |\btemple\b|pagoda|^chùa|[廟庙寺宮宫]$|[廟庙寺宮宫] )")
HOTEL = ("hotel", {"lodging"}, r"^(?!.*(lounge|\bspa\b|spa$|餐廳|滑雪|restaurant|poolside|\bbar\b|afternoon tea|shenzhen)).*(?:hotel|hostel|resort|\binn\b|suites?\b|residence|guest ?house|homestay|villa|lodge|house|酒店|旅館|旅馆|賓館|宾馆|度假|โรงแรม|รีสอร์ท|โฮเทล|โฮสเทล|khách sạn|nhà nghỉ|\bstay\b|bnb|b&b|pension|hyatt|hilton|marriott|sheraton|ibis|novotel|mercure|holiday|shangri|peninsula|mandarin)")
OTHERS = [MARKET, (MALL[0], MALL[1], NOT_MALL + "(?=.*(?:" + MALL[2] + "))"), GIFT, TEMPLE, HOTEL]
# 有些國家多幾種寫法，排在上面那些前面。
MORE_OTHERS = {
    "ID": [("gift", {"market", "shopping", "food_and_drink"}, r"^(pepito|popular) (market|express|supermarket)"),
           ("market", {"market", "shopping", "second_hand_store", "cultural_and_historic", "tourist_attraction", "grocery_store"}, r"^(?!.*(swalayan|supermarket|mini|warung|burung|hewan|modal|saham|mobil|motor)).*(?:^pasar (malam|seni|umum|badung|kumbasari|ubud|sindhu|sanur|kuta|jimbaran|kedonganan|sukawati|candi ?kuning|tegal|tradisional|ikan|senggol|gianyar|semarapura|klungkung|banyuasri|anyar|kereneng)|(art|fish|traditional|flea|sunday|night) market)"),
           ("mall", {"department_store", "shopping_mall", "shopping"}, r"^(beachwalk( shopping cent(er|re)| bali)?|discovery (shopping )?mall( bali)?|mal bali galeria|seminyak (village|square)|bali collection|icon bali( mall)?|living world( mall)?( denpasar)?|lippo mall( kuta| sunset)?|park ?23.*|trans ?studio mall.*|level ?21( mall)?|ramayana( mal)? bali|samasta.*|sidewalk jimbaran)$"),
           ("gift", {"shopping", "food_and_drink", "lifestyle_services", "tourist_attraction"}, r"oleh ?-?oleh|^krisna( (oleh|bali|sunset road|tuban|souvenir|nusa|toko|, pusat).*)?$|^joger|pie susu|^agung bali|^erlangga")],
    "GU": [("mall", {"department_store", "shopping_mall", "shopping"}, r"^(micronesia mall|guam premier outlets?|tumon sands plaza|agana shopping center|the plaza( shopping cent(er|re))?|jp superstore|t galleria.*|.*village of donki)$"),
           ("gift", {"shopping"}, r"^abc stores?|souvenir|^k-?mart$|^ross( dress.*)?$|^pay-?less super|^cost-?u-?less|don don donki"),
           ("market", {"market", "shopping", "arts_and_entertainment"}, r"night market|farmers.? market|^chamorro village$")],
    "LA": [("gift", {"market", "shopping", "food_and_beverage_store"}, r"super ?market|mini ?mart|m-point|home ideal"),
           ("mall", {"department_store", "shopping_mall", "shopping"}, r"^(vientiane cent(er|re)|parkson.*|talat sao( (shopping )?mall)?|view ?mall.*|itecc.*|world trade center.*|vangthong.*)$"),
           ("market", {"market", "shopping", "food_and_beverage_store"}, r"^(?!.*(supermarket|mini|guest)).*(?:night market|morning market|^talat |^ຕະຫຼາດ|^ຕະຫລາດ)"),
           ("gift", {"shopping", "arts_and_entertainment", "cultural_and_historic", "lifestyle_services"}, r"souvenir|ock pop tok|ma te sai|silk|handicraft|textile|weav|craft|caruso lao|t.?shop lai")],
    "MV": [("mall", {"department_store", "shopping_mall", "shopping"}, r"^(sto (trade cent.*|people.?s choice)|centro mall.*|orchid mag.*)$"), ("market", {"market", "shopping", "food_and_beverage_store"}, r"^(male.?.? )?(fish|local) market$"), ("gift", {"shopping"}, r"souvenir|gift shop|super ?mart|agora|redwave|handicraft")],
    "PW": [("mall", {"department_store", "shopping_mall", "shopping"}, r"^(wctc.*|surangel.*super.*)$"), ("gift", {"shopping"}, r"souvenir|gift shop|^surangel|^wctc|storyboard")],
    "KH": [("gift", {"market", "shopping", "food_and_beverage_store"}, r"super ?market|^triangle market"),
           ("market", {"market", "shopping", "food_and_beverage_store"}, r"^(?!.*(supermarket|mini|ទំនើប|apsara|triangle|asia market|guest)).*(?:night market|farmers.? market|^ph?sar |^ផ្សារ(?!.*សាខា))"),
           ("gift", {"shopping", "arts_and_entertainment", "cultural_and_historic", "lifestyle_services"}, r"souvenir|អនុស្សាវរីយ៍|artisans|^senteurs|silk (?!spa|screen)|pepper|^sombai|handicraft|villagers.? craft|gift house")],
}
NOT_HOTEL = re.compile(r"lounge|\bspa\b|spa$|餐廳|滑雪|restaurant|poolside|\bbar\b|afternoon tea|shenzhen", re.I)   # 飯店裡的餐廳、酒廊
# 名字看不出種類（「Hyatt Regency」）也要搜得到。
KIND_WORDS = {"hotel": "飯店 旅館 住宿", "mall": "購物中心 商場 百貨", "market": "市場", "temple": "寺廟"}
CONFIDENCE = {"temple": 0.93, "mall": 0.85, "market": 0.8}
NOT_PLACES = (r"(?<!hoa )\b(cat|dog|pet|paw)s? (hotel|resort)\b|(bangkok|sales|head) office$|apartment|condo|car ?park|parking|\batm\b|serviced office|villas? for sale|real estate|property|construction|furniture|laundry|wedding|driving|tuition|kindergarten|tailor|academy|supply|"
              r"คอนโด|อพาร์ท|หมู่บ้าน|บริษัท|ห้องเช่า|หอพัก|หอ\s|แมนชั่น|công ty|căn hộ|chung cư|phòng trọ|停車|宿舍|公寓|有限公司|屋苑|closed|permanently")
NOT_FOOD = r"\batm\b|\binsurance|\bleasing|drugs company|tuyển dụng|internet cafe|net cafe|supply|supplier|equipment|catering|events? place|academy|(trad(e|ing)|holdings?|imports?|exports?|services?|management|distribut\w+|investments?|propert\w+|manufactur\w+|industr\w+|foodstuffs?|packaging|frozen foods?) company|company( co\.?,?)? \(?(limited|ltd|pte|sdn|office|profile)|co\., ?ltd|sdn\.? bhd|pte\.? ltd|บริษัท|จำกัด|แฟรนไชส์|công ty|有限公司|批發|工場|closed|停業|nội thất|pet |playground|laundry"

# 馬來西亞、新加坡、澳門的簡體店名：打繁體也找得到（只列店名常見的字）。
TRADITIONAL = str.maketrans(dict(zip(
    "发记面饭鸡鸭鱼虾烧腊锅铺馆园饺饼汤药东门华兴龙凤贵宾丽旧货广场图书术艺乐车银钱铁厅体医学国会来凯远进运达连边头风飞马鸟鲜盐酱卤猪羊贝壳参凉粉丝卷饮点心师传统经济杂碎肠摊档极顺圆满宝财胜荣农场湾岛桥楼阁剧观寿岁张陈刘杨吴黄赵孙罗叶苏卢邓宫庙优块丰乡团兰亚树云双叶记宁庆寻觅鹅鲍鳗贡",
    "發記麵飯雞鴨魚蝦燒臘鍋舖館園餃餅湯藥東門華興龍鳳貴賓麗舊貨廣場圖書術藝樂車銀錢鐵廳體醫學國會來凱遠進運達連邊頭風飛馬鳥鮮鹽醬滷豬羊貝殼參涼粉絲捲飲點心師傳統經濟雜碎腸攤檔極順圓滿寶財勝榮農場灣島橋樓閣劇觀壽歲張陳劉楊吳黃趙孫羅葉蘇盧鄧宮廟優塊豐鄉團蘭亞樹雲雙葉記寧慶尋覓鵝鮑鰻貢")))

# 有名、維基百科不一定有或叫法不同的地方。（名字, 種類, 中文名字和別名, 緯度, 經度）
FAMOUS = {
    "LA": [], "MV": [],   # 景點在 shops_cities.py
    "HK": [("Temple Street Night Market|廟街夜市|廟街", "market", "廟街夜市", 22.3066, 114.1698), ("Ladies.? Market|女人街", "market", "女人街 通菜街", 22.3187, 114.1707), ("Stanley Market|赤柱市集", "market", "赤柱市集", 22.2190, 114.2125), ("Victoria Peak|太平山頂|The Peak", "sight", "太平山頂 山頂 夜景", 22.2712, 114.1500),
           ("Avenue of Stars|星光大道", "sight", "星光大道 維多利亞港", 22.2930, 114.1750), ("Hong Kong Disneyland( Resort)?|香港迪士尼樂園", "sight", "香港迪士尼樂園", 22.3130, 114.0413), ("Ocean Park( Hong Kong)?|香港海洋公園", "sight", "香港海洋公園", 22.2466, 114.1757), ("Ngong Ping 360|昂坪360", "sight", "昂坪360 纜車 大佛", 22.2894, 113.9405)],
    "MO": [("官也街|Rua do Cunha", "market", "官也街 手信 伴手禮", 22.1537, 113.5568), ("大三巴牌坊|Ruins of St\\.? Paul.*", "sight", "大三巴牌坊", 22.1976, 113.5408), ("議事亭前地|Senado Square", "sight", "議事亭前地 噴水池", 22.1936, 113.5399)],
    "TH": [("Chatuchak( Weekend)? Market|ตลาดนัดจตุจักร", "market", "恰圖恰週末市集 洽圖洽 札都甲", 13.7999, 100.5502), ("ICONSIAM|ไอคอนสยาม", "mall", "ICONSIAM 暹羅天地", 13.7267, 100.5105), ("Asiatique( The Riverfront.*)?|เอเชียทีค.*", "market", "河濱夜市 Asiatique", 13.7044, 100.5030), ("Jodd Fairs|จ๊อดแฟร์", "market", "喬德夜市 Jodd Fairs", 13.7570, 100.5669),
           ("Khao ?San Road|ถนนข้าวสาร", "sight", "考山路", 13.7589, 100.4974), ("Erawan Shrine|ศาลท้าวมหาพรหม.*", "temple", "四面佛 愛侶灣", 13.7443, 100.5404), ("The Grand Palace|Grand Palace|พระบรมมหาราชวัง", "sight", "大皇宮 玉佛寺", 13.7500, 100.4914), ("Wat Pho|วัดโพธิ์.*", "temple", "臥佛寺", 13.7465, 100.4930), ("Wat Arun.*|วัดอรุณ.*", "temple", "鄭王廟 黎明寺", 13.7437, 100.4889),
           ("Yaowarat( Road)?|ถนนเยาวราช|เยาวราช", "market", "耀華力路 唐人街 中國城 夜市", 13.7404, 100.5101), ("Pratunam Market|ตลาดประตูน้ำ", "market", "水門市場", 13.7510, 100.5410), ("Sanctuary of Truth.*|ปราสาทสัจธรรม", "sight", "真理寺", 12.9729, 100.8890), ("Tha ?phae Gate|ประตูท่าแพ", "sight", "塔佩門", 18.7877, 98.9933),
           ("Wat Phra That Doi Suthep|วัดพระธาตุดอยสุเทพ.*", "temple", "素帖寺 雙龍寺", 18.8050, 98.9216), ("Chiang Mai Night Bazaar", "market", "清邁夜市", 18.7850, 99.0000), ("Big Buddha( Phuket)?|พระใหญ่", "sight", "普吉大佛", 7.8277, 98.3128)],
    "VN": [("Chợ Bến Thành|Ben Thanh Market", "market", "濱城市場 檳城市場", 10.7725, 106.6980), ("Bưu điện (Trung tâm )?(Sài Gòn|Thành phố).*|Saigon Central Post Office", "sight", "西貢中央郵局 百年郵局", 10.7799, 106.6999), ("Nhà thờ (Giáo xứ )?Tân Định|Tan Dinh Church", "sight", "粉紅教堂 耶穌聖心堂", 10.7884, 106.6907), ("Chợ Đồng Xuân|Dong Xuan Market", "market", "同春市場", 21.0382, 105.8496),
           ("Hồ Hoàn Kiếm|Hoan Kiem Lake", "sight", "還劍湖", 21.0288, 105.8522), ("Train Street|Hanoi Train Street|Phố Đường Tàu", "sight", "河內火車街", 21.0303, 105.8441), ("Cầu Rồng( Đà Nẵng)?|Dragon Bridge", "sight", "龍橋 峴港", 16.0611, 108.2275), ("Chợ Hàn|Han Market", "market", "韓市場 漢市場", 16.0682, 108.2242),
           ("Bãi biển Mỹ Khê|My Khe Beach", "sight", "美溪沙灘 美溪海灘", 16.0617, 108.2470), ("Phố cổ Hội An|Hoi An Ancient Town", "sight", "會安古鎮 會安古城", 15.8770, 108.3280), ("Sun World B[aà] N[aà] Hills|B[aà] N[aà] Hills", "sight", "巴拿山 佛手橋 黃金橋", 15.9953, 107.9960)],
    "SG": [("Merlion( Park)?", "sight", "魚尾獅公園", 1.2868, 103.8545), ("Gardens by the Bay", "sight", "濱海灣花園", 1.2816, 103.8636), ("Lau Pa Sat.*", "market", "老巴剎 沙嗲街", 1.2807, 103.8504), ("Maxwell Food Cent(re|er)", "market", "麥士威熟食中心 小販中心 天天海南雞飯", 1.2803, 103.8448), ("Chinatown Complex.*", "market", "牛車水大廈 小販中心", 1.2825, 103.8431),
           ("Newton Food Cent(re|er)", "market", "紐頓熟食中心 小販中心", 1.3120, 103.8395), ("Universal Studios Singapore", "sight", "新加坡環球影城", 1.2540, 103.8238), ("Singapore Zoo", "sight", "新加坡動物園", 1.4043, 103.7930), ("Night Safari", "sight", "夜間動物園", 1.4022, 103.7881), ("Jewel Changi Airport", "mall", "星耀樟宜 瀑布", 1.3602, 103.9898), ("Haji Lane", "sight", "哈芝巷", 1.3009, 103.8590)],
    "MY": [("Petronas Twin Towers", "sight", "雙子星塔 雙峰塔", 3.1579, 101.7116), ("Petaling Street( Market)?|茨廠街", "market", "茨廠街 唐人街", 3.1445, 101.6977), ("Central Market( Kuala Lumpur)?|Pasar Seni", "market", "中央藝術坊 伴手禮", 3.1457, 101.6953), ("Jalan Alor( Food Street| Night Market)?", "market", "亞羅街夜市 阿羅街", 3.1457, 101.7087), ("Batu Caves", "temple", "黑風洞", 3.2379, 101.6840),
           ("Kek Lok Si.*|極樂寺", "temple", "極樂寺", 5.3995, 100.2733), ("Penang Hill|Bukit Bendera", "sight", "升旗山", 5.4244, 100.2689), ("Gurney Drive Hawker Cent(re|er)", "market", "新關仔角 小販中心 夜市", 5.4397, 100.3094), ("Chew Jetty|姓周橋", "sight", "姓周橋", 5.4129, 100.3398), ("Jonker (Street|Walk)( Night Market)?", "market", "雞場街 夜市", 2.1958, 102.2474)],
    "PH": [("Intramuros", "sight", "王城區 聖地牙哥堡", 14.5896, 120.9747), ("SM Mall of Asia", "mall", "亞洲購物中心 MOA", 14.5350, 120.9822), ("White Beach", "sight", "長灘島 白沙灘", 11.9620, 121.9250), ("Magellan'?s Cross", "sight", "麥哲倫十字架", 10.2935, 123.9020), ("Chocolate Hills( Complex)?", "sight", "巧克力山", 9.8297, 124.1397)],
    # 座標 2026-12-24 用 OpenStreetMap 核對。
    "ID": [("(Pura )?Tanah Lot( Temple)?", "temple", "海神廟 夕陽", -8.6212, 115.0869), ("(Pura (Luhur )?)?Uluwatu( Temple)?", "temple", "烏魯瓦圖廟 情人崖 斷崖 火舞 克差舞", -8.8294, 115.0844), ("(Pura )?Ulun Danu (Beratan|Bratan)( Temple)?", "temple", "水神廟 百度庫 布拉坦湖", -8.2755, 115.1665), ("(Pura )?Besakih( Temple)?|Mother Temple.*", "temple", "百沙基母廟 母廟", -8.3754, 115.4507),
           ("Pura (Penataran Agung )?Lempuyang( Luhur)?|Lempuyang Temple|Gates? of Heaven", "temple", "天堂之門 蘭普陽寺", -8.3914, 115.6306), ("(Pura )?Tirta Empul( Temple)?", "temple", "聖泉寺 聖泉廟", -8.4144, 115.3162), ("Goa Gajah( Temple)?|Elephant Cave", "temple", "象洞 象窟", -8.5235, 115.2867), ("Pura Taman Ayun|Taman Ayun Temple", "temple", "塔曼阿雲寺 皇家寺廟", -8.5418, 115.1725),
           ("Puri Saren( Agung)?( Ubud)?|Ubud (Royal )?Palace", "sight", "烏布皇宮", -8.5067, 115.2627), ("(Sacred )?(Ubud )?Monkey Forest( Sanctuary)?( Ubud)?|Mandala (Wisata|Suci) Wenara Wana", "sight", "聖猴森林公園 烏布猴子森林", -8.5188, 115.2581), ("(Pasar Seni Ubud|Ubud (Traditional )?(Art )?Market)", "market", "烏布市場 烏布傳統市場 藝術市場", -8.5070, 115.2630), ("Tegall?alang Rice (Field )?Terraces?|Ceking Rice Terraces?", "sight", "德格拉朗梯田 烏布梯田", -8.4336, 115.2805),
           ("Jatiluwih( (Rice (Field )?Terraces?|Green Land))?", "sight", "賈蒂盧維梯田 世界遺產", -8.3700, 115.1310), ("(Taman |Water Palace )?Tirta ?gangga( Water Palace)?", "sight", "水皇宮 蒂爾塔岡加", -8.4120, 115.5870), ("Taman Ujung( Water Palace)?", "sight", "烏戎水宮 水皇宮", -8.4645, 115.6301), ("Garuda Wisnu Kencana( Cultural Park)?|GWK( Cultural Park)?", "sight", "神鷹廣場 GWK 文化公園", -8.8142, 115.1667),
           ("Waterbom( Bali| Park)?", "sight", "水上樂園 親子", -8.7284, 115.1705), ("Kelingking( Beach)?", "sight", "精靈墜崖 恐龍灣 暴龍灣 佩尼達島", -8.7513, 115.4730), ("Broken Beach|Pasih Uw?ug", "sight", "破碎沙灘 斷崖沙灘 佩尼達島", -8.7331, 115.4508), ("Angel'?s Billabong", "sight", "天使浴池 天神浴池 佩尼達島", -8.7334, 115.4491), ("Crystal Bay( Beach)?", "sight", "水晶灣 浮潛 佩尼達島", -8.7153, 115.4588), ("Diamond Beach", "sight", "鑽石沙灘 佩尼達島", -8.7756, 115.6193),
           ("Devil'?s Tears?", "sight", "惡魔的眼淚 藍夢島", -8.6908, 115.4293), ("Sekumpul Waterfalls?", "sight", "塞昆普瀑布", -8.1778, 115.1827), ("Tegenungan Waterfalls?|Air Terjun Tegenungan", "sight", "德格努根瀑布 瀑布", -8.5752, 115.2907), ("Bali Zoo", "sight", "峇里島動物園 親子", -8.5913, 115.2645), ("(Taman Safari Bali|Bali Safari( (and|&) Marine)?( Park)?)", "sight", "峇里島野生動物園 親子", -8.5809, 115.3445), ("Bali Bird Park|Taman Burung Bali", "sight", "峇里島飛禽公園 鳥園 親子", -8.6001, 115.2510),
           ("Pantai Kuta|Kuta Beach", "sight", "庫塔海灘 夕陽 衝浪", -8.7180, 115.1680), ("Pantai Seminyak|Seminyak Beach", "sight", "水明漾海灘 夕陽", -8.6902, 115.1566), ("(Pantai Jimbaran|Jimbaran Beach)", "sight", "金巴蘭海灘 海鮮 BBQ 夕陽", -8.7809, 115.1639), ("Pantai Melasti|Melasti Beach", "sight", "梅拉斯蒂海灘", -8.8482, 115.1576), ("Pantai Padang Padang|Padang Padang Beach", "sight", "藍點海灘 巴東巴東海灘", -8.8111, 115.1038), ("Pantai Pandawa|Pandawa Beach", "sight", "潘達瓦海灘", -8.8464, 115.1823),
           ("Dreamland Beach|Pantai Dreamland", "sight", "夢幻海灘 夢幻沙灘", -8.7996, 115.1172), ("Pantai Nusa Dua|Nusa Dua Beach", "sight", "努沙杜瓦海灘", -8.7961, 115.2328), ("Water ?Blow( Nusa Dua)?", "sight", "噴水崖 噴浪", -8.8038, 115.2398), ("Pantai Lovina|Lovina Beach", "sight", "羅威那海灘 賞海豚", -8.1590, 115.0256), ("(Gunung|Mount) Batur", "sight", "巴杜爾火山 京打馬尼火山 日出", -8.2394, 115.3780), ("(Desa )?Penglipuran( Village)?", "sight", "竹林村 傳統村落", -8.4224, 115.3598), ("Handara Gate", "sight", "漢達拉之門 高爾夫天空之門", -8.2531, 115.1583),
           ("Beachwalk( Bali| Shopping Cent(er|re))?", "mall", "海灘漫步購物中心", -8.7165, 115.1696), ("Discovery (Shopping )?Mall( Bali)?", "mall", "探索購物中心", -8.7283, 115.1679), ("Mal Bali Galeria", "mall", "峇里島購物中心", -8.7235, 115.1844), ("Tukad Cepung( Waterfall)?|Air Terjun Tukad Cepung", "sight", "一線天瀑布 圖卡德切彭瀑布", -8.4423, 115.3879), ("(Monumen )?Bajra Sandhi( Monument)?", "sight", "人民鬥爭紀念碑", -8.6718, 115.2339),
           ("Leke ?Leke Waterfalls?", "sight", "Leke Leke 瀑布", -8.3651, 115.1999), ("Git ?Git Waterfalls?", "sight", "吉吉瀑布", -8.1936, 115.1351), ("Banyumala (Twin )?Waterfalls?", "sight", "雙子瀑布", -8.2173, 115.1017), ("Nung ?Nung Waterfalls?", "sight", "農農瀑布", -8.3320, 115.2290), ("Kanto Lampo( Waterfalls?)?", "sight", "階梯瀑布 瀑布", -8.5323, 115.3330), ("Tibumana( Waterfalls?)?", "sight", "提布瑪納瀑布 瀑布", -8.5068, 115.3331), ("Aling-? ?Aling Waterfalls?|Air Terjun Aling-Aling", "sight", "阿令阿令瀑布 滑水瀑布", -8.1768, 115.1063),
           ("(Pura )?Gunung Kawi( Temple)?", "temple", "卡威山 石雕陵墓 皇家陵墓", -8.4230, 115.3123), ("(Pura (Taman )?)Saraswati|(Ubud )?(Taman )?Saraswati Temple|Ubud Water Palace", "temple", "蓮花寺 烏布水宮", -8.5059, 115.2615), ("(Pura )?Goa Lawah( Temple)?|Bat Cave Temple", "temple", "蝙蝠寺 蝙蝠洞", -8.5515, 115.4690), ("Brahma ?Vihara ?Arama.*", "temple", "峇里島最大佛寺 佛寺", -8.2114, 114.9741),
           ("Agung Rai Museum( of Art.*)?|ARMA( Museum.*)?", "sight", "阿貢萊美術館 美術館", -8.5230, 115.2646), ("(Don Antonio )?Blanco (Renaissance )?Museum|The Blanco.*", "sight", "布蘭科美術館 美術館", -8.5049, 115.2540), ("Neka (Art )?Museum", "sight", "尼卡美術館 美術館", -8.4920, 115.2537), ("(Museum Bali|Bali Museum)", "sight", "峇里島博物館 博物館", -8.6576, 115.2187), ("DMZ( Dream Museum Zone.*)?", "sight", "3D 立體美術館 親子", -8.6995, 115.1767), ("Alas Harum( Bali)?", "sight", "梯田鞦韆 麝香貓咖啡", -8.4396, 115.2803),
           ("(Pantai )?Double Six( Beach)?", "sight", "雙六海灘 夕陽", -8.6930, 115.1584), ("Echo Beach", "sight", "回音海灘 夕陽 衝浪", -8.6548, 115.1249), ("(Suluban|Blue Point)( Beach)?", "sight", "藍點 蘇魯班海灘 衝浪", -8.8153, 115.0885), ("Balangan Beach|Pantai Balangan", "sight", "巴蘭甘海灘", -8.7931, 115.1231), ("Bingin Beach|Pantai Bingin", "sight", "賓金海灘 衝浪", -8.8056, 115.1132), ("Berawa Beach|Pantai Berawa", "sight", "貝拉瓦海灘 夕陽", -8.6745, 115.1460),
           ("Dream Beach", "sight", "夢幻海灘 藍夢島", -8.6907, 115.4336), ("Mushroom (Bay|Beach)", "sight", "蘑菇海灘 藍夢島", -8.6822, 115.4328), ("(Lembongan )?Yellow Bridge", "sight", "黃橋 藍夢島", -8.6764, 115.4469), ("Atuh Beach|Pantai Atuh", "sight", "阿圖海灘 佩尼達島", -8.7733, 115.6219), ("Manta Point", "sight", "鬼蝠魟 魔鬼魚 潛水 浮潛 佩尼達島", -8.7948, 115.5259), ("USA?T Liberty( Ship)?( Wreck)?.*|Tulamben Wreck", "sight", "自由號沉船 圖蘭奔 潛水", -8.2739, 115.5926),
           ("Sangeh Monkey Forest|Sangeh", "sight", "桑給猴林 猴子", -8.4816, 115.2084), ("(Mason )?Elephant (Safari )?Park.*", "sight", "大象公園 親子", -8.3922, 115.2843), ("(Kerta Gosa.*|Istana Klungkung|Klungkung Palace)", "sight", "克隆孔皇宮 正義廳", -8.5356, 115.4030), ("Rock Bar( Bali)?", "bar", "岩石酒吧 夕陽 Ayana", -8.7844, 115.1382)],
    "GU": [("Two Lovers Point|Two Lovers Leap|Puntan Dos Amantes", "sight", "戀人岬 情人崖 夕陽", 13.5353, 144.8025), ("Tumon (Bay|Beach)( Beach)?", "sight", "杜夢灣 海灘", 13.5149, 144.8044), ("Ypao Beach( Park)?|Ipao Beach( Tumon)?", "sight", "伊帕歐海灘 浮潛", 13.5042, 144.7893), ("Gun Beach", "sight", "槍灘 夕陽", 13.5252, 144.8040), ("Ritidian (Point|Beach)( Beach)?", "sight", "星沙灘 里提迪安", 13.6540, 144.8625),
           ("Fish Eye( Marine Park)?( Underwater Observatory)?", "sight", "魚眼海洋公園 海中展望塔", 13.4722, 144.7035), ("Talofofo Falls( Resort Park)?", "sight", "塔洛佛佛瀑布", 13.3238, 144.7375), ("Fort (Nuestra Senora de la )?Soledad", "sight", "索利達堡 西班牙堡壘", 13.2951, 144.6600), ("Latte Stone Park", "sight", "拉堤石公園", 13.4722, 144.7513), ("Dulce Nombre de Maria.*", "temple", "聖母瑪利亞大教堂 教堂", 13.4742, 144.7523), ("Plaza de Espa[nñ]a", "sight", "西班牙廣場", 13.4739, 144.7515), ("Guam Museum", "sight", "關島博物館", 13.4751, 144.7516),
           ("Inarajan (Natural )?Pools?", "sight", "伊納拉漢天然池", 13.2718, 144.7481), ("Bear Rock", "sight", "熊岩", 13.2669, 144.7422), ("Tarza Water ?Park( Guam)?", "sight", "水上樂園 親子", 13.5159, 144.8095), ("Cocos Island( Resort)?", "sight", "可可島 椰子島", 13.2398, 144.6569), ("Fort Santa Agueda|Fort Apugan", "sight", "聖阿格達堡 觀景台", 13.4735, 144.7476), ("Merizo Bell Tower", "sight", "梅里索鐘樓", 13.2658, 144.6681), ("Asan (Beach( Park)?|Bay Overlook)|War in the Pacific.*", "sight", "太平洋戰爭國家歷史公園 阿桑海灘", 13.4735, 144.7146), ("Pagat Cave", "sight", "帕加特洞穴 健行", 13.4909, 144.8779),
           ("Tarzan (Falls|Pools?)", "sight", "泰山瀑布 健行", 13.3961, 144.7205), ("Valley of the Latte.*", "sight", "拉堤谷 叢林遊河", 13.3390, 144.7620), ("Matapang Beach( Park)?", "sight", "馬塔潘海灘", 13.5072, 144.7995), ("Fafai Beach|Faifai Beach", "sight", "法伊法伊海灘 私房海灘", 13.5290, 144.8033), ("Cetti Bay( Overlook)?", "sight", "塞提灣觀景台", 13.3257, 144.6662),
           ("Chamorro Village( Wednesday Night Market)?", "market", "查莫洛文化村 夜市 週三夜市", 13.4776, 144.7522), ("Micronesia Mall", "mall", "密克羅尼西亞購物中心", 13.5204, 144.8179), ("Guam Premier Outlets?|GPO", "mall", "GPO 關島名牌折扣購物中心 Outlet", 13.4895, 144.7820), ("K-?mart", "mall", "Kmart 大賣場 超市 伴手禮", 13.5001, 144.8000)],
    "KH": [("Angkor Wat( Temple)?", "temple", "吳哥窟 小吳哥 日出", 13.4125, 103.8666),
           ("Angkor Thom( Temple)?", "temple", "大吳哥 吳哥城 通王城", 13.4412, 103.8589),
           ("Bayon( Temple)?|Prasat Bayon", "temple", "巴戎寺 巴揚寺 高棉的微笑 四面佛", 13.4413, 103.859),
           ("Ta Prohm( Temple)?", "temple", "塔普倫寺 塔普隆寺 古墓奇兵 樹根", 13.4348, 103.8894),
           ("Angkor Thom South Gate|South Gate( of)? Angkor Thom", "sight", "大吳哥南門 南城門", 13.4276, 103.8595),
           ("Victory Gate|Angkor Thom Victory Gate", "sight", "勝利門", 13.4461, 103.8731),
           ("Baphuon( Temple)?", "temple", "巴芳寺 巴本宮", 13.4438, 103.8562),
           ("Phimeanakas( Temple)?", "temple", "空中宮殿 天宮", 13.4457, 103.8562),
           ("(The )?Terrace of (the )?Elephants?|Elephants? Terrace", "sight", "鬥象台 戰象平台", 13.4458, 103.8588),
           ("(The )?Terrace of the Leper King|Leper King Terrace", "sight", "癲王台 痲瘋王平台", 13.4477, 103.8589),
           ("Phnom Bakheng( Temple)?", "temple", "巴肯山 夕陽 日落", 13.4238, 103.8562),
           ("Baksei Chamkrong( Temple)?", "temple", "巴色占空寺", 13.4252, 103.8583),
           ("Preah Khan( Temple)?", "temple", "聖劍寺 寶劍寺", 13.4619, 103.8716),
           ("Neak (Pean|Poan|Poun)( Temple)?", "temple", "龍蟠水池 涅槃宮", 13.4632, 103.8948),
           ("Ta Som( Temple)?", "temple", "塔遜寺 塔松寺", 13.4646, 103.9132),
           ("(East|Eastern) Mebon( Temple)?", "temple", "東梅蓬寺 東美蓬", 13.4466, 103.9202),
           ("Pre Rup( Temple)?", "temple", "變身塔 比粒寺 夕陽", 13.435, 103.9206),
           ("Srah Srang", "sight", "皇家浴池 日出", 13.4309, 103.9069),
           ("Banteay Kdei( Temple)?", "temple", "班蒂喀黛寺 僧侶城堡", 13.43, 103.8986),
           ("Ta Keo( Temple)?", "temple", "茶膠寺 塔高寺", 13.4447, 103.8826),
           ("Thommanon( Temple)?", "temple", "托瑪儂神廟", 13.4473, 103.8776),
           ("(Prasat )?Chau Say Tevoda( Temple)?", "temple", "周薩神廟", 13.4454, 103.8776),
           ("(Prasat )?Kravan( Temple)?", "temple", "荳蔻寺 豆蔻寺", 13.4197, 103.8999),
           ("Banteay Samr[eé]( Temple)?", "temple", "班蒂色瑪寺 班提色瑪", 13.4421, 103.9591),
           ("(Prasat )?Banteay (Srei|Srey)( Temple)?", "temple", "女皇宮 女王宮", 13.5989, 103.9631),
           ("Kbal Spean", "sight", "高布斯濱 水底浮雕 千陽河", 13.6863, 104.0155),
           ("Phnom Kulen( (National Park|Mountain))?|Kulen Mountain", "sight", "荔枝山 庫倫山 臥佛 千陽河", 13.5641, 104.1106),
           ("(Phnom )?Kulen Waterfalls?", "sight", "荔枝山瀑布 瀑布", 13.5674, 104.1057),
           ("(Prasat )?Beng Mealea( Temple)?", "temple", "崩密列 天空之城", 13.4756, 104.2293),
           ("Koh Ker( Temple( Complex)?)?|Prasat Thom", "temple", "貢開 高蓋 金字塔", 13.7836, 104.5391),
           ("(Prasat )?Bakong( Temple)?", "temple", "巴公寺 羅洛士遺址 羅洛斯", 13.3359, 103.9741),
           ("Preah Koh?( Temple)?", "temple", "神牛寺 羅洛士遺址", 13.3443, 103.9712),
           ("Lolei( Temple)?", "temple", "羅萊寺 洛雷寺 羅洛士遺址", 13.3526, 103.9744),
           ("Phnom Krom( Temple)?", "temple", "豬山 格羅姆山 夕陽 洞里薩湖", 13.286, 103.8122),
           ("(West|Western) Baray", "sight", "西池 西大人工湖", 13.4343, 103.7969),
           ("Chong Kh?neas( Floating Village)?", "sight", "洞里薩湖 水上村莊 浮村 空尼村", 13.2251, 103.8254),
           ("K[ao]mpong Phluk( Floating Village)?", "sight", "空邦魯 高腳屋村 水上村莊 洞里薩湖 紅樹林", 13.2112, 103.9739),
           ("K[ao]mpong Khleang( Floating Village)?", "sight", "空邦克良 高腳屋村 水上村莊 洞里薩湖", 13.1064, 104.1263),
           ("Angkor National Museum", "sight", "吳哥國家博物館 博物館", 13.3664, 103.8595),
           ("(Cambodia )?Landmine Museum.*", "sight", "地雷博物館 博物館", 13.5396, 103.9458),
           ("War Museum( Cambodia)?", "sight", "戰爭博物館 博物館", 13.3874, 103.8312),
           ("MGC Asian Traditional Textiles Museum", "sight", "亞洲傳統紡織博物館 博物館", 13.3755, 103.8801),
           ("Angkor Panorama Museum", "sight", "吳哥全景博物館 博物館", 13.3767, 103.8799),
           ("APOPO.*", "sight", "掃雷鼠 巨鼠 親子", 13.3851, 103.8609),
           ("Banteay Sre[iy] Butterfly Cent(re|er)", "sight", "蝴蝶園 親子", 13.5087, 103.941),
           ("Angkor Botanical Garden", "sight", "吳哥植物園 植物園", 13.3848, 103.8623),
           ("Artisans (d.?)?Angkor Silk Farm|Angkor Silk Farm", "sight", "絲綢農場 養蠶", 13.4372, 103.7452),
           ("Wat Bo( Pagoda| Temple)?", "temple", "波寺", 13.3564, 103.8625),
           ("Wat Preah Prom Rath( Pagoda| Temple)?", "temple", "普蘭羅寺 市區寺廟", 13.3549, 103.8568),
           ("Wat Damnak( Pagoda)?", "temple", "當納寺", 13.3512, 103.8562),
           ("Pub Street( Siem Reap)?", "sight", "酒吧街 老外街", 13.3548, 103.8548),
           ("(Siem Reap )?Old Market|Ph?sar Chas", "market", "老市場 舊市場 伴手禮", 13.3539, 103.8552),
           ("Ph?sar Leu( Thom Thmei)?( Market)?", "market", "羅市場 當地市場", 13.3597, 103.8746),
           ("Angkor (Wat )?Night Market", "market", "吳哥夜市 夜市", 13.3558, 103.8521),
           ("(Siem Reap )?Art Cent(er|re) Night Market", "market", "藝術中心夜市 夜市 河邊夜市", 13.3524, 103.8549),
           ("Made in Cambodia Market.*", "market", "柬埔寨製造市集 文創市集 伴手禮", 13.36, 103.8569),
           ("(The )?Heritage Walk", "mall", "傳承步道購物中心", 13.3624, 103.8572),
           ("Lucky Mall", "mall", "幸運購物中心 超市 伴手禮", 13.362, 103.8556),
           ("Phare,? (The )?(Cambodian )?Circus.*|Phare", "sight", "法爾馬戲團 馬戲團 表演", 13.3539, 103.8392),
           ("(The )?Smile of Angkor.*", "sight", "吳哥的微笑 表演 晚餐秀", 13.3808, 103.8821),
           ("Apsara Theatre", "sight", "仙女舞 阿普莎拉舞 晚餐秀 表演", 13.3538, 103.8593),
           ("Angkor (Wat )?(Ticket (Booth|Office|Cent(er|re))|Enterprise)", "sight", "吳哥窟售票處 門票 買票", 13.3768, 103.8799)],
    "PW": [("Jellyfish Lake(, Palau)?|Ongeim'?l Tketau", "sight", "水母湖 無毒水母", 7.1611, 134.3785), ("Milky Way", "sight", "牛奶湖 火山泥", 7.2650, 134.4374), ("Rock Islands?( Southern Lagoon)?", "sight", "洛克群島 世界遺產", 7.2495, 134.4081), ("German Channel", "sight", "德國水道 鬼蝠魟 潛水", 7.1276, 134.2857), ("Blue Hole", "sight", "藍洞 潛水", 7.1430, 134.2251), ("Ngardmau Waterfalls?", "sight", "雅德貿瀑布 瀑布", 7.5912, 134.5934),
           ("Belau National Museum", "sight", "帛琉國家博物館", 7.3366, 134.4763), ("Etpison Museum", "sight", "艾比森博物館", 7.3453, 134.4832), ("Palau (International Coral Reef Center|Aquarium)", "sight", "帛琉水族館 珊瑚礁中心", 7.3385, 134.4664), ("(Koror-Babeldaob|Japan-?Palau Friendship|KB) Bridge", "sight", "日帛友誼橋 KB橋", 7.3629, 134.5061), ("Long Island Park", "sight", "長島公園 浮潛", 7.3395, 134.4612), ("(Palau )?(National )?Capitol( Building( Complex)?)?", "sight", "帛琉國會大廈 小白宮", 7.5006, 134.6240),
           ("Airai Bai", "sight", "艾萊男人會館 傳統會館", 7.3611, 134.5603), ("Peleliu Shrine", "temple", "貝里琉神社", 7.0109, 134.2357), ("Clear Lake", "sight", "清水湖", 7.1538, 134.3591), ("Natural Arch", "sight", "天然拱門 拱門島", 7.2596, 134.3865), ("Ngemelis Wall|Big Drop-?off", "sight", "大斷層 潛水 浮潛", 7.1136, 134.2410), ("Chandelier Cave", "sight", "鐘乳石洞 潛水", 7.3407, 134.4507), ("Long Beach", "sight", "長沙灘 沙洲", 7.1359, 134.3146),
           ("Ngerchelong Stone Monoliths|Badrulchau( Stone Monoliths)?", "sight", "巨石群 石柱群", 7.7099, 134.6319), ("WCTC( Shopping Cent(er|re))?", "mall", "WCTC 購物中心 超市 伴手禮", 7.3425, 134.4780), ("Surangel'?s?( and Sons| & Sons)?( Supercenter)?.*", "mall", "Surangel 超市 伴手禮", 7.3418, 134.4784)],
}

CALLING = {"HK": "852", "MO": "853", "TH": "66", "VN": "84", "SG": "65", "MY": "60", "PH": "63", "ID": "62", "GU": "1671", "PW": "680", "KH": "855", "LA": "856", "MV": "960"}
# 只在那一國比對的地名（曼谷也有叫 Bali 的店）。
LOCAL_AREAS = {
    "TH": [(r"phi ?phi|พีพี", "皮皮島 PP島"), (r"\blanta|ลันตา", "蘭塔島"), (r"(koh|ko) chang\b|เกาะช้าง", "象島"), (r"same[td]\b|เสม็ด", "沙美島"), (r"inthanon|อินทนนท์", "茵他儂"), (r"\blipe\b|หลีเป๊ะ", "麗貝島"), (r"sukhothai|สุโขทัย", "素可泰"), (r"\berawan\b(?=.*(resort|water|national|park))|เอราวัณ", "愛侶灣"), (r"ha[td] ?yai|หาดใหญ่", "合艾")],
    "VN": [(r"\bhu[eế]\b", "順化"), (r"m[ỹy] tho\b", "美萩"), (r"c[ủu] chi\b", "古芝"), (r"b[ếe]n tre\b", "檳椥")],
    "PH": [(r"moalboal", "墨寶"), (r"\boslob", "歐斯陸 歐斯洛布"), (r"siargao", "錫亞高"), (r"\bcoron\b", "科隆島"), (r"baguio", "碧瑤")],
    "MY": [(r"semporna", "仙本那"), (r"\bmabul", "馬布島"), (r"sipadan", "詩巴丹")],
    "ID": [(r"\bgili\b", "吉利群島"), (r"trawangan", "吉利特拉旺安"), (r"lombok", "龍目島"), (r"komodo", "科莫多"), (r"labuan bajo", "拉布安巴焦"), (r"\bkuta\b", "庫塔"), (r"seminyak", "水明漾 塞米亞克"), (r"canggu|berawa|pererenan", "倉古 長谷"), (r"\bubud\b", "烏布"), (r"uluwatu|pecatu", "烏魯瓦圖"), (r"jimbaran", "金巴蘭"), (r"nusa dua", "努沙杜瓦"), (r"\bsanur\b", "沙努爾"), (r"legian", "雷吉安"), (r"penida", "佩尼達島 珀尼達島"), (r"lembongan", "藍夢島"),
           (r"denpasar", "登巴薩 丹帕沙"), (r"kintamani", "京打馬尼 金塔馬尼"), (r"lovina", "羅威那"), (r"\bamed\b", "艾湄灣 阿湄"), (r"bedugul", "貝都古"), (r"\bbali\b", "峇里島 巴里島")],
    "GU": [(r"tumon", "杜夢灣"), (r"tamuning", "塔穆寧"), (r"hag[aå]t[nñ]a|\bagana\b", "阿加尼亞"), (r"\bguam\b", "關島")],
    "LA": [(r"vientiane|ວຽງຈັນ|viengchan", "永珍 萬象"), (r"luang ?pra?bang|ຫຼວງພະບາງ|ຫລວງພະບາງ", "龍坡邦 琅勃拉邦"), (r"mekong|ແມ່ນ້ຳຂອງ", "湄公河"), (r"\blaos?\b", "寮國")],
    "MV": [(r"mal[eé]\b|mal[eé].?city", "馬列"), (r"hulhu ?mal[eé]", "胡魯馬列"), (r"maafushi", "瑪夫西島"), (r"maldives", "馬爾地夫")],
    "PW": [(r"koror", "科羅"), (r"peleliu", "貝里琉島"), (r"\bpalau\b", "帛琉")],
    "KH": [(r"siem ?reap|សៀមរាប", "暹粒"), (r"\bangkor\b|អង្គរ", "吳哥"), (r"wat bo\b", "瓦波路"), (r"pub street", "酒吧街"), (r"cambodia", "柬埔寨")],
}
LOCAL_AREAS = {k: [(re.compile(a, re.I), b) for a, b in v] for k, v in LOCAL_AREAS.items()}
AREAS = [("สยาม|Siam", "暹羅"), ("สุขุมวิท|Sukhumvit", "蘇坤蔚"), ("สีลม|Silom", "是隆 席隆"), ("อโศก|Asoke", "阿索克"), ("ทองหล่อ|Thong ?lo", "通羅"), ("เอกมัย|Ekkamai", "伊卡邁"), ("เยาวราช|Yaowarat", "唐人街 耀華力"), ("ประตูน้ำ|Pratunam", "水門"), ("นิมมาน|Nimman", "尼曼"), ("เชียงใหม่|Chiang ?Mai", "清邁"),
         ("ภูเก็ต|Phuket", "普吉"), ("พัทยา|Pattaya", "芭達雅"), ("กรุงเทพ|Bangkok", "曼谷"), ("Sài Gòn|Saigon", "西貢 胡志明"), ("Hà Nội|Hanoi", "河內"), ("Hội An|Hoi An", "會安"), ("Đà Nẵng|Da ?nang", "峴港"), ("Nha Trang", "芽莊"), ("Phú Quốc|Phu Quoc", "富國島"), ("Đà Lạt|Dalat|Da Lat", "大叻"),
         ("Tsim Sha Tsui|TST", "尖沙咀"), ("Mong ?Kok", "旺角"), ("Causeway Bay", "銅鑼灣"), ("Wan ?chai", "灣仔"), ("Sham Shui Po", "深水埗"), ("Orchard", "烏節路"), ("Chinatown", "牛車水 唐人街"), ("Bugis", "武吉士"), ("Sentosa", "聖淘沙"), ("Clarke Quay", "克拉碼頭"), ("Little India", "小印度"),
         ("Bukit Bintang", "武吉免登 星光大道"), ("KLCC", "雙子星"), ("Penang|Georgetown", "檳城"), ("Makati", "馬卡蒂"), ("BGC|Bonifacio", "BGC"), ("Boracay", "長灘島"), ("Cebu", "宿霧")]
AREAS = [(re.compile(a, re.I), b) for a, b in AREAS]
