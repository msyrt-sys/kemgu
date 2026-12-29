# Dil kararlarının ölçüm sınırları

Taban `f96319489`. Her program için `build/codegen --check ana.kem` çıkışı
0 kabul, 1 ret. [Sınama](../../tests/kural171/kapi.py) ret kodlarını da
okur. Kabul edilen A örneklerini `--llvm` ve Clang ile çalıştırır.

## C171-001 · Sınırsız T üzerinde işlem

`işlev f<T>(x: T) -> T { ver x + x; }` için
`işlev main() -> tam32 { yazdir_tam(f(3)); ver 0; }` kabul edilir ve
6 yazar. `yapı K { n: tam32; }` bildirip `f(K { n: 1 });` çağırınca
T003 gelir. Çağrı yokken gövde kabul edilir. Bu yüzden bütün işlemleri
yasaklamak DT-TIP-013 ve ölçümle çelişir.

`işlev f<T>(x: T) { x.n = 3; }` ve
`işlev f<T>(x: T) { değişken a = x.n + 1; }` çağrı olmadan da T007 verir.
`T` yerine somut `K` ile ikisi de geçer. Tanım alan işlemini sayı
işleminden ayırıyor.

## C171-002 · Tahliye ve ham adres

`oku(p: *tam32)` gövdesindeki `ver *p;` blok dışında G001,
`güvensiz` içinde kabul. Geçerli yerel adresle sonuç 7.
[Önceki S41 ölçümünde](codex134_bulgular.md) taşıma kapalıydı.
Geçersiz adres okunmadı. Taşıma sonrasında işaretçinin geçerliliğini
derleyicinin denetlediği veya her tahliyede adresin değiştiği söylenemez.
Eski adresi kullanmama yükümlülüğü programcıya ait.

## C171-003 · Panik ve açık dosya

Üç bayt yazan iki program da konakta sıfıra bölme paniğiyle sonlandı
(SIGABRT, standart hata `PANIK: sifira bolme`). Boşaltma olmadan dosya
0 bayt, boş metinle boşaltınca `abc` kaldı. İlk sonuç her tamponun veri
kaybedeceği anlamına gelmez. Yanlış tipli `dosya_yaz(f, 0)` T001 verir.
Boşaltmayı atlamak derleme hatası değildir. Fiziksel kalıcılık ölçülmedi.
