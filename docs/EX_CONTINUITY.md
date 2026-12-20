# EX v4.3 — Kalıcı Çalışma Devam Kaydı

Bu belge doğrulanabilir çalışma devri için tutulur. Tarihli eski bölümler kendi kesimlerini gösterir. Güncel devam noktası aşağıdadır.

## Güncel devir kaydı

- **20 Aralık V1 ileri test.** 5 yeni resmî eşleşme, toplam 40. 21 Aralık için 5 yeni maç önü araştırma kaydı. Dondurulmuş adaylar 9/100 ve 1/8. [Rapor ve mühür](../records/batch-analysis/ex-v1-automation-20261220)

- **19 Aralık V1 ileri test.** 2 yeni resmî eşleşme, toplam 35. 24 yeni maç önü araştırma kaydı. Dondurulmuş adaylar 6/100 ve 1/8. [Rapor ve mühür](../records/batch-analysis/ex-v1-automation-20261219)

- **18 Aralık V1 ileri test.** 2 yeni resmî eşleşme, toplam 33. 34 yeni maç önü araştırma mührü. Dondurulmuş adaylar 5/100 ve 1/8. [Rapor ve mühür](../records/batch-analysis/ex-v1-automation-20261218)

- **17 Aralık V1 ileri test.** 8 yeni resmî eşleşme, toplam 31. 7 yeni maç önü araştırma mührü. Dondurulmuş üç V1 adayı 5/100 ve 1/8. #6 kapsamında 11 eşleşmede form yetersiz. [Rapor ve mühür](../records/batch-analysis/ex-v1-automation-20261217)

- **13 Aralık V1 ileri test.** 9 Aralık challenger 9/9. Araştırma kollarında 14 yeni resmî UEFA eşleşmesiyle toplam 23 doğrulanmış, 13 açık. 37 ileri araştırma maçı mühürlendi. #8 üç Hollanda penceresi 10/10, Schalke 7/10. Dondurulmuş V1 adayları 0/100 ve 0/8. [Rapor ve mühür](../records/batch-analysis/ex-v1-automation-20261213)

- **11–13 Aralık gerçek günlük parti.** af36ade9 ile 60 pano, 104 maç, 416 pazar. 76 V1, 22 Saha-5, 104 kısa form. 263 geçerli fiyat, 153 açık fiyat, 8 PASS, üretim mührü ve EX FINAL 0. Ayrı DFB kimlik tekrarında 9/9 ve PUP 104 BLOCKED. [Üç günlük rapor](../records/batch-analysis/ex-weekend-20261211-13-live-20261211)

- **Eksik fiyat takibi, 11 Aralık.** Günlük komut 72 saat içinde fiyatı açık kalan pazarları yeniden arar. Ortak önbellekteki başarılı ham kaynak kayıtları SHA-256 ile doğrulanır ve ilk gözlem zamanıyla yeniden kullanılır. Doğru pazar için geçerli fiyat bulunduğunda hedefli The Odds API isteği kapanır. Maç başlama son sınırdır. [Fiyat akışı](EX_PRICE_FEEDS.md)

- **72 saat fiyat penceresi, 11 Aralık.** Günlük akış en fazla üç farklı bahis şirketinin doğrulanmış fiyatını ortalama olarak gösterir. PASS ve EX FINAL gerçek sağlayıcı fiyatıyla değerlendirilir. Diğer canlı kanıtlar 48 saat kapsamındadır. 13 Aralık 2. Bundesliga canlı denemesinde 3 maç, 12 pazar, 7 tek şirket fiyatı ve 5 açık pazar. DFB yenilemesi HTTP 403 nedeniyle komut hata kodu döndürdü. 1011 test geçti. [Fiyat akışı](EX_PRICE_FEEDS.md)

- **Ortak açık kriter kuyruğu, 11 Aralık.** Mevcut günlük ve haftalık görevler araştırma/kanıt kuyruğunu paylaşır. 19 maçlık normal günlük mühürden bir kayıt devralındı, ikinci çevrimdışı uygulama 0 değişiklik. Altı doğrulanmış maddede 3 yeşil, 1 sarı, 2 turuncu; 27 operasyon eşlemesinin özgün numarası ve rengi açık. [Kuyruk devri](../records/batch-analysis/ex-open-criteria-20261211)

- **Altı sorgu kriteri, 11 Aralık.** #3 resmî fikstür, #11 iki takım sorgusu ve #17 yedek fiyat yeşil. #8 sarı; Schalke 5→6/10. #6 ve #15 turuncu. Bielefeld–Kaiserslautern KG VAR Evet 1,80 yedekten doğrulandı. 14 hedefli test geçti. [Denetim ve mühür](../records/batch-analysis/ex-six-query-gates-20261211)

- **10 Aralık UEFA sonuç denetimi, 11 Aralık.** 36/36 normal süre skoru UEFA maç merkezi ve ESPN ile eşleşti. 15 ana ve 16 kısa form maçı sonuçlandı. %70 üstü ana 1/2, kısa form 2/6. Yeni üretim örneği 0. [Sonuç ve mühür](../records/batch-analysis/uel-uecl-dec10-result-audit-20261211)

- **10 Aralık UEL/UECL eksik veri kapanışı.** 36 fikstür, 14 standart teyit, 16 maçta dört araştırma pazarı. Lech–Ferencváros kısa formuyla bir yeni araştırma mührü. 20 açık maç, 103 zaman damgalı fiyat, V1 onayı ve EX FINAL 0. [Rapor](../records/batch-analysis/uel-uecl-dec10-completion-20261210)

- **10 Aralık 2. Bundesliga günlük kesimi.** 9 maç, 36 BLOCKED, 9/9 fikstür teyidi, beş maç canlı pencerede. 17 geçerli canlı fiyat, sıfır yeni form paketi, üretim ve EX-G 0. Haftalık okuyucu beş canlı maçın günlük kaydını iki tekrarda okudu; gerçek yeni örnek 0. [Ortak kanıt arşivi](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/8dc35aa5/daily-operations/de2/20261210T203000)

- **2. Bundesliga üretim yöntemi kapanışı, 10 Aralık 16.31 TRT.** 93 benzersiz günlük belgede bilinen beş maç haricinde 22 DE2 fikstürü ve 83 hava alanı boş maç önü kaydı. Altı resmî sonuçlu maçta ortak hava örneği 0. %50 onaya hazır, %30 maç önü kanıtı eksik, %20 doğrulama verisi eksik. Yetkili kabul, yeni mühür ve eğitim 0. [Kapanış raporu](../records/batch-analysis/de2-production-method-close-20261210)

- **2. Bundesliga yöntem ve yetki kararı, 10 Aralık.** 20 pazar incelemeye hazır. Yetkili inceleme ve maç önü mühür 0. %50 ve %20 üretim yöntemi ve incelemeci ataması açık. Pichler kanıtı korundu, yeni resmî bağlam yok. [Karar dosyası](../records/batch-analysis/de2-round15-production-decision-20261210)

- **2. Bundesliga 20 pazar inceleme paketi, 10 Aralık.** Mevcut güvenilir bileşen girişi boş. Beş maçın 20 skoru, aynı kesim lig referansı ve form kaynakları hazır. Kiel–Hannover için yeni kulüp belgeleri kısmi. Beş hava kaydı stadyum ve başlangıçla doğrulandı, pazar etkisi onayı 0. Üretim mührü 0. [İnceleme paketi](../records/batch-analysis/de2-round15-review-packet-20261210)

- **2. Bundesliga %50 bileşen tekrarı, 10 Aralık.** Önceki mühürden beş maç ve 20 takım gücü hesabı bire bir üretildi. Pazar bazlı onay kaydı açık. On yeni takım haberinde kabul edilen bağlam yok. Beş stadyumun saatli hava adayı ölçüm denetiminden geçti, üretim incelemesi açık. %50, %30 ve %20 kabulü, üretim mührü ve eğitim örneği 0. [Rapor ve mühür](../records/batch-analysis/de2-round15-component-replay-20261210)

- **2. Bundesliga 15. hafta, 10 Aralık canlı kesimi.** Normal akışta 9 maç ve 36 pazar, 9/9 resmî fikstür teyidi. Beş maç canlı pencere içinde. Bu beş maçta iki taraflı bağlam ve üç üretim bileşeninin kabulü açık. Hedef form pencereleri için 184 yeni DFB–ESPN ham eşleşmesi ve 43 yeniden kullanım kaydı. Maç yükünde 12 ek tamamlanma gözlemi. Üretim mührü 0. Sonraki kontroller ve resmî skor sonrası tekilleştirme mevcut günlük göreve eklendi. [Bileşen raporu, kanıt ve mühür](../records/batch-analysis/de2-round15-components-20261210)

- **Sezon arşivi A/B denetimi, 10 Aralık 15.53 TRT.** 15 organizasyonda 1.529 arşiv maçı ve 74 doğrulanmış normal süre sonucu. Dört pazarın A ve B sayaçları her kapsamda 0/30. Zamanı kanıtlı tam ağırlıklı tarihsel kayıt çıkmadı. Arşiv sezonun tamamını temsil etmiyor. [Rapor, maç-pazar CSV ve SHA-256](../records/batch-analysis/ex-season-training-ab-20261210)

- **10 Aralık bağımsız canlı tekrar, 09.53 TRT.** 36 maç ve 144 pazar, 14 resmî çapraz fikstür teyidi. 15 maçta dört pazar; 21 maçta form açık. Önceki V1 araştırma yüzdeleri aynı. Kısa formda dört maç ve altı ≥%70 ham sinyal. 72 takım sorgusu, kabul edilmiş iki taraflı bağlam 0, fiyat kaydı 93. PASS 2, BLOCKED 142, V1 onayı ve EX FINAL 0. [Rapor ve mühür](../records/batch-analysis/ex-dec10-fresh-20261210)

- **🔵 24. madde, sonuç komutunda arşiv kimliği çelişkisi.** Lig kapsamı arşiv okumadan uygulanır. Çelişkili takip olayı dışarıda tutulur ve kalan maçlar işlenir. Gerçek 9 Aralık pilot paketi normal komuttan geçti ve iki maç bekliyor olarak gösterildi. 1009 test geçti. Cuma otomasyonunun ilk çıktısı ayrı doğrulanacak. [Mühürlü tekrar](../records/batch-analysis/ex-settlement-identity-repair-20261210)

- **Cuma planı ve üç aylık arşiv, 10 Aralık.** Mevcut haftalık görev Cuma yaklaşık 08.00 TRT ve günlük 2. Bundesliga EX-G görevi 20.30 TRT. 10 Eylül–9 Aralık arşivinde 89 benzersiz günlük dosya, 262 maç ve 25 resmî sonuç eşleşmesi. Uygun üretim skoru ve yeni eğitim örneği 0. İlk Cuma tetik kaydı bekleniyor. [Mühürlü denetim](../records/batch-analysis/ex-production-training-3months-20261210)

- **Çoklu fiyat alımı.** Açık pazarlar mevcut kaynaklardan sonra The Odds API üzerinden denenir. 10 Aralık dört aday maçın canlı tekrarında hedef dört eksik fiyat mevcut kaynaklardan doğrulanmadı. Yeni sağlayıcı için EX_ODDS_API_KEY ortam sırrı gerekiyor. [Alım sözleşmesi](EX_PRICE_FEEDS.md)

- **Maç önü bağlam sorgusu.** Canlı koşu maç başlamadan iki takım için eksik, ceza ve rotasyon haberlerini yeniden sorgular. Arşivde yalnız karar kesiminin delil izi tutulur. Haber keşfi onaylı oyuncu durumu sayılmaz. 10 Aralık fikstür kimlikleriyle kaynak denemesinde 36 maç, 72 güncel takım yanıtı, 0 ilgili haber sinyali ve 0 kabul edilmiş iki taraflı bağlam. [Kaynak denetimi](../records/batch-analysis/ex-context-discovery-20261210)

- **Lig geçişi araştırması.** Günlük komut önceki alt veya üst ligin ilgili saha performansını ayrı hesaplar. Son 5, son 10 ve güncel sezon yeni ligden gelir. Önceki sezon bileşeni eski ve yeni ligin gol ortalamalarıyla ölçeklenir. Kapsam Almanya 1–3, İngiltere 1–2 ve Hollanda 1–2. Cottbus’un altı DFB/OpenLigaDB deplasman sonucu arşivden okunur. Çıktı `division-transition-research.json` ve günlük SHA-256 mühründe. Üretim kararı için lig geçişi yöntemi bağımsız yükselme ve düşme örnekleriyle sınanmayı bekliyor.

- **UEFA bağımsız geçmiş form kabulü.** Çapraz eşleşmeler artık yalnız ham dosyaya bağlı güvenilir iki üretici incelemesi geçerse normal form kanıtına iletilir. Tek olayın dört pencere kullanımı, ortak üretici reddi ve makbuzun ikinci koşuda yeniden kullanımı regresyonla doğrulandı. Gerçek kabul 0. Açık koşul, kaynak çiftinin asıl üretici ve upstream incelemesi. [Uygulama ve paket](EX_CUP_FORM.md)

- **UEFA yerel form ek kaynak girişi.** Normal V1 günlük komutu eksik UEFA takımları için ESPN ve OpenFootball ham sezon paketlerini çapraz denetleyebilir. 1004 yerel test geçti. 10 Aralık açık 21 maç için yeni uygun kaynak çifti veya yeni mühür yok. Üretim köken kabulü değişmedi. [Paket biçimi](EX_CUP_FORM.md)

- **9–10 Aralık kısa form listeleri.** Normal günlük komutta 46 fikstür işlendi. 9 Aralık 9 yeni kısa form tahmini, 10 Aralık 15 yeniden kullanılan mühür. Ham ≥%70 sinyali sırasıyla 0 ve 6. Onaylı seçim 0. Ayrı araştırma paketini `--short-form-addition` ile taşı. 1003 test geçti. [Listeler ve mühür](../records/batch-analysis/ex-short-form-20261209-10)

- **Kısa form ileri testi.** Günlük V1 akışına ayrı SHORT-FORM-POISSON-V1 kolu eklendi. 10 Aralıkta 15 ortak maç, yeni kapsam 0, dört farklı maçta altı ham ≥%70 sinyali. Çevrimde 15 mühür tekrar kullanıldı. Doğrulanmış örnek ve onay 0. Sonraki çağrıda arşivi --addition ile taşı. [Protokol ve ilk mühür](../records/batch-analysis/ex-short-form-prospective-20261210)

- **10 Aralık form ek kaynağı.** OpenFootball Çekya 2026/27 arşivinde 71 skor satırı var ve son skor tarihi 20 Eylül. Üç hedef deplasman takımı için Sparta 5, Plzeň ve Jablonec dörder kaynak satırı bulundu. Güncel son maç dizisi, kesin kimlik bağlantısı ve önceki sezon kanıtı tamamlanmadığı için motor kabulü yok. Tahmin 15/36. [Ek denetim](../records/batch-analysis/ex-dec10-form-extra-20261209)

- **10 Aralık form açığı.** 21 maç ve 23 eksik takım toplu kontrol edildi. Omonia ve Pafos için 68 benzersiz önceki sezon olayı arşivlendi. Güncel yerel lig kaydı bulunmadı. Tam tahmin 15 → 15 ve EX FINAL 0. İlk girdi kimlikli Kıbrıs 2026/27 yerel normal süre sonuç paketi. [Denetim ve SHA-256](../records/batch-analysis/ex-dec10-form-recovery-20261209)

- **Araştırma yönleri, 10 Aralık fikstürü.** Normal günlük komut artık her maç için ALT/ÜST, KG YOK/VAR ve 1X2 yönünü ve ilk iki seçenek arasındaki farkı ayrı dışa aktarır. Mevcut mühürle tekrarda 15 V1 ve 21 genel lig referansı görüldü. 144 özgün pazar yüzdesi ve kararı korundu. 1001 test geçti. Kalan kapsam işi eksik takım form belgeleridir. [Karşılaştırma](../records/batch-analysis/ex-research-directions-20261210)

- **10 Aralık TRT günlük tahmini, 9 Aralık 16.34 kesimi.** 36 maç ve 144 pazar işlendi. 15 maçta 60 V1 olasılığı, bir maçta iki %70 üstü araştırma sinyali. Bu iki pazarın fiyatı ve üretim kanıtları açık. V1 onayı 0, EX FINAL 0. Sonraki geçerli kesimde yalnız değişen maç önü kanıtını işle. [Mühürlü rapor](../records/batch-analysis/ex-daily-recompute-20261210/RAPOR.md)

- **Tek EX-G otomatik akış, 9 Aralık 2026.** Mevcut `Automation_475e1448427081919e3fb3be8c769d6d` günlük 20.30 TRT kesiminde canlı pilot, günlük toplama, sonuç eşleme ve pazar bazlı takip için güncellendi. İlk tetik 9 Aralık 20.30 TRT. Ayrı pilot görevi duraklatıldı. Haftalık okuyucu gerçek günlük artefakt 14994407440 içindeki iki UCL araştırma kaydını 15002106794 haftalık fikstürüyle eşledi. de.2 üretim örneği henüz yok. [Mühürlü devir](../records/batch-analysis/de2-unified-automation-20261209)


- **V1 kapsam ve model kalitesi, 8 Aralık 2026 TRT.** 9 Aralık mühürlü tabloda UCL 7/9, La Liga 1/1, tek kesin %70 üstü PSV–Atlético ÜST %71,32. Araştırma amaçlı destek ligi düzeltmesi LASK ile UCL kapsamını 8/9'a çıkardı. 8 Aralık AEK ayrı doğrulandı. Slovan–Shakhtar yerel formu ve iki takım veri erişimi açık. Dokuz araştırma karşılaştırması maç önünde mühürlendi. Kanıtlı tarihsel test örneği 0. Yedi günlük varsayımlı UCL testinde 9 eş maç ve sonuçlar araştırma düzeyinde. 994 test geçti. Üretime geçiş yok. [Rapor ve SHA-256](../records/batch-analysis/v1-coverage-quality-20261208)
- **Sonraki adım.** 9 Aralık maçlarının doğrulanmış normal süre sonuçlarını araştırma mührüne bağla. Ortak maçlarda model kollarını ve fiyat kanıtı yeterliyse getiriyi ölç. Üretim kuralı ve eşik aynı.


- **Geçmiş üretim denetimi, 8 Aralık 2026 TRT.** `339c3cce` raporunun üç SHA-256 kaydı doğrulandı. 34 benzersiz günlük dosyada 20 ayrı 2. Bundesliga maçı ve 64 maç kesiti incelendi. Üretim ön kabulünden geçen skor ve yeni geçerli örnek 0. Dört pazarın her birinde eğitim 0/30 ve aday dondurulmadı. Başlama öncesi veri erişimi kanıtlanmış geriye dönük test kümesi oluşmadı. Yedi günlük kullanılabilirlik varsayımıyla yapılan test araştırma kapsamında kalır. [Mühürlü denetim](../records/batch-analysis/de2-historical-production-audit-20261208)
- **Devam.** Canlı pilot devir paketi korunur. 9 Aralık 20.30 TRT sonrası ilk yetkili koşuda güncel maç önü girdilerini işle. Pilot mühürlerini standart üretim eğitiminden ayrı tut. Eski taramayı yeni güvenilir kanıt olmadan tekrarlama.


- **Canlı pilot devir kontrolü, 8 Aralık 2026 TRT.** 42a0bc64 raporu, DFB paketi ve pilot arşivi yeniden doğrulandı. Yeni ağ alımı yapılmadı. Çalıştırma paketi 9 Aralık 20.30 TRT sonrası normal motor komutunu kullanır. İlk çıktı korunur ve tekrar koşusu UTC zaman damgalı yeni dizine yazılır. Pencere engeli ve ayrı tekrar yolu çevrimdışı sınandı. [Mühürlü devir ve yayın kapsamı](../records/batch-analysis/de2-live-pilot-handoff-20261208)
- **CANLI KOŞU HAZIR, OTOMATİK ÇALIŞTIRMA DOĞRULANMADI.** Görev kimliği ve ilk otomatik kesim teyit edilmedi. Yeni görev kurulmadı. `main` yayın onayı açık. İlk geçerli kontrol 9 Aralık 20.30 TRT. İlk kesimde eksik kalırsa 10 Aralık 20.30 TRT yeniden kontrol için ayrıldı. Bu saatler zamanlanmış görev kaydı değildir.


- **8 Aralık günlük tahmin, 14.00 TRT.** Standart akış, 15 organizasyon ve 30 UTC panosu. 10 planlı maç, 40 pazar, 32 araştırma değeri, 8 eski mühür, 0 yeni mühür. Kesin %70 üstü altı V1 pazarı, ilgili fiyat teyidi 0. V1 onayı 0, EX FINAL 0, PASS 1, BLOCKED 39. Kaynak ve karar izleri, ham pano ve özetler, iki takımın saha pencereleri SHA-256 ile arşivlendi. [Günlük rapor](../records/batch-analysis/ex-daily-20261208-trt)


- **Canlı pilot çalıştırma paketi, 8 Aralık 2026 TRT.** 73a1115d kuru prova mührü, 108 pilot olay, 16 pencere, 320 açık standart olay, DFB 15. hafta ve yerel motor yolları çevrimdışı doğrulandı. `run-live.sh --check` ön denetimi ağ isteği açmaz. Komut 9 Aralık 20.30 TRT ile 11 Aralık 20.30 TRT arasında normal `ex-final-run` girişini kullanır. Yeni çıktı `/workspace/scratch/ex-de2-live-20261211`. [Çalıştırma paketi](../records/batch-analysis/de2-live-pilot-launch-20261208)
- **CANLI KOŞU HAZIR, OTOMATİK ÇALIŞTIRMA DOĞRULANMADI.** Yetkili görev kimliği ve ilk otomatik kesim bulunamadı. Yeni zamanlama ve main yayını açık. Canlı mühür ve karar karşılaştırması pencere içinde yapılacak.


- **Normal girişte pilot kuru prova, 2026-12-08T13:48:00.063928+03:00.** `ex-final-run --de2-form-pilot` mühürlü form arşivini yalnız iki 2. Bundesliga fikstürü için aynı günlük veriye bağladı. 2/2 fikstür, 16/16 pilot penceresi, sekiz standart BLOCKED ve sekiz pilot WAITING_FOR_LIVE_WINDOW. Ana kuyruk 320, yeni üretim/pilot mührü ve sonuç 0. 993 yerel test geçti. [Rapor ve mühür](../records/batch-analysis/de2-pilot-connected-dry-20261208)
- **Açık kapılar.** 9 Aralık 20.30 TRT sonrası aynı komutla canlı kaynakları yenile. Pilot yalnız geçmiş form penceresini değiştirir. Maç düzeyindeki bağımsız alım/bağlam koşulları ve fiyat kuralları geçerli. Ortak eğitim dört pazarda 0/30, sicil boş. Gerçek otomatik günlük ve haftalık koşuların doğrulanması için `main` yayını ayrı onay bekliyor. Pilot üretim onayı ve kalibratör sicil onayı da ayrı.


