# Dondurulmuş KG VAR ileri testi — ara kayıt

30 Kasım 08.48 TRT kontrolünde 17 özgün mühürlü maçın tamamı ESPN fikstüründe maç öncesi durumdaydı. Olay kimliği, ev/deplasman takım kimlikleri ve UTC başlama saati önceki mühürle eşleşti. Sonuçlanmış, ertelenmiş veya skor teyidi bekleyen maç yoktu. İlk başlama Göztepe–Trabzonspor, 30 Kasım 19.00 TRT.

75 kaynak sorgusuyla 15 organizasyonun 96 saatlik penceresi yeniden tarandı. 20 uygun zamanlı fikstürden Coventry–Ipswich, Hull City–Nottingham Forest ve Lillestrøm–HamKam tam form eksikliği nedeniyle değerlendirme dışında kaldı. Üç yöntem diğer 17 maçta önceki sayıları aynen üretti. Bu 17 maç özgün mührüyle sayıldı. Yeni benzersiz tahmin sayısı sıfır.

0 ortak doğrulanmış maç ve 0 doğrulanmış TRT haftası var. Brier, log-loss ve gerçekleşme oranı hesaplanamadı. Mühürlü tahminlerde ≥%70 dağılımı aşağıdadır. Kapsamın paydası 17 mühürlü maçtır.

| Yöntem | ≥%70 adet | Kapsam | Ortalama olasılık |
| --- | ---: | ---: | ---: |
| EX Poisson | 1 | %5,9 | %70,10 |
| Lig referansı | 0 | %0 | — |
| Dondurulmuş aday | 3 | %17,6 | %72,36 |

Bu fark gerçekleşme veya performans iyileşmesi kanıtı değildir. İlk kabul noktası en az 100 ortak doğrulanmış maç ve sekiz TRT haftasıdır. Adayın daha geniş yüksek olasılık kapsamı ancak güvenilirlik korunur ve iki hata ölçütü de kötüleşmezse olumlu sayılacaktır.

Betfair Evet/Hayır kataloğunda üç ek eşleşme bulundu. Önceki ikiyle birlikte, 20 fikstürün beşi için katalog kaydı var. Bu sayı kısmi taramada bulunan alt sınırdır. Üç yeni doğrudan ham veri isteği CONNECT 403 döndürdü. Doğrulanmış fiyat sıfır. ESPN tahtalarında da açık Evet/Hayır fiyatı bulunmadı. Oran eksikliği performans örneklemini filtrelemez.
