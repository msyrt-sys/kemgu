# Dalga 175 · Standart kütüphanede ölçülen iş

ARM64 Linux üzerinde `5bcf08890` ile aynı girdilerde 63 ölçüm yapıldı. 16 kütüphane modülü ve
bir ayrı öneri için çıktı izleri eşleşti. Tabanı tekrar derleyince 47 ürün denetimi ve önerinin
5 denetimi kırmızı oldu. Değişmeyen 11 ölçüm de kapıda kalıyor. Yeni bir C175 derleyici kusuru bulunmadı.

## Deneyi yineleme

```sh
make -j2 -f Makefile -f tests/drivers/mk/176-hiz.mk calistir_hiz175
python3 -B tests/hiz175/kapi.py --olc --taban 5bcf08890
python3 -B tests/hiz175/kapi.py --taban 5bcf08890
```

Son komutun performans eşiklerinde başarısız olması beklenir. İlk komut Git geçmişi gerektirmez.
Kapı, sürücü alt yapımında `calistir_std113` üzerinden kısa takıma bağlıdır.
[Deneyler](../../tests/hiz175/deney.py) her modülde 14 sınır, 14 sabit tohumlu rastgele ve
3 ölçek girdisi çalıştırır. [Çıktı izleri](../../tests/hiz175/cikti.tsv) taban programlarının
standart çıktılarının SHA-256 özetidir. Çağrıların sonuçlarıyla birlikte kaynak dizi içerikleri
de karşılaştırılır. Dosyalar her çalıştırma için ayrı bir `build/` alt dizinindedir.

[Sayaç](../../tests/hiz175/kapi.py) yalnız deneyin LLVM çıktısına çağrı ekler.
N = 128, 4N = 512, 10N = 1280. Tablo sütunlarındaki çiftler önce → sonra sırasındadır.
İş toplamı çalıştırılan dalları, boy sorgularını, dizi okuma, yazma ve eklemelerini,
büyütme yoluna geçişleri, bölme ve kalanı ve seçilmiş yerleşik çağrılarını sayar.
Önbelleksiz `kdl_metin_bayt` çağrısında denetlenen önek de sayılır. Süre ya da işlemci
komutu ölçülmez. Farklı olayların maliyetleri eşit değildir. Özellikle ön ayırmada birkaç
ek dal karşılığında büyütme yolu kapanır. Büyütme her zaman kopya gerektirmez, son tampon
yerinde genişleyebilir. 4N işi N işinin 7 katını aşarsa kapı kırmızıdır. Sabit iş beklenen
boy sorgularında ve özel sayaçlarda daha sıkı sınırlar uygulanır.

## Sonuçların yorumu

- **5 ve 8** · `kdl.uzunluk_g` doğrulanmış uzunluğu saklar. `kdl.bayt_g` bu aralıkta
  doğrudan okur. 11 döngüde `metin_baytlari` denemesi ek iş çıkardı. Örneğin karakter
  sayısı 28419 → 31877, yansıtma 45700 → 59522, uzantı 772 → 902 oldu. Bu denemeyi
  geri aldım. Liste birleştirmede geniş toplamla ön ayırma kaldı. Türkçe harfleri
  çalışma zamanı zaten dönüştürüyor, üstteki beş değiştirme çağrısı kalktı.
- **6** · Yazıcı iç içe kaplarda aynı tamponu kullanır. Uzun metinle birlikte derinlik
  de N/10 büyütüldü. İş oranı 13,66 → 3,95. Anahtar ve değer sayısı farklıysa kısa olan
  korunur. Sonlu olmayan sayı bütün çıktıyı geçersiz kılar. Ayrıştırıcı 2–4 baytlı UTF-8
  dizilerini kaynakta sınar. Ek indeks denetimlerine karşılık kısa metin üretimi 385 → 1.
  Tamsayıyı tekrar biçimlendirme kalktı. Ondalık okuma taşmayı gerçek sıfırdan ayırmak için
  geçerlilik denetimini korur. Yazma ve okuma farklı aralıklarda ölçülür.
- **7** · Bir çıkarma ölçüldü. Eski dizinin korunması gerektiği için n−1 öğe hâlâ kopyalanır.
  Art arda tümünü boşaltma O(n²). Ayrı bir kuyrukta baş konumu ve uzunluk, yığın ve öbekte
  mantıksal uzunluk tutulması önerilir. Mevcut imzalar ve eski dizinin içeriği korunur.
