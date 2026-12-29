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

## Belge taraması ve düzeltmeler

[Dizin](codex171_kararlar.tsv) 20 kararı tanımda bir çapaya ve ilgili
sayfaya bağlar. Her satırdaki ifade kapıda aranır. 129'un 379 cümlesi
korundu. Yeni alt başlıkları ve bekleyenler bölümünü 171 sınar.
32 sayfada (dil, kitap, sürüm ve sürüm notları) 123 tanım ve 207 kitap
bloğu tarandı. Bunlarda sırasıyla 8 ve 35 `eşleş` var.

| Yer | Gözlem ve düzenleme |
|---|---|
| DT-SOZ-001, ders 01 | Sözcük sayısı yazılı değildi. Üretici 46 farklı anahtar sözcük buluyor. |
| DT-SOZDIZIM-001, ders 02 | Atamanın kimi etkilediği ayrıldı. Parametreye yeni dizi atandığında işlev 3, çağıran 2 okudu. Yığın dizisinde alana yazınca 4, dinamik dizide alanın önceden alınmış adresinden 3 ve alandan 4 okundu. |
| Ders 02 ve 03, terimler | Kapsayıcılık yalnız kapalı tipe göre tarif ediliyordu. Tamsayıya ilişkin bugünkü davranışla gelecek koşul ayrıldı. 03'te T001 örneğinin sonundaki bağlayıcı ad zaten kapsayıcıydı. `_` ile amaç belirginleştirildi. Çalışan sayısal örnekte eksik kol bulunmadı. |
| Ders 02, 03 ve 04 | Kapanışın kopyası, sabit adıyla çakışma ve ayrı alanlar için geçiş açıklandı. |
| Ders 04 ve 05 | Ham adresin tahliyede geçerliliği ile alan ve yapı tüketiminin farkı belirtildi. |
| Ders 08, 09 ve 10 | İzin sınırı, karakter sıralaması için T003 örneği ve panikte dosya tamponu eklendi. |
| DT-TIP-006, 013 ve ders 11 | Yalın çağrının T007 tanısına açık tipli çağrının bugünkü istisnası eklendi. Alan erişimiyle sayı işleminin farklı zamanı açıklandı. |
| DT-TIP-007, 012, DT-BEL-001, DT-ES-002 | Ders 03, 08 ve 11'deki belirsiz yük, büyüyen tip, saklayabilen alıcı ve gizli seçim örneklerinin kuralları tanıma taşındı. |
| Dilbilgisi | EBNF zaten ilk değiştirgeni ve varyantlar arasında virgülü istiyor. Desen yolunu yalnız ad başlatıyor. Üçü için bugünkü fark yazıldı. 171 her eski yazımın EBNF'de reddini ve önerinin kabulünü doğrudan sınar. |

### Depodaki yerleşim

- Tabanda `docs/drivers/codex169` adlı sayfa yok. 169'un 58 geçişini
  [sürüm notlarındaki](../../belgeler/Surum_Notlari_1.0.md) “Artık
  reddedilen yazımlar” bölümü ve dersler yayımlıyor. On yeni çift aynı
  sayfada ayrı başlığa eklendi. [169'un ölçüm tablosu](codex169_kurallar.tsv)
  geçmiş iki sürümü karşılaştırıyor ve değiştirilmedi.
- Ortak belge envanteri her sayfayı yalnız bir kez kabul eder.
  Değişen sayfalar zaten kayıtlı. Yeni sayfa açılmadığından
  [171'in ek listesinde](codex171_belgeler.tsv) yeni yol yok.
  Sayfa, durum ve ölçülen metinler [karar dizininde](codex171_kararlar.tsv).
- İzinli alanlarda eski 41 sayısı kalmadı. Kapsam dışında
  `belgeler/KEMGU_1.0_Hedefi.md` H2.2 ölçütünde hâlâ 41, karar
  sütununda 46 yazıyor. Eski EBNF metnindeki 41 tarihsel bir sayım.
  `tools/kabul/README.md` eski karşılaştırmayı anlatıyor ve dokunma listesinde.
