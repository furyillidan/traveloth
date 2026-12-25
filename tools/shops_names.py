"""台灣人怎麼叫這些名店、景點（shops_abroad.py 併進去）。

2026-12-25 直接拿約 1,100 個有名的店和景點的中文名在 19 個城市查，叫不出來的補在這裡：
- SHOPS：店有收、只是名字是日文、韓文（店名的一部分, 中文名）。中文名連起來寫，不要有空格。
- SIGHTS：來源沒有、或名字對不上的景點（名字, 種類, 中文名, 緯度, 經度），座標都跟 OpenStreetMap 核對過。
已經有介紹的景點不放這裡：網站的 gen_info.py 有 LISTED（列進搜尋）和 ALIASES（別的叫法）。
"""

SHOPS = {
    "JP": [
        ("六厘舎", "六厘舍 沾麵"), ("根室花まる", "根室花丸"), ("すきやばし次郎", "數寄屋橋次郎"), ("矢場とん", "矢場豬排 矢場炸豬排"), ("富士そば", "富士蕎麥麵 名代富士蕎麥麵"), ("つな八", "新宿綱八 天婦羅綱八 天婦羅新宿綱八"),
        ("ブルーボトル|Blue Bottle|BLUE BOTTLE", "藍瓶 藍瓶咖啡"), ("東京ばな奈", "東京香蕉"), ("ガンダム|GUNDAM|Gundam", "鋼彈"), ("すき焼|すきやき", "壽喜燒"), ("金龍ラーメン", "金龍拉麵"), ("どうとんぼり神座|神座", "神座拉麵"), ("本家大たこ", "本家大章魚燒 大章魚"),
        ("^千房|お好み焼.*千房", "大阪燒千房"), ("元禄寿司", "元祿壽司 元祖迴轉壽司"), ("りくろー", "老爺爺起司蛋糕 老爺爺蛋糕 陸郎老爺爺"), ("[%％] ?A(RABICA|rabica)|アラビカ", "阿拉比卡 百分比咖啡 %咖啡"), ("豆水楼", "豆水樓 豆腐料理"), ("出町ふたば", "出町雙葉 豆大福"),
        ("名代とんかつ ?かつくら|かつくら", "名代豬排 勝藏 名代勝藏"), ("因幡うどん", "因幡烏龍麵"), ("だるま", "達摩"), ("(成吉思汗|ジンギスカン) ?だるま", "達摩成吉思汗"), ("奥芝商店", "奧芝商店"), ("サッポロビール園", "札幌啤酒園"),
        ("ステーキ(ハウス)?88|88 ?ステーキ", "88牛排"), ("ジャッキーステーキ", "傑克牛排"), ("世界の山ちゃん", "世界的山將"), ("コメダ", "科莫達 客美多 客美多咖啡"), ("ルタオ|LeTAO", "小樽洋菓子舖"), ("俺の(フレンチ|イタリアン|割烹|やきとり|焼肉|Bakery)", "俺的 俺的餐廳"),
        ("スシロー", "壽司郎"), ("くら寿司", "藏壽司"), ("はま寿司", "HAMA壽司 濱壽司"), ("すしざんまい", "壽司三昧"), ("吉野家", "吉野家"), ("丸亀製麺", "丸龜製麵"), ("いきなり!?！?ステーキ", "立食牛排"), ("やよい軒", "彌生軒"), ("大戸屋", "大戶屋"), ("天下一品", "天下一品"),
        ("鳥貴族", "鳥貴族"), ("磯丸水産", "磯丸水產"), ("塚田農場", "塚田農場"), ("ペッパーランチ", "胡椒廚房"), ("サイゼリヤ", "薩莉亞"), ("モスバーガー", "摩斯漢堡"), ("ロッテリア", "儂特利"), ("ミスタードーナツ", "Mister甜甜圈 MisterDonut"), ("リンツ", "瑞士蓮"), ("ピエール・エルメ", "PierreHermé 馬卡龍"),
        ("ゴーゴーカレー", "GoGo咖哩"), ("CoCo ?壱|ココイチ", "CoCo壹番屋"), ("牛(カツ|かつ) ?もと村", "牛排本村 炸牛排本村 本村炸牛排"), ("あさくさ? ?今半|今半", "今半"), ("串カツ ?だるま|だるま.*串", "串炸達摩"), ("一風堂", "一風堂"), ("資さん", "資先生烏龍麵"),
    ],
    "KR": [
        ("^토속촌 ?삼계탕|^토속촌$", "土俗村 土俗村蔘雞湯"), ("진옥화", "陳玉華 陳玉華一隻雞"), ("^본죽", "本粥"), ("서서갈비|서서먹는", "站著吃烤肉 站著吃烤排骨"), ("신촌.*서서|연남서서", "新村站著吃烤肉"), ("왕비집", "王妃家"), ("신선설농탕", "神仙雪濃湯"), ("이문설농탕", "里門雪濃湯"), ("네네치킨", "NENE炸雞 NENE"),
        ("교촌", "校村 校村炸雞 橋村炸雞"), ("쌍둥이돼지국밥", "雙胞胎豬肉湯飯"), ("수변최고", "水邊最高豬肉湯飯 水邊最高"), ("씨앗호떡", "種子糖餅 堅果糖餅"), ("이삭토스트", "Isaac吐司 Isaac"), ("하동관", "河東館"), ("명동교자", "明洞餃子"), ("새마을식당", "新村食堂 新馬乙食堂"), ("한신포차", "韓信布帳馬車"),
        ("백종원", "白種元"), ("홍콩반점", "香港飯店 香港飯店0410"), ("육전식당", "肉典食堂"), ("맛찬들", "滿燦德 五花肉"), ("하남돼지집", "河南豬肉"), ("엽기떡볶이", "獵奇辣炒年糕"), ("신전떡볶이", "新前辣炒年糕"), ("죠스떡볶이", "鯊魚辣炒年糕"), ("투썸플레이스", "TwosomePlace ATwosomePlace"), ("이디야", "EDIYA"), ("메가(MGC)?커피|메가엠지씨", "MEGA咖啡"),
        ("빽다방", "白茶房 白種元咖啡"), ("컴포즈", "COMPOSE咖啡"), ("할리스", "HOLLYS"), ("엔제리너스", "天使咖啡"), ("설빙", "雪冰"), ("성심당", "聖心堂"), ("국제시장", "國際市場"), ("원할머니", "元奶奶菜包肉"), ("놀부", "孬夫部隊鍋 孬夫"), ("봉추찜닭", "鳳雛燉雞"), ("감자탕", "馬鈴薯排骨湯"), ("고봉민", "高峰民飯捲"), ("바르다 ?김선생", "金先生飯捲"),
    ],
    "HK": [
        (r"^yung kee( restaurant)?$|鏞記", "鏞記 鏞記酒家 燒鵝"), (r"jenny'?s? (bakery|cookies)", "珍妮曲奇 小熊餅乾 珍妮小熊"), (r"^sang kee congee|生記粥|生記清湯", "生記粥品"), (r"^london restaurant", "倫敦大酒樓"), (r"duddell", "都爹利會館"), (r"australia(n)? dairy|澳洲牛奶", "澳洲牛奶公司"), (r"kau kee|九記", "九記牛腩"), (r"mak'?s noodle|麥奀", "麥奀雲吞麵"),
        (r"tim ho wan|添好運", "添好運"), (r"^lin heung|蓮香", "蓮香樓 蓮香居"), (r"^luk yu", "陸羽茶室"), (r"kam'?s roast", "甘牌燒鵝"), (r"yat lok", "一樂燒鵝"), (r"joy hing", "再興燒臘"), (r"lan fong yuen", "蘭芳園"), (r"tsui wah", "翠華 翠華餐廳"), (r"tai hing", "太興"), (r"tam ?jai|譚仔", "譚仔 譚仔米線 譚仔三哥"), (r"café de coral|cafe de coral", "大家樂"), (r"fairwood", "大快活"), (r"maxim'?s mx|美心", "美心"),
        (r"bakehouse", "Bakehouse蛋塔 酸種蛋塔"), (r"tai cheong", "泰昌餅家 蛋塔"), (r"kee wah", "奇華餅家"), (r"honolulu", "檀島咖啡餅店 檀島"), (r"mammy pancake", "媽咪雞蛋仔"),
    ],
    "MO": [(r"margaret'?s caf", "瑪嘉烈蛋塔 瑪嘉烈"), (r"lord stow", "安德魯蛋塔 安德魯"), (r"tai lei loi", "大利來記 豬扒包"), (r"pastelaria koi kei|koi kei", "鉅記"), (r"yee shun|義順", "義順牛奶公司")],
    "TH": [
        ("ผัดไทยประตูผี|thip ?samai|ทิพย์สมัย", "鬼門炒粿條 鬼門炒河粉"), ("เจ๊ไฝ|jay ?fai|raan jay", "痣姐 痣姐熱炒"), ("king power|คิงเพาเวอร์", "王權 王權免稅店"), ("jim thompson", "吉姆湯普森 金湯普森 泰絲"), ("savoey", "上味泰餐館 Savoey上味"), ("somboon|สมบูรณ์โภชนา", "建興酒家 建興"), ("go-?ang|โกอ่าง", "水門雞飯 紅大哥水門雞飯 紅大哥"),
        ("ตลาดนัดรถไฟ|train (night )?market", "拉差達火車夜市 火車夜市"), ("ขาหมูช้างเผือก|cowboy hat", "鳳飛飛豬腳 鳳飛飛豬腳飯"), ("^after you|อาฟเตอร์ ?ยู", "AfterYou 甜點 蜜糖吐司"), ("mae varee|แม่วารี", "MaeVaree 芒果糯米飯"), ("^mk( restaurants?| gold| live)?$|เอ็มเค", "MK MK火鍋"), ("chatramue|cha ?tra ?mue|ชาตรามือ", "手標 手標泰奶"),
        ("khao ?soi|ข้าวซอย", "泰北金麵 金麵"), ("ristr8to", "Ristr8to 拉花咖啡"), ("greyhound", "灰狗餐廳"), ("inthanin", "Inthanin咖啡"), ("café amazon|cafe amazon|คาเฟ่ ?อเมซอน", "亞馬遜咖啡"),
    ],
    "SG": [
        (r"no signboard|无招牌", "無招牌海鮮"), (r"328 katong", "328加東叻沙 加東叻沙"), (r"chiffon|pandan cake", "班蘭蛋糕 戚風蛋糕"), (r"bengawan solo", "班蘭蛋糕"), (r"lim chee guan", "林志源 林志源肉乾"), (r"bee cheng hiang", "美珍香 肉乾"), (r"tian tian hainan", "天天海南雞飯"), (r"boon tong kee|文东记", "文東記 文東記雞飯"), (r"song fa|松发", "松發肉骨茶 松發"),
        (r"founder bak kut", "發起人肉骨茶"), (r"ya kun|亚坤", "亞坤 亞坤咖椰吐司"), (r"toast box|土司工坊", "土司工坊"), (r"jumbo seafood|珍宝海鲜", "珍寶海鮮"), (r"hawker chan|了凡", "了凡 了凡油雞飯"), (r"zam zam", "ZamZam煎餅 印度煎餅"), (r"hai ?di ?lao|海底捞", "海底撈"), (r"long beach (seafood|@)", "長堤海鮮"),
    ],
    "MY": [
        (r"ho kow", "何九茶店 何九"), (r"lot ?10.*hutong|hutong.*lot ?10", "十號胡同"), (r"w\.? ?a\.? ?w|wong ah wah|黄亚华|黃亞華", "黃亞華 黃亞華小食店 烤雞翅"), (r"kim lian kee|金莲记|金蓮記", "金蓮記 福建麵"), (r"sun fong|新峰", "新峰肉骨茶"), (r"village park", "VillagePark椰漿飯"), (r"old ?town white", "舊街場 舊街場白咖啡"), (r"hai ?di ?lao|海底捞", "海底撈"), (r"nam heong|南香", "南香 南香雞飯"),
    ],
    "VN": [
        (r"trung nguy[eê]n", "中原咖啡 G7咖啡"), (r"^highlands", "高地咖啡"), (r"cộng cà ?phê|cong ca ?phe", "Cong咖啡 共咖啡 CongCaphe"), (r"ph[uú]c long", "福隆茶 福隆"), (r"secret garden", "祕密花園"), (r"bún chả hương liên|bun cha huong lien", "歐巴馬 歐巴馬烤肉米線 歐巴馬米線"), (r"(cà|ca) ?ph[eê] trứng|egg coffee|café giảng|cafe giang", "雞蛋咖啡"),
        (r"madam(e)? l[aâ]n", "蘭夫人 MadamLan"), (r"huỳnh hoa|huynh hoa", "HuynhHoa法國麵包"), (r"pizza 4p", "Pizza4Ps 4Ps披薩"), (r"ph[oở] (hòa|hoa) pasteur|phở hòa", "PhoHoa"), (r"ph[oở] 2000", "柯林頓河粉"), (r"^lotte mart", "樂天超市 樂天瑪特"),
    ],
    "ALL": [(r"blue bottle", "藍瓶 藍瓶咖啡"), (r"starbucks reserve", "星巴克臻選"), (r"%\s?arabica", "阿拉比卡 百分比咖啡"), (r"din tai fung", "鼎泰豐"), (r"shake shack", "ShakeShack 搖搖漢堡"), (r"hard rock cafe", "硬石餐廳"), (r"tim hortons", "TimHortons")],
}

