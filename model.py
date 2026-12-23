import numpy as np
from sklearn.linear_model import LinearRegression

# Şehir bazlı ortalama m² fiyatları (TL) - Örnek veriler
SEHIR_FIYATLARI = {
    "İstanbul": 48000,
    "Ankara": 28000,
    "İzmir": 36000,
    "Eskişehir": 24000,
    "Afyonkarahisar": 19500,
    "Çankırı": 17000
}

# Emlak tipi çarpanları
TIP_CARPANLARI = {
    "Daire": 1.0,
    "Müstakil Ev": 1.35,
    "Villa": 1.85,
    "İş Yeri": 1.45,
    "Arsa": 0.65
}

# Bina yaşı çarpanları ve sayısal karşılıkları
YAS_CARPANLARI = {
    "0 (Sıfır)": 1.25,
    "1-5 Yıl": 1.10,
    "6-10 Yıl": 1.0,
    "11-20 Yıl": 0.85,
    "20+ Yıl": 0.72
}

YAS_SAYISAL = {
    "0 (Sıfır)": 0,
    "1-5 Yıl": 3,
    "6-10 Yıl": 8,
    "11-20 Yıl": 15,
    "20+ Yıl": 25
}

def model_egit():
    """
    300 adet sentetik emlak verisi oluşturup Lineer Regresyon modelini eğitir.
    """
    np.random.seed(42)
    X = []
    y = []

    sehir_list = list(SEHIR_FIYATLARI.values())
    tip_list = list(TIP_CARPANLARI.values())
    yas_list = list(YAS_CARPANLARI.keys())

    for _ in range(300):
        m2 = np.random.uniform(45, 300)
        sehir_fiyat = np.random.choice(sehir_list)
        tip_carpan = np.random.choice(tip_list)
        yas_key = np.random.choice(yas_list)
        yas_say = YAS_SAYISAL[yas_key]
        yas_carpan = YAS_CARPANLARI[yas_key]
        asansor = np.random.choice([0, 1])
        otopark = np.random.choice([0, 1])

        ekstra = 1.0 + (0.04 * asansor) + (0.05 * otopark)
        gurultu = np.random.normal(1.0, 0.03)
        fiyat = m2 * sehir_fiyat * tip_carpan * yas_carpan * ekstra * gurultu

        X.append([m2, m2 * sehir_fiyat * tip_carpan, yas_say, asansor, otopark])
        y.append(fiyat)

    model = LinearRegression()
    model.fit(np.array(X), np.array(y))
    return model

# Modeli bir kez eğit
ml_model = model_egit()

def fiyat_tahmin_et(metrekare, sehir, emlak_tipi, bina_yasi, asansor, otopark):
    """
    Eğitilmiş Lineer Regresyon modelini kullanarak fiyat tahmini üretir.
    """
    birim_fiyat = SEHIR_FIYATLARI.get(sehir, 25000)
    tip_carpani = TIP_CARPANLARI.get(emlak_tipi, 1.0)
    yas_sayisal = YAS_SAYISAL.get(bina_yasi, 8)
    asansor_val = 1 if asansor else 0
    otopark_val = 1 if otopark else 0

    yeni_veri = np.array([[metrekare, metrekare * birim_fiyat * tip_carpani, yas_sayisal, asansor_val, otopark_val]])
    tahmini_fiyat = float(ml_model.predict(yeni_veri)[0])
    return max(tahmini_fiyat, 100000)
