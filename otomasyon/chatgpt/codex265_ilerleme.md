# Dalga 265 · Yerel koşum

Taban 7bfbc5f1c (görev), ürün 520de9d51. ARM64, Clang 18.
Saatler 30 Aralık 2026, İstanbul. Komutları depo kökünden, üretilen
ikili çalıştıranları /home/msyrt/sinirli.sh altında koştum.
Seçiciyi her aşamada önce çalıştırmadan sorguladım. Eşlenmeyen
dosyalarda ve selfhost değiştiğinde test_tumu seçildiği için
paralel koşum eki gereği bu seçimi yürütmedim.

- 22.31–22.34 · Bölüm 1. lig217/olc.py --tur 41 ile 34 × 3 × 4 sonuç
  ve sayaçlı ikizler eşit. profil.py ile ARM64 komutları karşılıklı.
  Büyük boyda C karşısında 9 önde, 3 yakın, 22 geride.
- 22.34 · Bölüm 2. Taban calistir_lig217 12,00 sn, 34 olumsuz
  çıktı bozması ve tavan denetimleri geçti. Aday tablosu 71 tekrarlı.
  H ve F tek boş yardımcıya inlinehint ve alwaysinline, T yalnız
  kanıtlı iç sayaç artışına nsw, M lig217/deney.py kırpma deneyi.
  H çağrıyı kaldırmadı. F'nin büyük öncelik kuyruğu süresinde
  kazancı yok. Sabitleri taşıyan çağrı yerini ayrı sınayacağım.
- 22.35–22.41 · Bölüm 3. Eski tohumla ilk derleme ve 81 tekrar.
  Koşullu yazan LCS küçük/orta boyda 1328 → 1472 ve 21360 → 23121 ns
  verdi. Üst döngü gövdesinde dizi ataması arayarak eledim. Kırpma
  içseli için bildirim listesi daha önce yazılmıştı. Aynı makine
  kodunu veren karşılaştırma ve seçimi kullandım. Son kaynakla
  tohum IR'ından -O0 kurulan derleyici, lig265 kısa kapı 0,85 sn.
  102 satırın tamamında T/K/C eşit. Yalnız üç işte komut değişti.
- 22.42 · Bölüm 4. Altı olumsuz ikiz, sarma, takma ad, kapanış,
  değişen sınır, çift atama, iki tip niteleyicisi. İki kolda
  100000'er eşlik ve 34'er panik ile önceki yazmalar geçti.
  boz.py ilk kırpma denemesinde çağrıdan sonra yanlış eklediği
  için IR zaten yazılmıştı. Kısa devreyi öne aldım. Üç tohum
  bozması yalnız kendi izini düşürdü. Çıktı bozması 42 → 3.
  İki çıplak hedef ve niteleyicilerde taban IR'ı birebir.
- 22.42 · Bölüm 5. 15 eski programın ARM64 ve x86_64 Linux -O3
  nesneleri 30/30 bayt bayt eşit. ARM64 için ayrıca 45/45 çıktı
  doğrulandı. x86_64 için yerli hız veya yürütme ölçümü yok.
- 22.42 · Bölüm 6. lig265 kısa kapı 0,90 sn. Dalga 217 gibi
  sürücü konak şemsiyesi ve derleyici sınıfı üzerinden bağlandı.
- 22.43–22.46 · Ek havuz. Üç işten oluşan ilk ve son kümelerin
  birleşiminde iki tur, ardından 12 işte dönüşümlü tekrar.
  Bütün geri kenarları dörtlü açan ilk denemede sayaçlı ARM64
  kopyasında tbnz menzili aşıldı. Yalnız içteki 116 kenarı
  işaretleyerek ikinci turu yeniden koştum. Eski 15 işin tümünde
  de iki açma isteğini ölçtüm. LLVM kimi döngüyü açamadığını
  bildirdi. Floyd'da iki istek de komutları dört kattan fazla
  artırdı. Üründe ek değişiklik yok. C265-001 taban ve son IR aynı.
- 22.45–22.46 · -O2 ve LTO ile kurulan ürünün 34 işte IR'ı
  ölçülen kopyayla aynı. İki kuşakta 374334 satır aynı, 754
  tanı eşit. 748 kaynakta 4101 eşdeğer varyant, 20609 yer, 0 hata.
- 22.48–22.49 · Taban ikilisi lig265 kapısını üç eksik izle kırdı.
  Kayıtlı 204 ölçüm ve profili, 24 ek satırı doğruladım. Sıfır süre
  bozması kırmızı. 15 eski iş, 34 işin birleşik kaynağı, yeni korpus,
  cg_kuresel, cg_kapanis201_dongu, cg_metin_bayt_sayac ve cg_metin_birikim
  için 21/21 --checkdump ve 63/63 çapraz IR (arm64, x86_64-none, x86_64)
  tabanla aynı. Konak farkları yalnız birleşik kaynak ve yeni korpusta.
  Altın araç önizlemesinde C265-002 doğrulandı.

## Kapanış · 22.45–22.55

