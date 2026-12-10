# Sezon arşivinde EX v4.3 eğitim örneği denetimi

10 Aralık 2026, 15.53.32 TRT kesimi. Motor sürümü EX-v4.3-50-30-20. A sayacına standart eşleştiricinin kabul ettiği özgün maç önü üretim örnekleri girer. B sayacı, A ile maç önü erişim zamanı ve %50 takım gücü, %30 maç koşulları, %20 dış etken kanıtı belgelenebilen tarihsel örneklerin birleşimidir. Olay ve pazar tekilleştirilir. V1, Saha-5, pilot ve tarih varsayımıyla üretilen kayıtlar sayaçlara alınmaz.

90 benzersiz günlük belge ve 57 sonuç paketi tarandı. Arşivde tamamlanmış görünen 1.529 benzersiz maçın 74'ünde resmî normal süre sonucu doğrulandı. 135 maçın günlük kaydı bulundu. 15 organizasyonun dört pazarında A ve B 0/30. 2. Bundesliga'da arşivde 9 maç ve 6 resmî sonuç var. Üç ağırlıklı bileşeni ve kesim zamanını birlikte yeniden kurabilen dosya bulunmadı. Bu nedenle katsayı, Brier, log-loss, kalibrasyon ve ≥%70 grubu istatistikleri hesaplanamadı. Eğitim eksiği her pazar için 30. Dondurma sonrasına ait bağımsız örnek 0/100 ve tamamlanmış TRT haftası 0/8.

Sezon penceresi motorun kayıtlı dönem sınırını kullanır. Ligin ilk resmî düdüğü ayrı doğrulanamadı. CSV ve lig tabloları arşiv kapsamını gösterir. Tüm sezon fikstürünün eksiksiz tarandığı doğrulanamadı. ESPN toplu sezon ve aylık aralık isteği HTTP 400 döndürdü. Arşivdeki dört resmî sonuç doğrulama çelişkisi dışarıda tutuldu. İlk maç tarihi arşivde görülen tarihtir.

## Tekrar

Rapordaki motor ve kanıt commit'lerini kullan. Content-addressed arşivden `ex_evidence_store restore` ile `prematch-and-research` paketlerinden `forecasts/daily-analysis.json` dosyalarını girdi dizininde `pred` altına al. Doğrulanmış `settlement-and-performance` paketlerini ve varsa resmî sonuç içeren ek mühürlü yerel paketleri `result` altına al. `weekly-capacity` paketlerini ve `15008847334` tarihsel ham veri paketini de geri yükle.

```sh
PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1 python records/batch-analysis/ex-season-training-ab-20261210/run.py INPUT_ROOT WEEKLY_PACKS HISTORICAL_FACTS_JSONL OUTPUT 2026-12-10T12:53:32Z
python -m unittest discover -s tests -q
```

Aynı girdilerle çevrimdışı tekrarda JSON ve CSV baytları eşleşti. 1009 yerel test geçti. Günlük 2. Bundesliga görevinin 9 Aralık 20.33 TRT otomatik çalışması ve sonraki 10 Aralık 20.30 TRT tetiklemesi görev kaydında görüldü. Haftalık sonuç denetimi etkin ve 11 Aralık 08.00 TRT kesimi planlı. Cuma kesiminin gerçek tetiklemesi ve bir 2. Bundesliga üretim mührünün haftalık uçtan uca eşleşmesi bekleniyor.
