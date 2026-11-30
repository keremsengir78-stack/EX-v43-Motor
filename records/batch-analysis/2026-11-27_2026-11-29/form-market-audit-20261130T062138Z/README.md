# Tam form ve marjdan arındırılmış piyasa denetimi

Kaynak temeli 2763b2aa, ea3d1259 ve a4f14f67, 8acadc45, c55d6d5d günlük mühürleridir. 88 maç, her pazarda aynı 88 arşiv olasılığı. Fiyat setinin her ayağı aynı sağlayıcı, ham yanıt ve gözlem zamanından. 1X2 için ev/beraberlik/deplasman, 2.5 için tam ÜST/ALT, KG VAR için Evet/Hayır aranır. Oran marjı her ayağın ham olasılığını set toplamına bölerek çıkarıldı. KG VAR için mühürlü ham veride iki ayak bulunmadı. Daha sonra gözlenen katalog sayfaları yalnız kaynak keşfidir.

| Pazar | Tam set | Ölçülemeyen | Piyasa ≥%70, EX <%70 |
| --- | ---: | ---: | ---: |
| 2.5 ÜST | 50 | 38 | 0 |
| KG VAR | 0 | 88 | Ölçülemiyor |
| MS1 | 87 | 1 | 9 |
| MS2 | 87 | 1 | 1 |

Dört pazarın tamamında ortak set 0/88. 2.5 çizgisinde ölçülemeyen 38 kayıtta tam çizginin iki ayağı da yok. 1X2'de Hamburg–Bayern'in üç ayağı da gözlem havuzunda yok. Ayrışan 10 farklı maç, skorları ve kaynak gözlem zamanları JSON'da. Bunların sekizinde piyasanın işaret ettiği sonuç gerçekleşti. Bu seçilmiş örneklem genel piyasa veya EX üstünlüğünü ölçmez.

32 Saha-5 maçının 31’inde geçmiş açığı vardı. Moreirense–Santa Clara’da form pencereleri tamdı, yük girdisi eksikti. Toplam 30 son 10 ilgili saha ve 32 önceki sezon aynı lig/saha açığı var. 64 ESPN takım-sezon isteği, takım ve saha kimlikleriyle denetlendi. Mevcut sezonun 32 yanıtı doğrulandı. Önceki sezonun 32 yanıtı boş ve istenen sezonu doğrulayan alanı içermiyor. Resmî lig/federasyon kayıtları, önceki sezon pencerelerinin 21'inde (20 maçta) takımın başka ligde oynadığını doğruladı. Diğer 11 önceki sezon penceresinde sağlayıcı veri eksiği devam ediyor. Bu 21 pencerede başka lig kayıtları kullanılmadı.

Sonradan alınan mevcut sezon takvimlerinde arşiv karşılaştırmasında görünmeyen, tarih ve saha yönü uyumlu 32 benzersiz olay bulundu. Hiçbir son 10 penceresi bu kayıtlarla tek başına tamamlanmadı. 32 olayın önceki maç önü kesiminde gözlemlendiğini kanıtlayan kaynak kaydı bulunmadığından tarihsel tekrar hesabına alınmadı. Güvenli geri kazanılan tam pencere ve tam modele geçen maç sıfır. Yeni kayıtlar ileride kullanılabilir, ancak hedef kesiminden önce zaman damgalı olarak saklanmalıdır.

4–6 Aralık saha deneyi için 15 organizasyonun 96 saatlik görünümü tarandı. Uygun hafta sonu fikstürü sıfırdı. En erken gözlenen başlama 4 Aralık 20.00 TRT, pencereye giriş 30 Kasım 20.00 TRT. Bu çalışmada maç önü karşılaştırma tahmini mühürlenmedi. İleri deney protokolü ayrı dosyadadır. Dondurulmuş KG VAR çalışmasına ve üretim kurallarına değişiklik yapılmadı.
