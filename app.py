
import streamlit as st
import json
from datetime import datetime

st.set_page_config(
    page_title="AI Digital Studio",
    page_icon="🚀",
    layout="centered"
)

# ---------- ДИЗАЙН ----------

st.title("🚀 AI Digital Studio")
st.caption("Universal Content Studio")
st.write(
    "Создавайте коммерческие тексты для товаров, "
    "услуг и бизнеса."
)

st.divider()

# ---------- ИСТОРИЯ ----------

if "history" not in st.session_state:
    st.session_state.history = []

# ---------- ТИП КОНТЕНТА ----------

content_types = {
    "Объявление о продаже товара": "Создай привлекательное объявление о продаже товара.",
    "Описание для интернет-магазина": "Создай профессиональное описание товара для интернет-магазина.",
    "Рекламный пост": "Создай рекламную публикацию для социальных сетей.",
    "Описание услуги": "Создай убедительное описание услуги для потенциальных клиентов.",
    "Коммерческое предложение": "Подготовь структурированное коммерческое предложение.",
    "Ответ клиенту": "Подготовь вежливый и профессиональный ответ клиенту."
}

st.header("1. Выбери задачу")

content_type = st.selectbox(
    "Что будем создавать?",
    list(content_types.keys())
)

# ---------- ДАННЫЕ ----------

st.header("2. Информация")

with st.form("content_form"):

    name = st.text_input(
        "Название товара, услуги или компании"
    )

    brand = st.text_input(
        "Производитель или название компании"
    )

    audience = st.text_input(
        "Для кого предназначен текст?"
    )

    facts = st.text_area(
        "Основные характеристики, преимущества и факты",
        height=120
    )

    price = st.text_input(
        "Цена или стоимость (если применимо)"
    )

    defects = st.text_area(
        "Недостатки или важные ограничения (если есть)"
    )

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
        "Создать контент",
        type="primary",
        use_container_width=True
    )

# ---------- СОЗДАНИЕ ЗАПРОСА ----------

if submitted:

    if not name.strip():
        st.error("Укажи название товара, услуги или компании.")

    elif not facts.strip():
        st.error("Добавь характеристики или фактическую информацию.")

    else:

        prompt = f"""
Ты профессиональный специалист по коммерческому контенту.

ЗАДАЧА:
{content_types[content_type]}

ИНФОРМАЦИЯ:
Название: {name}
Производитель или компания: {brand or "Не указано"}
Целевая аудитория: {audience or "Не указана"}
Факты и характеристики: {facts}
Цена: {price or "Не указана"}
Недостатки и ограничения: {defects or "Не указаны"}
Площадка: {platform}
Стиль: {tone}

ПРАВИЛА:
1. Не выдумывай характеристики, факты и преимущества.
2. Не скрывай указанные недостатки и ограничения.
3. Не добавляй неподтверждённые обещания.
4. Пиши грамотно и понятно.
5. Учитывай выбранную площадку и аудиторию.
6. Сделай текст привлекательным, но честным.
7. Если информации недостаточно, перечисли вопросы,
   которые нужно уточнить.
8. Не используй ложные гарантии и недостоверные заявления.

Подготовь готовый коммерческий текст.
"""

        result = {
            "date": datetime.now().strftime("%d.%m.%Y %H:%M"),
            "type": content_type,
            "name": name,
            "prompt": prompt
        }

        st.session_state.history.insert(0, result)

        st.success("Запрос успешно создан!")

        st.header("3. Готовый запрос")

        st.caption(
            "Нажми на значок копирования в правом верхнем углу блока."
        )

        st.code(prompt, language="text")

        st.download_button(
            "Скачать запрос в TXT",
            data=prompt,
            file_name="ai_digital_studio_prompt.txt",
            mime="text/plain",
            use_container_width=True
        )

# ---------- ИСТОРИЯ ----------

st.divider()
st.header("История работы")

history = st.session_state.history

if history:

    st.write(f"Создано запросов: {len(history)}")

    for index, item in enumerate(history):

        with st.expander(
            f"{item['name']} — {item['type']} ({item['date']})"
        ):
            st.code(item["prompt"], language="text")

    history_json = json.dumps(
        history,
        ensure_ascii=False,
        indent=4
    )

    st.download_button(
        "Скачать историю в JSON",
        data=history_json,
        file_name="ai_digital_studio_history.json",
        mime="application/json",
        use_container_width=True
    )

else:
    st.info("Здесь будут отображаться созданные запросы.")

# ---------- ПОДВАЛ ----------

st.divider()

st.caption(
    "AI Digital Studio © 2026 | Universal Content Studio"
)
