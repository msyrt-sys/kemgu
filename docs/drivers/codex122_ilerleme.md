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