- **Canlı pilot hazırlığı, 8 Aralık 2026 13.39 TRT.** Pilotun 108/108 olay ve 16/16 form penceresi mührü doğrulandı. Son standart rapor devralındı, canlı ön kontrolde 2/2 resmî fikstür korundu, sekiz pazar BLOCKED ve form kuyruğu 320. Yeni sonuç, pilot veya üretim mührü 0. SICİL boş, dört pazarın her birinde ortak eğitim 0/30. GitHub'da iki iş akışı için zamanlanmış koşu bulunmadı. Önceki elle çalıştırmalar ayrı kaydedildi. [Mühürlü hazırlık raporu](../records/batch-analysis/de2-live-pilot-readiness-20261208)
- **Sonraki koşu.** 9 Aralık 20.30 TRT sonrası iki maçta aynı güncel bağlam, fiyat ve model girdileriyle standart ve pilotu yan yana değerlendir. Mühürlü hazırlık klasörünü `--resume-report` ile devral. Pilotun üretime alınması ve `main` yayını ayrı onay bekliyor.


- **DFB + ESPN form pilotu, 2026-12-08T13:33:53.122787+03:00.** 39 DFB ham belgesi ve 108 ESPN ham maçı olay bazında çözümlendi. Üç ESPN belgesi yeniden kullanıldı, 105 eksik belge alındı. Standart 0/108 ve 0/16 pencere, pilot 108/108 ve 16/16 pencere. İki maçta sekiz pazarın geçmiş form katmanı pilotta tamamlandı. 48 saat penceresi henüz açılmadığından canlı karar provası ve pilot üretim mührü yapılmadı. Ana standart kuyruk 320 olay. Çevrimdışı tekrar aynı çıktıyı verdi. 992 test geçti. [Pilot raporu ve mühür](../records/batch-analysis/de2-dfb-espn-form-pilot-20261208)
- **Sıradaki adım.** 9 Aralık 20.30 TRT sonrası standart ve pilot maç önü koşusu aynı bağlam, fiyat ve model girdileriyle değerlendirilecek. Pilot araştırma kapsamında. Üretim kabulü değişikliği ayrı onay bekliyor.


- **Bağımsız kaynak alternatifleri, 8 Aralık 2026 13.26 TRT.** İki sezondan üç ESPN ham kaydında maç kimliği, takım yönü, UTC saati ve normal süre skoru DFB ile eşleşti. Özgün üretici ve bağımsız dağıtım zinciri belgelenemedi. Standart kabul 0/3. XScores, SV Elversberg ve iki lisanslı sağlayıcının kamu sayfasına bağlantı geçidi 403 döndürdü. OpenLigaDB ve Football-Data önceki denetimden devralındı. Yetkili sağlayıcı talebi taslağı hazırlandı ve gönderilmedi. [Mühürlü rapor, ham arşiv ve talep](../records/batch-analysis/ex-final-source-alternatives-20261208)
- **Üretim durumu.** İki fikstür teyitli, sekiz pazar BLOCKED. 108 öncelikli olay ve 16 form penceresinde standart kabul tamamlanmadı. Ana kuyruk 320. Yeni üretim mührü, EX-G, resmî eşleşme ve EX FINAL 0. Ortak eğitim dört pazarda ayrı ayrı 0/30. 9 Aralık 20.30 TRT sonrası canlı bağlam ve pazar fiyatları tekrar kontrol edilir. Kaynak kökeni belgesi veya yetkili örnek geldiğinde bu mühürden devam edilir.


- **İkinci kaynak denetimi, 8 Aralık 2026 10.06 TRT.** Football-Data CSV örneğinde üç skor DFB ile eşleşti. Football-Data tam zaman skorları için XScores'u gösteriyor. XScores'un asıl üreticisi, DFB'den bağımsız dağıtım zinciri, kaynak maç ve takım kimlikleri ile UTC başlangıç yorumu belgelenemedi. Mevcut kabul hattı üç örneği de BLOCKED döndürdü. OpenLigaDB sonuç ve kaynak açıklaması isteklerinden kullanılabilir belge alınamadı. Toplu üretim form kabulü 0. [Mühürlü koşu ve aday incelemesi](../records/batch-analysis/ex-final-source-review-20261208)
- **Sonraki kontrol.** İki fikstür teyitli, sekiz pazar BLOCKED ve 320 form olayı açık. Yeni resmî sonuç eşleşmesi, üretim mührü, EX-G ve EX FINAL 0. Ortak eğitim dört pazarın her birinde 0/30. 9 Aralık 20.30 TRT sonrası son raporu devralarak iki takımın bağlamını ve fiyatları kontrol et. Form için ham normal süre skoru, UTC başlangıcı, takım yönü ve üretici zincirini belgeleyen yetkili bağımsız paket gerekiyor. Varsayılan dala yayın onayı ve gerçek otomatik koşular açık.


- **Form kökeni incelemesi, 8 Aralık 2026 10.03 TRT.** `--form-research-archive` ile 39 ham DFB belgesi ve araştırma raporu SHA-256 doğrulandı. 108 araştırma kaydı mevcut üretim kabul izine ve form pencerelerine bağlandı. İncelenmiş bağımsız ham kaynak çifti eksik olduğundan 108'i de BLOCKED ve yeni standart form kabulü 0. Toplam 320 olay korundu, iki fikstür teyitli, sekiz BLOCKED, üretim mührü ve EX FINAL 0. Dört pazarda ortak üretim eğitimi 0/30. 991 test geçti. [Mühürlü rapor](../records/batch-analysis/ex-final-form-lineage-20261208)
- **Sonraki kontrol.** Yetkili ikinci kaynak için özgün üretici ve dağıtım zinciri, ham normal süre sonucu, UTC başlangıç, takım yönü, URL, gözlem zamanı ve belge SHA-256 gerekir. 9 Aralık 20.30 TRT'de canlı pencere açılır. Haftalık arşivdeki dokuz sonuç karşılaştırması araştırma tekrarından geliyor. Yeni üretim sonuç paketi yok. Otomatik koşu ve varsayılan dala yayın onayı açık.


- **DFB 15. hafta teyidi, 8 Aralık 2026 09.48 TRT.** `8d91fa35` ham HTML ve manifest SHA-256 doğrulandı. Açık paket parametresiyle 96 saat tarandı. Normal giriş de depodaki DFB paketlerini otomatik okuyarak aynı iki maçı doğruladı. Magdeburg–Nürnberg 401885024↔2419473, Arminia Bielefeld–Kaiserslautern 401885025↔2419472. İki eşleşmede takım yönü ve başlama 17.30 UTC. Her iki koşuda 320 benzersiz form olayı, sekiz BLOCKED, 0 yeni üretim mührü, 0 EX-G ve 0 FINAL. 990 test geçti. [Mühürlü koşular](../records/batch-analysis/ex-final-dfb-verified-20261208)
- **Sonraki kontrol 9 Aralık 20.30 TRT.** Bağımsız form ve iki taraflı bağlam açık. Canlı pencerede MS1/MS2, 2.5 ÜST ve KG VAR fiyatlarını mevcut kabulden geçir. Dört pazarın üretim eğitimi 0/30, aday dondurulmadı. Gerçek otomatik koşu ve sicil onayı açık. `main` yayın onayı bekleniyor.


- **DFB aktarım kontrolü, 2026-12-08T09:42:39.826072+03:00.** Normal `ex-final-run` komutu belirtilen paketi `--official-calendar-package` ile aldı. Paket dizininde `fixtures.json` bulunamadı ve arşiv ZIP'i de mevcut değil. Kanıt toplama tamamlandı, koşu PARTIAL ve çıkış kodu 1. Fikstür teyidi 0/2, sekiz BLOCKED, 320 form olayı tekilleştirildi. Dört pazarda eğitim 0/30. Yeni üretim mührü, EX-G ve FINAL 0. Paket hatası artık üst düzey rapora yansıyor. 990 test geçti. [Koşu ve mühür](../records/batch-analysis/ex-final-dfb-transfer-20261208)
- **Sonraki işlem.** Ham `dfb.html` ve `fixtures.json` dosyalarını yetkili arşivden birlikte aktar. Canlı bağlam ve fiyat kontrolü 9 Aralık 20.30 TRT'de açılır. Otomatik günlük ve haftalık koşu bulunmadı ve `main` yayın onayı açık.


- **Toplu koşu, 8 Aralık 2026 09.38 TRT.** Mühürlü önceki rapordan 320 açık form olayı devralındı. 96 saat taramasında iki maç ve sekiz BLOCKED pazar çıktı. Form kuyruğu 320, resmî fikstür kabulü, yeni üretim mührü ve EX FINAL 0. Her pazarda ortak eğitim 0/30. 990 yerel test geçti. [Koşu ve mühür](../records/batch-analysis/ex-final-bulk-20261208T063856Z)
- **Paket ve zamanlama.** `/workspace/work/de2-pilot` ve `/workspace/work/dfb-15-hafta.zip` bu çalışma alanında yok. DFB ham belgesi tekrar indirilmedi. Bir sonraki canlı kontrol 9 Aralık 20.30 TRT. Mevcut günlük iş akışında zamanlanmış matris bugün ve sonraki iki UTC panosunu, arşivli DFB paketleriyle birlikte işleyecek şekilde uygulama dalında hazır. Haftalık Salı 09.37 TRT ayarı korunuyor. Varsayılan dala yayın ve gerçek otomatik koşular açık.


- **Sürdürme provası, 8 Aralık 2026 09.33 TRT.** `ex-final-run --resume-report records/batch-analysis/ex-final-dec11-worklist-20261208` önceki raporun SHA-256 özetini ve lig kapsamını doğruladı. 320 açık form olayı taşındı ve tekrar koşusunda da 320 benzersiz olay kaldı. 11 Aralık iki maçta sekiz BLOCKED, yeni bağımsız form kabulü, üretim mührü, EX-G ve FINAL 0. Dört üretim pazarı 0/30. 990 test geçti. [Sürdürme raporu ve mühür](../records/batch-analysis/ex-final-dec11-resumed-20261208)
- **Açık işler.** Sağlandığı belirtilen DFB 15. hafta ham belge ve manifesti yerel çalışma alanında bulunamadı. Bilinen DFB olay kimlikleri 2419473 ve 2419472 inceleme girdileridir. 15. hafta sayfası tekrar indirilmedi. İlk canlı pencere 9 Aralık 20.30 TRT, takip koşusu 10 Aralık. Aynı günlük ve haftalık iş akışlarında zamanlanmış koşu bulunmadı. Varsayılan dala yayın onayı bekleniyor ve ikinci görev oluşturulmadı.


- **11 Aralık üretim hazırlığı, 8 Aralık 2026.** DFB 15. hafta ham URL'si 403 döndürdü. Mühürlü 14. hafta 4–6 Aralık kapsamındadır. Magdeburg–Nürnberg (401885024) ve Arminia–Kaiserslautern (401885025) ESPN kimlikleri, takım yönü ve 17.30 UTC başlangıcı mevcut. İkisi için resmî çapraz teyit açık. `c9d3d78` ile 287 arşiv ve 108 canlı form ihtiyacı, 75 ortak olay tekilleştirilerek 320 olaylık kuyruğa bağlandı. Yeni bağımsız kabul, üretim mührü, EX-G ve EX FINAL 0. Sekiz pazar BLOCKED. 989 test geçti. [Rapor ve mühür](../records/batch-analysis/ex-final-dec11-worklist-20261208)
- **Gerçek elle başlatılmış GitHub koşuları.** Günlük 48001904712 ve haftalık 48001900695 başarıyla tamamlandı. Koruma koşuları üç paketi `61f5955e` kanıt arşivine yazdı. Rapor özetlerinin SHA-256 değerleri doğrulandı. Haftalık paket 105/105 pano ve sezonu 2026 olan dokuz 2. Bundesliga maçı içeriyor. Sonuç paketinde 2. Bundesliga için resmî kabul 0. Dört üretim eğitim sayacı 0/30. Varsayılan dalda mevcut EX FINAL iş akışları bulunmadığından zamanlanmış çalışma DOĞRULANMADI.
- **Sıradaki işlem.** Yetkili ham DFB 15. hafta paketi gelirse `--official-calendar-package` ile ekle. 9 Aralık 20.30 TRT sonrası iki maçın bağımsız form, iki taraflı bağlam ve doğru çizgi fiyat kanıtını kontrol et. Zamanlama için mevcut günlük ve haftalık iş akışlarının varsayılan dala alınması onay bekliyor.


- **Üretim hazırlığı, 8 Aralık 2026 09.19 TRT.** `20cc223d` lig/pazar hazırlık raporunu, `29f0356` haftalık Almanya sezon aktarımını ekledi. DFB 14. hafta paketi normal canlı komutta doğrulandı ve dokuz arşiv fikstürü ayrıştırıldı. 11 Aralık'ın iki fikstürü farklı haftaya ait ve açık. İki aynı arşiv girişi dokuz maç ve 36 pazar olarak tekilleşti. 105 haftalık pano çevrimdışı tekrarlandı ve dokuz 2. Bundesliga kaydının sezonu 2026 olarak çıktı. Sonuç teyidi, üretim mührü, EX-G ve FINAL artışı 0. 988 yerel test geçti. [Raporlar ve mühür](../records/batch-analysis/ex-final-readiness-20261208)
- **Zamanlama.** Mevcut Salı denetimi uygulama dalında 09.37 TRT için hazırlandı. Prospective ve haftalık iş akışlarının zamanlanmış çalışması gözlenmedi. GitHub varsayılan dalında bu iki iş akışı bulunmuyor. Eski veri alımının zamanlanmış çalışması 47995392851 başarılı. İkinci görev oluşturulmadı ve main değiştirilmedi.
- **Sıradaki işlem.** 9 Aralık 20.30 TRT sonrası iki canlı maçta güncel resmî fikstür, kökeni belgeli bağımsız form sonuçları, iki taraflı tarihli bağlam ve doğru pazar çizgisini kabul hattından geçir. Bu kapsamdaki dört pazarda üretim eğitimi 0/30. Dondurulmuş aday, bağımsız test, tamamlanmış test haftası ve sicil onayı yok.


- **EX FINAL toplu komutları, 8 Aralık 2026 09.11 TRT.** `4affb48` ile canlı `./ex-final-run --cache CACHE --historical-facts FACTS --output RUN` ve arşiv `./ex-final-batch SEALED_EXPORT --output RUN` çalışıyor. İlk kapsam `de.2`. TRT tarih aralığı `--from-trt` ve `--through-trt` ile verilir. `--league all` kayıtlı organizasyonları, `--packs` ve `--settlement-archive` mevcut sonuç eşleştirme yolunu açar. Çıkış dizini yeni olmalıdır.
- **Doğrulama.** 987 yerel test geçti. 8–9 Aralık'ta canlı kapsam 0. 11 Aralık için iki canlı araştırma fikstürü ve sekiz BLOCKED pazar. Arşivde dokuz fikstür, 36 BLOCKED pazar, 287 benzersiz form olayı. Arşiv sonuç eşleştirmesinde pazar başına 0/30 geçerli ortak eğitim örneği. Test adayı dondurulmadı. Yeni üretim mührü, kalibratör ve FINAL 0. [Canlı](../records/batch-analysis/ex-final-20261208/live/report.json) · [Arşiv](../records/batch-analysis/ex-final-20261208/batch/report.json)
- **Sıradaki işlem.** Magdeburg–Nürnberg ve Arminia–Kaiserslautern için 9 Aralık 20.30 TRT sonrası canlı kanıt penceresi açılır. Aynı maç kimliğine bağlı, üretici kökeni belgeli bağımsız sonuç belgesi ve her iki takımın zaman damgalı bağlam paketi geldiğinde ortak kabulü yeniden çalıştır. Ağırlıklar, %70, 1,19 PASS ve mevcut üretim kuralları geçerli.


- **8–9 Aralık fiyat ve sonuç farkı.** 6 Aralık 11.16 TRT, 45 pano, 20 fikstür, dört pazarı tamamlanan 16 maç. Sekiz yeni V1 mühür ve sekiz özgün mühür korundu. İlk adaylardan tam %70 olan bir Saha-5 satırı dışarıda. Üç 2.5 ÜST ve üç KG VAR eski adayının geçerli fiyatı yok. Güncel kesin >%70 sayısı yedi. V1 ve EX FINAL 0. [Fiyat, maç ve seçim tabloları](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/c934cfdba0d799be46bbf9c372b9a5753da2d755/records/batch-analysis/v1-dec08-09-price-result-update-20261206)
- **Sonuç.** 42 normal süre kaydı birer kez alındı, resmî hatlar 403 döndürdüğü için geçici. V1 resmî doğrulanmış toplam 1, pazar başına eğitim 1/30, bağımsız test 0. 985 test geçti. Sıradaki iş yalnız yeni geçerli fiyat, form veya resmî sonuç kanıtını kabul etmek.

- **Tek canlı tarih sorgusu.** `ebc940c8` ile `daily-v1` varsayılan bugün ve yarın TRT tarihlerini tarar. `--from-trt YYYY-MM-DD --through-trt YYYY-MM-DD` aralığı dahildir. İlk gerçek 8–9 Aralık koşusunda 7 V1 ve 1 Saha-5 mühürlendi, tekrar koşusunda 8 mühür yeniden kullanıldı ve yeni mühür 0. 45 pano okundu. Tam tabloda 20 fikstür, pencere içinde 10, dört pazarı tamamlanan 8. V1 ortak eğitim 1/30, FINAL ve V1 onayı 0. 985 test geçti. [Arşiv ve üç çıktı](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/46524c7227940f64ffa68b48450a8b8b8b295b2e/records/batch-analysis/v1-live-date-query-20261205)
- **Sonraki işlem.** Önceki koşuyu `--addition` ile ver. Tekrar için aynı panolar `--use-capture` ile kullanılabilir. Yeni ham resmî skor belgeleri veya bağımsız form paketi gelirse mevcut kabulden geçir. Zamanlama etkinleştirilmedi.

- **Fiyat ve likiditeden bağımsız V1 araştırma ölçümü.** `b50af042` ile 2. Bundesliga aday sonuç kapsamı her pazarda dört özgün V1 örneği verdi, standart kapsam sıfır. Hiçbir ham yüzde %70'i aşmadı ve özgün lig referansı çiftleri sıfır. Aynı girdilerle tekrar çıktı bire bir aynı. V1 seçim ve EX FINAL koşulları korunur. 983 test başarılı. [Metrikler ve denetim mührü](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/6d82b248001d406cea7f5a74c8639af7eb6f135f/records/batch-analysis/v1-probability-performance-20261205)

- **Normal süre sonuç kuralı araştırması.** `01201bf4`, 90 bitmiş V1 maçında arşivdeki DFB 13. hafta özgün paketiyle 4 yeni resmî sonuç etiketini özgün mühürlü V1 ile eşleştirdi. İki ESPN gözleminde skor/kimlik çelişkisi 0. Ortak lig referansı 0, likidite kanıtı 0. Standart kabul yeni skor 0. Araştırma karşılaştırması ürün kararına aktarılmadı, lig referansı deneyi bu parti için kapandı. 982 test geçti. [Lig/tarih tablosu, olay izi ve mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/a92470620ef5b9482755ce8d878acdf8a54fff18/records/batch-analysis/v1-official-result-candidate-20261205)

- **157 V1 olayının fark denetimi.** 156 açık kayıtta 90 ESPN normal süre finali resmî paket teyidi bekliyor, 64 tamamlanmadı ve 2 paket kimliği çözülemedi. Ertelenmiş olarak doğrulanan kayıt 0. Lig referansı mühürlü açık 41 maçtan 3'ü bitmiş. Yeni kabul ve tahmin hesabı 0. V1 eğitim pazar başına 1/30, bağımsız test 0.
- **Araştırma kuralı sürüm 1.** 115 eksik referanstan 81'i dondurulmuş yöntemin öncesinde, 34'ü 30 lig örneği altında. Yeniden kurulan referans 0. Üretim incelemesi öncesi ayrı tutulur. [Durum ve kural karşılaştırması](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/486f6f1d7b9949196cfd7eec8209cdec428ac2b5/records/batch-analysis/v1-open-scores-and-reference-review-20261205)

- **Tam erişilebilir arşiv eşleştirmesi.** 5 Aralık 09.31 TRT, 70 tahmin paketi ve dört ayrı mühürlü tahmin raporu, 41 skor paketi ve bir Saha-5 dondurma paketi incelendi. 157 benzersiz V1 maçına karşı pazar başına ortak skor/lig referansı örneği 1/30, bağımsız V1 test 0, standart ağırlıklı örnek 0. 156 maçın doğrulanmış sonucu yok ve 115 maçta aynı kesim lig referansı yok. Bu kümeler örtüşür. GitHub'daki 149 ek paketin içeriği bu kapsamda açılamadı. İlk gerekli adım yetkili arşiv ZIP erişimi veya ham, doğrulanabilir sonuç. Fikstür ve tahmin tekrarı yok. [Rapor, envanter ve mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/fbb6ddb6b77a64a6da2d78fca54e1d396ea1c344/records/batch-analysis/v1-full-archive-reconciliation-20261205)

- **Yalnız fark kontrolü.** 5 Aralık 09.26 TRT'de 15 organizasyonun 45 tarih panosu kontrol edildi. 6–7 Aralık'taki 49 uygun fikstürün kimliği, takım yönü ve başlama zamanı önceki mühürlerle eşleşti. Yeni, kalkmış veya değişmiş fikstür 0. Tahmin yeniden hesabı 0. Mevcut sonuç alımı tek doğrulanmış maçı ve dört pazarı tekrar saymadan bağladı. 11 resmî teyit bekliyor, eğitim pazar başına 1/30. Yeni üretim mührü, V1 onayı, EX FINAL 0. Zamanlama etkin değil. [Fark denetimi ve mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/bb9f92448ba6fd7d67ffaaeac9507f344753e698/records/batch-analysis/v1-delta-only-20261205)

- **Birleşik günlük V1 koşusu.** `06ff7b22` tahminleri mühürledikten sonra sonuç alımı ve iki ayrı onay dışa aktarımını çalıştırır. 6–7 Aralık'ta 49 maç, 196 pazar, tamamı önceki mühürden. 13 ham ≥%70 sinyali, fiyatı bulunan PASS dışı 4 sinyal, V1 onayı ve EX FINAL 0. Çevrimdışı tekrar aynı tablolara ve 1 doğrulanmış V1 maçına ulaştı. 981 test geçti. Zamanlama için yeni canlı tahmin mührü bekleniyor. [Koşu ve liste](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/894a2389b0498ca2609e6e3dcbb534886f8c6c75/records/batch-analysis/v1-daily-rollout-20261205)
- **Kalan adım.** Sonuç alımında 11 maç için resmî ham belge erişimi açık. Hedefli yeni adreslerde ham alım 403 verdi. Pazar başına lig referansıyla ortak eğitim sayısı 1, açık 29. Dondurma sonrası 100 bağımsız örnek ve sekiz tamamlanmış TRT haftası gerekli.

