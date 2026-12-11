# EX maç önü fiyat beslemeleri

Canlı günlük koşu 2. Bundesliga ve üç UEFA kupası için ESPN'e ek olarak
Oddspedia'nın açık maç sayfalarını okur. Bu bağlantı için `curl` bulunmalıdır.
Motor 2.5 ÜST ve KG VAR Evet kartlarında yalnız bahis şirketi açıkça
görünen fiyatları kullanır. Gözlem zamanı HTTP yanıt zamanı ve önbellek
yaşından türetilen sayfa zamanı olarak kaydedilir. Bahis şirketinin
kendi güncelleme zamanı ayrıca varsayılmaz.

Canlı günlük koşu ayrıca `EX_PRICE_FEED_URLS` içinde
boşlukla ayrılmış HTTPS adreslerini okur. Adresteki `{date}` ilgili panonun
UTC gününe çevrilir. Her adres doğrudan aşağıdaki JSON dizisini veya bir
sağlayıcıya ait bu biçime dönüştürülmüş diziyi sunabilir. Sağlayıcının özgün
gözlem saati korunmalıdır.

```json
[
  {
    "league": "de.2",
    "event_id": "401885024",
    "kickoff_at": "2026-12-11T17:30:00Z",
    "home": "1. FC Magdeburg",
    "away": "1. FC Nürnberg",
    "status": "OPEN",
    "period": "FULL_TIME",
    "market": "KG_VAR",
    "selection": "YES",
    "line": null,
    "bookmaker": "Example Book",
    "decimal_odds": 1.75,
    "observed_at": "2026-12-11T16:55:00Z"
  }
]
```

`event_id` motorun kullandığı ESPN kimliğidir. Kaynağa ait diğer kimlikler
besleme tarafından ESPN kimliğine eşlenmelidir. Kabul edilen
pazar/yön/çizgi birleşimleri `2.5_UST/OVER/2.5`, `KG_VAR/YES/null`,
`MS1/HOME/null` ve `MS2/AWAY/null`.

Kullanılabilir bahis şirketlerini `EX_PRICE_BOOKMAKERS` ile virgülle ayırarak
belirleyin. Boşsa mevcut kaynaklardan doğrulanabilen tüm şirketler değerlendirilir.
Tek şirketin farklı zamanlı fiyatlarında en yeni kayıt kullanılır. Aynı zamanlı
çelişkide düşük oran esas alınır. Ardından uygun şirketlerde en yüksek oran
seçilir. PASS ve nihai karar bu yayımlanmış fiyatı kullanır.

Fiyat doğrulama penceresi başlama vuruşundan 72 saat önce açılır.
Diğer canlı kanıt kontrolleri 48 saatlik pencereyi kullanır. Günlük
tabloda en güncel üç farklı bahis şirketine kadar aritmetik ortalama
gösterilir. Tek fiyat varsa aynen gösterilir. Ortalama ve onu oluşturan
gerçek fiyatlar karar izinde saklanır.

Canlı koşu başarılı kaynakların ham yanıtını ve SHA-256 özetini yakalar.
Çevrimdışı tekrar için `capture.json` ve yanındaki `price-feed-*.json` ve `oddspedia-*.html`
dosyalarını birlikte taşıyın. Bir kaynak erişilemediğinde öbür kaynaklar
işlenir. Bir sonraki maç önü koşu fiyatı tekrar sorgular.

## Eksik pazar için The Odds API

Canlı koşu ESPN, Oddspedia ve yapılandırılmış beslemelerden sonra hâlâ
geçerli fiyatı olmayan pazarları The Odds API'ye gönderir. Sonraki canlı
koşu, aynı önbellekten başarılı ham fiyat kayıtlarını yeniden kullanır.
Doğrulanmış fiyatı bulunan pazar için hedefli yedek istek kapanır.
Birincil pano ile ortak beslemeler başka açık pazarlar için çalışmaya
devam eder. Açık pazar, 72 saatlik pencere içinde sonraki canlı
koşuda yeniden değerlendirilir. Başlamış maça istek açılmaz.
Çalıştırma ortamındaki EX_ODDS_API_KEY
gizli değişkeni bağlantıyı açar. Varsayılan bölge eu olarak tanımlıdır ve
EX_ODDS_API_REGIONS ile değiştirilebilir.

Katalog lig başına bir kez okunur. Eşleşme lig, takım yönü ve UTC başlangıcıyla
benzersiz olmalıdır. Açık pazarlar tek maç isteğinde gruplanır. ÜST için tam
2.5, karşılıklı gol için Evet aranır. Bahis şirketi ve pazar güncelleme zamanı
korunur. Anahtar ve anahtarlı URL arşive yazılmaz. Çevrimdışı tekrar için
odds-api-*.json dosyalarını yakalama manifestiyle saklayın.
