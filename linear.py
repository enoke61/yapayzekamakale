import streamlit as st
import pandas as pd
import numpy as np
import random
import requests
import matplotlib.pyplot as plt
import seaborn as sns
# --- DEĞİŞİKLİK 1: Random Forest yerine Linear Regression kütüphanesi eklendi ---
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
import os
from datetime import datetime, timedelta
import folium
from streamlit_folium import st_folium

# --- SAYFA AYARLARI ---
st.set_page_config(page_title="LogiAI | Linear Model", layout="wide", page_icon="📉")

st.title("🚛 LogiAI: Linear Regression Modu (Karşılaştırma)")
st.markdown("---")
st.warning(
    "⚠️ Şu an **Linear Regression** modeli çalışıyor. Sonuçlar Random Forest'a göre daha düşük çıkabilir. Bu mod, makaledeki karşılaştırma tablosu içindir.")

# --- SESSION STATE (HAFIZA) AYARLARI ---
if 'analiz_yapildi' not in st.session_state:
    st.session_state['analiz_yapildi'] = False

# --- 1. SABİT BİLGİLER ---
ROTA_BILGILERI = {
    "Ordu-Giresun": [51, 40], "Ordu-Trabzon": [162, 130], "Ordu-Rize": [227, 180],
    "Ordu-Gumushane": [193, 165], "Ordu-Erzurum": [341, 290],
    "Giresun-Trabzon": [118, 90], "Giresun-Rize": [180, 140],
    "Giresun-Gumushane": [150, 125], "Giresun-Erzurum": [300, 255],
    "Trabzon-Rize": [70, 55], "Trabzon-Gumushane": [81, 65],
    "Trabzon-Erzurum": [238, 200], "Rize-Gumushane": [172, 140],
    "Rize-Erzurum": [217, 180], "Gumushane-Erzurum": [161, 135]
}

# --- 2. VERİ HAZIRLIK ---
dosya_adi = "trafik_verisi.xlsxtrafik_verisi"


@st.cache_data(ttl=0)
def veri_hazirla():
    kayitlar = []
    for gun in range(1, 16):
        for saat in range(24):
            for rota, sureler in ROTA_BILGILERI.items():
                bas, bit = rota.split("-")
                normal, minimum = sureler[0], sureler[1]

                for k_bas, k_bit in [(bas, bit), (bit, bas)]:
                    carpan_saat = 1.0
                    if 7 <= saat <= 9:
                        carpan_saat = random.uniform(1.15, 1.40)
                    elif 17 <= saat <= 19:
                        carpan_saat = random.uniform(1.25, 1.55)
                    elif 0 <= saat <= 5:
                        carpan_saat = random.uniform(0.90, 1.05)
                    else:
                        carpan_saat = random.uniform(0.95, 1.20)

                    hava_kodu = random.choices([0, 1, 2], weights=[70, 25, 5])[0]
                    carpan_hava = 1.0
                    if hava_kodu == 1: carpan_hava = random.uniform(1.10, 1.35)
                    if hava_kodu == 2: carpan_hava = random.uniform(1.35, 1.90)

                    gerceklesen = int(minimum * carpan_saat * carpan_hava)

                    kayitlar.append({
                        "Saat": saat,
                        "Hava_Kodu": hava_kodu,
                        "Nereden": k_bas,
                        "Nereye": k_bit,
                        "Dakika": gerceklesen
                    })

    df_yeni = pd.DataFrame(kayitlar)
    df_yeni.to_excel(dosya_adi, index=False)
    return df_yeni


if not os.path.exists(dosya_adi):
    df = veri_hazirla()
else:
    df = pd.read_excel(dosya_adi)


