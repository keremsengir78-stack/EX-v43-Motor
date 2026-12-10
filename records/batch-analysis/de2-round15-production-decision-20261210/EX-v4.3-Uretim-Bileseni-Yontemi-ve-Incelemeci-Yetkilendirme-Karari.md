# EX v4.3 2. Bundesliga Üretim Bileşeni Yöntemi ve İncelemeci Yetkilendirme Kararı

**Durum** — Karar bekliyor. Kapsam 2. Bundesliga, EX-v4.3-50-30-20, 2.5 ÜST, KG VAR, MS1 ve MS2. [20 pazarın kaydı](../de2-round15-review-packet-20261210/review-packet.json) özgün kesime, lig referansına ve kaynak pencerelerine bağlıdır.

| Alan | Kodda doğrulanan | Karara yazılacak |
|---|---|---|
| %50 takım gücü | Saha son 5, saha son 10, güncel sezon ve önceki sezon saha örnekleri 0,40 / 0,30 / 0,20 / 0,10 ağırlıklarıyla hesaplanır. İki tarafın değerleri pazar bazında ortalanır. Bu çıktı araştırma kapsamındadır. | Üretimde kullanılacak yöntem, sürüm, pazar kapsamı, eksik veri kuralı ve doğrulama kanıtı. |
| %20 dış etkenler | Araştırma yolunda sıcaklık/30, yağış olasılığı/100 ve rüzgâr/50 ölçeklenir. Kesim öncesi model katsayıları varsa sigmoid ile araştırma skoru üretilir. Beş maçın saatlik tahmini kaynaklıdır. | Üretim pazar fonksiyonu, katsayı sürümü, eğitim kesimi ve doğrulama kanıtı. Hava ölçümü ve pazar etkisi ayrı kararlardır. |
| İncelemeci | Güvenilir APPROVED_PREMATCH_REVIEWS kaydı kapsam, zaman ve skor denetimlerine girer. Hedef maçlarda kayıt ve protokolde atanmış incelemeci bulunmadı. | İncelemeci kimliği, açık görev yetkisi, model/lig/pazar kapsamı, yetki başlangıcı ve imza kaynağı. |
| %30 bağlam | Kod her iki takımda maç yükü, dinlenme ve kaynaklandırılmış important_absences ile rotation bulgularını ister. | Takım başına gerçek yayın/alım zamanı ve tekrar açılabilen kaynakla eksik ve rotasyon incelemesi. |

Kiel'in Pichler sakatlık notu önceki mühürde korunuyor. On kulüp sayfasının fark kontrolünde yeni maçla ilgili resmî açıklama bağlantısı çıkmadı. Rotasyon alanı eksik, boş veya kaynaksız olduğunda kapının kapandığı yürütme provasıyla teyit edildi. Açıklanmamış rotasyon belirsiz olarak kalır.

Yetkili karar ve gerçek maç önü kanıtı geldiğinde normal günlük komut, üç bileşeni ve mevcut ön kabulü geçen pazarın skorunu aynı kesimin lig referansıyla birlikte mühürler. Kalibratör bekliyorsa geçerli skor ELIGIBLE_PRECALIBRATION olur. Başlama vuruşu geçerse açık koşul ve kapanış saati arşivlenir. Maç önü mühür zamanının başlama vuruşundan önce olması zorunludur.

[Kod ve protokol](../../../docs/EX_PRODUCTION_READINESS.md) · [Bağlam doğrulayıcısı](../../../ex_context_evidence.py) · [Araştırma bileşenleri](../../../ex_research_components.py) · [Üretim ön kabulü](../../../ex_production_calibration_samples.py)
