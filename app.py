from supabase import create_client
import re
import streamlit as st
from google import genai
import json
from datetime import datetime

# =====================================
# AI DIGITAL STUDIO v0.8.1
# UNIVERSAL CONTENT STUDIO
# =====================================

st.set_page_config(
    page_title="AI Digital Studio",
    page_icon="🚀",
    layout="centered"
)

# ---------- НАСТРОЙКИ ----------

st.title("🚀 AI Digital Studio")
st.caption("Universal Content Studio | Version 0.8.1")

st.write(
    "Создавайте профессиональный коммерческий "
    "контент для товаров, услуг и бизнеса."
)

st.divider()

# ---------- ПОДКЛЮЧЕНИЕ GEMINI ----------

def get_client():
    api_key = st.secrets["GEMINI_API_KEY"]
    return genai.Client(api_key=api_key)


def generate_ai_text(prompt):
    client = get_client()

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text


# ---------- ПОДКЛЮЧЕНИЕ SUPABASE ----------

def get_supabase_client():
    return create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )
    client = get_client()

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text


# ---------- СОСТОЯНИЕ ПРИЛОЖЕНИЯ ----------

if "history" not in st.session_state:
    st.session_state.history = []

if "last_result" not in st.session_state:
    st.session_state.last_result = None
    # ---------- СОСТОЯНИЕ АВТОРИЗАЦИИ ----------

if "supabase_access_token" not in st.session_state:
    st.session_state.supabase_access_token = None

if "supabase_refresh_token" not in st.session_state:
    st.session_state.supabase_refresh_token = None

if "user_id" not in st.session_state:
    st.session_state.user_id = None


# ---------- ВОССТАНОВЛЕНИЕ СЕССИИ ----------

db = get_supabase_client()

if (
    st.session_state.supabase_access_token
    and st.session_state.supabase_refresh_token
):

    try:
        restored = db.auth.set_session(
            st.session_state.supabase_access_token,
            st.session_state.supabase_refresh_token
        )

        if restored.session:
            st.session_state.supabase_access_token = (
                restored.session.access_token
            )

            st.session_state.supabase_refresh_token = (
                restored.session.refresh_token
            )

            if restored.user:
                st.session_state.user_id = restored.user.id

    except Exception:
        st.session_state.supabase_access_token = None
        st.session_state.supabase_refresh_token = None
        st.session_state.user_id = None
        # ---------- АВТОРИЗАЦИЯ ----------

if not st.session_state.supabase_access_token:



    st.subheader("Вход в аккаунт")

    login_tab, register_tab = st.tabs(
        ["Войти", "Регистрация"]
    )

    # ---------- ВХОД ----------

    with login_tab:

        with st.form("login_form"):

            email = st.text_input("Электронная почта")

            password = st.text_input(
                "Пароль",
                type="password"
            )

            login_submitted = st.form_submit_button(
                "Войти",
                use_container_width=True
            )

        if login_submitted:

            try:
                response = db.auth.sign_in_with_password({
                    "email": email,
                    "password": password
                })

                session = response.session

                if session:

                    st.session_state.supabase_access_token = (
                        session.access_token
                    )

                    st.session_state.supabase_refresh_token = (
                        session.refresh_token
                    )

                    st.session_state.user_id = response.user.id

                    st.success("Вход выполнен!")

                    st.rerun()

            except Exception as e:

                st.error("Не удалось войти.")

                st.caption(str(e))

    # ---------- РЕГИСТРАЦИЯ ----------

    with register_tab:

        with st.form("register_form"):

            new_email = st.text_input(
                "Электронная почта",
                key="register_email"
            )

            new_password = st.text_input(
                "Пароль",
                type="password",
                key="register_password"
            )

            confirm_password = st.text_input(
                "Повторите пароль",
                type="password"
            )

            register_submitted = st.form_submit_button(
                "Создать аккаунт",
                use_container_width=True
            )

        if register_submitted:

            if not new_email.strip():
                st.error("Укажи электронную почту.")

            elif len(new_password) < 6:
                st.error("Пароль должен содержать минимум 6 символов.")

            elif new_password != confirm_password:
                st.error("Пароли не совпадают.")

            else:

                try:
                    response = db.auth.sign_up({
                        "email": new_email,
                        "password": new_password
                    })

                    if response.session:

                        st.session_state.supabase_access_token = (
                            response.session.access_token
                        )

                        st.session_state.supabase_refresh_token = (
                            response.session.refresh_token
                        )

                        st.session_state.user_id = response.user.id

                        st.success("Аккаунт создан!")

                        st.rerun()

                    else:

                        st.success(
                            "Регистрация началась! "
                            "Проверь почту и подтверди адрес, "
                            "затем войди в аккаунт."
                        )

                except Exception as e:

                    st.error("Не удалось создать аккаунт.")

                    st.caption(str(e))

    st.stop()


