"""旅客一定會找的店：藥局、超市、換錢、租車、租機車（2026-12-31）

共用規則沒收到的才輪到這裡。店名一定要寫明是賣什麼的。
小島、小鎮的店，來源給的可信度普遍偏低（0.5～0.7），那裡店又少，所以門檻放低；大城市維持 0.7。"""
import re

LEAST, LEAST_SMALL = 0.7, 0.5
SMALL = 9000   # 來源在這個地區不到這麼多筆，就算小地方
_NO = r"wholesale|trading|consult|school|academy|training|hospital|clinic|repair|\bservice cent|office supplies|real ?estate|bất động sản|insurance|\bapp\b|software|closed|former|修理|本社|本部|工場"
RULES = [   # (分類, 店名要有, 店名不能有, 中文詞)
    ({"pharmacy", "drugstore"}, r"pharm|drug ?store|nhà thuốc|quầy thuốc|ร้านยา|ขายยา|เภสัช|apotek|apothe[ck]|eczane|l[ée]k[áa]rn|ljekarn|lekarn|patika|약국|farm[aà]c|薬局|薬店|ドラッグ|ຂາຍຢາ|lyfja",
     r"\bvet|animal|industr|distribut|laborator|manufact|college|university|medical (supply|equip)|調剤|처방", "藥局 藥房"),
    ({"grocery_store", "supermarket", "department_store", "convenience_store"}, r"super ?-?market|supermart|hyper ?-?mart|hypermarket|siêu thị(?! (điện|gia dụng|mini|camera|nội|đồ|mẹ|sách|thuốc|xe|gạch|vật|bất|giày|kính|tranh))|supermerca|supermarch|supermarkt|süpermarket|スーパー(?!カー|ビバ|スポーツ|ホテル)|フードセンター|슈퍼마켓|ซูเปอร์มาร์|ซุปเปอร์มาร์",
     r"mini ?-?market|supermarket mini|camera|gia dụng|mini ?-?mart|liquor|fuel|petrol|\bpet\b|pharm|furniture|electr|phone|mobile|điện|motor|tool|tile|baby|book|computer|\bauto|pool|hardware|optic", "超市"),
    ({"currency_exchange"}, r"chang|exchang|currenc|d[öo]viz|travelex|travel money|moneytrans|money ?gram|\bfx\b|foreign money|wechsel|sm[ěe]n[áa]rn|mjenja|menjaln|kantor|c[aâ]mbio|valuta|แลก|super ?rich|ngoại tệ|両替|환전",
     r"post office|stock|language|phone|cheque|crypto|bitcoin|academic|student|sbb|movetia|terjat|orange|parts|book", "換錢 換匯 匯兌"),
    ({"financial_service", "bank_or_credit_union"}, r"money ?-?chang|money exchang|currency exchang|d[öo]viz|แลกเงิน|両替|bureau de change", r"post office|stock|crypto|bitcoin", "換錢 換匯 匯兌"),
    ({"motorcycle_rental_service", "car_rental_service", "bike_rental", "vehicle_rental_service"}, r"(motor ?-?(bikes?|cycles?)|scooters?).{0,20}\b(rent|hire)|\b(rent|hire).{0,14}(motor ?-?bike|motorcycle|scooter)|thuê xe máy|เช่า(รถ)?มอ|มอเตอร์ไซค์.{0,4}เช่า",
     r"harley|wheelchair|mobility|sửa", "租機車 租摩托車"),
    ({"motorcycle_rental_service", "bike_rental", "vehicle_rental_service"}, r"(?<!motor )(?<!motor)\bbikes?\b.{0,10}\b(for rent|rentals?|hire)\b|\brent.{0,5}\bbikes?\b", r"harley|dirt|stationary", "租腳踏車 租單車 自行車"),
    ({"car_rental_service"}, r"\b(car|cars|auto|vehicle|4wd|camper(van)?|van)\b.{0,12}\b(rentals?|hire|rent)\b|rent ?-?a ?-?car|\brent.{0,6}\bcars?\b|car ?rental|(cho )?thuê xe(?! (đạp|cưới|tải|khách|nâng))|รถเช่า|เช่ารถ|autoverhuur|autop[ůu]j[čc]ovn|autovermiet|autonoleggio|noleggio auto|alquiler de (coches|autos)|location de (voiture|v[ée]hicule)|レンタカー|렌터카|렌트카|^(hertz|avis|sixt|europcar|enterprise|budget|thrifty|alamo|national car)\b",
     r"wedding|limo|truck|oldtimer|\bbus\b|classic|supercar|exotic|luxury|\bvtc\b|prestige|transfert|sales|trailer|xe tải|máy|cưới|driving", "租車"),
]
RULES = [(kinds, re.compile(yes, re.I), re.compile(no + "|" + _NO, re.I), words.split()) for kinds, yes, no, words in RULES]
# 連鎖超市的店名後面會加地名（「Woolworths Katoomba」），原本只認光寫品牌的。
CHAINS = {
    "AU": re.compile(r"^(woolworths|coles|aldi|iga|foodworks|harris farm)( (?!.*(fuel|petrol|express|liquor|financ|mobile|insur|distribution|head|pharm|optical|car ?wash|office|online|direct ?to ?boot|bws|caltex)).+)?$", re.I),
    "JP": re.compile(r"^(ツルヤ|[AＡaａエ]ー?コープ|デリシア|マルイ|マックスバリュ|イオン|ヨークベニマル|ユニバース|コープさっぽろ|ラルズマート|ベイシア|オギノ|バロー|平和堂|エーマックス)(?!.*(ガソリン|給油|薬|酒|葬|銀行|本社|センター|モバイル|ペット|シネマ|ラーメン|ふぁみー|クレジット)).{0,14}(店|マート|ストア)$"),
}


MOTORBIKE = {"TH", "VN", "ID", "MY", "PH", "KH", "LA"}   # 這些國家的 bike rental 是租機車


def small(rows):
    return len(rows) < SMALL


def words(path, name, confidence, country, is_small):
    """必需店的中文關鍵字；不是就空的。"""
    if not path or confidence < (LEAST_SMALL if is_small else LEAST) or len(name) > 60:
        return []
    kind = path[-1]
    if kind in ("grocery_store", "supermarket") and country in CHAINS and CHAINS[country].search(name):
        return ["超市", "大賣場"]
    found = next((list(words) for kinds, yes, no, words in RULES if kind in kinds and yes.search(name) and not no.search(name)), [])
    if found[:1] == ["藥局"] and not is_small:   # 大城市的藥局已經夠多
        return []
    if found[:1] == ["換錢"] and country == "US" and not re.search("foreign|travelex|money exchange", name, re.I):   # 芝加哥的 Currency Exchange 是兌現支票的
        return []
    if found[:1] == ["租腳踏車"] and country in MOTORBIKE:
        return ["租機車", "租摩托車"]
    return found
