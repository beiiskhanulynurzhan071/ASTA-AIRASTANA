import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import uuid

st.set_page_config(page_title="ASTA — Air Astana Smart Travel Assistant", page_icon="✈️", layout="centered")

# Шапка в фирменных цветах Air Astana
st.markdown("""
<div style="background-color:#0B2341; padding:18px; border-radius:10px; margin-bottom:20px;">
    <h2 style="color:white; margin:0;">✈️ ASTA — Air Astana Smart Travel Assistant</h2>
    <p style="color:#D4AF37; margin:4px 0 0 0; font-size:14px;">Your journey. Smarter. Easier. | Interactive MVP Prototype</p>
</div>
""", unsafe_allow_html=True)

# База данных бронирований (OTA Sync: Kaspi / Freedom)
flights = {
    "K9X4M2": {
        "passenger": "Aigerim S.",
        "phone": "+7 701 555 1234",
        "channel": "Kaspi Travel (OTA)",
        "route": "ALA → NQZ (KC 851)",
        "booked": "Air Astana (KC)",
        "actual": "FlyArystan (FS)",
        "paid": 48621,
        "lcc": 33203,
        "bag_tag": "0465198234",
        "status": "⚠️ Aircraft Swapped to FlyArystan"
    },
    "F7L2P9": {
        "passenger": "Arai Y.",
        "phone": "+7 707 888 9900",
        "channel": "Freedom Travel (OTA)",
        "route": "ALA → IST (KC 911)",
        "booked": "Air Astana (KC)",
        "actual": "Air Astana (KC)",
        "paid": 413000,
        "lcc": 413000,
        "bag_tag": "0465198991",
        "status": "⏳ Delayed (+4h 30m) / Medical Refund"
    }
}

# Выбор профиля пассажира
selected_pnr = st.selectbox(
    "Выберите синхронизированную бронь (Direct OTA-Sync):",
    options=list(flights.keys()),
    format_func=lambda x: f"{flights[x]['passenger']} — {flights[x]['channel']} (PNR: {x} | {flights[x]['route']})"
)
user = flights[selected_pnr]

st.info(f"**Маршрут:** {user['route']} | **Канал покупки:** {user['channel']} | **Статус:** {user['status']}")

# 5 вкладок экосистемы ASTA
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🤖 AI Assistant",
    "🧳 Baggage Tracker",
    "💳 Refund Tracker",
    "✈️ Flight Recovery",
    "📩 1-Click Complaint"
])

# --- ВКЛАДКА 1: AI ASSISTANT ---
with tab1:
    lang = st.radio("Язык общения:", ["Русский", "Қазақша", "English"], horizontal=True)
    question = st.selectbox("Выберите вопрос или сценарий:", [
        "Почему мой рейс выполняет FlyArystan и как вернуть разницу?",
        "Как отследить возврат денег за билет из Freedom/Kaspi?",
        "Мой чемодан повредили при перелёте, что делать?",
        "Рейс задерживается более чем на 4 часа — какие у меня права?"
    ])
    if st.button("Спросить ASTA AI", type="primary"):
        if "FlyArystan" in question:
            diff = user["paid"] - user["lcc"]
            st.success(f"**ASTA AI ({lang}):** Ваш рейс {user['route']} переведён на борт FlyArystan. Разница тарифа **{diff:,} ₸** (или 3,000 миль Nomad Club) доступна к мгновенному возврату во вкладке *Flight Recovery*.")
        elif "возврат" in question:
            st.success(f"**ASTA AI ({lang}):** Бронь из {user['channel']} привязана к Air Astana напрямую. Статус выплаты виден во вкладке *Refund Tracker* (срок до 7 рабочих дней).")
        elif "чемодан" in question:
            st.success(f"**ASTA AI ({lang}):** По бирке **#{user['bag_tag']}** можно сразу зафиксировать повреждение во вкладке *Baggage Tracker* без очереди на стойке.")
        else:
            st.success(f"**ASTA AI ({lang}):** Вам доступен автоматический QR-ваучер на питание (6,000 ₸) и бесплатное перебронирование во вкладке *Flight Recovery*.")

