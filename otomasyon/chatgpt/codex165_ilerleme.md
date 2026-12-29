# Dalga 165 çalışma günlüğü

29 Aralık 2026, TSİ 11.09, ARM64, dal `codex/dalga165`, taban `854947278`.
Yerel derleyiciyle taban kapısı 14,22 sn, 1225 ölçüm, 12 açık kip kaydı.
Her seçimde `make -j1 -k test_secili TABAN=854947278` kullanıldı.
Yerel alt make sarmalayıcısı mevcut konak dosyasını koruyor. Markdown
seçiminde QEMU isteyen `calistir_bm_x86_belge15` kapsam dışı, ortak
önkoşulu `calistir_uretilenler` ayrıca koşuyor. Tam, geniş ve dayanıklılık
takımları yok. Matris süreç başına 2 GiB ve 10 sn sınırında.

## 1 · Yerler

11.13 · Altı başvuru yolu, yedi yöntem alıcısı, geçici işlev sonucu ve
yüksüz varyant. Bağlam gerektiren diğer geçiciler bölüm 3'te. Seçim ve
kısa matris geçti (19,22 sn, 1306 ölçüm). Üç sabit alıcı T022. Üç
küreselde C165-001, iki kipte de özgün değer değişmedi. Öğe alıcısının
örtük başvurusu belirsiz. Bozmalar bölüm 7'de.
