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

## C171-004 · Aynı çıkış koduyla değişen tanılar

[Tablodaki](../../tests/kural171/bekleyen.tsv) programları ayrı ayrı
`--check` ile ölçtüm. Üç değişim için eski ve yeni çıkış 1.

| Karar | Bugün | Taşıma işareti |
|---|---|---|
| 9 | L001 başlığında `paket` yok. Kaynak çiziminde var. | L001 başlığında bağın adı |
| 13 | `hiç::V` ayrıştırılıyor, `C::V` ile sınanınca T001 | Ayrıştırma tanısı |
| 15 | `rr.oku()` T007, `rr.oku::<tam32>(1)` T044 | Açık tipli çağrıda T007 |

9'da `kullan(paket.r); imha(paket);` geçiyor. 15'te bir kat açınca
iki çağrı da geçiyor. Yalın çağrı 169'daki D-1445 ile zaten korunuyor.
Yeni derleyici bu ağaçta yok. Geçiş bildirimi için yeni yanıtlar
bellekte verildi, gerçek yeni tanılar ölçülmedi.

## C171-005 · İndisin gösterdiği yer

`d: Dizi<tam32>` için `yaz(&değişken d[i], &değişken d[j])` bugün
iki T022 verir. DT-BEL-001 doğrudan öğeye değiştirilebilir başvuru
almayı engelliyor. Karar 7 için geçerli örnek `Dizi<&değişken tam32>`
üzerinde `yaz(d[i], d[j])`. İndislerin çalışma anında farklı olacağını
derleyicinin kanıtladığı varsayılmadı.
