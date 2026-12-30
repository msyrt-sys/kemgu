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
