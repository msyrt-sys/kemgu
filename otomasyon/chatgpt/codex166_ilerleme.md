# Dalga 166 · H6.2 ve H6.4

29 Aralık 2026, başlangıç 11.49 TSİ. Taban `0f17d52e8`. Yerel `codex/dalga166` dalı, tek QEMU, make -j1. Son paralel koşum eki uyarınca tam, geniş ve dayanıklılık takımları entegrasyona bırakıldı.

1. 11.52 · 51 yolun dört sütununu ve işlev adlarını kaynakla karşılaştırdım. Taban kontrolü `dalga48-duzenle-kapanis` 77,705 sn, rc 0. Pencere, güç onayı, iptal ve FAT içeriği geçti. Seçici önizlemesi `python3 -B tools/kapi/kapi_secici.py --taban 0f17d52e8` tam takımı seçti. Bu durumda `make test_secili` başlatılmadı.
2. 11.55 · Altı farkı ve beklenen ayrımları `docs/drivers/codex166_bulgular.md` içinde sınıflandırdım. Seçici yine tam takım döndürdü. QEMU dosyadan açılan örnekte iki satırı ve FAT kaydını doğruladı, aynı şablon (184,160) hücresinde kırmızı verdi.
4. 12.05 · Düzeltmelerden önceki QEMU kanıtı. `tests/qemu/yol166.py` taban kaynağını kullandı. Dosyadan açma, Esc, ana listede kısayol, eski dizin girdisi ve doğrudan açma geçti. Şablon, terminal, seri kabuk, yeniden başlatma, Ağ sekmesi, son dosya, yazma hatası ve bırakma karşı örneklerinin sekizi de rc 1 verdi. İlk klavye denemesindeki renk hatası IPUCU ile düzeltildi ve iki yol baştan ölçüldü. Yeniden başlatmada QMP bağlantısı koptu, seri günlükte `cikis=0` ve `GUC YENIDENBASLAT FADT` görüldü. Seçici tam takım önerdi.
