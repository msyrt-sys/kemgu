# Dalga 191 · Vektör işlemleri

## Destek sınırı

Koşum talimatı derleyici kaynağını değişiklik kapsamından çıkardı.
Aşağıdakiler `tests/vektor191/islemler.py` ile üretilen kullanıcı işlevleridir.
Çalışan örnek `tests/vektor191/ornek.kem.in` ile birleştirilir. Dilde ayrılmış
ad, yeni yerleşik veya yeni tür kuralı yoktur.

| İşlem | Örnekteki ad | Seçim ve anlam |
|---|---|---|
| Genişletme, daraltma | `genis191`, `dar191`, `kesir191` | Aynı sayıda şeride ayrı ayrı skaler `olarak` uygulanır. E004 kapsamındaki çiftler dışarıda kalır. |
| Yarılar | `vektor_alt`, `vektor_ust`, `vektor_birlestir` | Alt yarı 0'dan başlar. Birleştirmede ilk girdi alttadır. N=2'nin tek şeritli yarısı geçerli vektör değildir. |
| Sabit seçim | `vektor_karistir` | Çıktının her şeridi için kaynak dizini üretim sırasında doğrulanır. Örnek sırayı ters çevirir. |
| Değişken seçim | `vektor_tablo` | 16 baytlık tablodan 16 bağımsız seçim. Dizin 16…255 ise sonuç sıfır. Fiziksel seçim daima 0…15 arasında. |
| Maske | `vektor_maske` | Şerit i, dtam64'ün i. bitidir. Kullanılmayan bitler sıfırdır. |
| Herhangi, hepsi | `vektor_veya_azalt`, `vektor_ve_azalt` | Mevcut yerleşikler sırasıyla en az bir ve bütün şeritleri sınar. |
| Bit sayısı | `vektor_bit_say` | Maskenin doğru şeritlerini 1 olarak toplar. En çok 64 olduğundan dtam8 taşmaz. |

## Derleyici bulguları

Örnekleri tek tek bir `.kem` dosyasına yazıp `build/kemgu --check` ve
`build/kemgu --llvm` ile sınamak yeterlidir.

**C191-001.** Dört şeridin işaretli genişletmesi için beklenen sonuç
her şeridin skaler dönüşümüdür. Derleyici E002 ile reddediyor (DT-TIP-003).

```kemgu
işlev dene(a: vektör<tam32, 4>) -> vektör<tam64, 4> {
    ver a olarak vektör<tam64, 4>;
}
```

**C191-002.** Kullanıcı tanımı olmadan tablo çağrısı T002 veriyor.
İşlev tanımı eklendiğinde aynı adla derleniyor.

```kemgu
işlev dene(a: vektör<dtam8, 16>) -> vektör<dtam8, 16> {
    ver vektor_tablo(a, a);
}
```
