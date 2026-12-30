# KEMGU ile parçaları paralel işlemek

Aşağıdaki program ilk üç sayının karelerini, karelerin toplamını ve
ikinci öğeye kadar biriken değeri bulur. `parcala` bitiş indisini almaz.
Dizinin ayrı bir kopyasını verdiği için `sirala` çağrısı özgün diziyi değiştirmez.

```kemgu
kullan stdlib::paralel::{ esle, indirge, tara, sirala, parcala };
işlev kare(x: tam32) -> tam32 { ver x*x; }
işlev ekle(x: tam32, y: tam32) -> tam32 { ver x+y; }
işlev main() -> tam32 {
    değişken a: Dizi<tam32> = [3, -1, 2, 9];
    değişken d = esle(parcala(a, 0, 3), kare, 4);
    değişken onek = tara(d, 0, ekle, 4);
    yazdir_tam(indirge(d, 0, ekle, 4));
    yazdir_tam(onek[1]);
    değişken s = sirala(d, 4);
    yazdir_tam(s[0]);
    ver 0;
}
```
```cikti
14
10
1
```

Son parametre ana görev dahil en çok kaç koşucunun çalışabileceğini
belirtir. 1 sıralı çalışır, üst sınır 16'dır. Bu küçük örnek görev açmaz.
Eşleme, tarama ve indirgeme 8192 öğeden, sıralama 16777216 öğeden önce
sıralı çalışır. Hafif işlerde kopyalar daha pahalı olabilir. Önce 1 ile ölçün.

Geri çağrı aynı girdi için aynı sonucu vermeli ve yan etkisiz olmalıdır.
Toplama gibi birleşmeli bir işlem ve iki tarafta da etkisiz bir başlangıç
değeri seçin. Öğe sırası korunur, parantezler değişebilir. Çıkarma bu
koşulu sağlamaz. `kesirli_topla` yuvarlamayı tekrarlanabilir kılmak için
1024 öğelik grupları soldan sağa toplar, sonra grup toplamlarını aynı
sırada biriktirir. Bu işlem sıralıdır.

Her eşleme çağrısı kendi havuzunu kurar. Bir işçi, girdi kanalından
aldığı parçayı değiştirip sonuç kanalına taşır. Bitiş işaretinden sonra
ana görev tüm işçileri birleştirir. İşçi açılamazsa kalanlar işleri tamamlar.
Uzun ömürlü süreçlerde [işçi ve kanal belleği sınırını](codex216_yamalar/README.md) dikkate alın.
Paniğin tüm süreci sonlandırdığını unutmayın. Dizi yakalayan kapanış
yerine bağımsız değerler aktarın. Ayrıntılar için
[görev ve kanal kuralına](../../belgeler/dil/KEMGU_Dil_Tanimi_1.0.md#dt-es-001) bakın.

## Tekilleştirme

`gruplu` sabit kapasiteli bir tam32 tablosu sağlar. `grup_koy` yeni kayıtta
1, güncellemede 0, yer yoksa -1 döndürür. Tekilleştirme ilk görülme sırasını korur.

```kemgu
kullan stdlib::gruplu::{ grup_benzersiz };
işlev main() -> tam32 {
    için x: grup_benzersiz([7, -3, 7, 2, -3]) { yazdir_tam(x); }
    ver 0;
}
```
```cikti
7
-3
2
```

Bu sayfadaki iki örneği depo kökünde çalıştırmak için
`make -f Makefile -f tests/drivers/mk/216-paralel.mk calistir_paralel216` komutunu kullanın.
