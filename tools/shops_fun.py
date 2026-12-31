"""旅客會找的活動：潛水、獨木舟、遊船、滑翔翼、熱氣球、滑索、租雪具、導覽……（2026-12-30）

來源把這些店分得很亂（旅行社、健身房、運動用品、湖泊都有），所以看店名，不看分類；共用規則沒收到的才輪到這裡。
每一列：（店名要有的字, 中文詞, 只用在哪些國家（None＝全部））。"""
import re

LEAST = 0.6
NOT_PATHS = {"food_and_drink", "lodging", "health_care", "geographic_entities"}
# 批發、修理、買賣船、協會、廣告、個人打卡。
NOT = (r"santander|\bsecurity\b|swim(ming)? (school|academy)|swim academy|大学|営業所|予約センター|エージェンシー|株式会社|productions?\b|\bfilms?\b|communications|hair|detail|locker|helium|flor(al|ist|al)|flowers|candles|repair|teknik servis|servic(e|ing) (cent|dept)|dealer|\bsales?\b|\bsupply\b|supplies|wholesale|storage|insurance|parts\b|manufactur|equipment (co|ltd)|commercial div|\bdiving board|dive bar|dive watch|\bclub\b|associat|federation|foundation|society|council|\bteam\b|"
       r"championship|festival|\brace\b|racing club|photograph|marketing|consult|academy award|\bpools?\b|party (rental|supply|hire)|bounce|inflatable|jumping castle|balloon (decor|art|shop|bouquet|deliver|garland|twist)|\bbuketi|parking|\bboat ?yard|boat ?works|"
       r"marine (service|supply)|trailer|apartment|vacation home|school bus|visa\b|recruit|real ?estate|former|closed|修理|販売|買取|工場|協会|連盟|同好会|部$|협회|동호회|연맹|수리|ซ่อม|sửa|[!?❤️~]")
