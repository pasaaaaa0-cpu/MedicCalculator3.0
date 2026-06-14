import streamlit as st

# Настройка страницы (заголовок вкладки, иконка и адаптивный макет)
st.set_page_config(
    page_title="Парентеральное питание",
    page_icon="🩺",
    layout="centered"
)

# Стилизация интерфейса (медицинские акценты)
st.markdown("""
    <style>
    .main-title { font-size: 26px; font-weight: bold; color: #1565C0; text-align: center; margin-bottom: 20px; }
    .calc-box { background-color: #F8F9FA; padding: 20px; border-radius: 10px; border-left: 5px solid #2196F3; margin-bottom: 20px; }
    .result-box { background-color: #EBF3FC; padding: 15px; border-radius: 8px; border: 1px solid #D2E4F9; margin-top: 15px; }
    .result-text { font-family: 'Courier New', monospace; font-weight: bold; color: #1A365D; white-space: pre-line; }
    </style>
""", unsafe_allow_html=True)


# =====================================================================
# КАЛЬКУЛЯТОР 1: РАСЧЕТ ОБЪЕМА РАСТВОРА
# =====================================================================
def render_calculator_1():
    st.markdown("<div class='main-title'>Калькулятор парентерального питания</div>", unsafe_allow_html=True)
    st.write("### Расчет объема раствора (V)")
    
    # Поля ввода данных
    weight = st.number_input("Масса тела (МТ), кг:", min_value=0.0, value=0.0, step=0.1, format="%.1f")
    protein_need = st.number_input("Потребность в белке (Пср), г/кг/сут:", min_value=0.0, value=0.0, step=0.1, format="%.1f")
    nitrogen = st.number_input("Общий азот в 100 мл (А), г:", min_value=0.0, value=0.0, step=0.1, format="%.1f")
    
    if st.button("РАССЧИТАТЬ ОБЪЕМ", type="primary"):
        if weight <= 0 or protein_need <= 0 or nitrogen <= 0:
            st.error("Все значения должны быть больше нуля!")
        else:
            # Расчет по формуле
            total_protein = weight * protein_need
            total_nitrogen = total_protein / 6.25
            volume = (total_nitrogen / nitrogen) * 100
            
            res_text = f"ОБЪЕМ РАСТВОРА (V): {volume:.1f} мл/сут"
            
            # Вывод результата
            st.markdown(f"<div class='result-box'><div class='result-text'>{res_text}</div></div>", unsafe_allow_html=True)
            
            # Подготовка файла для скачивания
            file_data = (
                f"=== РАСЧЕТ ОБЪЕМА РАСТВОРА ===\n"
                f"Масса тела: {weight} кг\n"
                f"Потребность в белке: {protein_need} г/кг/сут\n"
                f"Общий азот в 100 мл: {nitrogen} г\n"
                f"-------------------------------\n"
                f"РЕЗУЛЬТАТ: {res_text}\n"
            )
            
            st.download_button(
                label="💾 СКАЧАТЬ РЕЗУЛЬТАТЫ (TXT)",
                data=file_data,
                file_name="Результат_Объем_V.txt",
                mime="text/plain"
            )


