# 2. Bundesliga 15. hafta maç önü bileşen denetimi

10 Aralık 2026, TRT. Normal giriş `./ex-final-run --league de.2 --from-trt 2026-12-11 --through-trt 2026-12-13`. Uygulama tabanı `89a4548a`. Motor, yalnız bu partinin ihtiyaç duyduğu form olayları için mevcut mühürlü girdileri ve eksik olayların DFB–ESPN eşleşmesini kullandı.

- **Takım gücü %50.** Canlı beş maçta lig referansı ve standart form kapısı mevcut. Ağırlıklı üretim için maç, pazar ve kesime bağlı kabul edilmiş takım gücü skoru ile bunu destekleyen kaynak ve zaman kaydı gerekiyor.
- **Maç koşulları %30.** Canlı beş maçta iki kulübün yayımlanma ve alım zamanları doğrulanmış eksik, ceza ve rotasyon belgeleri bekleniyor. On kulüp haber sayfası denendi. Aynı maçla ilişkilendirilen Nürnberg yazısı bağlantısından belge alınamadı. On iki önceki maçın bitmiş statüsü, bu beş maçın 14 günlük maç yükü için topluca eşleştirildi. Tam bitiş saati yerine tamamlanmış durumun alım zamanı üst sınır olarak mevcut. Bu alım iki taraflı bağlam kabulü oluşturmadı.
- **Dış etkenler %20.** Beş maç için stadyum kimliğine bağlanmış doğrulanmış konum ve başlama saatine ait zaman damgalı hava tahmini veya kabul edilebilir eşdeğer belge ile pazar düzeyinde bileşen incelemesi gerekiyor.

Beş canlı maçta ilk ortak açık koşul iki taraflı maç önü bağlamı. Üç bileşenin kabulü dört pazarın her birinde açık. Diğer dört maç sıradaki 48 saatlik kesimlerini bekliyor. Maçların ayrı kesimleri ve pazar kapıları `components.json` içinde yer alıyor. `completion-review.json` hedef müsabakalara bağlanan son maç yükü alımını gösterir.

Normal akışın özgün çıktı ve mühürleri `engine` altında. `prematch-cache.tar.gz` arşivindeki `normal/de2-form` ve ilgili ham kaynaklar sonraki normal koşuda form eşleşmelerini yeniden kullanmak için saklandı. `workload` altındaki kaynaklar ayrı maç yükü alımına aittir. Otomasyonun bir sonraki kesimi 10 Aralık 20.30 TRT. Resmî skor sonrası tekrar ve tekilleştirme denetimi mevcut göreve eklendi. Bu kesimde üretim mührü oluşmadığı için haftalık eşleştiricide sayılacak üretim örneği henüz oluşmadı.
