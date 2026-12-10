# EX v4.3 2. Bundesliga bileşen karar paketi v0.1

**İnceleme taslağı.** Taban d8382f45. 20 kayıt bed24924 mühürlü paketten alındı. [Tek pazar tablosu](20-pazar.csv) formülleri, katsayı durumunu, kaynakları, iki zaman kesimini, lig referansını, rotasyon karşılaştırmasını ve pazar bazındaki sonucu içerir. [Sayaçlar](counts.json) aynı 20 olay-pazarın çevrimdışı karşılaştırmasıdır.

## Karar A — %50 ve %20 yöntemi ile incelemeci yetkisi

**%50 aday yöntem.** Her pazar için iki takımın ilgili saha son 5, son 10, güncel sezon ve önceki sezon saha frekansları sırasıyla 0,40, 0,30, 0,20 ve 0,10 ile ağırlıklandırılır. Güncel sezon penceresinde saha yönü değiştiğinde MS1/MS2 yönü takım açısından düzeltilir. Takım çıktıları ortalanır. Üretim kararına alınması onaylanırsa toplam ağırlıklı puana katkı 0,50 × aday skordur. Tablodaki 20 sayısal katkı bu koşula bağlıdır. Kabulde pencere, kaynak, tarih kesimi ve pazar yönü yeniden oynatılmalı. Üretim sürümüne geçiş için karşılaştırılabilir zaman sıralı doğrulama gerekir. [Form kaynakları ve hesap pencereleri](../de2-round15-review-packet-20261210/strength-inputs.json)

**%20 aday yöntem.** Her pazara özgü beta katsayılarıyla sigmoid(beta0 + betaT × sıcaklık/30 + betaP × yağış olasılığı/100 + betaW × rüzgâr/50). Katsayılar yalnız bağımsız ve zaman sıralı eğitim/doğrulama tamamlandığında sürümlenmeli; eğitim kesimi, kapsam, örneklem ve karşılaştırma metrikleri karara eklenmeli. Ağırlıklı katkı 0,20 × dış etken skorudur. Beş ham hava ölçümü geçerli; 20 pazarın üretim beta vektörü ve sayısal %20 katkısı açık. Hava kayıtları özgün takım gücü kesimlerinden sonra alındı. Sonraki geçerli kesimde kullanılabilmeleri için aynı kesimdeki referans ve diğer kanıtlar yeniden bağlanmalı. [Hava ölçümleri, URL ve özetler](../de2-round15-review-packet-20261210/weather-verification.json)

**Yetki ve motor kaydı.** Üretim protokolünün karar yetkisi belgelenmiş sahibi veya kurulu, incelemecinin kimliğini, 2. Bundesliga/model/pazar kapsamını, geçerlilik süresini ve imza kaynağını kayda geçirir. Depo yazma yetkisi tek başına yeterli değildir. İmzalı yöntem kararı ve maç-pazar incelemesi; yöntem sürümü, karar kimliği, incelemeci, kapsam, skor, kaynak/SHA-256, kanıt ve onay zamanını içermeli. Yetkilendirme teyidinden sonra sorumlu uygulayıcı mevcut güvenilir girişe lig ve olay kimliğiyle bağlı COMPONENTS_CROSS_VERIFIED kaydını işler. Üretim motoru, geçerli skorları maçın UTC başlangıcına ve aynı karar kesiminin lig referansına bağlayarak normal kapılardan geçirir. [Mevcut giriş](../../../run_ex_prospective_pipeline.py) · [Ön kabul](../../../ex_production_calibration_samples.py)

## Karar B — %30 bağlam kuralı v0.1

1. Ev ve deplasman için önemli eksik ve cezaları ayrı sonuç alanlarında belgeleyin. Kapsanan oyuncuları, açıklamanın yayın zamanını, alım zamanını, resmi kaynak adresini ve ham dosya özetini kaydedin. Açıklaması bulunamayan alanı açık bırakın. Pichler'e ilişkin mevcut belgeyi kısmi bulgu olarak koruyun.
2. Rotasyon yayımlanmışsa bulguyu aynı zaman ve kaynak zinciriyle işleyin. Yayımlanmamışsa BELİRSİZ ve sayısal etki alanı boş olarak kaydedin. İnceleme kaydı hangi kaynakların hangi kesime kadar kontrol edildiğini göstermeli.
3. BELİRSİZ durumunda ancak bu veri eksikliği örüntüsüne özel, üretim için onaylanmış bir model %30 skoru verebilir. Böyle bir model, rotasyon verisi eksik eğitim örnekleri üzerinde zaman sıralı doğrulanmalı; yeterli örnek ve performans kanıtı sunmalı. Kaynaklı eksik/ceza ve diğer bağlam kapıları da geçmeli. Aksi durumda engel açık kalır.
4. Bu partide her iki takımın eksik ve ceza değerlendirmesi 0/5 tamamlanmış durumda. BELİRSİZ ile skor üreten onaylı model yok. Yalnız rotasyon engeli 0/20, rotasyon alanını tek başına zorunlu tutmayan v0.1 değerlendirmesine konu 20/20, tam %30 kabulü 0/20, mühürlenebilir pazar 0/20.

Karar A ve Karar B bağımsız olarak onay veya revizyon bekler. Üretim kodu, günlük görev ve özgün mühürler aynı biçimde çalışır.