FUN = [
    (r"(?<!ocean )sky ?-?div(e|ing)|スカイダイビング|스카이다이빙|fallschirmspr|paracaidis|\bparachutisme", "跳傘 高空跳傘", None),
    (r"\bdiv(e|ers?|ing)\b.{0,25}\b(cent(er|re)|shop|school|resort|tours?|trips?|adventures?|academy|koh|padi|squad)\b|\bdivers\b|scuba(?! badminton)|ダイビング(?!プール)|스쿠버|다이빙|ดำน้ำ|\blặn biển|dalış (merkezi|okulu)|\bbuceo\b|submarinisme|centre de plong[ée]e|\bplong[ée]e\b|diving center|tauch(schule|zentrum|center)", "潛水 浮潛 水肺潛水", None),
    (r"snorkel|シュノーケル|스노클", "浮潛 潛水", None),
    (r"\bkayak(s|ing)?\b|\bcanoe(s|ing)?\b|paddle ?-?board(s|ing)?|\bsup (rental|tour|board|school|hire)|カヤック|カヌー(?!イスト)|카약|พายเรือ|kanoverhuur|kanuverleih|location (de )?(cano[ëe]|kayak)", "獨木舟 划船 SUP立槳", None),
    (r"boat (rentals?|hire|tours?|trips?|rides?|cruises?)|(rent|hire) a boat|boatrental|bo(o)?ten?verhuur|bootverhuur|sloepverhuur|rondvaart|bootsverleih|bootsfahrt|bateaux? (promenade|mouche)|location (de )?bateau|alquiler (de )?(barcos|lanchas)|noleggio (barche|gommoni)|tekne turu|thuyền rồng|(du lịch|tham quan).{0,8}thuyền|(sunset|river|canal|harbou?r|dinner|sightseeing|sailing|catamaran|yacht) (cruises?|tours?)|遊覧船|川下り|longtail boat|gondola (ride|tour)", "遊船 租船 坐船", None),
    (r"para-?glid|parapent|parapend|yamaç paraş|パラグライダ|패러글라이딩|hang ?-?glid|dù lượn|gleitschirm|tandem ?flug", "飛行傘 滑翔翼 滑翔傘", None),
    (r"hot ?-?air ?balloon|ballooning|balloon (tours?|flights?|rides?|safaris?)|balon (turu|uçuş)|(hierapolis|pamukkale|cappadocia|adventure|royal|butterfly|kapadokya) balloons$|熱気球|열기구|montgolfi[eè]res? .*(vol|paris)|vols? en montgolfi|ballonfahr|globo aerost", "熱氣球", None),
    (r"zip ?-?(line|lining|trek|wire)|canopy tour|ジップライン|ジップトリップ|짚라인|집라인|짚트랙|tree ?-?top (adventure|trek)|tyrolienne|フォレストアドベンチャー", "滑索 高空滑索 叢林飛索", None),
    (r"white ?-?water (raft|tour|adventure|kayak)|\brafting\b(?! ground)|(?<!ド)ラフティング|래프팅|ล่องแก่ง", "泛舟 激流泛舟", None),
    (r"bungy\b|bungee ?jump|^whistler bungee|バンジー|번지점프", "高空彈跳", None),
    (r"\b(ski|skis|snowboards?|snow ?sports?)\b.{0,14}(rentals?|hire|school|lessons?|shop)|(rental|hire|rent) (ski|snowboard)|スキー.{0,6}(レンタル|スクール|学校)|レンタル(スキー|スノーボード|ウェア)|스키.{0,6}(렌탈|대여|강습)|location (de )?skis?\b|ski ?-?(verleih|schule|set)|noleggio sci|scuola sci|\bcan-ski\b", "滑雪用品 租雪具 滑雪", None),
    (r"horse ?-?(back)? ?rid(e|es|ing)|trail rides?|pony trek|乗馬(?!用品)|승마체험|ขี่ม้า|cưỡi ngựa|paseos? a caballo|passeggiate a cavallo", "騎馬", None),
    (r"\batvs?\b.{0,20}(tours?|rentals?|adventures?|rides?|park|phuket|pattaya|bali)|\bquad (bikes?|tours?|safari)|off-?road (tours?|adventures?)|jeep (tours?|safari)|(tours?|adventures?).{0,6}\batv|バギー(ツアー|体験)|ขับ ?atv", "沙灘車 越野車 ATV", None),
    (r"helicopters? (tours?|flights?|rides?|sightseeing)|heli ?-?tours?|scenic flights?|ヘリコプター(遊覧|クルーズ)|seaplanes\b|seaplane (tours?|flights?|adventures?|scenic)", "直升機 空中遊覽", None),
    (r"(whale|dolphin)s? ?-?(watch|tours?|cruise|swim|encounter|safari)|ホエールウォッチ|イルカウォッチ|돌고래 ?(투어|체험|요트)", "賞鯨 賞海豚", None),
    (r"ghost (walks?|tours?|hunt|trail|bus)|haunted (tours?|walks?)", "鬼故事導覽 夜間導覽 導覽", None),
    (r"(walking|walk|city|guided|private|heritage|history|food|foodie|street ?food|vespa|bike|bicycle|cycling|segway|tuk ?tuk|canyon|wildlife|safari|desert|eco|jungle|village|wine|winery|brewery) tours?\b|free tour|sandemans|まち歩きツアー", "導覽 在地導覽 一日遊", None),
    (r"\bhop[- ]?on,?.{0,5}hop|(sightseeing|open ?-?top|big) bus\b|city ?sightseeing|はとバス|スカイホップ", "觀光巴士 雙層巴士", None),
    (r"\bday ?-?(trips?|tours?)\b|island ?-?hopping|excursions?\b|escursioni\b", "一日遊 當地旅遊", None),
    (r"cook(ing|ery) (class|school|course|studio|experience|academy)|สอนทำอาหาร|lớp (học )?nấu ăn|corso di cucina|clases? de cocina", "烹飪課 料理課 體驗", None),
    (r"elephant (sanctuary|camp|park|village|care|home|nature|rescue|retirement|haven|jungle)|ปางช้าง", "大象 大象保護營", ("TH", "ID", "LA", "KH", "VN", "MY", "LK")),
    (r"\bsurf(ing)? ?-?(school|lessons?|camp|academy|rentals?|hire|class|adventures?)|サーフィン(スクール|体験)|서핑|escuela de surf|[ée]cole de surf", "衝浪 衝浪課", None),
    (r"jet ?-?skis?\b|para ?-?sail|wake ?-?(board|park)|fly ?-?board|sea ?walk(er|ing)|banana boat|マリンスポーツ|수상 ?(레저|스키)", "水上活動 水上摩托車 拖曳傘", None),
    (r"(sport ?-?|deep sea |sea |night |ice |fly )?fishing (charters?|trips?|tours?|guides?)", "釣魚 出海釣魚", None),
    (r"\bduty.?free\b(?!.*(diplomat|car\b|cars|office|gmbh|americas (inc|llc)))", "免稅店 伴手禮", None),
    (r"go-?karts?|karting|カート(場|ランド)|고카트|\bluge\b", "卡丁車 賽車", None),
    (r"(?<!police )(shooting|gun) range(?!.*school)|실탄사격", "射擊場 靶場", None),
    (r"\b(bike|bicycle|cycle|e-?bike|vélo|velo)s? ?-?(rentals?|hire|rent)\b|rent ?-?a ?-?bike|fietsverhuur|fietsenverhuur|location (de )?v[ée]los?|alquiler (de )?bici|noleggio bici|fahrradverleih|レンタサイクル|レンタルサイクル|자전거 ?(대여|렌탈)|cho thuê xe đạp|เช่าจักรยาน", "租腳踏車 腳踏車 單車出租", None),
]
# 名字沒寫、但來源分類夠清楚的：分類 → （店名要有的字, 可信度, 中文詞）。
PATHS = {
    "duty_free_store": (r"duty|tax.?free|免税|免稅|면세|dufry|heinemann|king power|dfs\b|travel retail|aelia|lotte|shilla", 0.65, "免稅店 伴手禮"),
    "water_park": (r"aqua(?!tic)|water ?(park|world|slide)|splash|slide|ウォーター|워터|아쿠아|สวนน้ำ|\bwet\b|lagoon|wave|công viên nước", 0.75, "水上樂園 玩水 親子"),
    "ski_and_snowboard_store": (r"\bskis?\b|snow|board|sport|スキー|스키|\bevo\b", 0.85, "滑雪用品 租雪具 滑雪"),
}
LOCAL = {   # 小鎮裡旅客唯一找得到的超市；名店
    "TH": [(r"^asia herb association", "按摩 泰式按摩 草藥球 SPA AsiaHerb")],
    "CA": [(r"^(nesters market|your independent grocer|fresh st\.? market|creekside market|the whistler grocery store)$", "超市 大賣場")],
}
FUN = [(re.compile(a, re.I), b.split(), c) for a, b, c in FUN]
PATHS = {k: (re.compile(a, re.I), b, c.split()) for k, (a, b, c) in PATHS.items()}
LOCAL = {k: [(re.compile(a, re.I), b.split()) for a, b in v] for k, v in LOCAL.items()}
NOT = re.compile(NOT, re.I)

