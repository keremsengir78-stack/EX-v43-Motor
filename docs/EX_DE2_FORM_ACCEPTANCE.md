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

İlk paket 108 geçmiş olayı kapsar. Gelecek maçların form pencerelerine yeni
olaylar girdikçe aynı ham doğrulama ile yeni paket hazırlanıp onaylı arşive
eklenmelidir. Güncel maçın alım onayı, bağlamı, ağırlıklı bileşenleri,
kalibrasyonu ve fiyatı ayrı üretim kontrollerinden geçer.
