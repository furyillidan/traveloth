"""每月更新的批次：1 號台灣、5 號日本、10 號其他國家，15 和 20 號補跑這個月還沒更新的。"""
import os
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin

BASE = "https://download.geofabrik.de/asia/"
# Geofabrik 連不上時的備援（法國 OpenStreetMap）。台灣、韓國、泰國、越南那邊沒有檔，只能等補跑；
# 馬來西亞和新加坡是分開的兩個檔，也不用。
MIRROR = "https://download.openstreetmap.fr/extracts/asia/"
MIRROR_NAMES = {"china/hong-kong": "china/hong_kong", "indonesia/nusa-tenggara": "indonesia/bali",
                "../australia-oceania/american-oceania": "../oceania/guam", "../australia-oceania/palau": "../oceania/palau",
                "../europe/france/ile-de-france": "../europe/france/ile_de_france", "../europe/united-kingdom/england/greater-london": "../europe/united_kingdom/england/greater_london",
                "../europe/italy/centro": "../europe/italy/lazio",
                "../europe/spain/cataluna": "../europe/spain/catalunya", "../europe/netherlands/noord-holland": "../europe/netherlands/noord_holland",
                "../north-america/us/new-york": "../north-america/us-northeast/new-york",
                "../north-america/us/california/socal": "../north-america/us-west/california", "../north-america/us/california/norcal": "../north-america/us-west/california",
                "../north-america/canada/british-columbia": "../north-america/canada/british_columbia"}
NO_MIRROR = {"taiwan", "south-korea", "thailand", "vietnam", "malaysia-singapore-brunei",
             "../north-america/us/nevada", "../north-america/us/arizona", "../north-america/us/hawaii", "../north-america/us/washington",
             "../europe/germany/bayern/oberbayern", "../europe/germany/bayern/schwaben", "../australia-oceania/new-zealand",
             # 2026-12-29 加的，鏡像沒有同樣的檔
             "../europe/united-kingdom/scotland", "../europe/germany/brandenburg", "../europe/germany/hessen", "../europe/germany/hamburg", "../europe/germany/baden-wuerttemberg/karlsruhe-regbez", "../europe/germany/bayern/mittelfranken", "../north-america/us/massachusetts", "../north-america/us/district-of-columbia", "../north-america/us/illinois", "../north-america/us/pennsylvania", "../north-america/us/florida", "../north-america/us/utah", "../north-america/us/louisiana", "../europe/greece", "../europe/hungary", "../europe/croatia", "../europe/slovenia", "../europe/iceland"}
