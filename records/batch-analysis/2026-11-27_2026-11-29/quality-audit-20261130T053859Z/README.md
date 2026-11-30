# 27–29 Kasım 2026 tahmin kalitesi denetimi

30 Kasım 08.33 TRT fikstür kesiminde 103 maçın 97'si sonuçlandı. 26 önceki teyit korundu, 71 yeni skor resmî yayın ile ESPN'de eşleşti. Altı ertelenen maç ölçüm dışında kaldı. Açık skor çelişkisi kalmadı. Monaco yazısındaki giriş metni ile maç fişi arasındaki tutarsızlık ayrı kaydedildi. Son maç fişi, PSG'nin lig özeti ve ESPN 1–3'te eşleşti. Otomatik resmî kaynak girişleri 403 döndürdüğü için resmî yayınlar web üzerinden incelendi. Skor kaynaklarının adresleri TSV'de, önceden çapraz doğrulanmış fikstür kanıtları ve ESPN özetleri JSON'da bulunur. İlk ara rapordaki ESPN ham verisi önceki ayrı arşivde korunur.

## Tahmin karşılaştırması

Üç yöntem her pazarda aynı 80 maça göre ölçüldü. Yöntem sırası özgün, günlük, tahminden önce arşivlenen lig gerçekleşme oranıdır. Tablo Brier / log-loss / 10 eşit genişlikli dilimde kalibrasyon hatasını gösterir.

| Pazar | Özgün | Günlük | Lig oranı |
| --- | --- | --- | --- |
| 2.5 ÜST | .2306 / .6540 / .1128 | .2295 / .6518 / .1091 | .2332 / .6591 / .1132 |
| KG VAR | .2350 / .6628 / .0457 | .2363 / .6656 / .0138 | .2325 / .6578 / .1158 |
| MS1 | .2264 / .6435 / .1002 | .2201 / .6302 / .0975 | .2358 / .6646 / .0778 |
| MS2 | .2356 / .6647 / .0672 | .2263 / .6427 / .0459 | .2498 / .6964 / .0979 |

Yük ve Saha-5'in 31 ortak maçında Yük 2.5 ÜST, KG VAR ve MS1'de, Saha-5 MS2'de daha düşük Brier ve log-loss verdi. MS2'nin 37 ortak maçında eski EX (.1695 / .5176), Elo'dan (.1937 / .5706) daha düşük hata verdi. Bu karşılaştırmalar gözlemseldir. Maç yükünün etkisini tek başına ölçmez.

## Veri ve hata teşhisi

Günlük çıktısı doğrulanabilen 88 maçın 32'sinde Saha-5 kullanıldı. Maç bazında arşivlenmiş ev/deplasman form pencereleri ve sayıları, eksik pencereler, yük girdisi ve model uygunluğu JSON raporundadır. Örneğin Frosinone–Parma'da ev sahibinin son 10 ilgili saha penceresinde altı maç vardı ve önceki sezon ilgili saha penceresi boştu. Yük girdisi vardı. Maç bazında pencere ayrıntısı bulunmadığında eksik örnek sayısı varsayılmadı.

Günlük kapsamda 33 maçta en az bir takım gol atamadı. Arşivli Poisson referansında 23 maçtaki 27 golsüz taraf için gol atma olasılığı skor hücre oranlarından çıkarılabildi. Ortalaması %74,8, 27 tarafın 20'sinde en az %70 idi. Bu ölçüm sonuca göre seçilmiş bir alt kümedir. Sistematik gol olasılığı hatası iddiası için gol atan takımlar da sonraki testte aynı yöntemle ölçülmeli. Saha-5 uygunluk matrisi gol atma olasılığı üretmez.

Günlük 88 maçın hiçbirinde aynı modelin MS1 ve MS2 olasılıklarının bıraktığı beraberlik olasılığı [0,1] aralığının dışına çıkmadı. Arşivli Poisson üçlü dağılımı ve gerçekleşen skorlar maç bazında saklandı. Ev avantajı ve rakip gücü etkisini ayırmak için bağımsız testte aynı lig ve saha koşullarında ev/deplasman gol kalibrasyonu ile üç sınıflı maç sonucu kaybı ayrı ölçülmeli. Oran kapısı 88 günlük maçta KG VAR'da 88, 2.5 ÜST'te 38, MS1 ve MS2'de birer kez BLOCKED idi. Oran eksikliği sonuç ölçümünden veya olasılık hesabından maç elemek için kullanılmadı.

## %70 kapsamı ve izlenecek çalışma

Özgün kayıtlar dört pazar için 97'şer, günlük kayıtlar 88'er ölçülebilir maç içeriyor. ≥%70 sayısı 2.5 ÜST'te özgün 2/97 ve günlük 2/88, MS1'de özgün 1/97 ve günlük 1/88. KG VAR ve MS2 sıfır. Günlük yayımlanan üç aday ayrı ölçüldü ve ikisi gerçekleşti. Tüm model ve pazarlar için dilim örnek sayısı, ortalama p, gerçekleşme oranı ve %95 Wilson aralığı JSON'da. Wilson aralıkları betimseldir ve maç/lig bağımlılığını hesaba katmaz.

Ortak 80 maçta günlük %65–<70 diliminde 2.5 ÜST 8/12, KG VAR 4/6 gerçekleşti. Oranlar dilimin içinde. MS1 örneği yok ve MS2 tek örnek. Dilimi topluca yukarı kaydıracak kanıt yok.

İlk model araştırması KG VAR olmalı. Aynı 80 maçta lig oranı Brier ve log-loss'ta iki EX serisini de geçti. Önce ev ve deplasman gol atma olasılıklarının tüm maçlardaki doğruluğu ayrı ölçülmeli. Yük ve saha geçmişi etkisi aynı fikstürlerde tek değişken grubu çıkarılarak sınanmalı. Geçmiş erken dilimde pazar bazlı lojistik kalibratör öğrenilebilir, sonraki doğrulama diliminde seçim dondurulmalı ve ilerideki bağımsız maç önü mühürlerinde test edilmeli. Eşleştirilmiş haftalık bloklarla Brier ve log-loss farklarının tek taraflı üst güven sınırları sıfırı aşmazken ≥%70 kapsamı ve gerçekleşme güveni birlikte artmalı. Örnek ve hafta kabul koşulları korunur. Aday kotası yoktur.

Üretim kodu, ağırlıklar, eşikler ve özgün mühürler korundu.