# 先用一條粗篩（這些字都沒有就不用逐條比），快很多；FUN 加新的一列時這裡也要有它的字。
ANY = re.compile(r"div(e|ing)|scuba|snork|kayak|cano|paddle|sup |boat|bo+te?n?|verhuur|gondola|tour|cruise|glid|para|bal+o+n|scuola|zip|tree|raft|bung|ski|snow|sci\b|rid(e|es|ing)|trail|pony|atv|quad|jeep|heli|flight|plane|watch|whale|dolphin|ghost|haunt|hop|sightseeing|bus|trip|excursi|escursi|cook|elephant|surf|wake|fly|sea ?walk|banana|fish|kart|luge|range|bike|cycl|v[ée]lo|fiets|bici|fahrrad|duty|sandemans|buceo|submarin|plong|dalış|tauch|dù lượn|lặn|tekne|thuyền|cưỡi ngựa|xe đạp|nấu ăn|paseo|passegg|clase|corso|tandem|segway|tyrol|mongol|montgolf|globo|verleih|kanu|safari|[^\x00-\u024f\u1e00-\u1eff]", re.I)

def words(path, name, confidence, country):
    """活動店家的中文關鍵字；不是就空的。"""
    if not path or path[0] in NOT_PATHS or len(name) > 60:
        return []
    for pattern, found in LOCAL.get(country, []):
        if confidence >= 0.8 and pattern.search(name):
            return found
    if confidence >= LEAST and ANY.search(name) and not NOT.search(name):
        found = [w for pattern, b, where in FUN if (where is None or country in where) and pattern.search(name) for w in b]
        if found and (path[0] != "education" or "烹飪課" in found or "衝浪課" in found or "潛水" in found or "滑雪" in found):
            return list(dict.fromkeys(found))
    good, least, found = PATHS.get(path[-1], (None, 1.1, []))
    return found if confidence >= least and good.search(name) and not NOT.search(name) else []
