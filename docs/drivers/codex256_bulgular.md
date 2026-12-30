# Dalga 256 · Derleyici tanıları
Kılavuzda düzeltme için gereken ipuçları 7/10'dan 10/10'a çıktı.
Yirmi bozuk programın tanı sayısı 25'ten 22'ye indi, tüm onarımlar derlendi.
Son eşlik taramasında 5763 dosyanın hiçbirinde kabul veya ret değişmedi.
On bir bozma yakalandı. T040 tekrarı ve G415 için ayrı değişiklik gerekiyor.

## 1 · İncelenen öneriler

[Karar tablosu](codex256_yamalar/README.md) altı dizindeki tanıkları ve bu tabandaki durumlarını birleştiriyor. [Küçük programlar ve yama önerileri](codex256_yamalar/tanilar.md) C256-001 ile C256-009 arasındaki kararları yeniden üretmek için yeterli. C255-001 hâlâ yerel okumayı da değiştiriyor. Editörün yeniden adlandırma işlemi tanı düzeltmesi iznine girmiyor.

## 2 · Önce ve sonra

| Bulgu | Önce | Sonra |
|---|---|---|
| C256-001 | T020 hangi kurucunun yanlış olduğunu söylemiyordu | Dönüş düğümünün türü ve yerleşik çağrı bilindiğinde doğru kurucu için yardım satırı ekleniyor. |
| C256-002 | T009 hangi alanı aradığını söylemiyordu | Doğrudan erişim, yöntem çağrısı ve desen, yazılan üye adını yapı adıyla veriyor. |
| C256-003 | L002 ikinci imhayı sona taşımayı öneriyordu | Gereksiz imhayı kaldırmayı, kullan sonucunu saklamayı öneriyor. Göreve aktarımda eski özel ileti korunuyor. |
| C256-004 | Yanlış dalın kapanışı işlev sonu sayılıyordu | İlk P130 veya P131 korunuyor. Açık ayracı sayan kurtarma, aynı işlevde sonraki P010'u ve dışarıdaki P001'i gerçek yerinde bildiriyor. |

T009 ve T020 ile ikinci okumadaki L002 için kılavuzdaki kısa başlığı, konumu ve kaynak işaretçisini bir yardım satırı izliyor. C256-009 ile konumun başlıktan hemen sonra gelmesi sağlandı. Dil sunucusu başlığı ve yardımı tek ileti olarak alıyor. İkinci imha başlığı doğrudan değişti. İkinci okumadaki genel başlığın son cümlesi hâlâ taşımadan söz ediyor. Başlığın da değişmesi kılavuzun aynı değişiklikte yenilenmesini gerektiriyor. Bu dalganın belge izni kılavuzu kapsamıyor.

C256-007 için üç deyim iletisi ayrı bir işlevde doğrudan belirteçlerden seçiliyor. İlkGün159'un 52 farklı önerisi ve 235'in üç ek iletisi kendi örnekleriyle tarandı. Ek metinlerden biri tanıksız kalırsa 235 kapısı da düşüyor.

## 3 · İlk okurun yapabileceği düzeltme

Gerçek okur deneyi yapılmadı. Ölçüt, ilk tanıda bağımsız seçilen temel bilgilerin bulunması ve bu bilgiyle hazırlanan onarımın denetimden geçip LLVM üretmesidir. [Deney](../../tests/kusur256/kilavuz.py) metni doğrudan [kılavuzdan](../../belgeler/kilavuz/README.md) çıkarıyor. Çok dosyalı örnek kendi kardeş modülüyle sınanıyor.

| Ders | Karar için gerekli bilgi | Uygulanan onarım | Önce → sonra |
|---|---|---|---|
| 01 | tam32 ve metin | Sayıdaki tırnakları çıkar | Var → var |
| 02 | tepsi ve bir argüman | Çağrıya sayı ver | Var → var |
| 03 | Kalem.sayi | Yapının adet alanını oku | Yok → var |
| 04 | tamam ve değer ayrımı | Seçimlik kurucusunu kullan | Yok → var |
| 05 | kullan sonucunu saklama | Bir kere aç, sayıyı iki kere yaz | Yok → var |
| 06 | T ve fiyat alanı | Alanı bildiren somut yapı al | Var → var |
| 07 | Gizli ad ve genel bildirimi | Kardeş modüldeki işlevi genel yap | Var → var |
| 08 | Alan uç ve kanal ayrımı | Göndermede kanalı kullan | Var → var |
| 09 | DosyaTutamacı ve metin | Yoldan dosyayı açıp tutamacı kapat | Var → var |
| 10 | Mantıksal koşul | Sayacı sıfırla karşılaştır | Var → var |

## 4 · Yarım programlar