- **16** · Genel işlevler yalnız eşitlik ister. Ardışık tekrarlar tek üyelik taraması paylaşır.
  Gruplu ölçümde 16 farklı anahtar var. Tekrar aramasında ilk öğe yalnız son konumda yinelenir.
  Tümü farklı anahtarlarda genel yol hâlâ O(n²). [tam32 önerisi](../../tests/hiz175/kume.kem.in)
  sıralı kopya ve ikili aramayla O(n log n) çalışır. Çıktıyı özgün sırada verir. Son beş satırdaki
  ölçümler farklı anahtarlarda eski genel yol ile bu öneriyi karşılaştırır. Genel API'ye
  sıralama şartı eklenmedi. Ayrı bir genel giriş için gereken sözleşme ve test envanteri
  (`tools/belge/sozlesme.tsv`, `tests/stdlib/ek/`) dalga kapsamı dışındadır.
- **17** · Bilinen boylarda ön ayırma kullanıldı. Boy hesapları geniş veya toplama öncesi
  sınanmış. Ters aralık boş kalır. `son_n` yalnız soneki gezer. Birleştirme sıralaması ilk
  ikilileri sıralı ekler, kaynak ve hedefi değiştirir. Gerekirse en son bir kez geri kopyalar.
  ±0 işaretleriyle kararlılık, tek kalan öğe ve 32 biti aşan değerler sınandı.
- **18** · Çarpımda sol matrisin satır sayısı büyür, iç boy ve sağdaki sütun sayısı 16'dır.
  İki komşu sütun sol okumayı paylaşır. Ara toplamlar ayrı üst ve alt sözcüklerde tutulur.
  Birim matrisin kenarı 8, 16, 25'tir. Tablo deneyinde tüm anahtarlar son kovada çakışır.
  `tablo_boyut` için sabit zamanlı sayaç eklemek belgelenmiş 1+3K düzenini değiştirir.
  Tam tarama korundu. `tablo_bos_mu` ilk dolu yuvada durur, boş tabloda hâlâ O(K).
- **19** · Altı yardımcıda boy bilgisi doğrudan dizi başlığından alınır.
- **Ek havuz 24** · Başarılı okumada dosya boyu biliniyorsa ayrı varlık sorgusu kalktı.
  `oku_metin` ve `oku_satirlar` için normal dosyada iki açma kaldı. Boy bilgisi NUL hatasını
  korur. `ekle_satir` satır sonunu tek bayt yazar. `dosya_parca_oku` hedefi `Dizi<dtam8>`,
  `metin_baytlardan` girdisi `Dizi<tam8>` olduğundan işaret dönüşümü korunur.

## İşlev başına ölçüm

Son sütun N'deki seçilmiş olayı gösterir. Dosya satırlarında boy, varlık, okuma ve açma
çağrıları sayılır. Satır eklemede açma ile satır sonu metni üretimi birlikte sayılır.
JSON metin sayısı bayt dizisinden metne geçiş ve metin birleştirme çağrılarıdır.

### 5 ve 8 · Metin ve yol

| İşlev | N işi | 4N işi | N özel sayaç |
|---|---:|---:|---|
| `karakter_sayisi` | 28419 → 28419 | 113667 → 113667 | — |
| `yansit` | 45700 → 45700 | 182788 → 182788 | — |
| `birlestir_liste` | 22321 → 22339 | 89137 → 89155 | büyütme 11 → 0 |
| `sadece_rakam_mi` | 772 → 772 | 3076 → 3076 | — |
| `sadece_harf_mi` | 38788 → 38788 | 155140 → 155140 | — |
| `kirp_sol` | 1411 → 1411 | 5635 → 5635 | — |
| `kirp_sag` | 1411 → 1411 | 5635 → 5635 | — |
| `sozluk_karsilastir` | 33799 → 33799 | 135175 → 135175 | — |
| `kod_noktalari` | 38787 → 38787 | 155139 → 155139 | — |
| `kucukharf` | 6 → 1 | 6 → 1 | değiştirme 5 → 0 |
| `buyukharf` | 6 → 1 | 6 → 1 | değiştirme 5 → 0 |
| `ust_dizinde_mi` | 820 → 820 | 2740 → 2740 | — |
| `uzanti` | 772 → 772 | 3076 → 3076 | — |

### 24 · Dosya işlemleri