# 批次：（Geofabrik 的地圖檔，地區 id）。一批下載一個地圖檔，失敗只影響那一批。
BATCHES = {
    "tw-north-central": ("taiwan", ["taipei", "taichung"]),
    "tw-south": ("taiwan", ["tainan", "kaohsiung"]),
    "tw-extra": ("taiwan", ["taiwan-food", "taiwan-sight", "taiwan-camp"]),
    "japan-east": ("japan/kanto", ["tokyo", "yokohama", "kamakura", "hakone", "nikko", "kawagoe", "narita", "tama", "takao", "kisarazu", "kusatsu", "hitachinaka", "ashikaga", "nasu"]),
    "japan-west": ("japan/kansai", ["osaka", "kyoto", "nara", "kobe", "uji", "himeji", "shirahama", "ise-shima", "nagashima", "horyuji", "arima-sanda", "akashi-awaji", "kinosaki", "amanohashidate-ine", "koyasan", "nachi-katsuura"]),
    "japan-kyushu": ("japan/kyushu", ["fukuoka", "yufuin-beppu", "kumamoto", "nagasaki", "kagoshima",
                                      "okinawa", "miyakojima", "ishigaki", "saga", "miyazaki", "takachiho", "amami", "sasebo", "kitakyushu", "kokonoe-kurokawa", "aso", "iriomote", "yakushima"]),
    "japan-hokkaido": ("japan/hokkaido", ["sapporo", "otaru", "hakodate", "furano-biei", "asahikawa", "noboribetsu-toya", "kushiro-akan", "abashiri-shiretoko"]),
    "japan-chubu": ("japan/chubu", ["nagoya", "takayama-shirakawago", "kanazawa", "kawaguchiko", "karuizawa",
                                    "matsumoto-kamikochi", "azumino", "atami-izu", "shizuoka", "fujinomiya", "niigata", "yuzawa", "fukui", "nagakute", "inuyama", "nagoya-port", "tokoname", "gotemba", "higashi-izu", "gokayama", "nagano-jigokudani", "hakuba"]),
    "japan-tohoku": ("japan/tohoku", ["sendai", "aomori", "hirosaki", "akita", "kakunodate", "nyuto", "hiraizumi", "yamagata-zao", "ginzan"]),
    "japan-chugoku": ("japan/chugoku", ["hiroshima", "okayama", "tottori", "kurayoshi", "yonago-sakaiminato", "shimonoseki", "okunoshima", "matsue", "izumo"]),
    "japan-shikoku": ("japan/shikoku", ["takamatsu", "matsuyama", "shimonada", "tokushima", "kochi", "kotohira"]),
    "hong-kong": ("china/hong-kong", ["hong-kong"]),
    "macau": ("china/macau", ["macau"]),
    "korea": ("south-korea", ["seoul", "busan", "jeju", "gyeongju", "daegu", "incheon", "yeosu", "suncheon", "pohang", "andong",
                               "chuncheon-gapyeong", "tongyeong-geoje", "ganghwa", "damyang-gwangju", "paju", "daejeon", "danyang"]),
    "thailand": ("thailand", ["bangkok", "chiang-mai", "phuket", "pattaya", "krabi", "samui", "hua-hin", "koh-phangan", "koh-tao", "ayutthaya", "chiang-rai", "maeklong", "kanchanaburi", "khao-yai", "pai", "koh-phi-phi", "koh-lanta", "koh-chang", "koh-samet", "doi-inthanon", "koh-lipe", "sukhothai", "erawan", "hat-yai"]),
    "malaysia-singapore": ("malaysia-singapore-brunei", ["kuala-lumpur", "singapore", "penang", "malacca",
                                                         "kota-kinabalu", "langkawi", "putrajaya", "genting", "johor-bahru", "ipoh", "cameron-highlands", "semporna"]),
    "vietnam": ("vietnam", ["hanoi", "ho-chi-minh", "da-nang", "nha-trang", "phu-quoc", "da-lat", "ha-long", "sa-pa", "ninh-binh", "mui-ne", "hue", "cu-chi", "my-tho"]),
    "philippines": ("philippines", ["manila", "cebu", "boracay", "bohol", "el-nido", "puerto-princesa", "moalboal", "oslob", "siargao", "coron", "baguio"]),
    "cambodia": ("cambodia", ["siem-reap", "phnom-penh"]),
    "bali": ("indonesia/nusa-tenggara", ["bali"]),
    "guam": ("../australia-oceania/american-oceania", ["guam"]),   # 大洋洲的檔不在 asia/ 下面，網址由下面整理
    "palau": ("../australia-oceania/palau", ["palau"]),
    "paris": ("../europe/france/ile-de-france", ["paris", "versailles", "disneyland-paris"]),
    "london": ("../europe/united-kingdom/england/greater-london", ["london"]),
    "rome": ("../europe/italy/centro", ["rome"]),
    "barcelona": ("../europe/spain/cataluna", ["barcelona", "montserrat"]),
    "amsterdam": ("../europe/netherlands/noord-holland", ["amsterdam", "zaanse-schans"]),
    # Geofabrik 的捷克、奧地利只有整國（快 1 GB），直接用鏡像的布拉格市、維也納市。
    "prague": (MIRROR + "../europe/czech_republic/praha", ["prague"]),
    "vienna": (MIRROR + "../europe/austria/wien", ["vienna"]),
    # 澳洲也是整國一個大檔，用鏡像各州的。
    "sydney": (MIRROR + "../oceania/australia/new_south_wales", ["sydney", "blue-mountains"]),
    "melbourne": (MIRROR + "../oceania/australia/victoria", ["melbourne", "twelve-apostles", "phillip-island", "dandenong", "great-ocean-road", "mornington"]),
    "queensland": (MIRROR + "../oceania/australia/queensland", ["brisbane", "gold-coast", "cairns"]),
    "new-york": ("../north-america/us/new-york", ["new-york"]),
    "los-angeles": ("../north-america/us/california/socal", ["los-angeles", "anaheim", "malibu", "long-beach", "san-diego", "santa-clarita"]),
    "san-francisco": ("../north-america/us/california/norcal", ["san-francisco", "silicon-valley", "marin", "yosemite"]),
    "las-vegas": ("../north-america/us/nevada", ["las-vegas"]),
    "grand-canyon": ("../north-america/us/arizona", ["grand-canyon", "page"]),
    "hawaii": ("../north-america/us/hawaii", ["oahu", "maui"]),
    "seattle": ("../north-america/us/washington", ["seattle"]),
    # 2026-12-27 加的。鏡像有切得比較小的就用鏡像的（義大利各大區、土耳其各區、多倫多一帶）。
    "venice": (MIRROR + "../europe/italy/veneto", ["venice", "verona"]),
    "florence": (MIRROR + "../europe/italy/toscana", ["florence", "pisa", "siena"]),
    "milan": (MIRROR + "../europe/italy/lombardia", ["milan", "como"]),
    "cinque-terre": (MIRROR + "../europe/italy/liguria", ["cinque-terre"]),
    "switzerland": ("../europe/switzerland", ["zurich", "rhine-falls", "lucerne", "titlis", "interlaken-jungfrau", "zermatt", "geneva", "bern", "montreux"]),
    "munich": ("../europe/germany/bayern/oberbayern", ["munich", "berchtesgaden"]),
    "neuschwanstein": ("../europe/germany/bayern/schwaben", ["neuschwanstein"]),
    "istanbul": (MIRROR + "../europe/turkey/marmara", ["istanbul"]),
    "cappadocia": (MIRROR + "../europe/turkey/central_anatolia", ["cappadocia"]),
    "new-zealand": ("../australia-oceania/new-zealand", ["auckland", "hobbiton", "rotorua", "queenstown", "glenorchy", "christchurch", "wellington", "wanaka", "tekapo-mount-cook"]),
    "vancouver": ("../north-america/canada/british-columbia", ["vancouver", "victoria-bc", "whistler", "white-rock"]),
    "toronto": (MIRROR + "../north-america/canada/ontario/golden_horseshoe", ["toronto", "niagara"]),
    "banff": ("../north-america/canada/alberta", ["banff", "lake-louise"]),
    # 2026-12-29 加的。鏡像有小檔的用鏡像，沒有的用 Geofabrik。
    "madrid": (MIRROR + "../europe/spain/comunidad_de_madrid", ["madrid"]),
    "toledo": (MIRROR + "../europe/spain/castilla_la_mancha", ["toledo"]),
    "andalucia": (MIRROR + "../europe/spain/andalucia", ["seville", "granada", "cordoba", "ronda"]),
    "nice": (MIRROR + "../europe/france/provence_alpes_cote_d_azur", ["nice-monaco", "cannes", "menton", "avignon"]),
    "lyon": (MIRROR + "../europe/france/rhone_alpes", ["lyon", "chamonix", "annecy"]),
    "alsace": (MIRROR + "../europe/france/alsace", ["strasbourg", "colmar"]),
    "mont-saint-michel": (MIRROR + "../europe/france/basse_normandie", ["mont-saint-michel"]),
    "naples": (MIRROR + "../europe/italy/campania", ["naples", "amalfi"]),
    "edinburgh": ("../europe/united-kingdom/scotland", ["edinburgh"]),
    "manchester": (MIRROR + "../europe/united_kingdom/england/north_west", ["manchester", "liverpool"]),
    "oxford": (MIRROR + "../europe/united_kingdom/england/south_east", ["oxford"]),
    "cambridge": (MIRROR + "../europe/united_kingdom/england/east", ["cambridge"]),
    "bath": (MIRROR + "../europe/united_kingdom/england/south_west", ["bath", "stonehenge", "cotswolds"]),
    "berlin": ("../europe/germany/brandenburg", ["berlin", "potsdam"]),
    "frankfurt": ("../europe/germany/hessen", ["frankfurt"]),
    "hamburg": ("../europe/germany/hamburg", ["hamburg"]),
    "cologne": (MIRROR + "../europe/germany/nordrhein_westfalen/koln", ["cologne"]),
    "heidelberg": ("../europe/germany/baden-wuerttemberg/karlsruhe-regbez", ["heidelberg"]),
    "rothenburg": ("../europe/germany/bayern/mittelfranken", ["rothenburg"]),
    "salzburg": (MIRROR + "../europe/austria/salzburg", ["salzburg"]),
    "hallstatt": (MIRROR + "../europe/austria/oberosterreich", ["hallstatt"]),
    "innsbruck": (MIRROR + "../europe/austria/tirol", ["innsbruck"]),
    "cesky-krumlov": (MIRROR + "../europe/czech_republic/jihocesky", ["cesky-krumlov"]),
    "karlovy-vary": (MIRROR + "../europe/czech_republic/karlovarsky", ["karlovy-vary"]),
    "yogyakarta": (MIRROR + "../asia/indonesia/yogyakarta", ["yogyakarta"]),
    "perth": (MIRROR + "../oceania/australia/western_australia", ["perth"]),
    "adelaide": (MIRROR + "../oceania/australia/south_australia", ["adelaide"]),
    "hobart": (MIRROR + "../oceania/australia/tasmania", ["hobart"]),
    "boston": ("../north-america/us/massachusetts", ["boston"]),
    "washington-dc": ("../north-america/us/district-of-columbia", ["washington-dc"]),
    "chicago": ("../north-america/us/illinois", ["chicago"]),
    "philadelphia": ("../north-america/us/pennsylvania", ["philadelphia"]),
    "orlando": ("../north-america/us/florida", ["orlando", "miami"]),
    "montreal": (MIRROR + "../north-america/canada/quebec/montreal", ["montreal"]),
    "quebec-city": (MIRROR + "../north-america/canada/quebec/capitale_nationale", ["quebec-city"]),
    "lisbon": (MIRROR + "../europe/portugal/lisbon", ["lisbon"]),
    "porto": (MIRROR + "../europe/portugal/porto", ["porto"]),
    "greece": ("../europe/greece", ["athens", "santorini", "mykonos", "meteora"]),
    "hungary": ("../europe/hungary", ["budapest"]),
    "brussels": (MIRROR + "../europe/belgium/brussels_capital_region", ["brussels"]),
    "bruges": (MIRROR + "../europe/belgium/flanders", ["bruges"]),
    "croatia": ("../europe/croatia", ["dubrovnik", "zagreb", "split", "plitvice"]),
    "slovenia": ("../europe/slovenia", ["ljubljana", "bled"]),
    "krakow": (MIRROR + "../europe/poland/malopolskie", ["krakow", "auschwitz"]),
    "copenhagen": (MIRROR + "../europe/denmark/hovedstaden", ["copenhagen"]),
    "stockholm": (MIRROR + "../europe/sweden/stockholm", ["stockholm"]),
    "oslo": (MIRROR + "../europe/norway/oslo", ["oslo"]),
    "bergen": (MIRROR + "../europe/norway/hordaland", ["bergen"]),
    "tromso": (MIRROR + "../europe/norway/troms", ["tromso"]),
    "helsinki": (MIRROR + "../europe/finland/uusimaa", ["helsinki"]),
    "rovaniemi": (MIRROR + "../europe/finland/lapland", ["rovaniemi"]),
    "iceland": ("../europe/iceland", ["reykjavik", "blue-lagoon", "golden-circle"]),
    "uae": (MIRROR + "../asia/united_arab_emirates", ["dubai", "abu-dhabi"]),
    "maldives": (MIRROR + "../asia/maldives", ["maldives"]),
    "laos": (MIRROR + "../asia/laos", ["vientiane", "luang-prabang"]),
    # 2026-12-30 加的。
    "aegean": (MIRROR + "../europe/turkey/aegean", ["pamukkale", "ephesus"]),
    "bologna": (MIRROR + "../europe/italy/emilia_romagna", ["bologna"]),
    "valencia": (MIRROR + "../europe/spain/comunitat_valenciana", ["valencia"]),
    "san-sebastian": (MIRROR + "../europe/spain/euskadi", ["san-sebastian"]),
    "lombok": (MIRROR + "../asia/indonesia/west_nusa_tenggara", ["gili-lombok"]),
    "flores": (MIRROR + "../asia/indonesia/east_nusa_tenggara", ["labuan-bajo"]),
    "utah": ("../north-america/us/utah", ["zion"]),
    "louisiana": ("../north-america/us/louisiana", ["new-orleans"]),
    "york": (MIRROR + "../europe/united_kingdom/england/yorkshire_and_the_humber", ["york"]),
    "giethoorn": (MIRROR + "../europe/netherlands/overijssel", ["giethoorn"]),
}


