# Dalga 251 · yerel koşum

Taban dc1336e62, ebeveyni h0/k120 (973a9b0c1). Tek QEMU, make -j1 veya
-j2, üretilen programlar sinirli.sh içinde. Paralel koşum ekine uyarak
seçicinin önerisini önce `python3 -B tools/kapi/kapi_secici.py --taban dc1336e62`
ile denetledim. Tam, geniş ve dayanıklılık takımları çalıştırılmadı.

- [x] 1 · 19.18–19.25. ARM64 TCG, KEMGU 24 pencere, Linux 5 × 24.
  Her açılışta iki imaj fsck temiz. İlk FAT fikstüründe mkfs hizalamasını
  BPB'den okudum. DTB ile çakışan imajı taşıdım. Uzun adların geçici
  dizileri 16 MiB yığına sığmadı, ölçüm konuğunda 48 MiB kullandım.
  ext2 5000 yazma ve silme doğrudan blok sınırı verdi. Listeye girdi
  eklemeyen sürücü bozması HATA251 ext liste. Seçici test_tumu önerdi.
- [x] 2 · 19.25–19.26. Aynı ilk fikstürde ext2 D1 açma 37.929 → 35.003,
  FAT32 D5000 silme 50.369.878 → 35.828.862. Göreli ve mutlak bağ, üst
  dizin, nokta, ELOOP ve yazılan bayt denetimleri eklendi. 24 pencere ve
  iki fsck geçti. boz251 0–3 üç bulunamadi, bir bozuk zincir verdi.
  Seçici test_tumu önerdi.
