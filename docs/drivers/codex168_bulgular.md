# G540 · Dil sunucusunun oturum belleği

## Ömürler

| Veri | Doğduğu yer | Gerekli ömür | Tabandaki davranış |
|---|---|---|---|
| Standart girdi tutamacı | `ls_oku`, her çerçevede `dosya_ac` | Başlık ve gövde okunana kadar, EOF ve geçersiz boy dahil | Kapatılmıyor. Her okumada yeni yuva süreç sonuna kadar açık. |
| Standart çıktı | `lsp_calistir` ikili kip açılışı, `ls_gonder` boşaltması | Kip oturum boyunca, boşaltma başına bir tutamaç | İlk açılış sabit, her yanıtın boşaltma tutamacı hemen bırakılıyor. |
| Evre ve yuva doluluğu (`ev`, `du`) | `lsp_calistir`, ilk açılış | Evre kapanışa, yuva belge kapanana kadar | `didClose` yuvayı boşaltır, `didOpen` yeniden kullanır. Kapasite eşzamanlı belge tepesine bağlı. |
| URI ve normal yol (`ur`, `iz.yol`) | Yeni yuvada `didOpen` | Belge kapanana kadar | Kapanışta boş dizgi, eski değer sonraki tahliyede kök değil. |
| Belge metni (`ic`) | Açış, değişiklik, kayıt | Sonraki sürüm ya da kapanışa kadar | Aynı yuva güncellenir, kapanışta temizlenir. |
| Bağımlılık yolları (`iz.bag`) | Her `ls_incele` çağrısında yeni liste | Kök yeniden incelenene ya da kapanana kadar | Yeniden incelemede değiştirilir, kapanışta boş liste konur. |
| Çerçeve, JSON, çözümleme ağacı, tanı ve yanıt tamponları | `ls_oku`, `ls_isle` ve alt çağrılar | İstek sonuna kadar | Canlı köklere yazılmayanlar sonraki bölge tahliyesinde bırakılır. İlk eşik öncesi sabit taban oturumla biter. |

`dosya_kapat` standart girdide işletim sisteminin akışını açık tutup KEMGU
yuvasını serbest listeye döndürür. Çalışma zamanı bu listeyi yeniden kullanır.
Dosya tanıtıcısı saymak aynı akışa ait bu ayrı yuvaları göstermez.

## Ayrılan bellek nereye gidiyor?

Ölçüm ikilisinde GNU bağlayıcısının `--wrap` seçeneğiyle girdi açma ve
kapatmayı, ayrıca doğrudan `malloc`, `calloc`, `realloc` ve `free` çağrılarını
saydım. Başarılı yeniden ayırma, eski bellek varsa bir bırakma ve bir
ayırma sayılır. `mallinfo2` bağımsız olarak glibc yığınını gösterir. Anlık
görüntü yeni okuma açıldığında alınır, o tutamaç henüz kapatılmamıştır.

| didChange oturumu | İlk 1.000 okuma, iki sürüm | 22.000 okuma, önce | 22.000 okuma, sonra |
|---|---:|---:|---:|
| Girdi kapatma | 0 / 999 | 0 | 21.999 |
| Ayırma / bırakma | 13.386 / 13.365 | 295.407 / 295.365 | 295.386 / 295.365 |
| 1.024 yuvalık blok | 1 | 22 | 1 |
| Bölge açma / bırakma | 79.904 / 79.901 | 1.762.904 / 1.762.901 | 1.762.904 / 1.762.901 |
| Canlı bölge kapasitesi (B) | 983.040 | 983.040 | 983.040 |
| glibc kullanılan (B) | 1.001.040 | 4.269.984 | 1.001.040 |
| glibc boş (B) | 592.304 | 706.656 | 592.304 |

Aynı tahliye evresinde eski sürümün fazladan 21 ayırması var. Ölçülen
yuva boyu 152 bayt. 21 × 1.024 × 152 = 3.268.608 bayt. Kullanılan
yığındaki 3.268.944 bayt farkla arada blok başına 16 bayt kalıyor.
Büyümeyi açık tutulan yuvalar açıklıyor. Ayırıcı parçalanması bu farkı
açıklamıyor. Tüm ölçümler aynı makinede, Linux aarch64, 4 KiB sayfalarla yapıldı.

### Tekrar ölçme

Düzeltmeden önce ve sonra aynı komutları kendi derleme çıktılarıyla
çalıştırın. Geçici dizini koruyarak eski ve yeni ikiliyi
`python3 -B tests/lsp168/eslik.py ESKİ YENİ` ile karşılaştırabilirsiniz.
Normal RSS ve gecikme ölçümü üretim ikilisiyle, sayaç deneyi ayrı ikiliyle yapılır.

```bash
set -e
ulimit -v 2097152
make -j2 build/kemgu build/kdl_runtime.o
d=$(mktemp -d build/lsp168-XXXXXX)
cp build/kemgu "$d/kemgu"
python3 -B tests/lsp168/olc.py "$d/kemgu"
clang -O0 -c -x ir build/codegen.ll -o "$d/derleyici.o"
gcc -Wall -Wextra -Werror -O2 -Iruntime tests/lsp168/sayac.c "$d/derleyici.o" \
  build/kdl_runtime.o -Wl,--wrap={malloc,free,calloc,realloc,kdl_dosya_ac,kdl_dosya_kapat} -o "$d/say"
python3 -B tests/lsp168/olc.py "$d/say" --yontem didChange --sayac
```

`S168` alanları sırasıyla girdi açma, kapatma, ayırma, bırakma, yuva bloğu
sayısı, yuva boyu, bölge açma, bölge bırakma, canlı bölge kapasitesi,
kullanılan ve boş yığın baytlarıdır.

## Kısa ve uzun kapı

`make calistir_lsp168` 2.000 ısınma adımından sonra 20.000 tam belge
değişikliğini aynı sunucuda ölçer. `make calistir_lsp168_uzun` aynı deneyi
100.000 adımla yapar ve yalnız dayanıklılık takımına bağlıdır.
Her tanının URI'si ve sayısı, başlatma, kapanış, dönüş kodu ve fazladan
çıktı denetlenir. Linux'ta `smaps_rollup` üzerinden eşit aralıklı 101
RSS örneği alınır. Aralarında en az yarım koşum bulunan çiftlerin
eğimlerinin ortancası kullanılır. Böylece tek uç örnek sonucu belirlemez.
En kısa aralıkta bir 64 KiB sayfa kadar fark kabul edilir. Eşikler
6,5536 ve 1,31072 B/adım. Yapay 4 ve 64 KiB basamaklarında tek sıçrama
geçer, 16 B/adım büyüme reddedilir. Linux dışında yalnız bu yapay
denetimler çalışır ve RSS atlaması açıkça bildirilir.