# --- 3. AI MOTORU (LINEAR REGRESSION) ---
@st.cache_resource(ttl=0)
def model_egit(veri_df):
    le = LabelEncoder()
    tum_sehirler = pd.concat([veri_df["Nereden"], veri_df["Nereye"]]).unique()
    le.fit(tum_sehirler)

    veri_df["Bas_Kod"] = le.transform(veri_df["Nereden"])
    veri_df["Bit_Kod"] = le.transform(veri_df["Nereye"])

    X = veri_df[["Bas_Kod", "Bit_Kod", "Saat", "Hava_Kodu"]]
    y = veri_df["Dakika"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)

    # --- DEĞİŞİKLİK 2: Modeli LinearRegression Olarak Değiştirdik ---
    model = LinearRegression()
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)

    mae = mean_absolute_error(y_test, y_pred)
    mse = mean_squared_error(y_test, y_pred)
    rmse = np.sqrt(mse)
    r2 = r2_score(y_test, y_pred)

    analiz_paketi = {
        "y_test": y_test,
        "y_pred": y_pred,
        "mae": mae,
        "mse": mse,
        "rmse": rmse,
        "r2": r2,
        "feature_names": ["Başlangıç", "Varış", "Saat", "Hava"],
        # Linear Regression'da feature_importances_ yoktur, coef_ (katsayılar) vardır.
        "feature_importances": model.coef_
    }

    return model, le, tum_sehirler, analiz_paketi


model, le, sehir_listesi, analiz = model_egit(df)

# --- SIDEBAR KONTROL ---
with st.sidebar:
    st.header("⚙️ Simülasyon Ayarları")
    st.info("Algoritma: Linear Regression")
    if st.button("🔄 Verileri ve Modeli Yenile", type="primary"):
        if os.path.exists(dosya_adi):
            os.remove(dosya_adi)
        st.cache_data.clear()
        st.cache_resource.clear()
        st.session_state['analiz_yapildi'] = False
        st.rerun()
    st.caption("Veriler yeniden üretilir ve Linear Regression tekrar eğitilir.")

# --- 4. API SERVİSLERİ VE KOORDİNATLAR ---
koordinatlar = {
    "Ordu": (40.9839, 37.8764), "Giresun": (40.9128, 38.3895),
    "Trabzon": (41.0028, 39.7167), "Rize": (41.0201, 40.5234),
    "Gumushane": (40.4600, 39.4718), "Erzurum": (39.9000, 41.2700)
}


def get_live_weather_code(sehir):
    if sehir not in koordinatlar: return 0, "Veri Yok", 0
    lat, lon = koordinatlar[sehir]
    try:
        url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
        r = requests.get(url, timeout=1).json()
        wcode = r['current_weather']['weathercode']
        temp = r['current_weather']['temperature']

        hava_kodu = 0;
        durum_txt = "Açık ☀️"
        if 51 <= wcode <= 67 or 80 <= wcode <= 82:
            hava_kodu = 1;
            durum_txt = "Yağmurlu 🌧️"
        elif 71 <= wcode <= 77:
            hava_kodu = 2;
            durum_txt = "Karlı ❄️"
        elif wcode > 3:
            durum_txt = "Bulutlu ☁️"

        return hava_kodu, durum_txt, temp
    except:
        return 0, "Bilinmiyor", 0


# --- 5. SEKME YAPISI ---
tab1, tab2 = st.tabs(["🚀 Operasyon", "📈 AI Analiz Raporu"])