# =====================================================================
# КАЛЬКУЛЯТОР 2: РАСЧЕТ СКОРОСТИ ИНФУЗИИ РАСТВОРОВ
# =====================================================================
def render_calculator_2():
    st.markdown("<div class='main-title'>Расчет скорости инфузии растворов</div>", unsafe_allow_html=True)
    
    st.info("Задайте входные характеристики растворов и индивидуальные скорости инфузии.")
    
    # Масса тела общая для всех расчетов на этой странице
    weight = st.number_input("Масса тела пациента, кг:", min_value=0.0, value=0.0, step=0.1, format="%.1f")
    
    st.write("---")
    
    # Сетка ввода (3 колонки: Компонент, Характеристика, Скорость)
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**1. Аминокислоты**")
        aa_conc = st.number_input("Концентрация (г/л):", min_value=0.0, value=0.0, step=1.0, key="aa_c")
        rate_aa = st.number_input("Скорость (г/кг/ч):", min_value=0.0, value=0.1, step=0.01, key="aa_r", format="%.2f")
        
    with col2:
        st.markdown("**2. Глюкоза**")
        glc_pct = st.number_input("Концентрация (%):", min_value=0.0, value=0.0, step=1.0, key="glc_c")
        rate_glc = st.number_input("Скорость (мг/кг/мин):", min_value=0.0, value=5.0, step=0.1, key="glc_r", format="%.1f")
        
    with col3:
        st.markdown("**3. Жировая эмульсия**")
        fat_pct = st.number_input("Концентрация (%):", min_value=0.0, value=0.0, step=1.0, key="fat_c")
        rate_fat = st.number_input("Скорость (г/кг/ч):", min_value=0.0, value=0.1, step=0.01, key="fat_r", format="%.2f")

    st.write("---")

    if st.button("РАССЧИТАТЬ СКОРОСТЬ ИНФУЗИИ", type="primary"):
        if weight <= 0 or aa_conc <= 0 or glc_pct <= 0 or fat_pct <= 0:
            st.error("Все характеристики и масса тела должны быть больше нуля!")
        elif rate_aa < 0 or rate_glc < 0 or rate_fat < 0:
            st.error("Скорость инфузии не может быть отрицательной!")
        else:
            DROP_FACTOR = 20
            
            # 1. Аминокислоты
            aa_g_hr = rate_aa * weight
            aa_ml_hr = (aa_g_hr / aa_conc) * 1000
            aa_ml_min = aa_ml_hr / 60
            aa_drops = round(aa_ml_min * DROP_FACTOR)

            # 2. Глюкоза
            glc_mg_min = rate_glc * weight
            glc_g_hr = (glc_mg_min / 1000) * 60
            glc_ml_hr = (glc_g_hr / glc_pct) * 100
            glc_ml_min = glc_ml_hr / 60
            glc_drops = round(glc_ml_min * DROP_FACTOR)

            # 3. Жировая эмульсия
            fat_g_hr = rate_fat * weight
            fat_ml_hr = (fat_g_hr / fat_pct) * 100
            fat_ml_min = fat_ml_hr / 60
            fat_drops = round(fat_ml_min * DROP_FACTOR)
            
            # Формируем блоки вывода результатов
            st.markdown("### Результаты расчетов:")
            
            res_aa_text = f"Доза: {aa_g_hr:.2f} г/час\nОбъем: {aa_ml_hr:.1f} мл/час ({aa_ml_min:.1f} мл/мин)\nСкорость: {aa_drops} кап/мин"
            res_glc_text = f"Доза: {glc_g_hr:.1f} г/час ({glc_mg_min:.0f} мг/мин)\nОбъем: {glc_ml_hr:.1f} мл/час ({glc_ml_min:.1f} мл/мин)\nСкорость: {glc_drops} кап/мин"
            res_fat_text = f"Доза: {fat_g_hr:.2f} г/час\nОбъем: {fat_ml_hr:.1f} мл/час ({fat_ml_min:.1f} мл/мин)\nСкорость: {fat_drops} кап/мин"
            
            st.markdown(f"**1. Раствор аминокислот** <div class='result-box'><div class='result-text'>{res_aa_text}</div></div>", unsafe_allow_html=True)
            st.markdown(f"**2. Раствор глюкозы** <div class='result-box'><div class='result-text'>{res_glc_text}</div></div>", unsafe_allow_html=True)
            st.markdown(f"**3. Жировая эмульсия** <div class='result-box'><div class='result-text'>{res_fat_text}</div></div>", unsafe_allow_html=True)
            
            # Сборка файла для скачивания
            file_data = (
                f"=== РАСЧЕТ СКОРОСТИ ИНФУЗИИ ===\n"
                f"Масса тела пациента: {weight} кг\n\n"
                f"1. АМИНОКИСЛОТЫ (Характеристика: {aa_conc} г/л, Заданная скорость: {rate_aa} г/кг/ч):\n{res_aa_text}\n\n"
                f"2. ГЛЮКОЗА (Характеристика: {glc_pct} %, Заданная скорость: {rate_glc} мг/кг/мин):\n{res_glc_text}\n\n"
                f"3. ЖИРОВАЯ ЭМУЛЬСИЯ (Характеристика: {fat_pct} %, Заданная скорость: {rate_fat} г/кг/ч):\n{res_fat_text}\n"
            )
            
            st.write("")
            st.download_button(
                label="💾 СКАЧАТЬ ВСЕ РЕЗУЛЬТАТЫ (TXT)",
                data=file_data,
                file_name="Результаты_Скорость_Инфузии.txt",
                mime="text/plain"
            )


# =====================================================================
# НАВИГАЦИЯ (БОКОВОЕ МЕНЮ ВЫБОРА)
# =====================================================================
st.sidebar.markdown("## Меню выбора")
choice = st.sidebar.radio(
    "Выберите калькулятор:",
    ["Расчет объема раствора (V)", "Расчет скорости инфузии растворов"]
)

# Переключение между калькуляторами в зависимости от выбора пользователя
if choice == "Расчет объема раствора (V)":
    render_calculator_1()
else:
    render_calculator_2()