# ---------- ВЫХОД ИЗ АККАУНТА ----------

with st.sidebar:

    st.write("👤 Личный кабинет")

    if st.button("Выйти из аккаунта"):

        try:
            db.auth.sign_out()
        finally:
            st.session_state.supabase_access_token = None
            st.session_state.supabase_refresh_token = None
            st.session_state.user_id = None

            st.session_state.history = []
            st.session_state.last_result = None

            st.session_state.cloud_history_loaded = False
            
            st.rerun()
# ---------- ЗАГРУЗКА ОБЛАЧНОЙ ИСТОРИИ ----------

if not st.session_state.get("cloud_history_loaded", False):

    try:

        response = (
            db.table("generations")
            .select("payload")
            .eq("owner_id", st.session_state.user_id)
            .order("created_at", desc=True)
            .execute()
        )

        st.session_state.history = [
            item["payload"]
            for item in response.data
        ]

        st.session_state.cloud_history_loaded = True

    except Exception as e:

        st.error("Не удалось загрузить облачную историю.")

        st.caption(str(e))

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


    # ---------- ГЕНЕРАЦИЯ ----------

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

ИНФОРМАЦИЯ О ТОВАРЕ ИЛИ УСЛУГЕ:
Название: {name}
Производитель: {brand or "Не указано"}
Целевая аудитория: {audience or "Не указана"}
Факты и характеристики: {facts}
Цена: {price or "Не указана"}
Недостатки: {defects or "Не указаны"}
Площадка: {platform}
Стиль: {tone}

СОЗДАЙ ТРИ РАЗНЫХ ВАРИАНТА:

ВАРИАНТ 1 — НЕЙТРАЛЬНЫЙ
Грамотный, информативный и естественный текст.

ВАРИАНТ 2 — ПРОДАЮЩИЙ
Более привлекательная подача, убедительный заголовок,
акцент на реальных преимуществах товара или услуги.

ВАРИАНТ 3 — КРАТКИЙ
Короткий текст без лишних подробностей,
подходящий для быстрого размещения.

СТРОГИЕ ПРАВИЛА:
1. Не выдумывай характеристики и преимущества.
2. Не утверждай, что функции исправны, если это не подтверждено.
3. Не скрывай указанные недостатки.
4. Не придумывай комплектацию и историю ремонта.
5. Не добавляй неподтверждённые гарантии.
6. Если информации недостаточно, честно укажи это.
7. Не повторяй одни и те же фразы во всех трёх вариантах.
8. Каждый вариант должен быть готов к использованию.

ОФОРМЛЕНИЕ:
Используй именно три заголовка:
ВАРИАНТ 1 — НЕЙТРАЛЬНЫЙ
ВАРИАНТ 2 — ПРОДАЮЩИЙ
ВАРИАНТ 3 — КРАТКИЙ

