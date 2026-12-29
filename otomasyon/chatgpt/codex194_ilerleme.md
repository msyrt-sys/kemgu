# Dalga 194 çalışması

29 Aralık 2026, TSİ. Dal `codex/dalga194`, taban `h0/vektor` (`5155b7c4d`),
görev `8f1ff9642`. Başlangıç 23.39. Paralel koşum eki geçerli.
`python3 -B tools/kapi/kapi_secici.py --dosya selfhost/codegen.kem`
tek hedef olarak `test_tumu` seçti. Bu nedenle bölümlerde kapıları doğrudan
çalıştırdım. Tam takım, geniş takım ve dayanıklılık takımı çalıştırılmadı.

## 1. Yerleşikler

23.46. Tabanın reddettiği üç dönüşüm (E002) ve yedi çağrı (T002) artık
iki kipte de geçiyor. Mevcut iki indirgeme de geçti. Eski kurucu ile
üretilen IR'ı önce -O0 bağladım. Taban ile kullanıcı işlevleri, yerel
kapanışlar (yedişer ad), Dalga 191 örneği ve özdeş vektör dönüşümünü
karşılaştırdım. 16 programda kabul, tanı ve LLVM çıktısı birebir aynı.
Yeni korpus örneğinin çıkışı hem tip kapılı hem `--tip-atla` ile 42.

## 2. Skaler karşılaştırma

23.47. `matris.py` doğrudan yeni yerleşikleri üretiyor. C kâhini değişmedi.
ARM64 -O0 ve -O2 geçti. Kip başına 559 × 100.000 rastgele vektör ve
uç değerler. x86_64 için iki kipte nesne üretildi. qemu-user yok,
SSSE3 için `-cpu max` ile ağsız, disksiz sistem konuğunda -O0 geçti
(169,13 sn, çıkış 85). -O2 koşuyor.

Birer IR kullanımını değiştirerek derlediğim altı kopyayı aynı C kâhini
çıkış 1 ile reddetti. Yanlış tablo dizini (tablo, tur -256), maskeyi
sıfırlama (bit2, -4), yanlış sabit şerit (sira_0_2, -16), sıfırla genişletme
(cevir_0_2_2, -12), daraltmada sıfır girdi (cevir_2_2_0, -16), işaretsiz
doyurma (cevir_8_2_0, -16). Bozuk ürünler yalnız build altında üretildi.

## 3. Makine kodu

23.47. İki hedefte 13'er işlev gövdesi denetlendi. Dal veya çağrı yok.
ARM64 / x86_64 komut sayıları genişletmede 2 / 7, tabloda 1 / 2,
karşılaştırma ve maskede 8 / 2. Hazır mantıksal vektörün paketlenmesi
14 / 10 komut. İki hedefte de tablo gövdesine geri dal ve ayrıca
üç gereksiz komut eklendi. Dört bozmayı da beklenen neden yakaladı.

## 4. Tanılar ve gölgeleme

23.48. 42 olumlu/bozuk çift iki kipte geçti. Her ret için kaynakta
tek yer değişti. Çıkış 1, tek beklenen tanı ve boş IR birlikte denetlendi.
Aralık, sabitlik, boy, tür, gizlilik, skaler E004 ve yanlış arite kapsandı.
Yedi işlev ve yedi yerel kapanışın iki çalıştırmasında da sonuç 42.
Kısa kapı 191'in matrisini önkoşul olarak bir kez çalıştırıyor.

## 5. Tarama

23.49. İki kipte örnek ve dört tarama geçti. 65.536 boşluk maskesi,
beş desen ve 0…512 uzunluklar. C ve KEMGU süzmesi aynı 1 MiB dizin
tablosunu okuyor. Dizin yerine metin vektörünü verince kâhin çıkış 1
ile içerik farkını yakaladı (iş 3, kip 1, boy ve iki uzunluk da 16).
Bayt saymada tek geniş indirgemenin oranı %32,6'da kaldı. 64 baytlık
yükü yarılarla dört parçaya ayırınca %91,5 ölçüldü. Aynı turda UTF-8
%107,8, JSON %96,5, süzme %114,5. İşlemci 0, -O2, yedi turun ortancası.

## Ek denetimler

23.52. x86_64 sistem konuğu -O2'de 173,28 sn ve çıkış 85 ile geçti.
İki konuk da ağ ve disk aygıtı olmadan çalıştı. QEMU koşumunu kısa
kapıdan ayrı tuttum. Sonraki ARM64 maske iyileştirmesi x86 yolunu değiştirmedi.

Tanı metni denetimi iki tek cümleli yeni açıklamayı reddetti. Yeni
işlemlerdeki açıklamaları düzelttim. 235 kısa metin ve 130 sabit ek
denetimden geçti. Önceki 556 kod üretimi girdisinde tabanla karşılaştırma
yaptım. İki kipte de çıkış, stdout ve stderr farkı sıfır. 548 kontrol
ve 545 LLVM kabulü, diğerlerinde aynı ret.

