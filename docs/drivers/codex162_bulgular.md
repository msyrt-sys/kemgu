# 40 programın ilk derlemesi

[İlk deneme tablosu](codex162_ilk_deneme.tsv) 39 doğrudan kabul ve tek programda
üç satır reddi içerir. Önce kaynak ile elle hesaplanan sonuç yazıldı. Giriş dosyası
`build/kemgu --check`, ardından `build/kemgu --llvm` ile denetlendi. Derleyici kaynağı
incelenmedi. İlk başarısız şekli yeniden kurmak için tablodaki üç satırı
[turnike.kem](../../ornekler/gercek/turnike.kem) dosyasının bir kopyasında eski
haline getirip aynı denetimi uygulamak yeterli.

## Ret ve ileti

[Gramerdeki çeşit üretimi](../../belgeler/dil/gramer.md) varyantları virgülle
ayırıyor. Üretim sırasında deyimlere eklediğim noktalı virgül üç varyantın da
sonuna girdi. İlk iki satırda hem virgül hem noktalı virgül vardı. Üçüncüde
yalnız noktalı virgül vardı. Hata benim. P352 her üçünde de tam olarak fazladan
işareti gösterdi. Yeni bir ad yazma önerisi bu örnekte sorunu çözmüyor.
Üç işareti kaldırınca aynı girdiler her iki iyileştirme düzeyinde geçti.

## Dil tanımıyla karşılaştırma

Belgeye göre geçerli bir programın reddedilmesi veya yanlış sonuç gözlenmedi.
C162 numarası gerektiren bulgu ve kaynakta dolanma yolu yok. Bu sonuç yalnız
[denenen girdiler](../../tests/gercek162/ornekler.tsv) için geçerli.

- DT-TIP-006, DT-TIP-010 ve DT-TIP-013 için aynı işlevi farklı alıcılar,
  sayılar ve metinlerle çağırdım. Örneğin `esleme` içinde 007 ile 7 sayısal
  olarak eşit, metin olarak farklı. `kutu` örneğinde 37 milyar değeri korunuyor.
- DT-TIP-011 ve DT-TIP-012 için `agac` iki alt ağacı dizi üzerinden taşıyor.
  DT-BEL-002 ve DT-BEL-006 için `rezervasyon` iki ayrı dalda tüketiyor.
- DT-ES-001 için `isbol` yardımcının iletisini ve dönüş değerini ayrı denetliyor.
  Bu örnek olası tüm görev sıralamalarını sınamıyor.
- DT-MOD-002 için on modelde yardımcılar, model ve giriş aynı dosyaya alınıp
  tekrar derleniyor. Her biçim aynı bağımsız beklenen değerle karşılaştırılıyor.

## Belgeye eklenebilecek cümleler

| Sayfa | Eksik açıklama | Önerilen cümle |
|---|---|---|
| [03 · Veri](../../belgeler/kitap/03-veri.md) | Çok satırlı çeşit ve yapı ayraçlarının farkı | Yapı alanlarını noktalı virgülle bitir, çeşit varyantlarını satır değişse de virgülle ayır. |
| [09 · Metin](../../belgeler/kitap/09-metin.md) | Sayı yazımının özgün halini korumak | 007 ile 7 aynı sayıyı verir. Baştaki sıfırlar önemliyse metni de sakla ve dönüşümden önce metin_tam_gecerli ile denetle. |
| [16 · Programlar](../../belgeler/kitap/16-programlar.md) | Yazma hatasını kapatmadan önce görme | Son yazımdan sonra dosya_yaz(f, "") ile tamponu boşalt, sonucu denetle ve hata yolunda da geçerli tutamacı bir kez kapat. |

## Ek ölçüm

[Ek havuz](../../tests/gercek162/ek.py) her program için bir yeni girdi içerir.
Örneğin özyineli ağaç 16 yaprağın çarpımını 1 853 020 188 851 841 olarak verdi.
Tam açık 16 × 16 ızgaranın yol sayısı Python ile hesaplanan C(30,15) değerine,
155 117 520'ye eşit. 511 basamaklı 9 dizisine bir ekleme, sayısal eşitliği
32 bit dışında ayırt etme ve Türkçe I/İ ayrımı da geçti.

[Kural listesi](../../tests/gercek162/kurallar.tsv) her programda hangi ifadenin
neyle değiştirildiğini gösterir. Kırk değişiklik de derlendi, her biri beklenen
çıkış kodu veya çıktı ile karşılaştırılırken reddedildi. Derleme, panik ya da
zaman aşımı kaynaklı bir kural reddi gözlenmedi.
