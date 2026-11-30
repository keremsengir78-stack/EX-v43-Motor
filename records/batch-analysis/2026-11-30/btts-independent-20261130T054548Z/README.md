# KG VAR bağımsız araştırma testi

27–29 Kasım denetimi yalnız araştırma sorusuna gerekçe oldu. Üç günlük örneklem eğitim, aday seçimi, ileriye dönük girdi ve başarı ölçümünün dışında tutuldu. Tarihsel veri yeniden oluşturmadır. Aynı gün sızıntısını ve maç sonuçlanmadan kullanımı mevcut Poisson tekrar oynatması önler. Kesin bitiş bilgisi bulunmadığında yalnız tamamlanmış durumun gözlem zamanı üst sınır olarak kullanılır. Daha sonra toplanan tarihsel özetler eski maç önü mühürleri olarak değerlendirilmedi. Kaynak arşiv 6.820 kayıttan oluşur.

347 maçla 14 Ağustos–22 Ekim arasında eğitim yapıldı. 23 Ekim–23 Kasım arasındaki 206 maç ayrı tarihsel doğrulama dilimidir. Tam form şartı korunur. Bu ölçüm lig geneline genellenmemelidir. Gol atan ve atamayan taraflar birlikte sayılmıştır.

| Taraf | n | Ort. tahmin | Gerçekleşme | Brier | Log-loss | ECE10 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Ev | 206 | %78,30 | %75,73 | 0,1735 | 0,5226 | 0,0372 |
| Dep. | 206 | %74,58 | %71,84 | 0,1870 | 0,5551 | 0,0489 |

İki tarafta yaklaşık 2,6–2,7 yüzde puan fazla tahmin sinyali var. Beş haftalık bu geliştirme örneklemi sistematik hata kanıtı değildir. Önceki 27 golsüz takım gözlemi sonuca göre seçilmişti. Dondurulan ileri test, tüm uygun ev ve deplasman takımlarında bu farkı yeniden ölçecek.

| Yöntem, aynı 206 maç | Brier | Log-loss | ECE10 | %65–<70 n / kapsam / ort. / gerçekleşme | ≥%70 n / kapsam / ort. / gerçekleşme |
| --- | ---: | ---: | ---: | --- | --- |
| EX Poisson | 0,2433 | 0,6795 | 0,0701 | 34 / %16,5 / %67,4 / %73,5 | 18 / %8,7 / %72,7 / %61,1 |
| Önceki lig oranı | 0,2479 | 0,6888 | 0,0821 | 3 / %1,5 / %65,2 / %33,3 | 0 / %0 / — / — |
| Taraf bazlı aday | 0,2503 | 0,6948 | 0,1059 | 43 / %20,9 / %67,5 / %55,8 | 47 / %22,8 / %74,4 / %66,0 |
| Doğrudan Platt | 0,2510 | 0,6953 | 0,1031 | 52 / %25,2 / %67,2 / %69,2 | 18 / %8,7 / %71,7 / %61,1 |

Taraf bazlı aday, iki araştırma adayı arasında doğrulama log-loss'u en düşük yöntemdi. Her tarafın gol atma olasılığı ayrı lojistik dönüşümle düzeltilir ve iki değer çarpılır. Mevcut EX'e göre fark +0,0070 Brier ve +0,0153 log-loss. Lig oranına göre +0,0023 ve +0,0060. Beş haftalık doğrulama için blok aralığı yayımlanmadı. Daha çok ≥%70 tahmin bu aşamada olumlu kanıt değildir.

20 maç önü fikstüründen 17'sinde üç yöntem birlikte hesaplandı. Üç dışlama tam form eksikliğine bağlı. Geçerli tarihsel arşiv son maçları içermeyebildiğinden ilk partide kullanılan tarihsel dosya ve kaynak yakalama saatleri kaydedildi. Aday 1/17 (%5,9) %65–<70 tahminde ortalama %65,01 ve 3/17 (%17,6) ≥%70 tahminde ortalama %72,36 verdi. EX bu dilimlerde sırasıyla 2/17 ve 1/17, lig oranı 0/17 ve 0/17 verdi. Gerçekleşmelerin hiçbiri bu koşuda ölçülmedi. Tahminler ve protokol aynı ileriye dönük mühür altında yer alır. Yeni partilerde hesaplamayı yeniden eğitmeden sürdürmek için arşiv dizinini replay.py'nin --frozen parametresine ver.

Bağımsız testin ilk kabul noktası en az 100 eşleşmiş sonuçla sekiz TRT haftasının tamamlanmasıdır. Brier ve log-loss farkları aynı maçlar üstünden haftalık bloklarla hesaplanacak. Yüksek dilimin kapsam artışı, gerçekleşme güveni ve iki hata ölçütü birlikte değerlendirilecek. Kaynak oranı bu örnekleme filtre olarak girmez.

## KG VAR oranı

20 fikstürün tamamında ESPN tahtası incelendi. 19'unda herhangi bir pazar teklifi vardı, bağımsız KG VAR Evet/Hayır fiyatı 0/20. Betfair'in doğrudan Evet/Hayır ürününde fikstür ve başlama saati eşleşen iki örnek bulundu. Diğer 18 fikstürün Betfair katalog kapsamı ölçülmedi. Doğrudan ham fiyat yakalama HTTP CONNECT 403 verdi. Doğrulanmış fiyat sayısı sıfır. Arama dizinine alınmış fiyatlar, birleşik maç sonucu + KG VAR pazarı ve yayın zamanı doğrulanamayan veri kabul edilmedi. [Benfica–Famalicão](https://www.betfair.com/exchange/plus/football/market/1.265982832) · [Espanyol–Getafe](https://www.betfair.com/exchange/plus/en/football/spanish-la-liga/espanyol-v-getafe-betting-36330648)

21 ilgili birim testi geçti. Uçtan uca araştırma üretimi ve mühür/tahmin zaman kontrolleri ayrıca yapıldı. Üretim kurallarına değişiklik uygulanmadı.
