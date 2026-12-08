# Yayın onayı kapsamı

İncelemeye sunulan dal `research/v1-daily-application`. Bu provada hedefler ESPN 401885024 ve 401885025. Canlı pencere 9 Aralık 2026 20.30 TRT ile 11 Aralık 2026 20.30 TRT arası.

Varsayılan dal yayın onayı, mevcut `ex-prospective-operations.yml` günlük iş akışı ve `ex-weekly-evidence.yml` Salı 09.37 TRT iş akışının çalışması için gereken kodla sınırlı hazırlanmalıdır. İkinci bir zamanlama oluşturulmadan önce aynı işi yapan etkin görev bulunup bulunmadığı tekrar kontrol edilir. Bu kontrol anında bu iki workflow için zamanlanmış GitHub koşusu görülmedi. Zamanlama doğrulaması için başarılı gerçek schedule tetiklemesi ve kalıcı arşiv yazımı birlikte aranır.

Bu pilotun canlı karşılaştırması üretim kuralı incelemesine ayrı sunulur. Üretim kalibrasyonu yalnız yürürlükteki standart kabul kapsamında özgün maç önü üretim mührü, resmî normal süre skoru ve aynı karar kesimindeki lig referansı eşleşirse ilerler.

İlk yetkili koşuda `run-live.sh` kullanılır. Çıktı zaten varsa komut eski klasörü koruyup UTC zaman damgalı, ayrı bir tekrar klasörü seçer. Yeni bağlam veya fiyat bulunamazsa sonraki kontrol için önerilen kesim 10 Aralık 20.30 TRT. Bu kesim bir zamanlama kaydı değildir.
