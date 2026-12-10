# UEFA maçlarında iki kaynakla yerel form tamamlama

`daily-v1 --cup-form-package PAKET` mevcut UEFA fikstürlerindeki eksik takım formu için bir ek kaynak paketini okur. Yerel ligler bu seçenekle bağımsız günlük tahmin kapsamına girmez.

Paketin `pairs.json` dosyası bir dizi içerir. Her satırda `club` (ESPN takım kimliği), `league` (kayıtlı yerel veya UEFA destek ligi), `season` (başlangıç yılı), `timezone` (OpenFootball saatlerinin IANA saat dilimi), `aliases` (incelenmiş OpenFootball adı → ESPN kimliği) ve `primary` / `secondary` alanları bulunur. İki kaynak alanı da `url`, UTC `observed_at` ve `sha256` içerir. Özgün belgeler `raw/<sha256>` dosyalarına yazılır. Birincil belge ESPN yerel takım sezon takvimi, ikinci belge OpenFootball lig sezon JSON'udur.

Motor maç ve takım yönünü, ligi, sezonu, UTC başlangıcını, normal süre skorunu, gözlem kesimini ve belge özetini denetler. Sekonder kaynakta başlangıç saati eksikse ya da birden çok eşleşme çıkarsa kayıt açık kalır. İlk alım paket hazırlığına bağlıdır. Sonraki koşular ham dosyaları yerel paketten okur. Kısmi paket bir takımı veya sezonu tamamlamış sayılmaz. `cup-form-crosscheck.json` eksik takım ve kaynak sonuçlarını listeler.

Çapraz skor eşleşmesi, sağlayıcıların köken bağımsızlığını kendi başına doğrulamaz. Ek kayıtlar varsayılan olarak V1 araştırma girdisine girer.

Standart form kabulü için iki ham dosyaya bağlı olay gözlemi ve üretici incelemesi mevcut `APPROVED_FORM_OBSERVATIONS` ve `APPROVED_FORM_LINEAGES` kayıtlarına girilir. Kaynak paketi bu sicilleri değiştiremez. Her gözlem, ham dosya özeti ve gerçek mühür zamanını taşır. İnceleme kaydında asıl üretici, upstream kimlikleri, inceleme belgesi, inceleme zamanı ve ham kaydın lig, kimlik, UTC başlangıcı ve skorunu çıkaran ayrıştırıcı bulunur. Mevcut bağımsızlık kontrolü aynı yayın zincirini, geç gözlemi ve uyumsuz olayı reddeder.

Geçen olay günlük form kanıtında bir kez kabul edilir ve kullanan bütün pencerelerde görünür. Daha önce bütünlüğü doğrulanarak geri yüklenen günlük paketler `--prior-form-reviews` ile verilirse aynı kimlik, kaynak özeti, inceleme ve ayrıştırıcıya ait makbuz yeniden kullanılabilir. `cup-form-crosscheck.json` araştırma eşleşmesi ile bağımsız kabulü ayırır. `form-evidence-batch.json` bağlı form pencerelerini ve yeniden kullanım sayısını gösterir. EX-G, kalibrasyon ve EX FINAL kendi kabul kapılarından geçer.