Выведи только три готовых текста.
"""

            try:

                with st.spinner("Gemini создаёт твой контент..."):

                    generated_text = generate_ai_text(prompt)

                if not generated_text:

                    st.error(
                        "Gemini не вернул текст. Попробуй ещё раз."
                    )

                else:

                    result = {
                        "date": datetime.now().strftime(
                            "%d.%m.%Y %H:%M"
                        ),
                        "type": content_type,
                        "name": name,
                        "platform": platform,
                        "tone": tone,
                        "prompt": prompt,
                        "generated_text": generated_text,
                        "facts": facts,
                        "price": price,
                        "assessments": {},
                        "improvements": {},
                        "improvement_assessments": {}
                    }

                                        st.session_state.history.insert(0, result)

                    # ---------- СОХРАНЕНИЕ В SUPABASE ----------

                    try:

                        db.table("generations").insert({
                            "owner_id": st.session_state.user_id,
                            "payload": result
                        }).execute()

                    except Exception as e:

                        st.warning(
                            "Контент создан, но не удалось сохранить его в облаке."
                        )

                        st.caption(str(e))

                    st.session_state.last_result = result

                    st.success(
                        "Gemini успешно создал контент!"
                    )
                    )

            except Exception as e:

                st.error("Не удалось подключиться к Gemini.")

                st.caption(
                    "Проверь API-ключ, доступность модели "
                    "и настройки приложения."
                )

                st.code(str(e))


    # =====================================
    # ПОКАЗ РЕЗУЛЬТАТОВ
    # =====================================

    if st.session_state.last_result:

        result = st.session_state.last_result

        generated_text = result["generated_text"]

        st.divider()

        st.header("3. Готовый контент от Gemini")


        # ---------- РАЗДЕЛЕНИЕ ВАРИАНТОВ ----------

        pattern = (
            r"(?im)^\s*ВАРИАНТ\s*([123])\s*[—–-]\s*"
            r"(НЕЙТРАЛЬНЫЙ|ПРОДАЮЩИЙ|КРАТКИЙ)\s*$"
        )

        matches = list(
            re.finditer(pattern, generated_text)
        )

        variants = []

        for i, match in enumerate(matches):

            start = match.end()

            if i + 1 < len(matches):
                end = matches[i + 1].start()
            else:
                end = len(generated_text)

            variant_text = generated_text[start:end].strip()

            if variant_text:

                title = (
                    f"Вариант {match.group(1)} — "
                    f"{match.group(2).capitalize()}"
                )

                variants.append(
                    (title, variant_text)
                )


        # ---------- РЕЗЕРВНЫЙ ВАРИАНТ ----------

        if not variants:

            variants = [
                (
                    "Готовый контент от Gemini",
                    generated_text
                )
            ]


        # ---------- ОТОБРАЖЕНИЕ ВАРИАНТОВ ----------

        for number, (title, variant_text) in enumerate(
            variants,
            start=1
        ):

            with st.container(border=True):

                st.subheader(title)

                st.code(
                    variant_text,
                    language="text"
                )

                st.download_button(
                    label=f"📥 Скачать вариант {number}",
                    data=variant_text,
                    file_name=(
                        f"ai_digital_studio_variant_{number}.txt"
                    ),
                    mime="text/plain",
                    use_container_width=True,
                    key=f"download_variant_{number}"
                )


                # =====================================
                # ОЦЕНКА КАЧЕСТВА
                # =====================================

                result.setdefault("assessments", {})

                if st.button(
                    "🔍 Оценить качество",
                    key=f"evaluate_variant_{number}",
                    use_container_width=True
                ):

                    evaluation_prompt = f"""
Ты профессиональный редактор коммерческого контента.

Твоя задача — объективно оценить готовый текст.

ИСХОДНОЕ ЗАДАНИЕ:
{result["prompt"]}

ТЕКСТ ДЛЯ ПРОВЕРКИ:
{variant_text}

ОЦЕНИ ТЕКСТ ПО ПЯТИ КРИТЕРИЯМ:

