"""
Cold outreach templates.
Rule: conversational, under 80 words, ask a question don't accuse, concrete ROI, soft CTA.
"""

TEMPLATES = {

    # ── KZ / RU — HOTELS ─────────────────────────────────────────────────────
    "ru_hotels_1": {
        "lang": "ru",
        "niche": "hotels",
        "label": "RU · Отели — прямые брони",
        "text": (
            "Добрый день!\n\n"
            "Искал отели и нашёл «{name}» - своего сайта нет?\n\n"
            "Каждое бронирование через Booking обходится в 15-20%. "
            "Свой сайт окупается за 5-10 прямых броней.\n\n"
            "Делаю сайты с онлайн-бронированием - гость платит вам напрямую. "
            "Могу показать пример, займёт 5 минут."
        ),
    },

    # ── KZ / RU — DENTAL ─────────────────────────────────────────────────────
    "ru_dental_1": {
        "lang": "ru",
        "niche": "dental",
        "label": "RU · Стоматология — запись онлайн",
        "text": (
            "Добрый день!\n\n"
            "Искал стоматологию и нашёл «{name}» - онлайн-записи нет?\n\n"
            "Пациенты всё чаще ищут в Google и записываются прямо на сайте. "
            "Без этого они уходят к конкурентам - особенно вечером, когда никто не берёт трубку.\n\n"
            "Делаю сайты для клиник с онлайн-записью. Покажу пример - 5 минут."
        ),
    },

    # ── TURKEY — DENTAL ──────────────────────────────────────────────────────
    "tr_dental_1": {
        "lang": "tr",
        "niche": "dental",
        "label": "TR · Diş Kliniği — online randevu",
        "text": (
            "Merhaba!\n\n"
            "«{name}» kliniğinizi aradım - online randevu sisteminiz var mı?\n\n"
            "Google'da klinik arayan hastalar, randevu alabildikleri yere gidiyor. "
            "Akşam telefon açılmadığında hasta gidiyor.\n\n"
            "Diş klinikleri için online randevu sitesi yapıyorum. "
            "5 dakika örnek gösterebilir miyim?"
        ),
    },

    # ── TURKEY — HOTELS ──────────────────────────────────────────────────────
    "tr_hotels_1": {
        "lang": "tr",
        "niche": "hotels",
        "label": "TR · Otel — direkt rezervasyon",
        "text": (
            "Merhaba!\n\n"
            "«{name}» otelinizi buldum - kendi web siteniz var mı?\n\n"
            "Booking.com her rezervasyondan %%15-20 alıyor. "
            "Kendi siteniz = misafir doğrudan ödüyor, komisyon yok.\n\n"
            "Oteller için rezervasyon sistemli site yapıyorum. "
            "5 dakika örnek gösterebilir miyim?"
        ),
    },

    # ── ARABIC — DENTAL (SA / AE) ────────────────────────────────────────────
    "ar_dental_1": {
        "lang": "ar",
        "niche": "dental",
        "label": "AR · عيادة أسنان — حجز أونلاين",
        "text": (
            "السلام عليكم!\n\n"
            "وجدت عيادة «{name}» — هل لديكم نظام حجز إلكتروني؟\n\n"
            "المرضى يبحثون على Google ويختارون العيادة التي تتيح الحجز مباشرة. "
            "بدون موقع، يذهبون للمنافس.\n\n"
            "أبني مواقع لعيادات الأسنان مع حجز أونلاين. "
            "هل يمكنني إظهار مثال في 5 دقائق؟"
        ),
    },

    # ── ARABIC — HOTELS (SA / AE) ────────────────────────────────────────────
    "ar_hotels_1": {
        "lang": "ar",
        "niche": "hotels",
        "label": "AR · فندق — حجز مباشر",
        "text": (
            "السلام عليكم!\n\n"
            "وجدت «{name}» — هل لديكم موقع للحجز المباشر؟\n\n"
            "Booking.com تأخذ 15-20%% من كل حجز. "
            "موقعكم الخاص - الضيف يدفع مباشرة، بدون عمولة.\n\n"
            "أبني مواقع للفنادق مع نظام الحجز. "
            "هل يمكنني إظهار مثال في 5 دقائق؟"
        ),
    },

    # ── ENGLISH — DENTAL (AE / Dubai) ────────────────────────────────────────
    "en_dental_1": {
        "lang": "en",
        "niche": "dental",
        "label": "EN · Dental Clinic — online booking",
        "text": (
            "Hi!\n\n"
            "Found {name} — do you have an online booking system?\n\n"
            "Patients searching for a dentist choose clinics where they can book instantly. "
            "Without a website, they go to your competitor — especially after hours.\n\n"
            "I build dental websites with online appointments. "
            "5 minutes to show you an example?"
        ),
    },

    # ── ENGLISH — HOTELS (AE / Dubai) ────────────────────────────────────────
    "en_hotels_1": {
        "lang": "en",
        "niche": "hotels",
        "label": "EN · Hotel — direct bookings",
        "text": (
            "Hi!\n\n"
            "Found {name} — do you have your own booking website?\n\n"
            "Booking.com takes 15-20%% per reservation. "
            "Your own website means guests pay you directly - no commission.\n\n"
            "I build hotel websites with direct booking. "
            "5 minutes to show you an example?"
        ),
    },

    # ── RU — BEAUTY ──────────────────────────────────────────────────────────
    "ru_beauty_1": {
        "lang": "ru",
        "niche": "beauty",
        "label": "RU · Красота — онлайн-запись",
        "text": (
            "Добрый день!\n\n"
            "Нашёл «{name}» — онлайн-записи к мастеру нет?\n\n"
            "Клиенты ищут мастера вечером, пишут в директ - к утру уже нашли другого. "
            "Сайт с записью решает это.\n\n"
            "Делаю сайты с онлайн-записью. Покажу пример — 5 минут."
        ),
    },
}


NICHE_LANG_DEFAULT = {
    ("hotels", "ru"): "ru_hotels_1",
    ("hotels", "tr"): "tr_hotels_1",
    ("hotels", "ar"): "ar_hotels_1",
    ("hotels", "en"): "en_hotels_1",
    ("dental", "ru"): "ru_dental_1",
    ("dental", "tr"): "tr_dental_1",
    ("dental", "ar"): "ar_dental_1",
    ("dental", "en"): "en_dental_1",
    ("beauty", "ru"): "ru_beauty_1",
}

COUNTRY_LANG = {
    "kz": "ru", "ru": "ru",
    "tr": "tr",
    "ae": "en", "sa": "ar", "eg": "ar",
    "ma": "ar", "qa": "ar", "kw": "ar",
}


def suggest_template(niche: str, country_code: str) -> str:
    lang = COUNTRY_LANG.get(country_code, "en")
    return NICHE_LANG_DEFAULT.get((niche, lang), list(TEMPLATES.keys())[0])


def render(template_key: str, business_name: str) -> str:
    tmpl = TEMPLATES.get(template_key)
    if not tmpl:
        return ""
    return tmpl["text"].format(name=business_name)


def all_labels() -> list[tuple[str, str]]:
    return [(k, v["label"]) for k, v in TEMPLATES.items()]
