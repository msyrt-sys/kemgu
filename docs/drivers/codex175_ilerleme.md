# Dalga 175 ilerleme notu

Taban `5bcf08890`, dal `codex/dalga175`, ARM64 Linux. Başlangıç 29 Aralık 2026 18.27 (TSİ).
Her bölümde önce `python3 -B tools/kapi/kapi_secici.py --taban 5bcf08890` ile seçimi okudum.
`stdlib/` eşlenmediğinden sonuç `test_tumu`. Paralel çalışma eki gereği bu seçimi çalıştırmadım.
Aşağıdaki bölüm kapısı `make -j2 -f Makefile -f tests/drivers/mk/176-hiz.mk calistir_hiz175`.
Geri alma deneyi aynı derleme ve sayaçla `--taban 5bcf08890` üzerinden eski modülü derler.

- 18.32 · 5 ve 8 · 2 modül geçti. Eski sürümde birlestir_liste, kucukharf ve buyukharf kırmızı.
  On bir taramada bayt dizisi denemesi daha fazla iş yaptı, geri alındı. Kayıt denetimi 981 kapı ile geçti.
