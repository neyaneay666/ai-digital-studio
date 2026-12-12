
import streamlit as st

st.set_page_config(
    page_title="AI Digital Studio",
    page_icon="🚀",
    layout="centered"
)

st.title("🚀 AI Digital Studio")
st.subheader("Помощник по созданию объявлений")

st.write(
    "Создай привлекательное и честное объявление "
    "для продажи своего товара."
)

st.divider()

st.header("Информация о товаре")

product = st.text_input("Название товара")
manufacturer = st.text_input("Производитель")

condition = st.selectbox(
    "Состояние товара",
    ["Новое", "Отличное", "Хорошее", "Удовлетворительное"]
)

specifications = st.text_area("Характеристики")

defects = st.text_area(
    "Недостатки (если нет, оставь пустым)"
)

price = st.text_input("Цена, например 25000 или 25к")

if st.button("Создать объявление", type="primary"):

    if not product.strip() or not manufacturer.strip():
        st.warning("Заполни название и производителя.")

    elif not specifications.strip():
        st.warning("Добавь характеристики товара.")

    elif not price.strip():
        st.warning("Укажи цену.")

    else:
        prompt = f"""
Ты профессиональный помощник по созданию объявлений.

Создай привлекательное и честное объявление для Авито.

Название: {product}
Производитель: {manufacturer}
Состояние: {condition}
Характеристики: {specifications}
Недостатки: {defects if defects.strip() else "Не указаны"}
Цена: {price}

Правила:
1. Не выдумывай характеристики.
2. Не скрывай недостатки.
3. Пиши грамотно и убедительно.
4. Создай заголовок и описание.
5. Если данных недостаточно, укажи, что нужно уточнить.
"""

        st.success("Запрос успешно создан!")
        st.text_area(
            "Готовый запрос для ChatGPT",
            value=prompt,
            height=300
        )

        st.caption(
            "Скопируй запрос и отправь его в ChatGPT "
            "для получения готового объявления."
        )
