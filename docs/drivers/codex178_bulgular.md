# Dalga 178 · H8 kapı seçimi

İlk eşleşme, 9.518 izlenen yolun 289’unda kapı kaçırıyordu. Bütün eşleşmeleri
birleştirmek bu yolların 278’inde tekil seçimi genişletti, 11’inde tam takımı
seçti. Geri kalan 9.229 yolda sonuç aynı. Kaybedilen kapı yok.

## 1. Kural ve tüketiciler

`tools/kapi/kapi_haritasi.py` içindeki `eslesme` tüm tutan desenleri ve
kapıların küme birleşimini verir. Büyük ve küçük harf ayrımı korunur.
`fnmatchcase` için yıldız dizin ayırıcısını da kapsar. Parça adları ve satır
sırası öncelik vermez. Sıralama yalnız kararlı çıktı içindir.

- `tools/kapi/kapi_secici.py` gerekçede bütün desenleri gösterir. Sürücü
  tablosunun tazeliğini artık doğrudan değişen yol üzerinden kontrol eder.
  Normal eşleşme yoksa yalnız `+` satırları tam takım güvencesini daraltamaz.
  Geniş grafiğin tükettiği test yolunda ayrıca ek kapılar korunur.
  Açık `test_tumu` daima baskındır.
- `tools/kabul/durum.py` içindeki `Yuzey.eslesme` aynı birleşimi kullanır.
  Eşlenmeyen yol tek başına kabul kanıtını bayatlatmaz. Ölçütün kendi
  `yuzey` alanı ayrıca değerlendirilir.
- `secici_gecmisi.py` ve Dalga 64 sınaması seçicinin `sec` işlevini kullanır.
  `kayit_denetimi.py` ve `secici_ornekleri.py` aynı eşleştiriciyle satırların
  canlılığını denetler. İzlenmeyen geçici dosyalar satırı canlı gösteremez.
- `kapi_haritasi.py` içindeki üretici, `uretilenler.py` ve `yuzey_haritasi.py`
  kaynak grafiğini kullanır. Bunlarda ikinci bir öncelik kuralı yok.
  `birlesim_sonrasi.sh` ortak okuyucudan ve kayıt kapısından geçer.
  CI betiklerinde ayrı bir eşleştirici bulunmadı.
- `tests/kural/korpus.py` için `calistir_dil_tanimi`,
  `tools/sabotaj/denetle.py` için `calistir_sabotaj158` bağı sınanır.

## 2. Taban ve ölçümü yineleme

Görev commit’i `f741f580e`, ayrım noktası `76dec1c9a`. Ham tabanda okuyucu
`129-dilkural.tsv:5` ve `81-dil.tsv:1` içindeki `+belgeler/dil/*` çiftini
reddetti. Bu yüzden ölçüm tabanı olarak `1c467fe1a` kullanıldı. İki ek
kapı da korundu. Öncelik kuralı henüz değişmeden, özgün seçicinin yalnız bu
çift giderilerek kaydedilmiş çıktısıyla eski seçim hesabı 9.518 yolda birebir
karşılaştırıldı.

```sh
python3 -B tools/kapi/olcum178.py --taban 1c467fe1a
make -j2 -f tests/drivers/mk/178-kapi.mk calistir_kapi178
```

Ölçüm aracı iki kuralı aynı tabanın dosya listesine uygular. Yeni dosyalar
ortalamayı değiştirmez. `build/kapi178/` altında `eski.tsv` ve `yeni.tsv`
her yolun kapılarını, sayılarını ve bütçelerini içerir. `olu.tsv` eski ölü
satırları, `fark.tsv` her yoldaki ek ve kayıp kapıları, `kazanilan.tsv` kapı
başına etkilenen dosya sayısını verir. Kayıp varsa araç hata verir.

## 3. Seçim boyu ve maliyeti

| Kural ve küme | Dosya | Ortalama kapı | En çok kapı | Ortalama bilinen sn | En çok bilinen sn | Bilinen sn toplamı |
|---|---:|---:|---:|---:|---:|---:|
| Eski, tüm yollar | 9.518 | 181,679 | 347 | 21.545,325 | 41.076 | 205.068.399 |
| Yeni, tüm yollar | 9.518 | 182,749 | 347 | 21.681,543 | 41.076 | 206.364.929 |
| Eski, tam takım hariç | 4.687 | 11,280 | 222 | 1.414,603 | 29.229 | 6.630.243 |
| Yeni, tam takım hariç | 4.676 | 12,667 | 222 | 1.598,575 | 29.229 | 7.474.937 |

