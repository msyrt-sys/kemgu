# Dalga 122 ilerleme notu

Taban `6ce5f6df`, konak aarch64 Linux. Paylaşımlı koşumda tam takım ve QEMU yok.
Çalıştırma sınırı kullanıcı systemd kapsamında 2 GiB. Programların her birine
olağan, uç, büyük ve geçersiz birer argüman veriliyor. Başarı kodu 0, hatalı
girdide 2. Çıktı son satır sonu dahil bayt olarak karşılaştırılıyor.

## A · İlk on program

16.18 · Hesap, INI, sarma, sayaç, takvim, defter, stok, plan, rota ve Sudoku.
Python hesabı, işaretli ASan ve -O2 ile 80/80 koşum 6,91 sn. Ayrıca
`dogrula.sh` 10/10. Geçici kaynak kopyasında 10 ayrı davranış değişikliği
derlendi ve 10'u da karşılaştırmayı düşürdü. İlk tanılar düzeltmeden önce
TSV'ye alındı. Bir satırdaki yinelenen aynı kod tek kayıt.

## A · İkinci on program

16.23 · Satranç, yaşam, matris, büyük sayı, kesir, Huffman, LZ, turnike,
iki gişe ve yığın makinesi. Kümülatif 160/160 (13,65 sn), yeni örneklerin
`dogrula.sh` sonucu 10/10. LZ için eşik 3 → 4 ilk turda kaçtı. Altı
baytlık eşleşme yerine tam üç baytlık tekrar girdisi eklenince aynı
bozma yakalandı. Sonuç 10/10. Huffman'da ilk yazdığım yardımcı, normal
yerleşik `yazdir_metin` adını gölgeledi. Bu nedenle tanı ve çıktı yoktu.
Adını `frekans` yaptım (DT-YER-001). Derleme hatası olmadığı için TSV'ye
eklemedim.
