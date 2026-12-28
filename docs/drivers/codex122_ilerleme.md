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

## A · Son on program

16.27 · Desen, şablon, düz metin, PGM, PCM, rapor, iş havuzu, genel kap,
çizim ve CSV. 30 program 240/240 (36,63 sn). Son grubun 10 davranış
değişikliği yakalandı. Rapor, kap ve çizim kendi model modülünü içeriyor.
Program başına ana dosya ile varsa özel model sayıldı, ortak modül hariç.
Kapanış döndüren işlev ses örneğinde, özellik sınırı ve kapanış çizimde,
yapı içinde çeşit içinde dizi CSV'de. Desen koşulu denemesi P220 verdi,
koşulu eşleşme kolunun içine taşıdım.

## B · Kusur incelemesi ve ek havuz

Son grubun `dogrula.sh` sonucu 10/10. İlk otuz programda doğrulanmış derleyici
veya kitaplık kusuru yok. Ek havuzda sabit tohum 122 ile program başına
24 yeni istek aynı süreçte arka arkaya verildi. İki kipte 1.440 ek karşılaştırma,
kayıtlı örneklerle birlikte 1.680/1.680 (39,90 sn). Süreç sayısı ile istek
sayısı farklıdır. `python3 -B tools/derleme/gunluk122.py --ek` ile tekrarlanır.

`python3 -B tools/kapi/kapi_secici.py --taban 6ce5f6df` başlangıçta
eşlenmeyen dosyalar için tam takımı, harita eklendikten sonra Markdown
için `calistir_bm_x86_belge15` hedefini seçti. Paralel koşum eki ve bu
dalganın QEMU yasağı nedeniyle A–D boyunca seçicinin çalıştırma adımı
yerine konak kapıları doğrudan çağrılıyor.