| İşlev | N işi | 4N işi | N özel sayaç |
|---|---:|---:|---|
| `ekle_satir` | 5 → 4 | 5 → 4 | çağrı 2 → 1 |
| `oku_metin` | 8 → 9 | 8 → 9 | çağrı 3 → 2 |
| `oku_satirlar` | 2092 → 2093 | 8236 → 8237 | çağrı 3 → 2 |
| `boyut` | 5 → 3 | 5 → 3 | çağrı 2 → 1 |

### 6 · JSON

| İşlev | N işi | 4N işi | N özel sayaç |
|---|---:|---:|---|
| `yaz` | 115976 → 19562 | 1583930 → 77315 | metin 20 → 1 |
| `ja_metin` | 26533 → 27941 | 106021 → 111653 | metin 385 → 1 |
| `ja_sayi` | 17885 → 16733 | 76253 → 71645 | biçimleme 128 → 0 |

### 7 · Kuyruk, yığın ve öbek

| İşlev | N işi | 4N işi | N özel sayaç |
|---|---:|---:|---|
| `kuyruk_cikar` | 1019 → 1021 | 4091 → 4093 | büyütme 6 → 0 |
| `yigin_cek` | 1019 → 1021 | 4091 → 4093 | büyütme 6 → 0 |
| `obek_cek` | 1208 → 1210 | 4363 → 4365 | büyütme 6 → 0 |

### 16 · Genel küme işlevleri

| İşlev | N işi | 4N işi | N özel sayaç |
|---|---:|---:|---|
| `benzersiz` | 7427 → 1824 | 29699 → 4512 | okuma 1200 → 263 |
| `kesisim` | 63363 → 8816 | 972291 → 33968 | okuma 10456 → 1427 |
| `fark` | 63363 → 8816 | 972291 → 33968 | okuma 10456 → 1427 |
| `birlesim` | 20998 → 4416 | 83974 → 9792 | okuma 3432 → 662 |
| `tekrar_eden_mi` | 1146 → 768 | 4602 → 3072 | okuma 254 → 128 |

### 17 · Dizi, sıralama ve rastgele dizi

| İşlev | N işi | 4N işi | N özel sayaç |
|---|---:|---:|---|
| `kopyala` | 1027 → 1028 | 4099 → 4100 | büyütme 6 → 0 |
| `birlestir_iki` | 2054 → 2059 | 8198 → 8203 | büyütme 7 → 0 |
| `dilimle` | 831 → 834 | 3287 → 3290 | büyütme 6 → 0 |
| `tekrarla` | 3090 → 3094 | 12306 → 12310 | büyütme 8 → 0 |
| `aralik` | 1282 → 1285 | 5122 → 5125 | büyütme 7 → 0 |
| `aralik_adim` | 433 → 442 | 1713 → 1722 | büyütme 6 → 0 |
| `son_n` | 943 → 347 | 3759 → 1371 | okuma 128 → 42 |
| `hizli_sirala` | 19605 → 12461 | 97821 → 63035 | yazma 1792 → 896 |
| `sirali_ekle` | 1086 → 1088 | 4172 → 4174 | büyütme 7 → 0 |
| `birlestir_sirali` | 3978 → 3980 | 15882 → 15884 | büyütme 7 → 0 |
| `rastgele_dizi` | 1541 → 1543 | 6152 → 6154 | büyütme 6 → 0 |
| `rastgele_boyut` | 517 → 1 | 2053 → 1 | okuma 128 → 0 |

### 17 ve 18 · Matris ve tablo

| İşlev | N işi | 4N işi | N özel sayaç |
|---|---:|---:|---|
| `mat_olustur` | 647 → 647 | 2567 → 2567 | büyütme 6 → 0 |
| `mat_birim` | 485 → 485 | 1861 → 1861 | büyütme 5 → 0 |
| `mat_topla` | 1797 → 1797 | 7173 → 7173 | büyütme 6 → 0 |
| `mat_skaler_carp` | 1411 → 1412 | 5635 → 5636 | büyütme 6 → 0 |
| `mat_transpoze` | 1094 → 1095 | 4166 → 4167 | büyütme 6 → 0 |
| `mat_carp` | 14378 → 9907 | 57482 → 39595 | okuma 4096 → 3072 |
| `mat_konum` | 20 → 16 | 20 → 16 | bölme/kalan 2 → 1 |
| `tablo_olustur` | 1927 → 1927 | 7687 → 7687 | büyütme 8 → 0 |
| `tablo_boyut` | 775 → 775 | 3079 → 3079 | okuma 129 → 129 |
| `tablo_bos_mu` | 775 → 9 | 3079 → 9 | okuma 129 → 2 |
| `tablo_bul` | 1801 → 1674 | 7177 → 6666 | bölme/kalan 129 → 1 |
| `tablo_koy` | 2058 → 1931 | 8202 → 7691 | bölme/kalan 129 → 1 |
| `tablo_sil` | 1800 → 1672 | 7176 → 6664 | bölme/kalan 129 → 1 |