- **V1 günlük uygulama.** `5916f810` ayrı uygulama dalında. `093e6ab2` ham sonuç paketi yeniden sorgulanmadan okundu. Telstar–Groningen 1–1, pazar başına 1 doğrulanmış V1 ve lig referansı örneği. İkinci koşuda 81 maç kaydı yeniden kullanıldı, listeler aynı kaldı. 980 test geçti. [Tablolar ve mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/26665e36363d04a2c1364acd4d6415018a53d5f3/records/batch-analysis/v1-daily-application-20261205)
- **Tek komut.** `python run_ex_prospective_pipeline.py daily-v1 ORIGINAL SETTLEMENT_PACKS OUTPUT CACHE FACTS --addition DELTA` mevcut sonuçları bağlar, sonraki iki TRT tarihi için normal günlük motoru çalıştırır ve özgün tahminleri korur. Gerektiğinde `--domestic-packs`, `--weekly-scoreboards`, `--official-calendar-package` ve erişim incelemesinden sonra `--auto-official` sağlanabilir. 6–7 Aralık canlı fikstürü 49 maç ve 196 pazar, tamamı mevcut mühürden. Zamanlama etkin değil.
- **Kalan kabul.** Pazar başına 29 ortak eğitim örneği, dondurma sonrası 100 bağımsız örnek ve sekiz TRT haftası eksik. 5–6 Aralık araştırma tablosunda 324 pazar, ≥%70 sinyal 32, fiyat ve PASS sonrası 6 araştırma sinyali, V1 onayı ve EX FINAL 0. Tur‑2, üretim yeniden hesabı yokken bunu ayrı gösterir. Bağımsız form paketi için kabul edilebilir yeni kaynak yok.

- **V1 sonuç alım bağlantısı.** `run_ex_prospective_pipeline.py settle-v1 ORIGINAL SETTLEMENT_PACKS --addition DELTA --auto-official` özgün V1 mühürlerinden benzersiz maçları çıkarır, mevcut bağımsız doğrulanmış sonuçları tekrar kullanır ve yalnız süresi gelen maçları standart sonuç alımına yollar. Yetkili inceleme dosyası için `--official FILE` kullanılabilir. Yeni resmî teyitli sonuçlar `SETTLEMENT_PACKS` altında V1 onay akışının okuyabildiği ayrı sonuç paketi olarak yazılır.
- **İlk kontrol.** 4 Aralık 17.55 TRT'de 76 V1 maçı beklemede, sonuç isteği 0. İlk maç Galatasaray–Çaykur Rizespor 20.00 TRT. En erken 21.30 TRT'de skor incelemesi açılır. Otomatik zamanlama etkinleştirilmedi. Yeni kabul oluştuğunda günlük V1 onay komutunu aynı sonuç arşiviyle çalıştır.

- **V1 bağımsız seçim kabulü.** `689ad3fd` üzerine `15c07250`. `two-day-research` komutunda `--v1-original-batch`, `--v1-addition` ve `--v1-settlements` ile çalışır. `cb453c46` ve `1929cb37` mühürlerinden 76 benzersiz V1 maç önü kaydı, pazar başına 76. Doğrulanmış skor eşleşmesi 0. İlk aşama için pazar başına 30 ortak eğitim örneği, dondurma sonrası en az 100 ortak bağımsız örnek ve sekiz tamamlanmış TRT haftası gerekiyor. V1 onaylı seçim 0, EX FINAL 0. 977 test geçti. [Ayrı listeler, rapor ve mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/3434e27ebe5c59c40dee086574bbb96789b7b0c4/records/batch-analysis/performance-v1-approval-20261204)
- **Sıradaki adım.** Resmî normal süre skorları mevcut sonuç doğrulama akışından geçince aynı arşivleri yeniden eşleştir. Yeterli eğitim oluşursa katsayıyı bağımsız kayıtların tahmininden önce dondur. Model ve üretim kuralları korunur.

- **TRT iki günlük araştırma raporu.** `ceacb087` ile `run_ex_prospective_pipeline.py two-day-research BASE BOARDS OUTPUT now` sonraki iki TRT takvim gününü mühürlü araştırma girdisinden seçer. `OUTPUT` mevcut kaynak manifestini (`sources.json`) ve ham ESPN dosyalarını (`raw/`) içerir. Önceki rapor, form ve resmî dosyalar ilgili seçeneklerle sağlanır. Canlı yeni fikstür toplama için mevcut günlük yakalama girişi kullanılır. Zamanlama yapılandırılmadı.
- **Sonuç.** 5–6 Aralık 81 maç ve 324 pazar hesapları korundu. Dokuz mevcut DFB kabulünden yedisi kapsam içindeydi. Üretime yeni fikstür kabulü 0. Dört KNVB adayında resmî olay ID eksik. DFB 13. hafta paketindeki dokuz olaydan hiçbirinin kullanılan pencereye kesin olay kimliği bağı yoktu. Bir sonraki koşu yalnız yeni kanıtla ilerler. İkinci koşu 81 kayıt yeniden kullanıldı, 975 test geçti. [Rapor ve mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/178e034f2302b446a0f4a4a0fdd3efc8ac528430/records/batch-analysis/two-day-trt-research-20261204)

- **DFB günlük fikstür kabulü.** `ba095fb2` ayrı araştırma dalında `548dd63c` ham HTML paketini normal günlük komuta `--official-calendar-package` ile bağladı. 4 Aralık 17.29.03 TRT kesiminde pilotun beşi dahil dokuz olay eşleşti. 36 pazarın özgün yüzdeleri korundu, ikinci çevrimdışı koşuda dokuz karar yeniden kullanıldı. Üretim girdileri tamamlanan maç, yeni üretim skoru mührü ve FINAL sıfır. 973 test başarılı. [Denetim ve mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/0cbb8a7335fa43a4e2b831f9ff0a9c61356ce708/records/batch-analysis/dfb-daily-intake-matchday14-20261204)
- **Bekleyen kanıt.** Dokuz maçın bağımsız form kaynakları, iki takımın tarihli bağlamı ve pazar bazındaki onaylı ağırlıklı girdileri bekleniyor. Diğer ligler mevcut kaynak incelemelerini kullanır. Yeni ham paket sağlayacak lig için kaynak ve kimlik eşlemesi denetlenir. DFB belgesini yeniden indirme.

- **2. Bundesliga 2.5 ÜST üretim pilotu.** `9f3f502c` partisine dayanarak canlı pencere ve tam araştırma modeli bulunan beş fiyatlı maç seçildi. Form bağlantılarında 236 benzersiz geçmiş olay, standart kayıtlı bağımsız form incelemesi 0. Üretime uygun maç, yeni üretim skoru mührü, kalibrasyon örneği ve FINAL 0. [Tekrar kullanılabilir pilot denetimi ve mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/5d4efb1098f06541c20e20182993aa37728da1b7/records/batch-analysis/de2-over25-production-pilot-20261204)
- **Sıradaki somut girdi.** Karlsruher–Holstein Kiel (ESPN `401885032`) için DFB 14. hafta ham resmî fikstür kaydı ya da aynı kimlik ve başlangıcı kanıtlayan özgün kulüp kaydı. 5 Aralık 13.00 CET başlangıcı kulüp yayınlarında görüldü. Ham alım engeli giderilince belgeyi aynı beş maçla tek seferde eşleştir. Bağımsız form, iki taraflı bağlam ve üç üretim bileşenini standart hat üzerinden değerlendir. Mevcut sonuç eşleştiricisini ve özgün mühürleri koru.

- **5–6 Aralık karar yolları.** `6df03868` ile normal günlük seçimde araştırma yayını, kalibrasyon öncesi üretim uygunluğu ve FINAL ayrı gösterilir. `run_ex_prospective_pipeline.py review-sealed-research` ile 149aed5b kanıt kesiminde 81 maç ve 324 yayınlanabilir araştırma pazarı doğrulandı. Mühürlü yüzdelerde değişiklik 0. Yüksek sinyal 32, standart PASS 3, BLOCKED 321, gerçek üretim skoru, kalibrasyon örneği ve FINAL 0. İkinci koşuda 81 kayıt yeniden kullanıldı. [Rapor ve SHA-256 özeti](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/9f3f502cc535d0b7473da91d9b4427b42f965770/records/batch-analysis/prematch-decision-path-20261204)
- **Sıradaki adım.** B deneyi için yetkili ve veri kökeni belgeli lig/sezon sonuç dosyası ile bağımsız örneklem kaynağı bekleniyor. Bu uygulamada B kabulü ve yeni tam pencere 0. Maç önü üretim girdileri ve bağımsız kalibrasyon koşulları aynı kurallarla aranır.

- **5–6 Aralık maç önü kanıt denetimi.** 4 Aralık 17.04.39 TRT kesiminde 81 maç ve 324 pazar işlendi. 57 V1, 24 Saha-5. ESPN kimliği 81 maçta eşleşti, 198 fiyat gözlemi mevcut pazar denetiminden geçti, 3 PASS ve 321 BLOCKED. Onaylı EX-G ve EX FINAL 0. Maç önü oyuncu haberleri ayrı saklandı. Geçerli yeni model girdisi oluşmadığı için 324 mühürlü yüzde aynen kullanıldı. [Tablo, kaynaklar ve mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/149aed5b0f77d3acfe9fccc8febcd3cb986ac0c7/records/batch-analysis/prematch-evidence-review-20261204T140439Z)
- **Sonraki haftanın akışı.** Yeni mühürlü fikstür ve kanıt özetleriyle `research/prematch_evidence_review.py` aracını çalıştır. `--previous` ile aynı özet, gözlem ve pencere durumundaki kararları yeniden kullan. Yeni kadro haberini zaman ve kimlik doğrulamasıyla değerlendir. Oyuncu etkisi için onaylı hesap yoksa araştırma yüzdesini değiştirme. Mevcut üretim kapıları geçerli.

- **PERFORMANCE-V1 kapsam tamamlaması, 4 Aralık 2026.** `416b48cf` sonrası, 105 maçın 46 eksik form kaydı işlendi. Arşivden 954 benzersiz ek yerel lig olayı kullanıldı. 17 maç tam V1, 29 maç Saha-5. Toplam 76 V1 ve 29 Saha-5. İki öncelikli ligde 17 V1 ve 5 Saha-5. Yeni kayıtların mührü 16.54.09 TRT. [Tam tablo, adaylar ve mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/1929cb37c48efc0b24bfd3a0a86ee191587b3d4b/records/batch-analysis/performance-v1-form-delta-20261204T135409Z)
- **Sıradaki adım.** İlk 42 eş V1 ve lig referansı maçını kendi özgün mühründe ölç. Kapsam ekinin V1 ve Saha-5 kayıtlarını ayrı izleyerek normal süre skorları resmî olarak doğrulandığında eşleştir. Üretim EX FINAL bu araştırma ekinden yayımlanmadı.

- **PERFORMANCE-V1 ileri testi, 4 Aralık 2026.** Mühür 16.48.10 TRT. 15 organizasyonda 75 fikstür tahtası, 105 maç, 420 pazar satırı. V1 59 maçta, dondurulmuş lig referansı 57 maçta, her ikisi 42 maçta dört pazarı tamamladı. ≥%70 sinyal V1 için 18, referans için 9. Doğrulanmış sonuç 0. Araştırma ayarları `(0, 0.5, 0, 1)`, lig referansı önceki araştırmanın 244 maçlık eğitim bölümüne sabit. [Parti ve mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/cb453c46/records/batch-analysis/performance-v1-forward-20261204T134810Z)
- **Sıradaki adım.** Yeni normal süre skorlarını mevcut resmî settlement akışından geçir ve `research/performance_v1_forward_settlement.py` ile aynı mühürlü partiyi ölç. Sonuçları olay kimliğiyle bir kez değerlendir. Üretim kararını araştırma olasılığından çıkarma.

- **Son çalışma, 4 Aralık 2026 TRT.** `298478df` sonrasında, mevcut 6.670 nihai skorla geriye dönük PERFORMANCE-V1 araştırması tamamlandı. Kronolojik eğitim, doğrulama ve ortak bağımsız test 244/117/123 maç. Dört pazarda iki hata ölçütü de lig referansından düşük kaldı. Son yedi gündeki bitişleri form girdisinden çıkaran ve ayarları sadece erken dilimlerde yeniden seçen kontrol kararı değiştirmedi. Test sonuçları yayın zamanını veya tarihsel skor sürümünü kanıtlamaz. Üretim kalibrasyonu örneği 0. [Rapor](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/55cd40e016b7e5cd8db7678c2286885a11439c6e/records/historical-facts/retrospective-final-score-test-20261204T134245Z/report.json) · [Araştırma dosyalarının SHA-256 özeti](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/55cd40e016b7e5cd8db7678c2286885a11439c6e/records/historical-facts/retrospective-final-score-test-20261204T134245Z/seal.json)
- **Sıradaki adım.** Dört pazar için ayrı ileriye dönük değerlendirmede aday ayarlarını sonraki maçlar başlamadan sabitle ve aynı maçlarda lig referansını da kaydet. Üretim kuralları ve mevcut dondurulmuş deneyler korunur.

**Kayıt tarihi** 3 Aralık 2026 TRT.

- **Son tamamlanan iş.** KG VAR araştırma adayı 347 erken maçla eğitildi ve sonraki 206 tarihsel maçta seçildi. 27–29 Kasım örneklemi geliştirme ve ölçümün dışında kaldı. Poisson ev ve deplasman gol olasılıklarındaki ortalama fazla tahmin sırasıyla 2,57 ve 2,73 yüzde puan. Taraf bazlı KG VAR adayı mevcut EX'ten daha yüksek Brier ve log-loss verdi. 17 yeni maç önü tahmini araştırma için donduruldu. [Rapor](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/d2695e5f/records/batch-analysis/2026-11-30/btts-independent-20261130T054548Z/README.md)
- **Kod ve arşiv sürümleri.** Açık araştırma dalındaki önceki çalışma devri `65b996f7`, önceki sonuç denetimi `ea3d1259`. Araştırma protokolünün, ilk tahminlerin ve kaynak kayıtlarının ayrı arşivi `d2695e5f`, mühür saati 30 Kasım 08.45.48 TRT. [SHA-256 mührü](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/d2695e5f/records/batch-analysis/2026-11-30/btts-independent-20261130T054548Z/seal.json)
- **Geçerli kurallar.** Manuel çalışma sürer. `main`, zamanlamalar ve özgün maç önü mühürleri korunur. Üretim ağırlıkları %50/%30/%20, form ağırlıkları %40/%30/%20/%10, güven eşiği %70, araştırma/canlı kanıt pencereleri 96/48 saattir. Dört pazar bağımsız hesaplanır. PUP açık talep üzerine hesaplardan sonra çalışır. Tur-2, Auto-Control ve 1,19 ve altı PASS uygulanır. Araştırma olasılığı, onaylı EX-G ve EX FINAL ayrı raporlanır. FINAL için mevcut zorunlu kanıt ve bağımsız kalibrasyon şartları geçerlidir.
- **Bekleyen doğrulamalar.** Bağımsız ileriye dönük KG VAR ölçümü sonuç bekliyor. Üç yeni fikstürde tam form yok. Betfair'de iki doğrudan KG VAR ürün sayfası bulundu, ham fiyata erişim 403 verdi ve ESPN'de 20 maçın hiçbirinde doğrudan KG VAR fiyatı yoktu. Oran eksikliği geçmiş performans eşleşmesini etkilemedi. [Oran denetimi](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/d2695e5f/records/batch-analysis/2026-11-30/btts-independent-20261130T054548Z/odds-review.json)
- **Sıradaki somut adım.** İlk 17 tahmini resmî sonuçlarla eşleştir. Yeni partilerde `research/btts_independent.py --frozen` ile mühürlü katsayıları koru, her yeni partiye gerçek maç önü mührü ver. En az 100 ortak doğrulanmış maç ve sekiz TRT haftası tamamlandığında dondurulan protokolü uygula. [İleri test protokolü](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/d2695e5f/records/batch-analysis/2026-11-30/btts-independent-20261130T054548Z/protocol.json)

- **Son tamamlanan kontrol.** 30 Kasım 08.48 TRT kesiminde 17/17 ilk mühürlü maç henüz başlamamıştı. 0 ortak sonuç ve 0 doğrulanmış hafta. 20 fikstürün üçünde tam form eksikti. Yeniden hesaplanabilen 17 maç önceki tahminlerle bire bir aynıydı ve yeni benzersiz tahmin oluşmadı. Dondurulmuş aday ≥%70 diliminde 3/17, EX 1/17, lig referansı 0/17. Betfair katalog eşleşmesi 5, doğrulanmış fiyat 0. [Ara rapor](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/813efee6273a0515c317bd0cf26996051f216dee/records/batch-analysis/2026-11-30/btts-followup-20261130T054856Z/README.md) · [Ara mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/813efee6273a0515c317bd0cf26996051f216dee/records/batch-analysis/2026-11-30/btts-followup-20261130T054856Z/seal.json)
- **Sonraki kontrol.** Önceki devir `e5411f0e`, yeni ara arşiv `813efee6`. İlk maç 30 Kasım 19.00 TRT’de başlıyor. Tamamlanınca özgün mühürlerle resmî skorları eşleştir. Yeni 96 saatlik taramada yalnız benzersiz ve uygun tahminleri ayrı mühürle.

- **Hafta sonu aday ve fiyat denetimi.** 27–29 Kasım günlük mühürlerinde 88 maç ve 352 pazar doğrulandı. ≥%70 aday 3, mühürlü fiyatı değerlendirilebilir aday 2, EX-G ve EX FINAL 0. Toplam 224 fiyat doğrulandı. KG VAR 0/88. 32 Saha-5 maçında en çok önceki sezon aynı saha ve son 10 ilgili saha pencereleri eksik. Sıradaki veri işi bu pencereleri tamamlayıp aynı maçlarda bağımsız model karşılaştırması yapmaktır. Dondurulmuş KG VAR ileri testinin protokolü ayrı izlenir. [Denetim](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/2763b2aaa83e2c4d864bc79732f3ec87b116505a/records/batch-analysis/2026-11-27_2026-11-29/candidate-coverage-20261130T061458Z/README.md) · [SHA-256 mührü](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/2763b2aaa83e2c4d864bc79732f3ec87b116505a/records/batch-analysis/2026-11-27_2026-11-29/candidate-coverage-20261130T061458Z/seal.json)

- **Tam form ve piyasa kıyası.** 32 Saha-5 maçının 31’inde 62 form penceresi eksiği bulundu. Önceki sezon pencerelerinin 21’inde resmî lig değişimi kanıtlandı, 11’inde kaynak boşluğu sürüyor. Daha sonra yakalanan 32 olay geçmiş maç önü kanıtı olarak kullanılmadı, tam modele geçiş 0. Mühürlü aynı fiyat setinde piyasa ≥%70 ve EX <%70 olan 10 maç vardı (9 MS1, 1 MS2), sekizi gerçekleşti. Dört pazarı birlikte kapsayan fiyat seti 0/88.
- **Sıradaki karşılaştırma.** 4–6 Aralık fikstürleri tarandığında 96 saatlik pencereye giren maç yoktu. Görülen ilk giriş 30 Kasım 20.00 TRT. Sonraki manuel koşuda iki veri akışını aynı kesimde ayrı mühürle, yalnız kesimden önce doğrulanmış aynı lig/saha geçmişini ekle. [Denetim ve mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/42db3116/records/batch-analysis/2026-11-27_2026-11-29/form-market-audit-20261130T062138Z)

- **4–6 Aralık ileri deneyi.** 30 Kasım 09.49.15 TRT kesiminde 60 ESPN tahtası hatasız tarandı. TRT günlerine göre 15 / 41 / 40 olmak üzere 96 fikstür görüldü. Tamamı 96 saat dışında olduğundan ilk tahmin partisi henüz oluşmadı. En erken gözlenen giriş 30 Kasım 20.00 TRT, Galatasaray–Çaykur Rizespor. İlk uygun koşuda iki akışı aynı kesimde ayrı mühürle ve yalnız zaman damgalı aynı lig/saha geçmişi ile yük kanıtı ekle. [Fikstür ön kontrolü](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/900aef3b6605bef92c3024a8956d908aa8279a1f/records/batch-analysis/2026-12-04_2026-12-06/preflight-20261130T064915Z/report.json) · [SHA-256 mührü](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/900aef3b6605bef92c3024a8956d908aa8279a1f/records/batch-analysis/2026-12-04_2026-12-06/preflight-20261130T064915Z/seal.json)

- **İlk parti uygunluk kontrolü.** 30 Kasım 09.52.19 TRT’de yenilenen 60 kaynak tahtasında 96 fikstür, 0 uygun maç ve 0 kaynak hatası bulundu. İlk giriş hâlâ 30 Kasım 20.00 TRT. Karşılaştırma tahmini, form/yük değişikliği, 1/X/2 kıyası ve performans hesabı pencere açılana kadar bekliyor. [Kontrol raporu](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/43e31224a855888ad3ddf64cc684f6661ea2c0ba/records/batch-analysis/2026-12-04_2026-12-06/first-batch-gate-20261130T065219Z/report.json) · [SHA-256 mührü](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/43e31224a855888ad3ddf64cc684f6661ea2c0ba/records/batch-analysis/2026-12-04_2026-12-06/first-batch-gate-20261130T065219Z/seal.json)

- **Güçlü favoriler araştırması.** Tam 1/X/2 setli 87 Kasım maçında günlük EX üç sınıflı Brier/log-loss 0,6373/1,0686, piyasa 0,5980/1,0037. 10 ayrışmada seçilen Saha-5/Yük modelleri ayrı rakip gücü terimi kullanmıyordu. Önceki tarihli 311 eğitim ve 192 doğrulama maçıyla Poisson gol payı adayı 0,35 katsayıyla donduruldu. Doğrulamada ≥%70 aday sayısı 4→29, Brier 0,5910→0,5774, log-loss 0,9926→0,9763. Kasım hafta sonu bu seçime dahil edilmedi. [Denetim ve model](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/0929163d5a9caff73a3b61aa35ad4433873b8ce6/records/batch-analysis/2026-12-04_2026-12-06/favorite-strength-20261130T065923Z/README.md) · [Mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/0929163d5a9caff73a3b61aa35ad4433873b8ce6/records/batch-analysis/2026-12-04_2026-12-06/favorite-strength-20261130T065923Z/seal.json)
- **Sıradaki adım.** 30 Kasım 09.58 TRT kontrolünde 4–6 Aralık'tan 0 maç pencere içindeydi. İlk uygun kesimde 42db3116 protokolüyle aynı model ve iki veri akışını ayrı mühürle. Rakip gücü deneyi ise aynı girdiyle Poisson ve dondurulan adayı ayrı kaydetmeli. Bağımsız sonuç ve veri etkisi bekliyor. [Kabul protokolü](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/0929163d5a9caff73a3b61aa35ad4433873b8ce6/records/batch-analysis/2026-12-04_2026-12-06/favorite-strength-20261130T065923Z/protocol.json)

- **İlk bağımsız parti denetimi.** 30 Kasım 10.05.04 TRT kesiminde 60 kaynak tahtası hatasız okundu ve 96 fikstürün tamamı pencere dışında kaldı. Dondurulmuş rakip gücü katsayısı ve çalıştırılabilir kodun özeti 0929163d mührüyle eşleşti. Her iki deneyde ilk tahmin ve doğrulanmış 1/X/2 kıyası bekliyor. En erken gözlenen giriş 30 Kasım 20.00 TRT. Sonraki uygun kesimde iki deneyin tahminlerini ayrı mühürle. [Uygunluk raporu](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/aa63fd2f1a4ce942ed46fb294ea894f53090e55c/records/batch-analysis/2026-12-04_2026-12-06/independent-gate-20261130T070504Z/report.json) · [Denetim mührü](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/aa63fd2f1a4ce942ed46fb294ea894f53090e55c/records/batch-analysis/2026-12-04_2026-12-06/independent-gate-20261130T070504Z/seal.json)