Her yol tek başına değişmiş kabul edildi. Tekil seçimde doğrudan istenen
benzersiz hedefler sayıldı. Tam takım simgesi kök Makefile önkoşul ağacındaki
347 `calistir_*` hedefine açıldı. Kayıt denetiminin alt make çağrılarıyla
ulaştığı 408 kapı ayrı bir ölçüdür. `test/kapi_butce.tsv` içinde 347 hedeften
136’sının bütçesi yok. Süreler bilinen bütçelerin toplamıdır. Paralellik,
eksik bütçeler ve ortak önkoşullar nedeniyle bu değerler duvar süresi tahmini
olarak kullanılamaz.

En büyük tekil seçim iki kuralda da `drivers/ortak/aritmetik.kem` için 222
kapı, 83’ü bütçesiz. Tam seçimde örnek yol `.gitattributes`. Tam takıma
çıkan 11 yol `boot/efi/` altında üç, `boot/rpi/` altında beş dosya ile
`boot/kabuk_yardim.dat`, `boot/kilavuz.dat` ve `boot/masa_yardim.dat`.
Genel `boot/*` kuralı da artık seçime katılır. Toplam 10.178 ek dosya-kapı
bağının 6.380’i tam takıma çıkmayan 278 yolda, 238 farklı kapıdadır.
Üretilen sürücü satırları da birleşime katıldığı için bazı tekil maliyetler
belirgin arttı. Örneğin `drivers/kripto/chacha20_poly1305.kem` 3 kapıdan
209 kapıya çıktı.

| Örnek yol | Eski seçimde eksik olan kapılar |
|---|---|
| `tests/qemu/rpi109.py` | `calistir_pi109`, `calistir_pi_kuyruk` |
| `tests/drivers/mk/127-gunluk.mk` | `calistir_kapi_kapsam` |
| `tools/belge/dil_denetle.py` | `calistir_dil_tanimi` |
| `belgeler/kurulum/telefon.md` | `calistir_telefon` |
| `docs/drivers/codex174_bulgular.md` | `calistir_belge_baglari`, `calistir_hiz174` |

## 4. Ölü satırlar ve kayıt

875 satırın 71’i gerçek yollara uyduğu halde eski öncelikte hiç
seçilmiyordu. Birleşim bu satırları erişilebilir yaptı. Hiçbir izlenen yola
uymayan dört desen kaldırıldı.

- `test/kapi_haritasi.tsv`
- `docs/drivers/codex129*`
- `docs/drivers/codex142*`
- `otomasyon/chatgpt/codex72_*.md`

Aynı desene sahip 20 normal ve ek satır çifti, kapıları korunarak birleştirildi.
Temizlik öncesi ve sonrası seçim tabloları birebir aynı. Dalga 178 için dört
yeni satırla birlikte sonuç 855 canlı satır. Çift kayıt tanısı iki kaynak
konumunu da verir. Boşta kalan desen ve kayıtlı bir kapıya bağlanmayan
satır hata üretir.

## 5. Sınamalar

Kök yapım dosyasını değiştirmeden sürücü alt yapımının konak şemsiyesine
`calistir_kapi178` eklendi. On sınama içinde altı satır sırası, iki parça
sırası, büyük-küçük harf ayrımı, ek desen, eşlenmeyen yol, tam ve geniş
takım davranışı, kabul bayatlığı, gerçek tüketiciler ve bozuk harita örnekleri
var. Dört kural ayrı ayrı bellekte bozuldu. İlk normal desene dönüşü
`test_sira`, ekleri yok saymayı `test_bayat`, tam takım güvencesinin kaybını
`test_tam`, bütün satırları canlı kabul etmeyi `test_olu` yakaladı. Bir testin
atlanması veya beklenmeyen hata vermesi bozma kanıtı sayılmaz.

## 6. Son 30 birleştirme

