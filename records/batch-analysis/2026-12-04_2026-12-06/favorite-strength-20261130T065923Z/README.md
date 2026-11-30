# Güçlü favorilerde rakip gücü araştırması

27–29 Kasım mühürlerindeki 10 ayrışmanın altısında STAT_WORKLOAD, dördünde STAT_VENUE5 kullanıldı. Seçilen iki yöntemde ayrı puanlanmış rakip gücü katsayısı yoktu. Saha etkisi ev/deplasman form girdisinden geliyor. STAT_WORKLOAD ile STAT_FORM arasındaki maç bazlı fark ayrı rakip gücü etkisi olarak yorumlanamaz. Altı Yük vakasında bu fark favori lehine 5,79–7,81 yüzde puan. Saha-5 vakalarının dört form penceresi teşhisi, girdiler, mühürlü fiyatlar ve ayrı Poisson izleri weekend-audit.json dosyasında. Hiçbir seçimin onaylı EX-G değeri olmadığı için beklenen değer hesaplanmadı.

Tam zaman damgalı 1/X/2 fiyat seti bulunan aynı 87 maçta, üç sınıflı Brier / log-loss günlük EX için 0,6373 / 1,0686, marjdan arındırılmış piyasa için 0,5980 / 1,0037. Günlük EX beraberliği, aynı modelin ev ve deplasman olasılıklarının kalan kütlesidir. Piyasa ≥%70 grubunda 8/10 sonuç gerçekleşti. EX ≥%70 grubunda 1/1 gerçekleşti. Bu 10 ayrışma hipotez geliştirmek içindir. Veri adayın eğitimine, seçimine veya bağımsız başarısına dahil edilmedi.

## Dondurulan araştırma adayı

Aynı ligde yalnız hedef kesiminden önce tamamlanan maçlara dayalı ev-deplasman takım gücü farkı, Poisson ev gol payının logitine tek parametreyle eklenir. Beklenen toplam gol korunur. MS1, beraberlik ve MS2 ortak skor dağılımından türetilir. Aday ve referans aynı form ve saha verisini kullanır. MS1 ve MS2 eşik kapsama sayıları her maçta en fazla bir aday içerir.

311 maç erken eğitim, 192 maç sonraki tarihsel doğrulama. Eğitimde düzenlileştirme seçenekleri için katsayılar öğrenildi, sonraki dilimde üç sınıflı log-loss ile 0,35 seçildi.

| Yöntem | Brier (3 sınıf) | Log-loss (3 sınıf) | ≥%70 sayı | Kapsam | Ort. p | Gerçekleşme |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Eş girdili Poisson | 0,5910 | 0,9926 | 4 | %2,1 | %73,8 | 2/4 |
| Rakip gücü adayı | 0,5774 | 0,9763 | 29 | %15,1 | %78,3 | 23/29 |

Tarihsel doğrulama, bağımsız başarı sayılmaz. Pazar sınıfları için Brier, log-loss, ECE ve eşik belirsizliği development.json ve weekend-audit.json içinde. Katsayı ve başarı ölçütleri maçlardan önce SHA-256 ile donduruldu. Nihai hüküm, yeni bağımsız örneklemi bekliyor.

## Ayrı veri akışı testi

30 Kasım 09.58 TRT pencere kontrolünde 4–6 Aralık için 0 uygun maç vardı. Önceki kapsamda en erken pencere girişi 30 Kasım 20.00 TRT. İki veri akışı için yeni tahmin, form/yük onarımı, tam model geçişi, fiyat kıyası veya doğrulanmış skor oluşmadı. Verinin etkisi ve model katsayısının etkisi ayrı sınanacak. Dondurulmuş KG VAR, mevcut üretim ağırlıkları, PASS ve EX FINAL kuralları korunur.

192 Poisson değişmezlik kontrolü ve üç mevcut V1 testi geçti.
