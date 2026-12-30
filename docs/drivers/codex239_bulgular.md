# Dil tanımı uygunluğu · 40 kural ve 500 madde
397 eski numara korundu, alt başlıklardaki 103 cümle ilk kez numaralandı.
Her maddeye yürütülen bir kabul örneği ve kodu sınanan bir ret örneği bağlandı.
318 kabul, 264 ret, 316 yürütme ve 18 beklenen panik doğrulandı.
C239-001 açık. Taban sürümünde de kırmızı olan iki kapı HIZ175 ve belge154.

## Önce ve sonra

[1.0 tanımındaki](../../belgeler/dil/KEMGU_Dil_Tanimi_1.0.md) DT gövdeleri
ölçüldü. Önceki tarayıcı ilk alt başlık çapasında duruyordu. Örneğin
TIP-007'de 16 cümleden sonraki tamsayı, sabit, kurucu ve yük hükümleri
eski dizine girmiyordu. Yeni dizin burada 37 madde sayıyor. Örnekler,
başlıklar, tarihçe, açık kararlar ve henüz onaylanmamış 1.x uyumluluk
taslağı sayılmadı. DT içindeki açıklamalar ve göndermeler de kapsama
alındı. Metin ve örnek blokları değiştirilmedi.

| Konu | Madde | Kabul | Ret | Yürütme | Beklenen panik |
|---|---:|---:|---:|---:|---:|
| Sözcük yapısı | 36 | 11 | 14 | 11 | 0 |
| Sözdizimi | 43 | 32 | 22 | 32 | 1 |
| Tipler | 205 | 122 | 111 | 122 | 4 |
| Adlar ve modüller | 38 | 28 | 24 | 27 | 0 |
| Bellek | 93 | 70 | 61 | 69 | 1 |
| Eşzamanlılık ve zaman | 43 | 22 | 24 | 22 | 1 |
| Çalışma zamanı | 22 | 27 | 8 | 27 | 10 |
| Yerleşikler | 20 | 17 | 11 | 17 | 1 |
| Tekil toplam | 500 | 318 | 264 | 316 | 18 |

Aynı program birden çok konuda kullanılabilir. [Madde ve örnek dizini](../../tests/uygunluk239/ornek.tsv)
kabul ve ret adlarını, [sonuç tablosu](codex239_sonuc.tsv) her adın
beklentisini ve ölçümünü verir. 961 kabul bağı, 771 ret bağı ve bir
ayrışma satırı var. 111 yeni program ile tanımdaki 153 örneğin tamamı
sınandı. Diğer programlar mevcut kural ve okur deneylerinden geliyor.

## Ölçümün anlamı

`DT-…#n` ilgili DT'de kabul ve ret birlikte sayılarak n'inci kod
bloğudur. Küçük `k` ile başlayan sayılar kural korpusundaki nokta
numaralarıdır. K ile başlayan kararlar 171, S, B ve M soruları 134
çalışmasından gelir. Diğer adları [örnek kataloğu](../../tests/uygunluk239/tanik.py)
tanımlar. Bir adın kaynağını ve kardeş modüllerini görmek için depo
kökünden çalıştırın.

```sh
PYTHONPATH=tests/uygunluk239 python3 -B -c 'from tanik import katalog; print(katalog()["iç-yol-ret"])'
make -j1 -f Makefile -f tests/drivers/mk/239-uygunluk.mk calistir_uygunluk239
```

Kapı konak şemsiyesine bağlıdır. Her koşum kendi geçici dizinini
kullanır ve tam sonuç tablosunu `build/uygunluk239-*.tsv` altında
bırakır. `python3 -B tests/uygunluk239/rapor.py <koşum.tsv>` teslim
özetini standart çıktıya yazar. Normal kapı izlenen dosyalara yazmaz.

- Kabulde `--check` ve `--checkdump` başarıları ayrı sınanır. Yalnız
  bildirim içeren iki ek parça tip denetiminde kalır. İlgili iki maddede
  de ayrıca yürütülen bir çift var.
- Ret satırında beklenen ilk kod yazılıdır. Ölçümde tüm kodlar, satırlar
  ve sütunlar bulunur. On iki çoklu tanının devamı da zorunludur.
  `--check` 1, `--checkdump` 0, `--llvm` 1 dönmeli. LLVM yolunda
  yinelenen aynı konum bir kez karşılaştırılır.
- Yürütme hücrelerinde sırasıyla çıkış kodu, stdout, stderr ve dosya
  beklentisi varsa baytlar var. 297 program 0 ile, biri 7 ile sonlandı.
  18 panikte SIGABRT ve tam hata çıktısı arandı. Python hesabı veya
  önceden belirlenen sonuç kullanıldı. Tanımdaki çıktı çitleri ayrıca
  [bağımsız değerlerle](../../tests/uygunluk239/kahin.py) karşılaştırıldı.
- Çalışma zamanı sonucu tek başına sözdizimi hatası gerektirmeyen
  maddelerde ret örneği ilgili dil işleminin geçersiz kullanımını sınar.
  Örneğin taşma hesabı yürütmeyle, taşan literal T043 ile ölçülür.

## Ek turlar ve kalanlar

İlk eşlemede 12 tanı bağı eksikti. İkinci turda TIP-008, MOD-002 ve
YER-003'teki altı boşluk kapandı. Üçüncü turda tek eksiği kalan altı
kural tamamlandı. Bugün 109 cümlede açıkça yazılı 123 kod bağlantısının
tamamı doğrudan sınanıyor. 64 farklı kod cümlelerde geçiyor, bütün ret
örnekleri 92 farklı ilk kod kullanıyor.

[C239-001](codex239_yamalar/C239-001.md) ayrı dosyaların içerik eşitliğine
bağlı çeşit kimliğini gösteriyor. Tanım T001 belirtirken gözlem kabul.
Bu satır olağan başarılı retlere dahil edilmedi. Yalnız kaydedilen
ayrışma ve tek baytlık karşı örneği birlikte tanınır. Davranış değişirse
kapı kaydın incelenmesini ister.

Ölçüm aarch64 Linux konağında yapıldı. Örneğe bağlanma oranı bir
hükmün bütün olası girdilerde sağlandığını göstermez. Örneğin kanalda
bekleme için sınırlı gönderme ve alma deneyi, tahliyede yaşayan veri
için değer deneyi kullanıldı. Sonsuz bekleme, fiziksel disk kalıcılığı,
aygıt erişimi veya x86_64 üzerinde SSSE3 gereksinimi ölçülmedi.
[Koşum notu](../../otomasyon/chatgpt/codex239_ilerleme.md) süreleri,
bozmaları ve taban hatalarının tekrarını içerir.


## Taban kapıları

[HIZ175 sayaçları](codex239_yamalar/C239-002.md) ve
[belge154 atölye kaydı](codex239_yamalar/C239-003.md) için tabanla
karşılaştırmalar ve yama önerileri ayrı kaydedildi. Bu iki sonuç
uygunluk tablosundaki dil ayrışması sayısına dahil edilmedi.