Kaynak grafı alt make içindeki bağımsız makine örneğini görmedi. 13 işlevi
yeni kod üretimi korpus örneğine taşıdım. x86_64'te iyileştirici kullanılmayan
iç işlevleri sildiğinden ölçülen gövdeleri dışa açtım. İki hedefte de
sayılar korundu. Yeni korpus 42 verdi. Dil ve kitap örnekleri çalıştı.

## Kapanış

Harita denetiminde bağımsız makine örneği ilk denemede kapsam dışında
göründü. Örneğin kod üretimi korpusuna taşınmasıyla düzeldi.
`calistir_kabul155` ilk koşumda dil cümleleri değiştiği için kırmızıydı.
Dalga 150 ve 159'daki gibi, `test/dilkural129/cumle.tsv` dosyasını
üretilen cümle ve kanıt haritası olarak değerlendirdim. `dilkural129.yenile`
ile güncelleyip yalnız değişen vektör cümlesini ve 18 yeni cümleyi gözden
geçirdim. Eski örneklerin sıra numaraları korundu. İkinci koşum geçti.
Belge envanterinde iki eski yol zaten kayıtlı, yeni bir kök veya
`belgeler/` Markdown dosyası yok. Bu yüzden 194 TSV dosyasında yalnız
başlık var. Sabotaj envanteri yalnız `tools/sabotaj/denetle.py --yaz`
ile güncellendi. Yeni aday geçici makine çıktısına yapılan dal ve komut
bozmalarıdır. Araç bunları statik olarak çözemiyor, kapı ikisini de
iki hedefte yakalıyor. Yüzey haritasında kapı sayısı 418'den 419'a çıktı.

Kök Makefile ve `tests/drivers/Makefile.drivers` ile -j2, kapılar sırayla.
Altın sonuçtaki x86 konukları bu ağacın build dizininde kilitle sıraya
alındı. Süreler saniye, sıfır bir saniyenin altıdır.

| Kapı | Sonuç | Süre |
|---|---|---:|
| calistir_vektor194 | 191 önkoşulu dahil geçti | 29 |
| calistir_vektor191 | İki kipte 559 şekil, 8 panik, 11 tanı çifti, 4 tarama geçti | dahil |
| calistir_codegen_bootstrap | 335.776 IR satırı birebir, 754 dosyada tanılar eşit | 10 |
| calistir_altin_cikti | C194-002, 4.545 satırda 1 fark | 3 |
| calistir_altin_sonuc | C194-002, 4.018 satırda 1 fark | 37 |
| calistir_asan_matris | 17/17 | 12 |
| calistir_dil_tanimi | 40 kural, 153 doğrulama | 7 |
| calistir_dilkural129 | 397 cümle, 204 örnek, mevcut C129-002 kaydı sürüyor | 62 |
| calistir_kabul155 | geçti | 3 |
| calistir_sabotaj158 | 849 kayıt, 125 çözülemedi, 0 hata | 3 |
| calistir_kapi_kayit | 996 kayıt | 2 |
| calistir_kapi178 | geçti | 3 |
| calistir_kapi_kapsam | 631/631 | 2 |
| calistir_kapi_butcesi | 58 test, shellcheck kurulu olmadığından 1 atlama | 7 |
| calistir_uretilenler | 65 güncel | 5 |
| calistir_belge_baglari | 150 belge | 2 |
| calistir_belge154 | geçti | 6 |
| calistir_tarif_tasinabilir | 159 dosya | 0 |
| calistir_tani136 | 235 kısa ileti, 130 sabit ek | 1 |
| calistir_simd_llvm_test | 5/5 | 0 |
| calistir_chatgpt_kopru | dil kartı ve 322 test geçti | 70 |
| lint | geçti | 8 |

İki altın kapının tek farkı C194-002. Korpus ve eski altın satırlar
değişmedi. Sonuç kapısının ilk adımı kırmızı olduğundan ikinci adımı
`python3 -B tests/altin/sonuc_test.py --derleyici build/codegen`
ile ayrıca çalıştırdım. Beş üyelik ve kaynak bozması yakalandı.
Yalnız yedi yapay fark bekleyen son denetim mevcut farkla birlikte
başarısız oldu. Beklentiyi gevşetmedim.

Ek olarak iki hedefin IR'ı `opt -passes=verify` ile doğrulandı. Son
derleyicinin konak ve x86_64 matrisleri önceki ölçüm IR'larıyla aynı.
Görev dosyasında ayrıca sıralanmış bir ek havuz yoktu.

30 Aralık 00.01 TSİ. Yaklaşık 22 dakika. Tabanla fark 24 yol, bunun
biri başlangıçtaki görev dosyası. Görev commit'inden sonra 23 yol.
`git diff --check h0/vektor` temiz. Dal değişikliği, birleştirme,
rebase, push ve PR yok.
