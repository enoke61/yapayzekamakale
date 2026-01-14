import pandas as pd
import numpy as np

# 1. TEZDEKİ YOLLARIN LİSTESİ
yollar = [
    {"baslangic": "Duzce", "bitis": "Bolu"}, {"baslangic": "Duzce", "bitis": "Zonguldak"},
    {"baslangic": "Zonguldak", "bitis": "Bartin"}, {"baslangic": "Zonguldak", "bitis": "Karabuk"},
    {"baslangic": "Bartin", "bitis": "Kastamonu"}, {"baslangic": "Karabuk", "bitis": "Bartin"},
    {"baslangic": "Karabuk", "bitis": "Kastamonu"}, {"baslangic": "Karabuk", "bitis": "Cankiri"},
    {"baslangic": "Bolu", "bitis": "Karabuk"}, {"baslangic": "Bolu", "bitis": "Cankiri"},
    {"baslangic": "Bolu", "bitis": "Ankara"}, {"baslangic": "Ankara", "bitis": "Kirikkale"},
    {"baslangic": "Ankara", "bitis": "Cankiri"}, {"baslangic": "Cankiri", "bitis": "Kastamonu"},
    {"baslangic": "Cankiri", "bitis": "Corum"}, {"baslangic": "Kirikkale", "bitis": "Corum"},
    {"baslangic": "Kirikkale", "bitis": "Yozgat"}, {"baslangic": "Kirikkale", "bitis": "Kirsehir"},
    {"baslangic": "Kastamonu", "bitis": "Sinop"}, {"baslangic": "Sinop", "bitis": "Samsun"},
    {"baslangic": "Corum", "bitis": "Samsun"}, {"baslangic": "Corum", "bitis": "Amasya"},
    {"baslangic": "Corum", "bitis": "Yozgat"}, {"baslangic": "Amasya", "bitis": "Samsun"},
    {"baslangic": "Amasya", "bitis": "Tokat"}, {"baslangic": "Yozgat", "bitis": "Sivas"},
    {"baslangic": "Samsun", "bitis": "Ordu"}, {"baslangic": "Ordu", "bitis": "Giresun"},
    {"baslangic": "Giresun", "bitis": "Trabzon"}, {"baslangic": "Trabzon", "bitis": "Rize"},
    {"baslangic": "Rize", "bitis": "Artvin"}, {"baslangic": "Tokat", "bitis": "Sivas"},
    {"baslangic": "Sivas", "bitis": "Erzincan"}, {"baslangic": "Erzincan", "bitis": "Erzurum"},
    {"baslangic": "Erzincan", "bitis": "Gumushane"}, {"baslangic": "Giresun", "bitis": "Gumushane"},
    {"baslangic": "Trabzon", "bitis": "Gumushane"}, {"baslangic": "Gumushane", "bitis": "Bayburt"},
    {"baslangic": "Bayburt", "bitis": "Erzurum"}, {"baslangic": "Bayburt", "bitis": "Artvin"},
    {"baslangic": "Erzurum", "bitis": "Artvin"}
]

# Trafiğin yoğun olduğu kritik şehirler
buyuk_sehirler = ["Ankara", "Samsun", "Trabzon", "Düzce", "Bolu"]

data = []

print("📊 Veri Tabanı Oluşturuluyor...")

for yol in yollar:
    baslangic = yol["baslangic"]
    bitis = yol["bitis"]

    for saat in range(24):
        # 1. Varsayılan Trafik (0-10 arası Puan)
        trafik_puani = np.random.randint(0, 3)  # Genelde sakin

        # 2. Şehir Faktörü (Büyük şehirler daha yoğun)
        if baslangic in buyuk_sehirler or bitis in buyuk_sehirler:
            trafik_puani += 2

        # 3. Saat Faktörü (İş giriş-çıkış saatleri)
        if 8 <= saat <= 9:  # Sabah
            trafik_puani += 3
        elif 17 <= saat <= 19:  # Akşam
            trafik_puani += 4
        elif 0 <= saat <= 6:  # Gece
            trafik_puani = 0

        # Puanı 0-10 arasında tut
        trafik_puani = max(0, min(10, trafik_puani))

        # 4. KATSAYI HESABI (Yapay Zeka buna bakacak)
        # Formül: 1 + (Puan * 0.08)
        # Örnek: Puan 10 ise Katsayı 1.8 olur (Süre %80 artar)
        katsayi = 1.0 + (trafik_puani * 0.08)

        data.append({
            "Baslangic": baslangic,
            "Bitis": bitis,
            "Saat": saat,
            "Trafik_Puani": trafik_puani,
            "Etki_Katsayisi": round(katsayi, 2)  # Virgülden sonra 2 hane
        })

df = pd.DataFrame(data)
df.to_excel("saatlik_trafik_verisi.xlsx", index=False)

print("✅ 'saatlik_trafik_verisi.xlsx' başarıyla oluşturuldu!")
print("Dosyayı açıp kontrol edebilirsin: Her saat için bir katsayı atandı.")