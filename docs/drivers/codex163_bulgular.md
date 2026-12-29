# Dalga 163 · Yer, tip ve işlem

## C163-001 · Açılan metin başvurusunda eşitlik içerikle uyuşmuyor

[DT-BEL-001](../../belgeler/dil/KEMGU_Dil_Tanimi_1.0.md#dt-bel-001)
uyarınca `*r` gösterilen değeri verir.
[DT-TIP-013](../../belgeler/dil/KEMGU_Dil_Tanimi_1.0.md#dt-tip-013)
metinlerde içeriği karşılaştırır. Aşağıdaki iki karşılaştırmanın da
işlenenleri metindir. İki ayrı birleştirmeyle aynı içerik üretildi.

```kemgu
işlev main() -> tam32 {
    değişken x = metin_birlestir("k", "emgu");
    değişken y = metin_birlestir("k", "emgu");
    değişken r = &x;
    eğer x == y { yazdir_tam(1); } değilse { yazdir_tam(0); }
    eğer (*r) == y { yazdir_tam(1); } değilse { yazdir_tam(0); }
    ver 0;
}
```

Beklenen satırlar `1` ve `1`. ARM64'te hem -O0 hem -O2 ile gelen
`1` ve `0`, çıkış 0. Kaynağı `build/mini163.kem` olarak kaydettikten sonra
depo kökünden şu komutlarla tekrarlanabilir.

```bash
(
  set -e
  ulimit -v 2097152
  timeout 10 build/kemgu --check build/mini163.kem
  timeout 10 build/kemgu --llvm build/mini163.kem >build/mini163.ll
  for kip in -O0 -O2; do
    timeout 10 clang "$kip" build/mini163.ll build/kdl_runtime.o -pthread -lm -o build/mini163
    timeout 10 build/mini163
  done
)
```

| Yer | İşlem | Beklenen çift | Gelen çift | Kipler |
|---|---|---|---|---|
| `&metin`, `&değişken metin`, `&&metin` açıldıktan sonra | `==` | 1 1 | 0 1 | -O0 ve -O2 |
| Aynı üç yer | `!=` | 0 0 | 1 0 | -O0 ve -O2 |

Üç yer ve iki işlem toplam altı birleşim, on iki kip kaydı. İlk sütun
sınanan yerin, ikinci sütun yerel ikizin sonucudur. İkizlerin tamamı
doğru. Ek ayırıcı deneyde `y == (*r)` ve `(*r) == (*s)` de yanlış
verdi (`s = &y`). Aynı metin nesnesiyle `(*r) == x` doğru verdi.
Bu gruplama gözlenen davranışa dayanıyor. Derleyici kaynağı incelenmedi.

## Kapsam ve tekrar

Kaynak [dil tanımı 1.0](../../belgeler/dil/KEMGU_Dil_Tanimi_1.0.md).
[Eksen dosyası](../../tests/matris163/eksenler.json) dışında bir birleşim
listesi gerekmez. [Karar tablosu](../../tools/matris163/model.py) yalnız
DT kurallarını kullanır. Derleyicinin yanıtı sınıflandırmayı değiştirmez.

| Sınıf | Tanımda | Kısa koşumda | Tam koşumda | Tam ölçüm sonucu |
|---|---:|---:|---:|---|
| Geçerli | 3088 | 472 | 3088 | Kip başına 3082 doğru, 6 yanlış |
| Geçersiz | 1960 | 281 | 1960 | 1960 beklenen ailede ret |
| Belirsiz | 424 | 0 | 0 | Tümü gerekçesiyle listede |
| Toplam | 5472 | 753 | 5048 | 19 yer × 16 tip × 18 işlem |

Her geçerli satırın ayrı bir yerel ikizi var. Bir tipin çiftleri tek
programda derlenir. Her satırda önce sınanan yer, sonra ikiz yazdırılır.
Python her ikisini de bağımsız beklenen değerle karşılaştırır. İki kip
aynı LLVM çıktısından bağlanır. Ret denetimi iyileştirmeden önce tek kez
yapılır. Başarısız bir grup ikiye bölünür. Bölündüğünde kaybolan bir
derleme hatası da başarısızlık sayılır.

- `make calistir_matris163` sıfırdan numaralanan çarpımda yedinin
  katlarını ve bütün metin eşitliklerini seçer. Her eksenin her üyesi
  bu alt kümede var. [Açık kayıtları](../../tests/matris163/acik.tsv)
  alt kümede de gözlenmelidir. Yeni, değişmiş veya bayat kayıt kapıyı düşürür.
- `make matris163_tam` tüm belirli birleşimleri ölçer.
- `make matris163_bozma` dört geçici kopyada hata iletilerini sınar.
- `python3 -B tools/matris163/kapi.py --kaynak başvuru/metin/eşit`
  tek bir birleşimi ve ikizini gösterir.

Her koşum yeni bir `build/sonuc163-*` dizini bildirir. `gecerli.tsv`
beklenen ve gelen çifti, `gecersiz.tsv` gerekçeyi, beklenen tanıyı, tüm
gelen kodları, ret ve aile kararlarını, `belirsiz.tsv` ise çalıştırılmayan
424 birleşimin DT dayanağını içerir. İkililer silinir. Her derleyici,
clang ve program sürecine 2 GiB adres alanı ve 10 saniye sınırı uygulanır.

### Karar sınırları

- Birden fazla kural varsa önce yerin kurulabilmesi aranır. Örneğin
  küresel metin için işlemden önce DT-BEL-004 gereğince E011 beklenir.
  Aynı satırda başka tanılar bulunabilir. Tüm tanılar okunur.
- Atama ve kopyada yerin tamamı değiştirilir. DT-BEL-001 uyarınca
  değişebilir başvurunun tamamına yazma `güvensiz` bloktadır.
  Alan yazma yapının orta alanını değiştirir.
- `işlev` generic özdeşlik çağrısını, `değerle` ve `başvuruyla`
  ilgili geçiş biçimlerini ölçer. `ekle` değeri yeni bir diziye ekler.
  `büyüt` değerin kendisini dizi olarak kullanır. Dönen geçici dizinin
  büyüdüğü, başlığı paylaşan özgün dizi üzerinden gözlenir.
- Belirsizlerin 270'i bağlamanın yazılabilirliği, 36'sı dizi öğesi
  alanına yazma, 80'i sınırsız T üzerindeki işlemler, 38'i karakterin
  aritmetik veya sıralamaya katılmasıyla ilgilidir.
- Ayrı kaynaklarda beklenen ret sayıları E011 126, E002 137, T001 264,
  T003 290, T004 526, T007 263, T022 138, T053 216. Haksız kabul,
  haksız ret, IR hatası, süre veya bellek sınırı gözlenmedi.

### Ek havuz

Tam koşumda her geçerli birleşim ikinci girdilerle de üretilir. Ekler
`ek/` öneki taşır ve kapsam tablosundaki benzersiz birleşim sayısına
yeniden eklenmez. İki kipte toplam 6176 ek çift vardır. Metinler aynı
uzunlukta farklı içerikle, eşitlik ve mantıksal işlemler ters sonuçla,
sayılar farklı büyüklük ve işaretlerle sınanır. Kısa ASCII metinlerinin
tüm baytları büyük uçlu bir tamsayı olarak gözlenir. Kopyada diziye
eklemenin iki başlıkta da görülmesi, yapı alanı yazmanın yalnız özgün
yapıyı etkilemesi beklenir. Dizi öğesindeki yapıda iki taraf da
yapının tamamını değiştirir.

Son tam koşum 82,43 saniyede 14.312 ölçüm verdi. Ek havuzun 6176
çiftinin tamamı doğru. Ana matristeki on iki açık kip kaydı dışında
sapma görülmedi. Her iki kümedeki 12.352 yerel ikiz sonucu da beklenen
değeri verdi.
