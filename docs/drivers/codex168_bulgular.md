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

## Yöntem ve gecikme ölçümleri

Her satırda yeni bir süreç, 2.000 ısınma ve 20.000 ölçüm adımı var.
Süreler gönderimden son beklenen yayına veya yanıta kadar geçen mikrosaniyelerdir.
İstemcinin JSON okuması dahildir. Zamanlama tek paylaşımlı makinede
yapıldığı için küçük değişimler hız garantisi vermez.

| İşlem | Belge (B) | Tanı | Bağımlı | Önce B/adım | Sonra B/adım | Önce p50/p95 (µs) | Sonra p50/p95 (µs) |
|---|---:|---:|---:|---:|---:|---:|---:|
| didOpen | 75 | 0 | 0 | 161.17 | 0.00 | 88.4/102.0 | 87.3/96.7 |
| didChange | 75 | 0 | 0 | 161.17 | 0.00 | 83.5/97.8 | 88.7/97.6 |
| didSave | 75 | 0 | 0 | 161.17 | 0.00 | 84.4/97.4 | 81.7/98.0 |
| didClose | 75 | 0 | 0 | 0.00 | 0.00 | 42.8/51.8 | 42.1/51.2 |
| bos-kapat | 75 | 0 | 0 | 154.49 | 0.00 | - | - |
| ac-kapat | 75 | 0 | 0 | 310.61 | 0.00 | 108.5/121.6 | 114.8/131.2 |
| hover | 75 | 0 | 0 | 156.10 | 0.00 | 42.4/51.5 | 43.9/57.8 |
| definition | 75 | 0 | 0 | 155.02 | 0.00 | 44.8/52.8 | 49.7/81.8 |
| references | 75 | 0 | 0 | 151.95 | 0.00 | 47.4/55.3 | 46.3/56.1 |
| rename | 75 | 0 | 0 | 152.07 | 0.00 | 54.3/63.4 | 53.0/62.5 |
| completion | 75 | 0 | 0 | 150.39 | 0.00 | 66.1/77.2 | 64.6/73.2 |
| semanticTokens/full | 75 | 0 | 0 | 154.53 | 0.00 | 51.4/60.3 | 57.8/67.5 |
| documentSymbol | 75 | 0 | 0 | 154.53 | 0.00 | 53.7/66.7 | 56.1/86.1 |
| workspace/symbol | 75 | 0 | 0 | 160.12 | 0.00 | 39.2/50.1 | 41.1/55.3 |
| didChange | 4096 | 0 | 0 | 164.34 | 0.00 | 226.1/245.8 | 227.2/245.4 |
| didChange | 256 | 0 | 0 | 161.17 | 0.00 | 94.9/107.2 | 102.0/115.0 |
| didChange | 256 | 5 | 0 | 162.43 | 0.00 | 147.0/157.6 | 164.4/255.4 |
| didChange | 75 | 0 | 3 | 151.85 | 0.00 | 555.3/630.6 | 603.2/852.4 |

- `didOpen` aynı URI'yi, `didChange` tam metni yineler. `didSave` sırasında
  sunucunun bu sürümde doğrudan gönderdiği tanı yayını okunur. Üç bağımlıda
  dört yayın da sırasıyla doğrulanır. Boyut farkı boşlukla, tanı farkı
  eşit uzunluktaki metinde beş tanımsız çağrıyla oluşturulur.
- `didClose` öncesinde 22.000 farklı belge açılır. Bu satırın tabanda da
  0 çıkması yanıltıcıdır. Belge sayısı azalırken RSS sabit kalabiliyor.
  Sayaçlı tabanda 22.000. okumadan 44.000. okumaya yuva blokları 22'den
  43'e çıkıyor. `bos-kapat` kapalı URI'ye yanıtsız bildirim gönderir,
  her 200 ölçüm adımında bir sıra sorgusu ekler. `ac-kapat` adımı iki
  çerçevedir. Bu iki kontrol sabit belge sayısında büyümeyi gösteriyor.
- Tek çerçeve başına aynı yuva ayrılıyor. Belge boyu, tanı sayısı ve
  bağımlılar işlem süresini etkiliyor. Kalıcı büyüme bu değişkenlerle
  orantılı değil. Düzeltme sonrası 18 satırın tümünde eğim sıfır.