- **30 Kasım günlük araştırma koşusu.** Kesim 10.10.33 TRT, mühür 10.11.18 TRT. 15 organizasyonda sekiz uygun fikstür, 32 pazar hesabı, 18 doğrulanmış fiyat. Altı Yük, iki Saha-5. Benfica MS1 1,1739 ile PASS, diğer 31 pazar BLOCKED. ≥%70 aday, doğrulanmış EX-G ve EX FINAL 0. Sekiz fikstürde Tur-2 olumlu, skor dağılımı uygulanabilir. Sonraki adım, maçlar sonuçlanınca özgün günlük mühür ve bağımsız sonuçları eşleştirmek. Dondurulmuş deney tahminleri ayrı kalır. [Karar izi](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/e24492cf238c2e2d1fb196bcc5645ce84b43e37e/records/batch-analysis/2026-11-30/daily-research-20261130T071118Z/decision.json) · [Günlük mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/e24492cf238c2e2d1fb196bcc5645ce84b43e37e/records/batch-analysis/2026-11-30/daily-research-20261130T071118Z/seal.json)

- **Karar zinciri düzeltmesi.** `05f9e4f`, sekiz resmî 30 Kasım takvim eşleşmesini zaman damgalı sicile aldı ve bozuk belgeyi güvenli şekilde reddeder. `e24492cf` özgün mührü korundu. 32 pazar ve 18 fiyat yeniden doğrulandı. Sonradan kabul edilen fikstür kanıtı ile 32 yinelenen pazar engeli giderildi. EX-G ve FINAL 0, PASS 1, BLOCKED 31 kaldı. [Denetim](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/3ced3c15/records/batch-analysis/2026-11-30/decision-chain-audit-20261203T101143Z)
- **İlk düzeltme sonrası koşu.** 3 Aralık Tottenham–Fulham için fikstür kanıtı günlük Auto-Control'da dört pazarda kabul edildi. Dört pazar alım, bağımsız ikinci kaynak, bağlam ve kalibrasyon bekliyor. KG VAR fiyatı da eksik. Maç önü mühür 13.11.43 TRT. Sıradaki adım, resmî skorla bu yeni günlük kaydı eşleştirmek ve üretim EX-G için kaynaklı ağırlıklı girdiler ile bağımsız kalibrasyon örnekleri biriktirmek. [Maç önü mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/3ced3c15/records/batch-analysis/2026-12-03/postfix-daily-20261203T101143Z/seal.json)

- **Güncel veri kabul denetimi, 3 Aralık 13.19.37 TRT.** Kod düzeltmesi b9a2b81. Tottenham–Fulham'ın dört pazarında özgün kesim bire bir yeniden üretildi. Günlük yol, kodda incelenmiş bağlam kayıtlarını ham kaynak ve gözlem zamanı doğrulamasıyla bağlar. 13.17.10 TRT yeni kesimde iki 29 Kasım maç özeti zamanlı yükü takım başına 1 → 2 maça çıkardı. Tam veri alımı, bağımsız form kökeni ve tam bağlam kabulü 0/4. Üretim kalibrasyonu her pazarda 0/100 ve 0/8 tamamlanmış TRT haftası. Doğrulanmış EX-G ve FINAL 0. Yerel testler 967/967. Sıradaki somut adım, iki takım için ham tarihli eksik/rotasyon kayıtlarını ve form olaylarının kaynak kökenini tamamlamak, ardından kabul hattını yeniden çalıştırmak. Özgün mühür, manuel işletim ve dondurulmuş protokoller korunuyor. [Rapor](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/96afa6a9/records/batch-analysis/2026-12-03/evidence-intake-audit-20261203T101937Z/audit.json) · [Mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/96afa6a9/records/batch-analysis/2026-12-03/evidence-intake-audit-20261203T101937Z/seal.json)

- **Günlük üretim kanıtı takibi, 3 Aralık 13.33.26 TRT.** 303ee365 ile 13.32.04 TRT kesiminde Tottenham–Fulham ve dört pazar işlendi. Poisson aynı girdilerle değişmedi. 61 benzersiz form olayı kimlik, lig, UTC, saha yönü, skor ve ESPN gözlem bilgisiyle kaydedildi. 29 Kasım'dan iki skor resmî yayınlarla eşleşti. Ham kaynak erişimi 403 ve bağımsız üretim zinciri kabulü açık. Veri alımı, ikinci kaynak ve bağlam 0/1, üretime uygun pazar 0/4. Her pazarda 0 bağımsız üretim kalibrasyonu örneği ve 0 tamamlanmış TRT haftası, EX-G ve FINAL 0. Sıradaki adım maç sonu skorunu ayrı teyit etmek ve yeni fikstürlerde ham form kökeni ile zamanlı bağlam kanıtını toplamak. [Rapor](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/a81214a8ae91033884c3468085528cf86d15b36f/records/batch-analysis/2026-12-03/production-evidence-followup-20261203T103324Z/audit.json) · [Form olayları](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/a81214a8ae91033884c3468085528cf86d15b36f/records/batch-analysis/2026-12-03/production-evidence-followup-20261203T103324Z/form-events.json) · [Mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/a81214a8ae91033884c3468085528cf86d15b36f/records/batch-analysis/2026-12-03/production-evidence-followup-20261203T103324Z/seal.json)

- **4 Aralık üretim kanıtı pilotu.** 3 Aralık 13.36.00 TRT kesiminde 15 maç ve 60 pazar işlendi, 13.37.35 TRT'de araştırma arşivi mühürlendi. Arminia–Dynamo Dresden pilotunda 57 form olayı ve 54 arşivli resmî sonuç satırı incelendi. Dokuz benzersiz resmî satırdan altısında takım kimliği, üçünde aynı fikstür eşleşmesi sağlanmadı. Yeni DFB/DFL ve kulüp belgelerinin indirmesi HTTP 403 döndürdü. Veri alımı, ikinci kaynak ve bağlam 0/15, üretime uygun pazar 0/60, EX-G ve FINAL 0. Sonraki adım ham resmî maç raporları ve iki tarafın tarihli bağlam belgeleri erişilebilir olunca pilotu yeniden değerlendirmek. Maç sonu skor teyidi ayrı bekliyor. [Denetim](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/37e4fccfcf0f92f307eba7cfd5198ee73c743999/records/batch-analysis/2026-12-04/first-production-evidence-pilot-20261203T103735Z/pilot-audit.json) · [Pazar tablosu](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/37e4fccfcf0f92f307eba7cfd5198ee73c743999/records/batch-analysis/2026-12-04/first-production-evidence-pilot-20261203T103735Z/markets.csv) · [Mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/37e4fccfcf0f92f307eba7cfd5198ee73c743999/records/batch-analysis/2026-12-04/first-production-evidence-pilot-20261203T103735Z/seal.json)

- **4–6 Aralık günlük koşuları ve hedefli kanıt düzeltmesi.** 3 Aralık 13.43.20 TRT'de 96 maç, 384 pazar ve 364 araştırma hesabı mühürlendi. 25 farklı maçta 40 ≥%70 pazar (22 Poisson, 18 Saha-5). Fiyatı doğrulanan 234 pazar ve 6 araştırma adayı mevcut. 39 fiyat 48 saatlik pencere içindeydi. 4 Aralık'ta maç veya aynı yöntemli olasılık değişmedi. 5–6 Aralık'ta 81 maçın yalnızca biri canlı pencere içindeydi. dac2b50 DFL/ESPN adlarını düzeltti ve 968 yerel test geçti. Dokuz resmî satırın tamamı aynı günün ESPN tahtasıyla eşleşti, yalnız Arminia–Hertha pilotun form örnekleminde. Bağımsız sonuç kabulü 0, yeni tam bağlam 0, üretime uygun kayıt 0, EX-G ve FINAL 0. Sonraki adım canlı pencere açıldığında oran ve bağlamı yeniden doğrulamak, skorlar geldikçe ayrı arşivlemek. [Günlük özet](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/77b5bd7974c343079188d0e1f6c03c6c3f48b6c7/records/batch-analysis/2026-12-04_06/weekend-evidence-20261203T104320Z/summary.json) · [Dokuz kayıt izi](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/77b5bd7974c343079188d0e1f6c03c6c3f48b6c7/records/batch-analysis/2026-12-04_06/weekend-evidence-20261203T104320Z/nine-trace.json) · [Mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/77b5bd7974c343079188d0e1f6c03c6c3f48b6c7/records/batch-analysis/2026-12-04_06/weekend-evidence-20261203T104320Z/seal.json)

- **4–6 Aralık ≥%70 canlı takip, ilk kesim.** 3 Aralık 13.45.48 TRT'de 25 maçtaki 40 aday tarandı. 6 maç ve 11 aday 48 saat içinde ve maç öncesinde doğrulandı (8 Poisson, 3 Saha-5). Güncel doğrulanmış aday fiyatı 0, yeni kabul edilen kaynak girdisi 0, olasılık değişimi 0, EX-G ve EX FINAL 0. 2.5 ÜST fiyat hattında doğru çizgi yok, KG VAR için geçerli pazar fiyatı yok. Kalan 29 aday pencere dışında. İlk sonraki aday girişi 3 Aralık 16.00 TRT. Sonuç takibi özgün mühürle 22 Poisson ve 18 Saha-5 pazarı olarak ayrı bekliyor. Yeni takip mührü 13.47.01 TRT. [Aday tablosu](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/df002fc83d0078c246353e38f86f8be7c5b60d97/records/batch-analysis/2026-12-04_06/high-candidate-live-check-20261203T104701Z/candidates-70.md) · [Ham kaynak ve karar izi](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/df002fc83d0078c246353e38f86f8be7c5b60d97/records/batch-analysis/2026-12-04_06/high-candidate-live-check-20261203T104701Z/candidate-tracker.json) · [Mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/df002fc83d0078c246353e38f86f8be7c5b60d97/records/batch-analysis/2026-12-04_06/high-candidate-live-check-20261203T104701Z/seal.json)

- **Kalıcı tam pazar fiyat denetimi.** Ortak günlük akış, her fiyat kaynağında tam pazar alanı, açılış çizgisi, araştırma amaçlı kesirli fiyat ve doğrulanmış güncel fiyatı ayrı kaydeder. Tam 2.5 açılış çizgisi güncel çizgi yerine geçmez. Pazar bazlı yedek kaynak taraması devam eder. Sağlayıcı yayın zamanı doğrulanmamış Bet 365 kesirli fiyatı araştırma izinde kalır. KG VAR için açık ve doğrulanabilir Evet fiyatı olmadan kabul verilmez. Kaynak gövdesi erişim hatası veri alımında, geçersiz veya eksik pazar fiyatı fiyat denetiminde raporlanır. 4–6 Aralık mühürlü tekrarı 11 organizasyonda 96 maç ve 384 pazar. Dört maçta sadece açılış 2.5 çizgisi görüldü, doğrulanmış fiyat listelerinde değişiklik 0. Nisan 2027 sentetik kesiminde 15 onaylı organizasyonda regresyon doğrulandı. 969 yerel test geçti. Sonraki adım canlı pencereye giren yeni adaylarda bu denetimi gerçek gözlem zamanıyla çalıştırmak. [Tekrar raporu](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/744c941beba2ab37b942e413727c66529c713a2e/records/batch-analysis/2026-12-04_06/exact-price-diagnostics-replay-20261203T105132Z/replay.json) · [Denetim mührü](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/744c941beba2ab37b942e413727c66529c713a2e/records/batch-analysis/2026-12-04_06/exact-price-diagnostics-replay-20261203T105132Z/seal.json)

- **4–6 Aralık tek seferlik oransız final denetimi.** 3 Aralık 14.06.24 TRT'de 96 maç ve 384 pazar ayrı mühürlendi. 364 araştırma olasılığı aynı kaldı. 40 ham ≥%70 pazar var. Standart karar 5 PASS ve 379 BLOCKED. Rapor görünümünde yalnız fiyatla ilgili engeller dışarıda bırakıldı. Üretim kodu, 48 saatlik oran dışı canlı kanıt koşulu ve kalibrasyon değişmedi. Onaylı EX-G, standart FINAL ve oransız seçim 0. 19 resmî kaynak denemesi erişim/okuma engeline takıldı. Bağımsız form/maç bağlamı kabulü 0. Sıradaki adım zamanlı bağımsız kanıt çıktığında normal günlük akışta doğrulamak. [Özet](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/da0c7321fd54655f5b110082b8cf52cbf5085cfa/records/batch-analysis/2026-12-04_06/one-off-odds-free-final-audit-20261203T110623Z/summary.json) · [Mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/da0c7321fd54655f5b110082b8cf52cbf5085cfa/records/batch-analysis/2026-12-04_06/one-off-odds-free-final-audit-20261203T110623Z/seal.json)

- **EX-G üretim kalibrasyon hattı.** 3d642f02 günlük kayda üretim skor sürümünü ekledi. Sonuçlandırma, maç önü mühür, kesin fikstür kimliği, kabul edilmiş bileşenler, oran dışı kapılar ve resmî sonuçla eşleşen örnekleri ayrı JSONL dosyasına ve pazar/TRT hafta sayaçlarına yazar. Araştırma skorları ve geç mühürler dışlanır. 77 günlük dosyada 1.500 maç kaydı, 6.000 pazar satırı, 253 benzersiz maç ve günlük kayda bağlanabilen dokuz doğrulanmış sonuç incelendi. Kullanılabilir üretim ağırlıklı skor 0. Her pazarda kalan 100 bağımsız örnek ve sekiz tamamlanmış TRT haftası. Kalibratör sicili boş. 970 yerel test geçti. Canlı Poisson adaylarında dört kulüp kaynağı denemesi resmî form veya tam bağlam kabulü sağlamadı. Yeni tahmin yok. İlk oran dışı engel 276 pazarda alım, 108 pazarda tam form. Onaylı EX-G ve iki FINAL sayacı 0. Sonraki adım doğrulanmış maç öncesi bileşen kaydını ve resmî sonuçları biriktirmek. [Kalibrasyon denetimi](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/10daa388aacff6a736912d43ee7b4f1db478c483/records/batch-analysis/2026-12-04_06/production-calibration-chain-20261203T111353Z/calibration-audit.json) · [Mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/10daa388aacff6a736912d43ee7b4f1db478c483/records/batch-analysis/2026-12-04_06/production-calibration-chain-20261203T111353Z/seal.json)

- **İlk kalibrasyon öncesi üretim kaydı denetimi.** 2fbb5a2c regresyonu boş sicille gerçek günlük karar kodundan dört pazarda 0,66 ağırlıklı skor üretti. Geçici maç önü kayıtları mevcut ham sonuç ve resmî inceleme akışıyla eşleşti, dört test örneği oluşturdu. EX-G ve FINAL 0. Sentetik skorlar gerçek arşive yazılmadı. Yerelde 970 test geçti. Beş gerçek fikstürün durumu maç önü olarak yeniden doğrulandı. Beş yeni kulüp kaynak isteği 403 döndürdü. Gerçek mühürlü üretim skoru, eşleşen örnek ve tamamlanmış TRT haftası her pazarda 0. İlk açık kapı tam veri alımı. Sıradaki adım olay ve saha yönüyle eşleşen bağımsız form verisi ile iki takımın zamanlı bağlamını ham resmî belgeyle doğrulamak. [Denetim](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/4b755780ad27752796d875cf87e3a3a707189625/records/batch-analysis/2026-12-04_06/first-production-score-e2e-20261203T111844Z/result.json) · [Mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/4b755780ad27752796d875cf87e3a3a707189625/records/batch-analysis/2026-12-04_06/first-production-score-e2e-20261203T111844Z/seal.json)

- **Toplu form kanıtı ve bağlam denetimi.** 3f33cd1 günlük akışa form olayını tekilleştirip her maç, takım ve form penceresine bağlayan kanıt dökümünü ekledi. Onaylı kaynak çiftleri belge özeti ve bağımsız veri kökeniyle bir kez yeniden okunur. Aynı ham bağlam belgesi tekrar kullanılır ve erişim hataları kaynak/özet bazında gruplanır. 4 Aralık partisi 15 maç, 60 pazar, 823 benzersiz form olayı ve 1.324 form kullanımı. 41 arşivli resmî kaynak kaydından dokuz kesin skor eşleşmesi, sıfır bağımsız köken kabulü. Önceki manuel yönteme göre yeni kabul 0. 15 maçta iki taraflı bağlam incelemesi eksik. Üretim ağırlıklı skor, EX-G ve FINAL 0. 971 yerel test geçti. Sonraki adım ham belgelere bağlı bağımsız üretici incelemesini ve iki takım için tarihli bağlam belgelerini mevcut kabul hattından geçirmek. [Parti özeti](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/1ea1c8b86f6bf6dce4ff948556c0cc877c2c755c/records/batch-analysis/2026-12-04/batch-source-intake-20261203T113739Z/batch-summary.json) · [Mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/1ea1c8b86f6bf6dce4ff948556c0cc877c2c755c/records/batch-analysis/2026-12-04/batch-source-intake-20261203T113739Z/seal.json)

- **Toplu kaynak seçimi.** 823 form olayında en yüksek kapsama sahip lig Eerste Divisie (292 olay, 500 form kullanımı). İlk kaynak adayı KNVB'nin resmî sonuç arşivi veya profesyonel kapsamı doğrulanmış lisanslı Voetbal Data Centre. İlk somut köken pilotu NFF/FIKS (altı kesin Norveç skor eşleşmesi), ardından DFL/Sportec. Aynı FIKS verisini dağıtan kanallar tek üretim zinciri sayılır. Dokuz gerçek ESPN özeti 200 döndü ancak incelenen alanlarda sağlayıcı kökeni yok. Sekiz alternatif belge isteği 403 verdi. KNVB atama PDF'si fikstür, Aker ön izlemesi FotMob aktarımı ve 48 saat dışında. Bağımsız sonuç kabulü, iki taraflı bağlam ve yeni üretim skoru 0. Sonraki adım profesyonel lig lisans kapsamını ve her iki ham kaynağın üreticisini doğrulayıp tarihli iki kulüp bağlamını arşivlemek. [Kaynak denetimi](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/a94e2c5c93557ee629b130b8577aeb085f7391f1/records/batch-analysis/2026-12-04/batch-source-selection-20261203T114823Z/source-selection.json) · [Mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/a94e2c5c93557ee629b130b8577aeb085f7391f1/records/batch-analysis/2026-12-04/batch-source-selection-20261203T114823Z/seal.json)

- **KNVB/NFF erişim kararı.** 292 Eerste Divisie form olayı ve 500 form kullanımı için yedi mevcut KNVB/lig arşiv gözlemi incelendi. Bu kapsamda kabul 0. Gerekli erişim Voetbal Data Centre Betaald voetbal Uitslagen, Keuken Kampioen Divisie 2025/26–2026/27, profesyonel lisanslı API veya özgün sonuç dökümü. NFF açık sezon tablosunda altı olayın federasyon maç numarası bulundu ve doğru Oslo–UTC dönüşümüyle muhafaza edilen ESPN kayıtlarıyla eşleşti. NFF/FIKS üretici kökeni belgeli, Fotballdata.no bu zinciri yeniden yayımlıyor. ESPN'in altı ham kaydında skor üreticisi ve üst kaynak incelemesi eksik olduğundan mevcut bağımsızlık kapısı altısını da reddetti. Yeni bağlam ve üretim skoru 0. Sonraki adım profesyonel KKD sonuç erişimini ve ESPN'in olay bazlı üretici beyanını izinli kanaldan almak. [Kaynak erişimi denetimi](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/d2b5e5ec1ae9dac8c9f955517d89f07a53ef4cd4/records/batch-analysis/2026-12-04/knvb-nff-access-closure-20261203T120712Z/access-review.json) · [Mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/d2b5e5ec1ae9dac8c9f955517d89f07a53ef4cd4/records/batch-analysis/2026-12-04/knvb-nff-access-closure-20261203T120712Z/seal.json)

- **KNVB pilotu — ERİŞİM BEKLİYOR.** Voetbal Data Centre Betaald voetbal — Uitslagen örnek talebi 2025/26 sezonunun tamamı ve 3 Aralık 2026'ya kadar oynanmış 2026/27 maçları olarak güncellendi. 37 form kullanımını temsil eden yedi örnek maç, üretici ve dağıtım zinciri ile ham arşiv kullanım izni talepte korundu. Yetkili salt okunur bağlantı veya özgün örnek yok. Talep gönderilmedi. Sonraki adım özgün API/XML ve kayıt kökeni belgesi gelince gerçek kabul akışında pilotu başlatmak. Yeni kabul, üretim skoru, kalibrasyon örneği, EX-G ve EX FINAL 0. Pazar başına kalan 100 bağımsız test örneği ve sekiz tamamlanmış TRT haftası. [Taslak](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/845bc64f33c3cb529bb19a44e0c8489af8645aca/records/batch-analysis/2026-12-04/knvb-sample-pilot-20261203T125816Z/aanvraag-voorbeelddata.md) · [Karar](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/845bc64f33c3cb529bb19a44e0c8489af8645aca/records/batch-analysis/2026-12-04/knvb-sample-pilot-20261203T125816Z/decision.json) · [Mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/845bc64f33c3cb529bb19a44e0c8489af8645aca/records/batch-analysis/2026-12-04/knvb-sample-pilot-20261203T125816Z/seal.json)

- **Dondurulmuş 0,35 güçlü favori testi — ilk ileriye dönük parti.** 0929163d protokolünün kod özeti eşleşti. 4–6 Aralık 96 fikstüründen 69 maçta eş girdili Poisson ve 0,35 adayının MS1/beraberlik/MS2 sonuçları birlikte mühürlendi. 27 maç tam aynı lig/saha formu eksikliği nedeniyle araştırma deneyine girmedi. 68 tam 1/X/2 fiyat seti, sekiz piyasa ≥%70 favorisi, adayda 10 ve Poisson'da üç ≥%70 sinyal. Sonuç bekleyen 69, bağımsız sonuç 0 ve tamamlanmış TRT haftası 0. Sıradaki adım resmî sonuçları aynı maç kimlikleriyle eşleştirip fiyatı olmayan maçı da ana ölçüme katmak. Kabul en az 100 ortak doğrulanmış maç ve sekiz tamamlanmış TRT haftası bekler. KNVB pilotu erişim bekliyor, üretim değişmedi. [Rapor](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/46bd804dbc4a62e9d41f18a25879c2a665e161e6/records/batch-analysis/2026-12-04_2026-12-06/favorite-forward-20261203T130715Z/report.json) · [Adaylar](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/46bd804dbc4a62e9d41f18a25879c2a665e161e6/records/batch-analysis/2026-12-04_2026-12-06/favorite-forward-20261203T130715Z/candidates-70.md) · [Mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/46bd804dbc4a62e9d41f18a25879c2a665e161e6/records/batch-analysis/2026-12-04_2026-12-06/favorite-forward-20261203T130715Z/seal.json)

