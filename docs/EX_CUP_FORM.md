# UEFA maçlarında iki kaynakla yerel form tamamlama

`daily-v1 --cup-form-package PAKET` mevcut UEFA fikstürlerindeki eksik takım formu için bir ek kaynak paketini okur. Yerel ligler bu seçenekle bağımsız günlük tahmin kapsamına girmez.

Paketin `pairs.json` dosyası bir dizi içerir. Her satırda `club` (ESPN takım kimliği), `league` (kayıtlı yerel veya UEFA destek ligi), `season` (başlangıç yılı), `timezone` (OpenFootball saatlerinin IANA saat dilimi), `aliases` (incelenmiş OpenFootball adı → ESPN kimliği) ve `primary` / `secondary` alanları bulunur. İki kaynak alanı da `url`, UTC `observed_at` ve `sha256` içerir. Özgün belgeler `raw/<sha256>` dosyalarına yazılır. Birincil belge ESPN yerel takım sezon takvimi, ikinci belge OpenFootball lig sezon JSON'udur.

Motor maç ve takım yönünü, ligi, sezonu, UTC başlangıcını, normal süre skorunu, gözlem kesimini ve belge özetini denetler. Sekonder kaynakta başlangıç saati eksikse ya da birden çok eşleşme çıkarsa kayıt açık kalır. İlk alım paket hazırlığına bağlıdır. Sonraki koşular ham dosyaları yerel paketten okur. Kısmi paket bir takımı veya sezonu tamamlamış sayılmaz. `cup-form-crosscheck.json` eksik takım ve kaynak sonuçlarını listeler.

Çapraz skor eşleşmesi, sağlayıcıların köken bağımsızlığını kendi başına doğrulamaz. Ek kayıtlar V1 araştırma girdisine girer. Üretim form kabulü, EX-G ve EX FINAL mevcut hatlarından geçer.