## Davranış eşliği

`tests/lsp168/eslik.py` her iki ikiliye de **aynı çalışma ağacındaki aynı
girdiyi** verdi. Böylece derleyicinin kendi kaynağındaki değişiklik, o kaynağın
ürettiği IR ile karıştırılmadı. İzlenen tüm yollar `git ls-files -z -- '*.kem'`
ile alındı. Sembolik bağ olan 16 yol da dahil. Karşılaştırma, standart çıktı
ve standart hatanın bütün baytlarını ve dönüş kodunu kapsadı.

| Kip | Girdi | Çıkış 0 | Çıkış 1 | Fark |
|---|---:|---:|---:|---:|
| `--checkdump` | 5.514 | 5.514 | 0 | 0 |
| `--llvm` | 5.514 | 3.293 | 2.221 | 0 |
| `--check` | 5.514 | 3.300 | 2.214 | 0 |
| `--lsp` | 58 oturum | 57 | 1 | 0 |

LSP korpusunun 393 beklenen yanıtı için ham akış sırası da karşılaştırıldı.
Parçalı gönderimi ve beklenen içeriği ayrıca `calistir_lsp_kahin` sınadı.
Sabit nokta karşılaştırmasında 363.473 IR satırı ve 737 dosyanın tanıları
iki kuşakta aynıydı.

| `tests/girdi98/oturum.py` | RSS açıklığı önce / sonra (KiB) | p50 önce / sonra (µs) | p95 önce / sonra (µs) |
|---|---:|---:|---:|
| 2.000, 😀 | 568 / 68 | 273 / 291 | 559 / 587 |
| 2.000, 🚀🌍 | 568 / 68 | 302 / 243 | 480 / 443 |
| 14.400, 🌍 | 2.796 / 68 | 292 / 282 | 449 / 570 |

2.048 KiB kabul sınırı ve özgün sınama değişmedi. Son satırda ortanca
10 µs düştü, p95 121 µs arttı. Ek deneyde aynı `Oturum.tur` sırasını
2.000 ısınma ve 100.000 ölçüm adımıyla koştum. Bu ölçümde her adımdaki
ayrı CLI çağrısını ve kayıt sonrası ek sorguyu çıkardım. Eğim 153,91 → 0,00
B/adım, p50 189,6 → 184,5 µs, p95 278,3 → 280,1 µs. Düzeltilmiş ikilide
ilk ve son RSS 5.812.224 bayt.

## C168-001 · Sabit sayıda çıktı tutamacı

Ayrı bir bağlayıcı iziyle `build/kemgu --lsp </dev/null` yolunu denedim.
`lsp_calistir` içindeki çıktı kipi açılışı ile `main` sonundaki boşaltma birer
yazma tutamacı açıyor. İkisinin de kapatma çağrısı yok. Boş girdide iki
açma ve sıfır kapatma, başlatma ve düzgün kapanışla dört açma ve iki
kapatma görüldü. Girdi okuma ve yanıt başına boşaltma dengeli. Bu sabit
iki yuva istek sayısıyla büyümüyor. Görev sınırı gereği değiştirilmedi.

## Bozma ve ek ölçümler

Düzeltmenin tek bırakma noktasını `build/` altındaki kaynak kopyasından
çıkardım. Eşleşme sayısı 1 → 0, tohumun ürettiği IR'de
`call void @kdl_dosya_kapat` sayısı 3 → 2 oldu. Kopya derlendi. Kısa kapı
20.000 adımda 161,17 B/adım ölçüp büyüme nedeniyle 1 döndürdü. Eski
üretim ikilisi aynı nedenle kaldı. Düzeltilmiş üretim ikilisi 0,00 B/adım
ile geçti.

İlk zamanlama tablosundaki değişkenliği sınamak için her iki ikiliyi
aynı çekirdekte dört kez, her turda sıralarını değiştirerek ölçtüm.
Her oturumda 2.000 ısınma ve 3.000 ölçüm adımı vardı. Dört koşumun
ortanca p50/p95 değerleri (µs) bağımlısız `didChange` için
89,00/103,45 → 88,20/103,40, üç bağımlıyla 548,55/627,75 → 538,05/559,10.
İlk tablodaki p95 artışı bu iki deneyde tekrarlanmadı.
