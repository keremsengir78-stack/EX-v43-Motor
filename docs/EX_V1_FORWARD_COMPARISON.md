## İleri karşılaştırmanın sonuç denetimi

```bash
python -m research.settle_v1_forward_comparison \
  records/batch-analysis/v1-coverage-quality-20261208 \
  --settlement-packs DOGRULANMIS_SONUC_PAKETLERI \
  --collect-official --output YENI_RAPOR_DIZINI
```

`--collect-official` yalnız süresi gelen ve mevcut arşivde teyidi bulunmayan
maçlar için resmî skor denetimi yapar. Tek sağlayıcılı skorlar araştırma
ölçümüne girmez. Rapor, 2.5 ÜST için gol ortamını ve MS1 için lig ve rakip
gücünü mevcut V1 ile eş maçlarda karşılaştırır. Yeni kapsanan maçların
ölçümlerini ayrı gösterir.
Rapor, mevcut üretim kararlarından ayrı araştırma çıktısıdır.
