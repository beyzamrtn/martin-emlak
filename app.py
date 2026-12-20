from flask import Flask, render_template, request, jsonify
from datetime import datetime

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

# Bina yaşı çarpanları
YAS_CARPANLARI = {
    "0 (Sıfır)": 1.25,
    "1-5 Yıl": 1.10,
    "6-10 Yıl": 1.0,
    "11-20 Yıl": 0.85,
    "20+ Yıl": 0.72
}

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
    asansor = data.get("asansor", False)
    otopark = data.get("otopark", False)
    
    if metrekare <= 0:
        return jsonify({"error": "Metrekare değeri 0'dan büyük olmalıdır!"}), 400

    # Temel birim fiyat
    birim_fiyat = SEHIR_FIYATLARI.get(sehir, 25000)
    tip_carpani = TIP_CARPANLARI.get(emlak_tipi, 1.0)
    yas_carpani = YAS_CARPANLARI.get(bina_yasi, 1.0)
    
    # Ekstra özellik çarpanları
    ekstra_carpan = 1.0
    if asansor:
        ekstra_carpan += 0.04 # %4 değer artışı
    if otopark:
        ekstra_carpan += 0.05 # %5 değer artışı

    toplam_fiyat = metrekare * birim_fiyat * tip_carpani * yas_carpani * ekstra_carpan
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

if __name__ == "__main__":
    # Docker dışından erişilebilmesi için host='0.0.0.0' ŞART!
    app.run(host="0.0.0.0", port=5000, debug=False)
