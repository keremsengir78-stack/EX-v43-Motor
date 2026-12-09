# EX v4.3 günlük tahmin yeniden hesabı

Kod dalı `research/v1-daily-application` · `31f7cb4cd4899044feee89ce7bf8bd0c1e14084e`
Model kesimi 2026-12-09T16:01:11.860701+03:00. Resmî fikstür teyidi kesimi 2026-12-09T16:02:51.161027+03:00.

## A. Tüm maçlar ve eski → yeni değerler

| TRT | Lig | Maç | Statü | Model | 2.5 ÜST | KG VAR | MS1 | MS2 |
|---|---|---|---|---|---|---|---|---|
| 20.45 | UCL | Slovan Bratislava–Shakhtar Donetsk | Planlı | Kulüp arşivi Poisson | — → %61,58 | — → %58,33 | — → %59,97 | — → %19,33 |
| 20.45 | UCL | Real Betis–Como | Planlı | V1 | %60,85 → %59,43 | %62,79 → %61,32 | %37,39 → %43,93 | %38,96 → %32,36 |
| 22.00 | es.1 | Rayo Vallecano–Athletic Club | Planlı | V1 | %48,73 → %48,68 | %52,94 → %53,07 | %42,94 → %41,54 | %31,06 → %32,34 |
| 23.00 | UCL | LASK Linz–Fenerbahce | Planlı | V1 (destek ligi) | — → %64,64 | — → %65,35 | — → %32,73 | — → %44,59 |
| 23.00 | UCL | VfB Stuttgart–Lille | Planlı | V1 | %49,07 → %49,97 | %53,63 → %54,35 | %37,69 → %37,50 | %36,13 → %36,54 |
| 23.00 | UCL | PSV Eindhoven–Atlético Madrid | Planlı | V1 | %71,13 → %72,33 | %68,63 → %68,83 | %54,17 → %56,81 | %25,46 → %23,49 |
| 23.00 | UCL | Arsenal–Real Madrid | Planlı | V1 | %50,83 → %49,40 | %55,01 → %53,75 | %37,89 → %33,55 | %36,34 → %40,43 |
| 23.00 | UCL | Borussia Dortmund–Internazionale | Planlı | V1 | %67,18 → %70,65 | %67,47 → %70,08 | %43,51 → %44,88 | %34,21 → %33,56 |
| 23.00 | UCL | Liverpool–FC Porto | Planlı | V1 | %50,95 → %54,26 | %54,56 → %57,02 | %30,54 → %30,17 | %44,03 → %45,21 |
| 23.00 | UCL | Lens–Bodo/Glimt | Planlı | V1 | %59,33 → %61,17 | %60,66 → %61,49 | %29,16 → %27,00 | %47,45 → %50,32 |

### Maç başına kanıt

#### Slovan Bratislava–Shakhtar Donetsk

Fikstür teyidi FIXTURE_CROSS_VERIFIED. Araştırma tekrar hesabı geçti. Üretim kararı ve PUP bloke.
Beklenen goller 2,08 / 1,10. Beraberlik %20,70. Ortak sonuç olasılıkları %100.
Skor senaryoları 1-1 %9,51, 2-0 %9,01, 3-0 %6,25. Tek taraflı 3+ %12,76.

| Takım | Pencere | n | Attı | Yedi | Gol atamadı | Gol yemedi | En yüksek toplam çıkarılınca ortalama |
|---|---|---:|---:|---:|---:|---:|---:|
| Slovan Bratislava | general_last5 | 5 | 9 | 4 | 0 | 2 | 2,25 |
| Slovan Bratislava | venue_last5 | 5 | 11 | 9 | 0 | 1 | 3,50 |
| Slovan Bratislava | venue_last10 | 10 | 22 | 13 | 1 | 4 | 3,22 |
| Slovan Bratislava | current_season | 17 | 37 | 16 | 1 | 7 | 2,94 |
| Slovan Bratislava | previous_season_venue | 16 | 30 | 21 | 4 | 4 | 3,07 |

Slovan Bratislava için son 14 günde arşivde zaman damgası bulunan maç sayısı —, belgelenen bitişe göre dinlenme — saat. Eksik, ceza veya rotasyon için kabul edilmiş kanıt yok.
| Shakhtar Donetsk | general_last5 | 5 | 3 | 1 | 3 | 4 | 0,50 |
| Shakhtar Donetsk | venue_last5 | 5 | 3 | 11 | 3 | 0 | 2,25 |
| Shakhtar Donetsk | venue_last10 | 10 | 8 | 24 | 4 | 0 | 3,00 |
| Shakhtar Donetsk | current_season | 15 | 16 | 13 | 8 | 7 | 1,64 |
| Shakhtar Donetsk | previous_season_venue | 15 | 11 | 34 | 8 | 2 | 2,79 |