1. Достоверность — от 1 до 10.
2. Полнота — от 1 до 10.
3. Привлекательность — от 1 до 10.
4. Читаемость — от 1 до 10.
5. Готовность к публикации — от 1 до 10.

ВАЖНЫЕ ПРАВИЛА:
- Проверяй соответствие исходным данным.
- Отмечай неподтверждённые утверждения.
- Не считай отсутствие неизвестных характеристик ошибкой.
- Не предлагай добавлять выдуманные преимущества.
- Учитывай указанную площадку и тип контента.
- Будь объективным, не завышай оценки.

ФОРМАТ ОТВЕТА:

ОБЩАЯ ОЦЕНКА: X/10

ДОСТОВЕРНОСТЬ: X/10
ПОЛНОТА: X/10
ПРИВЛЕКАТЕЛЬНОСТЬ: X/10
ЧИТАЕМОСТЬ: X/10
ГОТОВНОСТЬ К ПУБЛИКАЦИИ: X/10

СИЛЬНЫЕ СТОРОНЫ:
Перечисли достоинства текста.

НЕДОСТАТКИ:
Укажи конкретные проблемы, если они есть.

РЕКОМЕНДАЦИИ:
Предложи, что можно улучшить.

ИТОГ:
Можно ли публиковать текст без изменений?
"""

                    try:

                        with st.spinner(
                            "Gemini проверяет текст..."
                        ):

                            evaluation_text = generate_ai_text(
                                evaluation_prompt
                            )

                        if evaluation_text:

                            result["assessments"][number] = (
                                evaluation_text
                            )

                            st.success("Оценка готова!")

                        else:

                            st.warning(
                                "Gemini не вернул оценку."
                            )

                    except Exception as e:

                        st.error(
                            "Не удалось оценить текст."
                        )

                        st.caption(str(e))


                # =====================================
                # ПОКАЗ ОЦЕНКИ
                # =====================================

                if number in result["assessments"]:

                    with st.expander(
                        "📊 Результаты оценки качества",
                        expanded=True
                    ):

                        st.markdown(
                            result["assessments"][number]
                        )


                # =====================================
                # УЛУЧШЕНИЕ ТЕКСТА
                # =====================================

                result.setdefault("improvements", {})

                if number in result["assessments"]:

                    if st.button(
                        "✨ Улучшить текст",
                        key=f"improve_variant_{number}",
                        use_container_width=True
                    ):

                        improvement_prompt = f"""
Ты профессиональный редактор коммерческого контента.

Твоя задача — улучшить готовый текст на основе оценки.

ИСХОДНОЕ ЗАДАНИЕ:
{result["prompt"]}

ПЕРВОНАЧАЛЬНЫЙ ТЕКСТ:
{variant_text}

ОЦЕНКА И РЕКОМЕНДАЦИИ:
{result["assessments"][number]}

ПРАВИЛА:
1. Исправь выявленные недостатки.
2. Учти рекомендации редактора.
3. Сохрани все подтверждённые факты.
4. Не выдумывай характеристики.
5. Не скрывай недостатки товара.
6. Не добавляй неподтверждённые обещания.
7. Сохрани назначение и стиль исходного варианта.
8. Сделай текст максимально качественным и готовым к публикации.
9. Не добавляй рекламные утверждения, которые невозможно подтвердить исходными данными.
10. Не используй слова «выгодный», «идеальный», «надёжный», «безупречный», если это не подтверждено фактами.
11. Не утверждай, что недостатки учтены в цене.
12. Не изменяй технические характеристики и описание повреждений.
13. Не удаляй важные сведения из исходного текста.
14. Если описание повреждения неоднозначно, сохрани исходную формулировку, не интерпретируя её самостоятельно.

