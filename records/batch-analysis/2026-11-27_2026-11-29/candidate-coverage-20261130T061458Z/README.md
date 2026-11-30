# Hafta sonu aday kapsamı ve oran denetimi

Kaynaklar ea3d1259 sonuç denetimi ve son günlük mühürler a4f14f67, 8acadc45, c55d6d5d. SHA-256 özetleri, maç önü zaman sırası, ev/deplasman kimliği ve yayımlanan pazar olasılıkları doğrulandı. Kapsam 27 Kasım 11, 28 Kasım 34 ve 29 Kasım 43 maç. Sonucu teyit edilen 97 maçın dokuzunda bu günlük mühürlerden ölçülebilir pazar satırı yok. Ertelenen altı maç bu örnekleme dahil edilmedi. CSV’de 88 maçın 352 benzersiz maç-pazar kaydı bulunur.

| Pazar | <%60 | %60–<65 | %65–<70 | ≥%70 | Doğrulanmış fiyat |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2.5 ÜST | 37 | 37 | 12 | 2 | 50/88 |
| KG VAR | 46 | 34 | 8 | 0 | 0/88 |
| MS1 | 83 | 4 | 0 | 1 | 87/88 |
| MS2 | 87 | 0 | 1 | 0 | 87/88 |

352 pazarın 328'i %65'in altında, 21'i %65–<70 bandında, üçü ≥%70. Alternatif olarak mühürlenmiş modellerden hiçbiri mevcut seçimin %70 altında kaldığı bir pazarı %70 üzerine taşımıyordu. 56 maçta STAT_WORKLOAD, 32 maçta STAT_VENUE5 kullanıldı. 128 Saha-5 satırı 12 ondalık basamakta 30 farklı olasılığa, 224 Yük satırı 224 farklı olasılığa sahipti. Yük 2/224, Saha-5 1/128 ≥%70 sonuç verdi. Bu farklı maç kümeleri veri iyileştirmesinin kaç yeni aday yaratacağını ölçmez.

| Aday | Pazar | Araştırma olasılığı | Mühürlü doğrulanmış fiyat | Skor ve gerçekleşme |
| --- | --- | ---: | ---: | --- |
| Rosenborg–Molde | 2.5 ÜST | %70,47 | Eksik | 2–1, evet |
| Westerlo–RAAL La Louvière | 2.5 ÜST | %70,39 | 1,7407 | 0–2, hayır |
| Frosinone–Parma | MS1 | %70,18 | 1,3704 | 3–0, evet |

224/352 pazar fiyatı, üç adayın ikisinde fiyat doğrulandı. Bu iki aday fiyatı PASS eşiğinin üstündeydi. Üç PASS pazarının hiçbiri ≥%70 değildi. Mühürlü Auto-Control sonucu 349 BLOCKED ve üç PASS. Doğrulanmış EX-G ve EX FINAL sıfır. Tüm pazarlar için veri alımı, bağımsız ikinci kaynak, maç bağlamı ve kalibrasyon engeli kayıtlıydı. Sonradan doğrulanan maç skorları bu maç önü kapılarını geriye dönük açmaz.

Öncelikli model girdisi iyileştirmesi, Saha-5'e düşen maçlarda son 10 ilgili saha ve önceki sezon aynı lig/saha formunu tamamlamaktır. Arşiv teşhisinde sırasıyla 30 ve 32 takım-maç pencere açığı var, aynı takım-maçta iki eksik birlikte bulunabilir. Bu 32 maçın üçünde yük girdisi de yok. Tam form sağlandığında modellerin aynı maçlarda, kronolojik ve ileriye dönük veride yeniden karşılaştırılması gerekir. Başarı, Brier ve log-loss kötüleşmeden güvenilir yüksek olasılık kapsamının artmasıdır. KG VAR fiyat kapsamı ayrı bir veri işidir. 0/88 fiyat doğrulaması değerlendirilebilir teklifleri sınırlar, olasılıkları yükseltmez. KG VAR için dondurulmuş ileri test ayrı takip edilir.

Üretim kodu veya kuralı değiştirilmedi. Tarihsel fiyatlar yeni piyasa gözlemi olarak yorumlanmadı.
