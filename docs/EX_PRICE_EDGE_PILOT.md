# EX fiyat avantajı pilotu

Yeni `daily-v1` koşusuna `--price-edge-pilot` verilirse alt klasörde
mühürlü araştırma kayıtları üretilir. Mevcut günlük arşivi maçlar
başlamadan değerlendirmek de mümkündür.

```bash
python -m research.price_edge_pilot capture GUNLUK_KOSU --output YENI_PILOT
python -m research.price_edge_pilot evaluate PILOT_1 PILOT_2 \
  --settlement-packs DOGRULANMIS_SONUC_PAKETLERI --output PILOT_RAPORU
```

Pilot, mühürlü V1 onayı veya EX FINAL çıktısında bulunan kalibre
%70 üstü olasılığı, 1,19 üstü doğru pazar fiyatıyla karşılaştırır.
Fiyatın son 48 saat içinde ve karar kesiminden önce gözlenmiş olması
gerekir. İki onay birden varsa EX FINAL seçimi esas alınır. Fark
pozitif olmalı. Karşılaştırma kolları 0, 2 ve 4 yüzde puanıdır.

Her olay ve pazarda ilk zamanında mühürlenen kayıt kullanılır.
Raporda farklı maç sayısı, pazar sayısı, resmî sonucu doğrulananlar,
isabet ve birim bahis getirisi bulunur. Getiri yalnız sonuçlanan
kayıtlar üzerinden hesaplanır. Uygun örnek yoksa getiri ve isabet
boş kalır. Pilot üretim karar kurallarını değiştirmez.
