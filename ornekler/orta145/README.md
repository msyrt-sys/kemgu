# KEMGU ile sekiz orta boy program

Depo kökünde aşağıdaki komut sekiz uygulamayı geçici dizinde derler. Her girdiyi bağımsız Python karşılığına da verir, çıkış kodunu ve standart çıktının her baytını karşılaştırır. Sabit beklentili örnekler iki tarafı da sınar. [Ölçüm ve bulgular](../../docs/drivers/codex145_bulgular.md) tüketilen belleği ve örneklerin sınırlarını açıklar.

```sh
systemd-run --user --scope -p MemoryMax=2G make -j1 -f Makefile -f tests/drivers/mk/145-orta.mk calistir_orta145
```

Tek bir programı denemek için aşağıdaki örnekte `tablo` yerine alt dizinin adını koy. Derleyici ve çalışma zamanı nesnesi üstteki kapıda hazırlanır. Derleme ve çalıştırma komutlarını aynı kabukta yürüt.

```bash
systemd-run --user --scope -p MemoryMax=2G bash
set -e
d=$(mktemp -d build/orta145.XXXXXX)
ad=tablo
build/kemgu --check "ornekler/orta145/$ad/ana.kem"
build/kemgu --llvm "ornekler/orta145/$ad/ana.kem" > "$d/ana.ll"
clang -O1 "$d/ana.ll" build/kdl_runtime.o -pthread -lm -o "$d/ana"
(cd "$d" && ./ana '2,3,=A1+B1')
python3 -B tests/orta145/tablo.py '2,3,=A1+B1'
exit
```

Her araç tek UTF-8 argüman veya `--dosya YOL` alır. Girdi en çok 16.384 bayttır. Satır sonu LF veya CRLF olabilir. Örneklerde Bash'in `$'…'` yazımı gerçek sekme ve satır sonu üretir. Alan hataları standart çıktıda `HATA` ile başlar. Bu öğretim araçları tanı yazdıktan sonra da sıfır döner. Bir programın tüm örneklerini görmek için ilgili Python dosyasındaki `vakalar` listesini aç.

## [Hesap tablosu](tablo/ana.kem)

`$'2,3,=A1+B1\n4,5,=SUM(A1:B2)'` son sütunda 5 ve 14 verir. Çift tırnaklı CSV alanında virgül, satır sonu ve iki tırnakla yazılan tırnak korunur. A–Z sütunlarında en çok 512 hücre bulunur. Dört işlem, parantez, tekli işaret ve dikdörtgen aralıklarda SUM, AVG, MIN, MAX kullanılabilir. Boş hücre sayısal başvuruda sıfırdır. Bölme sıfıra doğru kırpılır. Sonuçlar dokuz basamakla sınırlıdır. Döngüde ilk formül ve dönüş yapılan adres yazılır.

## [Markdown → HTML](markdown/ana.kem)

`$'# Notlar\n- [x] **çay**\n- [ ] su'` başlık ve görev listesi verir. Paragraf, alıntı, numaralı liste, yatay çizgi, çitli kod, dış çizgili tablo, vurgu, üstü çizili yazı ve satır içi kod desteklenir. HTML özel karakterleri kaçırılır. Bağlantılar http, https, tek eğik çizgiyle başlayan yerel yollar ve sayfa içi hedeflerle sınırlıdır. Bu alt kümede bloklar iç içe geçmez. Açık kalan kod çiti hata verir.

## [Satranç](satranc/ana.kem)

`'7k/8/8/8/8/8/8/K7 w - -'` üç yasal hamle ve ilk tercih olarak a1a2 verir. FEN'in ilk dört alanını yaz. Program şah tehdidi, mat, pat, rok, geçerken alma ve dört terfiyi işler. Rakip tek hamlede alınan taşın değerini ve terfi kazancını toplar. Eşitlikte a8'den h1'e taramada ilk hamleyi seçer. Geçmişe bağlı beraberlikleri, konumun oyunun başından erişilebilirliğini ve daha sonraki hamleleri incelemez.

