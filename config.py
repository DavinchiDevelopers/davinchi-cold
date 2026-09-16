from dotenv import load_dotenv
import os

load_dotenv()

GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY", "")
YANDEX_MAPS_API_KEY = os.getenv("YANDEX_MAPS_API_KEY", "")
TWOGIS_API_KEY = os.getenv("TWOGIS_API_KEY", "")
APIFY_API_KEY = os.getenv("APIFY_API_KEY", "")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

COUNTRIES = {
    "ru": {
        "name": "Russia / CIS",
        "lang": "ru_RU",
        "flag": "RU",
        "regions": [
            "Москва", "Санкт-Петербург", "Новосибирск", "Екатеринбург",
            "Казань", "Нижний Новгород", "Челябинск", "Самара",
            "Уфа", "Ростов-на-Дону", "Краснодар", "Пермь",
        ],
        "yandex_ll": {
            "Москва": "37.617698,55.755864",
            "Санкт-Петербург": "30.315868,59.939095",
            "Новосибирск": "82.920430,55.030204",
            "Екатеринбург": "60.597474,56.838011",
            "Казань": "49.106324,55.798551",
            "Краснодар": "38.975533,45.035470",
        },
    },
    "tr": {
        "name": "Turkey",
        "lang": "tr_TR",
        "flag": "TR",
        "regions": [
            "Istanbul", "Ankara", "Izmir", "Bursa", "Antalya",
            "Adana", "Konya", "Gaziantep", "Mersin", "Samsun",
            "Kayseri", "Eskisehir", "Trabzon",
        ],
        "yandex_ll": {
            "Istanbul": "28.978359,41.008238",
            "Ankara": "32.854271,39.919987",
            "Izmir": "27.142826,38.423734",
            "Antalya": "30.713323,36.896891",
            "Bursa": "29.060139,40.193046",
            "Samsun": "36.330253,41.286671",
        },
    },
    "ae": {
        "name": "UAE",
        "lang": "ar_AE",
        "flag": "AE",
        "regions": ["Dubai", "Abu Dhabi", "Sharjah", "Ajman", "Ras Al Khaimah"],
        "yandex_ll": {
            "Dubai": "55.296249,25.204849",
            "Abu Dhabi": "54.366669,24.466667",
            "Sharjah": "55.391111,25.357222",
        },
    },
    "sa": {
        "name": "Saudi Arabia",
        "lang": "ar_SA",
        "flag": "SA",
        "regions": ["Riyadh", "Jeddah", "Mecca", "Medina", "Dammam", "Khobar"],
        "yandex_ll": {
            "Riyadh": "46.675296,24.688119",
            "Jeddah": "39.173526,21.485811",
        },
    },
    "eg": {
        "name": "Egypt",
        "lang": "ar_EG",
        "flag": "EG",
        "regions": ["Cairo", "Alexandria", "Giza", "Sharm El-Sheikh", "Hurghada"],
        "yandex_ll": {
            "Cairo": "31.235712,30.044420",
            "Alexandria": "29.918739,31.199490",
        },
    },
    "by": {
        "name": "Belarus",
        "lang": "ru_BY",
        "flag": "BY",
        "regions": ["Минск", "Брест", "Гродно", "Витебск", "Могилёв", "Гомель"],
        "yandex_ll": {
            "Минск": "27.561831,53.902284",
            "Брест": "23.734051,52.097621",
            "Гродно": "23.835649,53.677393",
        },
    },
    "kz": {
        "name": "Kazakhstan",
        "lang": "ru_KZ",
        "flag": "KZ",
        "regions": ["Алматы", "Астана", "Шымкент", "Актобе"],
        "yandex_ll": {
            "Алматы": "76.889709,43.238949",
            "Астана": "71.430429,51.180000",
        },
    },
    "qa": {
        "name": "Qatar",
        "lang": "ar_QA",
        "flag": "QA",
        "regions": ["Doha", "Al Rayyan", "Al Wakrah"],
        "yandex_ll": {},
    },
    "kw": {
        "name": "Kuwait",
        "lang": "ar_KW",
        "flag": "KW",
        "regions": ["Kuwait City", "Hawalli", "Salmiya"],
        "yandex_ll": {},
    },
    "om": {
        "name": "Oman",
        "lang": "ar_OM",
        "flag": "OM",
        "regions": ["Muscat", "Salalah", "Sohar"],
        "yandex_ll": {},
    },
    "bh": {
        "name": "Bahrain",
        "lang": "ar_BH",
        "flag": "BH",
        "regions": ["Manama", "Riffa", "Muharraq"],
        "yandex_ll": {},
    },
    "jo": {
        "name": "Jordan",
        "lang": "ar_JO",
        "flag": "JO",
        "regions": ["Amman", "Zarqa", "Irbid", "Aqaba"],
        "yandex_ll": {},
    },
    "ma": {
        "name": "Morocco",
        "lang": "ar_MA",
        "flag": "MA",
        "regions": ["Casablanca", "Rabat", "Marrakech", "Fez", "Tangier"],
        "yandex_ll": {},
    },
    "lb": {
        "name": "Lebanon",
        "lang": "ar_LB",
        "flag": "LB",
        "regions": ["Beirut", "Tripoli", "Sidon"],
        "yandex_ll": {},
    },
    "uz": {
        "name": "Uzbekistan",
        "lang": "uz_UZ",
        "flag": "UZ",
        "regions": ["Ташкент", "Самарканд", "Бухара", "Наманган", "Андижан", "Фергана"],
        "yandex_ll": {
            "Ташкент": "69.240562,41.299496",
            "Самарканд": "66.975574,39.654526",
            "Бухара": "64.422604,39.767553",
            "Наманган": "71.672293,40.998488",
        },
    },
    "ie": {
        "name": "Ireland",
        "lang": "en_IE",
        "flag": "IE",
        "regions": ["Dublin", "Cork", "Galway", "Limerick", "Waterford", "Drogheda", "Kilkenny"],
        "yandex_ll": {
            "Dublin": "-6.266155,53.330872",
            "Cork": "-8.472360,51.898310",
            "Galway": "-9.062691,53.270962",
            "Limerick": "-8.630498,52.668018",
        },
    },
    "az": {
        "name": "Azerbaijan",
        "lang": "az_AZ",
        "flag": "AZ",
        "regions": ["Baku", "Ganja", "Sumqayit"],
        "yandex_ll": {},
    },
    "ge": {
        "name": "Georgia",
        "lang": "ka_GE",
        "flag": "GE",
        "regions": ["Tbilisi", "Batumi", "Kutaisi"],
        "yandex_ll": {},
    },
    "id": {
        "name": "Indonesia",
        "lang": "id_ID",
        "flag": "ID",
        "regions": ["Jakarta", "Surabaya", "Medan", "Bali", "Bandung"],
        "yandex_ll": {},
    },
    "pk": {
        "name": "Pakistan",
        "lang": "ur_PK",
        "flag": "PK",
        "regions": ["Karachi", "Lahore", "Islamabad", "Faisalabad"],
        "yandex_ll": {},
    },
}