Выведи только улучшенный текст без пояснений.
"""

                        try:

                            with st.spinner(
                                "Gemini улучшает текст..."
                            ):

                                improved_text = generate_ai_text(
                                    improvement_prompt
                                )

                            if improved_text:

                                result["improvements"][number] = (
                                    improved_text
                                )

                                st.success(
                                    "Текст успешно улучшен!"
                                )

                            else:

                                st.warning(
                                    "Gemini не вернул улучшенный текст."
                                )

                        except Exception as e:

                            st.error(
                                "Не удалось улучшить текст."
                            )

                            st.caption(str(e))


                # =====================================
                # ПОКАЗ УЛУЧШЕННОЙ ВЕРСИИ
                # =====================================

                if number in result["improvements"]:

                    st.divider()

                    st.subheader(
                        "✨ Улучшенная версия"
                    )

                    improved_text = result["improvements"][number]

                    st.code(
                        improved_text,
                        language="text"
                    )

                    st.download_button(
                        "📥 Скачать улучшенный текст",
                        data=improved_text,
                        file_name=(
                            f"improved_variant_{number}.txt"
                        ),
                        mime="text/plain",
                        use_container_width=True,
                        key=f"download_improved_{number}"
                    )


                    # =====================================
                    # ПОВТОРНАЯ ОЦЕНКА
                    # =====================================

                    result.setdefault(
                        "improvement_assessments",
                        {}
                    )

                    if st.button(
                        "🔄 Повторно оценить качество",
                        key=f"reassess_variant_{number}",
                        use_container_width=True
                    ):

                        reassessment_prompt = f"""
Ты профессиональный редактор коммерческих текстов.

Оцени улучшенный текст по пяти критериям:
1. Достоверность — соответствие исходным фактам.
2. Полнота — сохранение важной информации.
3. Привлекательность — интерес для потенциального покупателя.
4. Читаемость — понятность и структура.
5. Готовность к публикации.

Исходный запрос:
{result["prompt"]}

Улучшенный текст:
{improved_text}

Для каждого критерия поставь оценку от 1 до 10.
Объясни оценки, укажи оставшиеся недостатки.
В конце укажи общую оценку от 1 до 10.

Не придумывай факты и не требуй рекламных обещаний.
"""

                        try:

                            with st.spinner(
                                "Повторно оцениваем текст..."
                            ):

                                reassessment_text = (
                                    generate_ai_text(
                                        reassessment_prompt
                                    )
                                )

                            if reassessment_text:

                                result[
                                    "improvement_assessments"
                                ][number] = reassessment_text

                                st.success(
                                    "Повторная оценка завершена!"
                                )

                            else:

                                st.warning(
                                    "Gemini не вернул результат оценки."
                                )

                        except Exception as e:

                            st.error(
                                f"Ошибка повторной оценки: {e}"
                            )


                    # ---------- ПОКАЗ ПОВТОРНОЙ ОЦЕНКИ ----------

                    if number in result["improvement_assessments"]:

                        with st.expander(
                            "📊 Повторная оценка улучшенного текста",
                            expanded=True
                        ):

                            st.markdown(
                                result[
                                    "improvement_assessments"
                                ][number]
                            )


        # ---------- ИСХОДНЫЙ ЗАПРОС ----------

        with st.expander("Посмотреть исходный запрос"):

            st.code(
                result["prompt"],
                language="text"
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

                st.write(
                    "**Площадка:**",
                    item["platform"]
                )

                st.write(
                    "**Стиль:**",
                    item["tone"]
                )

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


        # ---------- ЭКСПОРТ ИСТОРИИ ----------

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


        # ---------- ОЧИСТКА ИСТОРИИ ----------

        if st.button(
    "🗑 Очистить историю",
    use_container_width=True
):

    try:

        db.table("generations").delete().eq(
            "owner_id",
            st.session_state.user_id
        ).execute()

        st.session_state.history = []

        st.session_state.last_result = None

        st.success("Облачная история очищена.")

        st.rerun()

    except Exception as e:

        st.error("Не удалось очистить историю.")

        st.caption(str(e))


# =====================================
# ПОДВАЛ
# =====================================

st.divider()

st.caption(
    "AI Digital Studio © 2026 | Version 0.8.1"
)
