Altı bağımsız tanı önerisi hazır.
En risklisi T123_2, çünkü yıldızlı içe aktarmadan sonra gerçek yazım yanlışları da toplu satırda okunuyor.
Birleşik denemede süre artışı her ölçümde %1 altında kalmadı ve tabandaki G42 kodunu okuyamayan üretici resmî kapıyı durdurdu.

## H2 ve H3 · C123-001

İnsan çıktısı iki dosyadaki aynı kod ve konumu tek tanı sayıyor.
`selfhost/codegen.kem:19125` karşılaştırmasında dosya yok.
Üç satırlık [giriş](codex123/T123_1_cakisma.kem) ile
[ara modül](codex123/T123_1_ara.kem) ilk satırlarında ayrı yükleme hataları alıyor.

```bash
f=docs/drivers/codex123/T123_1_cakisma.kem
build/codegen --check "$f"
build/oneri/T123_1/cg --check "$f"
```

Taban yalnız `T123_1_cakisma.kem:1:1` için T040 gösterdi.
Öneri ayrıca `T123_1_ara.kem:1:1` için T040 ve bozuk dosyanın 2. satırını gösterdi.
İki çıkış da 1. Dosya adı içermeyen döküm değişmedi. T040 dışındaki kodların
ve makine çıktısının tekilleştirmesine dokunulmadı.

## H8 · İlk tanı

[39 kaynak satırının karşılaştırması](codex123/ILK.md) ilk denemede hata veren
sekiz programı kapsar. Doğrudan açıklama sayısı 2'den 23'e çıktı.
Kalan 16 satırın kodu ve konumu iki özet satırında okunuyor.
Bu değerlendirme tanı metnine dayanır. Hata düzeltme süresi ölçülmedi.
Kitabın [hatalar dersi](../../belgeler/kitap/15-hatalar.md) bugünkü davranışı açıklar.

## H3 · Ölçüm sınırları

- `kullan m::ad` modül yoludur. Seçili içe aktarma deneyi `kullan m::{ad}` ile yapıldı.
- Giriş dosyasına dönen çevrim T051 alıyor. Ana işlevi olmayan kütüphaneler
  birbirlerini içe aktarabiliyor. T040'a dönüştürmek kodu değiştirirdi.
- 231 yakın ad önerisinde yanlış yoktu. Deneyin adları yerel ve bozulma yapay.
  T001 için yazılabilen tip çifti oranı %77,84. Eksik tiplerde tahmin yok.
- Kapı grafiği ortak doğrulayıcıyı çağıran bütün tarifleri tüketici olarak
  sayıyor. Tanı deneyi yalnız `--kart` çağrısında çalışıyor. Haritadaki 156,
  bağımsız tanı deneyi sayısı değildir.

## H8 · C123-002 · Tabanın tanı dizini üretilemiyor

`make calistir_uretilenler` içinde `tools/belge/tani_dizini.py:21`
`ValueError: tani_metni çözülemedi` veriyor. Hem üretici hem
`selfhost/codegen.kem` dosyası 8d7ac1c1 ile bayt bayt aynı.
Üreticinin `KOD` deseni üç rakam bekliyor. Derleyicide 19020. satırdaki
`G42` iki rakamlı. Bu, desenin kaçırdığı tek dal.

`build/oneri` altındaki geçici kopyada aynı girdilerle üretici önce 1 döndü.
Yalnız deseni `(?:[A-Z]+[0-9]{3}[a-z]?|G42)` yapınca 0 döndü ve
`belgeler/kitap/tani-dizini.md` farkı tek G42 satırı oldu.
Depodaki üreticiyi değiştirmek kapsam dışı. Kitabın sıklık testinden sonra
geçici kopyada dizini yine ürettim. Son dizin farkı G42 satırı ile LR002
ve T007 ders bağlantıları. Bağlantılar sırasıyla 05-tekkez ve 15-hatalar
derslerine gidiyor. Bu işlem resmî kapıyı düzeltmez.

## H3 · Birleşik maliyet

[Ölçüm dizileri ve sıra](codex123/SIRA.md) tabanla aynı Clang seçeneklerini
kullanıyor. İki ayrı çekirdekte 41'er çiftte CPU ve tepe bellek artışı %1
altında kaldı. Birinde geçen süre %1,53, daha önceki 21 çiftte %2,03 arttı.
Son 100 çiftte iki ikili eşit sayıda önce çalıştı. Geçen süre %0,65,
CPU %0,17 ve tepe RSS %0,12 arttı. Süre bütçesi bu dizide sağlandı.
Önceki aşımlar nedeniyle sonucu tekrarlanabilir bir üst sınır saymadım.

## 1.0 sonrası

H2, H3 ve H8 dışında bir öneri eklenmedi.
