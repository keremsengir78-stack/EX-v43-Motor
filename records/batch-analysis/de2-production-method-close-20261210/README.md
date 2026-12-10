# EX v4.3 2. Bundesliga üretim yöntemi kapanışı

10 Aralık 2026, 16.31.41 TRT. Uygulama tabanı 4754b5a7, karar d8382f45, inceleme bed24924. Sonuç mevcut yerel kanıt anlık görüntüsünün kapsamındadır. Beş hava belgesi, 184 form eşleşmesi ve 20 pazarın önceki doğrulama kararları yeniden kullanıldı. Yeni kaynak isteği, yeni hesaplanan araştırma tahmini ve üretim kabul değişikliği 0.

## %20 dış etkenler — Doğrulama verisi eksik

71 içerik adresli tahmin indeksi ve iki Git dalının sabitlenmiş ağaçları tarandı. İçerik tekilleştirmesinden sonra 93 günlük belge kaldı. Bilinen beş maç dışarıda bırakıldığında 27–29 Kasım, 4–6 Aralık ve 12–13 Aralık UTC tarihli 22 farklı 2. Bundesliga fikstür kimliği ve 83 maç önü satırı vardı. Hiçbirinde maç önü hava alanı dolu değildi. 18 fikstürün başlama zamanı geçmişti. Bunlardan altısının resmî normal süre sonucu doğrulanabildi. Altısında da aynı kesimin hava tahmini eksik.

11–12 Aralık TRT'deki mevcut beş hava tahmininin stadyum, maç saati, sıcaklık, yağış olasılığı, rüzgâr, kaynak ve SHA-256 doğrulaması önceki pakette tamamlandı. Beş tahmin özgün takım gücü kesiminden sonra alındı ve ayrı yayımlanma veya model üretim zamanı belgelenmedi. Hava alım zamanının gerçek bir sonraki karar kesiminden önce olması ve aynı kesimde takım gücü, maç koşulları ve lig referansının bulunması gerekir. İnceleme anında bu beş maç başlamamıştı. Hava, karşılaştırılan EX girdileri ve resmî normal süre sonucunun birlikte mevcut olduğu pazar örneği 0.

Her pazarda Brier, log-loss, kalibrasyon ve ≥%70 grubunun kapsamı ve gerçekleşmesi ölçülemedi. Katsayı üretilmedi. Yeni kıyas koşusundan önce aynı maçları kullanacak iki model, kronolojik eğitim/ayar seçimi/bağımsız test sınırları ve ölçütler kayda alınmalı. Havasız referansla hava adayının takım gücü ve maç koşulları girdileri bire bir eşleşmeli. Son test açılmadan yöntem, katsayı ve kapsam dondurulmalı.

## %50 takım gücü — Onaya hazır

bed24924 ve 4754b5a7 kayıtlarında beş maçın 20 araştırma skoru, aynı kesimin lig referansı ve kaynak zinciri mevcut. Kodda son 5 ilgili saha, son 10 ilgili saha, güncel sezon ve önceki sezon ilgili saha sırasıyla 0,40/0,30/0,20/0,10 ile ağırlıklandırılıyor. Genel sezon penceresindeki karşı saha 1 ve 2 etiketleri doğru yönde çevriliyor. İki tarafın pazar değerleri ortalanıyor. Önceki çevrimdışı tekrar 20/20 bire bir eşleşti. Mevcut incelemede hesap veya aktarım uyuşmazlığına ilişkin yeni kanıt bulunmadı. Tekrar üretilebilirlik 20/20, yetkili üretim kabulü 0/20.

## %30 maç koşulları — Maç önü kanıtı eksik

| Maç | Önemli eksikler | Ceza araştırması | Yük ve dinlenme | Rotasyon |
|---|---|---|---|---|
| Magdeburg–Nürnberg | İki taraflı kanıt açık | İki taraflı teyit açık | Özgün kesim 0/1 tamamlanma gözlemi, Magdeburg dinlenme kanıtı açık | BELİRSİZ |
| Bielefeld–Kaiserslautern | İki taraflı kanıt açık | İki taraflı teyit açık | Özgün kesim 1/1 tamamlanma gözlemi, tam bağlam onayı açık | BELİRSİZ |
| Hertha–Darmstadt | İki taraflı kanıt açık | İki taraflı teyit açık | Özgün kesim 1/1 tamamlanma gözlemi, tam bağlam onayı açık | BELİRSİZ |
| Kiel–Hannover | Hannover için Pichler sakatlığı kısmi kanıt, iki taraflı inceleme açık | İki taraflı teyit açık | Özgün kesim 1/1 tamamlanma gözlemi, tam bağlam onayı açık | BELİRSİZ |
| Braunschweig–Karlsruhe | İki taraflı kanıt açık | İki taraflı teyit açık | Özgün kesim 1/1 tamamlanma gözlemi, tam bağlam onayı açık | BELİRSİZ |

Tam bağlam ve belirsiz rotasyonla çalışması onaylanmış model bulunmadığından %30 skoru atanmadı. 4754b5a7 karşılaştırmasının 0 ek mühür sonucu geçerli. Rotasyon kuralı değiştirilmedi ve karşılaştırma tekrarlanmadı.

## Bir sonraki girdinin ve yetkili kararın adı

Önce **2. Bundesliga zaman damgalı Open-Meteo maç önü tahmin arşivi ve aynı kesim EX/normal süre eşleştirme paketi** gerekiyor. Her kayıtta yayın veya tahmin üretim zamanı, alım zamanı, stadyum ve resmi olay kimliği, UTC başlangıcı, ham belge özeti, aynı kesim %50/%30 ve lig referansı ile doğrulanmış normal süre sonucu yer almalı. Bu beş hava belgesi için yeni tarama istenmiyor.

Yeterli müstakbel veri ve doğrulama oluşunca **EX v4.3 2. Bundesliga Üretim Bileşeni Yöntemi ve İncelemeci Yetkilendirme Kararı** imzalanmalı. Belge her bileşenin formül sürümünü, kapsam lig ve pazarlarını, katsayı ve eğitim kesimini, kanıt özetini, yürürlük anını, incelemeci atama yetkisinin kaynağını ve imzayı içermeli. Maça özgü görevli incelemesi mevcut güvenilir sicile kapsam ve zaman bağıyla yazılmalı.

Bu kesimde yetkili maç önü incelemesi bulunmadı. Normal günlük komut aynı maçlara tekrar gönderilmedi. Haftalık eşleştiriciye yeni üretim girdisi oluşmadı. Mevcut görev düzeni korunuyor. İnceleme kapandı. Günlük görevler kendi takviminde devam eder.

[Rapor](report.json) · [Arşiv envanteri komutu](audit-archive.py) · [Önceki 20 pazarın karşılaştırması](../de2-component-policy-review-v01-20261210/20-pazar.csv)
