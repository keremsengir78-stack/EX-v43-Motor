"""Seed the queue from the explicitly identified criteria and current engine paths."""
from datetime import datetime, UTC
from hashlib import sha256
import csv,json
from pathlib import Path

d = Path(__file__).resolve().parent
root = d.parents[2]
now = datetime.now(UTC).isoformat()
six = root / "records/batch-analysis/ex-six-query-gates-20261211"
provenance = {
    3:("green","Resmî fikstür","daily-de2","9/9 DFB; UEFA 14/36 maç önü","Yeni veya değişen UEFA eşleşmesi","Yeni/değişen fikstür"),
    6:("orange","UEFA yerel takım formu","daily-v1","20 açık maç eski kuyruk","Takım/lig/sezon/UTC ve ikinci kaynak zinciri","17 Aralık 23.00 TRT fikstürü araştırma penceresine girince"),
    8:("yellow","Lig geçişi","daily-v1","NL üç taraf 9/10; Schalke 6/10","İlgili saha için eksik yeni sezon maçları","Yeni tamamlanmış maç ve yeni başlamamış hedef"),
    11:("green","Maça özel iki takım sorgusu","daily-v1","38 yanıt, üretim bağlamı 0","İki taraflı kapsam ve kaynak açığı","Yeni maç veya resmî kulüp bildirimi"),
    15:("orange","Aynı kesimde hava","daily-de2","0/5, eski hava alımı geç","İşlenebilir yayımlanma zamanı ve aynı maç önü kesimi","Zaman damgalı tahmin ve geçerli canlı pencere"),
    17:("green","Alternatif fiyat","daily-v1","Oddspedia KG VAR Evet 1,80","Kimlik bilgisi isteyen The Odds API kapsamı açık","Birincil fiyat açığı ve geçerli yedek erişim"),
}
rest = {
 1:("Kayıtlı lig kapsamı","daily-v1","Yeni pano"),2:("Olay kimliği ve saha yönü","daily-v1","Yeni olay veya yön değişimi"),
 4:("Başlama, erteleme ve aktif kapsam","daily-v1","Başlangıç ya da durum değişimi"),5:("Yerel form pencereleri","daily-v1","Yeni tamamlanmış lig olayı"),
 7:("Bağımsız veri kökeni","daily-v1","İki ham kaynağa bağlı yetkili inceleme"),9:("Rakip ve takım gücü","daily-de2","Geçerli yöntem ve bileşen kararı"),
 10:("Maç yükü ve dinlenme","daily-de2","Yeni kesin maç bitişi"),12:("Eksik ve ceza kanıtı","daily-de2","Yeni zaman damgalı takım duyurusu"),
 13:("Rotasyon bağlamı","daily-de2","Yeni resmî rotasyon açıklaması"),14:("Maç koşulları yöntemi","daily-de2","İmzalı %30 yöntemi ve inceleme"),
 16:("Tam çizgi ve takım yönü","daily-v1","Yeni fiyat yanıtı"),18:("1,19 PASS kapısı","daily-v1","Yeni geçerli oran"),
 19:("Tur-2 tekrar hesabı","daily-de2","Yeni hesap girdisi"),20:("Auto-Control ve karar izi","daily-de2","Yeni uygun maç-pazar girdisi"),
 21:("PUP ve skor senaryoları","daily-v1","Yeni uygun model çıktısı"),22:("Ağırlıklı üretim onayı","daily-de2","İmzalı yöntem, kapsam ve incelemeci"),
 23:("Maç önü üretim mührü","daily-de2","İlk geçerli üç bileşenli maç"),24:("Resmî normal süre sonucu","weekly","Yeni sonuç veya ertelenen maç"),
 25:("Mühür ile sonuç eşleştirme","weekly","İlk geçerli maç önü mührü ve resmî normal süre skoru"),26:("Pazar başına eğitim","weekly","Yeni tekil özgün üretim örneği"),
 27:("Kalibratör dondurma","weekly","Pazar başına 30 geçerli eğitim"),28:("Bağımsız test örnekleri","weekly","Dondurma sonrası yeni geçerli örnek"),
 29:("Tamamlanmış TRT haftaları","weekly","Dondurma sonrası tamamlanan yeni TRT haftası"),30:("Kalite ve sicil onayı","weekly","100 test, 8 hafta ve yetkili bağımsız değerlendirme"),
 31:("V1 ve pilot ayrı sayaçları","daily-v1","Yeni mühürlü araştırma ve resmî sonuç"),32:("EX-G ile EX FINAL kararı","daily-de2","Kalibratör ve tüm canlı karar şartları"),33:("Otomatik devir ve yeniden oynatma","weekly","İlk kuyruk bağlantılı zamanlanmış sonuç"),
}
fixture_map={6:[],8:["401875484","401875482","401884704"],15:["401885024","401885025","401885029","401885026","401885023"]}
windows={6:["venue_last5","venue_last10","current_season","previous_season_venue"],8:["venue_last10"],15:["same_cutoff"]}
items=[]
with (d/"33-kriter.csv").open("w",newline="") as f:
    writer=csv.writer(f,lineterminator="\n")
    writer.writerow(("no","işlev","numara_kaynağı","önceki_renk","güncel_renk","kanıt","kapsam","açık_şart","sonraki_tetik","görev"))
    for n in range(1,34):
        if n in provenance:
            color,title,job,scope,missing,trigger=provenance[n]
            evidence="73f9cb4f"; previous=color; mapping="doğrulanmış"
        else:
            title,job,trigger=rest[n]
            color="değerlendirme_açık"; previous="arşivde_yok"; evidence="docs/EX_CONTINUITY.md"
            mapping="önerilen operasyon eşlemesi"; scope="Resmî 33 satırlık başvuru listesi doğrulanmadı"
            missing=trigger
        writer.writerow((n,title,mapping,previous,color,evidence,scope,missing,trigger,job))
        state="WAITING_INPUT"
        if n in (9,14,22,30):
            state="WAITING_AUTHORITY"
        if n==6:
            state="WAITING_TIME"
        if n==8:
            state="READY"
        if n==33:
            state="READY"
        items.append({"id":f"criterion-{n:02d}","criterion":n,"job":job,"status":state,"title":title,
          "season":"2026/27","league":{6:"UEL/UECL",8:"nl.2/de.1",15:"de.2"}.get(n,"job scope"),
          "fixtures":fixture_map.get(n,[]),"windows":windows.get(n,[]),"missing_field":missing,
          "last_source":evidence,"last_attempt_at":None,"evidence_sha256":([sha256((six/"status.json").read_bytes()).hexdigest()] if n in provenance else []),
          "alternative":{6:"Approved federation/club season archive",8:"Reviewed current-season team schedule",15:"Source with forecast issue time"}.get(n),
          "next_trigger":trigger,"not_before":"2026-12-13T20:00:00Z" if n==6 else None})
    with (root/"records/ex-open-work-queue.json").open("w") as h:
        json.dump({"format":1,"seeded_at":now,"items":items},h,ensure_ascii=False,indent=2)
        h.write("\n")