## [Çift kayıtlı defter](defter/ana.kem)

Boş, yazılabilir ve yalnız bu örneğe ayrılmış bir çalışma dizininde önce `'ekle 2024-02-29 Kasa Banka 12.30 ilk çekim'`, sonra ayrı çağrılarda `'hesap Kasa'` ve `'mizan'` dene. Sıra tarih, borç hesabı, alacak hesabı, pozitif tutar ve açıklamadır. Kuruş yazılırsa iki basamak gerekir. `liste`, `ay 2024-02`, `ara çekim`, `eşik 10` ve `ters 1` de geçerlidir. Birden çok ekleme satırı birlikte doğrulanır. Tek yazıcı, 256 KiB defter ve 512 bayt kayıt sınırı vardır. Program çalışma dizinindeki defter.yeni dosyasını yazıp defter.txt üzerine taşır. Elektrik kesintisine karşı kalıcılık garantisi vermez.

## [Yığın dili](yorum/ana.kem)

`': kare kopya * ; 0 !x 5 tekrar $x 1 + !x son $x @kare'` çıktısı 25'tir. Sözcükleri boşlukla ayır. İşlevler yığını ve değişkenleri paylaşır. `ise … yoksa … son` koşulu, `tekrar … son` sayıyı tüketir. Dört işlem, kalan, küçük, büyük, eşit, kopya, at, takas, boy ve yaz vardır. Yazılan değerlerden sonra kalan yığın basılır. İç içe çağrı sınırı 48, yığın 1.024 öğe, işlem bütçesi 20.000 ve sayı sınırı dokuz basamaktır.

## [Rota](rota/ana.kem)

`$'S9H\n...'` girdisinde alttan dolaşan yolun bedeli 4'tür. En çok 128 × 128 karede S başlangıç, H hedef, # duvar, 1–9 giriş maliyetidir. Diğer açık kareler bir tutar. Oklar çıkış yönünü sınırlar. Dijkstra araması eşit maliyette önce üstteki, sonra soldaki kareyi işler. Çıktı maliyeti, adım sayısını, en ucuz yolların sayısının 1.000.000.007 ile bölümünden kalanı, U/D/L/R yönlerini ve yıldızlı rotayı gösterir.

## [Metin düzenleyici](duzen/ana.kem)

`$'çiğ\nsil\t1\t1\ngeri\nara\tğ'` önce 2, sonra çiğ yazar. İlk satır metindir. Sonraki satırlarda komut ve alanları sekmeyle ayır. `ekle konum metin`, `sil/kes/kopyala konum adet`, `yapıştır konum`, `ara metin`, `değiştir eski yeni`, `satır numara`, `bilgi`, `temizle`, `çevir`, `geri` ve `ileri` desteklenir. Metin içinde ters bölü ile n, t veya ters bölü yazılabilir. Konum sıfırdan başlayan Unicode kod noktasıdır. Satırlar birden başlar. Değiştirme çakışmasızdır. En çok 512 değişiklik geri alınabilir. Pano geçmişten bağımsızdır.

## [Ders yerleştirici](ders/ana.kem)

`$'2 20 30\nFizik Ali A 25 10\nTürkçe Ali B 20 11'` iki zaman dilimi ve 20, 30 kişilik odalar tanımlar. Diğer satırlarda benzersiz ders adı, öğretmen, grup, kişi sayısı ve uygunluk maskesi bulunur. 1 uygun zamanı gösterir. Çıktıda önce birden başlayan zaman ve oda gelir. Aynı öğretmen, grup veya oda bir saatte iki kez kullanılamaz. Program en az seçeneği olan dersi önce dener ve ilk çözümü verir. Üst sınırlar 32 ders, 16 dilim, 8 oda ve 20.000 yerleştirme denemesidir. Bütçe tükenmesiyle olanaksızlık ayrı sonuçlardır.
