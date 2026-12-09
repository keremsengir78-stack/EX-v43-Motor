# 2. Bundesliga geçmiş form kabulü

`DE2_DFB_ESPN_FORM_V1` 2. Bundesliga geçmiş form pencerelerinde kullanılır.
Motor DFB maç günü HTML'ini ve ESPN maç özeti JSON'unu mühürlü paketlerden
yeniden okur. DFB olay eşlemesi tekil olmalı. Lig ve sezon, ESPN olay
kimliği, takım kimlikleri ve yönü, UTC başlama saati ve normal süre skoru
uyuşmalı. Her iki gözlem kesimden önce alınmalı ve kullanılan form satırı
aynı zaman, yön ve skorla eşleşmeli.

Rapor, kabul edilen olayları `DE2_DFB_ESPN_FORM_ACCEPTED` olarak kaydeder.
Doğrulanmış bağımsız üretici sayacı ayrı tutulur. Eksik veya uyuşmayan
bir olay kendi form penceresini açık bırakır. İnceleme sırasında resmî maç
raporu veya üçüncü üretici kaydıyla farkın kaynağı araştırılır.

İlk paket 108 geçmiş olayı kapsar. Günlük canlı koşu form pencerelerinin
olaylarını tekilleştirir, hazır eşleşmeleri yeniden doğrular ve yalnız açık
olaylar için gerekli DFB maç günüyle ESPN maç özetini toplar. Doğrulanmış
kanıtlar ham belge özetleriyle önbelleğe yazılır. Sonraki koşu yerel
önbellekten veya geri yüklenen maç önü arşivinden bu kayıtları tekrar
kullanabilir. Çevrimdışı yakalama tekrarında yalnız mevcut kanıtlar kullanılır.
Eksik veya çelişkili olaylar gerekçeleriyle toplu raporda görünür.
Güncel maçın alım onayı, bağlamı, ağırlıklı bileşenleri,
kalibrasyonu ve fiyatı ayrı üretim kontrollerinden geçer.
