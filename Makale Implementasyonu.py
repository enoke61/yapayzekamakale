import networkx as nx
import matplotlib.pyplot as plt

sehirler = {
    16: "Ordu", 18: "Giresun", 19: "Gümüşhane", 20: "Trabzon",
    22: "Bayburt", 23: "Rize", 24: "Erzurum", 25: "Artvin"
}

edges = [
    # Sahil Hattı
    (16, 18, 55, 45),  # Ordu-Giresun
    (18, 20, 135, 115),  # Giresun-Trabzon
    (20, 23, 80, 70),  # Trabzon-Rize
    (23, 25, 120, 110),  # Rize-Artvin

    # İç Kesim Bağlantıları
    (20, 19, 100, 90),  # Trabzon-Gümüşhane
    (19, 22, 80, 75),  # Gümüşhane-Bayburt
    (22, 24, 125, 120),  # Bayburt-Erzurum
    (23, 25, 120, 113)  # Rize-Artvin Alternatif
]
# Grafiği Oluştur
G = nx.Graph()
for u, v, dist, time in edges:
    # Sadece listede tanımlı şehirler varsa kenar ekle
    if u in sehirler and v in sehirler:
        G.add_edge(sehirler[u], sehirler[v], weight_dist=dist, weight_time=time)
# BÖLÜM 2: TEZ ALGORİTMASININ ÇALIŞTIRILMASI
def tez_hesapla(graph, baslangic, bitis):
    try:
        # En Kısa Süre Hesabı (Dijkstra)
        rota_s = nx.dijkstra_path(graph, baslangic, bitis, weight='weight_time')
        sure_dk = nx.dijkstra_path_length(graph, baslangic, bitis, weight='weight_time')
        # En Kısa Mesafe Hesabı
        rota_m = nx.dijkstra_path(graph, baslangic, bitis, weight='weight_dist')
        mesafe = nx.dijkstra_path_length(graph, baslangic, bitis, weight='weight_dist')

        return rota_s, sure_dk, rota_m, mesafe
    except nx.NetworkXNoPath:
        return None, 0, None, 0

# HEDEF ROTA: ORDU -> RİZE
baslangic_sehir = "Ordu"
bitis_sehir = "Rize"

tez_rota_s, tez_sure_dk, tez_rota_m, tez_mesafe = tez_hesapla(G, baslangic_sehir, bitis_sehir)


# BÖLÜM 3:  AI SONUÇLARINLA KARŞILAŞTIRMA

# LogiAI uygulamanı aç, Ordu -> Rize seç. Çıkan sonucu buraya yaz.
# Örnek: Normalde 230 dk (3 saat 50 dk) civarıdır. AI 227 veya 240 diyebilir.
ai_tahmin_suresi = 227  # <-
ai_r2_skoru = 98.44  # <--

print("\n" + "=" * 60)
print(f"DOĞU KARADENİZ BÖLGESİ: TEZ vs AI KARŞILAŞTIRMASI")
print("=" * 60)

print(f"\n[A] TEZ SONUÇLARI (REFERANS - GROUND TRUTH)")
print(f"   Rota: {baslangic_sehir} -> {bitis_sehir}")
print(f"   ------------------------------------------------")
print(f"   Güzergah: {' -> '.join(tez_rota_s)}")
print(f"   >> Referans Süre: {tez_sure_dk} dakika ({int(tez_sure_dk // 60)}sa {int(tez_sure_dk % 60)}dk)")
print(f"   >> Referans Mesafe: {tez_mesafe} km")

print(f"\n[B] LOGIAI MODEL SONUÇLARI (TAHMİN)")
print(f"   AI Tahmini: {ai_tahmin_suresi} dakika")
print(f"   Model Başarısı (R²): %{ai_r2_skoru}")

# Hata Hesaplama
fark = ai_tahmin_suresi - tez_sure_dk
hata_yuzdesi = (abs(fark) / tez_sure_dk) * 100
dogruluk = 100 - hata_yuzdesi

print(f"\n[C] SONUÇ ANALİZİ")
print(f"   ------------------------------------------------")
print(f"   Tez (İdeal):      {tez_sure_dk} dk")
print(f"   LogiAI (Tahmin):  {ai_tahmin_suresi} dk")
print(f"   Sapma:            {fark:+.0f} dk")
print(f"   ------------------------------------------------")
print(f"   >> DOĞRULUK ORANI: %{dogruluk:.2f}")

# BÖLÜM 4: GÖRSELLEŞTİRME
plt.figure(figsize=(10, 6))
# Harita düzeni (Manuel koordinatlara yakın yerleşim)
pos = {
    "Ordu": (0, 0), "Giresun": (1, 0), "Trabzon": (2, 0), "Rize": (3, 0),
    "Gümüşhane": (2, -1), "Bayburt": (3, -1), "Erzurum": (3, -2), "Artvin": (4, 0)
}
# Sadece mevcut düğümler için pozisyon filtresi
pos = {k: v for k, v in pos.items() if k in G.nodes()}

# Grafiği Çiz
nx.draw(G, pos, with_labels=True, node_color='lightblue', node_size=2000, font_size=10, font_weight='bold')
edge_labels = nx.get_edge_attributes(G, 'weight_time')
nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=8, label_pos=0.5)

# Rotayı Kırmızı Çiz
if tez_rota_s:
    rota_edges = list(zip(tez_rota_s, tez_rota_s[1:]))
    nx.draw_networkx_edges(G, pos, edgelist=rota_edges, edge_color='red', width=4, label='Referans Rota')

plt.title(f"{baslangic_sehir}-{bitis_sehir} Karşılaştırması\nDoğruluk: %{dogruluk:.2f}", fontsize=12)
plt.legend(loc='lower left')
plt.show()