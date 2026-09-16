"""
Cold Outreach Dashboard — Streamlit UI
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pandas as pd
import streamlit as st
from datetime import datetime

from config import COUNTRIES, NICHES
from db.database import init_db, insert_lead, get_leads, get_stats, update_lead_status, mark_message_sent, mark_replied
from templates.messages import TEMPLATES, render, all_labels

# ── Init ─────────────────────────────────────────────────────────────────────
init_db()
st.set_page_config(
    page_title="Cold Outreach CRM",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Sidebar nav ──────────────────────────────────────────────────────────────
st.sidebar.title("🎯 Cold Outreach")
page = st.sidebar.radio(
    "Навигация",
    ["📊 Дашборд", "🔍 Поиск лидов", "📋 База лидов", "✉️ Сообщения", "📤 Экспорт"],
    label_visibility="collapsed",
)

# ── Helper: stats bar ────────────────────────────────────────────────────────
def _stats_bar():
    stats = get_stats()
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Всего", stats["total"])
    c2.metric("Новых", stats["new_count"])
    c3.metric("Отправлено", stats["contacted"])
    c4.metric("Ответили", stats["replied"])
    c5.metric("Сделок", stats["deals"])

# ══════════════════════════════════════════════════════════════════════════════
# PAGE: DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
if page == "📊 Дашборд":
    st.title("📊 Дашборд")
    _stats_bar()
    st.divider()

    stats = get_stats()

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("По статусам")
        if stats["by_status"]:
            df_status = pd.DataFrame(stats["by_status"])
            st.bar_chart(df_status.set_index("status")["cnt"])
        else:
            st.info("Нет данных")

    with col2:
        st.subheader("По странам")
        if stats["by_country"]:
            df_country = pd.DataFrame(stats["by_country"])
            country_map = {k: v["name"] for k, v in COUNTRIES.items()}
            df_country["label"] = df_country["country_code"].map(lambda x: country_map.get(x, x))
            st.bar_chart(df_country.set_index("label")["cnt"])
        else:
            st.info("Нет данных")

    # Recent leads
    st.subheader("Последние лиды")
    leads = get_leads()[:20]
    if leads:
        df = pd.DataFrame(leads)[["name", "city", "country_code", "phone", "status", "created_at"]]
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("Лидов нет. Используй «Поиск лидов» чтобы найти первых клиентов.")

# ══════════════════════════════════════════════════════════════════════════════
# PAGE: SEARCH
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🔍 Поиск лидов":
    st.title("🔍 Поиск лидов")
    st.caption("Ищем бизнесы через Яндекс.Карты и Google Maps")

    col1, col2 = st.columns([1, 1])

    with col1:
        # Country selection
        country_options = {f"{v['flag']} {v['name']}": k for k, v in COUNTRIES.items()}
        selected_label = st.selectbox("🌍 Страна / регион", list(country_options.keys()))
        country_code = country_options[selected_label]
        country_cfg = COUNTRIES[country_code]

        # City
        cities = country_cfg["regions"]
        selected_cities = st.multiselect("🏙️ Города", cities, default=[cities[0]])

    with col2:
        # Niche / query
        niche_options = NICHES + ["— свой запрос —"]
        selected_niche = st.selectbox("🔎 Ниша / запрос", niche_options)
        if selected_niche == "— свой запрос —":
            query = st.text_input("Введи свой запрос")
        else:
            query = selected_niche

        # Source
        source = st.radio("Источник", ["Яндекс.Карты", "Google Maps", "Оба"], horizontal=True)

        # Max results
        max_results = st.slider("Макс. результатов на город", 10, 100, 30)

    st.divider()

    # Preview query
    if query and selected_cities:
        st.info(f"Будет найдено: **«{query}»** в {', '.join(selected_cities)} ({country_cfg['name']})")

        if st.button("🚀 Запустить поиск", type="primary", use_container_width=True):
            progress = st.progress(0, text="Инициализация...")
            total_found = 0

            for i, city in enumerate(selected_cities):
                progress.progress(
                    (i) / len(selected_cities),
                    text=f"Ищем в {city}..."
                )

                ll = country_cfg.get("yandex_ll", {}).get(city, "")
                lang = "ru" if country_code in ("ru", "kz") else "en"

                try:
                    if source in ("Яндекс.Карты", "Оба") and ll:
                        from scraper.yandex_maps import scrape_yandex_sync
                        results = scrape_yandex_sync(
                            query=query,
                            city=city,
                            ll=ll,
                            country_code=country_code,
                            country_name=country_cfg["name"],
                            max_results=max_results,
                            lang=lang,
                        )
                        for r in results:
                            insert_lead(r)
                        total_found += len(results)
                        st.success(f"✅ Яндекс · {city}: {len(results)} лидов")

                    if source in ("Google Maps", "Оба"):
                        from scraper.google_maps import scrape_google_sync
                        results = scrape_google_sync(
                            query=query,
                            city=city,
                            country_code=country_code,
                            country_name=country_cfg["name"],
                            max_results=max_results,
                        )
                        for r in results:
                            insert_lead(r)
                        total_found += len(results)
                        st.success(f"✅ Google · {city}: {len(results)} лидов")

                except Exception as e:
                    st.error(f"Ошибка ({city}): {e}")

            progress.progress(1.0, text="Готово!")
            st.balloons()
            st.success(f"🎉 Найдено и сохранено: **{total_found}** лидов")
    else:
        st.warning("Выбери страну, город и нишу для поиска")

    # Quick manual add
    with st.expander("➕ Добавить лид вручную"):
        with st.form("manual_lead"):
            c1, c2 = st.columns(2)
            m_name = c1.text_input("Название")
            m_phone = c2.text_input("Телефон")
            m_city = c1.text_input("Город")
            m_country = c2.selectbox("Страна", list(COUNTRIES.keys()))
            m_category = st.text_input("Категория")
            m_notes = st.text_area("Заметки")
            if st.form_submit_button("Добавить"):
                insert_lead({
                    "name": m_name, "phone": m_phone, "city": m_city,
                    "country_code": m_country,
                    "country": COUNTRIES[m_country]["name"],
                    "category": m_category, "notes": m_notes,
                    "source": "manual",
                })
                st.success("Добавлено!")

# ══════════════════════════════════════════════════════════════════════════════
# PAGE: LEADS DATABASE
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📋 База лидов":
    st.title("📋 База лидов")
    _stats_bar()
    st.divider()

    # Filters
    fc1, fc2, fc3, fc4 = st.columns(4)
    f_country = fc1.selectbox(
        "Страна",
        ["Все"] + list(COUNTRIES.keys()),
        format_func=lambda x: "Все" if x == "Все" else f"{COUNTRIES[x]['flag']} {COUNTRIES[x]['name']}"
    )
    f_status = fc2.selectbox("Статус", ["Все", "new", "contacted", "replied", "no_answer", "not_interested"])
    f_phone = fc3.checkbox("Только с телефоном", value=True)
    f_search = fc4.text_input("Поиск по имени/городу")

    filters = {}
    if f_country != "Все":
        filters["country_code"] = f_country
    if f_status != "Все":
        filters["status"] = f_status
    if f_phone:
        filters["has_phone"] = True

    leads = get_leads(filters)
    if f_search:
        leads = [l for l in leads if f_search.lower() in (l["name"] or "").lower()
                 or f_search.lower() in (l["city"] or "").lower()]

    st.caption(f"Найдено: {len(leads)}")

    if not leads:
        st.info("Нет лидов по фильтрам")
    else:
        for lead in leads:
            flag = COUNTRIES.get(lead["country_code"] or "", {}).get("flag", "🏳️")
            status_colors = {
                "new": "🔵", "contacted": "🟡", "replied": "🟢",
                "no_answer": "⚫", "not_interested": "🔴"
            }
            dot = status_colors.get(lead["status"], "⚪")

            with st.expander(
                f"{dot} {flag} **{lead['name']}** — {lead['city']} | {lead['phone'] or '—'}",
                expanded=False
            ):
                c1, c2, c3 = st.columns([2, 2, 1])
                c1.write(f"**Адрес:** {lead['address'] or '—'}")
                c1.write(f"**Сайт:** {lead['website'] or '—'}")
                c1.write(f"**Категория:** {lead['category'] or '—'}")
                c2.write(f"**Источник:** {lead['source']}")
                c2.write(f"**Рейтинг:** {lead['rating'] or '—'} ({lead['reviews_count'] or 0} отзывов)")
                c2.write(f"**Создан:** {lead['created_at'][:10]}")

                if lead["message_text"]:
                    st.text_area("Отправленное сообщение", lead["message_text"], disabled=True, height=100)

                # Status update
                new_status = c3.selectbox(
                    "Статус",
                    ["new", "contacted", "replied", "no_answer", "not_interested"],
                    index=["new", "contacted", "replied", "no_answer", "not_interested"].index(lead["status"]),
                    key=f"status_{lead['id']}"
                )
                notes = c3.text_input("Заметка", value=lead["notes"] or "", key=f"note_{lead['id']}")

                if c3.button("Сохранить", key=f"save_{lead['id']}"):
                    update_lead_status(lead["id"], new_status, notes)
                    st.rerun()

                if lead["maps_url"]:
                    st.markdown(f"[🗺 Открыть на карте]({lead['maps_url']})", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE: MESSAGES
# ══════════════════════════════════════════════════════════════════════════════
elif page == "✉️ Сообщения":
    st.title("✉️ Шаблоны и отправка")

    tab1, tab2 = st.tabs(["📝 Шаблоны", "🚀 Рассылка"])

    with tab1:
        st.subheader("Шаблоны сообщений")
        lang_filter = st.radio("Язык", ["Все", "ru", "tr", "ar"], horizontal=True)

        for key, tmpl in TEMPLATES.items():
            if lang_filter != "Все" and tmpl["lang"] != lang_filter:
                continue
            with st.expander(f"📌 {tmpl['label']}"):
                preview = tmpl["text"].format(name="Название бизнеса")
                st.text_area("Текст", preview, height=200, disabled=True, key=f"tmpl_{key}")
                st.caption(f"Ключ: `{key}` | Язык: {tmpl['lang']} | Ниша: {tmpl['niche']}")

    with tab2:
        st.subheader("Подготовить сообщения к отправке")

        # Select template
        tmpl_labels = {v["label"]: k for k, v in TEMPLATES.items()}
        selected_label_t = st.selectbox("Шаблон", list(tmpl_labels.keys()))
        template_key = tmpl_labels[selected_label_t]

        # Select leads to message
        fc1, fc2 = st.columns(2)
        f_country_m = fc1.selectbox(
            "Страна лидов",
            ["Все"] + list(COUNTRIES.keys()),
            format_func=lambda x: "Все" if x == "Все" else f"{COUNTRIES[x]['flag']} {COUNTRIES[x]['name']}",
            key="msg_country"
        )
        only_new = fc2.checkbox("Только новые (не отправляли)", value=True)

        filters_m = {}
        if f_country_m != "Все":
            filters_m["country_code"] = f_country_m
        if only_new:
            filters_m["status"] = "new"
        filters_m["has_phone"] = True

        leads_m = get_leads(filters_m)
        st.caption(f"Лидов под критерии: **{len(leads_m)}**")

        if leads_m:
            # Preview
            first = leads_m[0]
            st.subheader("Предпросмотр сообщения")
            preview_text = render(template_key, first["name"])
            st.text_area("Сообщение (пример для первого лида)", preview_text, height=200)

            st.divider()
            st.subheader("Скопировать сообщения")
            st.info(
                "Telegram не позволяет автоматическую отправку через bot API незнакомым людям. "
                "Скопируй текст ниже и отправляй через личный аккаунт или используй Telegram Desktop."
            )

            selected_leads = st.multiselect(
                "Выбери лидов для подготовки",
                options=[l["id"] for l in leads_m],
                format_func=lambda lid: next((f"{l['name']} ({l['phone']})" for l in leads_m if l["id"] == lid), str(lid)),
                default=[l["id"] for l in leads_m[:5]]
            )

            if selected_leads:
                for lid in selected_leads:
                    lead = next(l for l in leads_m if l["id"] == lid)
                    msg = render(template_key, lead["name"])
                    col_a, col_b = st.columns([3, 1])
                    col_a.text_area(
                        f"{lead['name']} · {lead['phone']}",
                        msg,
                        height=150,
                        key=f"msg_{lid}"
                    )
                    if col_b.button("✅ Отмечено отправленным", key=f"sent_{lid}"):
                        mark_message_sent(lid, msg, template_key)
                        st.success(f"Отмечено для {lead['name']}")
                    if lead["phone"]:
                        clean_phone = lead["phone"].lstrip("+")
                        col_b.markdown(
                            f"[📱 Открыть в Telegram](https://t.me/+{clean_phone})",
                            unsafe_allow_html=True
                        )
        else:
            st.warning("Нет лидов по выбранным фильтрам")

# ══════════════════════════════════════════════════════════════════════════════
# PAGE: EXPORT
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📤 Экспорт":
    st.title("📤 Экспорт данных")

    fc1, fc2 = st.columns(2)
    f_country_e = fc1.selectbox(
        "Страна",
        ["Все"] + list(COUNTRIES.keys()),
        format_func=lambda x: "Все" if x == "Все" else f"{COUNTRIES[x]['flag']} {COUNTRIES[x]['name']}",
        key="exp_country"
    )
    f_status_e = fc2.selectbox(
        "Статус",
        ["Все", "new", "contacted", "replied"],
        key="exp_status"
    )

    filters_e = {}
    if f_country_e != "Все":
        filters_e["country_code"] = f_country_e
    if f_status_e != "Все":
        filters_e["status"] = f_status_e

    leads_e = get_leads(filters_e)
    st.caption(f"Записей для экспорта: **{len(leads_e)}**")

    if leads_e:
        df_export = pd.DataFrame(leads_e)

        col1, col2 = st.columns(2)

        # CSV
        csv = df_export.to_csv(index=False).encode("utf-8-sig")
        col1.download_button(
            "📥 Скачать CSV",
            data=csv,
            file_name=f"leads_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
            mime="text/csv",
            use_container_width=True,
        )

        # Excel
        import io
        buf = io.BytesIO()
        with pd.ExcelWriter(buf, engine="openpyxl") as writer:
            df_export.to_excel(writer, index=False, sheet_name="Leads")
        buf.seek(0)
        col2.download_button(
            "📥 Скачать Excel",
            data=buf.getvalue(),
            file_name=f"leads_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )

        st.dataframe(df_export, use_container_width=True, hide_index=True)
    else:
        st.info("Нет данных для экспорта")