- **4–6 Aralık araştırma karşılaştırması, 3 Aralık 16.09.43 TRT.** Aynı mühürlü girdilerle eş girdili Poisson ve 0,35 adayı 96 fikstürün 69'unda dört pazar ve beraberliği üretti. 27 maçta aynı lig formu eksik. 69/69 toplam gol beklentisi, 2.5 ÜST ve 1/X/2 toplamı sayısal hassasiyet içinde doğrulandı. KG VAR farkı −17,53 ile +0,67 yüzde puanı. Ayrı KG VAR protokolünde 16.10.50 TRT'de 69 yeni maç önü kayıt mühürlendi ve benzersiz toplam 86 oldu. Ortak doğrulanmış skor ve TRT hafta sayısı 0. Sonraki adım iki araştırma kolunda resmî skorları özgün maç önü kayıtlarıyla ayrı eşleştirmek. Kabul için mevcut 100 ortak maç ve sekiz TRT haftası şartları geçerli. KNVB pilotu erişim bekliyor. [Favori deneyi](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/f1d53f94/records/batch-analysis/2026-12-04_2026-12-06/favorite-four-markets-20261203T130943Z/report.json) · [KG VAR ileri testi](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/f1d53f94/records/batch-analysis/2026-12-04_2026-12-06/btts-forward-20261203T131050Z/report.json)

- **EX-G üretim kanıtı fark denetimi, 3 Aralık 16.19.19 TRT.** 10daa388 sonrası arşiv farkında yeni üretim tahmin paketi veya resmî sonuç paketi yok. Sonuç birleştirmesi yalnız karar kesiminde tamamlanmış resmî teyitleri kullanıyor. Aynı UTC olayındaki eşdeğer skorlar tekilleşiyor ve ilk erişilebilir resmî teyit esas alınıyor. İki geçerli resmî skor çelişirse kayıt dışarıda kalıyor. 971 yerel test geçti. Dört pazarın her birinde yeni üretim skoru, bağımsız örnek, tamamlanmış TRT haftası, EX-G ve FINAL 0. Pazar başına en az 100 bağımsız test örneği ve sekiz tamamlanmış TRT haftası açık. 4–6 Aralık için 96 maç, 384 pazar. Standart ve tek seferlik oransız final 0. İlk ortak oran dışı engel veri alımı. Sonraki adım yetkili özgün KNVB API/XML örneği, veri üreticisi ve dağıtım zinciri açıklaması ile saklama izni veya eşdeğer bağımsız ham sonuç kanıtı geldiğinde toplu form kabulünden devam etmek. Her iki takım için tarihli bağlam ve maç sonrasında resmî skor ayrıca gerekli. [Rapor ve mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/f776f3d7/records/batch-analysis/2026-12-04_06/production-chain-delta-20261203T131919Z)

- **Eerste Divisie açık skor karşılaştırması, 3 Aralık 16.43.19 TRT.** TopscorerVoetbal 2025/26 ve 2026/27 tabloları Amsterdam tarihi ve ev/deplasman yönüyle 292/292 ESPN form olayında skorla eşleşti. Yedi pilot olay dahil. Çelişki ve bulunamayan olay 0. Beş hedef maçta 40 pencere ve 500 kullanım skor düzeyinde kapsandı. Yayıncının genel API-Football atfı, bu satırlar ve ESPN için bağımsız üretim zincirini belgelemiyor. Üretim kabulü 0 olay ve 0 pencere. Günlük motor çalıştırılmadı. Kanıt zinciri olay düzeyinde doğrulanırsa ilgili kayıtları ortak form kabulüne bağla. [Denetim ve mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/25fa711a/records/batch-analysis/2026-12-04/topscorervoetbal-kkd-20261203T134319Z)

- **Eerste Divisie kulüp kanıtı, 3 Aralık 16.47 TRT.** En çok kullanılan altı geçmiş olayın altısında kulüp maç raporu bulundu. Ham belge isteklerinin altısı HTTP 403 döndü. Motorun bağımsız kaynak kapısında kabul 0. İncelenen alt grup 26 farklı form penceresini ve 35 kullanımı etkiliyor. İki taraflı bağlam ve üretim skoru aşaması tetiklenmedi. 292 olaylık önceki skor karşılaştırması tekrar edilmedi. Sıradaki girdi kulüp raporlarının özgün HTML/PDF kopyası veya yetkili maç raporu arşivi ve varsa ortak veri üreticisinin açıklaması. [Denetim ve mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/4670cb3b/records/batch-analysis/2026-12-04/kkd-club-lineage-20261203T134700Z)

- **İki modelin ortak %70 araştırma listesi, 3 Aralık 16.53 TRT.** f1d53f94 ve standart karar arşivlerinden, yeniden tahmin hesaplamadan 96 maç ve 384 pazar derlendi. Ortak 19 pazar / 14 maç, standart PASS 1 ve PASS dışı 18 pazar. Yalnız referans 3 pazar / 3 maç, yalnız 0,35 adayı 7 pazar / 7 maç. 22 Saha-5 ve 5 hesaplanamayan maçta model çifti yok. Kesimde sonuç doğrulanmış örnek 0. Sonraki adım grupları özgün maç önü kayıtları üzerinden resmî skorla eşleştirip pazar ve benzersiz maç sayılarıyla ölçmek. Liste üretim kararı için kullanılmıyor. [Rapor ve mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/a70c7024/records/batch-analysis/2026-12-04_2026-12-06/shared-70-20261203T135305Z)

- **4 Aralık üretim kanıtı farkı, 11.27.40 TRT.** 15 fikstürün başlama saati ve takım yönü yeni ESPN ham kayıtlarıyla eşleşti. Önceki mühürden devreden 823 benzersiz form olayı, 116 pencere ve 1.324 kullanım açık. a8e494b onay yolu mevcut, siciller boş ve hedefli arşiv zinciri testi geçti. Yeni kabul, iki taraflı bağlam, üretim skoru, kalibrasyon örneği, hafta, EX-G ve FINAL 0. Sıradaki adım kaynak üreticisi ve dağıtım zinciri belgelenmiş özgün sonuç kaydını ilk hedef maçın form olaylarına bağlamak. [Fark raporu ve mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/4025c3f2/records/batch-analysis/2026-12-04/production-evidence-delta-20261204T082740Z)

- **Form kabulü A/B araştırması, 4 Aralık 11.31 TRT.** 4025c3f2 mühürlü 15 maç için 823 olayın denetim sırası ve lig/sezon/kaynak örnekleme kuralı önceden mühürlendi. A ve B için kabul edilmiş olay, pencere, tam model ve tahmin sayıları 0. B, birincil veri arşivi kabulünden önce durdu. İlk uygulanabilir parti, beş Eerste Divisie maçı için yetkili KNVB 2025/26–2026/27 özgün sonuç API/XML dökümü, veri üreticisi ve saklama izni geldiğinde başlar. Kaynak tabakasını dondur ve sıralı bağımsız denetimi tamamla. Tahmin kalitesi için ortak doğrulanmış örnek 0, sonuçlar beklemede. [Protokol, rapor ve mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/88b6c7d8/records/batch-analysis/2026-12-04/form-admission-ab-20261204T083128Z)

- **Artımlı form kanıtı.** Günlük arşiv işlemi önceki toplu form inceleme kayıtlarını mühürlü arşivden seçerek geri yükler. Yalnız aynı olay kimliği, belge özeti, gözlem/mühür bilgisi, veri kökeni incelemesi ve ayrıştırıcı eşleşirse önceki başarılı inceleme yeniden kullanılır. Kullanım listesi güncel form pencerelerine göre kurulur. Yeni veya değişen kanıt yeniden incelenir ve eksik girdiler raporlanır. Form önbelleği maç önü bağlam veya üretim onayı vermez. Yalnız sonuçlandırma çalıştırmaları da mühürlü arşive aktarılabilir. A/B araştırması 88b6c7d8 protokolünde bekliyor. B için gereken ilk girdi veri üreticisi ve dağıtım zinciri belgelenmiş, saklama izinli özgün KNVB Voetbal Data Centre Eerste Divisie 2025/26–2026/27 API/XML sonuç dökümüdür. Geldiğinde kaynak katmanı önceden kaydedilmiş denetim sırasına göre değerlendirilir.

- **47298856537 dosya denetimi.** GitHub ZIP özetleri doğrulanan üç paketin 42 dosyası açıldı. ESPN paketindeki 23 ham belgede 79 tamamlanmış Premier League olayı var. Açık form olay kimliğiyle kesişim 0. Diğer iki paket işlenmiş tablolar içeriyor, özgün ham belge ve olay düzeyinde köken zinciri eksik. Kesin hedef eşleşmesi, standart kabul, B kabulü ve üretim skoru 0. Sıradaki girdi yetkili özgün KNVB Eerste Divisie 2025/26–2026/27 sonuç API/XML paketi, köken belgesi ve saklama izni. [Dosya envanteri ve mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/a77c6874/records/batch-analysis/2026-12-04/artifact-intake-47298856537-20261204T084125Z)

- **KNVB örnek istek kapanışı.** Resmî 20 Kasım fikstüründe öncelikli iki olay için Wnr 479 ve 595 bulundu. Ham PDF isteği 403 döndü. Fikstür belgesi final skor kanıtını taşımıyor. Yeni standart/B kabulü ve üretim skoru 0. Yedi maçlık güncel Hollandaca talep hazır ve gönderilmedi. Örnek 29 form penceresinde 37 kullanımı hedefliyor. Özgün API/XML, veri zinciri ve saklama izni geldiğinde normal kabulden devam et. [Rapor, taslak ve mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/80e1d997/records/batch-analysis/2026-12-04/vdc-request-close-20261204T084606Z)

- **741625 açık kaynak pilotu.** ESPN ned.2 summary ham JSON alındı ve 6 Nisan 2026 14.45 UTC, TOP Oss ev, Jong Utrecht deplasman, 3–1 final doğrulandı. Lig ve rakip kulüp dizininde skor eşleşti. TOP Oss, lig ve Utrecht ham sayfaları HTTP 403. ESPN olay düzeyinde üretici zincirini açıklamıyor. Standart ve B kabulü 0. Üç form penceresi etkilenecek. Özgün resmî sonuç belgesi ve olay düzeyinde bağımsız kaynak kökeni geldiğinde ortak form kabulüne dön. [Ham kayıt, rapor ve mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/88f9aca9/records/batch-analysis/2026-12-04/club-source-pilot-741625-20261204T090023Z)

- **Eerste Divisie toplu ham kaynak kapsamı.** 292 mühürlü olay ve 40 pencere için yedi arşivli KNVB HTML belgesi ile ESPN 741625 ham kaydı doğrulandı. KNVB resmi HTML dizini tarih ve yönlü takım adıyla 124 olaya (30 pencere) uzanıyor; kesin UTC ve üretici zinciri eksik. 168 olayın (26 pencere) eşleşen resmî ham sonuç kaydı yok. Pencere grupları örtüşüyor. TOP Oss ve Almere yeni sonuç arşivi bağlantıları 403. Standart/B kabulü, tam pencere ve üretim skoru 0. Bir sonraki girdi olay kimliği, UTC başlangıcı ve üretici/dağıtım zincirine bağlı resmî ham sonuç paketi. [Rapor ve mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/b1275519/records/batch-analysis/2026-12-04/kkd-bulk-evidence-20261204T090507Z)

- **Eerste Divisie ayrık belge denetimi.** 292 olayın mevcut envanteri üzerinde 11 resmî dizin fikstür numarası ve UTC saati ESPN ham kaydıyla eşleşti, 23 pencereye temas ediyor. Üç yeni KNVB ham belge isteği HTTP 403 döndü. Kabul edilebilir ham sonuç/başlama saati birleşimi ve bağımsız köken oluşmadı. Standart, B, üretim ve kalibrasyon sayaçları 0. Sıradaki adım mevcut 124 resmî skor kaydına bağlanabilir özgün maç kimliği ve saat belgeleri ile bağımsız sonuç kökenini almaktır. [Rapor ve mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/b56292c3/records/batch-analysis/2026-12-04/kkd-split-evidence-20261204T090754Z)

- **Eerste Divisie pencere önceliği.** 292 olayın eksik alanları ve 40 pencerenin bağımlılıkları mühürlendi. 11 dizin saati ipucu ayrı tutuldu. İlk pencere RKC–Jong AZ deplasman son beş; beş resmî saat/kimlik bağı ve bağımsız ikinci ham sonuç gerekiyor. Aynı olaylar altı başka pencereye katkı sağlar, tek başına başka tam pencere açmaz. AZ ve Utrecht takım arşivi ham istekleri 403. Yeni standart/B kabulü ve tahmin 0. [Denetim ve mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/65b01c98/records/batch-analysis/2026-12-04/kkd-window-priority-20261204T091008Z)

- **Sıradaki form kabulü · RKC Waalwijk–Jong AZ (`401876064`).** 910bf09d sonrası mühürlü sıralamada Jong AZ deplasman son beş ilk sırada. Beş KNVB skoru arşivde. Her olay için yönlü takım kimliklerine bağlanan ham UTC başlangıç belgesi, bağımsız ikinci ham sonuç ve ayrık üretici zinciri belgesi açık.
  - `401875836` · 2026-11-23 · Jong Ajax–Jong AZ. KNVB Wnr 659 dizin ipucunu özgün belgeyle doğrula. Ayrıca ayrı kökeni belgelenmiş ham sonuç gerekiyor.
  - `401875838` · 2026-11-20 · Vitesse–Jong AZ. KNVB Wnr 479 dizin ipucunu özgün belgeyle doğrula. Ayrıca ayrı kökeni belgelenmiş ham sonuç gerekiyor.
  - `401875869` · 2026-10-30 · Roda JC Kerkrade–Jong AZ. Resmî maç kimliği ve kesin saati taşıyan fikstür kaydını edin. Ayrıca ayrı kökeni belgelenmiş ham sonuç gerekiyor.
  - `401875891` · 2026-10-16 · VVV-Venlo–Jong AZ. Resmî maç kimliği ve kesin saati taşıyan fikstür kaydını edin. Ayrıca ayrı kökeni belgelenmiş ham sonuç gerekiyor.
  - `401875932` · 2026-09-14 · Jong PSV–Jong AZ. Resmî maç kimliği ve kesin saati taşıyan fikstür kaydını edin. Ayrıca ayrı kökeni belgelenmiş ham sonuç gerekiyor.
  - **Sonraki işlem.** Beş olayı kapsayan özgün fikstür ve ikinci sonuç paketini teslim al. Belge özeti, gözlem zamanı, maç ve takım kimliği ile veri kökenini doğruladıktan sonra ortak kabul akışına geçir. Arşivdeki KNVB skorlarını yeniden sorgulama.
  - **Sayaçlar.** 292 olay ve 40 pencere izleniyor. Öncelikli pencerede 0/5 olay kabul edildi. Yeni ham belge, standart kabul, B kabulü, tamamlanan pencere, gerçek yeniden kullanım, üretim skoru, kalibrasyon örneği, EX-G ve EX FINAL 0. [Mühürlü öncelik arşivi](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/65b01c98/records/batch-analysis/2026-12-04/kkd-window-priority-20261204T091008Z)

- **4 Aralık tüm ligler form kanıtı.** 823 olay, 116 pencere ve 41 doğrulanmış arşiv ham belgesi envanterlendi. 133 olayda resmî yayınla mevcut bağlantı var, 39 pencerede kimlik/bağımsız köken açık. 690 olayın 102 pencerede resmî ham skor bağı eksik. Pencere grupları örtüşüyor. Bologna iki sezon ve Eliteserien ham arşivi yeni isteklerinde 403. Standart kabul, tamamlanan pencere, gerçek yeniden kullanım, üretim skoru, kalibrasyon, EX-G ve FINAL 0. Sıradaki paket 40 pencereyi hedefleyen Eerste Divisie sonuç, kesin kimlik/UTC ve bağımsız köken arşividir; diğer ligler paket sırasıyla izlenir. [Envanter ve mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/4e9bb67d/records/batch-analysis/2026-12-04/all-league-form-evidence-20261204T091542Z)

- **Sezon paketi farkı.** Mevcut 10 liglik pencere eşlemesine göre Eerste Divisie en çok 40, 2. Bundesliga en çok 14 pencereyi kapsıyor. İki yeni resmî kaynak adresi denendi ve ikisi de ham istekte HTTP 403 döndü. Yeni paket, kabul, pencere ve üretim 0. İlk hedef RKC–Jong AZ deplasman son beş. Beş maç için özgün kimlik/UTC belgesi ve bağımsız kökenli ikinci ham skor bekleniyor. [Denetim ve mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/761b95bf/records/batch-analysis/2026-12-04/season-package-delta-20261204T092247Z)

- **Form kanıtı politika kararı.** 41 resmî ham belgenin özeti doğrulandı. Ham alan eşleşmesi 9, standart kabul 0, B uygunluğu 0. Dokuz olayın üretici/dağıtım zinciri belirsiz. 124 olayda resmî belgeye kesin UTC/kimlik bağı, 690 olayda resmî ham sonuç bağlantısı açık. Kanıtlanmış uygulama hatası 0. Standart bağımsızlık koşulu korunuyor. B için sıradaki girdi, özgün yetkili KNVB 2025/26–2026/27 API/XML ve mühürlü örneklem için ayrıca bağımsız ham belgeler içeren veri paketi. [Karar ve mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/0c1bdfc1/records/batch-analysis/2026-12-04/form-policy-decision-20261204T092702Z)

- **Tek resmî kaynaklı A/B kapsam denetimi.** Özgün 3 Aralık 14.36 TRT kesimindeki 823 olay ve 116 pencere kullanıldı. A 0, araştırma B 9 olay kabul etti. B dokuz pencereye katkı sağladı, tam pencere, hesaplanan maç ve pazar 0. 690 olayda resmî ham sonuç bağı, 124 olayda kesin UTC/kimlik bağı açık. Standart üretim kapısı ve önceki B protokolü değişmedi. Sıradaki adım eksiksiz ham belgeyle ilk tam pencereyi açmak; eş maçlı kalite ölçümü bekliyor. [Rapor ve mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/598da831/records/batch-analysis/2026-12-04/single-official-form-ab-20261204T093315Z)