[20 çift](../../tests/kusur256/yarim.py) üç kipte sınanıyor. 18 tanesinde bir tanı var. Kapanmayan parantez ve yarım metin örneklerinde blok da açık bırakıldığı için ikinci tanı P071. Çağrılı yanlış dalda 3 → 1, iç döngü içeren atamalı dalda 2 → 1. Bir girdi için beş saniye sınırı var. Çökme, sessiz kabul veya zaman aşımı görülmedi.

## 5 · Eşlik

[Karşılaştırma](../../tests/kusur256/eslik.py) iki ikiliye aynı dosya yolunu veriyor. İlk argüman görev commit'inden saklanan ikili, ikinci argüman eski kurucunun son kaynaktan ürettiği IR ile bağlanan aday. İzlenen bütün .kem dosyalarını git ile listeliyor. Derleyicinin kendi kaynağı için de iki tarafa aynı güncel metin verildi.

| Ölçüm | Taban | Son aday |
|---|---:|---:|
| Denetimde kabul | 3477 | 3477 |
| Denetimde ret | 2286 | 2286 |
| LLVM üretti, çıktı bayt bayt aynı | 3470 | 3470 |
| Denetimden geçti, üretim reddetti | 7 | 7 |

Depodaki tohumun kurucusuyla yapılan normal yapım ve geçici aday aynı LLVM girdisini kullandı. İki ardışık kuşak 373330 satır birebir aynı IR üretti. 754 dosyanın tamamında tanı dökümleri aynıydı. Bu dosyalardan 624'ü hatalıydı.

İlkGün159 düzeltmesinden ve yardımın konumunu değiştirdikten sonra taramanın tamamı tekrarlandı. Eşlik sayıları ve değişen dosyalar önceki ölçümle aynı kaldı. Kabul veya ret yönü değişen dosya yok. 43 dosyada insan çıktısında toplam 59 ileti satırı değişti veya eklendi. Bu dosyalar üzerinde döküm, konum, kaynak satırı ve işaretçiyi de karşılaştırdım. Hepsi aynı kaldı. Yeni kurtarma biçimleri izlenen kaynaklarda yok, bunları kısa kapının gömülü örnekleri ölçüyor.

İki ikilinin de aynı nedenle üretimi durdurduğu yedi tanık aşağıda. Tip çıkarımı ve yerleşim kararı değiştirilmedi.

- Tamamlanamayan sonuç tipi için test/cg_korpus altında cg_red_kurucu_alici, cg_red_yarim_sonuc, cg_red_yarim_sonuc_iki ve test/inceleme altında 7/t05_deger_sonuc, 8/t27_yarim_sonuc_arg_hata.
- Genel yöntemin alıcı tipi için test/inceleme altında 5/t27_d1260_full_ok ve 8/t13_yarim_sonuc_dizi.

[Üç hedef karşılaştırması](../../tests/kusur235/karsilastir.py) konak, arm64 ve x86_64-none için ayrı çalıştı. Her hedefte cg_korpus üzerinde 567 aynı IR ve 12 aynı ret, ornekler üzerinde 160 aynı IR ve 40 aynı ret görüldü. Ayrıca cg_korpus üzerinde tip denetimi atlanarak yapılan karşılaştırmada 569 aynı IR ve 10 aynı ret var. Bu ek deney normal denetimden bağımsızdır.

## 6 · Kısa kapı ve ek turlar

`make -f Makefile -f tests/drivers/mk/256-kusur.mk calistir_kusur256` ile 60 saniyelik kapı çalışır. Son ölçüm üç saniye sürdü. Kendi geçici dizininde [bozulan derleyici](../../tests/kusur256/boz.py) gerçekten bağlanır. Her bozma benzersiz bir noktada uygulanır. İleti kaybı veya artçı P001 beklenir. Kurulum hatası ve çökme bozma başarısı sayılmaz. Bütün depo eşliği kısa kapıya bağlı değildir.

| Aile | İlk tanık | İkinci tur | Üçüncü tur |
|---|---|---|---|
| T020 | tamam → değer | değer → tamam | hata → hiç |
| T009 | Alan okuma | Yöntem arama | Yapı deseni |
| Yanlış dal | Atama | Bildirim | İç döngü |

İkinci ve üçüncü turdaki yeni sütunlar, bir önceki ikilide 0/3 ve düzeltilmiş ikilide 3/3 geçti. İki L002 tanığıyla toplam 11 çift ve 11 kırmızı bozma var. Ayrıca özel alan, doğru kurucuda yanlış yük, görev aktarımı, yapı adı olarak else ve dalı izleyen bağımsız hata sınanıyor.

## Altın çıktıda satır gerekçeleri

Yalnız insan kipindeki 37 satır değişti. Her satır için eski ve yeni ikilinin ARM64 çıktısını ayrı çalıştırıp tablodaki özetle eşleştirdim. Kaynak özeti, çıkış kodu, konum ve işaretçi aynı. T009 yanındaki ad yardım satırında ilk kez görünüyor. L002 için ikinci işlem hangi önerinin verildiğini belirliyor. Aynı dosyadaki yinelenen gerekçeler bir kez yazıldı.

