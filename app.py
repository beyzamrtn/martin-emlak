from flask import Flask, render_template, request, jsonify
from datetime import datetime
import os
import numpy as np
from sklearn.linear_model import LinearRegression

app = Flask(__name__)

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

# Bina yaşı çarpanları (ve sayısal karşılıkları)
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

# ==========================================
# MAKİNE ÖĞRENMESİ (LİNEER REGRESYON) MODELİ
# ==========================================
def model_egit():
    """
    Şehir temel fiyatı, emlak tipi, metrekare, bina yaşı, asansör ve otopark
    değişkenleriyle sentetik bir eğitim veri seti oluşturup LinearRegression
    modelini eğitir.
    """
    np.random.seed(42)
    X = []
    y = []

    sehir_list = list(SEHIR_FIYATLARI.values())
    tip_list = list(TIP_CARPANLARI.values())
    yas_list = list(YAS_CARPANLARI.keys())

    # 300 adet örnek emlak verisi ile modeli eğitiyoruz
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
        # Hafif piyasa dalgalanması (gürültü) ekleyerek gerçekçi veri simüle et
        gurultu = np.random.normal(1.0, 0.03)
        fiyat = m2 * sehir_fiyat * tip_carpan * yas_carpan * ekstra * gurultu

        # Özellikler: [m2, m2 * sehir_fiyat * tip_carpan, yas_say, asansor, otopark]
        X.append([m2, m2 * sehir_fiyat * tip_carpan, yas_say, asansor, otopark])
        y.append(fiyat)

    model = LinearRegression()
    model.fit(np.array(X), np.array(y))
    return model

# Uygulama başlarken modeli bir kez eğitip hazırda tutuyoruz
ml_model = model_egit()

# Son hesaplamaları bellekte tutmak için (Basit geçmiş listesi)
gecmis_hesaplamalar = []

@app.route("/")
def index():
    return render_template(
        "index.html",
        sehirler=SEHIR_FIYATLARI.keys(),
        tipler=TIP_CARPANLARI.keys(),
        yaslar=YAS_CARPANLARI.keys(),
        gecmis=gecmis_hesaplamalar[-5:][::-1] # Son 5 kayıt
    )

@app.route("/hesapla", methods=["POST"])
def hesapla():
    data = request.get_json()
    
    metrekare = float(data.get("metrekare", 0))
    sehir = data.get("sehir", "Ankara")
    emlak_tipi = data.get("emlak_tipi", "Daire")
    bina_yasi = data.get("bina_yasi", "6-10 Yıl")
    oda_sayisi = data.get("oda_sayisi", "2+1")
    asansor = 1 if data.get("asansor", False) else 0
    otopark = 1 if data.get("otopark", False) else 0
    
    if metrekare <= 0:
        return jsonify({"error": "Metrekare değeri 0'dan büyük olmalıdır!"}), 400

    # Özellikleri ML modelinin beklediği formata getir
    birim_fiyat = SEHIR_FIYATLARI.get(sehir, 25000)
    tip_carpani = TIP_CARPANLARI.get(emlak_tipi, 1.0)
    yas_sayisal = YAS_SAYISAL.get(bina_yasi, 8)

    yeni_veri = np.array([[metrekare, metrekare * birim_fiyat * tip_carpani, yas_sayisal, asansor, otopark]])
    
    # Makine Öğrenmesi (Lineer Regresyon) ile fiyat tahmini
    tahmini_fiyat = float(ml_model.predict(yeni_veri)[0])
    toplam_fiyat = max(tahmini_fiyat, 100000) # Negatif veya aşırı düşük tahmini engelle
    guncel_m2_fiyati = toplam_fiyat / metrekare

    # Kredi tahmini (%20 peşinat, aylık %3.09 örnek faiz, 120 ay vade)
    pesinat = toplam_fiyat * 0.20
    kredi_tutari = toplam_fiyat - pesinat
    faiz_orani = 0.0309
    vade = 120
    aylik_taksit = kredi_tutari * (faiz_orani * (1 + faiz_orani)**vade) / ((1 + faiz_orani)**vade - 1)

    sonuc = {
        "tarih": datetime.now().strftime("%H:%M:%S"),
        "sehir": sehir,
        "emlak_tipi": emlak_tipi,
        "oda_sayisi": oda_sayisi,
        "metrekare": metrekare,
        "toplam_fiyat": round(toplam_fiyat, 2),
        "m2_fiyati": round(guncel_m2_fiyati, 2),
        "pesinat": round(pesinat, 2),
        "aylik_taksit": round(aylik_taksit, 2)
    }

    gecmis_hesaplamalar.append(sonuc)
    return jsonify(sonuc)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)

    
   