- **4–6 Aralık birleşik tahmin teslimi.** Tek resmî kaynak deneyi kapsam sonucuyla kapatıldı. Özgün günlük mühürlerden 96 maç ve 384 pazar birleştirildi. 4 Aralık 12.36 TRT kesiminde 96 maç başlamamış. 364 pazar hesaplı, 20 pazar eksik. ≥%70 ham aday 40 pazar / 25 maç, 22 Poisson ve 18 Saha-5. Bu grupta PASS 1, tüm pazarlarda PASS 5, EX FINAL 0. Yeniden hesaplama yapılmadı. İlk ortak oran dışı engel veri alımı. Sıradaki girdi açık form olaylarına bağlanan özgün resmî ham sonuç ve bağımsız köken paketi. [Tam rapor](https://github.com/keremsengir78-stack/EX-v43-Motor/blob/73cec0b7/records/batch-analysis/2026-12-04_2026-12-06/sealed-weekend-report-20261204T093618Z/report.md)

- **4–6 Aralık ilk sonuç kesimi, 4 Aralık 12.39 TRT.** 31 güncel lig/tarih yanıtında 96 maçın tamamı başlamamış. Özgün mühür 96 başlangıçtan önce ve 384 pazarın olasılık/model/karar alanı özgün CSV ile aynı. ≥%70 grubu 40 pazar ve 25 maç (22 Poisson, 18 Saha-5); PASS dışında 39 pazar ve 24 maç. Doğrulanmış skor 0, performans ölçümleri bekliyor. Sıradaki sonuç koşusunda yalnız yeni veya değişen sonuçları resmî skorla eşleştir. Üretim kabulü taraması yeni kanıta kadar kapalı. [Sonuç tablosu ve mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/bea049dc/records/batch-analysis/2026-12-04_2026-12-06/settlement-check-20261204T093946Z)

- **4 Aralık akşam üretim kesimi, 16.32 TRT.** 31 lig/tarih kaydında 96 maçın tamamı başlamamış. 69 maç tam araştırma formuna sahip (4/5/6 Aralık 12/31/26), üretim kanıtı tam maç 0. 384 özgün pazar ve 379 BLOCKED/5 PASS korundu. Yeni üretim skoru, doğrulanmış sonuç, kalibrasyon örneği, EX-G ve EX FINAL 0→0. İlk ortak oran dışı engel onaylı veri alımı; bağımsız form/maç önü belgeleri gelirse yalnız etkilenen maçları kesim öncesi işle. Sonuç eşlemesi normal süre skoru ve resmî çapraz teyit geldiğinde ilerler. [Tam rapor ve mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/239b6461/records/batch-analysis/2026-12-04_2026-12-06/evening-production-delta-20261204T133224Z)

- **Paket kabulü ve tarihsel erişilebilirlik.** form-package-research-v1, mühürlü 88b6c7d8 protokolüyle eşlendi. Yetkili özgün paket ve ayrı örneklem belgeleri eksik; A ve paket kolu tam pencere/maç 0. 6.820 özetin en erken arşiv yakalaması 24 Kasım 14.46 TRT, en geç hedef başlangıcı 23 Kasım 23.00 TRT. Bu paketten zamanda uygun girdi bulunan hedef 0, eğitim/doğrulama/test ve üretim kalibrasyonu örneği 0. Güncel 96 maç / 384 pazar 16.32 TRT durumuyla taşındı; yeni üretim ve FINAL 0. Sonraki somut girdi tarihli birincil paket ve bağımsız örneklem belgeleri. [Rapor ve mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/41af722c/records/batch-analysis/2026-12-04_2026-12-06)

- **Tarihsel skor yayın zamanı denetimi.** 6.670 tamamlanmış skorda 4.328 bitiş olayı ve 2.342 tamamlanmış durum gözlemi var. Bunlar özgün skor sürümünün yayın zamanı değil. Önbellekte özeti doğrulanan 447 final olayından hiçbirinin yakalaması son hedef başlangıcından önce değil; 439 yanıttaki lastUpdatedAt sürüm/yayın kanıtı sağlamıyor. Zamanında belgelenen skor, bağımsız test tahmini ve üretim kalibrasyon örneği 0/0/0. Koşu model eğitiminden önce kapatıldı. Sıradaki girdi hedef başlangıcı öncesinde yayınlandığı kanıtlanabilir final skor sürümü veya aynı içeriği taşıyan doğrulanabilir tarihli arşiv. [Denetim ve mühür](https://github.com/keremsengir78-stack/EX-v43-Motor/tree/0f72f1e6/records/batch-analysis/2026-12-04_2026-12-06/historical-publication-audit-20261204T134013Z)

- **Güncelleme kuralı.** Her tamamlanan analiz, sonuç denetimi veya karar değişikliğinden sonra bu bölümü güncelle. Son işi, geçerli kuralları, çalışma dalı ve arşiv commitlerini, mühürleri, bekleyen doğrulamaları ve sıradaki somut adımı yaz. İş yarım kalırsa son tamamlanan adımı ve engeli kaydet. Devir kaydını işlemin yürütüldüğü dala commit edip gönder ve commit bağlantısını son yanıta ekle.

## Yeniden başlama protokolü (sayfa yenileme / yeni sohbet)
1. Önce bu dosyayı **GitHub’daki ilgili çalışma dalından** oku; sonra README, ilgili kod, testler ve GitHub commit/CI durumlarını doğrula.
2. Önceki konuşma, hafıza ve raporları yalnızca **aday kanıt** say. GitHub'da mevcut commit ve testlerle karşılaştır; eski sonuçları yeni tamamlanmış çalışma gibi gösterme.
3. Her turda: **veri doğrulama → hesaplama → kalibrasyon → test → düzeltme**. Yapılan ile planlananı ayır; başarısız işlemde alternatif yöntem dene, sonuç alınamadıysa engeli kaydet.
4. Görev için yetkilendirilmiş geliştirme, PR veya araştırma dalında çalış. Sonuç kanıtını ayrı arşiv dalına kaydet. **`main` dalına yazma veya birleştirme yapma.**
5. Otomatik düzeltme **beklemede**, manuel çalışma **aktif**. Kullanıcı ayrıca onaylamadıkça kendiliğinden düzeltme döngüsü açma.
6. EX FINAL için tüm zorunlu veri, bağımsız kaynak, saha örneklemi, hesap izi, kalibrasyon, Tur-2 ve Auto-Control kapıları gerçekten geçilmelidir. Eksik kanıt varsa FINAL kilitli kalır.
7. Her anlamlı commit sonrası GitHub CI durumlarını oku; yalnızca doğrulanan sonucu bildir. Her işin sonunda bu dosyanın **Güncel devir kaydı** bölümünü güncelle.

## Korunacak teknik kararlar
- EX v4.3: takım gücü %50, maç koşulları %30, dış etkenler %20. Bu ağırlıklı puanlar tek başına kalibre edilmiş olasılık değildir.
- Ev/deplasman: ilgili saha son 5 %40, son 10 %30, mevcut sezon %20, önceki sezon ilgili saha %10; geçmiş sezon verisi gerçek maçlardan tamamlanır.
- Pazarlar bağımsız: 2.5 ÜST → KG VAR → MS1/MS2; PUP toplu karar katmanında, kullanıcının talebiyle.
- 1.19 ve altı oran PASS; 1.20 ve üzerindeki negatif EX-D tek başına PASS sebebi değil.
- Fikstür/kaynak kilidi, skor dağılımı, milli ara etkisi, Tur-2, Auto-Control ve eksiklik kilidi korunur.
- Kaynak zaman damgası, SHA-256 izi, çelişki halinde durdurma, yeniden üretilebilirlik ilkeleri korunur.
- Eksik hesap izi veya kalibrasyon varsa güven yüzdesi/EX FINAL uydurulmaz.

## Önceki sayfadan devralınan, yeniden doğrulanması gereken kayıtlar
- 72. geliştirmede 22/22 test; Premier League 430/430; 50 maç bağımsız doğrulama bekliyor. **Tarihsel bildirimdir, mevcut güncel durum olduğu varsayılmaz.**
- Bir denetimde 48 eşleşme / 25 uyuşmazlık; 16'sı Almanya. **Tarihsel örneklem; canlı sayı olarak sunulmaz.**
- Başka bir kesitte 12/21 doğrulama, 9 eksik (La Liga 4, Bundesliga 3, Premier League 2) raporlanmıştı. **Farklı kesit; 48/25 ile birleştirilmez.**
- Önceki testlerde son 5/10 saha örneklemi, bağımsız kaynak ve kalibrasyon eksikleri nedeniyle FINAL kapalı tutuldu.
- `ex_secondary_review_summary.py` ve `ex_germany_review_export.py` araçları ile GitHub Actions denetim raporu iş akışı geliştirildi. Bunların gerçek rapor üretimi ayrıca doğrulanmalıdır.

## Bilinen dal/iş akışı tutarsızlığı
- 2026-11-22'de `main` üzerindeki `.github/workflows/ex-data.yml` dosyasına raporları geliştirme dalına yayımlayan commit `eb219f410b531e13c9241bfebe38fff131342a4c` yazıldı. **Bu işlem kullanıcının `main` değiştirilmesin kuralıyla çelişiyor.** Bundan sonra `main` üzerinde yeni değişiklik yapma; önce kullanıcı onayı veya güvenli düzeltme planı gerekir.
- Raporların `reports/latest_secondary_review_summary.json` ve `reports/latest_germany_unresolved_review.csv` yollarına gerçekten yayımlandığı **henüz doğrulanmadı**. GitHub Actions artifact ve repo raporları yoksa yeni kaynak doğrulaması yapılmış sayılmaz.

## Son doğrulama
- 2026-11-22: `f7f48d40066f5e0aa80d339b77f58c0c2bb669e2` için GitHub durumları: syntax/safety/full/regression **4/4 success**.
- 2026-11-22: `main` iş akışı değişikliği commit `eb219f410b531e13c9241bfebe38fff131342a4c` dosyadan okunarak doğrulandı; Actions çalışması ve rapor üretimi **doğrulanmadı**.
- Yeni geliştirme commitlerinin CI'si ayrıca kontrol edilmelidir.
- **Sonraki somut iş:** Geliştirme dalında veri kaynağı/denetim çıktısını gerçek olarak erişilebilir kıl; mevcut `reports/` dosyalarını GitHub üzerinden ara; 25/16 gibi tarihsel sayıları ancak yeni kanıtla güncelle.

## Kalıcılık ilkesi
GitHub kodu + bu kayıt + commit SHA + CI + tarihli denetim kanıtı = devam için kaynak. Sohbet belleği tek başına doğrulama değildir. Her tamamlanan adımın commit SHA'sı ve test durumu bu dosyaya eklenmelidir.

## 2026-11-22 hızlı eksik giderme turu
- `ffc5bd7d31e3e77d9327421ed6d8b397a394feb5`: inceleme özetinde alias önerileri ve bağımsız kaynak hataları korunuyor.
- `0579c9783c840e1e2b4b6de1f00e397009c6ddd4`: bu alanlar ve hatalı kanıt biçimleri için regresyon testi eklendi.
- Bu commitlerin CI sonucu henüz doğrulanmadı. Canlı denetim raporları hâlâ erişim/doğrulama bekliyor; EX FINAL kilitli.

## 2026-11-22: Gerçek denetim raporları erişilebilir
- GitHub Actions `45029537883` durum kaydı: ingest=success, review=success, evidence_published=true, audit_status=BLOCKED, EX FINAL=false.
- `reports/latest_pipeline_status.json` doğrudan okundu. 2025-26/2026-27 çoklu lig denetiminde **1845** uyuşmazlık; Almanya (`de.1`) **339**. Bunlar önceki 25/16 örneklemiyle karşılaştırılmamalıdır.
- `reports/latest_germany_unresolved_review.csv` okundu: 339 satırın **74**'ü `SECONDARY_SAME_DAY_SHARED_TEAM`, **265**'i `SECONDARY_DATE_PRESENT_NO_TEAM_MATCH`. 74 kayıt, yalnızca adlandırma/aday karşılaştırmasına elverişlidir; doğrulanmış maç değildir.
- Kaynak inceleme raporları artık depoda; kalan iş, lig bazlı kontrollü alias incelemesi, bağımsız skor ve tarih eşleşmesi, ikinci tur test/kalibrasyondur. EX FINAL kilitli.

## 2026-11-22: Almanya alias aday raporu
- GitHub Actions run `45029715005`, kaynak commit `adf53aa7bbb189251746754fc7087314ddfe4bb4`: ingest/review başarılı, evidence_published=true, Almanya uyuşmazlık=339, otomatik çıkarılmış **16** alias adayı (`reports/latest_germany_alias_candidates.json`). Hepsi MANUAL_REVIEW_REQUIRED; otomatik onay yok.
- `7dfa827cd098fece1985e4d408ea9276fed676a5`: çakışan çoklu isim eşleştirmelerine `mapping_conflict` bayrağı eklendi.
- `4f0f5bee80fd664d95767b3dc5ac165019d38c0c`: çelişkili eşleştirme testi. Yeni commitlerin CI sonucu henüz doğrulanmadı; yayımlanmış 16 aday eski şemadadır, sonraki iş akışında conflict alanı bekleniyor.

## 2026-11-22: İzole Almanya gölge testi
- 16 adaylı rapor doğrulandı, mapping_conflict=0, EX FINAL=false.
- `ex_germany_alias_pilot.py` adayları yalnızca izole test haritasına dönüştürür; onaylı alias dosyalarına yazmaz. `tests/test_germany_alias_pilot.py` güvenlik regresyonlarını içerir.
- `a6ed4f3eed876ebca9b9f485a6d9b73b231e6181` gölge karşılaştırma iş akışını ekledi. `b4f083d04b3dda0f3aa8cbaabdbfe9faab90af1e` gölge adım sonucu ve çıktı varlığı teşhisini ekledi.
- Son kontrol anında `reports/latest_germany_shadow_comparison.json` henüz yoktu; gölge testin sayısal etkisi **doğrulanmadı**. Sonraki turda `reports/latest_pipeline_status.json` ve ilgili Actions run logunu kontrol et.

## 2026-11-22: 5'li toplu çalışma, Almanya gölge test doğrulaması
- GitHub Actions `45030047515` raporu: ingest/review/shadow/offline_shadow=success; evidence_published=true; audit_status=BLOCKED.
- Kaynak Almanya unmatched=339, aday haritalı izole gölge unmatched=8, gölge farkı=331; gölge skor çelişkisi=0 ve kaynak hata listesi boş. Bu **331 bağımsız doğrulanmış maç değildir**. Offline inceleme: 36 tekil isim adayı, 0 doğrulanmış skor, 339 kayıt halen doğrulama bekliyor.
- `ex_germany_shadow_metrics.py` yeni sayısal ve EX FINAL güvenlik kontrolünü uygular; `tests/test_germany_shadow_metrics.py` regresyonları eklendi; `ex-review-sync.yml` doğrulanmış metrikleri ayrı rapora yazar ve yoksa CI başarısız olur.
- Son değişikliklerin yeni CI ve `reports/latest_germany_shadow_validated_metrics.json` çıktısı henüz teyit edilmedi. Onaylı alias map değişmedi; EX FINAL kilitli.

## 2026-11-22: 5'li toplu devam, kalan gölge uyuşmazlıklar
- Önceki metrik doğrulama işi `45030131008` başarıyla yayımlandı: 339 baseline, 8 shadow, 331 yalnızca gölge farkı, 36 isim adayı, 0 bağımsız doğrulama, 0 gölge skor çelişkisi. EX FINAL=false.
- `ex_germany_shadow_remaining.py` izole gölge denetiminin 8 kalan kaydını tam ayrıntılarıyla çıkarır; toplamlar tutmazsa reddeder.
- `tests/test_germany_shadow_remaining.py` iki regresyon testi eklendi.
- `ex-review-sync.yml` yeni `reports/latest_germany_shadow_remaining.json` dosyasını yayımlayacak ve eksikse çalışmayı başarısız sayacak.
- Yeni CI sonucu ve kalan 8 kaydın gerçek listesi **henüz teyit edilmedi**; sonraki turda kontrol edilmeli. Asıl 339 kayıt halen doğrulama bekliyor.

## 2026-11-22: Kalan sekiz Almanya gölge kaydı
- Gerçek `reports/latest_germany_shadow_remaining.json` sekiz kaydın tamamını yayımladı; hepsi 2026-27/de.1. Dört kayıtta `SC Paderborn 07` / `Paderborn`, dört kayıtta `SV 07 Elversberg` / `Elversberg` isim farkı görüldü.
- `ex_germany_remaining_candidates.py` mevcut adaylarla çapraz karşılaştırıp yeni adayları yalnızca manuel inceleme için çıkarır. Testi `tests/test_germany_remaining_candidates.py`.
- Workflow `reports/latest_germany_remaining_candidates.json` raporunu yayımlayacak. Son CI sonucu henüz doğrulanmadı. Hiçbir isim eşleştirmesi veya skor onaylanmadı, EX FINAL kilitli.

## 2026-11-22: 38. tur, genişletilmiş Almanya gölge testi
- CI 4/4 success ve gerçek `45030317436` raporu: 16 ilk aday + 2 yeni manuel aday (`SC Paderborn 07`→`Paderborn` 4 destek, `SV 07 Elversberg`→`Elversberg` 3 destek).
- Elversberg'in 4 gölge uyuşmazlığından biri, diğer tarafın adı da değiştiği için tekil aday çıkarma testinde sayılmadı; bu skor doğrulaması değildir.
- `ex_germany_shadow_merge.py` 16+2 adayın çakışmasız, onaysız birleşimini oluşturur; `tests/test_germany_shadow_merge.py` koruma testidir. Workflow yalnızca ayrı gölge denetimi yürütür, `reports/latest_germany_expanded_shadow.json` üretmeyi dener.
- Son CI ve genişletilmiş gölge sonuçları henüz doğrulanmadı. Onaylı eşleştirme dosyaları ve EX FINAL kilidi değişmedi.

## 2026-11-22: Hızlandırılmış toplu tur, 18 aday gölge testi
- Gerçek CI `45030430515` (commit `f2a67dc`): dört custom check success, expanded_shadow_step success, evidence_published=true. Almanya baseline unmatched 339, ilk 16 aday gölgesi 8, 18 aday genişletilmiş gölge 0, skor çelişkisi 0, kaynak hata listesi boş. `independently_verified_added=0`, `aliases_approved=false`, `ex_final_allowed=false`.
- `ex_germany_expanded_validation.py` sıralı sayısal kontrol, aday sayısı, eşleştirme çakışmaları, kaynak hatası ve EX FINAL kilidini doğrular; `tests/test_germany_expanded_validation.py` negatif regresyonları eklendi.
- Workflow `reports/latest_germany_expanded_validated.json` üretmek ve yoksa CI başarısız saymak üzere güncellendi.
- Son değişikliklerin CI sonucu ve yeni doğrulanmış raporu henüz teyit edilmedi. Diğer liglerdeki uyuşmazlıklar (toplam 1845, Almanya 339) ve gerçek bağımsız kaynak kanıtı çözülmedi.

## 2026-11-22: Hızlandırılmış çok ligli uyuşmazlık incelemesi
- Almanya genişletilmiş gölge `reports/latest_germany_expanded_validated.json` yayımlandı: 339→0 yalnızca aday isim eşleştirmesiyle; 18 aday, 0 bağımsız doğrulama, EX FINAL kilitli.
- `ex_multileague_alias_candidates.py` İngiltere, İspanya, İtalya ve Fransa için toplam 1506 başlangıç uyuşmazlığından aynı gün aynı rakip kanıtlı isim adaylarını çıkarır; eşleştirme onaylamaz, skor doğrulamaz. `tests/test_multileague_alias_candidates.py` tamlık testleri eklendi.
- Workflow `reports/latest_multileague_alias_candidates.json` yayımlayacak, sayısal uyuşmazlık toplamını çapraz doğrulayacak, başarısızlığı saklamayacak. Yeni CI/rapor henüz doğrulanmadı.

## 2026-11-22: 40. tur, dört lig gölge karşılaştırması
- Gerçek pipeline `45030681373`: 1506 Almanya dışı uyuşmazlık; en.1=307, es.1=442, it.1=428, fr.1=329. Toplam 14 manuel isim adayı ve tamamı fr.1; 0 otomatik onay, 0 skor doğrulaması.
- `ex_multileague_shadow_map.py` adayları yalnızca izolasyon amaçlı ikincil→birincil isim haritasına çevirir; `tests/test_multileague_shadow_map.py` güvenlik testleri eklendi.
- Workflow dört ligi ayrı `ex_other_shadow` dizininde denetleyecek ve `reports/latest_multileague_shadow_comparison.json` yayımlayacak. Son CI ve gölge sonuçları henüz teyit edilmedi; EX FINAL kilitli.

## 2026-11-22: 41. tur, dört lig için hata nedeni ayrıştırma
- Önceki 14 manuel adayın tamamı Fransa (`fr.1`); İngiltere, İspanya, İtalya için tek tarafı eşleşen aday yok. Başlangıç dağılımı: en.1=307, es.1=442, fr.1=329, it.1=428.
- `ex_multileague_diagnostics.py` her ligde `source_presence_status` dağılımını ve sınırlı örnekleri tamlık denetimiyle çıkarır. `tests/test_multileague_diagnostics.py` eklendi.
- Workflow `reports/latest_multileague_diagnostics.json` dosyasını yayımlamak ve yoksa CI başarısız saymak için güncellendi.
- Önceki dört lig gölge raporu ve bu tur CI henüz teyit edilmedi. EX FINAL kilitli, hiçbir yeni skor bağımsız doğrulanmadı.

## 2026-11-22: 42. tur, bağımsız kaynak inceleme sırası
- `reports/latest_multileague_diagnostics.json` gerçek CI `45030861642` ile yayımlandı: en.1 222 aynı gün ortak takım / 85 aynı gün takım yok; es.1 114 / 328; fr.1 146 / 183; it.1 87 / 341. Toplam 1506 başlangıç uyuşmazlığı. Gölge 14 Fransa adayıyla 329→0, diğer üç lig 1177 kaldı.
- `ex_multileague_review_queue.py` tüm 1506 kayıt için deterministik öncelik sıralaması üretir, ilk 100 kaydı ayrı raporda yayımlar; `tests/test_multileague_review_queue.py` eksik veri testleri eklendi.
- Workflow `reports/latest_multileague_review_queue.json` raporunu yayımlamayı ve yoksa CI'yi başarısız saymayı zorunlu kılar. Son CI ve yeni rapor henüz teyit edilmedi. EX FINAL kilitli.

## 2026-11-22: 43. tur, bağımsız kaynak kuyruğu sertleştirmesi
- `ex_multileague_review_queue.py` yinelenen maçları reddeder; deterministik sıralama sürümü 2 ve öncelikli ilk 100 kaydı sunar.
- `ex_multileague_queue_validation.py` kuyruk ve tanı raporu toplamlarını karşılaştırır. Negatif regresyonlar eklendi.
- Workflow `reports/latest_multileague_queue_validated.json` raporunu üretmek ve yoksa CI başarısız saymak üzere güncellendi. Yeni CI henüz doğrulanmadı. EX FINAL kilitli.

## 2026-11-22: 44. tur, CI tanı raporu güvenliği
- `320bec952d66dfa8cd049d4f80444a7399f305e7` için 4/4 kontrol başarılı; run `45031102253` gerçek audit ve `non_germany_queue_validated=true` raporunu yayımladı. `latest_multileague_queue_validated.json` kontrol edilebilir.
- Önceki başarısız test koşusunda `ingest_step=skipped` olmasına rağmen `latest_pipeline_status.json` üzerine yazılmıştı. Workflow `a0a16ccd` artık ingest skipped ise yayımlamayı durdurur ve kapanış kontrolünde `run_id` ile aktif workflow kimliğini karşılaştırarak eski raporun yeni sonuç gibi kullanılmasını reddeder.
- Bu son CI korumasının workflow sonucu henüz teyit edilmedi. 1177 üç lig uyuşmazlığı, 0 bağımsız skor onayı ve EX FINAL kilidi korunuyor.

## 2026-11-22: 45. tur, gölge sonrası gerçek inceleme kuyruğu
- `a0a16ccde454f25f1e76cf33c411d537f334825f` 4/4 CI başarılı; `45031178981` raporunda ingest/review/shadow success, `non_germany_queue_validated=true`, 1845 başlangıç ve gölgede Almanya 0, Fransa 0, diğer üç lig 1177 uyuşmazlık. 0 bağımsız skor onayı.
- `ex-review-sync.yml` dört lig gölge audit çıktısından `ex_secondary_review_summary.py` ile ayrı tamlık raporu, ardından `ex_multileague_review_queue.py` ile ilk 100 gölge-sonrası gerçek inceleme kaydı üretecek. `reports/latest_multileague_shadow_review_queue.json` yayımlanacak, sayısı mevcut `multileague_shadow_comparison.json` ile karşılaştırılacak. Rapor/CI henüz teyit edilmedi.
- EX FINAL kapalı; gölge ad eşleştirmeleri onaylanmış bağımsız skor doğrulaması değildir.

## 2026-11-22: 46. tur, gölge-sonrası inceleme ve çapraz aritmetik
- `9d2d719ed4ad23e8c5432e322a5ece124176fdc1` için CI 4/4 başarılı. `reports/latest_multileague_shadow_review_queue.json` 1177 toplam / ilk 100 öncelikli maç / queue_version=2 olarak yayımlandı.
- `ex-review-sync.yml` şimdi gölge audit dosyasından ayrı `reports/latest_multileague_shadow_diagnostics.json` üretiyor.
- `ex_multileague_shadow_validation.py` ve testleri lig toplamlarını, 0 skor çelişkisini, 0 kaynak hatasını, 0 bağımsız doğrulamayı, onaylanmamış alias ve EX FINAL kilidini doğruluyor. `reports/latest_multileague_shadow_validated.json` için zorunlu CI kontrolü eklendi.
- Son geliştirme CI sonucu henüz teyit edilmedi. EX FINAL kapalı.

## 2026-11-22: 47. tur, kalan üç lig için kaynak önceliklendirme
- `86d7672ebeaf5d4f3c2ae23f776cdbb25418cc68` 4/4 CI başarılı; `45031405859` raporu `non_germany_shadow_validated=true` ve `reports/latest_multileague_shadow_validated.json` toplam 1506→1177, isim eşleşmesi 329, 0 bağımsız skor onayı gösterdi.
- `ex_multileague_priority_plan.py` İngiltere/İspanya/İtalya kaynak uyuşmazlıklarını aynı gün ortak takım ve aynı gün takım bulunamaması nedenlerine göre, doğrulanabilir öncelik puanıyla sınıflandırır. Hatalı/eksik/çift kayıtlar reddedilir. `tests/test_multileague_priority_plan.py` eklendi.
- Workflow `reports/latest_multileague_priority_plan.json` üretimini ve CI kilidini içeriyor. Bu tur CI sonucu henüz teyit edilmedi. EX FINAL kapalı.

## 2026-11-22: 48. tur, öncelik planı çapraz doğrulaması
- Önceki `6ca5e85c1bd064d2a6b5cefd5afdcd7d28a34804` 4/4 CI başarılı. En son yayımlanan audit eski `d000790f` koşusuna ait; yeni öncelik raporu henüz yayımlanmış olarak teyit edilmedi.
- `ex_multileague_priority_validation.py` ve regresyon testleri; gölge toplamı, üç lig kaynak nedenleri, tüm bucket sayıları, öncelik ağırlıkları, yinelenme ve EX FINAL kilidini çapraz doğrular.
- Workflow `reports/latest_multileague_priority_validated.json` yayımlamayı ve yoksa CI'yi başarısız saymayı zorunlu kılar. Bu turun yeni CI sonucu henüz teyit edilmedi. Bağımsız skor onayı 0.

## 2026-11-22: 49. tur, kaynak doğrulama için 50'li kayıt partileri
- `4bc4e44057bd960610b090e56666cca79e489dd6` 4/4 CI başarılı; `reports/latest_multileague_priority_plan.json` yayımlandı. Öncelik grupları İtalya tarih var/eşleşme yok 341, İngiltere aynı gün ortak takım 222, İspanya tarih var/eşleşme yok 328, İspanya ortak takım 114, İtalya ortak takım 87, İngiltere tarih var/eşleşme yok 85.
- `ex_multileague_review_batches.py` ve testleri gölge-sonrası 1177 eşleşmeyen maçı deterministik 50'li partilere ayırır, çift/eksik/bilinmeyen kaynak kayıtlarını reddeder; skorları onaylamaz.
- Workflow `reports/latest_multileague_review_batches.json` yayımlar, sayısal tamlığı denetler ve eksik raporda CI'yi başarısız sayar. Bu turun CI sonucu henüz teyit edilmedi. EX FINAL kapalı.

## 2026-11-22: 50. tur, 24 inceleme partisinin kimlik bazlı tamlık kilidi
- `bc9039bcc40020aff467621c11e0f4dfaf5d8df2` 4/4 CI başarılı; `reports/latest_multileague_review_batches.json` 1177 maçın 50'li 24 partisini yayımladı (son parti 27 kayıt). Skor onayı yok.
- `ex_multileague_batch_validation.py` kaynak gölge raporundaki her maçın lig/sezon/tarih/ev/deplasman kimliğini yayımlanan tüm partilerle birebir karşılaştırır; çift, eksik, sırasız ve onaylanmış gibi işaretlenen kayıtları reddeder. Testleri eklendi.
- Workflow `reports/latest_multileague_batches_validated.json` ve zorunlu CI tamlık kontrolünü ekledi. Bu yeni CI henüz teyit edilmedi. EX FINAL kilitli.

## 2026-11-22: 51. tur, parti içerik parmak izleri
- `e505a73a175ee54ae529b902c56e21d5b00d218a` 4/4 CI başarılı; 50'li 24 partinin kimlik doğrulama raporu kontrol sırasında henüz yayımlanmış değildi.
- `ex_multileague_batch_manifest.py` her inceleme partisinin kaynak maç kimliklerini SHA-256 ile özetler; skor onayı verilmez. Değişiklik algılama ve güvenlik regresyon testleri eklendi.
- Workflow `reports/latest_multileague_batch_manifest.json` raporunu ve zorunlu CI yayım kontrolünü içerir. Yeni sürüm CI/yayın teyidi bekliyor. EX FINAL kapalı.

## 2026-11-22: 52. tur, SHA-256 parmak izi bağımsız yeniden hesaplama
- `a7bbb985fd1c4d1ccd3608dd844e3e657484b583` 4/4 CI başarılı; kontrol sırasında SHA-256 manifest raporu henüz yayımlanmamıştı.
- `ex_multileague_manifest_validation.py` her parti hash'ini özgün maç listelerinden yeniden hesaplar, değiştirilmiş ve eksik manifestleri reddeder. Regresyon testleri eklendi.
- Workflow `reports/latest_multileague_manifest_validated.json` üretimini ve zorunlu CI kilidini içerir. Yeni CI sonucu henüz teyit edilmedi. EX FINAL kilitli.

## 2026-11-22: 53. tur, gerçek bağımsız kaynak kanıt kayıtlarına geçiş
- `ee8b7f15dc51b4e661e21fcdb3fe870334d9a0f9` 4/4 CI başarılı. Hash manifesti yayımlandı; ayrı hash doğrulama raporu kontrol anında henüz yayımlanmadı.
- `ex_multileague_evidence_ledger.py` ve testleri ilk 50 maç için ayrı kaynak URL/sağlayıcı/erişim tarihi, bağımsız takım ve skor alanları ile üç teyit bayrağını boş ve false başlatır. Bu aşama veri toplamaz, skor doğrulamaz.
- Workflow `reports/latest_multileague_evidence_ledger_batch1.json` raporunu güvenlik kilidiyle yayımlamak üzere güncellendi. Yeni CI ve yayın sonucu henüz teyit edilmedi. EX FINAL kapalı.

## 2026-11-22: 54. tur, ilk 50 kaynak kanıt kaydının güvenlik doğrulaması
- `c6d6ecf7cbfe9bb0cd8c57bd7c85fbbb27fe9d81` 4/4 CI başarılı; `reports/latest_multileague_manifest_validated.json` 24/24 SHA-256 hash doğrulaması yayımlandı.
- `ex_multileague_evidence_validation.py` kanıt defterindeki lig/sezon/tarih/takım kimliklerini özgün 50 maçla birebir denetler; kaynaksız URL, skor, yanlış durum ve sahte teyit reddedilir. Regresyon testleri eklendi.
- Workflow `reports/latest_multileague_evidence_validated_batch1.json` yayımlar ve eksik doğrulamada CI kilidini korur. Yeni CI sonucu henüz teyit edilmedi. EX FINAL kapalı.

## 2026-11-22: hızlandırılmış kaynak eşleştirme turu
- Meta raporlar yerine 1177 açık maç için gerçek football-data.co.uk sezon CSV verisinden aynı günün maçlarını bulup ev/deplasman isim benzerliğine göre sıralayan `ex_multileague_candidate_resolution.py` eklendi.
- `tests/test_multileague_candidate_resolution.py` farklı günün skorunun alınmamasını ve otomatik onay verilmemesini sınar.
- CI `reports/latest_multileague_source_candidates.json` raporunu üretmeye ayarlandı. Kaynak eşleşmesi sadece inceleme adayıdır, bağımsız skor onayı değildir. Yeni CI ve yayımlama henüz doğrulanmadı.

## 2026-11-22: 56. tur, gerçek kaynak adaylarının sayısal ölçümü
- `ad4d65a1e4d0de8cbcf8d44a1bc2b8a9453eaaf3` 4/4 CI başarılı; 1177 maçın aday raporu yayımlandı, ilk 50 kanıt kaydı doğrulandı. Aday raporu büyük olduğundan konektör çıktısı tam okunamadı.
- `ex_multileague_candidate_summary.py` her lig için aynı gün adayları, hiç aday bulunmayanlar, yüksek isim benzerliği ve kaynak hatalarını ayrı sayar; skor onayı üretmez.
- Regresyon testleri, CI yayın entegrasyonu ve `reports/latest_multileague_candidate_summary.json` eklendi. Yeni CI henüz teyit edilmedi.

## 2026-11-22: 58. tur, birebir kaynak eşleşme adayları
- `ex_multileague_unique_candidates.py` aynı gün, iki takımda yüksek isim benzerliği ve ikinci adayla güvenli fark koşullarını sağlayan kayıtları seçer. Bir kaynak maçına iki ayrı ana maç talip olursa ikisi de elenir.
- Regresyon testleri, CI entegrasyonu ve `reports/latest_multileague_unique_candidates.json` yayımı eklendi. Bunlar yalnızca inceleme adayıdır; bağımsız skor teyidi sıfır ve EX FINAL kapalı.
- Yeni sürüm CI ve rapor yayımı henüz teyit edilmedi.

## 2026-11-22: kaynak raporu yayımlama hatasına karşı zorunlu kilit
- GitHub Actions CI 4/4 geçmiş olsa da en son okunan pipeline status `d9b5353...` çalışmasına aitti ve aday özet/benzersiz aday raporları henüz depoda yoktu. CI sonucu ile gerçek kaynak doğrulama ayrı tutuluyor.
- `722078d1fdc6956c37766d92eb2019ab132fe3f1` workflow güncellemesi, kaynak aday/özet/benzersiz aday çıktıları yoksa açık hata verir; yayımlanan küçük özet ve benzersiz aday raporlarını son fail-closed aşamasında zorunlu kılar.
- 1177 açık kayıt, bağımsız skor onayı 0. Yeni workflow çalışmasının sonucu henüz teyit edilmedi.

## 2026-11-24: UCL 5. hafta araştırma doğrulaması

- Başlangıç dalı `df9767a3b31547e99491cbde4845b60312961521`. Önceki kod, aynı yerel ESPN/OpenFootball ham verileriyle 18 maçta 7 başlangıç hesabı üretti. Yeni kod 5.004 benzersiz yerel maç satırıyla 14/18 kalibre edilmemiş araştırma hesabı üretti. Sadece OpenFootball kullanılan karşılaştırmada kapsama 1/18'den 9/18'e çıktı.
- UEFA ve ESPN 18/18 fikstürün ev/deplasman ve UTC başlama saatinde örtüştü. İlk dört haftadaki 72/72 skor tarih ve saha yönüyle eşleşti. Ham dosyalar ve SHA-256 kayıtları araştırma çıktısında tutulur.
- Yerel lig karşılaştırmasında 1.179 tam skor eşleşmesi bulundu. Portekiz'de 16 Mayıs 2026 Moreirense–AVS skor kaydı iki kaynakta farklı olduğu için örneklemden çıkarıldı. Diğer tek kaynaklı satırlar araştırma verisi olarak kaldı.
- Slovan Bratislava–Real Betis, Sabah–Barcelona, Slavia Praha–Villarreal ve Shakhtar Donetsk–Fenerbahçe için ilk takımın yerel lig örneklemi eksik. ESPN istekleri 400/403 döndürdü. OpenFootball ve denenen Football-Data uzantıları 404 döndürdü. Alternatif kulüp/lig sayfalarına çalışma ortamından yapılan doğrudan istekler 403 ile engellendi.
- Ligler arası güç düzeltmesi ve kalibrasyon bekliyor. Lig gücü katsayısı uygulanmadığı raporda açıkça işaretli. Ana motorun 75 adaylı denetiminde 75 inceleme açık ve 0 otomatik sertifikasyon var. EX FINAL kilitli.
- Yerelde 829 unittest, Python derleme, beş depo denetimi ve 26 pipeline/entegrasyon smoke testi çalıştı. Başlangıç commit'i `a2375c7` için GitHub status 11/11 başarılı. Önceki araştırma çalışması `45356418996` başarılı.

## 2026-11-24: PR #2 kaynak tekrar oynatma ve dört pazarlı denetim

- `20f34fa` UEFA 403 durumunda URL ve SHA-256 kontrollü tarihli HTML maç kesitini tekrar işler. Ham yanıt ve kesit hash'leri ayrıdır. Arsenal–Dortmund dahil 18 fikstür ve ilk dört haftanın 72 skoru ESPN karşılaştırmasından geçer. Kaynak modu raporda belirtilir. Bu commit'in GitHub araştırma ve regresyon işleri başarılıdır.
- UEFA'nın takım bazlı resmi sayfası canlı alternatif olarak eklendi. Bu sayfanın 90 kaydı yerelde maç günü sayfasıyla aynı çıktı. Çelişkili yinelenen maç kimlikleri kabul edilmez.
- Git commit kimliğine sabitlenmiş OpenFootball Çekya ve Soccerway Ukrayna kaynakları karantina raporuna eklendi. Yerelde Slavia Praha için 9, Shakhtar Donetsk için 13 güncel sezon adayı var. Eksik önceki sezon ve bağımsız eşleşme nedeniyle motor veri setine aktarılmadılar. Dört açık maçla araştırma kapsamı 14/18.
- Lig gücü deneyi, 54 teyitli maçla rakip ve saha etkisini göz önüne alarak 18 ileri tarihli maçı sınadı. Kare hata 10,98568 ve saha avantajı referansı 10,76166. Düzeltme uygulanmadı.
- Ana motorun Tur-2 karşılaştırması artık tüm hesap izini denetler. Geriye dönük temel model denetimi dört pazarda Brier ve gerçekleşme sıklığını çıkarır. Yerel çalışmada pazar başına 1.063 maç incelendi. Kalibre EX-G kabulü için bağımsız, işlem zamanında dondurulmuş tahmin kanıtı bekliyor.
- 18 UCL kaydı üretim karar ağırlıkları, Tur-2 ve Auto-Control üzerinden denetlendi. 18/18 yeniden hesap uyuştu ve 18/18 Auto-Control kilitli kaldı. Doğrulanmış maç koşulları, dış etken, oran, bağımsız yerel lig kanıtı ve kalibrasyon olmadan PUP ve EX FINAL kapalı.

## 2026-11-24: PR #2 maç önü veri paketi ve skor karşılaştırması

- Shakhtar Donetsk için 13 güncel UPL maçının saha, tarih ve skorunu Soccerway dosyasıyla kulübün sonuç kaydı arasında eşleştirdik. Önceki sezonun 15 iç saha maçı Terrikon ile RSSSF ve iki kulüp maç raporundan kontrol edildi. Kaynak URL ve kayıt konumları `research/ucl/shakhtar-domestic.json` içinde. Shakhtar–Fenerbahçe örneklemi 5/10/13/15, genel başlangıç hesabı 15/18. Önceki sezon deplasman verisi bu pakette eklenmedi.
- 18 maçın UEFA kadro tahminleri, bildirilen eksikleri ve şüpheli oyuncuları ile ESPN stadyum ve son maç örnekleri toplandı. Son maç sayısı gösterilen örneklemle sınırlı. Tahmini kadro, doğrulanmış rotasyon veya yorgunluk puanı kabul edilmez. `reports/ucl_matchday5_prematch_2026_11_24.json` oranları, ham kaynak URL ve özetlerini içerir.
- DraftKings/ESPN gözleminde MS1 ve MS2 için 18'er, tam 2.5 ÜST için 4 oran var. KG VAR ve diğer 14 tam 2.5 ÜST oranı açık. Real Madrid MS1, Atlético MS1 ve Barcelona MS2 1,19 veya altında kaldı (PASS). EX-G ve EX-D hesaplanmadı.
- Bekleyen 75 tarihsel skor ESPN ham içeriklerinde tarih, ev/deplasman ve skorla 75/75 eşleşti. Sağlayıcı üst veri zinciri sertifikasyonu açık. `reports/external_2627_espn_content_reconciliation.json` kayıt başına kaynak işaretçisi içeriyor.
- Dört pazarın temeli 1.063 geçmiş maçtan hesaplandı. 4 Eylül 2026 öncesinde 368 eğitim, aynı gün ve sonrasında 695 holdout maçı kullanıldı. MS1 düzeltmesi iyileşmedi. KG VAR farkı yaklaşık 0,000006, 2.5 ÜST ve MS2 farkları da sınırlı. Deneme, geçmişe dönük üretilmiş başlangıç tahminidir. Kalibre EX-G sertifikası veya üretim katsayısı verilmedi.
- Lig gücü alternatifi eğitim maçlarının küçültülmüş gol farklarını kullandı. Holdout MSE 10,96943 ve saha avantajı referansı 10,76166. Sonuçlara uygulanmadı. EX FINAL kilitli.

- Slovan Bratislava için 15 güncel lig ve 16 önceki sezon iç saha lig skoru ikinci kaynakla eşleşti. Ev/deplasman ve skor için BeSoccer kullanıldı. Bir günlük gösterim farklarında yerel kulüp takvimi veya Eurofotbal tarihi korundu. Slovan–Betis eklendi, kapsama 16/18 ve 24 Kasım fikstüründe 9/9 oldu.
- Sabah için Terrikon/Trivela ile 11 güncel, Terrikon/BeSoccer ile 17 önceki iç saha skoru teyit edildi. Slavia için kulüp kaydı/BeSoccer ile 15 güncel ve 17 önceki iç saha skoru teyit edildi. 9 Mayıs 2026 Sparta maçı idari 0:3 olduğu için oynanmış gol örneklemine alınmadı. Son kapsam **18/18**, 5.123 lig satırı. Yeni kulüplerin önceki sezon deplasman kayıtları bu fikstürlerde kullanılan iç saha örnekleminin dışında. Fikstür başına başlangıç hesabı, eksik fiyat ve karar ayrımı `reports/ucl_matchday5_research_status_2026_11_24.json` içinde.
- Dört yerel lig arşivi önceki sezonun deplasman skorlarıyla da tamamlandı. Slovan 15 güncel/32 önceki, Sabah 11/33, Slavia 15/34 oynanmış, Shakhtar 13/30. Motor 5.187 lig satırıyla yine 18/18 başlangıç hesabı üretti. Genişletilmiş arşiv geri testte üç maç daha açtı. İstenen 1.063 maçlık deney ve güncel 1.066 maçlık deney aynı raporda duruyor.
- İkinci piyasa kaynağı MatchPulse, 18 fikstürün tamamında tam 2.5 ÜST ve KG VAR için bookmaker adıyla fiyat gösterdi. `reports/ucl_matchday5_market_comparator_2026_11_24.json` içinde derlendi. Bookmaker son güncelleme zamanı ve doğrudan kaynak teyidi eksik olduğu için bu fiyatlar üretim odds lock'a aktarılmadı.

## 2026-11-24: PR #2 matematiksel modelleme ve maç önü tekrar oynatma

- `run_ucl_model_integration.py` bugünkü 9 maçın mevcut kayıtlarını ağ erişimi olmadan tekrar oynatır. ESPN ve UEFA ham kayıtlarının SHA-256 özetleri kontrol edilir. Fikstür ve oran kapıları çalıştırılır. Skor dağılımı ve dört pazarı, bağımsız Poisson skor ızgarası dahil Tur-2 ile tekrar hesaplanır. Kaynaklar `ucl_research_output` altında saklanan önceki arşivdir.
- 18 takım için 7/14 günlük gözlenen asgari maç sayısı, son görülen başlama saatinden geçen sürenin üst sınırı, son teyitli yerel maç tarihi ve UEFA'nın bildirdiği eksik/şüpheli sayıları çıkarıldı. Örneğin Slovan’ın ESPN özetinde son görülen maç 504 saat önce, yerel kayıt ise 21 Kasım. Rotasyon ve oyuncu önem ağırlığı için oyuncu kimliği, iki teyitli ilk 11 ve önceki dakika verisi gerekli.
- 1.066 yerel maçta 204 eğitim, 245 doğrulama ve 617 ileri tarihli test ayrıldı. Dört pazarda referans, logit sabit düzeltme, Platt ve yük özellikli Platt karşılaştırıldı. Platt 2.5 ÜST ve KG VAR’da seçildi ve 54 sonraki UCL maçında da Brier hatasını düşürdü. Yerel testte haftalık bootstrap aralıkları sıfırı içeriyor. MS1/MS2’de referans seçildi. Maç yükü eklenen yöntem seçilmedi ve üretim parametresi yayımlanmadı.
- Lig gücü için 36/18/18 kronolojik ayrımda standart ridge, yüksek ceza ve uç gol farkı kırpılmış ridge, saha avantajı referansıyla karşılaştırıldı. Doğrulama referansı seçti. Lig katsayısı uygulanmadı.
- Dokuz maçta Tur-2 tutarlı, fikstür kilidi doğrulanmış, 20 fiyat kapısı geçerli. KG VAR için 9, tam 2.5 ÜST için 7 doğrudan fiyat eksik. %50/%30/%20 bileşimi için doğrulanmış pazar bazlı bağlam ve takım gücü ölçeği bekliyor. Araştırma takım gücü katkısı, maç başı engel ve çözüm ile EX-D önkoşulları `reports/ucl_matchday5_model_integration_2026_11_24.json` içinde. EX-G/EX-D boş, PUP/EX FINAL kapalı.

## 2026-11-24: EX-G, piyasa değeri ve FINAL kapılarının ayrılması

- Onaylı pazar kalibrasyonu `ex_decision.assess_markets` içinde yalnız %50/%30/%20 kanıt skorunu tüketir. Piyasa fiyatı EX-D tarafında ayrıca değerlendirilir. Kalibrasyon kaydı bu sürümde boş. Test, onaylı eşleme yerine geçici bir test eşlemesi kullanarak fiyat ve kesin kadro olmadan EX-G hesaplandığını gösterir. EX-D için aynı pazarın geçerli oranı gerekir. 1,19 ve altı PASS kuralı ile 1,20 ve üzerinde negatif EX-D'nin tek başına PASS oluşturmaması korunur.
- Bugünkü dokuz maçın yeni raporu başlangıç hesabı, kalibre edilmemiş araştırma olasılığı, EX-G ve FINAL durumlarını ayırır. Kesin ilk 11 önkoşul değildir. Gözlenen maç yükü, bildirilen eksikler ve saha bilgisi mevcut. Pazar bazlı doğrulanmış takım gücü, maç koşulu ve dış etki puanları ile onaylı kalibrasyon eksik. Oran replay uyuşmazlığı yalnız ilgili piyasa kontrolünü etkiler. Auto-Control ve PUP/FINAL yetki sınırları korunur.
- Varsayılan tekrar oynatma mevcut deneyleri çalıştırmaz. Önceki model deneyleri ayrı raporda kalır. Karar katmanlarının raporu `reports/ucl_matchday5_decision_stages_2026_11_24.json`.

## 2026-11-24: Ortak tarihsel özellikler ve bileşen testi

- 5.187 maçlık tarihli arşivden iki takımın da önceki yerel maç tarihi 4.982 kayıtta, iki takımın 10 maçlık ilgili saha penceresi 2.515 kayıtta çıkarıldı. Ana motor ve UCL aynı özellik çıkarıcıyı kullanır. Hedef maçın günü ve sonraki skorlar girdiye girmez.
- Dört pazar için saha gerçekleşme sıklıkları, son 5–10 maç gol farkı değişimi, dinlenme ve yerel fikstür yükü ayrı adaylar olarak sınandı. Birleşik aday da denendi. Karşılaştırma, aynı 979 maçta 173 eğitim, 271 doğrulama, 535 kronolojik test ve 54 UCL aktarım maçıyla yapıldı. Referans kimlik ve Platt arasından doğrulama döneminde seçildi.
- MS1 saha sıklığı hem yerel Brier (0,22009 → 0,21979) hem UCL Brier (0,29264 → 0,29159) değerini sayısal olarak düşürdü. Yerel %99 haftalık blok aralığı sıfırı içeriyor. 2.5 ÜST yük adayı iki testte kötüleşti, MS2 form adayı UCL'de kötüleşti ve KG VAR mevcut referansta kaldı.
- Arşivde seyahat, hava, saha değişikliği, zaman damgalı oyuncu durumu ve tüm müsabaka takvimi için yeterli tarihsel kanıt yok. Adayların hiçbiri üretimde doğrulanmış puan ya da kalibrasyon olarak kaydedilmedi. EX FINAL ve PUP sınırları korundu. Ayrıntılı rapor `reports/ex_component_experiment_2026_11_24.json`.

## 2026-11-24: Tarihsel kaynak toplama altyapısı

- Python ve GitHub Actions, birden çok takım/sezonun ESPN takvimini ve maç özetlerini bütçeli olarak toplar. UEFA maç önü eksik kaydı SHA-256 doğrulamalı eski yakalamadan tekrar oynatılabilir. Arşiv, geçmiş ve yeni yakalamaları ayrı tutar.
- Arsenal ve Dortmund pilotu 44 farklı takvim maçı gösterdi. Seçilen tarih aralığında beş müsabakadan 14 maçın özeti ve 579 oyuncu satırı alındı. 539 satırda nominal normal süre çıkarıldı. ESPN doğrudan dakika vermedi. 14 özet saha verisi sağladı. Hava ve seyahat kanıtı bulunmadı.
- Bütçe duraklaması 8 istek, devam 9 yeni istek ve 8 önbellek okuması, tamamlanmış tekrar 0 istek ve 17 önbellek okuması ile doğrulandı. Son kayıtlar önceki model araştırmalarını değiştirmez. Bağımsız maç önü ve sonuç kapsamı henüz %50/%30/%20 model doğrulaması için yetersiz.
- Çalıştırma bilgileri `docs/EX_HISTORY_COLLECTION.md`, ölçümler `reports/ex_history_collection_pilot_2026_11_24.json` içinde.

## 2026-11-24 — Toplu tarihsel veri çalışması

- 36 UCL takımı için 72/72 takım-sezon takvimi alındı. Beş ana EX ligiyle birlikte 222/222 takım-sezon yanıtı ve tekil 4.177 tamamlanmış maç gözlendi. Aynı planın tekrarında 223 önbellek kaydı kullanıldı ve yeni ağ isteği yapılmadı.
- Yerel sekiz bölümlü toplamada 462 özet doğrulandı ve 3.715 özet sonraki bütçeye kaldı. Özetlerin 208'i 2025, 254'ü 2026 sağlayıcı sezonuna ait. Nominal süre aritmetiğine uygun 819 takım toplamının tamamı 990 dakika verdi.
- Ortak özellik çıkarıcı, kaynağın analiz kesiminden önce gözlendiğini kontrol ederek fikstür aralıklarını, 14 günlük görünür maç yükünü ve oyuncu sürelerini çıkarır. Open-Meteo 403 döndürdü. Kayıtlı sahalarda bir coğrafi mesafe hesaplanabildi. Bağımsız model kalibrasyonu için kanıt yetersiz.
- Toplu çalıştırma `.github/workflows/ex-history-bulk.yml`, yöntem ve devam talimatları `docs/EX_HISTORY_COLLECTION.md`, ölçümler `reports/ex_history_bulk_2026_11_24.json` içindedir.

## 2026-11-24 — Toplu tarihsel toplamayı sürdürme

- Korunan önbellekten ilk devam turunda 654 eski ve 320 yeni özet doğrulandı. Toplam 974/4.177, kalan 3.203. Nominal süreye uygun 1.723 takım toplamının tamamı 990 dakikaydı.
- Sekiz bölümde en çok iki eşzamanlı işi koruyarak bölüm başına bütçe 100'e çıkarıldı. Kaynak hataları ve bekleme kayıtları sınıflandırılıyor. NASA POWER hava alternatifi, diğer 11 lig için genişleme yapılandırması ve ana motorun iki skor kuyruğu için günlük kanıt toplayıcısı eklendi.

## 2026-11-24 — Onuncu çalışma paketi

- Özet, hava ve skor önbellekleri aynı bölüm anahtarlarıyla korunarak genişletilmiş profil çalıştırıldı. Sezon tabloları doğrulanabilen ek liglerin katılımcıları planla birleştirildi. ESPN kapsamı bulunmayan ligler için mevcut iki kaynak bağlantılı kulüp listeleri ayrı kısmi kanıt olarak eklendi.
- EX ve UCL girişleri, takım kimliği ile eşleşen dakika, yük, dinlenme ve saha gözlemlerini aynı zamana duyarlı özellik çıkarıcıdan alır. Dokuz UCL tekrarı ve dört pazarın Tur-2 ve Auto-Control doğrulaması çalıştırıldı. Sonradan edinilen tarihsel arşiv, maç önü kalibrasyon girdisi sayılmaz.
- Ayrı Bundesliga skor adaptörü, daha geniş hava örneklemi ve kulüp yayınlarına dayanan dört belgelenmiş seyahat gözlemi eklendi. OpenLigaDB ve ESPN içerik eşleşmeleri kaynak bağımsızlığı onayı vermez.

## 2026-11-24 — On birinci çalışma paketi

- Ham 6.820 özet, skor defteri ve plan Actions'ta ağsız olarak tekrar işlendi. Tamamlanmış maçlardan elde edilebilen veriler ve gerçek maç önü yakalama gerektiren veriler ayrı tutuldu. Kronolojik pazar deneyleri ve skor kaynakları arasındaki tekil fikstür kapsamı araştırma çıktısına eklendi.
- Maç öncesi ESPN yakalama işi, zamanı doğrulanmış ham kayıtları gelecekteki değerlendirmeler için saklıyor. Dört ek ligde resmî oyuncu ve kadro kaynakları dokümante edildi.

### Kalıcı arşiv ve haftalık doğrulama

- `EX prospective operations` iş akışını maçlar başlamadan önce `mode=capture`
  ve UTC fikstür tarihiyle çalıştır. Onaylı 13 müsabaka sorgulanır. Arşivlenen
  araştırma tahminleri EX-G ve EX FINAL alanlarını doldurmaz.
- Haftalık envanter için `EX weekly research evidence` akışına UTC pazartesi
  tarihini ver. `artifact_ids` alanına kalıcı hale getirilecek arşiv paketlerini
  virgülle ayırarak yaz. Kaynak GitHub makbuzu, ZIP özeti ve her dosyanın SHA-256
  özeti doğrulanır. Maç önü veri, araştırma tahmini, doğrulanmış sonuç ve
  sonuç kaynağı ayrı indekslenir. Aynı paketin tekrar yazımı etkisizdir ve
  içerik değişikliği reddedilir. Depo yöneticisi yetkileri için Git dalına
  ayrıca koruma uygulanması gerekir.
- `mode=settle` kalıcı tahmin paketlerini kendisi okur. Bağımsız resmî
  kontroller varsa `official_run_id` ver. Resmî kanıtı bulunmayan sonuçlar
  geçici defterde tutulur ve ileriye dönük ölçüme katılmaz. Yeni sonuç
  paketinin kimliğini sonraki hafta kalıcı arşiv çalışmasına ekle.
  Yeni günlük analiz, ham kaynağıyla arşivlenmiş ve tahmin kesiminden
  önce doğrulanmış sonuçları geçmiş hesaplarına ekler.
- Haftalık rapor yayımlanmış fikstürü, mühürlenmiş araştırma tahminini ve
  tam takım gücü penceresini ayrı sayar. Fikstür envanterinde başarısız
  kaynak günleri ayrıca listelenir. 23–29 Kasım 2026 UTC örneğinde 91/91
  sorgudan 128 fikstür görüldü. Bu sayı lig ve kupa takvimine göre değişir.
- Süre senaryoları, 2.317 geriye dönük satır içindeki uygun 503 satırın
  13 haftalık eşleştirilmiş Brier farkını kullanır. Hafta içi örneklem
  büyüklüğü `m` ve varsayımsal korelasyon `rho` için göreli varyans
  `rho + (1 - rho) / m` ile ölçeklenir. Haftalar arası bağımsızlık
  planlama varsayımıdır. Kesin kabul testinin haftalık güven sınırı ve
  ileriye dönük veri koşulları ayrıca uygulanır. Tam üç bileşenli
  modelin süresi, uygun ileriye dönük pilot oluştuğunda hesaplanabilir.
- Akışlar elle başlatılabilir. Yeni zamanlayıcı tanımlanmadı.

### Paket 20 — günlük araştırma ve arşiv çalıştırma

- `python run_ex_prospective_pipeline.py --daily-capture YYYY-MM-DD --historical-facts /path/to/historical-facts.jsonl --domestic-packs /path/to/restored-ucl-packs --prior-settlements /path/to/restored-settlements --cache pregame-cache --output-dir forecasts`
  onaylı 13 müsabakayı tarar, ham kanıtı ve günlük dört pazar karar kaydını
  yazar, hesaplanan başlangıçları Tur-2 ve Auto-Control üzerinden geçirir.
  İlk çalıştırmada `--historical-facts` yerine `--plan` ve `--history`
  ile doğrulanabilir ham özetler kullanılabilir.
- UCL'nin maç günü 5 yurtiçi sonuç arşivi, yalnızca kayıtlı iki takım ve UTC
  başlama saati eşleştiğinde kullanılır. Sonuçlar `daily-analysis.json`
  dosyasında kalır. Dondurulan venue5 kalibrasyon defterinin örneklem
  ölçütlerine dahil edilmez.
- `mode=cycle`, kendisinin ürettiği arşivleri SHA-256 doğrulaması yapan
  yazıcıya otomatik iletir. Geriye dönük özetlerden üretilen 6.820
  normalleştirilmiş kayıt kaynak özetleriyle birlikte sayısal parmak
  izlerini tutar. Ham dosya sağlama doğrulama ve yeni ham geçmiş
  yükleme yolu açıktır.
- Günlük ve haftalık arşiv iş akışlarında cron tanımları hazırdır.
  GitHub Actions `schedule` olayı ancak varsayılan dalda bulunan akışta
  çalışır. Bu depoda varsayılan dal `main` olduğundan PR üzerindeki
  cron tanımları kendiliğinden çalışmaya başlamaz. Geliştirme dalında
  `workflow_dispatch` ile aynı işler çalıştırılabilir.
- `ex-evidence-archive` korumasını bir depo yöneticisi GitHub
  Settings → Branches veya Rules → Rulesets altında bu dala özel
  tanımlayabilir. Zorla gönderimi ve silmeyi engelle, normal hızlı ileri
  Actions yazımını açık tut. REST kullanılıyorsa depo için
  Administration: write yetkili fine-grained PAT veya GitHub App gerekir.

### Birleştirilmiş paket — kayan arşiv ve bağımsız skorlar

- UCL günlük araştırması takım adından lig tahmin etmez. Maç önü ESPN
  takım kimliği, ilgili sezonun yerel lig kayıtları ve doğru saha yönüyle
  eşleşir. Birden fazla güncel lig veya eksik pencere başlangıç hesabını
  engeller. 5. maç günü arşivi yalnızca doğrulanan fikstürlere geri dönüş
  sağlar. Mühürlenmiş haftalık skor tablolarından alınan yeni sonuçlar
  yalnızca araştırma takım gücü geçmişine girer.
- `run_ex_rolling_validation.py --facts ... --examples ... --output ...`
  kalıcı arşivden 6.820 özet ve 2.317 referans satırıyla kronolojik
  karşılaştırma yapar. Bu arşivdeki 255 bitmiş UCL maçının 34'ünde kayan
  yerel lig başlangıcı, sekizinde karşılaştırılabilir venue5 referansı
  bulundu. Son test dilimindeki üç maç üretim kararı için yetersiz.
- Haftalık rapor 48 saatlik maç önü penceresi henüz açılmayan maçları
  erişim paydasından ayırır. Maç özeti erişilemese bile mühürlü maç önü
  fikstür tablosu sonuç takibini başlatabilir. Haftalık cron raporu
  arşiv yazıcısına kendisi iletir.
- `mode=source-audit` gerçek resmî sayfaları toplar ve ham kanıtı
  saklar. DFL, LaLiga, KNVB, Eliteserien ve UEFA kaynakları ile
  Fransa'da Marsilya arşivi desteklenir. Belçika güncel hafta ve
  bilinen maç belgeleriyle, Portekiz eşleştirilmiş maç belgesiyle
  sınırlıdır. TFF güncel hafta sayfası boş veya gelecek skorları
  kabul etmez.
- Varsayılan dalı değiştirmeden otomatik çalışma için yetkili bir dış
  zamanlayıcı aynı `gh workflow run` çağrılarını PR dalı ref'iyle
  yapabilir. GitHub'da `Actions: write` yetkili GitHub App veya
  fine-grained PAT ile çalıştırılır. Bu pakette bir dış zamanlayıcı
  kurulmadı ve varsayılan dal ayarı değiştirilmedi.

### Paket 21 — dış zamanlayıcı ve arşiv dalı yetkileri

1. Dış zamanlayıcının çalışacağı ortamda Python ve GitHub CLI kurulu olmalı.
   GitHub App kurulum token’ını veya yalnız bu depoya erişen fine-grained
   PAT’i `GH_TOKEN` gizli değişkenine koy. **Actions: write** yetkisi ver.
2. Geliştirme dalından `python run_ex_archive_dispatch.py` ve
   `python run_ex_archive_dispatch.py --weekly` ile komutları önizle.
   `--execute` doğrudan çalıştırır. Günlük komut UTC bugün, yarın ve
   ertesi günün tahtalarını tarar. Maç önü 48 saat sınırı korunur.
   Haftalık komut önceki haftayı raporlar ve arşiv yazıcısına gönderir.
   Bu kurulum `main` içindeki yerleşik cron tanımına bağlı değildir.
3. GitHub deposunda **Settings → Rules → Rulesets → New ruleset →
   New branch ruleset** yolunu aç. Durumu **Active** yap.
4. Hedef dal desenini yalnızca `ex-evidence-archive` olarak belirle.
   **Restrict deletions** ve **Block force pushes** kurallarını etkinleştir.
   Normal Actions yazımı için **Restrict updates** ve zorunlu pull request
   seçeneklerini bu kuralda açma. Kaydet ve dal ekranındaki koruma durumunu
   doğrula. REST ile işlem yapılıyorsa **Administration: write** gerekir.

Ortak arşiv yazıcısının kuyruğunu doldurmamak için üç günlük çağrıyı
`--offset 0`, `--offset 1`, `--offset 2` ile ayrı zaman aralıklarına
yay. `--weekly --execute` ayrı bir haftalık çağrıdır.

### Paket 22 — haftalık işletim ve kanıt sınırları

- Önceki bölümdeki dış zamanlayıcı ve GitHub dal koruması adımları birlikte
  uygulanır. Kurulumdan önce `run_ex_archive_dispatch.py` komutlarını
  `--execute` olmadan kontrol et. Bir günlük ve bir haftalık Actions
  çalıştırmasında arşiv yazıcısının başarılı olduğunu doğrula.
- Günlük analiz ve sonuçlandırma `ex-evidence-archive` dalındaki mühürlü
  kayıtlardan başlar. Önceden doğrulanmış skorların ham kaynağı yeniden
  doğrulanır ve sonuç tablosu tekrar sorgulanmaz. Çelişkili skor veya
  maç kimliği arşivden tekrar kullanımı durdurur.
- `run_ex_missed_prematch_audit.py` eski fikstürlerde zamanında çekilmiş
  maç önü özetini arar. UEFA arşivinden doğrulanabilen fikstür kimliği
  ayrı gösterilir. Başlama saati sonrası bir kayıttan geriye dönük
  tahmin veya kalibrasyon örneği üretilmez.
- 13 müsabakanın uçtan uca senaryosu kontrollü kaynak girdileriyle
  sınanır. Gerçek kaynak erişim ve kapsam raporu bundan ayrı tutulur.

### Paket 23 — arşiv aktarımını kurtarma

1. `python run_ex_archive_dispatch.py --recover-since 2026-11-25`
   çalıştır. Komut tamamlanan günlük ve haftalık akışların kayıtlarını
   arşiv dalı indeksiyle karşılaştırır. Planlanan aktarımları ve süresi
   dolan paketleri gösterir. Tarihi gerektiğinde değiştir.
2. Çıktıyı kontrol ettikten sonra aynı komuta `--execute` ekle.
   Arşiv yazıcısı en fazla dört paketi bir seferde işler, GitHub ZIP
   özetini doğrular ve yalnızca arşiv dalına yazar. Bu işlem zamanlanmış
   görev oluşturmaz. Tamamlanana kadar Actions arşiv yazıcısı sonucunu
   kontrol et ve tekrar önizlemeyle eksik paketleri say.
3. İlk kurulum için önceki dış zamanlayıcı ve dal koruması bölümünü
   uygula. Önizleme Actions ve Contents okuma erişimi, tetikleme
   **Actions: write** gerektirir. Dal kuralı **Administration: write**
   yetkisiyle veya bir depo yöneticisi tarafından GitHub ekranında
   ayarlanır. Koruma yalnızca `ex-evidence-archive` dalını hedefler.

### Paket 24–25 — günlük karar kanıtı

- `daily-analysis.json` dört bağımsız pazarın kaynak fiyatlarını ve
  EX-D giriş durumunu, kalibre edilmemiş skor dağılımından ve EX-G
  kanıtından ayrı tutar. Kaynak çalışma yükü ve hava gözlemi varsa
  kaydedilir. Doğrulanmış bileşen puanlarına dönüştürülmez.
- Açık PUP isteği olmayan günlük çalıştırmada Auto-Control PUP
  eksikliği yazmaz. Kesin ilk 11 ve kişisel millî ara etkisi zorunlu
  tutulmaz. Diğer veri, bağımsız kaynak ve kalibrasyon kapıları korunur.
- Günlük araştırmada çelişkili tarihsel maç kendi kimliğiyle
  örneklem dışına alınır. Sonuçlandırma, arşiv bütünlüğü ve FINAL
  kontrolleri katı kalır.

### Paket 27 — Pazar bazında araştırma bileşenleri

Günlük araştırma motoru her pazarda takım gücünü %50, maç koşullarını %30 ve dış etkenleri %20 ağırlıkla değerlendirir. Dört saha ve sezon penceresi %40/%30/%20/%10 ağırlıklarıyla hesaplanır. Karma lig karşılaşmalarında yerel saha ve sezon gol ortalamalarıyla Poisson araştırma tabanı kullanılabilir. Maç koşulları, önceki tamamlanmış maçlardan hesaplanan dinlenme ve 14 günlük maç yükünü pazar bazında düzenlileştirilmiş lojistik modelle puanlar. Dış etken adayı stadyum konumundaki zaman damgalı maç öncesi sıcaklığı, yağış olasılığını ve rüzgârı kullanır.

Kronolojik denetim, kalıcı arşivdeki tarihsel maçları ve doğrulanmış sonuçları kullanır. Hava örnekleri, maç başlamadan önce mühürlenmiş günlük kayıtlardan fikstür kimliği ve kesin başlama saatiyle eşleştirilir. Eğitim, doğrulama ve test günleri ayrıdır. Doğrulama ve test raporları Brier kaybını, on aralıklı kalibrasyon hatasını ve yeterli takvim haftası varsa eşleştirilmiş Brier farkı aralığını gösterir. Üç bileşen de mevcut olduğunda birleşik araştırma puanı hesaplanır. Üretim kabulü ve EX FINAL onaylı kanıt kapılarına bağlıdır.

### Paket 29 — Günlük kullanım ve FINAL kabulü

Günlük araştırma yolu, onaylı yerel lig karşılaşmalarında yeterli arşiv olduğunda aynı lig gol dağılımı da üretir. Geçersiz fikstür tahtası yalnız ilgili ligi, doğrulanamayan maç özeti yalnız ilgili fikstürü etkiler. Yayın öncesi başlama saati dolmuş kayıtlar çıkarılır. Arşiv mühürleme zamanının başlama saatinden önce olması sonuç eşleştirmesinde ayrıca denetlenir.

FINAL kabulünde yazılım tarafında sertifikalı bağlamın, pazar kalibrasyonunun ve bağımsız kanıtın günlük araştırma yoluna bağlanması gerekiyor. Veri tarafında sabit pencereler, pazar oranı ve bağlam kanıtı bulunmalı. İstatistiksel tarafta dört pazarın kalibrasyon ve bağımsız test kanıtı tamamlanmalı. Fikstür kimliği doğrulaması ayrı kapsam taşır. Auto-Control'deki alım durumu ve bağımsız kaynak sayısı ayrı kanıt şartlarıdır. Aynı eksik belge iki kodu tetikleyebilir. Kullanıcı bu kodların arayüzde gruplanmasını değerlendirebilir. Kabul şartları için değişiklik önerilmedi.

Manuel günlük ve haftalık komutlar ile isteğe bağlı dış zamanlayıcı ve arşiv dalı kuralları Paket 21 bölümünde yer alır. Dış zamanlayıcı için depo kapsamlı Actions yazma yetkisi, dal kuralı için depo yönetim yetkisi gerekir.

### Paket 30 — Günlük başlangıç ve arşiv sonuçlandırma

Depo kökünde `python run_ex_archive_dispatch.py --offset 0 --execute` günün kalıcı arşiv, maç öncesi araştırma ve sonuçlandırma çevrimini başlatır. Komut UTC fikstür tarihini ve PR dalını kullanır. Kullanıcı hesabı veya dış işleyici bu depoda Actions çalıştırabilmelidir. Haftalık rapor için aynı komut `--offset 0` yerine `--weekly` ile çalıştırılır. Dış zamanlayıcı ve arşiv dalı koruması için Paket 21 adımları geçerlidir.

Arşivden dönen bir skor çelişkisi ilgili fikstürü sonuçlandırma bekleme listesine alır. Aynı maçın önceki doğrulanmış kopyası da yeniden kullanım listesinden çıkarılır. Diğer maçlar sonuçlandırılabilir. %50/%30/%20 yönteminin sabit ağırlıkları farklı bileşen puanlarıyla regresyon testinde doğrulanır. Üretim kabulü mevcut sertifikalı kalibrasyon ve kaynak kapılarına bağlıdır.

### Performans İyileştirme Modeli V1

Arşivli skorlarla puanlanan rakip gücü, önceki maçların gol oranlarını düzeltir. Geçmiş pencere ağırlıkları korunur. Takımın sezon kalitesi ve güncel formu ayrı hesaplanır. Avrupa kupalarında yalnız maç öncesinde yerel lig kimliği belirlenebilen farklı lig takımları, düzenlileştirilmiş lig katsayısına veri sağlar. Yetersiz lig desteğinde düzeltme uygulanmaz. Düşük skor bağımlılığı araştırma adayı skor dağılımında denenir.

Ayarlar kronolojik doğrulama diliminde seçilir. Bağımsız testte iki yöntem aynı fikstürlerde Brier, Log Loss, kalibrasyon hatası, yüzde 50 karar doğruluğu ve yüzde 65/70/75/80 üzeri isabet üzerinden karşılaştırılır. Önce tamamlanan maçların sonuçları ileri yürüyen geçmişe katılabilir. Sonuçlar tamamlanma zamanından önce kullanılamaz. Tarihsel tekrar ve gerçekten maç öncesi arşivlenen tahminler ayrı kanıt türleridir.

Uygun ileri tarihli maçlarda `EX-V43-POISSON` ve `EX-V43-PERFORMANCE-V1` birlikte kaydedilir. Maç sonrası ve haftalık kayıtlar iki sürümü yalnız bağımsız doğrulanmış skorla eşleştirir. V1 araştırma adayıdır ve EX FINAL karar yoluna dahil edilmez.

### Günlük seçim kapasitesi

Günlük mod, doğrulanmış ham fikstür tahtasındaki benzersiz maç sayısına göre seçilir. Bu sayı maç özeti veya model sonucu bulunmayan doğrulanmış fikstürleri de içerir. Bağımsız ikinci kaynak teyidi, veri desteği listesinde ayrıca aranır.

| Mod | Doğrulanmış maç | Pazar başına | Birleşik farklı maç | Veri desteği |
| --- | --- | --- | --- | --- |
| NORMAL | 0–29 | 3 | 6 | 3 |
| YOĞUN | 30 ve üzeri | 5 | 10 | 5 |

Sınırlar üst kapasitedir. Araştırma sıralaması Tur-2'yi geçen ve pazar PASS kuralına takılmayan referans olasılıklarını kullanır. V1 varsa yanında gösterilir. Birleşik liste her maçı bir kez gösterir. Veri desteği listesi bağımsız fikstür teyidi ve doğrulanmış pazar oranı bulunan maçları, mevcut bileşen sayısı ve doğrulanmış oran kapsamına göre sıralar. Eksik oranlı kayıtlar araştırma listesinde işaretlenir. PUP açık talep edildiğinde bağımsız pazar analizlerinden sonra çalışır ve kendi kurallarını uygular. Günlük kapasite raporu `forecasts/daily-selection.json` dosyasında arşivlenir.