### 19 · Boy sorguları

| İşlev | N işi | 4N işi | N özel sayaç |
|---|---:|---:|---|
| `ist_boyut` | 517 → 1 | 2053 → 1 | okuma 128 → 0 |
| `geo_boyut` | 517 → 1 | 2053 → 1 | okuma 128 → 0 |
| `dizi_uzunluk` | 517 → 1 | 2053 → 1 | okuma 128 → 0 |
| `dizi_say` | 517 → 1 | 2053 → 1 | okuma 128 → 0 |
| `kesir_gecerli_mi` | 518 → 2 | 2054 → 2 | okuma 128 → 0 |

### 16 · Ayrı tam32 önerisi

| İşlev | N işi | 4N işi | N özel sayaç |
|---|---:|---:|---|
| `benzersiz` | 50435 → 23494 | 791555 → 114260 | okuma 8256 → 3202 |
| `kesisim` | 75470 → 46917 | 1186574 → 229281 | okuma 12417 → 6339 |
| `birlesim` | 124684 → 53388 | 1973260 → 255322 | okuma 20546 → 7298 |
| `fark` | 74694 → 46909 | 1183494 → 229273 | okuma 12290 → 6339 |
| `tekrar_eden_mi` | 73667 → 14762 | 1179395 → 72248 | okuma 16256 → 2174 |

## Bölge belleği

Bayt cinsinden çağrı öncesine göre artış. Tepe değeri o çağrıdaki canlı blok kapasitesinin
en yüksek artışıdır. Mevcut bloğa sığan tahsis tepeyi yükseltmez. Kalan değer çağıranın
bölgesindeki kullanımdır. İç bölgeler kapanabilir veya sonuç başka bir bölgede yaşayabilir.
Sıfır bu nedenle tahsis yapılmadığını göstermez. Tüm 63 aralıkta iki sayaç da ölçülür.

| İşlev | N tepe | 10N tepe | N kalan | 10N kalan |
|---|---:|---:|---:|---:|
| `birlestir_liste` | 0 → 0 | 196624 → 131072 | 7856 → 7488 | 151880 → 74320 |
| `kucukharf` | 0 → 0 | 396832 → 69152 | 23648 → 6928 | 235664 → 69144 |
| `buyukharf` | 65536 → 0 | 396832 → 69152 | 24296 → 6928 | 242064 → 69144 |
| `yaz` | 65536 → 0 | 4325376 → 0 | 0 → 0 | 0 → 0 |
| `ja_metin` | 0 → 0 | 131072 → 65536 | 0 → 0 | 0 → 0 |
| `ja_sayi` | 65536 → 0 | 376848 → 376848 | 0 → 0 | 0 → 0 |
| `kuyruk_cikar` | 0 → 0 | 0 → 0 | 544 → 544 | 8224 → 5152 |
| `yigin_cek` | 0 → 0 | 0 → 0 | 544 → 544 | 8224 → 5152 |
| `obek_cek` | 0 → 0 | 0 → 0 | 544 → 544 | 8224 → 5152 |
| `hizli_sirala` | 65536 → 65536 | 65536 → 65536 | 0 → 0 | 0 → 0 |
| `mat_carp` | 0 → 0 | 0 → 0 | 544 → 544 | 8224 → 5152 |
| `tablo_olustur` | 0 → 0 | 0 → 0 | 2080 → 1584 | 16416 → 15408 |
| `benzersiz` | 0 → 65536 | 0 → 65536 | 544 → 1088 | 8224 → 13376 |
| `kesisim` | 0 → 65536 | 0 → 65536 | 544 → 2176 | 4128 → 22656 |
| `birlesim` | 0 → 65536 | 0 → 131072 | 1056 → 3168 | 8224 → 28776 |
| `fark` | 0 → 65536 | 0 → 65536 | 288 → 1920 | 4128 → 22656 |
| `tekrar_eden_mi` | 0 → 65536 | 0 → 65536 | 0 → 544 | 0 → 5152 |

Son beş bellek satırı da ayrı tam32 önerisine aittir. [Koşum ve bozma notları](codex175_ilerleme.md).