Shakhtar Donetsk için son 14 günde arşivde zaman damgası bulunan maç sayısı 1, belgelenen bitişe göre dinlenme 331,84 saat. Eksik, ceza veya rotasyon için kabul edilmiş kanıt yok.

Fiyat kaynakları ve başa baş

| Pazar | Şirket ve kaynak | Gözlem TRT | Oran | Başa baş | Karar |
|---|---|---|---:|---:|---|
| 2.5_UST | DraftKings (https://site.api.espn.com/apis/site/v2/sports/soccer/uefa.champions/scoreboard?dates=20261209) | 15.59.21 | 1,77 | %56,52 | Fiyat doğrulandı |
| KG_VAR | bet365 (https://oddspedia.com/football/slovan-bratislava-shakhtar-donetsk-748959) | 15.59.34 | 1,80 | %55,56 | Fiyat doğrulandı |
| MS1 | DraftKings (https://site.api.espn.com/apis/site/v2/sports/soccer/uefa.champions/scoreboard?dates=20261209) | 15.59.21 | 5,25 | %19,05 | Fiyat doğrulandı |
| MS2 | DraftKings (https://site.api.espn.com/apis/site/v2/sports/soccer/uefa.champions/scoreboard?dates=20261209) | 15.59.21 | 1,65 | %60,78 | Fiyat doğrulandı |

Seçili takım geçmişinde yeni veya değişmiş kayıt sayısı ev 0, deplasman 0. Rakip düzeltmesini etkileyen geçmiş girdiler ve maç kimlikleri JSON raporunda.

#### Real Betis–Como

Fikstür teyidi FIXTURE_CROSS_VERIFIED. Araştırma tekrar hesabı geçti. Üretim kararı ve PUP bloke.
Beklenen goller 1,67 / 1,41. Beraberlik %23,72. Ortak sonuç olasılıkları %100.
Skor senaryoları 1-1 %10,82, 2-0 %6,44, 3-0 %3,59. Tek taraflı 3+ %8,93.

| Takım | Pencere | n | Attı | Yedi | Gol atamadı | Gol yemedi | En yüksek toplam çıkarılınca ortalama |
|---|---|---:|---:|---:|---:|---:|---:|
| Real Betis | general_last5 | 5 | 11 | 7 | 1 | 2 | 1,75 |
| Real Betis | venue_last5 | 5 | 11 | 8 | 0 | 2 | 3,00 |
| Real Betis | venue_last10 | 10 | 20 | 11 | 0 | 4 | 2,67 |
| Real Betis | current_season | 14 | 27 | 21 | 1 | 6 | 2,85 |
| Real Betis | previous_season_venue | 19 | 34 | 19 | 2 | 7 | 2,50 |

Real Betis için son 14 günde arşivde zaman damgası bulunan maç sayısı —, belgelenen bitişe göre dinlenme — saat. Eksik, ceza veya rotasyon için kabul edilmiş kanıt yok.
| Como | general_last5 | 5 | 6 | 5 | 2 | 2 | 1,75 |
| Como | venue_last5 | 5 | 6 | 8 | 3 | 0 | 2,50 |
| Como | venue_last10 | 10 | 18 | 12 | 3 | 1 | 2,78 |
| Como | current_season | 13 | 20 | 12 | 4 | 4 | 2,25 |
| Como | previous_season_venue | 19 | 30 | 14 | 6 | 9 | 2,11 |

Como için son 14 günde arşivde zaman damgası bulunan maç sayısı —, belgelenen bitişe göre dinlenme — saat. Eksik, ceza veya rotasyon için kabul edilmiş kanıt yok.

Fiyat kaynakları ve başa baş

| Pazar | Şirket ve kaynak | Gözlem TRT | Oran | Başa baş | Karar |
|---|---|---|---:|---:|---|
| 2.5_UST | — | — | — | — | Fiyat bekleniyor |
| KG_VAR | bet365 (https://oddspedia.com/football/calcio-como-real-betis-1516662) | 15.59.32 | 1,44 | %69,44 | Fiyat doğrulandı |
| MS1 | DraftKings (https://site.api.espn.com/apis/site/v2/sports/soccer/uefa.champions/scoreboard?dates=20261209) | 15.59.21 | 2,65 | %37,74 | Fiyat doğrulandı |
| MS2 | DraftKings (https://site.api.espn.com/apis/site/v2/sports/soccer/uefa.champions/scoreboard?dates=20261209) | 15.59.21 | 2,50 | %40,00 | Fiyat doğrulandı |

Seçili takım geçmişinde yeni veya değişmiş kayıt sayısı ev 1, deplasman 1. Rakip düzeltmesini etkileyen geçmiş girdiler ve maç kimlikleri JSON raporunda.

#### Rayo Vallecano–Athletic Club

Fikstür teyidi FIXTURE_CROSS_VERIFIED. Araştırma tekrar hesabı geçti. Üretim kararı ve PUP bloke.
Beklenen goller 1,41 / 1,21. Beraberlik %26,12. Ortak sonuç olasılıkları %100.
Skor senaryoları 1-1 %12,42, 2-0 %7,22, 3-0 %3,39. Tek taraflı 3+ %8,03.

| Takım | Pencere | n | Attı | Yedi | Gol atamadı | Gol yemedi | En yüksek toplam çıkarılınca ortalama |
|---|---|---:|---:|---:|---:|---:|---:|
| Rayo Vallecano | general_last5 | 5 | 5 | 6 | 3 | 1 | 2,00 |
| Rayo Vallecano | venue_last5 | 5 | 7 | 6 | 2 | 1 | 2,50 |
| Rayo Vallecano | venue_last10 | 10 | 17 | 13 | 2 | 2 | 2,67 |
| Rayo Vallecano | current_season | 13 | 17 | 23 | 3 | 1 | 2,75 |
| Rayo Vallecano | previous_season_venue | 19 | 24 | 15 | 3 | 8 | 1,83 |

Rayo Vallecano için son 14 günde arşivde zaman damgası bulunan maç sayısı 1, belgelenen bitişe göre dinlenme 97,81 saat. Eksik, ceza veya rotasyon için kabul edilmiş kanıt yok.
| Athletic Club | general_last5 | 5 | 8 | 4 | 1 | 1 | 2,00 |
| Athletic Club | venue_last5 | 5 | 4 | 6 | 2 | 2 | 1,50 |
| Athletic Club | venue_last10 | 10 | 12 | 19 | 4 | 2 | 2,78 |
| Athletic Club | current_season | 13 | 16 | 13 | 4 | 5 | 2,08 |
| Athletic Club | previous_season_venue | 19 | 21 | 37 | 8 | 2 | 2,89 |

Athletic Club için son 14 günde arşivde zaman damgası bulunan maç sayısı —, belgelenen bitişe göre dinlenme — saat. Eksik, ceza veya rotasyon için kabul edilmiş kanıt yok.

Fiyat kaynakları ve başa baş

| Pazar | Şirket ve kaynak | Gözlem TRT | Oran | Başa baş | Karar |
|---|---|---|---:|---:|---|
| 2.5_UST | DraftKings (https://site.api.espn.com/apis/site/v2/sports/soccer/esp.1/scoreboard?dates=20261209) | 15.59.14 | 2,10 | %47,62 | Fiyat doğrulandı |
| KG_VAR | — | — | — | — | Fiyat bekleniyor |
| MS1 | DraftKings (https://site.api.espn.com/apis/site/v2/sports/soccer/esp.1/scoreboard?dates=20261209) | 15.59.14 | 3,05 | %32,79 | Fiyat doğrulandı |
| MS2 | DraftKings (https://site.api.espn.com/apis/site/v2/sports/soccer/esp.1/scoreboard?dates=20261209) | 15.59.14 | 2,40 | %41,67 | Fiyat doğrulandı |

Seçili takım geçmişinde yeni veya değişmiş kayıt sayısı ev 0, deplasman 1. Rakip düzeltmesini etkileyen geçmiş girdiler ve maç kimlikleri JSON raporunda.

#### LASK Linz–Fenerbahce

Fikstür teyidi FIXTURE_CROSS_VERIFIED. Araştırma tekrar hesabı geçti. Üretim kararı ve PUP bloke.
Beklenen goller 1,52 / 1,81. Beraberlik %22,68. Ortak sonuç olasılıkları %100.
Skor senaryoları 1-1 %9,85, 2-0 %4,15, 3-0 %2,11. Tek taraflı 3+ %9,15.

| Takım | Pencere | n | Attı | Yedi | Gol atamadı | Gol yemedi | En yüksek toplam çıkarılınca ortalama |
|---|---|---:|---:|---:|---:|---:|---:|
| LASK Linz | general_last5 | 5 | 13 | 7 | 0 | 1 | 3,50 |
| LASK Linz | venue_last5 | 5 | 8 | 7 | 1 | 1 | 2,75 |
| LASK Linz | venue_last10 | 10 | 21 | 11 | 1 | 2 | 3,00 |
| LASK Linz | current_season | 13 | 32 | 16 | 1 | 4 | 3,50 |
| LASK Linz | previous_season_venue | 16 | 28 | 19 | 2 | 6 | 2,73 |

LASK Linz için son 14 günde arşivde zaman damgası bulunan maç sayısı —, belgelenen bitişe göre dinlenme — saat. Eksik, ceza veya rotasyon için kabul edilmiş kanıt yok.
| Fenerbahce | general_last5 | 5 | 11 | 8 | 0 | 1 | 3,50 |
| Fenerbahce | venue_last5 | 5 | 13 | 6 | 0 | 2 | 3,50 |
| Fenerbahce | venue_last10 | 10 | 19 | 11 | 2 | 5 | 2,78 |
| Fenerbahce | current_season | 13 | 33 | 14 | 1 | 6 | 3,25 |
| Fenerbahce | previous_season_venue | 17 | 37 | 18 | 4 | 7 | 3,00 |

Fenerbahce için son 14 günde arşivde zaman damgası bulunan maç sayısı 1, belgelenen bitişe göre dinlenme 334,09 saat. Eksik, ceza veya rotasyon için kabul edilmiş kanıt yok.

Fiyat kaynakları ve başa baş

| Pazar | Şirket ve kaynak | Gözlem TRT | Oran | Başa baş | Karar |
|---|---|---|---:|---:|---|
| 2.5_UST | — | — | — | — | Fiyat bekleniyor |
| KG_VAR | 20Bet (https://oddspedia.com/football/lask-linz-fenerbahce-1984542) | 15.59.43 | 1,41 | %70,92 | Fiyat doğrulandı |
| MS1 | DraftKings (https://site.api.espn.com/apis/site/v2/sports/soccer/uefa.champions/scoreboard?dates=20261209) | 15.59.21 | 2,90 | %34,48 | Fiyat doğrulandı |
| MS2 | DraftKings (https://site.api.espn.com/apis/site/v2/sports/soccer/uefa.champions/scoreboard?dates=20261209) | 15.59.21 | 2,30 | %43,48 | Fiyat doğrulandı |

Seçili takım geçmişinde yeni veya değişmiş kayıt sayısı ev 0, deplasman 1. Rakip düzeltmesini etkileyen geçmiş girdiler ve maç kimlikleri JSON raporunda.

#### VfB Stuttgart–Lille

Fikstür teyidi FIXTURE_CROSS_VERIFIED. Araştırma tekrar hesabı geçti. Üretim kararı ve PUP bloke.
Beklenen goller 1,35 / 1,33. Beraberlik %25,97. Ortak sonuç olasılıkları %100.
Skor senaryoları 1-1 %12,33, 2-0 %6,26, 3-0 %2,81. Tek taraflı 3+ %7,96.

| Takım | Pencere | n | Attı | Yedi | Gol atamadı | Gol yemedi | En yüksek toplam çıkarılınca ortalama |
|---|---|---:|---:|---:|---:|---:|---:|
| VfB Stuttgart | general_last5 | 5 | 9 | 10 | 1 | 2 | 3,00 |
| VfB Stuttgart | venue_last5 | 5 | 10 | 6 | 1 | 1 | 2,75 |
| VfB Stuttgart | venue_last10 | 10 | 20 | 9 | 2 | 4 | 2,67 |
| VfB Stuttgart | current_season | 11 | 17 | 20 | 3 | 3 | 3,00 |
| VfB Stuttgart | previous_season_venue | 17 | 30 | 16 | 3 | 8 | 2,56 |

VfB Stuttgart için son 14 günde arşivde zaman damgası bulunan maç sayısı 1, belgelenen bitişe göre dinlenme 334,11 saat. Eksik, ceza veya rotasyon için kabul edilmiş kanıt yok.
| Lille | general_last5 | 5 | 5 | 4 | 1 | 1 | 1,50 |
| Lille | venue_last5 | 5 | 7 | 4 | 0 | 2 | 2,00 |
| Lille | venue_last10 | 10 | 17 | 6 | 0 | 5 | 2,11 |
| Lille | current_season | 11 | 14 | 8 | 1 | 5 | 1,80 |
| Lille | previous_season_venue | 17 | 28 | 20 | 6 | 7 | 2,50 |

Lille için son 14 günde arşivde zaman damgası bulunan maç sayısı 1, belgelenen bitişe göre dinlenme 334,13 saat. Eksik, ceza veya rotasyon için kabul edilmiş kanıt yok.

Fiyat kaynakları ve başa baş

| Pazar | Şirket ve kaynak | Gözlem TRT | Oran | Başa baş | Karar |
|---|---|---|---:|---:|---|
| 2.5_UST | — | — | — | — | Fiyat bekleniyor |
| KG_VAR | LeoVegas Sport (https://oddspedia.com/football/stuttgart-lille-2118072) | 15.59.55 | 1,48 | %67,57 | Fiyat doğrulandı |
| MS1 | DraftKings (https://site.api.espn.com/apis/site/v2/sports/soccer/uefa.champions/scoreboard?dates=20261209) | 15.59.21 | 2,05 | %48,78 | Fiyat doğrulandı |
| MS2 | DraftKings (https://site.api.espn.com/apis/site/v2/sports/soccer/uefa.champions/scoreboard?dates=20261209) | 15.59.21 | 3,35 | %29,85 | Fiyat doğrulandı |

Seçili takım geçmişinde yeni veya değişmiş kayıt sayısı ev 1, deplasman 0. Rakip düzeltmesini etkileyen geçmiş girdiler ve maç kimlikleri JSON raporunda.

#### PSV Eindhoven–Atlético Madrid

Fikstür teyidi FIXTURE_CROSS_VERIFIED. Araştırma tekrar hesabı geçti. Üretim kararı ve PUP bloke.
Beklenen goller 2,31 / 1,45. Beraberlik %19,69. Ortak sonuç olasılıkları %100.
Skor senaryoları 1-1 %7,83, 2-0 %6,24, 3-0 %4,80. Tek taraflı 3+ %11,32.

| Takım | Pencere | n | Attı | Yedi | Gol atamadı | Gol yemedi | En yüksek toplam çıkarılınca ortalama |
|---|---|---:|---:|---:|---:|---:|---:|
| PSV Eindhoven | general_last5 | 5 | 19 | 5 | 0 | 1 | 4,25 |
| PSV Eindhoven | venue_last5 | 5 | 19 | 3 | 0 | 2 | 3,75 |
| PSV Eindhoven | venue_last10 | 10 | 38 | 13 | 0 | 2 | 4,89 |
| PSV Eindhoven | current_season | 14 | 46 | 17 | 0 | 2 | 4,31 |
| PSV Eindhoven | previous_season_venue | 17 | 58 | 26 | 1 | 2 | 4,81 |

PSV Eindhoven için son 14 günde arşivde zaman damgası bulunan maç sayısı 1, belgelenen bitişe göre dinlenme 94,77 saat. Eksik, ceza veya rotasyon için kabul edilmiş kanıt yok.
| Atlético Madrid | general_last5 | 5 | 12 | 10 | 0 | 2 | 2,75 |
| Atlético Madrid | venue_last5 | 5 | 9 | 3 | 0 | 3 | 2,25 |
| Atlético Madrid | venue_last10 | 10 | 18 | 13 | 1 | 4 | 2,78 |
| Atlético Madrid | current_season | 15 | 32 | 18 | 1 | 7 | 2,79 |
| Atlético Madrid | previous_season_venue | 19 | 23 | 27 | 3 | 6 | 2,44 |

Atlético Madrid için son 14 günde arşivde zaman damgası bulunan maç sayısı 1, belgelenen bitişe göre dinlenme 334,15 saat. Eksik, ceza veya rotasyon için kabul edilmiş kanıt yok.

Fiyat kaynakları ve başa baş

| Pazar | Şirket ve kaynak | Gözlem TRT | Oran | Başa baş | Karar |
|---|---|---|---:|---:|---|
| 2.5_UST | — | — | — | — | Fiyat bekleniyor |
| KG_VAR | 20Bet (https://oddspedia.com/football/atletico-madrid-psv-eindhoven-170) | 15.59.53 | 1,45 | %68,97 | Fiyat doğrulandı |
| MS1 | DraftKings (https://site.api.espn.com/apis/site/v2/sports/soccer/uefa.champions/scoreboard?dates=20261209) | 15.59.21 | 3,80 | %26,32 | Fiyat doğrulandı |
| MS2 | DraftKings (https://site.api.espn.com/apis/site/v2/sports/soccer/uefa.champions/scoreboard?dates=20261209) | 15.59.21 | 1,87 | %53,49 | Fiyat doğrulandı |

Seçili takım geçmişinde yeni veya değişmiş kayıt sayısı ev 0, deplasman 2. Rakip düzeltmesini etkileyen geçmiş girdiler ve maç kimlikleri JSON raporunda.

#### Arsenal–Real Madrid

Fikstür teyidi FIXTURE_CROSS_VERIFIED. Araştırma tekrar hesabı geçti. Üretim kararı ve PUP bloke.
Beklenen goller 1,25 / 1,40. Beraberlik %26,02. Ortak sonuç olasılıkları %100.
Skor senaryoları 1-1 %12,37, 2-0 %5,53, 3-0 %2,30. Tek taraflı 3+ %8,01.

| Takım | Pencere | n | Attı | Yedi | Gol atamadı | Gol yemedi | En yüksek toplam çıkarılınca ortalama |
|---|---|---:|---:|---:|---:|---:|---:|
| Arsenal | general_last5 | 5 | 6 | 4 | 0 | 2 | 1,50 |
| Arsenal | venue_last5 | 5 | 10 | 2 | 0 | 3 | 2,25 |
| Arsenal | venue_last10 | 10 | 18 | 4 | 0 | 7 | 2,11 |
| Arsenal | current_season | 13 | 19 | 9 | 1 | 7 | 2,00 |
| Arsenal | previous_season_venue | 19 | 41 | 11 | 1 | 11 | 2,61 |

Arsenal için son 14 günde arşivde zaman damgası bulunan maç sayısı 1, belgelenen bitişe göre dinlenme 73,65 saat. Eksik, ceza veya rotasyon için kabul edilmiş kanıt yok.
| Real Madrid | general_last5 | 5 | 13 | 2 | 0 | 3 | 2,75 |
| Real Madrid | venue_last5 | 5 | 13 | 2 | 0 | 3 | 2,75 |
| Real Madrid | venue_last10 | 10 | 20 | 8 | 1 | 4 | 2,56 |
| Real Madrid | current_season | 15 | 38 | 12 | 1 | 5 | 3,21 |
| Real Madrid | previous_season_venue | 19 | 32 | 19 | 2 | 8 | 2,44 |

Real Madrid için son 14 günde arşivde zaman damgası bulunan maç sayısı —, belgelenen bitişe göre dinlenme — saat. Eksik, ceza veya rotasyon için kabul edilmiş kanıt yok.

Fiyat kaynakları ve başa baş

| Pazar | Şirket ve kaynak | Gözlem TRT | Oran | Başa baş | Karar |
|---|---|---|---:|---:|---|
| 2.5_UST | DraftKings (https://site.api.espn.com/apis/site/v2/sports/soccer/uefa.champions/scoreboard?dates=20261209) | 15.59.21 | 1,67 | %60,00 | Fiyat doğrulandı |
| KG_VAR | Cashwin (https://oddspedia.com/football/real-madrid-arsenal-39) | 15.59.36 | 1,64 | %60,98 | Fiyat doğrulandı |
| MS1 | DraftKings (https://site.api.espn.com/apis/site/v2/sports/soccer/uefa.champions/scoreboard?dates=20261209) | 15.59.21 | 2,30 | %43,48 | Fiyat doğrulandı |
| MS2 | DraftKings (https://site.api.espn.com/apis/site/v2/sports/soccer/uefa.champions/scoreboard?dates=20261209) | 15.59.21 | 2,85 | %35,09 | Fiyat doğrulandı |

Seçili takım geçmişinde yeni veya değişmiş kayıt sayısı ev 2, deplasman 2. Rakip düzeltmesini etkileyen geçmiş girdiler ve maç kimlikleri JSON raporunda.

#### Borussia Dortmund–Internazionale

Fikstür teyidi FIXTURE_CROSS_VERIFIED. Araştırma tekrar hesabı geçti. Üretim kararı ve PUP bloke.
Beklenen goller 1,97 / 1,69. Beraberlik %21,56. Ortak sonuç olasılıkları %100.
Skor senaryoları 1-1 %8,59, 2-0 %5,02, 3-0 %3,29. Tek taraflı 3+ %9,17.

| Takım | Pencere | n | Attı | Yedi | Gol atamadı | Gol yemedi | En yüksek toplam çıkarılınca ortalama |
|---|---|---:|---:|---:|---:|---:|---:|
| Borussia Dortmund | general_last5 | 5 | 7 | 3 | 0 | 3 | 1,50 |
| Borussia Dortmund | venue_last5 | 5 | 10 | 3 | 0 | 3 | 2,25 |
| Borussia Dortmund | venue_last10 | 10 | 22 | 8 | 1 | 5 | 2,78 |
| Borussia Dortmund | current_season | 11 | 18 | 7 | 1 | 7 | 2,00 |
| Borussia Dortmund | previous_season_venue | 17 | 40 | 16 | 1 | 9 | 3,12 |

Borussia Dortmund için son 14 günde arşivde zaman damgası bulunan maç sayısı —, belgelenen bitişe göre dinlenme — saat. Eksik, ceza veya rotasyon için kabul edilmiş kanıt yok.
| Internazionale | general_last5 | 5 | 13 | 11 | 0 | 2 | 4,00 |
| Internazionale | venue_last5 | 5 | 14 | 12 | 0 | 1 | 4,50 |
| Internazionale | venue_last10 | 10 | 25 | 19 | 0 | 3 | 4,00 |
| Internazionale | current_season | 13 | 36 | 21 | 0 | 4 | 4,08 |
| Internazionale | previous_season_venue | 19 | 39 | 19 | 1 | 10 | 2,83 |

Internazionale için son 14 günde arşivde zaman damgası bulunan maç sayısı 1, belgelenen bitişe göre dinlenme 334,11 saat. Eksik, ceza veya rotasyon için kabul edilmiş kanıt yok.

Fiyat kaynakları ve başa baş

| Pazar | Şirket ve kaynak | Gözlem TRT | Oran | Başa baş | Karar |
|---|---|---|---:|---:|---|
| 2.5_UST | — | — | — | — | Fiyat bekleniyor |
| KG_VAR | 20Bet (https://oddspedia.com/football/borussia-dortmund-inter-milano-55932) | 15.59.37 | 1,42 | %70,42 | Fiyat doğrulandı |
| MS1 | DraftKings (https://site.api.espn.com/apis/site/v2/sports/soccer/uefa.champions/scoreboard?dates=20261209) | 15.59.21 | 2,75 | %36,36 | Fiyat doğrulandı |
| MS2 | DraftKings (https://site.api.espn.com/apis/site/v2/sports/soccer/uefa.champions/scoreboard?dates=20261209) | 15.59.21 | 2,40 | %41,67 | Fiyat doğrulandı |

Seçili takım geçmişinde yeni veya değişmiş kayıt sayısı ev 1, deplasman 1. Rakip düzeltmesini etkileyen geçmiş girdiler ve maç kimlikleri JSON raporunda.

#### Liverpool–FC Porto

Fikstür teyidi FIXTURE_CROSS_VERIFIED. Araştırma tekrar hesabı geçti. Üretim kararı ve PUP bloke.
Beklenen goller 1,26 / 1,59. Beraberlik %24,63. Ortak sonuç olasılıkları %100.
Skor senaryoları 1-1 %11,58, 2-0 %4,57, 3-0 %1,92. Tek taraflı 3+ %8,82.

| Takım | Pencere | n | Attı | Yedi | Gol atamadı | Gol yemedi | En yüksek toplam çıkarılınca ortalama |
|---|---|---:|---:|---:|---:|---:|---:|
| Liverpool | general_last5 | 5 | 9 | 6 | 2 | 1 | 2,75 |
| Liverpool | venue_last5 | 5 | 8 | 5 | 2 | 2 | 2,25 |
| Liverpool | venue_last10 | 10 | 15 | 10 | 3 | 3 | 2,33 |
| Liverpool | current_season | 13 | 20 | 14 | 4 | 5 | 2,50 |
| Liverpool | previous_season_venue | 19 | 34 | 20 | 2 | 5 | 2,61 |

Liverpool için son 14 günde arşivde zaman damgası bulunan maç sayısı 2, belgelenen bitişe göre dinlenme 101,55 saat. Eksik, ceza veya rotasyon için kabul edilmiş kanıt yok.
| FC Porto | general_last5 | 5 | 11 | 4 | 0 | 2 | 2,75 |
| FC Porto | venue_last5 | 5 | 11 | 5 | 0 | 1 | 2,75 |
| FC Porto | venue_last10 | 10 | 22 | 10 | 0 | 3 | 3,00 |
| FC Porto | current_season | 12 | 29 | 7 | 0 | 6 | 2,82 |
| FC Porto | previous_season_venue | 17 | 33 | 12 | 0 | 9 | 2,56 |

FC Porto için son 14 günde arşivde zaman damgası bulunan maç sayısı 1, belgelenen bitişe göre dinlenme 95,98 saat. Eksik, ceza veya rotasyon için kabul edilmiş kanıt yok.

Fiyat kaynakları ve başa baş

| Pazar | Şirket ve kaynak | Gözlem TRT | Oran | Başa baş | Karar |
|---|---|---|---:|---:|---|
| 2.5_UST | — | — | — | — | Fiyat bekleniyor |
| KG_VAR | 20Bet (https://oddspedia.com/football/liverpool-porto-53720) | 15.59.51 | 1,62 | %61,73 | Fiyat doğrulandı |
| MS1 | DraftKings (https://site.api.espn.com/apis/site/v2/sports/soccer/uefa.champions/scoreboard?dates=20261209) | 15.59.21 | 1,54 | %64,91 | Fiyat doğrulandı |
| MS2 | DraftKings (https://site.api.espn.com/apis/site/v2/sports/soccer/uefa.champions/scoreboard?dates=20261209) | 15.59.21 | 5,75 | %17,39 | Fiyat doğrulandı |

Seçili takım geçmişinde yeni veya değişmiş kayıt sayısı ev 1, deplasman 0. Rakip düzeltmesini etkileyen geçmiş girdiler ve maç kimlikleri JSON raporunda.

#### Lens–Bodo/Glimt

Fikstür teyidi FIXTURE_CROSS_VERIFIED. Araştırma tekrar hesabı geçti. Üretim kararı ve PUP bloke.
Beklenen goller 1,31 / 1,85. Beraberlik %22,68. Ortak sonuç olasılıkları %100.
Skor senaryoları 1-1 %10,27, 2-0 %3,62, 3-0 %1,57. Tek taraflı 3+ %9,95.

| Takım | Pencere | n | Attı | Yedi | Gol atamadı | Gol yemedi | En yüksek toplam çıkarılınca ortalama |
|---|---|---:|---:|---:|---:|---:|---:|
| Lens | general_last5 | 5 | 7 | 6 | 1 | 0 | 2,25 |
| Lens | venue_last5 | 5 | 6 | 6 | 1 | 0 | 2,25 |
| Lens | venue_last10 | 10 | 20 | 13 | 2 | 1 | 2,89 |
| Lens | current_season | 11 | 18 | 16 | 2 | 0 | 2,70 |
| Lens | previous_season_venue | 17 | 35 | 13 | 2 | 8 | 2,62 |

Lens için son 14 günde arşivde zaman damgası bulunan maç sayısı —, belgelenen bitişe göre dinlenme — saat. Eksik, ceza veya rotasyon için kabul edilmiş kanıt yok.
| Bodo/Glimt | general_last5 | 5 | 13 | 6 | 1 | 1 | 3,25 |
| Bodo/Glimt | venue_last5 | 5 | 13 | 5 | 0 | 2 | 3,00 |
| Bodo/Glimt | venue_last10 | 10 | 24 | 9 | 0 | 4 | 3,00 |
| Bodo/Glimt | current_season | 28 | 71 | 26 | 3 | 12 | 3,37 |
| Bodo/Glimt | previous_season_venue | 15 | 35 | 17 | 0 | 4 | 3,21 |

Bodo/Glimt için son 14 günde arşivde zaman damgası bulunan maç sayısı —, belgelenen bitişe göre dinlenme — saat. Eksik, ceza veya rotasyon için kabul edilmiş kanıt yok.

Fiyat kaynakları ve başa baş

| Pazar | Şirket ve kaynak | Gözlem TRT | Oran | Başa baş | Karar |
|---|---|---|---:|---:|---|
| 2.5_UST | — | — | — | — | Fiyat bekleniyor |
| KG_VAR | 20Bet (https://oddspedia.com/football/lens-bodo-glimt-2118071) | 15.59.46 | 1,41 | %70,92 | Fiyat doğrulandı |
| MS1 | DraftKings (https://site.api.espn.com/apis/site/v2/sports/soccer/uefa.champions/scoreboard?dates=20261209) | 15.59.21 | 2,45 | %40,82 | Fiyat doğrulandı |
| MS2 | DraftKings (https://site.api.espn.com/apis/site/v2/sports/soccer/uefa.champions/scoreboard?dates=20261209) | 15.59.21 | 2,65 | %37,74 | Fiyat doğrulandı |

Seçili takım geçmişinde yeni veya değişmiş kayıt sayısı ev 0, deplasman 1. Rakip düzeltmesini etkileyen geçmiş girdiler ve maç kimlikleri JSON raporunda.

## B. %70’i kesin aşan araştırma adayları

| Maç | Pazar | Önceki → yeni | Fiyat | İlk açık koşul |
|---|---|---|---|---|
| PSV Eindhoven–Atlético Madrid | 2.5_UST | %71,13 → %72,33 | Bekleniyor | odds_lock:blocked |
| Borussia Dortmund–Internazionale | 2.5_UST | %67,18 → %70,65 | Bekleniyor | odds_lock:blocked |
| Borussia Dortmund–Internazionale | KG_VAR | %67,47 → %70,08 | 1,42 | ingestion:blocked |

- **PSV–Atlético, 2.5 ÜST.** İki takımın ilgili son 10 saha örneğinde ÜST 8/10. Atlético’nun genel son beşindeki 5–6 çıkarılınca toplam gol ortalaması 4,40’tan 2,75’e düşüyor.
- **Dortmund–Inter, 2.5 ÜST.** Inter’in son 10 deplasmanında ÜST 8/10. Dortmund’un genel son beşinde ÜST 2/5 ve takım üç maçta gol yemedi.
- **Dortmund–Inter, KG VAR.** Inter’in son 10 deplasmanında KG VAR 7/10. Dortmund’un son 10 iç sahasında KG VAR 4/10 ve 1,42 oran %70,42 başa baş gerektiriyor.

Fiyat kaydı olmayan iki ÜST adayında Oddspedia'nın gösterdiği çizgi tam 2.5 ile eşleşmedi. 32 pazarın fiyatı doğrulandı. Sekiz pazarda geçerli fiyat bulunmadı. 40 Auto-Control kararı BLOCKED ve 10 PUP sonucu BLOCKED. Sekiz standart V1 araştırma hesabında mevcut motorun Tur-2 kontrolü geçti. Alternatif Poisson ve destek ligli V1 araştırma tekrarları ayrıca doğrulandı. Üretim Tur-2 mührü oluşmadı.

## C. Oyna

Bugün oynanabilir onaylı seçim yok.
