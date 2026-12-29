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