# Each category has:
#   score     — success probability 0-100 (how likely this niche buys our product)
#   why       — one-liner reasoning shown as tooltip
#   queries   — per-language search terms for maps
NICHE_CATEGORIES = {
    "beauty": {
        "label": "Beauty & Wellness",
        "icon": "💅",
        "score": 92,
        "why": "Appointment-heavy businesses lose 30%+ bookings to missed messages. Instant win.",
        "queries": {
            "tr": ["kuaför", "güzellik salonu", "berber", "nail studio", "spa merkezi", "estetik"],
            "ru": ["салон красоты", "парикмахерская", "барбершоп", "маникюр", "спа"],
            "ar": ["صالون تجميل", "حلاق", "سبا", "مانيكير"],
            "en": ["beauty salon", "barbershop", "nail salon", "spa", "hair salon"],
        },
    },
    "flowers": {
        "label": "Flower Shops",
        "icon": "🌸",
        "score": 88,
        "why": "Orders come at any hour. A 24/7 Telegram bot captures what Instagram DMs miss at night.",
        "queries": {
            "tr": ["çiçekçi", "çiçek atölyesi", "gelin buketi", "çiçek sipariş"],
            "ru": ["цветочный магазин", "флорист", "букет", "цветы"],
            "ar": ["محل زهور", "باقة ورد", "محل ورود"],
            "en": ["flower shop", "florist", "wedding flowers"],
        },
    },
    "fashion": {
        "label": "Fashion & Clothing",
        "icon": "👗",
        "score": 85,
        "why": "High Instagram activity, constant new drops, buyers ask 'is this available?' via DM 24/7.",
        "queries": {
            "tr": ["giyim mağazası", "butik", "erkek giyim", "bayan giyim", "moda butik", "tekstil"],
            "ru": ["магазин одежды", "бутик", "женская одежда", "мужская одежда", "одежда"],
            "ar": ["محل ملابس", "بوتيك", "أزياء رجالية", "أزياء نسائية"],
            "en": ["clothing store", "boutique", "fashion store", "menswear", "womenswear"],
        },
    },
    "restaurants": {
        "label": "Restaurants & Cafes",
        "icon": "🍽️",
        "score": 83,
        "why": "Table reservations and takeout orders via Telegram reduce phone load and no-shows.",
        "queries": {
            "tr": ["restoran", "kafe", "lokanta", "kahvaltı", "et restaurant", "kebapçı"],
            "ru": ["ресторан", "кафе", "кофейня", "столовая", "кебаб"],
            "ar": ["مطعم", "مقهى", "كافيه", "مشاوي"],
            "en": ["restaurant", "cafe", "coffee shop", "diner", "bistro"],
        },
    },
    "events": {
        "label": "Events & Wedding",
        "icon": "🎉",
        "score": 80,
        "why": "Clients compare 5+ vendors. First responder via Telegram often wins the deal.",
        "queries": {
            "tr": ["düğün salonu", "organizasyon", "kına organizasyonu", "fotoğrafçı", "davet"],
            "ru": ["свадебный салон", "организация праздников", "фотограф", "ведущий", "тамада"],
            "ar": ["قاعة أفراح", "تنظيم مناسبات", "مصور"],
            "en": ["wedding venue", "event planner", "photographer", "catering"],
        },
    },
    "dental": {
        "label": "Dental & Medical",
        "icon": "🦷",
        "score": 78,
        "why": "Patients message after clinic hours. A bot captures leads while staff sleeps.",
        "queries": {
            "tr": ["diş kliniği", "diş hekimi", "klinik", "estetik klinik"],
            "ru": ["стоматология", "зубной врач", "клиника", "медцентр"],
            "ar": ["عيادة أسنان", "طبيب أسنان", "عيادة"],
            "en": ["dental clinic", "dentist", "medical clinic"],
        },
    },
    "automotive": {
        "label": "Automotive",
        "icon": "🚗",
        "score": 75,
        "why": "Auto showrooms need fast lead qualification. Buyers compare 3-5 dealers in one evening.",
        "queries": {
            "tr": ["oto galeri", "araba satış", "oto servis", "ikinci el araç", "araç kiralama"],
            "ru": ["автосалон", "автосервис", "автомобили", "авто", "шиномонтаж"],
            "ar": ["معرض سيارات", "تأجير سيارات", "كراج"],
            "en": ["car dealership", "auto service", "car rental", "auto repair"],
        },
    },
    "retail": {
        "label": "Retail & Shops",
        "icon": "🛍️",
        "score": 72,
        "why": "Any shop with Instagram and no website is leaving orders on the table.",
        "queries": {
            "tr": ["market", "mağaza", "züccaciye", "mobilya mağazası", "elektronik mağaza"],
            "ru": ["магазин", "торговая точка", "супермаркет", "бытовая техника"],
            "ar": ["محل", "متجر", "بقالة"],
            "en": ["shop", "store", "retail", "furniture store", "electronics store"],
        },
    },
    "hotels": {
        "label": "Hotels & Tourism",
        "icon": "🏨",
        "score": 70,
        "why": "Tourists book late at night. A 24/7 Telegram bot answers and holds the room.",
        "queries": {
            "tr": ["otel", "pansiyon", "butik otel", "tatil köyü", "apart otel"],
            "ru": ["гостиница", "отель", "хостел", "санаторий", "апартаменты"],
            "ar": ["فندق", "نزل", "شقق فندقية"],
            "en": ["hotel", "guesthouse", "boutique hotel", "resort"],
        },
    },
    "construction": {
        "label": "Construction & Prefab",
        "icon": "🏗️",
        "score": 62,
        "why": "Long sales cycle but tickets are large ($5k+). Qualifying leads early saves time.",
        "queries": {
            "tr": ["prefabrik ev", "inşaat firması", "yapı market", "tadilat"],
            "ru": ["строительная компания", "ремонт квартир", "отделка", "строительство"],
            "ar": ["شركة بناء", "مقاول", "ديكور"],
            "en": ["construction company", "prefab house", "renovation", "contractor"],
        },
    },
    "education": {
        "label": "Education & Courses",
        "icon": "📚",
        "score": 58,
        "why": "Language and skills courses need enrolment automation; follow-up converts trials.",
        "queries": {
            "tr": ["dil kursu", "özel ders", "eğitim merkezi", "kurs", "sürücü kursu"],
            "ru": ["языковые курсы", "репетитор", "учебный центр", "онлайн курсы"],
            "ar": ["مركز تعليمي", "دروس خصوصية", "كورسات"],
            "en": ["language school", "tutoring", "training center", "online course"],
        },
    },
    "realestate": {
        "label": "Real Estate",
        "icon": "🏠",
        "score": 55,
        "why": "Agents juggle many buyers. A CRM + Telegram bot for instant listing notifications converts.",
        "queries": {
            "tr": ["emlak", "gayrimenkul", "kiralık daire", "satılık ev"],
            "ru": ["недвижимость", "агентство недвижимости", "аренда квартир"],
            "ar": ["عقارات", "شقق للبيع", "تأجير عقارات"],
            "en": ["real estate", "property agency", "apartments for rent"],
        },
    },
    "barber": {
        "label": "Барберы и Парикмахерские",
        "icon": "💈",
        "score": 90,
        "why": "Запись через Telegram — новый стандарт. Барберы без бота теряют клиентов ночью.",
        "queries": {
            "ru": ["барбершоп", "парикмахерская", "мужские стрижки", "барбер", "цирюльня"],
            "tr": ["berber", "erkek kuaförü", "sakal tıraşı", "erkek saç kesimi"],
            "ar": ["حلاق رجالي", "صالون رجالي", "حلاق"],
            "en": ["barbershop", "barber", "men's haircut", "men's grooming"],
        },
    },
    "clinics": {
        "label": "Клиники и Медцентры",
        "icon": "🏥",
        "score": 82,
        "why": "Пациенты пишут после рабочего дня. Бот фиксирует заявку — врач перезванивает утром.",
        "queries": {
            "ru": ["медицинский центр", "клиника", "поликлиника", "врач", "медцентр", "диагностика"],
            "tr": ["sağlık merkezi", "klinik", "poliklinik", "doktor", "tıp merkezi"],
            "ar": ["مركز طبي", "عيادة", "مستوصف", "مستشفى"],
            "en": ["medical clinic", "health center", "doctor", "private clinic"],
        },
    },
    "cleaning": {
        "label": "Клининг",
        "icon": "🧹",
        "score": 85,
        "why": "Заказы разовые и срочные — кто первый ответил, тот и получил клиента.",
        "queries": {
            "ru": ["клининг", "уборка квартир", "уборка офисов", "клининговая компания", "химчистка мебели"],
            "tr": ["temizlik şirketi", "ev temizliği", "ofis temizliği", "temizlikçi"],
            "ar": ["شركة تنظيف", "تنظيف منازل", "تنظيف مكاتب"],
            "en": ["cleaning company", "house cleaning", "office cleaning", "maid service"],
        },
    },
    "autoservice": {
        "label": "Автосервисы и СТО",
        "icon": "🔧",
        "score": 80,
        "why": "Срочный ремонт — клиент хочет ответ немедленно. Бот принимает заявки круглосуточно.",
        "queries": {
            "ru": ["автосервис", "СТО", "шиномонтаж", "автомастерская", "ремонт авто", "кузовной ремонт"],
            "tr": ["oto servis", "tamir atölyesi", "lastik servisi", "araba tamiri", "oto tamirci"],
            "ar": ["ورشة سيارات", "صيانة سيارات", "إصلاح سيارات", "كراج"],
            "en": ["auto repair", "car service", "tire shop", "mechanic", "body shop"],
        },
    },
    "bakery": {
        "label": "Булочные и Выпечки",
        "icon": "🥐",
        "score": 84,
        "why": "Предзаказ торта или пирогов через Telegram — удобно клиенту и прибыльно пекарне.",
        "queries": {
            "ru": ["пекарня", "булочная", "кондитерская", "выпечка", "торты на заказ", "хлеб"],
            "tr": ["fırın", "pastane", "ekmek fırını", "pastacı", "kek sipariş"],
            "ar": ["مخبز", "حلويات", "كيك", "خبز"],
            "en": ["bakery", "pastry shop", "bread shop", "confectionery"],
        },
    },
    "homebaking": {
        "label": "Домашняя Выпечка",
        "icon": "🎂",
        "score": 88,
        "why": "Малый бизнес без сайта — только Instagram. Telegram-бот автоматизирует приём заказов.",
        "queries": {
            "ru": ["домашняя выпечка", "торты домашние", "пирожки домашние", "домашние торты на заказ", "кондитер на дому"],
            "tr": ["ev yapımı kek", "ev pastacılığı", "ev yemekleri sipariş"],
            "ar": ["حلويات منزلية", "كيك منزلي", "طلبات منزلية"],
            "en": ["home bakery", "homemade cakes", "home baked goods"],
        },
    },
    "fishmarket": {
        "label": "Рыбные магазины",
        "icon": "🐟",
        "score": 76,
        "why": "Свежая рыба = срочная покупка. Боты помогают сообщать о завозе и принимать предзаказы.",
        "queries": {
            "ru": ["рыбный магазин", "рыба и морепродукты", "рыбный рынок", "морепродукты", "рыбная лавка"],
            "tr": ["balık satışı", "balıkçı", "deniz ürünleri", "balık market"],
            "ar": ["محل أسماك", "أسماك وبحريات", "سوق السمك"],
            "en": ["fish shop", "seafood shop", "fish market", "fishmonger"],
        },
    },
}

DB_PATH = os.path.join(os.path.dirname(__file__), "db", "outreach.db")
EXPORTS_DIR = os.path.join(os.path.dirname(__file__), "exports")
