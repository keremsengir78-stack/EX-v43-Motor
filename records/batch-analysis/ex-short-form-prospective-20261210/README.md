# Kısa form ileri testi

İlk araştırma mührü 09 Aralık 17.45.45 TRT. Normal günlük komuta bağlı SHORT-FORM-POISSON-V1 kolu, 10 Aralık için 36 maçta denendi. İki tarafta da son 365 günden saha yönüne göre beş resmi müsabaka kullanır. Son örnek en fazla 90 günlük olmalıdır. Öncelik iki takımın kendi yerel ligi. Bu yol kapalıysa iki taraf için UEFA ana turnuvalarındaki örnekler sınanır. Araştırma ayarları ve örnek seçim kuralı ilk tahminle dondurulmuştur.

15 eş maçta dört pazar hesaplandı, 21 maç açık kaldı. Kapsama yeni eklenen maç 0. Dört maçta altı ham ≥%70 sinyali oluştu. Bunlardan ikisinde motor doğrulanmış ve PASS dışı fiyat buldu. Ham olasılık fiyatı geçtiği hâlde onaylı kalibre olasılık yok. Oynanabilir seçim 0. Önceki 144 pazar yüzdesi ve kararı aynen doğrulandı.

Arşiv girdileriyle ikinci günlük çağrı 15 mührü yeniden kullandı ve yeni tahmin sayısı 0 kaldı. Doğrulanmış ileri test sonucu henüz yok. Haftalık sonuçlar oluştukça pazar bazında ortak Brier, log-loss, kalibrasyon ve ≥%70 gerçekleşmesi, ayrıca lig referansı ve yeni kapsam grubuyla ölçülür. Geçerli fiyat sonuç ölçümünden bağımsızdır.

Sonraki günlük çağrıda bu klasörü mevcut `daily-v1` komutuna `--short-form-addition` ile ekle. Standart sonuç işleme, bu araştırma kolundan yalnızca maç kimliklerini alır. Araştırma skorları üretim sayaçlarına veya onay hattına girmez. Mevcut otomatik görevin bu sürümü çalıştırdığı doğrulanmadı.

1003 yerel test geçti.