23 kapıdan 22'si geçti. Her satır son çağrıyı ve make için tam saniye
cinsinden duvar süresini gösterir. Kapı atlanmadı. Kök hedeflerde
`make -j2 HEDEF`, ligler, altın, sabotaj158, kapi178, belge_baglari
ve lint için `make -j2 -f Makefile -f tests/drivers/Makefile.drivers HEDEF`
kullandım. QEMU çağrılarını tek kilitle sıraya aldım. Tam, geniş ve
dayanıklılık takımları koşulmadı. Son seçici sorgusu da
`python3 -B tools/kapi/kapi_secici.py --taban 7bfbc5f1c` ile
`test_tumu` verdi. Bu yüzden `make test_secili` yürütülmedi.

| Kapı | Durum | sn |
|---|---|---:|
| `calistir_lig265` | Geçti | 1 |
| `calistir_codegen_bootstrap` | Geçti | 9 |
| `calistir_esdeger` | Geçti | 69 |
| `calistir_lig198` | Geçti | 31 |
| `calistir_lig202` | Geçti | 23 |
| `calistir_lig211` | Geçti | 13 |
| `calistir_lig217` | Geçti | 14 |
| `calistir_lig680` | Geçti | 36 |
| `calistir_asan_matris` | Geçti | 10 |
| `calistir_dizi_sinir_test` | Geçti | 28 |
| `calistir_perf_bellek` | Geçti | 1 |
| `calistir_tahliye_dongu` | Geçti | 10 |
| `calistir_sabotaj158` | Geçti | 3 |
| `calistir_kapi_kayit` | Geçti | 3 |
| `calistir_kapi178` | Geçti | 4 |
| `calistir_kapi_kapsam` | Geçti | 1 |
| `calistir_tarif_tasinabilir` | Geçti | 0 |
| `calistir_chatgpt_kopru` | Geçti | 69 |
| `calistir_uretilenler` | Geçti | 6 |
| `calistir_altin_cikti` | Geçti | 2 |
| `calistir_altin_sonuc` | Kırmızı · C265-002 | 1 |
| `calistir_belge_baglari` | Geçti | 2 |
| `lint` | Geçti | 10 |

Kısa kapının kendi süresi 0,96 sn. Köprüde kart ve 323 test, ASan
matrisinde 17/17 geçti. Ek olarak lig211/eslik.py içindeki aracla ile
yeni korpusun ana işlev dışındaki IR işlevlerini ASan ile araçladım.
C kâhini ve çalışma zamanı ASan/UBSan ile derlendi. Olağan ve gerçek
zaman niteleyicili kopyalarda ayrı ayrı 100000 girdi ve 34 panik geçti.

İlk sabotaj ve üretilenler denetimleri sırasıyla eski envanteri ve eski
kapı haritasını reddetti. `python3 -B tools/sabotaj/denetle.py --yaz`
ve `make -j2 uretilenler_yenile` sonrasında ikisi de geçti. Sabotajda
1174 kaydın 445'i statik olarak çözülemedi, 0 hata. Bunların ikisi
yeni dinamik değiştirmeler. Üç bozmayı ve altı ikizi ayrıca koştum.
Geniş takım ölçüm kaydı bulunmadığı uyarısı var. Harita satırı ve
eşlediği dosyalar commit edildikten sonra kayıt kapısı 1357 canlı
satırı, 1070 kapıyı ve 94 gerekçeli istisnayı doğruladı.

### Altın tablolar ve C265-002

`tools/altin/cikti.py --derleyici build/codegen --yenile --isci 2`
sonrasında çıktı kapısı 4634 satırda 0 fark verdi.
[Bulgu ve en küçük örnek](../../docs/drivers/codex265_yamalar/README.md)
altın sonuç aracının dört dosyadaki yedi belge örneğini nasıl seçtiğini açıklıyor.
Resmî kapı dosya kümesi denetiminde durdu. Standart yenileme de
giriş simgesi bulunmadığı için bağlanamadı. Kitaplık ve araç değişmedi.

Yalnız yerel yenileme ve tanı koşumunda `tools/altin/sonuc.py` modülünün
`kaynaklar()` listesinden `stdlib/temel/` altındaki denetli, karsilastir,
matematik ve sayisal dosyalarını ayırdım. Dördü de taban tabloda yok.
Her birinde giriş adının yalnız yorumda olduğunu, iki IR'ın aynı olduğunu
ve giriş simgesinin bulunmadığını doğruladım. Bu listeyle aracın
`calistir` işlevine önce önizleme, sonra yenileme onayı verdim.
Yeni korpusa üç satır geldi. Araç ayrıca kem_os_x86_kabuk.kem için
bayat kaynak karmasını yeniledi. Her iki derleyicide de sonuç `ret 1`.
Kabuk kaynağı değişmedi. Üretilen dört dosya tek son commit'e ayrıldı.

Aynı daraltılmış listeyle yenileme kapalıyken 4092 kayıt 42,32 sn
içinde eşleşti. `tests/altin/sonuc_test.py` içindeki 5 üyelik veya
kaynak bozması ve 7 sonuç bozması yakalandı. Bu ayrı tanı koşumu
resmî kapının sonucunu değiştirmiyor.

[Ölçümler ve kalan işler](../../docs/drivers/codex265_bulgular.md)
ile iki kusurun önerileri kaydedildi. Görev tabanına göre 33 yol
kapsam içinde. Görev dosyası değişmedi.
