# EX açık kriter kuyruğu ve otomasyon devri

Taban 73f9cb4f. 33 satırlık operasyon tablosu ve ortak kuyruk hazırlandı. Arşiv ve talimatta numarası doğrulanabilen altı madde özgün numarasıyla bağlandı. Özgün 33 satırlık başvuru listesi bulunamadığından diğer 27 satır önerilen operasyon eşlemesi ve değerlendirme açık olarak belirtilmiştir. Bu satırlara geçmiş veya yeni renk uydurulmadı.

| Kapsam | Önce | Sonra |
|---|---:|---:|
| Yeşil | 3 | 3 |
| Sarı | 1 | 1 |
| Turuncu | 2 | 2 |
| Kırmızı | 0 | 0 |
| Rengi doğrulanmamış | 27 | 27 |

Öncelik #8 için üç Hollanda tarafının 9/10 ve Schalke'nin 6/10 kanıtı devralındı. Yeni saha sonucu veya yeni başlamamış geçiş maçı bekleniyor. #6 için 17 Aralık UEFA Konferans Ligi 23.00 TRT listesi 51d6e69e arşivinden alındı. 96 saat eşiği 13 Aralık 23.00 TRT. Mevcut V1 görevinin pencere içindeki ilk planlı çalışması 14 Aralık 08.00 TRT. #15 için 0/5 özgün aynı kesim kaydı devam ediyor. Yayın ya da üretim saati belgeli bir tahmin ve aynı canlı kesim gerekiyor.

[Ortak kuyruk](../../ex-open-work-queue.json) sahibi belirtilmiş kayıtları taşır. Görev başlangıcında python -m research.open_criteria_queue pending komutu ilgili görevin çalışılabilir işlerini listeler. WAITING_INPUT ve WAITING_AUTHORITY kayıtlarını yalnız mevcut normal akışın yeni girdilerinde izleyin. Önceki 403 aynı erişim koşulunda tekrar çalıştırılmaz. Aynı kaynak dosyasını tüm bağlı olay/pencere kayıtlarına bağlayın. Bir olay aynı kaynaktan dört pazar için yeniden sorgulanmaz.

Yeni gerçek çıktı geldiğinde önce aynı görevin normal komutuyla doğrulayın. Delta dosyası id, file, observed_at, source, status ve next_trigger alanlarını taşır. Mühürlü çıktı için python -m research.open_criteria_queue apply ARŞİV DELTA çalıştırılır. Aynı dosya özeti bağlı her kayıt için bir kez işlenir. İki çalıştırıcı çakışırsa güncel uygulama dalını yeniden alıp deltayı tekrar uygulayın. Kuyruktaki renk veya durum üretim onayı yerine geçmez.

11 Aralık normal günlük akışının 19 maçlık mühürlü raporu ilk gerçek girdi olarak bağlandı. İlk aktarım bir kayıt güncelledi. İkinci çevrimdışı aktarım sıfır güncelleme döndürdü ve kuyruk dosyasının SHA-256 özeti aynı kaldı. Yeni kuyruk bağlantısının ilk zamanlanmış tetiklemesi bekleniyor.

Yeni kuyruk koşusunda tamamlanan form penceresi, dört pazarı hesaplanan ek maç, aynı kesim hava, yeni yedek fiyat, üretim mührü, resmî eşleşme, V1 onayı ve EX FINAL sayıları 0. Pazar başına üretim eğitim 0/30, dondurma sonrası test 0/100, tamamlanmış TRT haftası 0/8. İlk gerçek uygun üretim mührü ve resmî skor ortak arşive geldiğinde haftalık görev normal eşleştiriciyi iki kez çalıştırır ve tekil örnek sayısını denetler.

[Kriter tablosu](33-kriter.csv) · [Çevrimdışı tekrar](offline-repeat.json) · [Hedefli ve tam test kaydı](tests.log) · [19 maçın özgün günlük pazar tablosu](../ex-six-query-gates-20261211/daily-markets.csv)