Yerel `git log --merges -30` listesindeki her commit için
`git log -1 --diff-merges=first-parent --no-renames --name-only -z`
kullanıldı. İki harita aynı gerçek yol listelerine uygulandı. Bu ölçüm
geçmişte hangi testlerin gerçekten koştuğunu göstermez.

1.526 değişiklik kaydı ve 1.284 farklı yol var. 17 birleştirmede iki kural da
tam takımı seçti. Bir birleştirmede ilk ebeveyne göre fark yoktu. Tek başına
ele alındığında 21 birleştirmedeki 69 yol kaydı ek tekil kapı kazandı.
Dosyaların birlikte seçimi 7 birleştirmede genişledi, toplam 36 ek hedef
ve 7 farklı kapı çıktı. Hiçbir seçim daralmadı.

| Birleştirme | Yol | Eski | Yeni | Ek kapılar |
|---|---:|---:|---:|---|
| `42ce5d3f9` | 18 | 18 | 23 | Beş ortak kapı |
| `1ce53c499` | 18 | 9 | 15 | Beş ortak kapı ve bütçe |
| `a4121aca2` | 37 | 12 | 18 | Beş ortak kapı ve bütçe |
| `009460e99` | 21 | 13 | 19 | Beş ortak kapı ve bütçe |
| `2bb7477d9` | 67 | 8 | 14 | Beş ortak kapı ve bütçe |
| `3f695d99a` | 20 | 8 | 14 | Beş ortak kapı ve bütçe |
| `373485fd4` | 4 | 8 | 9 | `calistir_kapi_kapsam` |

İlk altı satırda `tests/drivers/mk/110-mk-takim.mk` üzerinden gelen beş
ortak kapı `calistir_arm_surucu_ssh`, `calistir_donusum`,
`calistir_surucu_konak`, `calistir_x86_surucu_kabuk` ve
`calistir_x86_surucu_ssh`. Bütçe kapısı `calistir_kapi_butcesi` ilk satırda
başka bir yol üzerinden zaten seçiliyordu. Son satırdaki fark
`tests/drivers/mk/127-gunluk.mk` üzerinden geliyor.

`build/kapi178/birlesim.tsv` tüm 30 kararı, `birlesim_yol.tsv` yol bazındaki
karşılıklarını saklar. Yalnız ilk ebeveyn zincirinden son 30 birleştirmeyi
alan ikinci ölçümde 955 değişiklik kaydı var. Aynı yedi sonuç ve 36 ek hedef
`anahat_birlesim.tsv` ve `anahat_birlesim_yol.tsv` içinde görülebilir.

## Konak kapısında ek bulgu

Seçilen `calistir_surucu_konak` içinde `calistir_hedef131` iki mimaride de
`test/kullanici/hesap.kem` ile `tests/qemu/uygulama/hesap.kem` girdilerini
aynı geçici dosyaya bağlıyordu. Tabanda da bulunan iki farklı kaynak için
çift birim denetimi derleme öncesinde durdu. `tools/kapi/hedef131.py`
sınama konuğunun dizinini geçici dosya adına katıyor. ABI kontrollerinde
program adı aynı kalıyor. Çift dosya denetimi korunarak 243 birim ve
98.535 işlev, simge ve imza denetlendi. `hedef131-kanit` geçti.
Mevcut takım dışı C131-002 kaydı değişmedi. Yeni derleyici kusuru gözlenmedi.

## C178-001 · Dalga 171 beklenti tablosu

Konak şemsiyesi ikinci koşumda `calistir_kural171` içinde durdu. Bağımsız
tekrar aynı sonucu verdi.

```sh
make -j2 -f Makefile -f tests/drivers/mk/171-kural.mk calistir_kural171
```

A bölümü 39 örnek ve 39 ters beklentiyle geçti. B bölümü 4, 5, 6, 7,
7-alan, 9, 11, 12 ve 13 için “bekleyen artık geçerli, satırı taşı” dedi.
Bu, kapı haritasından bağımsız bir geçiş uyarısı. `tests/kural171`, tarifi,
sürüm notları ve derleyici kaynakları görev tabanıyla aynı. Beklentileri
taşımak Dalga 178 kapsamı dışında. Derleyici kusuru olarak sınıflandırılmadı.
`tests/kural` korpusunun kendi kapısı yeşil.
