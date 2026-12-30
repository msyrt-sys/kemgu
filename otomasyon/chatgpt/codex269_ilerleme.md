# Dalga 269 · Yerel koşum

Taban h0/k121 (0cb08bb52), görev e91b625fa. ARM64, 31 Aralık 2026, başlangıç 00.04 TSİ.
Paralel koşum eki gereği bölüm kapıları doğrudan çalıştırıldı. Seçici selfhost/* için test_tumu seçiyor. Tam, geniş ve dayanıklılık takımları entegrasyona bırakıldı.

1. 00.07 · Taban ikilisiyle 264 ret, 264 konum ve kaynak satırı, 40 onarım doğrulandı. İlk puan dağılımı 43 × 4, 26 × 5, 195 × 6. Dört puanlı üç T001 üçüncü bölüme ayrıldı. İlk onarım denemesinde dizi_uzunluk kapsam dışı kaldı, dizi_boyut ile sınandı. NUL satırında gösterilen metin NUL öncesinde bitiyor.

2. 00.09 · Eski kurucudan -O0 adayla 40/40 ipucu ve 40/40 onarım, 264/264 konum. İlk geçiş 39/40 idi, adas-ret iç adını düzelttim. Aynı test tabanda 0/40. Tani136 37 ek program ve 256 kılavuzu 10/10 geçti. Bozmalar kapanış kapısında birlikte sınanıyor.

3. 00.11 · Üç eksik T001 ile çift noktalı desen düzeldi. 239'da 15 ikinci konum. Altı ek çiftte tip ve bildirim 0/6 → 6/6, üç kipte kod/konum ve onarımların IR üretimi doğrulandı. 256'nın 11 çifti geçti.

4. 00.12 · Yedi ad onarımı 0/7 → 7/7, beş belirsiz veya kısa ad önerisiz. Tani136 geçti. Kurulumda aynı yanlıştan doğan T017 ve T012 dökümde korunuyor.

5. 00.13 · İki hata zincirinde tam başlık sayısı 4 → 2 ve 2 → 1. Döküm 4 ve 2 satır. İlgisiz T002 ve başka bir eksik alanın T012'si korundu. 264 ret aynı puanda.

6. 00.14 · 60 saniye sınırındaki kapı tabanda B32 ile kırmızı (rc 1). Geçici derleyicideki ilk T041 bozması çağrı aritesini bozdu, sayılmadı. İki argümanla yeniden kuruldu. 26 ayrı kaynak noktası bozuldu ve ilgili tanıklarda yakalandı.

Ek tur 2 · 00.15 · En çok eksik ayrıntı L001 (9), E004 (5), T003 (3). Altı tüketilmemiş bağlama, beş daraltma ve üç ikili işlem ayrıntı kazandı. 239 → 253 tam puan. Tani136 ve İlkGün159'un 80 çifti geçti.

Ek tur 3 · 00.16 · L001'de üç ek ayrıntı, E004'te vektör ve sabitsüre sarmalının üç örneği, T003'te üç somut düzenleme. 256 tam puan. Köprü ön denemesinde T123_4_sifir yerel adı için gereksiz öneriyi yakaladı. Yerelde sadeleştirmeden sonra sıfır fark yeniden dışarıda. TANI123 57 örnek ve 591 dosya geçti.

Ek tur 3 devamı · 00.19 · T013 ve M004 ile 259/264 tam puan. 39 bozma. Kalan beş örneğin listesi [bulgularda](../../docs/drivers/codex269_bulgular.md). Yedi C269 tanığı ve onarımı da ayrı küçük dosyalarda denendi.

## Kapanış ölçümleri

VARSAYIM · En düşük 43 eşit puanın 40'ını seçerken üç tip uyuşmazlığını kendi bölümünde ele aldım. İlk tanıyı ve yardımını puanladım. Gerçek okur deneyi yapılmadı. Bölümlerdeki adaylar eski kurucu ve clang -O0 ile kuruldu. Kapanış ölçümleri olağan derleme ile tekrarlandı.

- 00.17–00.22 · Eski kurucu ile iki kuşak ve 754 dosya eşit. 376.548 IR satırı aynı. 624 dosya hatalı girdi. Aday ve normal derlemenin codegen.ll çıktıları da aynı.
- 00.22–00.25 · `tests/kusur256/eslik.py` ile 5.789 dosya, 3.503 kabul, 2.286 ret, 3.496 aynı IR, iki üreticide de aynı yedi üretim reddi. İnsan çıktısı farklı 461 dosyada ayrıca döküm, standart hata ve çıkış eşit. `tests/kusur235/karsilastir.py` konak, arm64 ve x86_64-none için geçti.
- 00.26–00.28 · Harita satırlarını kaynaklar commit edildikten sonra denetledim. İlk build/kemgu denemesinde günlük alt dizini yoktu. İlk tani136 komutunda hedef kök tarifte bulunmadı. Günlük dizini ve sürücü tarifleriyle ikisi de geçti. Köprüde kart ve 323 test geçti.
- 00.28–00.31 · Altın sonuç ön denetimi tabanda bayat kabuk kaynağı buldu. Eski karma d4c52ff7f sürümüne ait. `tools/altin/sonuc.py --derleyici build/codegen --yenile` farkını inceleyip aynı araca --onay verdim. 4.092 kayıtta yalnız kem_os_x86_kabuk.kem karması değişti, ret 1 aynı. Kaynağa dokunulmadı. Eşzamanlı x86 QEMU çağrılarını build altındaki yerel flock kilidiyle sıraya aldım.
- 00.30–00.31 · `tools/altin/cikti.py --derleyici build/codegen --isci 2 --yenile` ile 4.634 satırda 315 çıktı değişikliği. Önceki 315 karmayı taban ikilisiyle doğruladım. Hepsi insan kipinde, çıkış 1 kaldı. `tools/sabotaj/denetle.py --yaz` dört aday satırı ekledi. Envanterde 1.199 kayıt, 470 otomatik çözülemeyen, sıfır hata var. Geniş takımın yaşı bilinmiyor. `make -j2 uretilenler_yenile` ilk denetimde bayat bulunan tek haritayı güncelledi.
- 00.31–00.33 · h0/k121 kaynağından geçici dizinde yeniden kurulan derleyiciyle önce tablosu, normal derleyiciyle sonra tablosu bayt bayt doğrulandı. `python3 -IB tests/tani269/eslik.py build/d269/eski build/codegen` ile 264 döküm ve LLVM reddi, 64 onarımın kabulü ve IR'ı eşit. İlk denemede oge-ret için stderr boş varsayılmıştı. 239'un tanıdığı ek T022 satırını iki ikilide de birebir karşılaştırdım. Dört ayrı çıktı bozması B32'de yakalandı.
- 00.31–00.34 · Kapıdaki 39 değişikliği ayrıca tek tek geçici derleyicilerde denedim. Her denemede `kapi.BOZ` tek bir çift içerdi. `kapi.kur` başarılı oldu, `kapi.denetle` normal beklentilerle kırmızıya döndü. Sessiz geçen yok. Kısa kapıda süre için tek birleşik kurulum kalıyor.

## Son kapı sonuçları

Tüm komutlarda `/home/msyrt/sinirli.sh make -j2` kullanıldı. Kök tarifte bulunmayan hedefler için `-f Makefile -f tests/drivers/Makefile.drivers`, lint için `-f tests/drivers/Makefile.drivers` eklendi. Süreler yüklü makinede son koşumun tam saniye farklarıdır. Sıfır bir saniyeden kısa ölçümü gösterir.

| Hedef | Çıkış | Saniye |
|---|---:|---:|
| `calistir_tani269` | 0 | 8 |
| `calistir_kusur256` | 0 | 3 |
| `calistir_kusur235` | 0 | 4 |
| `calistir_tani136` | 0 | 0 |
| `calistir_ilkgun159` | 0 | 2 |
| `calistir_uygunluk239` | 0 | 31 |
| `calistir_codegen_bootstrap` | 0 | 292 |
| `calistir_altin_cikti` | 0 | 4 |
| `calistir_altin_sonuc` | 0 | 86 |
| `calistir_sabotaj158` | 0 | 3 |
| `calistir_kapi_kayit` | 0 | 6 |
| `calistir_kapi178` | 0 | 3 |
| `calistir_kapi_kapsam` | 0 | 1 |
| `calistir_uretilenler` | 0 | 6 |
| `calistir_belge_baglari` | 0 | 1 |
| `calistir_tarif_tasinabilir` | 0 | 0 |
| `lint` | 0 | 8 |
| `calistir_chatgpt_kopru` | 0 | 72 |

00.35 TSİ · Yaklaşık 31 dakika. 18/18 kapı geçti. Eksik veya atlanan kapı yok. Tam, geniş ve dayanıklılık takımları paralel koşum eki uyarınca çalıştırılmadı. Kapsam denetimi görev commit'inden itibaren 21 dosyada geçti. Görev dosyası değişmedi. Üretilen dört dosya tek ayrı kapanış commit'inde.