SIGHTS = {
    "JP": [
        ("道頓堀グリコサイン|グリコサイン|Glico Sign", "sight", "固力果 固力果看板 跑跑人", 34.6689, 135.5010), ("空庭温泉.*", "sight", "空庭溫泉 溫泉", 34.6702, 135.4598), ("(大阪市立)?(大阪くらしの今昔館|住まいのミュージアム.*)", "sight", "大阪生活今昔館 今昔館 和服體驗", 34.7105, 135.5114),
        ("りんくうプレミアム・?アウトレット", "mall", "臨空城Outlet 臨空城 暢貨中心 Outlet", 34.4061, 135.2943), ("哲学の道", "sight", "哲學之道 賞櫻", 35.0225, 135.7950), ("渋谷スクランブル交差点|渋谷駅前交差点", "sight", "澀谷十字路口 澀谷路口 全向十字路口", 35.6595, 139.7005),
        ("トロッコ嵯峨駅|嵯峨野(観光鉄道|トロッコ列車)", "sight", "嵯峨野小火車 嵐山小火車 觀光小火車", 35.0186, 135.6808), ("恵文社(一乗寺店)?", "gift", "惠文社 惠文社書店 書店", 35.0439, 135.7848), ("箕面大?滝", "sight", "箕面瀑布 箕面大瀑布 賞楓", 34.8539, 135.4720),
        ("ナゴパイナップルパーク", "sight", "名護鳳梨園 鳳梨園 名護鳳梨公園", 26.6166, 127.9706), ("なんばパークス", "mall", "難波公園 難波Parks 難波購物公園", 34.6617, 135.5019), ("(東京)?ソラマチ|東京スカイツリータウン・?ソラマチ", "mall", "晴空街道 晴空塔商場 東京晴空街道", 35.7102, 139.8109), ("でんでんタウン|日本橋でんでんタウン", "market", "日本橋電器街 大阪電器街", 34.6592, 135.5058), ("音羽の滝", "sight", "音羽瀑布 音羽之瀧", 34.9944, 135.7853),
        ("おきなわワールド(文化王国)?( ?玉泉洞)?", "sight", "沖繩世界 沖繩文化王國", 26.1394, 127.7500), ("真栄田岬|青の洞窟", "sight", "青之洞窟 藍洞 真榮田岬 浮潛", 26.4428, 127.7735),
        ("レゴランド・?ジャパン(・?リゾート)?|LEGOLAND Japan.*", "sight", "日本樂高樂園 樂高樂園 名古屋樂高樂園", 35.0503, 136.8436), ("元祖さっぽろラーメン横丁", "market", "拉麵橫丁 札幌拉麵橫丁 元祖札幌拉麵橫丁", 43.0546, 141.3543), ("(北海道庁旧本庁舎|北海道庁赤れんが庁舎|赤れんが庁舎).*", "sight", "北海道舊道廳 舊道廳 紅磚廳舍 北海道廳舊本廳舍", 43.0639, 141.3480),
        ("三井アウトレットパーク ?札幌北広島", "mall", "札幌三井Outlet 三井Outlet 北廣島Outlet 暢貨中心", 42.9713, 141.4709),
    ],
    "KR": [
        ("토속촌 ?삼계탕|Tosokchon Samgyetang", "food", "土俗村 土俗村蔘雞湯 蔘雞湯 人蔘雞", 37.5777, 126.9716),
        ("신세계백화점 본점|신세계백화점 ?(본점|명동점)", "mall", "新世界百貨 新世界百貨總店 新世界", 37.5610, 126.9812), ("이화여자대학교", "sight", "梨花女子大學 梨大", 37.5644, 126.9466), ("선릉(과 ?정릉)?|서울 선릉과 정릉|선정릉", "sight", "宣陵 宣陵與靖陵 宣靖陵 世界遺產", 37.5090, 127.0489), ("기장시장", "market", "機張市場 帝王蟹", 35.2436, 129.2151),
    ],
    "HK": [("(Ap Liu Street|鴨寮街).*", "market", "鴨寮街 電子產品 跳蚤市場", 22.3302, 114.1619)],
    "MO": [("福隆新街|Rua da Felicidade", "sight", "福隆新街 老街", 22.1943, 113.5376)],
    "TH": [
        ("วัดร่องขุ่น( เชียงราย)?|(Wat Rong Khun|White Temple)( Chiang ?Rai)?", "temple", "白廟 清萊白廟 靈光寺", 19.8241, 99.7630), ("วัดร่องเสือเต้น.*|(Wat )?Rong Suea Ten( Temple)?|Blue Temple.*", "temple", "藍廟 清萊藍廟", 19.9234, 99.8418), ("(พิพิธภัณฑ์)?บ้านดำ|(Baan ?Dam|Black House).*", "sight", "黑屋 清萊黑屋 黑屋博物館", 19.9912, 99.8610),
        ("(วัด|Wat )(ห้วยปลากั้ง|Huay Pla Kang|Huai Pla Kang).*", "temple", "觀音寺 清萊觀音寺 白觀音", 19.9490, 99.8066), ("หอนาฬิกา(เชียงราย)?|(Chiang ?Rai )?Clock Tower( Chiang ?Rai)?", "sight", "清萊鐘樓 金色鐘樓 鐘塔", 19.9072, 99.8310), ("สิงห์ปาร์ค.*|Singha Park.*", "sight", "辛哈公園 獅子公園 清萊茶園", 19.8601, 99.7345),
        ("ตลาดร่มหุบ.*|Mae ?klong Railway Market.*", "market", "美功鐵道市場 美功鐵道市集 鐵道市場 收傘市場", 13.4078, 100.0002), ("ตลาดน้ำอัมพวา|Amphawa Floating Market", "market", "安帕瓦水上市場 安帕瓦 水上市場", 13.4251, 99.9551), ("ตลาดน้ำดำเนินสะดวก.*|Damnoen Saduak.*Market.*", "market", "丹嫩莎多水上市場 丹嫩沙多水上市場 水上市場", 13.5195, 99.9592),
        ("เสาชิงช้า|(The )?Giant Swing", "sight", "大鞦韆 大秋千", 13.7519, 100.5013), ("ศูนย์ทำร่มบ่อสร้าง.*|(Bo ?Sang )?Umbrella Making Cent(er|re)", "sight", "艷陽雨傘村 雨傘村 博桑雨傘村", 18.7646, 99.0820),
        ("Sunday (Night|Walking Street) Market|(Chiang Mai )?Sunday Walking Street|ถนนคนเดิน ?ท่าแพ", "market", "週日夜市 清邁週日夜市 夜市", 18.7879, 98.9923), ("Saturday (Night|Walking Street) Market|(Chiang Mai )?Saturday Walking Street|ถนนคนเดิน ?วัวลาย", "market", "週六夜市 清邁週六夜市 夜市", 18.7809, 98.9879),
        ("(ตลาด)?จริงใจ ?(Farmers.? )?Market.{0,14}(เชียงใหม่)?|Jing ?Jai (Farmers? ?)?Market( Chiang ?Mai)?|ตลาดจริงใจ", "market", "真心市集 清邁真心市集 JingJai", 18.8079, 98.9949), ("Wat Suan Dok|วัดสวนดอก.*", "temple", "松達寺 花園寺 白塔", 18.7883, 98.9679),
    ],
    "VN": [
        ("Lotte Mart( Đà Nẵng| Da Nang)?", "mall", "樂天超市 樂天瑪特 峴港樂天超市", 16.0349, 108.2292), ("(Làng gốm )?Bát Tràng|Bat Trang (Pottery|Ceramic) Village", "sight", "鉢鎮 缽場 陶瓷村 陶藝村", 20.9790, 105.9137),
        ("(Phố đi bộ|Đường đi bộ) Nguyễn Huệ|Nguyen Hue Walking Street", "sight", "阮惠街 阮惠步行街", 10.7735, 106.7042), ("Nhà Hát Múa Rối Nước Rồng Vàng|(The )?Golden Dragon Water Puppet.*", "sight", "金龍水上木偶 金龍水上木偶劇院 飛龍水上木偶 水上木偶戲", 10.7762, 106.6925), ("Nhà hát Múa rối (nước )?Thăng Long|Thang Long Water Puppet.*", "sight", "升龍水上木偶 昇龍水上木偶劇院 水上木偶戲", 21.0317, 105.8535),
        ("Chợ Bình Tây|Binh Tay Market", "market", "平西市場", 10.7490, 106.6509), ("(Di tích )?(Nhà tù )?Hỏa Lò|Hoa Lo Prison.*", "sight", "火爐監獄 河內希爾頓 華盧監獄", 21.0254, 105.8464), ("Phố Tạ Hiện|(Ta Hien )?Beer Street", "sight", "啤酒街 謝現街 酒吧街", 21.0346, 105.8521), ("Chợ đêm Sơn Trà|Son Tra Night Market", "market", "山茶夜市 夜市", 16.0607, 108.2319),
        ("Chùa Cầu|Japanese (Covered )?Bridge", "sight", "會安日本橋 日本橋 來遠橋", 15.8771, 108.3260), ("Rừng dừa Bảy Mẫu|Rừng Dừa Bảy Mẫu|(Bay Mau )?Coconut (Village|Forest)", "sight", "迦南島 椰林船 竹籃船 椰子船", 15.8906, 108.3597),
    ],
    "MY": [("Masjid Putra|Putra Mosque", "sight", "粉紅清真寺 布特拉清真寺 水上清真寺 布城", 2.9361, 101.6891)],
    "SG": [("Skyline Luge( Sentosa| Singapore)?", "sight", "斜坡滑車 聖淘沙斜坡滑車", 1.2550, 103.8174)],
}

