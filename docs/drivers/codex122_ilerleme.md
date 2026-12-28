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

## C · Kitap ve tanılar

16.35 · [Bulgular](codex122_bulgular.md) ilk yazımdaki 39 satırı ve ilk
başarılı derlemeden sonra ayrıca denenmiş bir desen koşulunu ayrıştırıyor.
On tanı kodu ve on yazım örneği değerlendirildi. İki dersin doğrudan denetimi
8 koşum ve 2 beklenen ret verdi. Kitap aracının dosya başlığında kabul
etmediği `şekil.kem` adını `sekil.kem` yaptım. Bu hata derleyiciye ulaşmadı.
Her programın yardımına çıktı birimleri ve kullanım sınırları eklendi.
Özel modüllerle birlikte 150–186 satır, toplam 4.849 satır. Sonraki ek havuz
tekrarı 1.680/1.680, 39,80 sn.

## Sabotaj günlüğü

Her satır, geçici bir kaynak kopyasında bir kez değiştirilen ifade ve
farkı ilk gösteren girdidir. Özgün kaynak ve kayıtlı Python sonucu korunur.
Tüm değişiklikler -O2 ile bağlandı ve karşılaştırma kırmızı oldu.

| Program | Değişiklik | İlk fark |
|---|---|---|
| hesap | `n = n * x → n = n + x` | olağan |
| ini | `hücre(k.anahtar) → hücre(k.bölüm)` | olağan |
| sar | `konum + 1 + n → konum + 2 + n` | olağan |
| sayac | `d.adet[i] + 1 → d.adet[i] + 2` | olağan |
| takvim | `y % 400 == 0 → y % 300 == 0` | büyük |
| defter | `yeni<0 → yeni<1` | uç |
| stok | `n * f); → n * f + 1);` | olağan |
| plan | `ver a<b → ver a>b` | olağan |
| rota | `yeni<m[j] → yeni>m[j]` | olağan |
| sudoku | `b.tahta[y * n + j] == x → b.tahta[y * n + j] == 99` | olağan |
| satranc | `x * y == 2 → x * y == 3` | uç |
| yasam | `n == 3 → n == 4` | olağan |
| matris | `x * 1000.0 → x * 100.0` | olağan |
| buyuk | `t % 10 → t % 9` | olağan |
| kesir | `a.pay * sol + b.pay → a.pay * sol - b.pay` | olağan |
| huffman | `bit + n * f[i] → bit + n + f[i]` | olağan |
| lz | `a.uzunluk<3 → a.uzunluk<4` | olağan |
| turnike | `artır(d, 1) → artır(d, 0)` | olağan |
| kuyruk | `baş - t → baş + t` | olağan |
| sanal | `y[n - 1] - y[n] → y[n - 1] + y[n]` | olağan |
| desen | `niceleyici == 42 ve d → niceleyici == 63 ve d` | olağan |
| sablon | `t = metin_birlestir(t, x); → t = metin_birlestir(t, ad);` | olağan |
| duz | `i = k + 1; → i = k;` | olağan |
| pgm | `r.üst - b → r.üst - b + 1` | olağan |
| ses | `2 * merkez → 3 * merkez` | olağan |
| rapor | `yüzdelik(d, 50) → yüzdelik(d, 0)` | olağan |
| havuz | `k == 2 → k == 3` | olağan |
| kap | `ekle(a, x); → ekle(a, x + 1);` | olağan |
| ciz | `şekil_çiz(parçalar) → şekil_çiz(["K", "4"])` | olağan |
| csv | `dizi_ekle(alanlar, metin_birlestir(anahtar[j] → dizi_ekle(alanlar, metin_birlestir(anahtar[0]` | olağan |
