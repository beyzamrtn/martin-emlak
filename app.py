from flask import Flask, render_template, request, jsonify
from datetime import datetime
import os
from model import SEHIR_FIYATLARI, TIP_CARPANLARI, YAS_CARPANLARI, fiyat_tahmin_et

app = Flask(__name__)

# Son hesaplamaları bellekte tutmak için
gecmis_hesaplamalar = []

@app.route("/")
def index():
    return render_template(
        "index.html",
        sehirler=SEHIR_FIYATLARI.keys(),
        tipler=TIP_CARPANLARI.keys(),
        yaslar=YAS_CARPANLARI.keys(),
        gecmis=gecmis_hesaplamalar[-5:][::-1]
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

    # Tahmini model.py dosyasındaki Lineer Regresyon modelinden al
    toplam_fiyat = fiyat_tahmin_et(metrekare, sehir, emlak_tipi, bina_yasi, asansor, otopark)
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

    
   
