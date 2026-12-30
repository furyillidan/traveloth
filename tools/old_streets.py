"""各國有名的老街、老城（App 主題分頁「老街散步」用，2026-12-30）；名字看不出是老街的靠這張表。給 gen_info.py 用。

- 一行一個：中文名（後面可以用 / 加別的叫法，例如日文，跟 Apple 地圖的對得上才不會列兩次） | 英文名 | 緯度 | 經度 | 維基資料編號（沒有就空著，只列名字和位置，沒有介紹）。
- 座標先跟維基資料、OpenStreetMap 核對過（差 150 公尺以上的改正），是大概的中心。
- 加一行就好，不用更新 App；名字本身就是「〇〇老街」「〇〇商店街」「〇〇古城」的 App 自己認得，不用加。
"""
TEXT = """
東茶屋街/ひがし茶屋街 | Higashi Chaya District | 36.5724 | 136.6667 | Q5897562
主計町茶屋街 | Kazuemachi Chaya District | 36.5727 | 136.6640 | Q11368794
西茶屋街/にし茶屋街 | Nishi Chaya District | 36.5569 | 136.6474
長町武家屋敷跡 | Nagamachi | 36.5647 | 136.6505 | Q11653513
高山三町老街/三町筋/さんまち通り/古い町並 | Sanmachi | 36.1420 | 137.2595
川越藏造老街 | Kawagoe Kurazukuri Street | 35.9235 | 139.4830
妻籠宿 | Tsumago-juku | 35.5770 | 137.5950 | Q1079904
馬籠宿 | Magome-juku | 35.5270 | 137.5680 | Q1433284
奈良井宿 | Narai-juku | 35.9630 | 137.8120 | Q3336018
大內宿 | Ouchi-juku | 37.3340 | 139.8610 | Q3594058
倉敷美觀地區 | Kurashiki Bikan historical quarter | 34.5960 | 133.7710 | Q11386772
奈良町 | Naramachi | 34.6780 | 135.8300 | Q11274524
祇園 | Gion | 35.0037 | 135.7750 | Q926312
犬山城下町 | Inuyama castle town | 35.3850 | 136.9400
伊勢托福橫丁 | Okage Yokocho | 34.4630 | 136.7230
角館武家屋敷 | Kakunodate | 39.5990 | 140.5620 | Q2054493
郡上八幡城下町 | Gujo Hachiman | 35.7490 | 136.9590
飛驒古川 瀨戶川與白壁土藏街 | Hida-Furukawa | 36.2350 | 137.1873
近江八幡 八幡堀 | Hachiman-bori | 35.1396 | 136.0881
鞆之浦 | Tomonoura | 34.3830 | 133.3830 | Q8194022
尾道坂道老街 | Onomichi | 34.4106 | 133.2005
竹原町並保存地區 | Takehara historic district | 34.3465 | 132.9100
津和野殿町通 | Tsuwano | 34.4660 | 131.7730
萩城下町 | Hagi castle town | 34.4110 | 131.3930 | Q24563718
內子町並保存地區 | Uchiko | 33.5550 | 132.6533
日田豆田町 | Mameda-machi | 33.3270 | 130.9360
臼杵二王座歷史之道 | Nioza Historical Road | 33.1187 | 131.7986
函館元町 | Motomachi | 41.7648 | 140.7110
小樽堺町通 | Sakaimachi Street | 43.1925 | 141.0062
北野異人館街 | Kitano-cho | 34.7010 | 135.1900 | Q5363751
谷中銀座 | Yanaka Ginza | 35.7277 | 139.7650
柴又帝釋天參道 | Shibamata | 35.7580 | 139.8780
仲見世通/仲見世商店街/仲見世 | Nakamise-dori | 35.7125 | 139.7965
佐原老街 | Sawara | 35.8891 | 140.4975
知覽武家屋敷 | Chiran | 31.3770 | 130.4430 | Q11545903
竹富島 | Taketomi | 24.3300 | 124.0880 | Q474560
壺屋通 | Tsuboya | 26.2130 | 127.6920
有松 | Arimatsu | 35.0680 | 136.9710 | Q4790689
伊根舟屋 | Ine funaya | 35.6749 | 135.2888
北村韓屋村/북촌한옥마을 | Bukchon Hanok Village | 37.5826 | 126.9836 | Q490981
首爾西村 | Seochon | 37.5790 | 126.9710 | Q13902883
益善洞 | Ikseon-dong | 37.5740 | 126.9900 | Q16188499
仁寺洞 | Insa-dong | 37.5740 | 126.9850 | Q488678
全州韓屋村 | Jeonju Hanok Village | 35.8150 | 127.1530 | Q11269655
皇理團路 | Hwangnidan-gil | 35.8380 | 129.2100 | Q61092780
慶州校村 | Gyochon Village | 35.8290 | 129.2150 | Q56826922
河回村 | Hahoe Folk Village | 36.5390 | 128.5180 | Q45865
仁川中華街 | Incheon Chinatown | 37.4750 | 126.6180 | Q6014440
樂安邑城 | Naganeupseong | 34.9070 | 127.3410 | Q6958428
水原行宮洞 | Haenggung-dong | 37.2840 | 127.0126
摩羅上街 | Upper Lascar Row | 22.2845 | 114.1505 | Q839629
砵典乍街 | Pottinger Street | 22.2825 | 114.1555 | Q7235365
大澳 | Tai O | 22.2540 | 113.8640 | Q2497224
官也街 | Rua do Cunha | 22.1535 | 113.5565 | Q7375637
澳門歷史城區 | Historic Centre of Macau | 22.1935 | 113.5395 | Q2601433
福隆新街 | Rua da Felicidade | 22.1943 | 113.5376
瘋堂斜巷 | St. Lazarus Quarter | 22.1971 | 113.5449
豫園 | Yuyuan Bazaar | 31.2289 | 121.4880
田子坊 | Tianzifang | 31.2103 | 121.4641 | Q7800264
新天地 | Xintiandi | 31.2222 | 121.4708 | Q1326515
南鑼鼓巷 | Nanluoguxiang | 39.9371 | 116.3969 | Q9529545
前門大街 | Qianmen Street | 39.8960 | 116.3934
西塘 | Xitang | 30.9450 | 120.8920 | Q781255
烏鎮 | Wuzhen | 30.7440 | 120.4870 | Q1371343
周莊 | Zhouzhuang | 31.1160 | 120.8490 | Q61948
朱家角 | Zhujiajiao | 31.1100 | 121.0530 | Q198220
麗江古城 | Old Town of Lijiang | 26.8720 | 100.2340 | Q618394
大理古城 | Dali Old Town | 25.6940 | 100.1600 | Q10936844
平遙古城 | Ancient City of Pingyao | 37.2013 | 112.1764
鳳凰古城 | Fenghuang ancient town | 27.9500 | 109.6000
鼓浪嶼 | Gulangyu | 24.4470 | 118.0670 | Q1025339
寬窄巷子 | Kuanzhai Alley | 30.6662 | 104.0508
錦里 | Jinli | 30.6480 | 104.0490 | Q6202606
磁器口古鎮 | Ciqikou | 29.5833 | 106.4466 | Q5121326
平江路 | Pingjiang Road | 31.3150 | 120.6310 | Q10281548
山塘街 | Shantang Street | 31.3200 | 120.5970 | Q46606
宏村 | Hongcun | 30.0018 | 117.9825 | Q4008
回民街 | Xi'an Muslim Quarter | 34.2650 | 108.9400
河坊街 | Hefang Street | 30.2430 | 120.1680
會安古鎮 | Hoi An Ancient Town | 15.8770 | 108.3280 | Q5965459
河內老城區 | Old Quarter Hanoi | 21.0350 | 105.8500 | Q6764555
清邁古城 | Chiang Mai Old City | 18.7880 | 98.9870
曼谷唐人街 | Yaowarat Road | 13.7400 | 100.5090 | Q34053037
達叻仔 | Talat Noi | 13.7330 | 100.5130 | Q15735912
普吉老城 | Phuket Old Town | 7.8850 | 98.3880 | Q17063772
安帕瓦水上市場 | Amphawa Floating Market | 13.4260 | 99.9550 | Q16304613
清康 | Chiang Khan | 17.8970 | 101.6640 | Q475387
拷桑路 | Khaosan Road | 13.7588 | 100.4974 | Q1203550
喬治市 | George Town | 5.4150 | 100.3380 | Q61092
姓周橋 | Clan Jetties of Penang | 5.4130 | 100.3400
雞場街 | Jonker Street | 2.1955 | 102.2470 | Q12700473
怡保二奶巷 | Concubine Lane | 4.5960 | 101.0780
茨廠街 | Petaling Street | 3.1440 | 101.6975 | Q3239125
古晉亞答街 | Carpenter Street | 1.5580 | 110.3450
牛車水 | Chinatown | 1.2835 | 103.8440 | Q1318670
小印度 | Little India | 1.3066 | 103.8518 | Q2392844
甘榜格南 | Kampong Glam | 1.3020 | 103.8595 | Q4251481
哈芝巷 | Haji Lane | 1.3008 | 103.8590 | Q5639900
加東 | Katong | 1.3103 | 103.9026 | Q6377786
王城區 | Intramuros | 14.5900 | 120.9750 | Q772211
維甘 | Vigan Calle Crisologo | 17.5720 | 120.3890 | Q235004
雅加達老城 | Kota Tua Jakarta | -6.1350 | 106.8140 | Q51910893
馬里奧波羅街 | Malioboro | -7.7930 | 110.3658 | Q2742133
彭利普蘭村 | Penglipuran | -8.4220 | 115.3590 | Q59652236
龍坡邦 | Luang Prabang | 19.8900 | 102.1370 | Q190165
暹粒酒吧街 | Pub Street | 13.3546 | 103.8548
法希迪歷史街區 | Al Fahidi Historical Neighbourhood | 25.2637 | 55.3003 | Q2094764
加勒古城 | Galle Fort | 6.0270 | 80.2170 | Q2507050
蘇丹艾哈邁德 | Sultanahmet | 41.0060 | 28.9770 | Q2147870
巴拉特 | Balat | 41.0300 | 28.9480 | Q48796
加拉達 | Galata | 41.0240 | 28.9740 | Q501817
番紅花城 | Safranbolu | 41.2450 | 32.6940 | Q192501
安塔利亞老城 | Kaleiçi | 36.8845 | 30.7065 | Q5994531
布拉格老城 | Prague Old Town | 50.0870 | 14.4210 | Q748211
布拉格小城區 | Malá Strana | 50.0880 | 14.4040 | Q753289
黃金巷 | Golden Lane | 50.0920 | 14.4040 | Q1535529
庫倫洛夫 | Český Krumlov | 48.8110 | 14.3150 | Q188082
維也納舊城區 | Innere Stadt | 48.2090 | 16.3700 | Q267329
薩爾茨堡老城 | Salzburg Old Town | 47.7990 | 13.0450 | Q1621046
糧食胡同 | Getreidegasse | 47.8000 | 13.0435 | Q688477
哈修塔特 | Hallstatt | 47.5620 | 13.6490 | Q131633
因斯布魯克老城 | Innsbruck Old Town | 47.2685 | 11.3933
哥特區 | Gothic Quarter | 41.3833 | 2.1767 | Q17154
波恩區 | El Born | 41.3850 | 2.1830 | Q612854
聖十字區 | Barrio Santa Cruz | 37.3850 | -5.9890 | Q2421643
阿爾拜辛區 | Albaicín | 37.1810 | -3.5930 | Q576339
托雷多 | Toledo | 39.8580 | -4.0240 | Q5836
哥多華猶太區 | Jewish Quarter of Córdoba | 37.8795 | -4.7810 | Q9016261
拉拉丁區 | La Latina | 40.4110 | -3.7110 | Q3845152
阿爾法瑪 | Alfama | 38.7120 | -9.1300 | Q985517
上城區 | Bairro Alto | 38.7130 | -9.1450 | Q652613
里貝拉 | Ribeira | 41.1405 | -8.6130 | Q7322292
辛特拉 | Sintra | 38.7970 | -9.3900 | Q190187
越台伯河區 | Trastevere | 41.8890 | 12.4690 | Q914255
羅馬猶太區 | Roman Ghetto | 41.8920 | 12.4780 | Q527647
佛羅倫斯歷史中心 | Historic Centre of Florence | 43.7710 | 11.2540 | Q2707802
聖吉米尼亞諾 | San Gimignano | 43.4680 | 11.0430 | Q91413
西恩納 | Historic Centre of Siena | 43.3180 | 11.3310 | Q2751
拿坡里斯帕卡 | Spaccanapoli | 40.8480 | 14.2570 | Q718973
布雷拉 | Brera | 45.4720 | 9.1880 | Q426609
瑪黑區 | Le Marais | 48.8580 | 2.3600 | Q749573
蒙馬特 | Montmartre | 48.8860 | 2.3400 | Q186115
巴黎拉丁區 | Latin Quarter | 48.8500 | 2.3450 | Q321621
小法蘭西 | Petite France | 48.5805 | 7.7410 | Q965606
科爾馬 | Colmar | 48.0750 | 7.3550 | Q130994
尼斯老城 | Vieux Nice | 43.6965 | 7.2757
里昂老城 | Vieux Lyon | 45.7620 | 4.8270 | Q8399
聖米歇爾山 | Mont-Saint-Michel | 48.6360 | -1.5110 | Q20883
柯芬園 | Covent Garden | 51.5120 | -0.1230 | Q55019
紅磚巷 | Brick Lane | 51.5220 | -0.0717 | Q1194528
波特貝羅路 | Portobello Road | 51.5160 | -0.2050 | Q1813941
肉鋪街 | The Shambles | 53.9595 | -1.0800 | Q7763628
皇家一英里 | Royal Mile | 55.9500 | -3.1880 | Q852908
愛丁堡老城/愛丁堡古城 | Edinburgh Old Town | 55.9480 | -3.1910 | Q591133
維多利亞街 | Victoria Street | 55.9487 | -3.1937
拜伯里 | Bibury | 51.7590 | -1.8330 | Q856722
坦普爾酒吧區 | Temple Bar | 53.3455 | -6.2640 | Q920229
布魯日 | Historic Centre of Bruges | 51.2090 | 3.2250 | Q12994
布魯塞爾大廣場 | Grand Place | 50.8467 | 4.3525 | Q215429
約旦區 | Jordaan | 52.3740 | 4.8800 | Q1401387
九小街 | De Negen Straatjes | 52.3700 | 4.8850 | Q1980981
蘇黎世老城 | Zurich Old Town | 47.3720 | 8.5420 | Q445559
琉森老城 | Lucerne Old Town | 47.0520 | 8.3060
伯恩老城 | Old City of Bern | 46.9480 | 7.4500 | Q687973
慕尼黑老城 | Munich Old Town | 48.1370 | 11.5750 | Q445524
羅滕堡 | Rothenburg ob der Tauber | 49.3770 | 10.1790 | Q153494
海德堡老城 | Heidelberg Old Town | 49.4119 | 8.7090
紐倫堡老城 | Nuremberg Old Town | 49.4552 | 11.0728
尼古拉區 | Nikolaiviertel | 52.5170 | 13.4070 | Q703927
哈克庭院 | Hackesche Höfe | 52.5240 | 13.4020 | Q736425
新港 | Nyhavn | 55.6797 | 12.5900 | Q943946
斯德哥爾摩老城 | Gamla stan | 59.3250 | 18.0710 | Q579854
布呂根 | Bryggen | 60.3975 | 5.3245 | Q153430
塔林老城 | Tallinn Old Town | 59.4370 | 24.7450 | Q726803
里加老城 | Riga Old Town | 56.9480 | 24.1070 | Q1026415
維爾紐斯老城 | Vilnius Old Town | 54.6820 | 25.2880 | Q445649
克拉科夫老城 | Kraków Old Town | 50.0610 | 19.9380 | Q652634
卡齊米日 | Kazimierz | 50.0510 | 19.9460 | Q93706
華沙老城 | Warsaw Old Town | 52.2497 | 21.0122 | Q1139084
布達城堡區 | Buda Castle District | 47.4990 | 19.0360 | Q715781
聖安德烈 | Szentendre | 47.6690 | 19.0760 | Q390798
杜布羅夫尼克老城 | Dubrovnik Old Town | 42.6410 | 18.1080 | Q1818100
戴克里先宮 | Diocletian's Palace | 43.5080 | 16.4400 | Q322287
普拉卡 | Plaka | 37.9720 | 23.7300 | Q1231816
費拉 | Fira | 36.4170 | 25.4320 | Q617169
伊亞 | Oia | 36.4610 | 25.3760 | Q1655349
羅得島老城 | Medieval city of Rhodes | 36.4450 | 28.2270 | Q3748750
馬拉喀什老城 | Medina of Marrakesh | 31.6279 | -7.9881
魁北克老城 | Old Quebec | 46.8115 | -71.2035 | Q2114279
蒙特婁老城 | Old Montreal | 45.5050 | -73.5540 | Q1529351
煤氣鎮 | Gastown | 49.2830 | -123.1070 | Q1495636
釀酒廠區 | Distillery District | 43.6500 | -79.3600 | Q934422
舊金山唐人街 | Chinatown | 37.7950 | -122.4070 | Q1073644
奧維拉街 | Olvera Street | 34.0575 | -118.2380 | Q784575
聖地牙哥老城 | Old Town San Diego | 32.7540 | -117.1970 | Q3364381
煤氣燈區 | Gaslamp Quarter | 32.7110 | -117.1600 | Q1495203
法國區 | French Quarter | 29.9590 | -90.0650 | Q602939
燈塔山 | Beacon Hill | 42.3585 | -71.0675 | Q812889
艾爾弗蘭巷 | Elfreth's Alley | 39.9527 | -75.1425 | Q3050836
薩凡納歷史區 | Savannah Historic District | 32.0750 | -81.0920 | Q3413304
查爾斯頓法國區 | Charleston French Quarter | 32.7780 | -79.9300 | Q675758
先鋒廣場 | Pioneer Square | 47.6010 | -122.3330 | Q3388921
格林尼治村 | Greenwich Village | 40.7340 | -74.0020 | Q205380
石頭街 | Stone Street | 40.7043 | -74.0103 | Q7619036
布魯克林丹波區 | Dumbo | 40.7033 | -73.9890 | Q1264951
喬治城 | Georgetown | 38.9095 | -77.0650 | Q1468648
亞歷山德里亞老城 | Old Town Alexandria | 38.8050 | -77.0470 | Q112182697
哈瓦那老城 | Old Havana | 23.1360 | -82.3540 | Q1165566
墨西哥城歷史中心 | Historic center of Mexico City | 19.4330 | -99.1330 | Q2146288
庫斯科聖布拉斯 | San Blas | -13.5150 | -71.9750
聖特爾莫 | San Telmo | -34.6210 | -58.3730 | Q1026688
岩石區 | The Rocks | -33.8590 | 151.2090 | Q14210737
霍西爾巷 | Hosier Lane | -37.8165 | 144.9690 | Q5908090
弗里曼特爾 | Fremantle West End | -32.0550 | 115.7430 | Q28220373
巴特里角 | Battery Point | -42.8900 | 147.3330 | Q4869876
箭鎮 | Arrowtown | -44.9390 | 168.8330 | Q703016
"""
ROWS = [[c.strip() for c in line.split("|")] for line in TEXT.strip().splitlines() if line.strip() and not line.startswith("#")]
PLACES = [{"zh": r[0].split("/")[0], "names": r[0].split("/")[1:], "en": r[1], "p": [float(r[2]), float(r[3])], "id": r[4] if len(r) > 4 else ""} for r in ROWS]
