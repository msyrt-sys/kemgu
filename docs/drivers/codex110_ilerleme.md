# Dalga 110 ilerlemesi

Çalışma dalı `codex/dalga110`, ilk görev commit'i `daeeb651`, devamın başlangıcı `869b452c`.
Konak Linux aarch64. Saatler İstanbul. Devam notu gereği B yok, QEMU ve tam takım yok.
Kök Makefile sürücü parçalarını tek tek içeriyor. Yeni kapılar için
`make -j2 -f Makefile -f tests/drivers/Makefile.drivers HEDEF` kullanıldı.
Her bölümde seçicinin kararı önce `python3 tools/kapi/kapi_secici.py --taban daeeb651` ile okundu.
Seçici iç yapımda sabit `-j10` kullanıyor. Tam takım kararı çıktığında paralel koşum talimatına göre yalnız bölümün kapıları çalıştırıldı.

## C · 27 Aralık 18.27–18.39

- [x] 417/417 dış işlev çalıştı. 8 × 2.000 rastgele örnek ve 39 sınır örneği, ek Python eşleri, yerel soket ve standart kripto çıktıları geçti.
- [x] `calistir_std110`, `calistir_stdlib_check`, `calistir_kapi_kayit` geçti. Uzun kapının dört Python aracı ayrıca çalıştı. Seçim `test_tumu`.
- [x] Modun eşitlik önceliği bozuldu. İlk örnek sessiz kaldı, yeni örnek 1 yerine beklenen 2 ile farkı yakaladı. Ölçümün sınırları bulgularda.

### C takibi · 18.52

- [x] D'nin küçük örneklerinde görülen satır dilimleme maliyeti ve JSON'daki artık maliyet giderildi. 200 bin satırlık Python karşılaştırması, sekiz rastgele küme, ek eşler ve `calistir_stdlib_check` geçti.