# SEKME 1
with tab1:
    col_param, col_dashboard = st.columns([1, 2])
    with col_param:
        st.subheader("Planlama")
        nereden = st.selectbox("Çıkış", sehir_listesi, index=0)
        nereye = st.selectbox("Varış", sehir_listesi, index=1)
        simdi = datetime.now()
        anlik_saat_kullan = st.checkbox("Anlık Saat", value=True)
        if anlik_saat_kullan:
            secilen_saat = simdi.hour
            st.info(f"🕒 {simdi.strftime('%H:%M')}")
        else:
            secilen_saat = st.slider("Saat", 0, 23, 12)

        if st.button("Analiz Et", type="primary"):
            st.session_state['analiz_yapildi'] = True

    if st.session_state['analiz_yapildi']:
        with col_dashboard:
            # Tahmin
            with st.spinner('Hesaplanıyor...'):
                canli_hava_kodu, hava_metni, sicaklik = get_live_weather_code(nereye)
                bas_k = le.transform([nereden])[0]
                bit_k = le.transform([nereye])[0]
                tahmin_dk = model.predict([[bas_k, bit_k, secilen_saat, canli_hava_kodu]])[0]

            # Normal Süre
            normal_sure = 0
            key1 = f"{nereden}-{nereye}";
            key2 = f"{nereye}-{nereden}"
            if key1 in ROTA_BILGILERI:
                normal_sure = ROTA_BILGILERI[key1][0]
            elif key2 in ROTA_BILGILERI:
                normal_sure = ROTA_BILGILERI[key2][0]

            # Gösterim
            c1, c2, c3 = st.columns(3)
            c1.metric("Normal Süre", f"{normal_sure} dk")
            gecikme = int(tahmin_dk - normal_sure)
            renk = "inverse" if gecikme > 0 else "normal"
            c2.metric("AI Tahmini", f"{int(tahmin_dk)} dk", f"{gecikme} dk Fark", delta_color=renk)
            c3.metric(f"Hava ({sicaklik}°C)", hava_metni)

            # --- HARİTA GÖSTERİMİ ---
            st.subheader("🗺️ Rota Önizleme")

            lat1, lon1 = koordinatlar[nereden]
            lat2, lon2 = koordinatlar[nereye]
            center_lat = (lat1 + lat2) / 2
            center_lon = (lon1 + lon2) / 2

            m = folium.Map(location=[center_lat, center_lon], zoom_start=8)
            folium.Marker([lat1, lon1], popup=f"Çıkış: {nereden}", icon=folium.Icon(color="blue", icon="play")).add_to(
                m)
            folium.Marker([lat2, lon2], popup=f"Varış: {nereye}", icon=folium.Icon(color="red", icon="stop")).add_to(m)

            if canli_hava_kodu == 0:
                route_color = "green"
            elif canli_hava_kodu == 1:
                route_color = "orange"
            else:
                route_color = "red"

            folium.PolyLine(
                locations=[[lat1, lon1], [lat2, lon2]],
                color=route_color,
                weight=5,
                tooltip=f"Tahmin: {int(tahmin_dk)} dk"
            ).add_to(m)

            st_folium(m, width=700, height=400)
            st.info(
                f"📍 Rota rengi hava durumuna göre belirlenmiştir: Yeşil (Açık), Turuncu (Yağmurlu), Kırmızı (Karlı). Şu an: **{hava_metni}**")

# SEKME 2
with tab2:
    st.header("📉 Linear Regression Performansı")

    m1, m2, m3 = st.columns(3)
    m1.metric("R² (Başarı)", f"%{analiz['r2'] * 100:.2f}")
    m2.metric("MAE (Hata)", f"±{analiz['mae']:.2f} dk")
    m3.metric("Test Verisi", len(analiz['y_test']))

    c_g1, c_g2 = st.columns(2)
    with c_g1:
        st.subheader("Gerçek vs Tahmin (Linear)")
        fig, ax = plt.subplots(figsize=(5, 3))
        sns.scatterplot(x=analiz['y_test'], y=analiz['y_pred'], alpha=0.4, ax=ax)
        min_v = min(min(analiz['y_test']), min(analiz['y_pred']))
        max_v = max(max(analiz['y_test']), max(analiz['y_pred']))
        ax.plot([min_v, max_v], [min_v, max_v], 'r--')
        st.pyplot(fig)

    with c_g2:
        st.subheader("Test Sonuçları")
        res_df = pd.DataFrame({"Gerçek": analiz['y_test'], "Tahmin": analiz['y_pred']})
        res_df["Hata"] = res_df["Gerçek"] - res_df["Tahmin"]
        st.dataframe(res_df.sample(5))
        # streamlit run linear.py   komutu terminale yazıp çalıştırılır