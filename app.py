
import streamlit as st
import json
from datetime import datetime

# =====================================
# AI DIGITAL STUDIO v0.8
# UNIVERSAL CONTENT STUDIO
# =====================================

st.set_page_config(
    page_title="AI Digital Studio",
    page_icon="🚀",
    layout="centered"
)

# ---------- НАСТРОЙКИ ----------

st.title("🚀 AI Digital Studio")
st.caption("Universal Content Studio | Version 0.8")

st.write(
    "Создавайте профессиональный коммерческий "
    "контент для товаров, услуг и бизнеса."
)

st.divider()

# ---------- СОСТОЯНИЕ ПРИЛОЖЕНИЯ ----------

if "history" not in st.session_state:
    st.session_state.history = []

if "last_result" not in st.session_state:
    st.session_state.last_result = None

# ---------- ТИПЫ КОНТЕНТА ----------

content_types = {
    "Объявление о продаже товара":
        "Создай привлекательное объявление о продаже товара.",

    "Описание для интернет-магазина":
        "Создай профессиональное описание товара для интернет-магазина.",

    "Рекламный пост":
        "Создай рекламную публикацию для социальных сетей.",

    "Описание услуги":
        "Создай убедительное описание услуги для потенциальных клиентов.",

    "Коммерческое предложение":
        "Подготовь структурированное коммерческое предложение.",

    "Ответ клиенту":
        "Подготовь вежливый и профессиональный ответ клиенту."
}

# ---------- ВКЛАДКИ ----------

tab_create, tab_history = st.tabs(
    ["✨ Создать контент", "📚 История"]
)

# =====================================
# ВКЛАДКА 1. СОЗДАНИЕ КОНТЕНТА
# =====================================

with tab_create:

    st.header("1. Выбери задачу")

    with st.form("content_form"):

        content_type = st.selectbox(
            "Что будем создавать?",
            list(content_types.keys())
        )

        st.subheader("Информация о проекте")

        name = st.text_input(
            "Название товара, услуги или компании"
        )

        brand = st.text_input(
            "Производитель или название компании"
        )

        audience = st.text_input(
            "Целевая аудитория"
        )

        facts = st.text_area(
            "Характеристики, преимущества и факты",
            height=130
        )

        price = st.text_input(
            "Цена или стоимость"
        )

        defects = st.text_area(
            "Недостатки и ограничения",
            height=80
        )

        st.subheader("Настройки публикации")

        platform = st.selectbox(
            "Где будет использоваться текст?",
            [
                "Авито",
                "Интернет-магазин",
                "ВКонтакте",
                "Telegram",
                "Другие социальные сети",
                "Сайт компании",
                "Универсальный формат"
            ]
        )

        tone = st.selectbox(
            "Стиль текста",
            [
                "Профессиональный",
                "Дружелюбный",
                "Убедительный",
                "Краткий и информативный",
                "Премиальный"
            ]
        )

        submitted = st.form_submit_button(
            "🚀 Создать контент",
            type="primary",
            use_container_width=True
        )

    # ---------- ОБРАБОТКА ----------

    if submitted:

        if not name.strip():
            st.error("Укажи название товара или услуги.")

        elif not facts.strip():
            st.error("Добавь фактическую информацию.")

        else:

            prompt = f"""
Ты профессиональный специалист по коммерческому контенту.

ТВОЯ ЗАДАЧА:
{content_types[content_type]}

ИНФОРМАЦИЯ О ПРОЕКТЕ:

Название: {name}
Компания или производитель: {brand or "Не указано"}
Целевая аудитория: {audience or "Не указана"}
Характеристики и факты: {facts}
Цена: {price or "Не указана"}
Недостатки и ограничения: {defects or "Не указаны"}

ПЛОЩАДКА:
{platform}

СТИЛЬ:
{tone}

ТРЕБОВАНИЯ:

1. Не выдумывай характеристики и факты.
2. Не скрывай указанные недостатки.
3. Не добавляй неподтвержденные обещания.
4. Пиши грамотно и естественно.
5. Учитывай целевую аудиторию.
6. Адаптируй текст под выбранную площадку.
7. Избегай навязчивой рекламы.
8. Не используй ложные гарантии.
9. Если информации недостаточно, задай уточняющие вопросы.
10. Создай готовый коммерческий материал.

РЕЗУЛЬТАТ:

Сначала подготовь основной текст.
Затем предложи подходящий заголовок.
В конце добавь рекомендации по улучшению материала,
если они действительно необходимы.

Работай профессионально, честно и убедительно.
"""

            result = {
                "date": datetime.now().strftime(
                    "%d.%m.%Y %H:%M"
                ),
                "type": content_type,
                "name": name,
                "platform": platform,
                "tone": tone,
                "prompt": prompt,
                "facts": facts,
                "price": price
            }

            st.session_state.history.insert(0, result)

            st.session_state.last_result = result

            st.success("Контент успешно подготовлен!")

    # ---------- РЕЗУЛЬТАТ ----------

    if st.session_state.last_result:

        st.divider()
        st.header("2. Готовый запрос")

        st.caption(
            "Скопируй запрос и передай его ChatGPT "
            "для получения готового текста."
        )

        st.code(
            st.session_state.last_result["prompt"],
            language="text"
        )

        st.download_button(
            "📥 Скачать запрос TXT",
            data=st.session_state.last_result["prompt"],
            file_name="ai_digital_studio_prompt.txt",
            mime="text/plain",
            use_container_width=True
        )

# =====================================
# ВКЛАДКА 2. ИСТОРИЯ
# =====================================

with tab_history:

    st.header("📚 История генераций")

    history = st.session_state.history

    if history:

        st.metric(
            "Всего создано материалов",
            len(history)
        )

        st.divider()

        for index, item in enumerate(history):

            with st.expander(
                f"{item['name']} — {item['type']} | {item['date']}"
            ):

                st.write("**Площадка:**", item["platform"])
                st.write("**Стиль:**", item["tone"])

                st.code(
                    item["prompt"],
                    language="text"
                )

                st.download_button(
                    "Скачать этот запрос",
                    data=item["prompt"],
                    file_name=f"prompt_{index + 1}.txt",
                    mime="text/plain",
                    key=f"download_{index}"
                )

        # ---------- ЭКСПОРТ ----------

        st.divider()

        history_json = json.dumps(
            history,
            ensure_ascii=False,
            indent=4
        )

        st.download_button(
            "📥 Скачать всю историю JSON",
            data=history_json,
            file_name="ai_digital_studio_history.json",
            mime="application/json",
            use_container_width=True
        )

        # ---------- ОЧИСТКА ----------

        if st.button(
            "🗑 Очистить историю",
            use_container_width=True
        ):

            st.session_state.history = []
            st.session_state.last_result = None

            st.rerun()

    else:

        st.info(
            "История пока пустая. "
            "Создай первый материал!"
        )

# =====================================
# ПОДВАЛ
# =====================================

st.divider()

st.caption(
    "AI Digital Studio © 2026 | Version 0.8"
)