| Kaynak | Değişen ileti |
|---|---|
| `test/check_korpus/tc110_01_esles_alan_skrutini.kem` | T009 Resim.yok |
| `test/check_korpus/tc111_01_deref_alan_zinciri.kem` | T009 Ic.yok |
| `test/check_korpus/tc121_01_alan_tasima.kem` | L002 gereksiz imhayı kaldır |
| `test/check_korpus/tc125_01_kesin_tip_disi.kem` | L002 gereksiz imhayı kaldır |
| `test/check_korpus/tc131_01_lineer_akis_red.kem` | L002 gereksiz imhayı kaldır |
| `test/check_korpus/tc134_02_kendin_alan_metot.kem` | T009 S.yok, T009 D.yok |
| `test/check_korpus/tc142_01_ic_ice_desen_red.kem` | T009 N.b |
| `test/check_korpus/tc143_05_metot_ornegi.kem` | T009 K.alt, T009 L.ust |
| `test/check_korpus/tc156_01_metot_ornek_cakismasi.kem` | T009 C.m |
| `test/check_korpus/tc156_02_varsayilan_ornek.kem` | T009 K.iki |
| `test/check_korpus/tc158_01_modul_sabit_red.kem` | T009 K.yok, T009 K.q |
| `test/check_korpus/tc158_03_modul_genel_red.kem` | L002 gereksiz imhayı kaldır, T009 N.yok, T009 N.z |
| `test/check_korpus/tc170_03_generic_alici.kem` | T009 Y.yok, T009 Y.yok_alan |
| `test/check_korpus/tc224_11_joker_sonrasi_red.kem` | L002 gereksiz imhayı kaldır |
| `test/check_korpus/tc5b_02_l002.kem` | L002 açma sonucunu sakla |
| `test/check_korpus/tc5e_02_dolayli_cagri_sonrasi_imha.kem` | L002 gereksiz imhayı kaldır |
| `test/check_korpus/tc63_01_metot_denetim.kem` | T009 Kare.yok |
| `test/check_korpus/tc65_01_alan_t009.kem` | T009 K.yok, T009 K.yok2, T009 Ic.yok3 |
| `test/check_korpus/tc71_01_golge_alan.kem` | T009 Ilk.yok |
| `test/check_korpus/tc92_01_annotasyonsuz_cagri_alan.kem` | T009 K.yok |
| `test/check_korpus/tc98_01_g45_satirici_modul_alan.kem` | T009 Kutu.yok |
| `test/gomulu_korpus/drf_597d0626b5.kem` | L002 gereksiz imhayı kaldır |
| `test/gomulu_korpus/linear_2e68e2a9ff.kem` | L002 gereksiz imhayı kaldır |
| `test/gomulu_korpus/linear_38dac9b759.kem` | L002 açma sonucunu sakla |
| `test/gomulu_korpus/linear_4b6d9c4b68.kem` | L002 açma sonucunu sakla |
| `test/gomulu_korpus/linear_5688ec3edc.kem` | L002 açma sonucunu sakla |
| `test/gomulu_korpus/linear_6ecb8c3062.kem` | L002 açma sonucunu sakla |
| `test/gomulu_korpus/linear_73feb65656.kem` | L002 açma sonucunu sakla |
| `test/gomulu_korpus/linear_b8b2d70d50.kem` | L002 gereksiz imhayı kaldır |
| `test/gomulu_korpus/linear_ba8de063e8.kem` | L002 gereksiz imhayı kaldır |
| `test/gomulu_korpus/linear_bce83a2bce.kem` | T009 Sahip.y |
| `test/gomulu_korpus/linear_ced959d74e.kem` | L002 gereksiz imhayı kaldır |
| `test/moduller/ana_desen_yol_red.kem` | T009 Nokta.z |
| `test/moduller/ana_gecisli_yapi.kem` | T009 G49Olay.yok |
| `test/moduller/ana_ithal_kural_hata.kem` | T009 Kutu.art |
| `test/moduller/ana_ithal_yalin_hata.kem` | T009 Kutu.eksilt |
| `test/moduller/ana_opak_nitelikli.kem` | T009 Sayac.yok, T009 Sayac.yok2 |

Ayrıca `test/moduller/d3_asli_surucu_api.kem` için bağımlılık satırı yenilendi. C256-008'deki eski özet deneyi, f9872d63d sonrasında fat32_yaz üzerinden eklenen fat32_ara bağımlılığını tek başına doğruladı. Taban ve adayda aynı 16 modül var. Böylece 4632 altın satırın 38'i değişti.

[İlerleme kaydı](../../otomasyon/chatgpt/codex256_ilerleme.md) koşulan hedefleri ve sürelerini içeriyor.