# --- ВКЛАДКА 2: SMART BAGGAGE TRACKER ---
with tab2:
    st.write(f"**Багажная бирка IATA:** `#{user['bag_tag']}`")
    if st.button("📷 Чикнуть / Сканировать штрих-код бирки"):
        np.random.seed(int(user["bag_tag"][-4:]))
        bars = np.random.choice([0, 1], size=68, p=[0.45, 0.55])
        bars[:3], bars[-3:] = [1, 0, 1], [1, 0, 1]
        fig, ax = plt.subplots(figsize=(6, 1.3))
        ax.imshow(bars.reshape(1, -1), cmap="binary", aspect="auto")
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title(f"AIR ASTANA SMART BAGGAGE TAG | {user['bag_tag']}", fontsize=9, fontweight="bold")
        st.pyplot(fig)

        if selected_pnr == "K9X4M2":
            st.write("✅ `08:15` ALA Check-in Counter 12 → Принят (18.5 кг)")
            st.write("✅ `08:45` ALA Sorting Belt → Погружен на рейс")
            st.write("✅ `11:10` NQZ Arrival Belt 2 → Выдан на ленту")
        else:
            st.write("✅ `14:10` IST Check-in Desk → Принят (22.4 кг)")
            st.write("✅ `15:05` IST Ramp Loading → Погружен на борт KC 912")
            st.error("⚠️ `22:35` ALA Arrival Scan → Зафиксировано повреждение корпуса")

    if st.button("🚨 Сообщить о повреждении багажа в 1 клик"):
        cid = f"BAG-{uuid.uuid4().hex[:5].upper()}"
        st.warning(f"Акт **{cid}** создан! Геозона аэропорта подтверждена, фото с камеры регистрации прикреплено. SLA выплаты: до 5 рабочих дней.")

# --- ВКЛАДКА 3: SMART REFUND TRACKER ---
with tab3:
    st.subheader("Единый статус возвратов (Direct OTA-Sync)")
    df_ref = pd.DataFrame([
        {"ID заявки": "RFND-8821", "PNR": "F7L2P9", "Канал": "Freedom Travel", "Сумма": "413,000 ₸", "Статус": "Approved", "Срок": "3 раб. дня"},
        {"ID заявки": "RFND-9045", "PNR": "K9X4M2", "Канал": "Kaspi Travel", "Сумма": "15,418 ₸", "Статус": "Completed", "Срок": "Зачислено"}
    ])
    st.dataframe(df_ref, use_container_width=True, hide_index=True)

# --- ВКЛАДКА 4: SMART FLIGHT RECOVERY ---
with tab4:
    if selected_pnr == "K9X4M2":
        diff = user["paid"] - user["lcc"]
        st.warning(f"Обнаружена операционная замена борта: **{user['booked']} → {user['actual']}**")
        choice = st.radio("Выберите вариант решения:", [
            f"Лететь этим рейсом + возврат разницы {diff:,} ₸ на карту",
            "Лететь этим рейсом + 3,000 бонусных миль Nomad Club",
            "Бесплатный перенос на следующий собственный рейс Air Astana"
        ])
    else:
        st.warning("Рейс задерживается на 4 часа 30 минут")
        choice = st.radio("Выберите доступную помощь:", [
            "Получить QR-ваучер на питание в аэропорту (6,000 ₸)",
            "Оформить полный вынужденный возврат (413,000 ₸)"
        ])
    if st.button("Подтвердить выбор", type="primary"):
        st.success(f"Готово! Ваше решение («{choice}») применено к брони **{selected_pnr}**, подтверждение отправлено на {user['phone']}.")

# --- ВКЛАДКА 5: ONE-CLICK COMPLAINT ---
with tab5:
    cat = st.selectbox("Категория обращения:", ["Задержка / отмена рейса", "Замена борта на FlyArystan", "Проблема с возвратом OTA", "Повреждение багажа"])
    msg = st.text_area("Комментарий (данные рейса и PNR подтянутся автоматически):")
    if st.button("Отправить обращение"):
        cid = f"ASTA-{uuid.uuid4().hex[:6].upper()}"
        st.success(f"Обращение **#{cid}** зарегистрировано! Передано в профильный отдел (SLA ответа: 48 часов).")