def is_taiwan(name):
    return name.startswith("tw-")


def is_japan(name):
    return name.startswith("japan-")


# 排程（要跟 places.yml 的 cron 一樣）→ 那天跑哪些批次；None = 補跑這個月還沒更新的。
SCHEDULES = {
    "37 17 1 * *": [b for b in BATCHES if is_taiwan(b)],
    "37 17 5 * *": [b for b in BATCHES if is_japan(b)],
    "37 17 10 * *": [b for b in BATCHES if not is_taiwan(b) and not is_japan(b)],
    "37 17 15 * *": None,
    "37 17 20 * *": None,
}


def choose(schedule="", selection="missing", versions=None, month=None):
    """這次要跑的批次：[(批次, 地圖檔, 地區)]。"""
    if schedule:
        names = SCHEDULES[schedule]
    elif selection == "missing":
        names = None
    elif selection == "all":
        names = list(BATCHES)
    else:
        names = [selection]
    if names is not None:
        return [(name, *BATCHES[name]) for name in names]
    month = month or datetime.now(timezone.utc).strftime("%Y-%m")
    result = []
    for name, (source, regions) in BATCHES.items():
        missing = [r for r in regions if not (versions or {}).get(r, "").startswith(month)]
        if missing:
            result.append((name, source, missing))
    return result


def mirror(source):
    return "" if source in NO_MIRROR else urljoin(MIRROR, f"{MIRROR_NAMES.get(source, source)}-latest.osm.pbf")


if __name__ == "__main__":
    index = json.loads(Path("places/index.json").read_text(encoding="utf-8"))
    versions = {r["id"]: r.get("version", "") for r in index["regions"]}
    chosen = choose(os.environ.get("SCHEDULE", ""), os.environ.get("SELECTION") or "missing", versions)
    batches = [{"name": name, "url": urljoin(BASE, f"{source}-latest.osm.pbf"), "mirror": mirror(source), "regions": " ".join(regions)}
               for name, source, regions in chosen]
    print("batches=" + json.dumps(batches, ensure_ascii=False))
