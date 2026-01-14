import pandas as pd
import random

# Rota Bilgileri [Normal Süre, Minimum Süre]
rota_bilgileri = {
    "Ordu-Giresun": [51, 40], "Ordu-Trabzon": [162, 130], "Ordu-Rize": [227, 180],
    "Ordu-Gumushane": [193, 165], "Ordu-Erzurum": [341, 290],
    "Giresun-Trabzon": [118, 90], "Giresun-Rize": [180, 140],
    "Giresun-Gumushane": [150, 125], "Giresun-Erzurum": [300, 255],
    "Trabzon-Rize": [70, 55], "Trabzon-Gumushane": [81, 65],
    "Trabzon-Erzurum": [238, 200], "Rize-Gumushane": [172, 140],
    "Rize-Erzurum": [217, 180], "Gumushane-Erzurum": [161, 135]
}

kayitlar = []

# 30 Gün x 24 Saat
for gun in range(1, 31):
    for saat in range(24):
        for rota, sureler in rota_bilgileri.items():
            bas, bit = rota.split("-")
            normal, minimum = sureler[0], sureler[1]

            # Gidiş ve Dönüş
            for k_bas, k_bit in [(bas, bit), (bit, bas)]:

                # Trafik Mantığı
                if 0 <= saat <= 5:
                    carpan = random.uniform(1.0, 1.05)  # Gece
                elif 7 <= saat <= 9:
                    carpan = random.uniform(1.15, 1.30)  # Sabah
                elif 17 <= saat <= 19:
                    carpan = random.uniform(1.25, 1.50)  # Akşam
                else:
                    carpan = random.uniform(0.95, 1.10)  # Gün içi

                sure = int(minimum * carpan) if saat < 6 else int(normal * carpan)

                # Mantık Sınırları
                if sure < minimum: sure = minimum
                if sure > int(normal * 1.6): sure = int(normal * 1.6)

                # Sadece İstenen 3 Sütun
                kayitlar.append({
                    "Nereden": k_bas,
                    "Nereye": k_bit,
                    "Dakika": sure
                })

df = pd.DataFrame(kayitlar)
df.to_excel("sade_lojistik_veri.xlsx", index=False)
print("✅ Dosya oluşturuldu: sade_lojistik_veri.xlsx")