# 歐洲、美國、澳洲（2026-12-25，拿約 980 個名字在 18 個城市查）。
SHOPS.update({
    "FR": [(r"^angelina( paris)?$", "安潔麗娜 蒙布朗"), (r"escargot", "田螺 法國田螺")],
    "GB": [(r"^flat iron(?! burger)", "平鐵牛排"), (r"english breakfast", "英式早餐"), (r"burger (&|and) lobster", "龍蝦堡"), (r"battersea power station", "巴特西發電站")],
    "IT": [(r"carbonara", "卡邦尼 奶油培根義大利麵 培根蛋麵"), (r"^giolitti", "萬神殿冰淇淋 焦利蒂")],
    "ES": [(r"paella|arros(s|er)|arroc", "燉飯 西班牙燉飯 海鮮飯")],
    "NL": [(r"pannenk|pannek|pancake|poffert", "荷式鬆餅 荷蘭鬆餅 鬆餅")],
    "CZ": [(r"zlat[eé]ho tygra|golden tiger", "金虎 金虎酒吧"), (r"caf[eé] louvre", "羅浮宮咖啡 羅浮咖啡館")],
    "AT": [(r"caf[eé] sacher|^sacher|sacher eck", "薩赫咖啡館 薩赫蛋糕 沙河蛋糕"), (r"^(caf[eé] )?demel$", "德梅爾 德梅爾咖啡館"), (r"plachutta|tafelspitz", "水煮牛肉 清燉牛肉")],
    "US": [
        (r"peter luger", "彼得魯格牛排 彼得盧格牛排館"), (r"magnolia bakery", "木蘭花烘焙 木蘭花蛋糕店 香蕉布丁"), (r"lobster", "龍蝦 龍蝦捲"), (r"gordon ramsay.*hell'?s kitchen|^hell'?s kitchen$", "地獄廚房"), (r"marugame", "丸龜 丸龜製麵 Marukame"), (r"shrimp", "蒜味蝦 蝦飯"),
        (r"\bpoke(?!r|mon|món|zone|moto)", "夏威夷蓋飯 生魚蓋飯"), (r"crab", "螃蟹"), (r"starbucks reserve roastery", "星巴克臻選烘焙工坊"), (r"^first starbucks|original starbucks|starbucks.*(1912|pike place)", "星巴克創始店 第一家星巴克"), (r"coca.?cola", "可口可樂"),
    ],
    "AU": [(r"(hot )?jam do(ugh)?nut|american doughnut", "果醬甜甜圈")],
})
# 吃的以外、名字看得出來的（店名的一部分, 中文名）；表裡本來就有的景點加別的叫法也放這裡。
PLACES = {
    "FR": [(r"^trocad[eé]ro$|^palais de chaillot", "夏佑宮 夏樂宮 投卡德侯")],
    "GB": [(r"^sky garden$", "天空花園"), (r"^stamford bridge$", "斯坦福橋 斯坦福橋球場 切爾西球場"), (r"^battersea power station$", "巴特西發電站 巴特西發電廠")],
    "IT": [(r"^gianicolo$", "雅尼庫倫山 賈尼科洛山")],
    "ES": [(r"barceloneta", "巴塞隆塔 巴塞羅內塔")],
    "NL": [(r"^bloemenmarkt", "浮動花市 花市"), (r"^albert cuyp", "阿爾伯特市場 阿爾伯特蓋普市場"), (r"^vondelpark", "沃德公園 冯德爾公園 馮德爾公園"), (r"^nemo science", "NEMO科學博物館"), (r"tassenmuseum", "皮包博物館 包包博物館"), (r"^(de )?bijenkorf( amsterdam)?$", "女王百貨 蜂巢百貨")],
    "CZ": [(r"^跳舞的房子$|^dancing house$", "跳舞房子 會跳舞的房子"), (r"^lennon wall$", "約翰藍儂牆 藍儂牆")],
    "AT": [(r"^百水公寓$|^hundertwasserhaus$", "百水屋"), (r"^musikverein$", "音樂協會 維也納音樂協會 金色大廳"), (r"^spanische hofreit", "西班牙騎術學校 西班牙馬術學校")],
    "US": [
        (r"^top of the rock$", "峭石之巔"), (r"^edge nyc$", "Edge觀景台 哈德遜廣場 哈德遜城市廣場"), (r"^warner bros\. studio tour", "華納兄弟 華納兄弟片場 華納片場"), (r"^academy museum of motion", "奧斯卡博物館 奧斯卡電影博物館"), (r"^拉布雷亞瀝青坑$|la brea tar pits", "石油坑 瀝青坑"),
        (r"^palace of fine arts$", "藝術宮殿 藝術宮"), (r"^16th avenue tiled steps$", "16街階梯 十六街階梯 彩繪階梯"), (r"^百樂宮水舞$|^fountains of bellagio$", "百樂宮噴泉 水舞"), (r"^paris las vegas hotel", "巴黎酒店 巴黎鐵塔"), (r"^(the )?strat$", "高空塔 雲霄塔 平流層塔"),
        (r"^(the )?forum shops$", "論壇購物中心 凱薩宮購物中心"), (r"^cirque du soleil", "太陽劇團 太陽馬戲團 O秀 KA秀"), (r"^ala moana cent", "阿拉莫阿納 阿拉莫阿那 阿拉莫納購物中心"), (r"^ala moana beach", "阿拉莫阿納海灘"), (r"^hanauma bay$", "恐龍灣 浮潛"), (r"^don quijote", "唐吉訶德 唐吉軻德 超市"), (r"^ross( dress|$)", "Ross 折扣"),
        (r"^chihuly garden", "奇胡利玻璃藝術園 奇胡利玻璃花園"), (r"^the spheres$", "亞馬遜星球 亞馬遜溫室 亞馬遜球體"), (r"^fremont troll$", "弗里蒙特巨魔 橋下巨魔"), (r"^gas works park$", "煤氣廠公園 瓦斯工廠公園"),
    ],
    "AU": [
        (r"^luna park", "月神公園"), (r"^chinese garden of friend", "中國友誼花園 誼園"), (r"^paddy'?s market", "派迪斯市場 帕迪市場 帕迪斯市場"), (r"^watsons bay$", "沃森灣 屈臣灣 屈臣氏灣"), (r"^flinders street station$", "福林德斯街車站 弗林德斯街車站"), (r"^eureka tower$", "尤利卡塔 尤里卡大樓"),
        (r"^fitzroy gardens$", "費茲洛花園 菲茨羅伊花園"), (r"^degraves street$", "德格雷夫街 咖啡巷"), (r"^streets beach$", "人工沙灘 南岸人工沙灘"), (r"^wheel of brisbane$", "布里斯本之輪 布里斯本摩天輪"), (r"^eat street", "伊特街市集 貨櫃市集 夜市"), (r"wet.?n.?wild", "狂野水世界 水上樂園"),
        (r"^cairns esplanade lagoon$", "凱恩斯人工湖 埃斯普拉納德 濱海人工湖"), (r"^skyrail", "天空之軌 空中纜車 熱帶雨林纜車"), (r"^rusty'?s market", "拉斯蒂市場 魯斯提市場"),
    ],
}
SIGHTS.update({
    "IT": [("(Museo dei Frati Cappuccini e )?Cripta (Ossario|dei Cappuccini)|Museo e Cripta dei.*Cappuccini|Capuchin Crypt", "sight", "骷髏教堂 人骨教堂 嘉布遣會博物館", 41.9048, 12.4886)],
    "ES": [("El (Món Neix en Cada Besada|Petó.*)|Kiss of Freedom", "sight", "接吻牆 親吻牆 馬賽克牆", 41.3852, 2.1748)],
    "NL": [("(De )?(9|Negen) Straatjes|The Nine Streets", "sight", "九條小街 九小街 逛街", 52.3706, 4.8856)],
    "US": [
        ("Staten Island Ferry( - Whitehall Terminal| Whitehall Terminal)?", "sight", "史泰登島渡輪 史坦頓島渡輪 免費渡輪 自由女神", 40.7010, -74.0130), ("Nintendo (NY|New York|NYC)( Store)?", "gift", "Nintendo 任天堂 任天堂專賣店", 40.7580, -73.9794), ("(The )?Friends Experience.*", "sight", "朋友公寓 六人行", 40.7394, -73.9850),
        ("Paul Smith( Los Angeles| LA)?|(The )?Pink Wall", "sight", "粉紅牆 拍照", 34.0839, -118.3688), ("Welcome to (Fabulous )?Las Vegas( Sign)?", "sight", "歡迎標誌 拉斯維加斯歡迎標誌", 36.0821, -115.1728), ("Hoover Dam", "sight", "胡佛水壩", 36.0157, -114.7381), ("Tantalus Lookout|Pu.?u .?Ualaka.?a.*", "sight", "坦特拉斯山 坦塔勒斯山 觀景台 夜景", 21.3134, -157.8229),
        ("Original Starbucks|First Starbucks|Starbucks Pike Place.*", "cafe", "星巴克創始店 第一家星巴克 星巴克一號店 星巴克 咖啡", 47.6100, -122.3426),
        ("Pioneer Square( Pergola)?", "sight", "先鋒廣場 拓荒者廣場 老城區", 47.6019, -122.3339),
    ],
    "AU": [
        ("Mrs\\.? Macquarie.?s Chair", "sight", "麥考利夫人石椅 麥考利夫人座椅 麥格理夫人椅", -33.8597, 151.2226), ("Barangaroo( Reserve)?", "sight", "巴朗加魯 巴蘭加魯", -33.8585, 151.2013), ("Currumbin (Wildlife )?Sanctuary", "sight", "可倫賓野生動物保護區 可倫賓 無尾熊 袋鼠", -28.1374, 153.4854),
        ("Kuranda( Village)?", "sight", "庫蘭達 庫蘭達小鎮 庫蘭達火車", -16.8188, 145.6364), ("Kuranda Koala Gardens", "sight", "庫蘭達無尾熊園 無尾熊", -16.8188, 145.6327), ("Palm Cove( Beach)?", "sight", "棕櫚灣 棕櫚灣海灘 海灘", -16.7445, 145.6710), ("Green Island( National Park)?", "sight", "綠島 大堡礁 浮潛 外堡礁", -16.7591, 145.9716), ("Fitzroy Island( National Park)?", "sight", "菲茨羅伊島 大堡礁 浮潛", -16.9300, 145.9895),
    ],
})
